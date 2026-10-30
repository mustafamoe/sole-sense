# Bambu Studio print projects

Printer preset: Bambu Lab A1 mini, 0.4 mm standard nozzle, Textured PEI plate, Bambu PLA Basic. Confirm these match the physical printer and loaded filament before printing. Geometry remains at 100% scale in millimetres.

## Which project to print

| Goal | Project |
| --- | --- |
| All 14 head pieces on one plate, fine finish, least support | [`orientation_optimized/`](orientation_optimized/README.md): `SoleSense_Head_14_Parts_Lower_Support_A1mini_PLA_Fine.3mf`. Bambu estimates 9 h 56 min / 121.20 g, including 7.03 g of support. |
| Fit checks first, then the large parts, fine finish | [`fine_finish/`](fine_finish/README.md): small parts and fit checks, then main head parts; hardware-fit coupon 52 separately |
| Replace chassis 42, Hall mount 47, cartridge 49 and coupon 53 | [`replacement_parts/`](replacement_parts/README.md) |
| Quicker 0.20 mm draft-quality prints | The two projects in this folder, below |

## How the projects are generated

Each project is derived from the one before it, so keep the earlier stages; they are the inputs for rebuilding the later ones.

1. The two 0.20 mm projects in this folder were prepared by hand in Bambu Studio 02.08.02.61.
2. `source/prepare_fine_finish.py` re-exports their meshes from the STEP files at finer tolerance and writes the 0.12 mm projects in `fine_finish/`.
3. `source/pack_fine_head.py` combines those into the one-plate `fine_finish/SoleSense_Complete_Head_14_Parts_A1mini_PLA_Fine.3mf`.
4. `source/optimize_orientation.py` reorients and repacks that plate into `orientation_optimized/`. Prefer its output to the step 3 plate, which needs more support.

Each folder's README gives the exact rebuild command. Re-slice in Bambu Studio after any rebuild.

## 0.20 mm projects

1. **SoleSense_02_Head_Small_and_Fit_Checks_A1mini_PLA.3mf** — 11 objects: small head parts, baseline 0.8 mm flexure cassette, hardware and cartridge receiver fit coupons. Estimated **1 h 8 min / 23.13 g**. Start here; check screw/nut/magnet fits and cartridge fit before the large parts.
2. **SoleSense_01_Head_Large_A1mini_PLA.3mf** — chassis, lid, joint adaptor and moving carriage. Estimated **3 h 47 min / 105.48 g**.

Both layouts sliced successfully without a displayed collision warning.

0.20 mm layers, 4 walls, 5 top/bottom layers, 40% infill for shells. Solid infill overrides for carriage, cartridges, retainer, knobs, bridge and flexure. Automatic tree supports enabled where applicable, including supports starting on the model. Auto brim on ordinary parts.

The cassette is flat, with supports off, no brim, 100% fill, outer walls 30 mm/s and inner walls 50 mm/s. Both beams are present with continuous paths in the inspected first-layer and 2.0 mm previews. Physical bond quality, fatigue, fit and force calibration remain untested.

## All projects

These are editable projects with geometry and settings, not exported printer G-code. Re-slice after reopening or changing settings. No physical print was sent. Allow supports to cool before careful removal, particularly around the carriage. See the [build guide](../hardware/docs/BUILD_GUIDE.md) for assembly and calibration; the head is a bench prototype and the 1/10/75 gf performance has not been validated.
