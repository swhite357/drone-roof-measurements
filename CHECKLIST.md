# Roof Mapping Mission Checklist

Fly a DJI drone over a house automatically, take straight-down photos in a cross grid, and turn them into a 3D model you can measure the roof from.

**Tested with:** DJI Mini 4 Pro, DJI RC 2 controller (the one with a built-in screen), YMapper, WebODM.
**Result on the test house:** 48 photos at 37 m, about 0.6 cm of ground per pixel, and eave lengths within 1–2% of a tape measure, using the drone's GPS only.

> **The one setting people miss:** set the camera's **Aspect Ratio to 4:3** before the mission. In 16:9 the drone throws away the top and bottom of every photo, and the overlap drops below what you planned.

## What you need

- [ ] A DJI drone whose DJI Fly app has **Waypoints** (tested on the Mini 4 Pro)
- [ ] A DJI screen controller (DJI RC 2 or similar) and a USB-C cable to a PC
- [ ] A Windows PC with **Python 3** (python.org) for the two scripts in `tools/`
- [ ] **YMapper** (web): ymapper.yarosfpv.com, to plan the grid
- [ ] **WebODM**, to turn the photos into a model
- [ ] A 100 ft tape measure (and a helper or a ladder)
- [ ] Two charged batteries (the mission uses about 5–8 minutes of one)

## 1. The day before

- [ ] **Permission:** the owner is OK with you flying over the house.
- [ ] **Rules:** in the US, flying for pay needs an FAA **Part 107** certificate. Flying for fun needs the TRUST certificate.
- [ ] **Airspace:** check the address in an FAA-approved app (B4UFLY, Aloft and others). Near an airport you may need **LAANC** authorization, often given instantly in the app. Get it before you go.
- [ ] **Weather:** no rain, wind and gusts well under your drone's limit (under about 15 mph is comfortable for a Mini).
  - Best light: overcast, or the sun high in the sky. Low sun throws long shadows across the roof and makes the model worse.
- [ ] Batteries charged: drone (2), controller.
- [ ] DJI Fly and the drone's firmware up to date. Do the updates at home, not on site.
- [ ] **SD card in the drone has at least 3 GB free.** A 4:3 48 MP photo is about 40 MB. **Don't format a card that has someone's footage on it.**

## 2. Plan the grid in YMapper

- [ ] Open YMapper and choose your drone (e.g. Mini 4 Pro).
- [ ] **Your first click on the map sets the home marker.** Click where you will take off (driveway or front yard).
- [ ] Draw the area: the whole roof plus about **10 m (30 ft) past the roof edge on every side**.
- [ ] Settings:
  - Altitude **37 m** (YMapper uses metres; 37 m = 121 ft). It's measured from the takeoff point. Go higher only if trees or wires come within about 10 m of that.
  - Overlap **80% front, 70% side**
  - Camera angle **-90°** (straight down)
  - Speed **1.8 m/s** (the drone stops at every photo, so the speed only affects the time between photos)
  - **Create Photo Points: ON.** It's off by default, and without it the drone flies the grid but takes **no photos**.
- [ ] Look at the preview. You want lines in **both directions** (a cross grid).
  - If YMapper only drew lines one way, export it, then set **Rotation 90°**, check that the lines really turned, and export again. Keep both files.
- [ ] **Export the KMZ before you close the tab.** YMapper doesn't save the drawn area.

## 3. Build and check the mission file (on the PC)

- [ ] Run (one file, or both files in flying order):

      python tools\make_mission.py export.kmz -o my-house.kmz
      python tools\make_mission.py export-0.kmz export-90.kmz -o my-house.kmz

- [ ] Read the check it prints:
  - **Photos** is not 0 (if it is, turn on Create Photo Points and export again)
  - **Camera angle -90**
  - **Two passes**, one east-west and one north-south (or any two directions at right angles)
  - **Overlap** about 70–80% (Mini 4 Pro, 4:3 photos). It must say "Looks good."
- [ ] Write down the **number of waypoints**. You'll match it on the controller.

> Why the script: YMapper puts the mission files at the top of the zip, but DJI Fly's own missions keep them in a `wpmz/` folder. The script repacks them the DJI Fly way and joins two passes into one flight.

## 4. Put the mission on the controller

DJI Fly can't import a file directly, so you save a throwaway mission and swap your file into it.

- [ ] Turn on the drone and the RC 2 and let them connect. **The drone must be on** to create a waypoint mission.
- [ ] In DJI Fly: **GO FLY → the waypoint icon**. Tap 2 points anywhere, **save the mission**, then close it. Do this on the controller, not a phone.
- [ ] Close DJI Fly. Plug the RC 2 into the PC with USB-C (leave it on).
- [ ] In File Explorer, open: **DJI RC 2 → Internal shared storage → Android → data → dji.go.v5 → files → waypoint**
- [ ] Open the folder with the **newest date**: that's the mission you just saved. It has a long name like `1A2B3C4D-5E6F-...`. Inside is a `.kmz` with the **same long name**.
- [ ] **Copy that file to your PC** (a backup).
- [ ] Rename your `my-house.kmz` to **exactly** that long name.
- [ ] On the controller, **move the original file out first** (delete it, or drag it to the PC). Then **copy your renamed file in.**
  - Copying over the old file in place can fail without saying so over USB.
- [ ] Check that the file size on the controller matches your file.
- [ ] Unplug and open DJI Fly → waypoints → your saved mission. **The waypoint count must match the script.**
  - The list thumbnail may still show the throwaway points; the count is what matters.
- [ ] **Never edit or re-save the mission inside DJI Fly.** Saving replaces your file with DJI Fly's version.

> If the mission doesn't show up: only swap into a mission that DJI Fly **currently lists**. Old folders from deleted missions are ignored. Save a fresh throwaway mission and swap into that one.

## 5. On site, before takeoff

- [ ] Walk around the house. Note the tallest tree, wires and neighbouring buildings. The mission altitude must clear all of them.
- [ ] Take off from the spot you clicked as home in YMapper, on ground about level with the house.
- [ ] Set **Return-to-Home altitude** above the tallest obstacle (e.g. 50 m).
- [ ] Wait until DJI Fly says the **home point is updated** and GPS is strong.
- [ ] **Camera:** Photo mode → camera settings → **Aspect Ratio 4:3**. Use **48 MP** (or your drone's highest) and **JPG**. Leave exposure on Auto.
- [ ] **Test photo:** take one photo and open it in playback. It should look taller and less wide than a 16:9 picture, with no bars top and bottom. Fix the setting now if it's wrong.
- [ ] Lens clean. Obstacle sensing left on.
- [ ] **Abort if:** rain, gusts over the limit, repeated obstacle warnings, GPS warnings or drifting, or fading light.

## 6. Fly the mission

- [ ] Open the waypoint mission and start it. The drone climbs, flies to the first point and takes a photo at every point.
- [ ] Keep it in sight and watch the battery. **Don't change camera settings during the mission.**
- [ ] The test house took about 4–5 minutes for 48 photos.
- [ ] If you have to stop, land and fly the mission again later. Extra photos don't hurt.
- [ ] After landing, check in playback that the photos are there.

## 7. Tape measurements (they set the final accuracy)

- [ ] Tape the **two longest eaves to the nearest inch**, along the roof edge (gutter line), **not the wall**. The wall is shorter by the overhang.
- [ ] Write down each one's **compass side** (N, E, S or W), not "left/right".
- [ ] If you have time, tape **one more edge**. You keep it as an independent check.
- [ ] Take a phone photo of each tape reading.
- [ ] Optional, for better accuracy:
  - Before the flight, lay 3–4 flat, high-contrast **ground targets** (e.g. 2 ft black-and-white squares) around the house.
  - Tape the distances between them.

## 8. After the flight (on the PC)

- [ ] Copy the photos (`DJI_..._D.JPG`) to a new folder. Leave them on the card too until the model is done.
- [ ] Run:

      python tools\check_photos.py "C:\path\to\photos"

  It should say **4:3 (8064 x 6048)** for every photo (Mini 4 Pro, 48 MP), GPS on all of them, and the camera straight down.
- [ ] Process in **WebODM** with these options:
  - dsm: on
  - pc-quality: high
  - feature-quality: high
  - orthophoto-resolution: 1 (cm)
  - dem-resolution: 2 (cm)
  - auto-boundary: on

  Forty-eight photos took about 30 minutes on a fast PC.
- [ ] Open the result. Use the **measure tool** on the orthophoto to measure the eaves you taped, from corner to corner of the roof edge.
- [ ] Compare with the tape. **Expect 1–2%** with GPS only. If it's more:
  - re-check which side you taped
  - check that the photos were 4:3 with good overlap

## Quick reference

| Setting | Value |
|---|---|
| Altitude | 37 m (121 ft) above takeoff |
| Overlap | 80% front / 70% side, cross grid |
| Camera | -90°, **4:3**, 48 MP, JPG |
| Speed | 1.8 m/s, stop at each photo |
| Area | roof + 10 m (30 ft) on every side |
| Card space | 3 GB free |
| Tape | 2 longest eaves to the inch, by compass side |
