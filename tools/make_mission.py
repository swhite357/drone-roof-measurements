"""Join YMapper exports into one DJI Fly waypoint mission and check it.

Usage:
    python make_mission.py pass-0.kmz pass-90.kmz -o my-house.kmz
    python make_mission.py one-export.kmz -o my-house.kmz      (just repack + check)

What it does:
  * puts the second pass's waypoints after the first pass's (one flight, a cross grid)
  * renumbers the waypoints and photo actions so they run 0, 1, 2, ...
  * packs the files in the "wpmz/" folder layout that DJI Fly's own missions use
    (YMapper puts them at the top of the zip, and DJI Fly may not list those)
  * prints a check: photo count, altitude, camera angle, line directions, spacing, overlap

Only the Python standard library is used. Tested with YMapper exports for a DJI Mini 4 Pro.
"""
import argparse
import math
import re
import sys
import zipfile

R_EARTH = 6371000.0
# Mini 4 Pro, 4:3 photo: ground footprint per metre of height (52 m x 39 m at 37 m).
FOOTPRINT_4x3 = {68: (52.0 / 37.0, 39.0 / 37.0)}
DRONE_NAMES = {68: "DJI Mini 4 Pro"}


def read_kmz(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        def find(base):
            hits = [n for n in names if n.split("/")[-1] == base]
            if not hits:
                sys.exit(f"{path}: no {base} inside. Is this a waypoint KMZ from YMapper?")
            return z.read(hits[0]).decode("utf-8")
        return find("template.kml"), find("waylines.wpml")


def placemarks(wpml):
    return re.findall(r"<Placemark>.*?</Placemark>", wpml, flags=re.S)


def renumber(pm, new_index):
    for tag in ("index", "actionGroupStartIndex", "actionGroupEndIndex", "actionId"):
        pm = re.sub(rf"(<wpml:{tag}>)\d+(</wpml:{tag}>)", rf"\g<1>{new_index}\g<2>", pm)
    return pm


def join(wpmls):
    first = wpmls[0]
    pms = []
    for w in wpmls:
        pms += placemarks(w)
    pms = [renumber(pm, i) for i, pm in enumerate(pms)]
    start = first.index("<Placemark>")
    end = first.rindex("</Placemark>") + len("</Placemark>")
    indent = "\n      "
    return first[:start] + indent.join(pms) + first[end:]


def check(wpml):
    pms = placemarks(wpml)
    pts = []
    for pm in pms:
        m = re.search(r"<coordinates>\s*([-\d.]+)\s*,\s*([-\d.]+)", pm)
        pts.append((float(m.group(1)), float(m.group(2))))
    photos = wpml.count(">takePhoto<")
    heights = sorted(set(re.findall(r"<wpml:executeHeight>([\d.]+)<", wpml)))
    pitch = sorted(set(re.findall(r"<wpml:gimbalPitchRotateAngle>(-?[\d.]+)<", wpml)))
    speed = sorted(set(re.findall(r"<wpml:autoFlightSpeed>([\d.]+)<", wpml)))
    drone = re.search(r"<wpml:droneEnumValue>(\d+)<", wpml)
    drone = int(drone.group(1)) if drone else None

    lat0 = math.radians(pts[0][1])
    xy = [(math.radians(lo) * R_EARTH * math.cos(lat0), math.radians(la) * R_EARTH) for lo, la in pts]

    # split into straight lines: a new line starts when the direction changes a lot
    def bearing(a, b):
        return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 180  # 0 = N-S, 90 = E-W
    lines, cur = [], [0]
    for i in range(1, len(xy)):
        if len(cur) >= 2:
            b_prev = bearing(xy[cur[-2]], xy[cur[-1]])
            b_now = bearing(xy[cur[-1]], xy[i])
            d = abs(b_prev - b_now)
            if min(d, 180 - d) > 20:
                lines.append(cur)
                cur = [i]
                continue
        cur.append(i)
    lines.append(cur)
    lines = [l for l in lines if len(l) >= 2]

    # group back-to-back lines with the same direction into passes
    passes = []
    for l in lines:
        b = bearing(xy[l[0]], xy[l[-1]])
        if passes:
            d = abs(passes[-1]["dir"] - b)
            if min(d, 180 - d) < 20:
                passes[-1]["lines"].append(l)
                continue
        passes.append({"dir": b, "lines": [l]})

    print(f"Drone:        {DRONE_NAMES.get(drone, f'type {drone} (not tested)')}")
    print(f"Waypoints:    {len(pms)}")
    print(f"Photos:       {photos}" + ("" if photos else "   <-- NO PHOTOS. Turn on 'Create Photo Points' in YMapper and export again."))
    print(f"Altitude:     {', '.join(heights)} m above the takeoff point")
    print(f"Camera angle: {', '.join(pitch) or 'not set'} deg" + ("" if pitch == ['-90'] else "   <-- expected -90 (straight down)"))
    print(f"Speed:        {', '.join(speed)} m/s")
    alt = float(heights[0]) if heights else None
    ok = photos > 0
    for n, p in enumerate(passes, 1):
        d = p["dir"]
        name = "north-south" if d < 20 or d > 160 else "east-west" if 70 < d < 110 else f"{d:.0f} deg"
        along = []
        for l in p["lines"]:
            along += [math.dist(xy[a], xy[b]) for a, b in zip(l, l[1:])]
        mids = [((xy[l[0]][0] + xy[l[-1]][0]) / 2, (xy[l[0]][1] + xy[l[-1]][1]) / 2) for l in p["lines"]]
        ux, uy = math.sin(math.radians(d)), math.cos(math.radians(d))
        offs = sorted(-m[0] * uy + m[1] * ux for m in mids)
        across = [b - a for a, b in zip(offs, offs[1:])]
        sa = sum(along) / len(along) if along else 0
        sx = sum(across) / len(across) if across else 0
        line = f"Pass {n}:       {len(p['lines'])} lines {name}, photos every {sa:.1f} m"
        if across:
            line += f", lines {sx:.1f} m apart"
        print(line)
        if drone in FOOTPRINT_4x3 and alt:
            fw, fh = (k * alt for k in FOOTPRINT_4x3[drone])
            # the drone faces along the line, so the photo's short side runs along the line
            front = 1 - sa / fh if sa else 0
            side = 1 - sx / fw if sx else 0
            print(f"              overlap in 4:3 photos: about {front:.0%} front, {side:.0%} side"
                  + ("" if across else " (one line only)"))
            if front < 0.6 or (across and side < 0.6):
                print("              <-- below 60%: too little overlap for a good model")
                ok = False
    if len(passes) < 2:
        print("Note: only one direction of lines. A cross grid (a second pass at 90 deg) gives a better roof model.")
    if len(passes) > 2:
        print(f"Note: {len(passes)} passes. If an export was already a cross grid, you didn't need to join a second one"
              " (more photos, longer flight, same result).")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kmz", nargs="+", help="YMapper export(s), in flying order")
    ap.add_argument("-o", "--out", required=True, help="output .kmz")
    a = ap.parse_args()
    parts = [read_kmz(p) for p in a.kmz]
    template = parts[0][0]
    wpml = join([w for _, w in parts]) if len(parts) > 1 else parts[0][1]
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("wpmz/template.kml", template)
        z.writestr("wpmz/waylines.wpml", wpml)
    print(f"Wrote {a.out}\n")
    ok = check(wpml)
    print("\nLooks good." if ok else "\nFix the items marked <-- before flying.")


if __name__ == "__main__":
    main()
