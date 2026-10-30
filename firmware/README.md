# SoleSense firmware

Reserved for device firmware. **No firmware is implemented yet.**

Target board: ESP32-WROOM-32 development board (38 pins). The reference pin map, power notes and head harness are in [wiring and calibration](../hardware/docs/WIRING_AND_CALIBRATION.md#esp32-pin-map). Program it through the USB-C opening in the handle heel with the power switch off.

Initial tasks:

- Choose the toolchain (Arduino-ESP32 or ESP-IDF).
- Read the Hall sensor on GPIO34 (ADC1) with averaging, and log raw samples to the microSD card.
- Detect the fitted head from the GPIO34 level.
- Add tare and calibration storage, with explicit force units.
- Display readings and calibration state on the 0.96 in SSD1306 (I2C, GPIO21/22).
- Implement vibration control and head handling once the electrical interfaces are defined.

Add source code and build instructions here once the board and development framework are selected. Sensor resolution and target-force accuracy must be established by measurements of the complete assembly.
