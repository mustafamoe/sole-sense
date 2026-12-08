# Print settings: SoleSense in PETG on a Bambu Lab X1E

Every value below is already saved in the five Bambu Studio projects in this folder. **You don't need to type any of it in:**

1. Open a project.
2. Check that the printer, plate and filament match.
3. Re-slice and look at the preview.
4. Print.

Use this sheet to check the projects, or to set up another slicer from the STLs. *(Generated from the project settings by `source/write_settings_sheet.py`.)*

## Printer and plate

| Setting | Value |
| --- | --- |
| Printer | Bambu Lab X1E 0.4 nozzle (the X1E's hardened-steel nozzle, standard flow) |
| Plate | Textured PEI Plate, no glue |
| Chamber heater | Off: the PETG preset sets 0 °C. PETG doesn't need a heated chamber. |
| Air filtration | Off |
| Before each print | Leave **bed levelling** and **flow dynamics calibration** ticked in the print dialog. They are part of the roughly 7 minutes of start-up in each estimate. First-layer inspection is on. |
| Base presets | Process `0.20mm Standard @BBL X1C` (Bambu lists the X1E as compatible) and filament `Bambu PETG HF @BBL X1C` |

## Filament: Bambu PETG HF

| Setting | Value |
| --- | --- |
| Nozzle temperature | 245 °C (230 °C first layer); range 230–270 °C |
| Plate temperature | 70 °C (70 °C first layer) |
| Max volumetric speed | 21 mm³/s (about 250 mm/s at a 0.42 × 0.2 mm line; this caps the speeds below) |
| Flow ratio | 0.95 |
| Part cooling fan | 20–40% (off for the first 3 layers); 100% on overhangs and bridges |
| Minimum layer time | 10 s, slowing to at least 20 mm/s (small parts print slower for this) |
| Drying | Keep it dry. If it strings or pops, dry it at about 65 °C for 8 h (Bambu's guidance for PETG). |

## Layers, walls and infill

| Setting | Value |
| --- | --- |
| Layer height | 0.2 mm (first layer 0.2 mm) |
| Line width | 0.42 mm outer wall, 0.45 mm inner wall, 0.45 mm infill, 0.5 mm first layer |
| Walls | 4 (wall generator: classic; Arachne on the diaphragms) |
| Top / bottom shell layers | 5 / 5 |
| Infill | 40% grid |
| Top / bottom surface pattern | monotonicline / monotonic |
| Elephant-foot compensation | 0.15 mm (0 on the diaphragms) |
| Brim | auto brim, up to 5 mm wide, 0.1 mm from the part (none on the diaphragms) |
| Ironing | off |

## Speeds and acceleration

| Feature | Speed | Acceleration |
| --- | --- | --- |
| Outer wall | 200 mm/s | 5000 mm/s² |
| Inner wall | 300 mm/s | 10000 mm/s² |
| Sparse infill | 270 mm/s | 10000 mm/s² |
| Internal solid infill | 250 mm/s | 10000 mm/s² |
| Top surface | 200 mm/s | 2000 mm/s² |
| First layer | 50 mm/s (105 mm/s infill) | 500 mm/s² |
| Bridges | 50 mm/s | |
| Support / support interface | 150 / 80 mm/s | |
| Travel | 500 mm/s | 10000 mm/s² |
| Diaphragms only | outer walls 30 mm/s, inner walls 50 mm/s | |

PETG's flow limit (21 mm³/s) holds the walls and infill to about 250 mm/s whatever the speed above says.

## Supports

| Setting | Value |
| --- | --- |
| Type | tree(auto), threshold angle 30° |
| On build plate only | off. Must stay off: the handle halves need support inside, standing on the part. |
| Top Z distance (gap above the support) | 0.2 mm (one layer) |
| Bottom Z distance (where support stands on the part) | 0.2 mm |
| XY distance (gap beside the part) | 0.5 mm **(changed; Bambu: 0.35 mm)** |
| Top interface layers | 3 **(changed; Bambu: 2)** |
| Top interface spacing | 0.3 mm **(changed; Bambu: 0.5 mm)** |
| Bottom interface layers | 2 |
| Tree branches | 45° maximum angle, 2 mm diameter |
| Remove small overhangs | on |

**Why the changes:**
- **support object xy distance = 0.5:** Keeps support 0.5 mm (Bambu: 0.35) from the side walls, so it does not fuse to them and leave scars.
- **support interface top layers = 3:** Three interface layers (Bambu: 2) give a flatter, fuller landing under the part, so the supported underside comes out smoother.
- **support interface spacing = 0.3:** A denser top interface (Bambu: 0.5 mm): closer lines leave smaller dips in the surface that rests on them.

**The support gap stays at 0.2 mm on purpose.** At 0.2 mm layers, Bambu rounds the gap to whole layers. A 0.25 mm gap sliced the same as 0.20 mm (measured in the G-code), and 0.40 mm (two layers) would let the supported undersides sag and look worse.

If the handle supports still weld on, the reliable fix needs an AMS: load Bambu *Support for PLA/PETG* and choose it as the **support interface** filament. PETG barely bonds to it, so the undersides come out clean. That needs a second spool and adds filament-change time, and it has not been sliced here.

## Avoiding scars and strings

| Setting | Value |
| --- | --- |
| Avoid crossing walls | on **(changed; Bambu: off)**: travel goes around outer walls instead of over them. Costs about 13 min on the handle plate. |
| Z-hop | 0.4 mm, Auto Lift: the nozzle lifts before travelling, so it doesn't drag across finished top surfaces |
| Retraction | 0.8 mm at 30 mm/s, also on layer change; wipe 2 mm |
| Seam | aligned (one neat line up each wall); scarf seams off, as Bambu sets for PETG |

## Where supports touch, and so where marks can be

Only the two handle halves (plate 4) carry real support: 14.8 g between them. The map is in [`records/support_contact.png`](records/support_contact.png).

- **Upper half 02** (364 mm² of contact): every contact is an **inside** face: the dome ceiling, the display-pod interior, the nose interior and around the button opening. None of it shows on the closed device.
- **Lower half 01** (413 mm² of contact): mostly inside (insert bosses, battery saddles, and small feet standing on the floor). Two contacts are on the **outside**:
  - **The underside of the nose**, the last 28 mm before the head (about 350 mm²). The nose curves up from the plate, so it has to rest on support. This is the one visible support scar. Peel the support away when the plate is cold, then smooth the surface with a fine file or 400-grit paper if you want. Don't sand into the socket.
  - A thin strip, about 19 mm², along the bottom edge of the heel.
- **Heads:** shells 61 and 74 have 0.07 g in the rear key slot. Clear it completely, because the plug carrier's posts ride there. Parts 65 and 71 have tiny supports. Nothing else on plates 1, 2, 3 and 5 has support.

## Per-part overrides (saved in the projects)

| Parts | Overrides | Why |
| --- | --- | --- |
| 01, 02, 12, 14, 29, 52, 53, 54 | none (global settings) | Shells, coupons and small parts the guides leave to the slicer: global 40% infill and automatic tree supports. |
| 66, 67, 72, 73 | sparse infill density 100%, elefant foot compensation 0, enable support 0, brim type no_brim, outer wall speed 30, inner wall speed 50, wall generator arachne | Spiral spring: solid, no supports, no brim touching the arms, slow walls, Arachne walls so the narrow arms stay continuous. Elephant-foot compensation off: the X1E preset's 0.15 mm would trim the first of the four arm layers. |
| 61, 74 | enable support 1, support critical regions only 1 | Upper head shell, split face down. Bambu's 'critical regions only' support fills just the key slot at the rear of the shroud, where the wall above the slot overhangs about 9 mm and a short piece of the plug-holder lip would otherwise start in mid-air. Grooves and chamber get no support. |
| 62, 75 | enable support 0 | Lower head shell, split face down. No support: the spring chamber has a pointed roof, and the shroud bore and diaphragm grooves stay bridged arches so no support lands in the grooves. |
| 63, 65, 68, 71, 76 | sparse infill density 100% | Small head part: solid fill; automatic supports stay on. |
| 60, 64, 69, 70, 77 | sparse infill density 100%, enable support 0 | Small part the guides say prints with solid fill and no support. |
| 03, 04, 05, 20, 30 | enable support 0 | The guides say these print as supplied with no support. |

## Time and filament

**About 7 h 48 min of printing and 160 g of PETG for the five plates** (Bambu Studio's estimate, including the X1E's start-up on each plate). Allow 8½ to 9½ hours in practice for plate changes and cooling.

| Plate | Time | PETG | Support |
| --- | --- | --- | --- |
| 01 Print First | 55 min | 21.7 g | 0.00 g |
| 02 Pressure Head | 1 h 7 min | 17.7 g | 0.22 g |
| 03 Vibration Head | 44 min | 12.6 g | 0.07 g |
| 04 Handle Halves and Trays | 4 h 33 min | 101.0 g | 14.80 g |
| 05 Handle Small Parts | 27 min | 7.2 g | 0.00 g |

With **Bambu PETG Basic** the set takes about 8 h 08 min; with **generic PETG** about 8 h 22 min. Those filaments flow more slowly. These figures were sliced from copies of the same projects with only the filament changed.
