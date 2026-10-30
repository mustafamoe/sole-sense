# SoleSense device design — replaceable printed flexure

The magnetic pressure head uses **one flat printed spring cassette**. The cassette combines a fixed rail, two flexible beams and a moving rail. Four M2 × 8 screws attach it to the housing and carriage.

![Inside the pressure head](previews/02_Inside_Head.png)

The handle is fitted to the electronics already bought: an ESP32 board (programmable through a USB-C opening in the heel), a 0.96 in OLED, a TP4056 USB-C charger, a TPS61088 5 V boost module and a microSD module, powered by an 18650 cell. A stack of small disc magnets sits 5 mm from a 49E Hall sensor. Part sizes and their sources are in [`source/purchased_parts.json`](source/purchased_parts.json). The head housing remains **76 × 56 × 44 mm**.

| Task | Files |
|---|---|
| Edit | [FreeCAD model](cad/SoleSense.FCStd) · [CAD-derived Blender review](cad/SoleSense_Review.blend) |
| Inspect in another CAD program | [Head STEP](cad/SoleSense_Magnetic_Head_Assembly.step) · [Device STEP](cad/SoleSense_Pressure_Assembly.step) |
| Print | [Individual STLs](stl/) · [Print-first parts](print_first/) · [Geometry-only 3MF plates](print_plates/) |
| Assemble | [Assembly video](../output/video/SoleSense_Assembly_Guide.mp4) · [Illustrated PDF](../output/pdf/SoleSense_Assembly_Guide.pdf) · [Build guide](docs/BUILD_GUIDE.md) |
| Order parts | [Parts list](docs/SHOPPING_LIST.md): what is on hand, what to buy, every screw |
| Wire and test | [Wiring and calibration](docs/WIRING_AND_CALIBRATION.md) · [Engineering notes](docs/ENGINEERING_NOTES.md) |
| Review checks | [Recorded CAD checks](validation/) · [Compare with an earlier commit](docs/ENGINEERING_NOTES.md#rebuilding-and-checking) |

The STEP assemblies contain the printable components. Native FreeCAD and the review scene also include modeled hardware references. Reference meshes are for inspection, not a list of parts to print.

Use **chassis 42, carriage 44, bridge 55 and one cassette 57/58/59 together**. The three cassette files are alternatives, not three parts to stack. Start with coupons and inspect the slicer's beam paths before printing the full head.

**Status: experimental bench prototype.** Physical fit, plastic spring drift, fatigue and force accuracy have not been tested. **1, 10 and 75 gf are targets, not proven performance.** A soft cassette may reach its travel stop before 75 gf; measure this on the bench and select/recalibrate a stiffer cassette if necessary.

Heads connect to the handle through a 4-way Dupont harness in the joint; the earlier spring-contact concept is kept only as hidden reference geometry. Several part sizes are photo estimates, chiefly the magnets and the microSD module: measure them, edit `purchased_parts.json` and rebuild. Firmware is not written yet. The earlier metal-spring mechanism and its video are in Git history (tag `design-r07`).
