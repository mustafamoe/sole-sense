# Parts list

The design is fitted to the electronics already bought. Their dimensions, and where each number came from, are in [`source/purchased_parts.json`](../source/purchased_parts.json). Parts marked *photo estimate* there should be measured before printing; edit the file and rebuild the CAD if they differ.

## Parts on hand

| Qty used | Part | Used for |
|---|---|---|
| 1 | ESP32-WROOM-32 development board, 38 pins, USB-C | Controller. Both 19-pin header strips are soldered on, long pins down: they pass through two slots in tray 03, and wires solder to the short pin ends on top. **Measure** how far the pins reach below the board (assumed 8.5 mm), the distance between the two pin rows (assumed 25.4 mm) and from the USB-C end to the nearest pin (assumed 2.5 mm); the slots follow these numbers. Also **measure** how far its USB-C socket sticks out past the board edge (assumed 1.0 mm): the heel stops place the socket from that number. |
| 1 | 0.96 in SSD1306 I2C OLED, GME12864-13, 4 pins | Display |
| 1 | TP4056 USB-C charger with protection (HiLetgo, HW-373) | Charging and battery protection. Its DW01 protection replaces the separate protection board the earlier design needed. |
| 1 | TPS61088 boost module (EC Buying) | Battery to 5 V for the ESP32 board. Set the 5 V jumper and measure the output before connecting anything. |
| 1 | Mini microSD SPI module, 3.3 V, plus SanDisk 32 GB card | Measurement logging |
| 1 fitted, spares | 49E linear Hall sensor, TO-92S | Pressure-head displacement sensor |
| 2 | Small neodymium disc magnets, about Ø3 × 2 mm (**measure**) | Stacked in magnet cap 65 of the pressure head |
| 1 | Fafeicy 10 × 2 mm vibration motor, 3 V | Vibration head |
| — | M2–M5 button-head screw kit with nuts and washers | Almost every fastener; see below |

## Still to buy

| Qty | Part | Notes |
|---|---|---|
| 1 | **18650 Li-ion cell with solder tabs** | Ø18.6 × 67 mm saddle in the lower handle. Tabs avoid soldering to the cell body. |
| 1 | Slide switch, SS12D00G3 style, 0.5 A | Heel power switch between charger output and boost input |
| 1 | 6 × 6 × 5 mm through-hole tactile switch | Top button |
| 6 | **M3 heat-set inserts**, ≤4 mm long, for a 4.1 mm bore | Handle screw seats: four in the lower half (mid-grip and nose), two in the upper half's heel. Test one in coupon 52's 4.1 mm hole first. |
| 1 + 1 | **Brass M2 × 30 screw (cheese or pan head, head no wider than Ø4 mm) and a brass M2 nut** | Clamps the pressure head's moving carriage. Brass because it passes close to the magnet. |
| 1 each | AO3400A N-MOSFET (SOT-23 on a small adapter) or 2N7000, 1N5819 Schottky diode, 100 Ω, 100 kΩ and 10 kΩ resistors, small perfboard ≤ 20 × 10 mm | Vibration-head motor driver and head ID |
| 2 | 100 nF ceramic capacitors | Hall sensor and motor decoupling |
| 1 pack | **4-way female–male Dupont jumpers** (≥ 20 cm), or one jumper plus a 2.54 mm male pin-header strip | The built-in head plug: the female end goes in the handle, one male end (or 4 header pins) in each head |
| — | 26–28 AWG silicone wire, heat-shrink, 2.5 mm cable ties, thin double-sided foam tape | Handle wiring, board straps, display face |

Optional: an **ADS1115** ADC breakout for finer force resolution than the ESP32's own ADC (no internal mount yet), and two 100 kΩ resistors for a battery-voltage divider.

## Fasteners

All screws are from the kit (button head, 10.9 alloy steel) unless marked **buy**. Lengths are below the head.

| Qty | Fastener | Where |
|---|---|---|
| 4 | M2 × 8 | Pressure head shells, rear and front pairs, from below |
| 2 | M2 × 12 | Pressure head shells, middle pair, from below |
| 1 + 1 | **Brass M2 × 30 + brass M2 nut (buy)** | Pressure head carriage stack |
| 2 | M2 × 8 | Vibration head shells, rear pair |
| 2 | M2 × 12 | Vibration head shells, front pair |
| 6 | M3 × 16 | Handle halves: four from above into the lower inserts (mid-grip and nose), two from below into the upper half's heel inserts |
| 2 | M2 × 8 | Display retainer 30, threading into printed bosses |
| 4 | M2 × 8 | Boost shelf 20 into the microSD tray columns |
| 2 | M2 × 8 | Button platform 29 |
| 2 | M2 × 8 | Wire clamp 14 |

The head shell screws thread straight into 1.6 mm printed pilots in the upper shell; their heads sit recessed in the lower shell. Drive them gently and stop when snug. The joint itself needs no fasteners.

The kit screws are steel. Near the magnet they slightly shape its field and attract it, so calibrate with the final screws installed and do not swap them for a different material afterwards.
