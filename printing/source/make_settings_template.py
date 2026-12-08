"""Write the X1E / PETG HF / 0.20 mm project settings used by make_bambu_projects.py.

Starts from Bambu Studio's own system presets (machine, process and filament,
with every 'inherits' parent resolved), then puts back the process fields that
were changed by hand in the earlier A1 mini project (4 walls, 5 bottom layers,
40% infill, support on) and applies the PETG_TUNING below (support gaps and
interface, avoid crossing walls). Everything else is Bambu's stock value for
that printer and filament. Run it again after a Bambu Studio update, then rebuild
the projects:

    python3 printing/source/make_settings_template.py
"""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
PROFILES = Path('/Applications/BambuStudio.app/Contents/Resources/profiles/BBL')
MACHINE, PROCESS, FILAMENT = 'Bambu Lab X1E 0.4 nozzle', '0.20mm Standard @BBL X1C', 'Bambu PETG HF @BBL X1C'
BED = 'Textured PEI Plate'
OUT = HERE / 'X1E_PETG_020_project_settings.json'
# The hand-edited A1 mini project: its process fields that differ from Bambu's preset are carried over unchanged.
OLD = json.loads((HERE / 'A1mini_PLA_020_project_settings.json').read_text())
# PETG adjustments on top of Bambu's presets, aimed at support removal and surface marks. Each is (value, why).
# The support Z gap stays at Bambu's 0.20 mm: at 0.20 mm layers Bambu rounds it to whole layers (0.25 sliced
# identically to 0.20), and two layers (0.40 mm) would let the supported undersides sag.
PETG_TUNING = {
    'support_object_xy_distance': ('0.5', 'Keeps support 0.5 mm (Bambu: 0.35) from the side walls, so it does not fuse to them and leave scars.'),
    'support_interface_top_layers': ('3', 'Three interface layers (Bambu: 2) give a flatter, fuller landing under the part, so the supported underside comes out smoother.'),
    'support_interface_spacing': ('0.3', 'A denser top interface (Bambu: 0.5 mm): closer lines leave smaller dips in the surface that rests on them.'),
    'reduce_crossing_wall': ('1', 'Avoid crossing walls: travel goes around outer walls instead of over them, so fewer strings and drag marks on visible faces.'),
}
META = {'name', 'inherits', 'include', 'type', 'from', 'instantiation', 'setting_id', 'filament_id', 'description',
        'compatible_printers', 'compatible_printers_condition', 'compatible_prints', 'compatible_prints_condition', 'renamed_from'}


def resolve(kind, name):
    for path in (PROFILES / kind).rglob('*.json'):
        data = json.loads(path.read_text())
        if data.get('name') == name:
            merged = resolve(kind, data['inherits']) if data.get('inherits') else {}
            for inc in data.get('include', []):  # shared templates, e.g. the per-nozzle-variant filament fields
                merged.update(resolve(kind, inc))
            return {**merged, **data}
    raise FileNotFoundError(f'{kind} preset {name!r}')


def main():
    machine, process, filament = resolve('machine', MACHINE), resolve('process', PROCESS), resolve('filament', FILAMENT)
    assert MACHINE in process['compatible_printers'] and MACHINE in filament['compatible_printers']
    # The project keeps per-variant lists for the printer and process (standard and high-flow nozzle) but only the
    # standard-nozzle entry for the filament, which is how Bambu Studio saves an X1-series project.
    variants = filament['filament_extruder_variant']
    std = variants.index('Direct Drive Standard')
    filament = {k: [v[std]] if isinstance(v, list) and len(v) == len(variants) else v for k, v in filament.items()}
    settings = dict(OLD)
    for preset in (machine, process, filament):
        # Only keys a Bambu Studio 2.08 project file stores; older preset keys it no longer writes are skipped.
        settings.update({k: v for k, v in preset.items() if k not in META and k in OLD})
    changed = [k for k in OLD['different_settings_to_system'][0].split(';') if k]
    for k in changed:
        settings[k] = OLD[k]
    for k, (v, _) in PETG_TUNING.items():
        assert k in settings, k
        settings[k] = v
    changed += list(PETG_TUNING)
    settings.update({
        'printer_settings_id': MACHINE, 'print_settings_id': PROCESS, 'filament_settings_id': [FILAMENT],
        'printer_model': machine['printer_model'], 'printer_variant': machine['printer_variant'],
        'default_filament_profile': machine.get('default_filament_profile', [FILAMENT]),
        'print_compatible_printers': process['compatible_printers'], 'filament_ids': [filament['filament_id']],
        'curr_bed_type': BED,
        'different_settings_to_system': [';'.join(sorted(k for k in changed if settings[k] != process.get(k))), '', ''],
    })
    OUT.write_text(json.dumps(settings, indent=4) + '\n')
    show = ['printable_area', 'printable_height', 'filament_type', 'nozzle_temperature', 'hot_plate_temp', 'textured_plate_temp',
            'filament_max_volumetric_speed', 'wall_loops', 'top_shell_layers', 'bottom_shell_layers', 'sparse_infill_density',
            'sparse_infill_pattern', 'enable_support', 'support_type', 'brim_type', 'layer_height', 'initial_layer_print_height',
            'outer_wall_speed', 'inner_wall_speed', 'support_top_z_distance', 'different_settings_to_system']
    print(json.dumps({k: settings.get(k) for k in show}, indent=1))


if __name__ == '__main__':
    main()
