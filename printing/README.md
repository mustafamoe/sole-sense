# Bambu Studio print projects

These projects contain the current SoleSense parts: the handle, the slim pressure head and the vibration head. They are set up for a **Bambu Lab X1E** with:

- its 0.4 mm hardened-steel nozzle (standard flow);
- a **Textured PEI** plate;
- **Bambu PETG HF**;
- 0.20 mm layers (the first layer is also 0.20 mm).

Check that these match your printer and the loaded filament before printing. **Every print setting, and where supports touch the parts, is listed in [PRINT_SETTINGS.md](PRINT_SETTINGS.md).**

Each project was built from the print-oriented STLs in [`hardware/stl/`](../hardware/stl/) at 100% scale, in millimetres. The plate split is the same as the neutral [3MF plates](../hardware/print_plates/).

The earlier A1 mini / PLA projects were replaced by these. You can still find them in Git history.

## Print order and time

| Order | Project | Parts | Bambu PETG HF estimate |
| --- | --- | --- | --- |
| 1 | `SoleSense_01_Print_First_X1E_PETG.3mf` | Fit coupons 52, 53, 54; spiral diaphragms 66, 67, two of 72 (0.8 mm arms) and two of 73 (1.2 mm arms) | 55 min, 21.69 g, no support |
| 2 | `SoleSense_02_Pressure_Head_X1E_PETG.3mf` | Shells 61/62, plug holder 63, Hall puck 64, magnet cap 65, spacer 68, carriage front 69, filament cartridge 70, bench calibration tip 71 | 1 h 7 min, 17.68 g, of which 0.22 g is support |
| 3 | `SoleSense_03_Vibration_Head_X1E_PETG.3mf` | Shells 74/75, plug holder 76, dome cap 77 | 44 min, 12.57 g, of which 0.07 g is support |
| 4 | `SoleSense_04_Handle_Halves_and_Trays_X1E_PETG.3mf` | Handle halves 01/02, controller tray 03, charger tray 04, display retainer 30 | 4 h 33 min, 101.37 g, of which 14.80 g is support |
| 5 | `SoleSense_05_Handle_Small_Parts_X1E_PETG.3mf` | microSD tray 05, button cap 12, wire clamp 14, boost shelf 20, button platform 29, plug carrier 60 | 27 min, 7.20 g, no support |

All 31 printed parts are covered, 33 objects in total, because 72 and 73 are printed as pairs. The pressure head's diaphragms are on plate 1, not plate 2.

**The whole set takes about 7 h 48 min and 160 g of PETG HF.** Each estimate includes about 7 minutes of the printer's own warm-up, bed levelling and calibration. About 25 minutes of that total, mostly on the handle plate, comes from the support and anti-scarring settings (see [PRINT_SETTINGS.md](PRINT_SETTINGS.md)). Plan on roughly 8½ to 9½ hours in practice, to allow for plate changes and for each plate to cool so the parts release.

The PETG brand changes the time, because each filament has its own top flow rate. These estimates come from copies of the same projects with only the filament changed:

| Filament preset | Total time | Filament |
| --- | --- | --- |
| Bambu PETG HF (these projects) | 7 h 48 min | 160 g |
| Bambu PETG Basic | 8 h 08 min (handle plate 4 h 41 min) | 156 g |
| Generic PETG | 8 h 22 min (handle plate 4 h 55 min) | 159 g |

The X1E is no faster than the A1 mini was with PLA (7 h 38 min), even though the X1E has the faster motion system. PETG limits the speed instead:

- the filament can only melt so fast, which caps the X1E's 200–300 mm/s wall speeds;
- PETG needs more cooling time per layer, which slows the small parts.

Most of the time is the handle plate. With a 256 × 256 mm bed, plates 4 and 5, or 2 and 3, could share one plate, which would save a plate change and a warm-up each. Make that change in `source/projects.json`.

Print plate 1 first and do the checks in the [build guide](../hardware/docs/BUILD_GUIDE.md#print-first):

- coupon 52 fits;
- joint coupons 53/54 push together and twist;
- every diaphragm arm is whole.

Do these before you start the 4½-hour handle plate. Fit one matched pair of diaphragms at a time; 72 and 73 are spare alternative pairs, not extra parts.

## PETG notes

- **Plate.** Use the Textured PEI plate, without glue. PETG can bond to a smooth PEI plate hard enough to tear the surface. If you use a smooth plate, put down glue stick first and change the plate type in Bambu Studio.
- **Filament.** Keep PETG dry. Damp PETG strings and leaves blobs. If you see fine hairs between parts, dry the spool (Bambu suggests 65 °C for 8 h) and print again.
- **Supports.** PETG sticks to its own supports more firmly than PLA does. The handle halves carry 15 g of tree support. On the upper half it all touches inside faces. On the lower half, one patch on the underside of the nose shows on the finished device. Let the plate cool fully, then remove the support with pliers and a flush cutter. [PRINT_SETTINGS.md](PRINT_SETTINGS.md#where-supports-touch-and-so-where-marks-can-be) has the map. If the support is too stubborn, Bambu's *Support for PLA/PETG* filament can be used as the support interface with an AMS; that has not been tried here.
- **Springs.** PETG is roughly 40% less stiff than PLA. With the standard 1.0 mm diaphragms the head should still reach 75 gf at about 1.3 mm of travel, inside the 2.0 mm stop. The 0.8 mm spare pair only just gets there, so it is unlikely to suit PETG. These are calculated figures; see the [engineering notes](../hardware/docs/ENGINEERING_NOTES.md).
- **Heat-set inserts.** PETG softens at a slightly higher temperature than PLA. Press the inserts in slowly and let them cool before you load them; try one in coupon 52 first.
- **Chamber.** Leave the X1E's chamber heater off; the PETG preset sets 0 °C.
- **Other Bambu printers.** The X1, X1 Carbon and P1S move the same way, so the times are about the same.
  - **P1S:** switch the printer and choose the PETG preset for that printer in Bambu Studio.
  - **H2D, H2S or P2S:** switch the printer and re-slice; the parts all fit their larger plates.
  - Check the preview after any switch.

## Settings

These settings apply to every project:

- **Presets:** Bambu's own `Bambu Lab X1E 0.4 nozzle` printer, `0.20mm Standard @BBL X1C` process and `Bambu PETG HF @BBL X1C` filament (Bambu lists both for the X1E), unchanged except as listed here. The filament preset prints at 245 °C nozzle (230 °C on the first layer) and a 70 °C plate.
- **Kept from the earlier hand-prepared project:**
  - 4 walls;
  - 5 top and 5 bottom layers;
  - 40% grid infill;
  - automatic tree supports, which may start on the model;
  - auto brim.
- **PETG adjustments for supports and surface marks:**
  - support kept 0.5 mm from side walls (Bambu: 0.35);
  - three denser top interface layers (Bambu: two at 0.5 mm spacing; now 0.3 mm);
  - avoid crossing walls on.

  The support gap above stays at 0.20 mm, because Bambu rounds it to whole 0.2 mm layers. [PRINT_SETTINGS.md](PRINT_SETTINGS.md) explains each one.

Bambu shows the process preset with an asterisk because some fields are modified.

Some parts have their own overrides, which are saved in the project:

| Parts | Overrides | Why |
| --- | --- | --- |
| Diaphragms 66, 67, 72, 73 | 100% infill, no support, no brim, outer walls 30 mm/s, inner walls 50 mm/s, **Arachne** wall generator, **elephant-foot compensation 0** | The arms are four 0.2 mm layers. They must print as unbroken lines with no brim touching them. Arachne varies the line width so 0.8, 1.0 and 1.2 mm arms are filled completely by walls. The X1E preset trims the first layer by 0.15 mm to counter squish. On these arms that cut away 7–21% of the bottom layer, so it is off for the diaphragms only. |
| Upper shells 61, 74 | Support on, **critical regions only** | This adds about 0.07 g of support only in the key slot at the rear of the shroud. Above that slot, the wall overhangs about 9 mm and a short piece of the plug-holder lip would otherwise start in mid-air. The slot is open at the rear, so the support pulls out from there. Clear the slot fully, because the plug carrier's posts ride in it. No support goes into the chamber or the diaphragm grooves. |
| Lower shells 62, 75 | No support | Printed turned over with the split face down. The spring chamber has a pointed roof, and the grooves and shroud are bridged arches. This follows the build guide: keep the grooves clean. |
| 60, 64, 69, 70, 77 | 100% infill, no support | The build guide says these print as supplied without support. |
| 63, 65, 68, 71, 76 | 100% infill | Small head parts. Automatic support adds 0.16 g under 71 and 0.01 g under 65. |
| Trays 03, 04, 05, shelf 20, retainer 30 | No support | They print as supplied, without support. |
| Everything else (52–54, 01, 02, 12, 14, 29) | Global settings | Bambu adds support only to the handle halves: 5.12 g on 01 and 9.68 g on 02, including inside the dome and under the display pod roof. |

These projects were not remade at a fine 0.12 mm layer height. The diaphragms must stay at 0.20 mm. On the other plates you can lower the layer height in Bambu Studio, but that has not been tested.

## Checks done

Each project was sliced with the command line of Bambu Studio 02.08.02.61 on 26 November 2026. Each run reported **Success** with Bambu's own collision check turned on. Every toolpath, brim and support stays inside the 256 × 256 mm plate.

- **Records:**
  - [`records/slicing_summary.json`](records/slicing_summary.json): estimates, layer counts, and filament, support and brim per object;
  - [`records/layouts.json`](records/layouts.json): object positions;
  - [`records/support_contact.png`](records/support_contact.png) and [`.json`](records/support_contact.json): where support touches each part that carries 1 g or more of it, measured from the G-code.
- **Print-head offset:** the X1-series preset shifts every G-code coordinate 2 mm in Y (`extruder_offset = 0x2`) to match where that printer's nozzle sits. The checks add it back, so they compare the toolpaths with the parts in plate coordinates.
- **One expected warning, on plate 2:** *"It seems object 62_Pressure_Shell_Lower has floating regions."*
  - It refers to two specks of about 0.2 mm² at Z 7.0, next to the front screw holes beside the second diaphragm groove, about 50 mm from the rear of the part.
  - Turning on support for 62, even critical regions only, puts support through the groove and chamber, so the project leaves 62 without support.
  - Expect at most a tiny stray strand there.
- **Diaphragm toolpaths:**
  - **Method:** for all six diaphragms, the G-code of each layer was rasterised and compared with the arm outline from the STL.
  - **Arms:** the check found three arms on each. In all four 0.2 mm arm layers, wall lines cover at least 98.7% of every arm, as one connected path from hub to rim.
  - **Rim and hub:** layers 5–8 print only the rim and hub.
  - **No brim or support:** none is added, and nothing lands outside the diaphragm on the first layer.
  - **Records:** [`records/diaphragm_toolpaths.json`](records/diaphragm_toolpaths.json) and the picture [`records/diaphragm_toolpaths.png`](records/diaphragm_toolpaths.png).
  - **Limit:** this checks what the slicer generates, not the print itself. Still look through the layer preview and inspect the printed arms as the build guide describes.
- **Where automatic support would go** if it were turned on for the parts set to print without it ([`records/support_audit.json`](records/support_audit.json)):
  - 0.45 g under the collar ledge of 69;
  - 0.45 g under the flange of dome cap 77 (a 2 mm ledge at Z 2.5);
  - 0.19 g on 70;
  - 0.7–0.8 g in each shell's bore and grooves.

  If the collar of 69 or the flange of 77 droops in the preview or the print, turn support on for that one part.
- **Handle STLs** 01 and 02 have their lowest points 1.905 mm and 0.061 mm above Z0 in `hardware/stl/`. The projects only drop them onto the plate; the geometry is unchanged.

These projects were checked from the command line only. They were not opened in the Bambu Studio window, and nothing was printed. When you open one, confirm the printer, filament and plate type, look at the preview, and re-slice. Physical fit, finish, spring behaviour and the 1/10/75 gf force targets are all still untested.

## Rebuilding

These are editable projects containing geometry and settings, not exported printer G-code. If the STLs, quantities or plate split change, rebuild them from the repository root:

```bash
python3 printing/source/make_settings_template.py
```

```bash
python3 printing/source/make_bambu_projects.py
```

```bash
python3 printing/source/check_bambu_projects.py --support-audit
```

```bash
python3 printing/source/write_settings_sheet.py
```

- **`source/make_settings_template.py`** writes `source/X1E_PETG_020_project_settings.json`. It needs Python 3 only.
  - It reads Bambu Studio's own X1E, process and PETG HF presets and resolves everything they inherit.
  - It then puts back the process fields changed by hand in the earlier project, which is kept as `source/A1mini_PLA_020_project_settings.json`, and applies the PETG adjustments in its `PETG_TUNING` list.
  - Run it after a Bambu Studio update, or edit its first lines to target another printer or filament.
- **`source/make_bambu_projects.py`** writes the five projects and `records/layouts.json`. It needs Python 3 and numpy.
  - It reads `hardware/stl/`, the quantities in `hardware/source/assembly_manifest.json`, and `source/projects.json`. That file holds the plate split, the plate size, the per-part profiles and the expected warning.
  - Parts are only moved: they are never scaled or rotated.
  - The script stops if a printed part is missing, listed twice or not a closed solid.
- **`source/check_bambu_projects.py`** slices each project with `/Applications/BambuStudio.app` and rewrites `records/`. It needs numpy, scipy and matplotlib.
  - It stops on a new slicer warning or a failed diaphragm check.
  - G-code goes to a temporary folder and is not kept.
- **`source/write_settings_sheet.py`** writes [PRINT_SETTINGS.md](PRINT_SETTINGS.md) from the project settings and the latest records. Run it after the check.
