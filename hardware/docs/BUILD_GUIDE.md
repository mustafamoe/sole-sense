# Print and assemble SoleSense

The device is a handle holding the electronics, plus two interchangeable slim heads: the magnetic pressure head and the vibration head. A head pushes into the handle's nose at one angle and twists 35° to lock. A 4-pin plug built into the joint connects as it locks, so there is no cable to plug in by hand. Parts and screws are listed in the [parts list](SHOPPING_LIST.md); wiring is in [wiring and calibration](WIRING_AND_CALIBRATION.md).

| Where | Printed parts |
|---|---|
| Handle | 01 lower half and 02 upper half (both include the nose), 03 controller tray, 04 charger tray, 05 microSD tray, 12 button cap, 14 wire clamp, 20 boost shelf, 29 button platform, 30 display retainer, **60 plug carrier** |
| Pressure head | 61 upper shell, 62 lower shell, 63 plug holder, 64 Hall puck, 65 magnet cap, **66 and 67 spiral diaphragms**, 68 carriage spacer, 69 carriage front, 70 filament cartridge; 71 bench calibration tip |
| Vibration head | 74 upper shell, 75 lower shell, 76 plug holder, 77 dome cap |
| Print first | 52 hardware coupon, 53 joint socket coupon, 54 joint spigot coupon, the two diaphragms, and the alternative diaphragm pairs 72 (0.8 mm arms) and 73 (1.2 mm arms) |

## Print first

The first build is printed in PETG with a 0.4 mm nozzle and 0.20 mm layers; [prepared Bambu Studio projects](../../printing/README.md) are set up for a Bambu Lab X1E with Bambu PETG HF; [print settings](../../printing/PRINT_SETTINGS.md). Files are millimetres at 100% scale and already oriented with their lowest point at Z=0. The 3MF plates contain geometry only; no temperature, supports or printer profile is preselected.

- **Coupon 52** checks the small fits. Holes left to right: 1.6 mm (M2 screw threading into plastic), 2.2 mm (M2 clearance), 3.4 mm (M3 clearance), 4.1 mm (M3 heat-set insert, 4.2 mm deep). Then the magnet pocket (same as part 65), the 49E pocket (same as part 64), the brass-nut hex pocket, the slot for the 4-pin male header (as in parts 63/76) and the slot for the female plug housing (as in part 60). Your magnets must drop into the magnet pocket and a 49E must sit in its pocket. If not, measure them, update `source/purchased_parts.json` and rebuild before printing more.
- **Coupons 53 and 54** are the front of the handle nose and the rear of a head. Push 54 into 53 at the one angle where its three lugs line up with the three entry slots, then twist it 35° counter-clockwise (looking at the front of 54). It should turn smoothly, hold when pulled, and come out only after twisting back. If it is tight, note how much and adjust before printing the handle.
- **Diaphragms.** Print them flat as supplied, arms on the bed, 100% solid, no supports, no brim touching the arms. Each arm must be continuous extrusion lines along the whole spiral: check the slicer's layer preview for gaps or dropped thin walls in all four 0.2 mm layers. Do not sand or trim the arms to tune them. Reject a diaphragm with a crack, a gap, a bowed rim or arms that sag out of plane. Record the filament, printer and settings.

The three arm widths are **not 1/10/75 gf grades**. The 1.0 mm pair (66 and 67) is the baseline; 72 is softer and 73 stiffer. Fit one matched pair and calibrate that actual assembly. Changing the pair invalidates the calibration.

## Print the remaining parts

Suggested starting settings are 4 walls, 5 top/bottom layers and 35–40% infill for the handle and head shells, and solid fill for the small head parts, the cartridge and the plug carrier. These settings have not been physically tested.

- **Head shells** print split face down (the lower halves are supplied turned over). The spring chamber has a pointed roof and needs no support. The plug shroud bore (Ø17.2 mm) and the two diaphragm grooves are round arches that most printers bridge with slight droop. Check the preview: if the shroud arch droops badly, add support inside the shroud only. Clean the grooves so the diaphragm rims sit flat.
- **Carriage front 69** prints tip down. The ledge under its stop collar is a 2.1 mm overhang; most printers manage it without support. Keep both collar faces flat, because they are the travel stops.
- **Plug carrier 60**, **puck 64**, **cartridge 70** and **dome 77** print standing on their rear face, no support.
- **Handle.** Lower half 01 prints open side up. Upper half 02 is exported dome-up and needs support inside, including under the display pod roof; reorient it in the slicer if your printer does better that way. The nose is part of both halves.

The numbered 3MF plates use a 180 × 180 mm layout envelope; rearrange them for the actual machine. Plates are “Print First”, “Pressure Head”, “Vibration Head” and two “Handle” plates. Do not scale the assembly to fix a local fit.

## Assemble the pressure head

Use small hand tools, tighten gently and evenly, and stop before crushing the plastic. Screw lengths are measured below the head.

1. **Magnet cap.** Stack the two disc magnets (they snap together with matching poles) and glue the stack into the rear pocket of magnet cap 65, flush with its face. Press the brass M2 nut into the hex pocket on the front. Let the glue cure.
2. **Carriage stack.** Thread the brass M2 × 30 screw in from the tip end of carriage front 69. Then slide on, in order: diaphragm 67, spacer 68, diaphragm 66 and the magnet cap. The spacer's short bosses centre each diaphragm hub. Tighten until snug only. Hold the rims so the arms are not twisted while tightening, and check that both rims sit square to the screw.
3. **Plug.** Push the 4-pin male header into plug holder 63, long pins pointing back (toward the handle). Pin 1 (3V3) goes at the bottom, on the lower-shell side.
4. **Hall sensor.** Pass the 49E's three leads through the three holes in puck 64, branded flat face forward, until the body sits in the pocket. Trim the leads and solder them to the short ends of the header pins in the gap behind the puck: VCC to pin 1, GND to pin 2, OUT to pin 3. Pin 4 stays empty. Add a small adhesive fillet at the back of the sensor; keep glue off the face.
5. **Lay it in.** Set the plug holder and puck into lower shell 62 together: the holder sits in its groove behind the lip, the puck flange in its recess. Lay the carriage stack in front, with the two diaphragm rims in their two grooves and the key on the stop collar pointing up. Let each rim settle at its natural angle.
6. **Close.** Fit upper shell 61. Screw the halves together from below: M2 × 8 at the rear and front pairs, M2 × 12 at the middle pair. Press the blue tip: it should move about 2 mm and spring back without rubbing.
7. **Filament cartridge.** Glue the 0.9 mm filament into the bore of cartridge 70 with 38 mm left free. Holding the blue tip, push the cartridge in and twist it 30° to lock.

## Assemble the vibration head

1. Push the second male header into plug holder 76, pin 1 at the bottom, as above.
2. Build the driver on a 20 × 10 mm perfboard, parts on one side, no taller than 4 mm ([wiring](WIRING_AND_CALIBRATION.md#head-plug)). Wire the four header pins to it through the slot behind the holder.
3. Stick the motor's adhesive face inside dome 77, against the inside of the dome face, and solder its leads to the board.
4. Lay holder, board (parts up) and dome into lower shell 75. The dome's rib sits in the front groove. Close with upper shell 74: M2 × 8 at the rear pair, M2 × 12 at the front pair.

## Assemble the handle

Do the wiring on the bench first, test it, then fit the boards. Use thin silicone wire and leave enough slack to open the handle.

1. **Inserts.** Heat-set six M3 inserts: four into the lower handle (two mid-grip, two in the nose) and two into the heel seats of the upper handle, from the split face. Let them cool.
2. **Charger and battery.** Solder the 18650 tabs to the TP4056's B+ and B−. Strap the TP4056 to tray 04 and seat the tray in the side pod so its USB-C port meets the side opening. Lay the cell in the lower saddles.
3. **Boost.** Bridge the boost module's 5 V jumper. Wire charger OUT+ through the slide switch to boost VIN, and OUT− to boost GND. Switch on and measure about 5 V at VOUT before going further.
4. **Display, card, controller.** Solder the display, microSD module, button and the four head-plug wires to the short pin ends on top of the ESP32 following the [pin map](WIRING_AND_CALIBRATION.md#esp32-pin-map), and boost VOUT/GND to the ESP32's 5V and GND. Power up once on the bench.
5. **microSD and boost shelf.** Strap the microSD module to tray 05 on its rails, card slot facing the front, and set the tray on its supports. Strap the boost module to shelf 20, VIN end toward the heel, and fix the shelf to the tray columns with four M2 × 8.
6. **Controller.** Lower the ESP32 onto tray 03 so its two rows of header pins drop through the two long slots, USB-C end against the two heel stops. Strap it with a cable tie passed up through the small passage at the outer edge of each slot and over the board, then set the tray on its supports above the battery; the pins hang down beside the cell. Don't plug jumper leads onto the pins underneath: there is no room for them. The socket now sits just behind the heel wall, ready for the slot in the upper half.
7. **Upper handle.** Lay the display face-down in the pod, pins toward the slot, and fit retainer 30 with two M2 × 8. Fix button platform 29 (two M2 × 8) and glue the slide switch under the heel slot.
8. **Head plug.** Cut a 4-way female–male Dupont jumper about 60 mm behind the female housing. Solder the 100 nF capacitor across wires 1 (3V3) and 2 (GND) just behind the housing, and insulate it. Glue the housing into plug carrier 60 with wire 1 at the bottom; its face stands 0.8 mm beyond the end of the carrier's sleeve. Run the wires back through wire clamp 14 (two M2 × 8) to the ESP32. Leave about 20 mm of slack between the clamp and the carrier so the carrier can turn 35°.
9. **Close.** Lay the carrier's disc in the lower half of the nose groove, with its tab in the tab pocket. Lower the upper half straight down: the heel wall behind the port is thinned so it clears the ESP32's socket only on a straight path. Fit four M3 × 16 from above into the lower inserts (two mid-grip, two in the nose), then two M3 × 16 from below at the heel into the upper inserts; their heads sit in recesses low on each side. Check that no wire is pinched at the seam and that the carrier still turns freely through its 35°. A USB-C cable should push fully home into the ESP32 through the 10 × 4 mm heel slot and into the charger through the side-pod slot.

## Fit and remove a head

**Fit.** Looking at the tip, hold the head with its side seam turned 35° clockwise from the handle's seam. Push it straight in: it only enters at this one angle. Twist it 35° counter-clockwise until it stops. The seams now line up and the plug is connected. The four pins meet the plug about 5.5 mm before the head is fully home; the plug disc turns with the head, so the pins never twist in it.

If a head stops about 8 mm short of home, the plug disc has been turned by hand. Push it back clockwise (looking into the socket) to its stop with a pen and try again.

**Remove.** Twist the head 35° clockwise until it stops and pull it straight out. The plug disc goes back to its starting angle with it.

There is no detent yet: a head can loosen if twisted back by accident, and end play in the joint is not taken up (see [engineering notes](ENGINEERING_NOTES.md#open-items)).

## Change a filament cartridge

With the tip unloaded, hold the blue tip and twist the cartridge 30° clockwise (looking at the tip), then pull it out. Holding the tip keeps the twist on the shell's key instead of the springs. Push the new one in and twist it back. Zero again before measuring. The nylon reference in CAD is unrated; use a separately characterized filament.

## Replace a diaphragm pair

Unload the device and remove the head. Remove the six shell screws from below and lift off the upper shell. Lift the carriage stack out, undo the brass screw, and swap in a new matched pair. Reassemble, check free return and repeat calibration. Never pull on the arms.

## First power-up

Charge through the side port until the charger's LED shows full. Switch on: the display should light and the ESP32 should start. Program the ESP32 through the heel port **with the slide switch off** (see the [power notes](WIRING_AND_CALIBRATION.md#power)). With the pressure head fitted and bench tip 71 in place of the cartridge, the Hall reading should sit between about 1.2 and 2.2 V and move smoothly when you press the tip.

## First bench session

Establish print fit, free travel and return-to-zero first. Then measure loading and unloading cycles, dwell drift and sensor response. Stop if an arm cracks, takes a permanent set, rubs the shell or fails to return. Neither a print export nor a clearance check qualifies a plastic spring for accurate force measurement.
