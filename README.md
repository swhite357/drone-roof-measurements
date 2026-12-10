# Drone roof mapping mission

> ## 📋 [Open the checklist (PDF)](Roof-Mapping-Mission-Checklist.pdf) · [Download the PDF](https://github.com/swhite357/drone-roof-mission/raw/main/Roof-Mapping-Mission-Checklist.pdf) · [Read it on GitHub](CHECKLIST.md)

A checklist and two small scripts for flying a **DJI drone** over a house in an automatic cross-grid, then processing the photos in **WebODM** into a model you can measure the roof from.

Tested with a DJI Mini 4 Pro and the DJI RC 2 controller. On the test house, eave lengths came out within 1–2% of a tape measure using the drone's GPS only.

## Start here

- **[CHECKLIST.md](CHECKLIST.md)**: the full step-by-step checklist, to read on GitHub.
- The setting people miss: **camera Aspect Ratio 4:3**, not 16:9.

## The workflow in one line each

1. Plan a cross grid in **YMapper**: 37 m, 80/70 overlap, -90°, Create Photo Points on.
2. `python tools\make_mission.py export.kmz -o my-house.kmz` repacks it for DJI Fly and checks it.
3. Save a throwaway waypoint mission in DJI Fly, then swap `my-house.kmz` into its folder on the controller over USB.
4. Set the camera to 4:3, take a test photo, fly the mission.
5. Tape the two longest eaves to the inch.
6. `python tools\check_photos.py <photo folder>` checks shape, GPS and camera angle.
7. Process in WebODM and measure.

## Tools

Both scripts use only the Python standard library (Python 3.8+). Nothing to install.

| Script | What it does |
|---|---|
| `tools/make_mission.py` | Joins one or two YMapper exports into one mission and packs it in the `wpmz/` layout DJI Fly uses. Prints the photo count, altitude, camera angle, line directions, spacing and (for the Mini 4 Pro) the overlap you'll get with 4:3 photos. |
| `tools/check_photos.py` | Checks a folder of DJI photos: 4:3 or 16:9, GPS on every photo, height, camera straight down. |
| `tools/build_pdf.py` | Rebuilds the PDF from CHECKLIST.md (needs Chrome or Edge). |

## Notes

- Fly legally: in the US, flying for pay needs a Part 107 certificate. Check airspace and get LAANC authorization near airports. Get the owner's permission.
- Swapping files into DJI Fly's waypoint folder is a workaround, not a DJI feature. Keep the backup of the file you replace, and check the waypoint count before you fly.
- Overlap numbers in `make_mission.py` are for the Mini 4 Pro. With another drone it still prints the spacing, but not the overlap.
- `.gitignore` keeps photos and `.kmz` mission files out of this repo, because they show the location of real houses.
