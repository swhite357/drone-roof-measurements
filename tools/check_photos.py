"""Check a folder of DJI mapping photos before processing.

Usage:
    python check_photos.py "C:\\path\\to\\photos"

Checks every JPG for: photo shape (4:3 or 16:9), GPS, height, camera angle.
Only the Python standard library is used.
"""
import os
import re
import struct
import sys


def jpeg_size(path):
    with open(path, "rb") as f:
        if f.read(2) != b"\xff\xd8":
            return None
        while True:
            b = f.read(1)
            while b and b != b"\xff":
                b = f.read(1)
            while b == b"\xff":
                b = f.read(1)
            if not b:
                return None
            marker = b[0]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                continue
            seglen = struct.unpack(">H", f.read(2))[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3):
                f.read(1)
                h, w = struct.unpack(">HH", f.read(4))
                return w, h
            f.seek(seglen - 2, 1)


def dji_tag(head, name):
    m = re.search(rb"drone-dji:" + name.encode() + rb'="([^"]*)"', head)
    return float(m.group(1)) if m else None


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = sys.argv[1]
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith((".jpg", ".jpeg")))
    if not files:
        sys.exit("No JPG photos in that folder.")
    shapes, problems, heights, total = {}, [], [], 0
    for name in files:
        p = os.path.join(folder, name)
        total += os.path.getsize(p)
        size = jpeg_size(p)
        with open(p, "rb") as f:
            head = f.read(256 * 1024)
        lat, alt, pitch = dji_tag(head, "GpsLatitude"), dji_tag(head, "RelativeAltitude"), dji_tag(head, "GimbalPitchDegree")
        if size:
            w, h = max(size), min(size)
            shape = "4:3" if abs(w / h - 4 / 3) < 0.02 else "16:9" if abs(w / h - 16 / 9) < 0.02 else f"{w / h:.2f}:1"
            shapes.setdefault(f"{shape} ({w} x {h})", []).append(name)
        else:
            problems.append(f"{name}: can't read the photo size")
        if lat is None or lat == 0:
            problems.append(f"{name}: no GPS")
        if alt is not None:
            heights.append(alt)
        if pitch is not None and abs(pitch + 90) > 2:
            problems.append(f"{name}: camera at {pitch:.0f} deg, not straight down")

    print(f"Photos: {len(files)}  ({total / 1e9:.2f} GB)")
    for k, v in shapes.items():
        print(f"Shape:  {k}: {len(v)} photos")
    if heights:
        print(f"Height: {min(heights):.1f} to {max(heights):.1f} m above takeoff")
    if any(k.startswith("16:9") for k in shapes):
        print("\n16:9 photos lose the top and bottom of the picture, so overlap is lower than planned."
              "\nThey usually still process, but set Aspect Ratio to 4:3 next time.")
    if len(shapes) > 1:
        problems.append("mixed photo shapes: the camera setting changed during the flight")
    if problems:
        print("\nProblems:")
        for p in problems[:30]:
            print("  " + p)
        if len(problems) > 30:
            print(f"  ... and {len(problems) - 30} more")
    else:
        print("\nAll photos have GPS and the camera pointed straight down.")


if __name__ == "__main__":
    main()
