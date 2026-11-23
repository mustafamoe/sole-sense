# Bambu Studio print projects

These projects contain the current SoleSense parts: the handle, the slim pressure head and the vibration head. They are set up for a Bambu Lab A1 mini with a 0.4 mm nozzle, a Textured PEI plate and Bambu PLA Basic, using 0.20 mm layers (the first layer is also 0.20 mm). Check that these match your printer and the loaded filament before printing. Each project was built from the print-oriented STLs in [`hardware/stl/`](../hardware/stl/) at 100% scale, in millimetres. The plate split is the same as the neutral [3MF plates](../hardware/print_plates/).

The projects for the earlier box head (parts 41–59, the collar, and the fine-finish, lower-support and replacement plates) have been removed. You can still find them in Git history, for example at tag `design-r08`.

## Print order

| Order | Project | Parts | Bambu estimate |
| --- | --- | --- | --- |
| 1 | `SoleSense_01_Print_First_A1mini_PLA.3mf` | Fit coupons 52, 53, 54; spiral diaphragms 66, 67, two of 72 (0.8 mm arms) and two of 73 (1.2 mm arms) | 53 min, 21.77 g, no support |
| 2 | `SoleSense_02_Pressure_Head_A1mini_PLA.3mf` | Shells 61/62, plug holder 63, Hall puck 64, magnet cap 65, spacer 68, carriage front 69, filament cartridge 70, bench calibration tip 71 | 1 h 5 min, 17.68 g, of which 0.24 g is support |
| 3 | `SoleSense_03_Vibration_Head_A1mini_PLA.3mf` | Shells 74/75, plug holder 76, dome cap 77 | 43 min, 12.51 g, of which 0.07 g is support |
| 4 | `SoleSense_04_Handle_Halves_and_Trays_A1mini_PLA.3mf` | Handle halves 01/02, controller tray 03, charger tray 04, display retainer 30 | 4 h 27 min, 101.85 g, of which 14.09 g is support |
| 5 | `SoleSense_05_Handle_Small_Parts_A1mini_PLA.3mf` | microSD tray 05, button cap 12, wire clamp 14, boost shelf 20, button platform 29, plug carrier 60 | 26 min, 7.06 g, no support |

All 31 printed parts are covered, 33 objects in total: 72 and 73 are printed as pairs. The whole set comes to about 7 h 34 min and 161 g of PLA. The pressure head's diaphragms are on plate 1, not plate 2.

Print plate 1 first and do the checks in the [build guide](../hardware/docs/BUILD_GUIDE.md#print-first): the coupon 52 fits, joint coupons 53/54 pushed together and twisted, and every diaphragm arm. Do these before you start the 4½-hour handle plate. Fit one matched pair of diaphragms at a time; 72 and 73 are spare alternative pairs, not extra parts.

## Settings

These settings apply to every project. They were saved from the earlier hand-prepared 0.20 mm project and are unchanged: `0.20mm Standard @BBL A1M` with 4 walls, 5 top and 5 bottom layers, 40% grid infill, automatic tree supports (these may start on the model), and auto brim. The PLA Basic preset is unchanged (220 °C nozzle, 65 °C textured plate). Bambu shows the process preset with an asterisk because some fields are modified.

Some parts have their own overrides, which are saved in the project:

| Parts | Overrides | Why |
| --- | --- | --- |
| Diaphragms 66, 67, 72, 73 | 100% infill, no support, no brim, outer walls 30 mm/s, inner walls 50 mm/s, **Arachne** wall generator | The arms are four 0.2 mm layers. They must print as unbroken lines with no brim touching them. Arachne varies the line width so 0.8, 1.0 and 1.2 mm arms are filled completely by walls. |
| Upper shells 61, 74 | Support on, **critical regions only** | This adds about 0.07 g of support only in the key slot at the rear of the shroud. Above that slot, the wall overhangs about 9 mm and a short piece of the plug-holder lip would otherwise start in mid-air. The slot is open at the rear, so the support pulls out from there. Clear the slot fully, because the plug carrier's posts ride in it. No support goes into the chamber or the diaphragm grooves. |
| Lower shells 62, 75 | No support | Printed turned over with the split face down. The spring chamber has a pointed roof, and the grooves and shroud are bridged arches. This follows the build guide: keep the grooves clean. |
| 60, 64, 69, 70, 77 | 100% infill, no support | The build guide says these print as supplied without support. |
| 63, 65, 68, 71, 76 | 100% infill | Small head parts. Automatic support adds 0.16 g under 71 and 0.01 g under 65. |
| Trays 03, 04, 05, shelf 20, retainer 30 | No support | They print as supplied, without support. |
| Everything else (52–54, 01, 02, 12, 14, 29) | Global settings | Bambu adds support only to the handle halves: 4.89 g on 01 and 9.20 g on 02, including inside the dome and under the display pod roof. |

These projects were not remade at a fine 0.12 mm layer height. The diaphragms must stay at 0.20 mm. On the other plates you can lower the layer height in Bambu Studio, but that has not been tested.

## Checks done

Each project was sliced with the command line of Bambu Studio 02.08.02.61 on 23 November 2026. Each run reported **Success** with Bambu's own collision check turned on. Every toolpath, brim and support stays inside the 180 × 180 mm plate. The results are in [`records/slicing_summary.json`](records/slicing_summary.json), with estimates, layer counts, and filament, support and brim per object. Object positions are in [`records/layouts.json`](records/layouts.json).

- **One expected warning, on plate 2:** *"It seems object 62_Pressure_Shell_Lower has floating regions."* It refers to two specks of about 0.2 mm² at Z 7.0. They sit next to the front screw holes, beside the second diaphragm groove, about 50 mm from the rear of the part. Turning on support for 62, even critical regions only, puts support through the groove and chamber, so the project leaves 62 without support. Expect at most a tiny stray strand there.
- **Diaphragm toolpaths:** for all six diaphragms, the G-code of each layer was rasterised and compared with the arm outline from the STL. The check found three arms on each. In all four 0.2 mm arm layers, wall lines cover at least 98.7% of every arm, as one connected path from hub to rim. Layers 5–8 print only the rim and hub. There is no brim or support, and nothing lands outside the diaphragm on the first layer. See [`records/diaphragm_toolpaths.json`](records/diaphragm_toolpaths.json) and the picture [`records/diaphragm_toolpaths.png`](records/diaphragm_toolpaths.png). This checks what the slicer generates, not the print itself. Still look through the layer preview and inspect the printed arms as the build guide describes.
- **Where automatic support would go** if it were turned on for the parts set to print without it ([`records/support_audit.json`](records/support_audit.json)): 0.44 g under the collar ledge of 69, 0.44 g under the flange of dome cap 77 (a 2 mm ledge at Z 2.5), 0.19 g on 70, and 0.7–0.8 g in each shell's bore and grooves. If the collar of 69 or the flange of 77 droops in the preview or the print, turn support on for that one part.
- **Handle STLs** 01 and 02 have their lowest points 1.905 mm and 0.061 mm above Z0 in `hardware/stl/`. The projects only drop them onto the plate; the geometry is unchanged.

These projects were checked from the command line only. They were not opened in the Bambu Studio window, and nothing was printed. When you open one, confirm the printer, filament and plate type, look at the preview, and re-slice. Physical fit, finish, spring behaviour and the 1/10/75 gf force targets are all still untested.

## Rebuilding

These are editable projects containing geometry and settings, not exported printer G-code. If the STLs, quantities or plate split change, rebuild them from the repository root:

```bash
python3 printing/source/make_bambu_projects.py
```

```bash
python3 printing/source/check_bambu_projects.py --support-audit
```

- `source/make_bambu_projects.py` writes the five projects and `records/layouts.json`. It reads `hardware/stl/`, the quantities in `hardware/source/assembly_manifest.json`, and `source/projects.json`, which holds the plate split, the per-part profiles and the expected warning. It also uses `source/A1mini_PLA_020_project_settings.json`, the settings saved from the earlier hand-prepared project. Parts are only moved: they are never scaled or rotated. The script stops if a printed part is missing, listed twice or not a closed solid. It needs Python 3 and numpy.
- `source/check_bambu_projects.py` slices each project with `/Applications/BambuStudio.app` and rewrites `records/`. It stops on a new slicer warning or a failed diaphragm check. G-code goes to a temporary folder and is not kept. It needs numpy, scipy and matplotlib.
