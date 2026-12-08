# SoleSense device design — slim swappable heads

Each head is a Ø24.8 mm barrel that pushes into the handle's nose at one angle and twists 35° to lock. A 4-pin plug built into the joint connects as it locks. In the pressure head, a 49E Hall sensor, a magnet on a moving carriage and two printed spiral springs all sit on the device axis.

![Inside the pressure head](previews/02_Inside_Head.png)

The handle is fitted to the electronics already bought: an ESP32 board (programmable through a 10 × 4 mm USB-C slot in the heel), a 0.96 in OLED, a TP4056 USB-C charger (charging through a matching slot in the side pod), a TPS61088 5 V boost module and a microSD module, powered by an 18650 cell. Part sizes and their sources are in [`source/purchased_parts.json`](source/purchased_parts.json).

| Task | Files |
|---|---|
| Edit | [FreeCAD model](cad/SoleSense.FCStd) · [CAD-derived Blender review](cad/SoleSense_Review.blend) · [Head and joint geometry script](source/head_geometry.py) |
| Inspect in another CAD program | [Pressure head STEP](cad/SoleSense_Pressure_Head_Assembly.step) · [Device with pressure head](cad/SoleSense_Pressure_Assembly.step) · [Device with vibration head](cad/SoleSense_Vibration_Assembly.step) |
| Print | [Individual STLs](stl/) · [Print-first parts](print_first/) · [Geometry-only 3MF plates](print_plates/) · [Bambu Studio projects](../printing/README.md) |
| Assemble | [Build guide](docs/BUILD_GUIDE.md) · [Assembly video](../output/video/SoleSense_Assembly_Guide.mp4) · [Illustrated PDF](../output/pdf/SoleSense_Assembly_Guide.pdf) |
| Order parts | [Parts list](docs/SHOPPING_LIST.md): what is on hand, what to buy, every screw |
| Wire and test | [Wiring and calibration](docs/WIRING_AND_CALIBRATION.md) · [Engineering notes](docs/ENGINEERING_NOTES.md) |
| Review checks | [Recorded CAD checks](validation/) · [Compare with an earlier commit](docs/ENGINEERING_NOTES.md#rebuilding-and-checking) |

[Whole device](previews/00_Design_Hero.png) · [Vibration head](previews/01_Vibration_Head.png) · [Joint and plug](previews/03_Joint_And_Plug.png) · [Spiral spring](previews/04_Spiral_Diaphragm.png)

The STEP assemblies contain the printable components. Native FreeCAD and the review scene also include modelled hardware references. Reference meshes are for inspection, not a list of parts to print.

Use **one diaphragm pair** in the pressure head: 66 + 67 (1.0 mm arms) to start, or a pair of 72 (0.8 mm) or 73 (1.2 mm). They are alternatives, not force ratings. Start with the coupons and inspect the slicer's arm paths before printing a head.

**Status: experimental bench prototype.** Physical fit, plastic spring drift, fatigue and force accuracy have not been tested. **1, 10 and 75 gf are targets, not proven performance.** The baseline springs may reach the travel stop before 75 gf; measure this on the bench and fit the stiffer pair if necessary. The joint has no detent yet (see [open items](docs/ENGINEERING_NOTES.md#open-items)).

Several part sizes are photo estimates, chiefly the magnets and the microSD module: measure them, edit `purchased_parts.json` and rebuild. The earlier designs are in Git history (tags `design-r07`, `design-r08`).
