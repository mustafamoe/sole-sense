# Wiring and calibration

Pin choices below are the reference wiring for firmware. Signal levels are all 3.3 V; only the boost output and the ESP32 board's 5 V pin carry 5 V.

## Power

```text
18650 + ──► TP4056 B+          TP4056 OUT+ ──► slide switch ──► TPS61088 VIN
18650 − ──► TP4056 B−          TP4056 OUT− ─────────────────► TPS61088 GND
                               TPS61088 VOUT (5 V) ──► ESP32 5V/VIN pin
                               TPS61088 GND ─────────► ESP32 GND
ESP32 3V3 pin ──► display, microSD, head plug pin 1 (Hall sensor or motor)
```

- **Set the boost module to 5 V before connecting the ESP32.** Bridge its 5 V jumper pad, power VIN from the charger output and measure VOUT with a meter. The seller ships it in low-current PFM mode; leave it that way.
- The TP4056 board charges through its own USB-C port in the side pod with the switch on or off. Its DW01 circuit gives over-discharge and over-current protection, so no separate protection board is fitted.
- The slide switch carries the full battery current (about 0.3–0.5 A with Wi-Fi off). Keep Wi-Fi off in normal use; check the switch's current rating if you enable it.
- **Switch the device off before plugging USB into the ESP32's heel port.** Many of these boards connect USB 5 V to the 5V pin through only a diode; with the boost running, both sources would meet on that pin. Check your board for a diode between USB VBUS and the 5V pin before programming with the switch on.

## ESP32 pin map

| Function | ESP32 pin | Other end |
|---|---|---|
| Display SDA | GPIO21 | OLED SDA |
| Display SCL | GPIO22 | OLED SCL |
| microSD CS | GPIO5 | SD CS |
| microSD SCK | GPIO18 | SD CLK |
| microSD MISO | GPIO19 | SD MISO (DO) |
| microSD MOSI | GPIO23 | SD MOSI (DI) |
| Hall output / head ID | GPIO34 (ADC1, input only) | Head plug pin 3 |
| Motor gate | GPIO25 | Head plug pin 4 |
| Button | GPIO27, internal pull-up | Tactile switch to GND |
| Battery monitor (optional) | GPIO35 (ADC1, input only) | Midpoint of 100 kΩ / 100 kΩ divider from switched battery + to GND |
| 3.3 V | 3V3 | Display VCC, microSD 3V3, head plug pin 1 |
| Ground | GND | Head plug pin 2 |
| Ground | GND | All grounds |

GPIO5 is a boot strapping pin; the microSD module's pull-up keeps it high at reset. Use only ADC1 pins (GPIO32–39) for analogue inputs, because ADC2 is unavailable while Wi-Fi runs.

## Head plug

The joint has a 4-pin plug built in: standard 2.54 mm Dupont parts. In the handle, the female end of a 4-way female–male jumper is glued into plug carrier 60, a disc in the nose that turns with the head. Each head has a 4-pin male header in its plug holder, pins pointing back inside a short protective tube (the shroud). The pins meet the plug as the head goes in, and the disc turns with the head as it locks, so the pins never twist inside the plug. Pin numbers are the same as the earlier hand-plugged harness, so firmware that refers to harness pins 1–4 still applies.

| Pin | Signal | Pressure head | Vibration head |
|---|---|---|---|
| 1 | 3V3 | 49E VCC | Motor + and driver supply |
| 2 | GND | 49E GND | Driver source, ID resistor |
| 3 | HALL_OUT | 49E OUT | 10 kΩ to GND (head ID) |
| 4 | MOTOR_GATE | Not connected | MOSFET gate via 100 Ω |

Pin 1 is at the bottom (the lower-half side) in both the handle and the heads. Firmware can tell the heads apart from pin 3: the 49E sits near 1.2–2.1 V (half supply plus the magnet's field), while the vibration head's resistor holds it near 0 V. With no head fitted, pin 3 floats; firmware should treat that as “no head”.

**Handle end.** Solder a 100 nF capacitor across wires 1 and 2 just behind the female housing; it decouples whichever head is fitted. Leave about 20 mm of slack between wire clamp 14 and the carrier so the disc can turn 35°. Optional low-pass for the Hall signal, also in the handle: wire 3 → 4.7 kΩ → GPIO34, with 2.2 µF from GPIO34 to GND, about 15 Hz. Calibrate with the filter installed.

**Pressure head.** The 49E's branded flat face points at the magnet; with that face toward you and leads down, the pins are VCC, GND, OUT from left to right (check the datasheet for your exact part). Its leads solder straight to the short ends of header pins 1–3 in the small pocket behind the Hall puck. Nothing else goes in the head.

**Vibration head.** Build the driver on a 20 × 10 mm perfboard, parts on one side and no taller than 4 mm: plug pin 4 → 100 Ω → MOSFET gate, 100 kΩ gate to GND, source to GND, drain to motor −, motor + to 3V3, and a 1N5819 across the motor (cathode to 3V3) with 100 nF in parallel. Put the 10 kΩ head-ID resistor from pin 3 to pin 2. Four short wires run from the header through the slot behind the plug holder to the board. The motor is rated 3.0 V (2.3–4.0 V), 80 mA running and 120 mA starting, so the ESP32's 3.3 V rail drives it directly. Never connect it to the raw battery: a full cell reaches 4.2 V.

**Wear.** Dupont contacts are rated for tens to a few hundred plug cycles. If a head starts reading intermittently, replace the female end first; it is the cheap part.

## Sensing resolution

At the nominal 5.0 mm gap, the estimated field from two Ø3 × 2 mm discs rises from about 17 mT at rest to 50 mT at the 2.0 mm stop ([`electronics_checks.json`](../validation/electronics_checks.json); assumes N35, which is not confirmed). A 49E at 3.3 V gives roughly 9 mV/mT, so the full travel spans about 0.3 V. That stays inside the 49E's linear range and the ESP32 ADC's useful 0.15–2.45 V window at 11 dB attenuation.

The ESP32 ADC is nonlinear and noisy. Use `analogReadMilliVolts`-style calibrated readings, average many samples, and calibrate against force directly rather than trusting volts. With the baseline 1.0 mm diaphragms, 1 gf moves the magnet only about 0.014–0.029 mm, depending on the real stiffness of the print ([`flexure_sizing.json`](../validation/flexure_sizing.json)): around 1–2.5 mV. That is at the edge of what averaged ESP32 readings resolve. If 1 gf matters, add the optional ADS1115.

The gap is set by the length of Hall puck 64. To try a different gap, change `hall_face_x` in `source/head_geometry.py`, rebuild and print a new puck. A smaller gap raises sensitivity but brings the stop closer to the 49E's linear limit. If you use different magnets, update `purchased_parts.json` and rebuild; the electronics check reports the new field range.

No wire or adhesive may touch the moving carriage or the diaphragm arms. The sensor sits on fixed structure and its leads go straight back to the plug. Keep the vibration motor off while evaluating the pressure signal.

## Calibration sequence

1. Fit rigid **bench calibration tip 71** in place of the filament cartridge. Hold the device in the orientation in which it will be calibrated. Confirm the carriage returns freely and rests away from both stops.
2. Power the circuit and let the baseline settle. Confirm the output is within the ADC/sensor rails and changes smoothly with gentle load. A saturated or flat signal is not a valid measurement. The output should stay between about 1.2 and 2.2 V across the full travel. If it does not, check the magnet stack's polarity and the puck length before going further.
3. Use a suitable checked balance and a steady fixture. Press the broad calibration pad axially on the balance. Increase load gradually while watching travel. Log the actual balance reading and raw Hall signal together at **0, 1, 2, 5, 10, 20, 50 and 75 gf**, first loading and then unloading, but only while clearly below the stop and within the sensor range. If a target reaches the stop, record it as unavailable; do not force it. Fit the stiffer 1.2 mm diaphragm pair 73 and recalibrate if needed. Repeat at least five cycles. These are test points, not a safety limit for a person.
4. Fit a monotonic lookup table or interpolation from the measured sensor signal to force. Magnetic field varies nonlinearly with distance, and the printed diaphragms will differ from the simple beam estimate. A single voltage-per-gram multiplier is not assumed.
5. At a load comfortably below the stop, record a 30-second hold and at least 60 seconds of unloaded recovery. Repeat at a second load. Log continuing drift and return-to-zero; these intervals are exploratory tests, not a qualified duty cycle. Repeat a set of at least 20 gentle loading cycles and inspect the arms for cracks or permanent set. Longer-term fatigue and aging remain untested.
6. Check intermediate loads that were not used to fit the table. Record error, repeatability, loading/unloading difference, return-to-zero, drift and settling time. Assess the 1 gf signal against the measured noise and zero drift; do not round a noisy output to imply accuracy.
7. Recheck after rotating the device, refitting the head, replacing the cartridge, changing temperature, or reassembling the head or replacing a diaphragm pair. Moving-part weight changes the baseline with orientation. Zero in the measurement orientation; reorienting while in contact can invalidate that zero.
8. Repeat the force checks with the actual filament cartridge and intended contact geometry. A filament that buckles at a low force cannot automatically deliver 75 gf. Its diameter, free length, material, end condition and conditioning require separate characterization.

The mechanical stops divert further load into the housing after contact. Beyond a stop, the Hall signal no longer represents the total applied tip force. The application must reject readings near/at the stop or when the signal saturates. A stop protects travel; it is not a calibrated force limiter.

`calibration_log_template.csv` is provided for bench notes. No coefficients, accuracy specification or clinical thresholds are preloaded. The first build is for inanimate test fixtures and reference loads; patient-contact suitability and hygiene have not been established.

## Printed-diaphragm records

Record the diaphragm pair and arm width, print date, filament brand and lot, printer, nozzle, layer height, measured arm width, temperature, orientation, loading rate and dwell time. Repeat zero and reference-load checks after rest and on later days. Store the head unloaded. Reassembling the head or replacing a diaphragm requires calibration again. A display that resolves 1 gf is not evidence that the mechanism measures it accurately.
