# Slim heads, twist-lock joint and printed spiral springs: assumptions and verification

## Mechanism

Everything in the pressure head sits on the device axis inside a Ø24.8 mm two-piece barrel. A 49E Hall sensor is fixed in puck 64, its package face at X150.5. A stack of two small disc magnets (about Ø3 × 2 mm each) is glued into magnet cap 65, the rear of a moving carriage, 5.0 mm in front of the sensor face. That is the gap to the package face, not to the sensing element inside it. The carriage (65, spacer 68 and front 69) hangs on two identical printed spiral diaphragms 20 mm apart, clamped as one stack by a brass M2 × 30 screw. Brass keeps steel away from the magnet. There is no sliding guide bearing in the sensing path.

Each diaphragm has three arms, 240° sweep, 0.8 mm thick (four 0.2 mm layers) and 1.0 mm wide, between a 1.6 mm rim (Ø16–19 mm) and a 1.6 mm hub (Ø3.2–7.2 mm). Alternative pairs have 0.8 and 1.2 mm arms. Rims sit in grooves in the barrel; hubs clamp to the carriage.

Compression is limited to 2.0 mm and extension to 0.6 mm by the stop collar on the carriage front. A key on the collar rides in a slot, so twisting the filament cartridge loads the shell instead of the springs. After stop contact, extra tip force bypasses the springs into the shell; the Hall signal then cannot measure the total applied force. The stop is not a calibrated force limiter.

The estimated field runs from about 17 mT at rest to 50 mT at the compression stop, inside the 49E's typical ±65 mT linear range; see [wiring and calibration](WIRING_AND_CALIBRATION.md#sensing-resolution) for what that means for resolution.

## Joint and plug

The handle halves end in a tapered nose, from the 46 mm grip to Ø27.2 mm at the joint face. Every head has the same rear: a Ø20.4 mm spigot with three lugs and a shroud around its male plug pins. One lug is 40° wide and two are 30°, so the head enters at only one angle. The head pushes in through three axial entry slots and twists 35° into circumferential channels. Thinnest printed skin is 1.76 mm over the channels in the nose and 1.39 mm over the front diaphragm groove in the head.

The plug is a standard 2.54 mm 1 × 4 Dupont pair. In the handle, the female housing is glued into plug carrier 60, a disc captured in a groove in the nose that can turn 35°. A tab stops it at the entry angle (−35.75°) and 1.5° past the locked angle. As a head goes in, two posts on the carrier enter slots in the head's shroud 8.15 mm before home and line the carrier up with the head. At 6.15 mm, a sleeve on the carrier slides into the shroud and centres it. At 5.45 mm, the pins enter the female plug, which they reach 5.45 mm into when home. The carrier then turns with the head, so the pins never twist in the plug. The carrier rests 0.75° past the head's entry angle, inside the 1° of slot clearance on each side.

## Preliminary sizing, not performance

`source/spiral_flexure.py` models one arm as beam elements carrying bending and torsion out of plane, clamped at the rim and guided (no tilt) at the hub. The total stiffness is six arms (three per diaphragm, two diaphragms) in parallel. For a straight arm the model matches the textbook `k = 12 E I / L³` exactly. The calculation uses **assumed** E values from 1200 to 3500 MPa to show sensitivity; they are not a certified property range for a selected filament.

| Arm width | k at E 1200 / 2500 MPa | µm per gf at E 2500 | gf at the 2 mm stop, E 1200 / 2500 | Peak strain at the stop |
|---|---|---|---|---|
| 0.8 mm (72) | 0.23 / 0.48 N/mm | 20.5 | 47 / 98 | 0.36 % |
| **1.0 mm (66, 67)** | 0.34 / 0.71 N/mm | 13.9 | 69 / 144 | 0.40 % |
| 1.2 mm (73) | 0.46 / 0.95 N/mm | 10.3 | 93 / 194 | 0.43 % |

Full table: [`flexure_sizing.json`](../validation/flexure_sizing.json). At an assumed E of 1200 MPa the baseline pair reaches the stop at about 69 gf, so **75 gf is not assured with the 1.0 mm pair**. The stiffer pair is supplied so measured stiffness and travel can guide selection. A wider arm also reduces the displacement produced by 1 gf.

The first build is printed in **PETG**, which is roughly 40% less stiff than PLA. At an assumed E of 2000 MPa the baseline 1.0 mm pair reaches 75 gf at about 1.3 mm of travel (115 gf at the 2.0 mm stop) and moves about 17 µm per gram-force. The 0.8 mm pair only just reaches 75 gf before the stop (78 gf), so it is unlikely to suit PETG. These are still assumed values; measure the springs you print.

Peak strain is about a third of the earlier flat cassette's, because each arm is long (about 24 mm of arc) for its travel. The model ignores fillets (the arm roots are sharp; see open items), print variation, creep and tilt. It is not a fatigue, yield, creep or service-life qualification.

Printed flexure stages are feasible, as demonstrated in [Sharkey et al., 2016](https://arxiv.org/abs/1509.05394). That work does not validate this design. Plastic creep and physical aging remain relevant for PETG as for PLA, including below the glass-transition temperature; see [Fischbach and Weinberg, 2023](https://arxiv.org/abs/2302.11240). Use measured dwell, recovery and repeated-cycle data to evaluate the springs, especially before claiming 1 gf capability.

## CAD checks and their limits

- `geometry_build.json`: each modelled object is a valid, closed single solid.
- `export_validation.json`: each printable STL is closed, connected, without detected self-intersections or non-manifold edges, at Z≈0, and agrees with its STEP volume within 1%.
- `assembly_checks.json`:
  - no unexpected overlaps in the pressure or the vibration configuration;
  - every shell screw threads into one half and seats its head on the other, including the handle's heel screws, which go in from below;
  - the upper handle half lowers straight onto the assembled lower half without touching the ESP32 or its tray;
  - the ESP32's soldered header pins, where they hang below tray 03, keep at least 0.3 mm from the handle, the tray, the cell and the heel screws (closest today: 0.6 mm to the lower heel screw posts);
  - free carriage travel from −0.55 to +1.95 mm, with contact just past both stops;
  - nothing enters the volume the spiral arms sweep between the stops;
  - cartridge twist and withdrawal;
  - for both heads, a clear path pushing in at the entry angle with the carrier at rest, and twisting to lock with the carrier turning along;
  - the locked head holds when pulled, and the head will not enter at seven wrong angles;
  - the carrier tab stops;
  - the plug engagement order;
  - thinnest skins.
- `electronics_checks.json`: a USB-C plug's metal end passes through each 10 × 4 mm slot into the ESP32 and charger sockets while its grip (up to 12.4 × 6.5 mm) rests clear on the outside, and each socket sits no more than 2 mm behind the surface ([OpenAT Design Guide](https://makersmakingchange.github.io/OpenAT_Design_Guide/Commercial_Components/USB-Connector.html)); nothing covers the display's active area, the motor and driver board fit the vibration head, the four pins line up with the female holes in the same order as the handle wires, and the magnet's estimated field range.
- `plate_validation.json`: millimetre units, non-overlapping placements and archive/XML integrity for geometry-only 180 × 180 mm 3MF plates.
- `flexure_sizing.json`: reproducible beam-model sizing, explicitly unvalidated.

The arm check uses a swept zone, the annulus the arms occupy anywhere between the two stops, not deformed solids. The carriage is checked as a rigid body moving along the axis; real tilt or side load is not modelled. Thread engagement for screws into plastic pilots is accepted as an intended overlap.

No physical print, slicer toolpath, stress analysis, fatigue test, force calibration, magnetic-field simulation, drop test, sealing or cleaning validation has been performed. The printed springs are intended for room-temperature bench experiments. The exposed nylon reference is not a calibrated consumable.

## Open items

- **Joint detent.** Nothing holds a head at the locked angle except friction, and the 0.4 mm of axial play in the channels (0.2 mm each side) is not taken up. A small printed bump in each channel would do both; test it on coupons 53/54 first.
- **Carrier detent.** With no head fitted, the carrier can be turned off its rest stop by hand; the next head then stops 8 mm short. A light detent at the rest stop would fix this.
- **Diaphragm rims.** Add crush ribs in the grooves if the rims rattle, and 0.4–0.5 mm root fillets on the arms once a fillet builds cleanly for all three widths (FreeCAD fails on the 0.8 and 1.0 mm arms today).
- **Shroud arch.** The Ø17.2 mm bore in the head's rear is a round arch when printed split-face down; it may need support inside.
- **Plug parts.** Measure a real female housing and male header and update `female_body` and `header_body_x` in `head_geometry.py`. Dupont contacts are rated for tens to a few hundred cycles.
- **ESP32 header pins.** The pin length below the board (8.5 mm), the row spacing (25.4 mm) and the first pin's distance from the USB-C end (2.5 mm) are standard header values, not measurements. Measure them, edit `controller.header` in `purchased_parts.json` and rebuild. The first two pins pass the lower heel screw posts with 0.6 mm; if the rows are more than about 1 mm further apart, notch the posts.
- **Moving mass.** About 3 g including magnets and screw, giving roughly a 3 gf change with orientation before taring.

## Rebuilding and checking

The FreeCAD file contains named solids and groups, not a fully constrained sketch history. Construction is reproducible through `source/build_model.py`. All head, nose and plug geometry, with its dimensions, is in `source/head_geometry.py` (the `J` table at the top). The build reuses the handle and tray geometry in `source/retained/` and cuts the handle at X122 to fit the new nose. It removes exports of parts that no longer exist.

Use FreeCAD's bundled Python (`/Applications/FreeCAD.app/Contents/Resources/bin/python`) for `build_model.py`, `check_assembly.py`, `validate_exports.py`, `check_electronics.py`, `check_changes.py` and `package_plates.py`. Use ordinary Python with numpy for `calculate_flexure.py`, ordinary Python for `package_release.py`, and background Blender for `render_review.py`:

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P hardware/source/render_review.py
```

Run the checks again after geometry changes. Recalibrate after changing the diaphragms, printer process, magnet, sensor, hardware, cartridge or wiring.

`check_changes.py [REF]` compares every part in the current FreeCAD model with the model at a Git commit or tag, by symmetric-difference volume. It reports changed, unchanged, new and removed parts and the key head dimensions. With no argument it compares against `HEAD`, which lists uncommitted CAD edits. For refs before the move to `hardware/`, pass the old paths, for example:

```sh
check_changes.py design-r07 revisions/R07/cad/SoleSense_R07.FCStd revisions/R07/source/assembly_manifest.json
```

Compared with the box-head design it replaces, the slim-head change removes the box head (adaptor 41, chassis 42, cover 43, carriage 44, magnet retainer 46, Hall mount 47, cartridges 48/49, knobs 50/51, bridge 55, inlay 56, cassettes 57–59), the collar (32, 33, 40), the old vibration head (10, 11, 37), the old coupons 38, 39 and 53 (the number 53 now names the joint socket coupon) and the unfinished spring-contact parts (06 and the pads). It changes handle halves 01/02 and coupon 52, and moves the sensor, magnet and motor references. It adds the plug carrier 60, the pressure head 61–71, the alternative diaphragms 72/73, the vibration head 74–77 and joint coupons 53/54, with their hardware.
