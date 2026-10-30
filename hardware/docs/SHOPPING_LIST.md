# Parts list

The design is fitted to the electronics already bought. Their dimensions, and where each number came from, are in [`source/purchased_parts.json`](../source/purchased_parts.json). Parts marked *photo estimate* there should be measured before printing; edit the file and rebuild the CAD if they differ.

## Parts on hand

| Qty used | Part | Used for |
|---|---|---|
| 1 | ESP32-WROOM-32 development board, 38 pins, USB-C | Controller. Headers are not soldered; wires solder straight to the pin holes. |
| 1 | 0.96 in SSD1306 I2C OLED, GME12864-13, 4 pins | Display |
| 1 | TP4056 USB-C charger with protection (HiLetgo, HW-373) | Charging and battery protection. Its DW01 protection replaces the separate protection board the earlier design needed. |
| 1 | TPS61088 boost module (EC Buying) | Battery to 5 V for the ESP32 board. Set the 5 V jumper and measure the output before connecting anything. |
| 1 | Mini microSD SPI module, 3.3 V, plus SanDisk 32 GB card | Measurement logging |
| 1 fitted, spares | 49E linear Hall sensor, TO-92S | Pressure-head displacement sensor |
| 2 per head | Small neodymium disc magnets, about Ø3 × 2 mm (**measure**) | Stacked in magnet holder 46 |
| 1 | Fafeicy 10 × 2 mm vibration motor, 3 V | Vibration head |
| — | M2–M5 button-head screw kit with nuts and washers | Almost every fastener; see below |

## Still to buy

| Qty | Part | Notes |
|---|---|---|
| 1 | **18650 Li-ion cell with solder tabs** | Ø18.6 × 67 mm saddle in the lower handle. Tabs avoid soldering to the cell body. |
| 1 | Slide switch, SS12D00G3 style, 0.5 A | Heel power switch between charger output and boost input |
| 1 | 6 × 6 × 5 mm through-hole tactile switch | Top button |
| 6 | **M3 heat-set inserts**, ≤4 mm long, for a 4.1 mm bore | Lower handle screw seats. Test one in coupon 52's 4.1 mm hole first. |
| 4 | **M3 × 35 socket-cap screws** | Head cover, from underneath. Two also hold the assembly bridge. |
| 2 | **M2 × 25 screws** | Collar half through-bolts; nuts come from the kit |
| 1 each | AO3400A N-MOSFET (SOT-23 on a small adapter) or 2N7000, 1N5819 Schottky diode, 100 Ω, 100 kΩ and 10 kΩ resistors, small perfboard ≤ 20 × 10 mm | Vibration-head motor driver and head ID |
| 2 | 100 nF ceramic capacitors | Hall sensor and motor decoupling |
| — | 26–28 AWG silicone wire, a 4-way female–male Dupont jumper (≥ 20 cm), heat-shrink, 2.5 mm cable ties, thin double-sided foam tape | Harness, board straps, display face |

Optional: an **ADS1115** ADC breakout for finer force resolution than the ESP32's own ADC (no internal mount yet), and two 100 kΩ resistors for a battery-voltage divider.

## Fasteners

All screws are from the kit (button head, 10.9 alloy steel) unless marked **buy**. Lengths are below the head.

| Qty | Fastener | Where |
|---|---|---|
| 4 | M2 × 8 | Flexure cassette: 2 fixed-rail screws from above, 2 moving-rail screws from below |
| 2 | M2 × 12 | Magnet holder 46 |
| 1 | M2 × 12 | Cartridge lock |
| 7 | M2 nuts | 2 + 2 cassette, 2 magnet holder, 1 cartridge lock |
| 4 | M3 × 8 | Joint adaptor 41 (button heads are required in its counterbores) |
| 2 | M3 × 8 | Sensor mount 47; the tips finish flush with the chassis underside |
| 1 | M3 × 20 | Service lock pin; knob 50 bonds over its head |
| 4 | **M3 × 35 socket cap (buy)** | Head cover |
| 14 | M3 nuts | 4 adaptor, 4 cover, 2 sensor mount, 1 service lock in the cover, 3 spare for the bridge |
| 6 | M3 × 16 | Handle halves into the heat-set inserts |
| 2 | M2 × 8 | Display retainer 30, threading into printed bosses |
| 4 | M2 × 8 | Boost shelf 20 into the microSD tray columns |
| 2 | M2 × 8 | Button platform 29 |
| 2 | M2 × 8 | Wire clamp 14 |
| 1 | M2 × 8 + M2 washer | Collar safety slider 32; snug only, so the slider still slides |
| 2 | **M2 × 25 (buy)** + 2 M2 nuts | Collar halves 33/40 |
| 3 | M3 × 8 | Vibration dome cap 11 into the body's 2.5 mm pilots (thread-forming; check grip on a test print) |

M2 holes in printed parts marked as pilots (1.6–1.7 mm) are for screws threading directly into PLA. Drive them gently and stop when snug.

The kit screws are steel. Near the magnet they slightly shape its field and attract it, so calibrate with the final screws installed and do not swap them for a different material afterwards.
