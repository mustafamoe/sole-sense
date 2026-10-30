# SoleSense

Shared workspace for the SoleSense handheld tactile-testing prototype: editable 3D models, print files, build documentation, sensing studies, videos, and future device software.

![SoleSense printed-flexure head](hardware/previews/00_Design_Hero.png)

The device explores interchangeable pressure and vibration heads, a replaceable nylon filament cartridge, and a larger 1.3-inch display. The pressure head uses one flat printed spring cassette, a moving magnet, and a fixed Hall sensor to infer force from calibrated displacement. [Design overview](hardware/README.md).

## Start here

| You want to… | Open |
| --- | --- |
| Print parts | [Print-first parts](hardware/print_first/) · [35 individual STLs](hardware/stl/) · [Six 3MF plates](hardware/print_plates/) · [Prepared Bambu Studio projects](printing/README.md) |
| Edit the 3D design | [FreeCAD model](hardware/cad/SoleSense.FCStd) · [CAD and STEP files](hardware/cad/) |
| View in another CAD tool | [Full STEP assembly](hardware/cad/SoleSense_Pressure_Assembly.step) |
| Build the pressure head | [Assembly video](output/video/SoleSense_Pressure_Head_Assembly.mp4) · [Illustrated assembly PDF](output/pdf/SoleSense_Pressure_Head_Assembly.pdf) · [Build guide](hardware/docs/BUILD_GUIDE.md) · [Shopping list](hardware/docs/SHOPPING_LIST.md) · [Print-shop brief](hardware/docs/PRINT_SHOP_BRIEF.txt) |
| Build the vibration head | [Assembly video](output/video/SoleSense_Vibration_Head_Assembly.mp4) · [Motor, screw-fit and wiring notes](guides/vibration-head/README.md) |
| Understand the mechanism | [Inside the head](hardware/previews/02_Inside_Head.png) · [Exploded cassette](hardware/previews/03_Exploded_Cassette.png) · [Printed flexure](hardware/previews/04_Printable_Cassette.png) |
| Work on electronics or calibration | [Wiring and calibration](hardware/docs/WIRING_AND_CALIBRATION.md) · [Calibration log](hardware/docs/calibration_log_template.csv) |
| Start device software | [Firmware workspace](firmware/) · [Software workspace](software/) |
| Review the clear acrylic sole guide | [Four-point sole template](accessories/clear-foot-guide/README.md) · [Overview](accessories/clear-foot-guide/previews/overview.png) · foot-shaped contour, five sizes, left/right SVG and DXF; exact positions unvalidated |

Use **chassis 42, carriage 44, bridge 55 and ONE cassette 57/58/59 together**. The three beam widths (0.8/1.0/1.2 mm) are test alternatives, not force ratings. Four M2 × 8 screws attach the cassette; stops are 2.0 mm compression / 0.6 mm extension. The real magnet, Hall sensor and fasteners remain. Start with coupons and inspect the beam toolpaths. 3MF files contain geometry only.

## Status

This is an **experimental bench prototype**. [CAD checks](hardware/validation/) pass for solids, exports, sampled travel, all cassette variants, service access and retained interfaces. Physical printing, fit, plastic creep/fatigue and force calibration remain outstanding.

- **1, 10 and 75 gf are intended force targets**, not demonstrated accuracy. A soft cassette may bottom out before 75 gf; select and calibrate based on bench results.
- Initial Hall sensing uses external electronics. Built-in head electrical contacts remain unfinished.
- The nylon filament is an unrated geometry reference; firmware is not implemented.
- The [original buying spreadsheet](source_documents/) is not a fully matched BOM. The spring system has changed since it was written, and other board/display/part-fit mismatches still need reconciliation.

See the [engineering notes](hardware/docs/ENGINEERING_NOTES.md).

## Assembly and printing

- [Pressure-head assembly video, 4:43](output/video/SoleSense_Pressure_Head_Assembly.mp4) and [illustrated assembly PDF](output/pdf/SoleSense_Pressure_Head_Assembly.pdf): numbered parts, hardware inventory, screw directions, bridge removal, sensor orientation and bench checks. [Guide sources](guides/pressure-head/README.md): editable scenes, narration and production scripts.
- [Vibration-head assembly video, 3:28](output/video/SoleSense_Vibration_Head_Assembly.mp4): motor installation, lead restraint, external 3 V bench test, cap screws and mechanical collar check. [Guide notes and sources](guides/vibration-head/README.md) record the unvalidated cap-screw fit and unfinished electrical contacts.
- [Prepared Bambu Studio projects](printing/README.md): one-plate head with lower-support orientations, split fine-finish plates, and a replacement-part plate.

## Repository layout

| Location | Contents |
| --- | --- |
| `hardware/` | Device CAD, print files, images, documentation, source scripts and recorded checks |
| `printing/` | Prepared Bambu Studio projects, layouts and slicing records |
| `guides/pressure-head/` | Pressure-head video and PDF sources and assets |
| `guides/vibration-head/` | Vibration-head video sources, narration and CAD illustrations |
| `accessories/clear-foot-guide/` | Laser-cut acrylic sole template, generator and exports |
| `output/` | Rendered assembly videos, subtitles and PDF |
| `firmware/` | Future device firmware |
| `software/` | Future calibration tools and companion software |
| `source_documents/` | Original hardware brief and connector reference; not a matched bill of materials |

`hardware/source/retained/` holds CAD that the build script reuses for the joint, cartridge and handle parts. It is a build input, not a separate design.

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
