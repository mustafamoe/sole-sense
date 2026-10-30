# Print and assemble SoleSense

The device is a handle holding the electronics, plus two interchangeable heads: the magnetic pressure head and the vibration head. Parts and screws are listed in the [parts list](SHOPPING_LIST.md); wiring is in [wiring and calibration](WIRING_AND_CALIBRATION.md).

In the pressure head, use chassis **42**, carriage **44**, bridge **55** and one flexure cassette: **57 = 0.8 mm beams**, **58 = 1.0 mm**, or **59 = 1.2 mm**. Adaptor 41, cover 43, magnet retainer 46, Hall mount 47, cartridges 48/49 and inlay 56 are unchanged from the metal-leaf design. Do not fit the old leaf clamps or metal leaves.

## Print first

The starting assumption is PLA, a 0.4 mm nozzle and 0.20 mm layers at room temperature. The actual printer and filament are still unknown. Files are millimetres at 100% scale. The 3MF plates contain geometry only; no temperature, supports or printer profile is preselected.

Print hardware coupon 52, receiver coupon 53, cartridge 48 and cassette 57 before the large enclosure. Two thicker full cassettes are supplied for comparison. All three have the same mounting holes.

- Check M2/M3 clearance holes and nut pockets with the kit screws and nuts. Coupon hole diameters are 2.2, 2.4, 3.2 and 3.4 mm; hex pockets are AF4.5 and AF5.8.
- Check that your stacked magnets drop into the coupon's magnet pocket (same size as holder 46) and that a 49E sits in the TO-92 pocket. If the magnets do not fit, measure them, update `source/purchased_parts.json` and rebuild before printing more.
- Test the cartridge's 30° locking movement and radial M2 lock in receiver coupon 53.
- Print the cassette **flat as supplied**, with its 43 × 35.4 mm outline on the bed and 2.4 mm height. Use 100% solid fill; keep supports off. Inspect the layer preview: both baseline beams must have continuous bonded extrusion paths, approximately two 0.4 mm roads across their width, with no gaps or deleted thin walls. Adaptive-width paths are acceptable if continuous. Do not assume a two-wall setting guarantees this.
- Avoid a brim that fuses to the beams; if a brim is needed, use it on the thick rails only. Keep the seam away from the flexible spans and root transitions where possible. Do not sand the beam thickness to tune stiffness. Clear strings without nicking the beams.
- Check for cracks, layer separation, uneven beam width or an initially bowed cassette. Reject defective prints and record the filament, printer and settings.

Increasing beam width changes stiffness strongly. The three sizes are **not 1/10/75 gf grades**. Install only one cassette and calibrate that actual assembly. Replacing a cassette invalidates its old calibration.

## Print the housing and remaining parts

The individual STLs are already oriented with their lowest point at Z=0. Suggested starting settings are 4 walls, 5 top/bottom layers and 35–40% infill for the shell/adaptor; solid fill for carriage, cartridges, retainer, knobs and cassette. These settings have not been physically tested.

Chassis 42 prints open upward. Cover 43 prints crown upward and needs accessible underside support. Carriage 44 is supplied nose-down and needs supports under shoulders and mounting features, including support that starts on the model where necessary. Review pocket roofs and support removal access in the slicer. Keep cassette mating faces and cartridge tracks flat and clear. Do not scale the complete assembly to fix a local fit.

The numbered 3MF plates use a 180 × 180 mm layout envelope. Re-arrange for the actual machine. “Print First” contains tolerance parts and flexure alternatives; “Magnetic Head” contains the pressure head; “Retained Handle” holds the handle, trays, display retainer, collar and vibration head. Lower handle 01 prints open side up. Upper handle 02 is exported dome-up and needs support inside, including under the display pod roof; reorient it in the slicer if your printer does better that way.

## Assemble

Use small hand tools, tighten gently and evenly, and stop before crushing the plastic. Screw lengths are measured below the head. Brass fasteners near the magnet are preferred; changing magnetic hardware requires recalibration.

1. **Prepare chassis and cover.** Clear support residue. Fit four M3 adaptor nuts, two M3 sensor-mount nuts and two M2 cassette nuts into their underside/rear pockets. The two cassette nuts sit in deep underside pockets; a small adhesive tack can retain them while assembling. Let it cure. Join adaptor 41 with four M3 × 8 button-head screws. Socket-cap heads do not fit those adaptor counterbores.
2. **Prepare the carriage outside the housing.** Insert two M2 nuts into the side slots of the new downward posts. Insert two more M2 nuts for the magnet holder. Stack two disc magnets (they snap together with matching polarity), glue the stack into the nose of holder 46 flush with its face, and let it cure. Push the holder's spigot into the carriage's magnet pocket and fit two M2 × 12 screws. Keep the magnet polarity fixed.
3. **Attach the moving cassette rail.** Put the wide moving rail against the bottoms of the two carriage posts. Its holes are at X188 and X215 in the CAD. Insert **two M2 × 8 screws upward from underneath the cassette** into the post nuts. Their heads remain underneath. The thin beams and opposite fixed rail must remain free of adhesive and damage. The screw heads cannot be reached through the assembled chassis floor, so complete this step outside the housing.
4. **Fit the cartridge lock.** Seat its M2 nut in the receiver's side slot and fit the M2 × 12 screw. Optional knob 51 bonds to its head. Leave the lock loose while inserting the cartridge.
5. **Lower the carriage/cassette assembly into the open chassis.** The narrow fixed rail sits on two pads near the negative-Y wall. Align its holes without bending the cassette into place. The large carriage shoulder must lie between the lower stops.
6. **Use the temporary bridge.** Place three M3 nuts in bridge 55: two mounting nuts and one service-pin nut. Secure it with the two front M3 × 35 cover screws inserted from below. Fit the M3 × 20 service screw into the carriage's shoulder bore. It holds the carriage near neutral, with clearance; do not force the pin. Bridge 55 has a notch for access to the front cassette screw.
7. **Attach the fixed cassette rail.** Insert **two M2 × 8 screws downward from above** into the chassis nuts. Tighten evenly while keeping the cassette flat and unstrained. Remove the service pin, check return, and investigate any bowing or rubbing. The screw heads and nut pockets are designed for standard M2 socket caps and AF4 mm nuts, but actual hardware/print fit must be checked.
8. **Install the Hall sensor.** Solder its insulated leads and the 100 nF capacitor before seating the 49E. Its branded flat face sits at the pocket mouth, facing the magnet. Retain the package with a small adhesive fillet on the back/sides; keep adhesive away from its leads and the moving stage. Mount 47 with two M3 × 8 screws at the middle of the slots, which gives the nominal 5 mm gap. Route the three wires along fixed structure, out through the rear opening, and end them in the female half of the 4-way head connector (pins 1–3).
9. **Replace bridge with cover.** Remove the service screw and the two bridge mounting screws. Set the bridge and its three nuts aside. Fit four M3 cover nuts and one M3 service-pin nut into the cover pockets. Secure cover 43 from below with four M3 × 35 screws. The bridge stays outside the device. Bond optional inlay 56 into its shallow recess.
10. **Test and calibrate.** With the entire service screw removed, use rigid bench cartridge 49 against a checked reference balance. Confirm free return before electrical calibration. Follow the wiring/calibration guide. Do not force the mechanism against its stops.

## Assemble the handle

Do the wiring on the bench first, test it, then fit the boards. Use thin silicone wire and leave enough slack to open the handle.

1. **Inserts.** Heat-set six M3 inserts into the lower handle seats. Let them cool.
2. **Charger and battery.** Solder the 18650 tabs to the TP4056's B+ and B−. Strap the TP4056 to tray 04 and seat the tray in the side pod so its USB-C port meets the side opening. Lay the cell in the lower saddles.
3. **Boost.** Bridge the boost module's 5 V jumper. Wire charger OUT+ through the slide switch to boost VIN, and OUT− to boost GND. Switch on and measure about 5 V at VOUT before going further.
4. **Display, card, controller.** Solder the display, microSD module, button and harness wires to the ESP32 following the [pin map](WIRING_AND_CALIBRATION.md#esp32-pin-map), and boost VOUT/GND to the ESP32's 5V and GND. Power up once on the bench.
5. **microSD and boost shelf.** Strap the microSD module to tray 05 on its rails, card slot facing the front, and set the tray on its supports. Strap the boost module to shelf 20, VIN end toward the heel, and fix the shelf to the tray columns with four M2 × 8.
6. **Controller.** Set the ESP32 on tray 03 with its USB-C end against the two heel stops, strap it through the slots, and set the tray on its supports above the battery.
7. **Upper handle.** Lay the display face-down in the pod, pins toward the slot, and fit retainer 30 with two M2 × 8. Fix button platform 29 (two M2 × 8) and glue the slide switch under the heel slot.
8. **Harness.** Run the four head wires forward through wire clamp 14 (two M2 × 8) and leave about 60 mm of slack beyond it, ending in the male half of the 4-way connector.
9. **Close.** Join the halves with six M3 × 16 into the inserts, checking that no wire is pinched at the seam. A USB-C cable should reach the ESP32 through the heel opening and the charger through the side pod.
10. **Collar.** Assemble collar halves 33 and 40 around the handle shoulders with two M2 × 25 and nuts. Fit safety slider 32 under its rails with one M2 × 8 and a washer, snug enough that it still slides.

## Assemble the vibration head

1. Stick the motor's adhesive face to the bottom of the pocket inside dome cap 11; its leads leave through the slot behind it.
2. Build the driver ([wiring](WIRING_AND_CALIBRATION.md#head-harness)) on a small perfboard and fix it with foam tape in the body's driver space. Add the 10 kΩ head-ID resistor and the female 4-way connector.
3. Close the cap onto body 10 with three M3 × 8, which thread into the 2.5 mm pilots. Check they grip on a test print first.

## Fit a head

Pull the collar slider back 5 mm and turn the collar to its unlocked position. Plug the head connector into the handle harness and tuck the slack into the joint. Push the head onto the pilot, turn the collar 30° to lock it, and push the slider forward. Reverse this to change heads, and always unplug before pulling the head fully away.

## Replace a cassette

Unload the device and disconnect power. Remove the cover, install the bridge/service pin, remove the two top fixed-rail screws, then remove the bridge and lift the carriage/cassette assembly out. Remove the two underside moving-rail screws and install a new cassette. Reassemble, check return and repeat calibration. Never pull on the beams to remove the cassette.

## Change a filament cartridge

With the tip unloaded, install the service screw. Back out the small cartridge lock at least 3 mm, hold the hub, rotate 30° and withdraw. Insert the replacement, rotate back, seat its flange and tighten the lock gently. Remove the entire service screw before measuring and zero again. The nylon reference in CAD remains unrated; use a separately characterized filament.

## First power-up

Charge through the side port until the charger's LED shows full. Switch on: the display should light and the ESP32 should start. Program the ESP32 through the heel port **with the slide switch off** (see the [power notes](WIRING_AND_CALIBRATION.md#power)). With the pressure head fitted, the Hall reading should sit between about 1.2 and 2.2 V and move smoothly when you press the bench cartridge.

## First bench session

Establish print fit, free travel and return-to-zero first. Then measure loading/unloading cycles, dwell drift and sensor response. Stop if a beam cracks, takes a permanent set, rubs the housing or fails to return. Neither a print export nor a clearance check qualifies a plastic spring for accurate force measurement.
