# Contributing to SoleSense

Start with [README.md](README.md). The working tree holds one design; Git holds its history.

## Team workflow

1. Create a descriptive branch, such as `hardware/cartridge-fit` or `firmware/hall-readout`.
2. Make a focused change and open a pull request describing its purpose.
3. Include screenshots for geometry changes and observations for physical build or sensor changes.
4. State what was checked, what remains untested, and which commit you built or tested.

Coordinate before editing the same FreeCAD or Blender file: binary design files cannot be merged like source code.

## CAD and printed parts

- Change the design in place. Do not add revision folders, version suffixes in file names (`_R09`, `_v2`, `_final`) or copies of superseded files; commits, branches and tags are the version history. Tag a milestone (`design-r09`) when a design is ready to build.
- Do not commit generated packages such as ZIPs. Build them into `dist/` and attach them to a GitHub release.
- Keep `hardware/source/retained/`: the build script reads its CAD to reproduce the handle and its trays. The heads, nose and plug are built from `hardware/source/head_geometry.py`.
- Keep dimensions in millimetres and force measurements explicitly in gf or N.
- Include native CAD, editable construction scripts/parameters, exported parts, and relevant validation results in the same change.
- Keep matching interfaces and fasteners together. Describe interface changes that make earlier prints incompatible in the commit message and pull request; run `hardware/source/check_changes.py` to list the parts a CAD change affects.
- Use the source scripts to regenerate derived exports where practical. Record native CAD edits that the scripts do not yet reproduce.
- Separate geometry-only checks from actual slicing, printing, assembly and calibration observations.
- Update the root README when the design or its build steps change.

## Firmware and software

The `firmware/` and `software/` folders currently contain planning notes only. When adding implementation, document the selected board, toolchain, dependencies, build/run instructions and hardware wiring. Keep credentials out of Git; use `.env.example` with placeholders where needed.

For sensor experiments, retain raw readings, known applied loads, units, orientation, calibration method and the commit of the hardware tested. Do not describe example or simulated readings as measured results.

## Reporting issues

Include the commit or tag you built from, part number or component, steps to reproduce, expected behavior and observed behavior. For fit issues, include printer, material, slicer settings and measured dimensions when available.

## Earlier designs

Standalone R03–R07 designs, concept studies and superseded print layouts are in Git history only. See [Versions and history](README.md#versions-and-history) for how to read or restore them.
