"""Write printing/PRINT_SETTINGS.md: every setting that matters for these prints, read from the project settings,
the per-part profiles in projects.json and the latest slicing records, so the sheet always matches the projects.

    python3 printing/source/write_settings_sheet.py
"""
from pathlib import Path
import json
from make_settings_template import PETG_TUNING, OUT as SETTINGS, MACHINE, PROCESS, FILAMENT

HERE = Path(__file__).resolve().parent
PRINTING = HERE.parent
c = json.loads(SETTINGS.read_text())
spec = json.loads((HERE / 'projects.json').read_text())
summary = json.loads((PRINTING / 'records/slicing_summary.json').read_text())
contact = json.loads((PRINTING / 'records/support_contact.json').read_text())


def v(key):
    """Value for the standard 0.4 mm nozzle: per-variant lists hold [standard, high flow]."""
    x = c[key]
    return x[0] if isinstance(x, list) else x


def mark(key):
    return f' **(changed; Bambu: {PRESET[key]})**' if key in PETG_TUNING else ''


PRESET = {'support_object_xy_distance': '0.35 mm', 'support_interface_top_layers': '2', 'support_interface_spacing': '0.5 mm',
          'reduce_crossing_wall': 'off'}
assert set(PRESET) == set(PETG_TUNING), 'describe the Bambu value of every PETG_TUNING key'
onoff = lambda key: 'on' if v(key) == '1' else 'off'


def hm(seconds):
    m = round(seconds / 60)
    return f'{m // 60} h {m % 60:02d} min' if m >= 60 else f'{m} min'


total = sum(s['estimated_seconds'] for s in summary)
grams = sum(s['filament_g'] for s in summary)
lower = next(x for x in contact if x['object'] == '01_Handle_Lower')
upper = next(x for x in contact if x['object'] == '02_Handle_Upper')

rows = []
for p in spec['projects']:
    for name, profile in p['parts'].items():
        rows.append((profile, name.split('_')[0]))
groups = {}
for profile, num in rows:
    groups.setdefault(profile, []).append(num)
override_rows = []
for profile, nums in groups.items():
    settings = spec['profiles'][profile]['settings']
    text = ', '.join(f'{k.replace("_", " ")} {val}' for k, val in settings.items()) or 'none (global settings)'
    override_rows.append(f"| {', '.join(sorted(set(nums)))} | {text} | {spec['profiles'][profile]['why']} |")

sheet = f"""# Print settings: SoleSense in PETG on a Bambu Lab X1E

Every value below is already saved in the five Bambu Studio projects in this folder. **You don't need to type any of it in:**

1. Open a project.
2. Check that the printer, plate and filament match.
3. Re-slice and look at the preview.
4. Print.

Use this sheet to check the projects, or to set up another slicer from the STLs. *(Generated from the project settings by `source/write_settings_sheet.py`.)*

## Printer and plate

| Setting | Value |
| --- | --- |
| Printer | {MACHINE} (the X1E's hardened-steel nozzle, standard flow) |
| Plate | {c['curr_bed_type']}, no glue |
| Chamber heater | Off: the PETG preset sets {v('chamber_temperatures')} °C. PETG doesn't need a heated chamber. |
| Air filtration | Off |
| Before each print | Leave **bed levelling** and **flow dynamics calibration** ticked in the print dialog. They are part of the roughly 7 minutes of start-up in each estimate. First-layer inspection is {onoff('scan_first_layer')}. |
| Base presets | Process `{PROCESS}` (Bambu lists the X1E as compatible) and filament `{FILAMENT}` |

## Filament: {FILAMENT.split(' @')[0]}

| Setting | Value |
| --- | --- |
| Nozzle temperature | {v('nozzle_temperature')} °C ({v('nozzle_temperature_initial_layer')} °C first layer); range {v('nozzle_temperature_range_low')}–{v('nozzle_temperature_range_high')} °C |
| Plate temperature | {v('textured_plate_temp')} °C ({v('textured_plate_temp_initial_layer')} °C first layer) |
| Max volumetric speed | {v('filament_max_volumetric_speed')} mm³/s (about 250 mm/s at a 0.42 × 0.2 mm line; this caps the speeds below) |
| Flow ratio | {v('filament_flow_ratio')} |
| Part cooling fan | {v('fan_min_speed')}–{v('fan_max_speed')}% (off for the first {v('close_fan_the_first_x_layers')} layers); {v('overhang_fan_speed')}% on overhangs and bridges |
| Minimum layer time | {v('slow_down_layer_time')} s, slowing to at least {v('slow_down_min_speed')} mm/s (small parts print slower for this) |
| Drying | Keep it dry. If it strings or pops, dry it at about 65 °C for 8 h (Bambu's guidance for PETG). |

## Layers, walls and infill

| Setting | Value |
| --- | --- |
| Layer height | {c['layer_height']} mm (first layer {c['initial_layer_print_height']} mm) |
| Line width | {c['outer_wall_line_width']} mm outer wall, {c['inner_wall_line_width']} mm inner wall, {c['sparse_infill_line_width']} mm infill, {c['initial_layer_line_width']} mm first layer |
| Walls | {c['wall_loops']} (wall generator: {c['wall_generator']}; Arachne on the diaphragms) |
| Top / bottom shell layers | {c['top_shell_layers']} / {c['bottom_shell_layers']} |
| Infill | {c['sparse_infill_density']} {c['sparse_infill_pattern']} |
| Top / bottom surface pattern | {c['top_surface_pattern']} / {c['bottom_surface_pattern']} |
| Elephant-foot compensation | {c['elefant_foot_compensation']} mm (0 on the diaphragms) |
| Brim | {c['brim_type'].replace('_', ' ')}, up to {c['brim_width']} mm wide, {c['brim_object_gap']} mm from the part (none on the diaphragms) |
| Ironing | off |

## Speeds and acceleration

| Feature | Speed | Acceleration |
| --- | --- | --- |
| Outer wall | {v('outer_wall_speed')} mm/s | {v('outer_wall_acceleration')} mm/s² |
| Inner wall | {v('inner_wall_speed')} mm/s | {v('default_acceleration')} mm/s² |
| Sparse infill | {v('sparse_infill_speed')} mm/s | {v('default_acceleration')} mm/s² |
| Internal solid infill | {v('internal_solid_infill_speed')} mm/s | {v('default_acceleration')} mm/s² |
| Top surface | {v('top_surface_speed')} mm/s | {v('top_surface_acceleration')} mm/s² |
| First layer | {v('initial_layer_speed')} mm/s ({v('initial_layer_infill_speed')} mm/s infill) | {v('initial_layer_acceleration')} mm/s² |
| Bridges | {v('bridge_speed')} mm/s | |
| Support / support interface | {v('support_speed')} / {v('support_interface_speed')} mm/s | |
| Travel | {v('travel_speed')} mm/s | {v('travel_acceleration')} mm/s² |
| Diaphragms only | outer walls 30 mm/s, inner walls 50 mm/s | |

PETG's flow limit ({v('filament_max_volumetric_speed')} mm³/s) holds the walls and infill to about 250 mm/s whatever the speed above says.

## Supports

| Setting | Value |
| --- | --- |
| Type | {c['support_type']}, threshold angle {c['support_threshold_angle']}° |
| On build plate only | {onoff('support_on_build_plate_only')}. Must stay off: the handle halves need support inside, standing on the part. |
| Top Z distance (gap above the support) | {c['support_top_z_distance']} mm (one layer) |
| Bottom Z distance (where support stands on the part) | {c['support_bottom_z_distance']} mm |
| XY distance (gap beside the part) | {c['support_object_xy_distance']} mm{mark('support_object_xy_distance')} |
| Top interface layers | {c['support_interface_top_layers']}{mark('support_interface_top_layers')} |
| Top interface spacing | {c['support_interface_spacing']} mm{mark('support_interface_spacing')} |
| Bottom interface layers | {c['support_interface_bottom_layers']} |
| Tree branches | {c['tree_support_branch_angle']}° maximum angle, {c['tree_support_branch_diameter']} mm diameter |
| Remove small overhangs | {onoff('support_remove_small_overhang')} |

**Why the changes:**
""" + '\n'.join(f'- **{k.replace("_", " ")} = {val}:** {why}' for k, (val, why) in PETG_TUNING.items() if k.startswith('support')) + f"""

**The support gap stays at {c['support_top_z_distance']} mm on purpose.** At {c['layer_height']} mm layers, Bambu rounds the gap to whole layers. A 0.25 mm gap sliced the same as 0.20 mm (measured in the G-code), and 0.40 mm (two layers) would let the supported undersides sag and look worse.

If the handle supports still weld on, the reliable fix needs an AMS: load Bambu *Support for PLA/PETG* and choose it as the **support interface** filament. PETG barely bonds to it, so the undersides come out clean. That needs a second spool and adds filament-change time, and it has not been sliced here.

## Avoiding scars and strings

| Setting | Value |
| --- | --- |
| Avoid crossing walls | {onoff('reduce_crossing_wall')}{mark('reduce_crossing_wall')}: travel goes around outer walls instead of over them. Costs about 13 min on the handle plate. |
| Z-hop | {v('z_hop')} mm, {v('z_hop_types')}: the nozzle lifts before travelling, so it doesn't drag across finished top surfaces |
| Retraction | {v('retraction_length')} mm at {v('retraction_speed')} mm/s, also on layer change; wipe {v('wipe_distance')} mm |
| Seam | {c['seam_position']} (one neat line up each wall); scarf seams off, as Bambu sets for PETG |

## Where supports touch, and so where marks can be

Only the two handle halves (plate 4) carry real support: 14.8 g between them. The map is in [`records/support_contact.png`](records/support_contact.png).

- **Upper half 02** ({upper['part_rests_on_support_mm2']:.0f} mm² of contact): every contact is an **inside** face: the dome ceiling, the display-pod interior, the nose interior and around the button opening. None of it shows on the closed device.
- **Lower half 01** ({lower['part_rests_on_support_mm2']:.0f} mm² of contact): mostly inside (insert bosses, battery saddles, and small feet standing on the floor). Two contacts are on the **outside**:
  - **The underside of the nose**, the last 28 mm before the head (about 350 mm²). The nose curves up from the plate, so it has to rest on support. This is the one visible support scar. Peel the support away when the plate is cold, then smooth the surface with a fine file or 400-grit paper if you want. Don't sand into the socket.
  - A thin strip, about 19 mm², along the bottom edge of the heel.
- **Heads:** shells 61 and 74 have 0.07 g in the rear key slot. Clear it completely, because the plug carrier's posts ride there. Parts 65 and 71 have tiny supports. Nothing else on plates 1, 2, 3 and 5 has support.

## Per-part overrides (saved in the projects)

| Parts | Overrides | Why |
| --- | --- | --- |
""" + '\n'.join(override_rows) + f"""

## Time and filament

**About {hm(total)} of printing and {grams:.0f} g of PETG for the five plates** (Bambu Studio's estimate, including the X1E's start-up on each plate). Allow 8½ to 9½ hours in practice for plate changes and cooling.

| Plate | Time | PETG | Support |
| --- | --- | --- | --- |
""" + '\n'.join(f"| {s['project'].split('_X1E')[0].replace('SoleSense_', '').replace('_', ' ')} | {s['estimated_time']} | {s['filament_g']:.1f} g | {s['support_g']:.2f} g |" for s in summary) + """

With **Bambu PETG Basic** the set takes about 8 h 08 min; with **generic PETG** about 8 h 22 min. Those filaments flow more slowly. These figures were sliced from copies of the same projects with only the filament changed.
"""
(PRINTING / 'PRINT_SETTINGS.md').write_text(sheet)
print('wrote', PRINTING / 'PRINT_SETTINGS.md', hm(total), round(grams, 1))
