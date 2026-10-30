# SoleSense clear foot guide — P03

A transparent, laser-cut **four-point sole template** with five rounded toe lobes, a recessed inner arch, a curved outer edge and a rounded heel. The plate is foot-shaped throughout; the earlier paddle outline and projecting heel grip are removed. Nominal material remains **3 mm clear PMMA acrylic**, pending confirmation of the actual stock and laser bed.

![P03 four-point sole template](previews/P03_overview.png)

**The user-supplied reference image governs P03.** Its four marked locations replace the earlier seven-site requirement for this accessory. This is a fit prototype: the identities of the four sites are established by the reference, but the exact aperture coordinates and silhouette are illustrative, not patient-specific or clinically validated.

## Files

- [Complete P03 laser-cut package](SoleSense_Clear_Foot_Guide_P03.zip)
- [Overview](previews/P03_overview.png) and [all ten left/right templates](previews/P03_all_sizes.png)
- [Four-window SVG and DXF templates](exports/concept/)
- [Blank SVG and DXF templates](exports/blank/), with the same foot contour and no test holes
- [User-supplied four-site reference](reference/user_four_site_reference.png)
- [Editable parameters](source/parameters.json), [generator](source/build.py) and [validation results](validation.json)

Five sizes × two feet × two variants = **20 designs / 40 vector files**. Use the windowed `concept` files for the four-hole version. SVG and DXF are in millimetres at 1:1. The preview images are not cutting templates. P03 replaces the earlier P01/P02 exports and packages.

## Four points from the supplied image

| Engraved ID | Reference location | F140 opening | F180–F300 opening |
| --- | --- | --- | --- |
| 1 | Great toe / big-toe pad | 14 × 16 mm | 18 × 18 mm |
| 2 | First metatarsal / inner ball | 18 × 18 mm | 18 × 18 mm |
| 3 | Third metatarsal / middle ball | 18 × 18 mm | 18 × 18 mm |
| 4 | Fifth metatarsal / outer ball | 18 × 18 mm | 18 × 18 mm |

There are **no midfoot or heel test openings**. The heel mark is an alignment aid, not another test point. Window corners have 5 mm radii. The F140 big-toe opening is smaller to maintain at least a 5 mm geometric material web within the toe lobe. This is not a demonstrated strength or probe-clearance rating.

The supplied image shows the forefoot and part of the sole; it does not specify dimensions or a complete heel outline. The toe, arch and heel curves are an original reference-inspired construction rather than an exact trace. Four marked regions were translated into adjustable layout coordinates. The earlier hardware brief is unchanged; its seven-site description is superseded for this accessory by the user's latest instruction.

## Shape and sizes

The outer profile includes five distinct toe lobes joined into one continuous sheet, rounded toe valleys, an asymmetric arch and a rounded heel. Both the entire contour and the access windows are mirrored for left/right versions; lettering stays readable. No separate toe parts, straps or heel extension are required.

| Size | Nominal foot length × forefoot width | Actual plate width × length | SVG canvas width × height |
| --- | --- | --- | --- |
| F140 | 140 × 65 mm | 81 × 156 mm | 89 × 164 mm |
| F180 | 180 × 78 mm | 94 × 196 mm | 102 × 204 mm |
| F220 | 220 × 90 mm | 106 × 236 mm | 114 × 244 mm |
| F260 | 260 × 104 mm | 120 × 276 mm | 128 × 284 mm |
| F300 | 300 × 116 mm | 132 × 316 mm | 140 × 324 mm |

Measure heel-to-longest-toe length and widest forefoot width. These five dimension pairs are starting sizes, **not age bands or guaranteed fit ranges**. Change length and width independently for an actual foot; toe proportions and arch shape also vary. The smaller sizes do not establish pediatric clinical suitability.

The contour is normalized to nominal width + 16 mm and length + 16 mm. This is an overall construction allowance, **not a uniform 8 mm offset from a measured foot**. The virtual toe datum is 8 mm below the plate top; the heel mark is one nominal foot length below that. Compare a 1:1 paper sample with a foot tracing or model before cutting acrylic. The intended anatomy must align without forcing the toe lobes onto the foot.

## Positioning concept

Use the visible outline and heel mark to register the template. The proposed workflow is to identify/mark the reviewed sites, then lift the plate away before applying the device. Any skin-marking method and clinical workflow must be selected by the responsible clinician.

Testing with the plate retained is unvalidated: a window must not constrain the filament's bending, change its free length, catch the probe or preload the skin. The actual R08 tip/head clearance has not been measured. Do not use the acrylic as a depth stop, force it to conform around a foot, or stand on it. This accessory does not establish device force calibration.

## Laser preparation

- Confirm actual acrylic identity/thickness and the shop's cutting process. A 3 mm PMMA sheet is still an assumption, not verified stock or patient-contact approval.
- Largest part: **132 × 316 mm**. Largest SVG page: **140 × 324 mm**. Allow machine/stock margins; no bed nesting is assumed.
- `CUT`: red (#FF0000 / DXF color 1). Windowed files have **five closed loops: one foot perimeter + four openings**. Blank files have one perimeter loop.
- `ENGRAVE`: blue (#0000FF / DXF color 5). Includes site numbers, size/side, `P03 FIT ONLY`, `POSITION TBD`, heel and axis marks, and a **vertical 50 mm ruler** on the outer midfoot. Lettering is vector outlines. Map these layers manually and engrave the text; do not cut lettering.
- Import either SVG or DXF for a part, in millimetres at 100%. Check the 50 mm ruler and outer dimensions. Do not scale a whole pattern to select another size.
- Engrave first, cut inner windows next, cut the outer contour last. Power, speed and kerf compensation depend on the actual machine/material and are not embedded.
- Inspect and finish both faces and all edges, including toe valleys and apertures. Rounded 2D curves do not automatically round the through-thickness edge. Check for cracks/chips and toe-lobe fragility; geometry checks alone do not establish strength.
- Patient contact and repeated cleaning/disinfection compatibility remain unvalidated for the actual material and process.

## Customize and regenerate

```sh
python3 -m pip install -r accessories/clear-foot-guide/source/requirements.txt
python3 accessories/clear-foot-guide/source/build.py
```

In `source/parameters.json`, `sizes` controls nominal length and width; `outline_allowance_mm` controls the overall construction allowance; `concept_windows` defines the default four points. F140 includes its own `windows_mm` list to specify the smaller toe aperture. Update that override too if changing default site placement.

For a custom layout, provide a `windows_mm` list with exactly four unique IDs, `"1"` through `"4"`. Each entry may use absolute `x_mm` and `y_from_toe_mm`, or the fractional fields used in the defaults. Positive x points toward the medial side in the right-sole view; left x is mirrored. Y starts at the toe datum. `x_offset_mm` supplements a fractional x; it is ignored when absolute `x_mm` is supplied. Opening width/height and label offsets can also be adjusted. Exact anatomy must be reviewed independently of these layout settings.

The normalized cubic contour is in `outline()` in the generator. Adjust it for a measured foot shape rather than treating a larger bounding box as a guaranteed anatomical fit. The generator exports closed, finely sampled polylines with separate CUT/ENGRAVE layers, validates them, renders both previews and packages the current files plus the supplied reference image.

## Verification and limitations

Checks cover four unique site IDs; cut contours without crossed edges; aperture containment and overlap; sampled material webs of at least 5 mm; engraving containment and clearance; left/right outline and aperture mirroring; SVG parsing and closed loops; DXF audit, units and closed cut loops; and ZIP integrity. Each windowed SVG/DXF must contain five CUT loops. The blank template is intentionally hole-free.

Recorded results are in `validation.json`. Still untested: patient fit, exact clinical coordinates, pediatric suitability, acrylic strength and toe-lobe durability, cleaning compatibility, actual laser kerf and R08 probe clearance. No patient or physical material tests were performed.
