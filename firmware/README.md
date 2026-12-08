# SoleSense firmware

[`solesense_pressure/`](solesense_pressure/solesense_pressure.ino) is bench firmware for the **pressure head**. It reads the 49E Hall sensor, tares, converts to grams-force from a calibration table you measure on a balance, and shows/logs the result. The vibration head is not driven yet: the motor gate (GPIO25) is held low.

Target board: ESP32-WROOM-32 development board (38 pins). Pin map, power notes and head harness: [wiring and calibration](../hardware/docs/WIRING_AND_CALIBRATION.md#esp32-pin-map).

## What it needs

Only the Hall sensor is required: 49E VCC → 3V3, GND → GND, OUT → **GPIO34**. The OLED (I2C, GPIO21/22, address 0x3C) and microSD module (CS GPIO5, SCK 18, MISO 19, MOSI 23) are used if present and skipped if not. Button on GPIO27 to GND is optional.

## Flash it

**Arduino IDE 2:** install the *esp32 by Espressif* boards package (3.x) and the *Adafruit SSD1306* library (it pulls in Adafruit GFX and BusIO). Open `solesense_pressure/solesense_pressure.ino`, choose board **ESP32 Dev Module**, pick the USB serial port, upload.

**arduino-cli:**

```sh
arduino-cli core install esp32:esp32
arduino-cli lib install "Adafruit SSD1306"
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/solesense_pressure
arduino-cli upload  --fqbn esp32:esp32:esp32 -p /dev/cu.usbserial-XXXX firmware/solesense_pressure
arduino-cli monitor -p /dev/cu.usbserial-XXXX -c baudrate=115200
```

In the handle, flash through the heel USB-C port **with the slide switch off** ([why](../hardware/docs/WIRING_AND_CALIBRATION.md#power)). If upload stalls at "Connecting…", hold BOOT until it starts.

## Use it

At power-on it settles for a second, detects the head from the GPIO34 level, and **tares automatically**, so keep the tip unloaded while it boots. Then it streams `dmV:…,gf:…` at 20 Hz, which the Arduino IDE Serial Plotter graphs directly.

Serial monitor at 115200 baud, line ending *Newline*:

| Command | Does |
|---|---|
| `t` | Tare: averages 2 s with no load |
| `p 10` | Adds a calibration point: averages 2 s with the balance reading 10 gf. Repeating the same load averages it in. |
| `l` / `d` / `x` | List / delete the highest point / clear the table |
| `w` | Save the table to flash (survives power-off) |
| `n` | 5 s noise test at the current load, in mV and gf |
| `s` | One status line: head, raw mV, tare, delta, gf, OLED/SD found |
| `r` | Toggle the plotter stream (turn it off to read command output) |
| `g` | Start/stop logging to `/ss_NNNN.csv` on the microSD card |

Button: short press tares; hold 1 s toggles SD logging.

The table maps *change in Hall mV from tare* to gf by straight lines between points; tare is the 0 gf point. It works whichever way round the magnet is. It refuses to convert if the table is not monotonic, and shows `OVER` beyond the largest calibrated load, where the carriage may be on its stop. Readings outside 150–2450 mV are flagged `ADC_RAIL` in the log.

## First bench session

1. Head on the bench, bench cartridge 49 fitted, service screw fully removed. Power up, type `s`. The Hall reading should sit roughly 1200–2200 mV and the head should read `PRESSURE`.
2. Press the pad gently by hand and watch the plotter: `dmV` should move smoothly and return to ~0 when released. If it barely moves, close the sensor gap (mount 47 slots) a little; if it hits the ADC rails, open it. Re-tare after any adjustment.
3. On a balance: `t` unloaded, then load to 1, 2, 5, 10, 20, 50, 75 gf and type `p <reading>` at each, stopping before the carriage reaches its stop. Unload and repeat for five cycles; same-gf points average together. `l` to review, `w` to save.
4. `n` with no load tells you the noise floor in gf. Around 1 gf is at the edge of the ESP32 ADC; see [sensing resolution](../hardware/docs/WIRING_AND_CALIBRATION.md#sensing-resolution).
5. Log the session with `g` and record results in the [calibration log](../hardware/docs/calibration_log_template.csv).

Calibration belongs to one assembly: changing the cassette, magnet, sensor gap, screws or cartridge means `x`, recalibrate and `w`.

## Still to do

- Vibration-head control on GPIO25.
- Battery monitor on GPIO35 (optional divider).
- ADS1115 support if the ESP32 ADC cannot resolve 1 gf.
