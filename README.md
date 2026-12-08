# SoleSense

Shared workspace for the SoleSense handheld tactile-testing prototype: editable 3D models, print files, build documentation, sensing studies, videos, and future device software.

![SoleSense with the slim pressure head](hardware/previews/00_Design_Hero.png)

The device explores interchangeable slim pressure and vibration heads and a replaceable nylon filament cartridge. Heads push into the handle and twist 35° to lock; a 4-pin plug built into the joint connects as they lock. The pressure head uses two printed spiral springs, a moving magnet stack and a fixed 49E Hall sensor, all on one axis, to infer force from calibrated displacement. The handle carries an ESP32, a 0.96 in OLED, an 18650 cell with USB-C charging, a 5 V boost module and a microSD logger, all fitted to the parts already bought. [Design overview](hardware/README.md).

## Start here

| You want to… | Open |
| --- | --- |
| Print parts | [Print-first parts](hardware/print_first/) · [31 individual STLs](hardware/stl/) · [Five 3MF plates](hardware/print_plates/) · [Prepared Bambu Studio projects (X1E, PETG)](printing/README.md) · [Print settings](printing/PRINT_SETTINGS.md) |
| Edit the 3D design | [FreeCAD model](hardware/cad/SoleSense.FCStd) · [CAD and STEP files](hardware/cad/) |
| View in another CAD tool | [Device with pressure head (STEP)](hardware/cad/SoleSense_Pressure_Assembly.step) · [with vibration head](hardware/cad/SoleSense_Vibration_Assembly.step) |
| Build the device | [Assembly video](output/video/SoleSense_Assembly_Guide.mp4) · [Illustrated assembly PDF](output/pdf/SoleSense_Assembly_Guide.pdf) · [Build guide](hardware/docs/BUILD_GUIDE.md) · [Print-shop brief](hardware/docs/PRINT_SHOP_BRIEF.txt) |
| Understand the mechanism | [Inside the head](hardware/previews/02_Inside_Head.png) · [Joint and plug](hardware/previews/03_Joint_And_Plug.png) · [Spiral spring](hardware/previews/04_Spiral_Diaphragm.png) · [Vibration head](hardware/previews/01_Vibration_Head.png) |
| Order or check parts | [Parts list](hardware/docs/SHOPPING_LIST.md): on hand, still to buy, every screw · [Part dimensions and sources](hardware/source/purchased_parts.json) |
| Work on electronics or calibration | [Wiring and ESP32 pin map](hardware/docs/WIRING_AND_CALIBRATION.md) · [Calibration log](hardware/docs/calibration_log_template.csv) |
| Start device software | [Firmware workspace](firmware/) · [Software workspace](software/) |
| Review the clear acrylic sole guide | [Four-point sole template](accessories/clear-foot-guide/README.md) · [Overview](accessories/clear-foot-guide/previews/overview.png) · foot-shaped contour, five sizes, left/right SVG and DXF; exact positions unvalidated |

The pressure head is a Ø24.8 mm barrel. Fit **one matched pair** of spiral diaphragms: 66 + 67 (1.0 mm arms) to start, or a pair of 72 (0.8 mm) or 73 (1.2 mm). The arm widths are test alternatives, not force ratings. Stops are 2.0 mm compression / 0.6 mm extension. Start with the coupons, including the joint coupons 53/54, and inspect the arm toolpaths. 3MF files contain geometry only.

## Status

This is an **experimental bench prototype**. [CAD checks](hardware/validation/) pass for solids, exports, carriage travel and stops, spring-arm clearance, screw engagement, and fitting and twisting both heads with the plug. Physical printing, fit, plastic creep/fatigue and force calibration remain outstanding.

- **1, 10 and 75 gf are intended force targets**, not demonstrated accuracy. The baseline springs may bottom out before 75 gf; select and calibrate based on bench results.
- The magnets and microSD module are sized from a photo, and the ESP32's USB-C socket overhang is assumed; measure them and rebuild before printing (see [parts list](hardware/docs/SHOPPING_LIST.md)). A battery, switches, heat-set inserts, a pack of Dupont jumpers and a brass M2 screw and nut are still to buy.
- Heads connect through a 4-pin Dupont plug built into the joint; the joint has no detent yet. The ESP32's own ADC reads the Hall sensor; resolving 1 gf may need the optional ADS1115.
- The nylon filament is an unrated geometry reference; firmware is not implemented.

See the [engineering notes](hardware/docs/ENGINEERING_NOTES.md).

## Assembly and printing

- [Assembly video, 7:22](output/video/SoleSense_Assembly_Guide.mp4) and [illustrated 27-page PDF](output/pdf/SoleSense_Assembly_Guide.pdf): the handle electronics, both slim heads, fitting a head and first power-up, with every screw and the wiring. [Guide sources](guides/device-assembly/README.md): content, render, narration and production scripts.
- [Prepared Bambu Studio projects](printing/README.md): five X1E PETG projects covering all 31 printed parts, starting with the fit coupons and spiral diaphragms.

## Repository layout

| Location | Contents |
| --- | --- |
| `hardware/` | Device CAD, print files, images, documentation, source scripts and recorded checks |
| `printing/` | Prepared Bambu Studio projects, layouts and slicing records |
| `guides/device-assembly/` | Assembly video and PDF sources and assets |
| `accessories/clear-foot-guide/` | Laser-cut acrylic sole template, generator and exports |
| `output/` | Rendered assembly video, subtitles and PDF |
| `firmware/` | Future device firmware |
| `software/` | Future calibration tools and companion software |
| `source_documents/` | Original hardware brief and connector reference; not a matched bill of materials |

`hardware/source/retained/` holds CAD that the build script reuses for the handle and its trays. It is a build input, not a separate design.

## Versions and history

The working tree holds one design: what is on `main` is current. Git is the version history. Earlier designs (R03–R07, concept studies, the metal-leaf mechanism) and superseded print layouts are not kept as folders. Design milestones are tagged (`design-r07`, `design-r08`), and each tag has a [GitHub release](https://github.com/mustafamoe/sole-sense/releases) with its build package.

```sh
git log --oneline -- hardware/                        # how the device design changed
git show design-r07:revisions/R07/README.md           # read a file from an earlier design
git restore --source=design-r07 -- revisions/R07/     # bring an earlier design back into the working tree
```

Compare the CAD part by part with any commit or tag using [`hardware/source/check_changes.py`](hardware/docs/ENGINEERING_NOTES.md#rebuilding-and-checking). Build packages are not committed: `hardware/source/package_release.py` writes `dist/SoleSense_Print_and_Build.zip`, stamped with the Git commit it was built from. Attach it to a release when you tag a milestone.

## Working together

Clone with:

```sh
git clone git@github.com:mustafamoe/sole-sense.git
cd sole-sense
```

Use branches and pull requests for changes, and GitHub Issues for build problems or tasks. Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing the design. No Git LFS setup is required.
