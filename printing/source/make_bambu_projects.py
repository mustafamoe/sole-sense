"""Write the Bambu Studio projects in printing/ from the print-oriented STLs.

Inputs: hardware/stl/*.stl (already in print orientation), quantities from
hardware/source/assembly_manifest.json, the plate split and per-part profiles
in projects.json, and the X1E / PETG HF / 0.20 mm project settings
written by make_settings_template.py (X1E_PETG_020_project_settings.json).

Geometry is never scaled or rotated. Each part is only moved: centred on its
own bounding box (Bambu's convention), dropped so its lowest vertex sits on
Z=0, and placed in XY on the plate size given in projects.json. The projects are not sliced;
run check_bambu_projects.py afterwards. Needs only Python 3 and numpy.

    python3 printing/source/make_bambu_projects.py
"""
from pathlib import Path
import datetime, json, struct, uuid, zipfile
import xml.etree.ElementTree as E
import numpy as np

HERE = Path(__file__).resolve().parent
PRINTING = HERE.parent
REPO = PRINTING.parent
STL = REPO / 'hardware/stl'
MANIFEST = REPO / 'hardware/source/assembly_manifest.json'
APP = 'BambuStudio-02.08.02.61'
NS = uuid.UUID('5d4c1c2e-6a59-4f57-9b8f-50e15e5e0001')  # fixed so rebuilds are byte-stable


def read_stl(path):
    raw = path.read_bytes()
    count = struct.unpack('<I', raw[80:84])[0]
    assert len(raw) == 84 + 50 * count, f'{path.name}: not a binary STL'
    rec = np.frombuffer(raw[84:], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    corners = rec['v'].reshape(-1, 3).astype(np.float64)
    vertices, index = np.unique(np.round(corners, 6), axis=0, return_inverse=True)
    triangles = index.reshape(-1, 3)
    keep = (triangles[:, 0] != triangles[:, 1]) & (triangles[:, 1] != triangles[:, 2]) & (triangles[:, 0] != triangles[:, 2])
    triangles = triangles[keep]
    # Closed-solid check: every edge is shared by exactly two triangles, once in each direction.
    edges = np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]])
    directed, counts = np.unique(edges, axis=0, return_counts=True)
    reverse = set(map(tuple, directed[:, ::-1]))
    closed = bool(np.all(counts == 1) and all(tuple(e) in reverse for e in directed))
    return vertices, triangles, closed


def mesh_xml(vertices, triangles):
    out = ['<mesh><vertices>']
    out += ['<vertex x="%.6g" y="%.6g" z="%.6g"/>' % tuple(v) for v in vertices]
    out.append('</vertices><triangles>')
    out += ['<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(t) for t in triangles]
    out.append('</triangles></mesh>')
    return ''.join(out)


def shelf_pack(parts, bed, margin, gap):
    """Rows, tallest-footprint first, then centre the whole group on the plate."""
    order = sorted(parts, key=lambda p: (-p['size'][1], -p['size'][0], p['label']))
    rows, row, width = [], [], 0.0
    usable = bed[0] - 2 * margin
    for p in order:
        w = p['size'][0]
        if row and width + gap + w > usable:
            rows.append(row); row, width = [], 0.0
        width += (gap if row else 0) + w
        row.append(p)
    if row:
        rows.append(row)
    heights = [max(p['size'][1] for p in r) for r in rows]
    total_h = sum(heights) + gap * (len(rows) - 1)
    assert total_h <= bed[1] - 2 * margin + 1e-6, f'plate too full: {total_h:.1f} mm deep'
    y = (bed[1] - total_h) / 2
    for r, h in zip(rows, heights):
        row_w = sum(p['size'][0] for p in r) + gap * (len(r) - 1)
        x = (bed[0] - row_w) / 2
        for p in r:
            p['center'] = [x + p['size'][0] / 2, y + h / 2]  # rows share a centre line
            x += p['size'][0] + gap
        y += h + gap
    return parts


def build_project(spec, project, settings_template, manifest, today):
    stamp = project['plate']
    parts = []
    for name, profile in project['parts'].items():
        entry = manifest[name]
        assert entry['kind'] == 'print', name
        vertices, triangles, closed = read_stl(STL / f'{name}.stl')
        assert closed, f'{name}: STL is not a closed solid'
        lo, hi = vertices.min(0), vertices.max(0)
        centre = (lo + hi) / 2
        for copy in range(entry['quantity']):
            label = name if entry['quantity'] == 1 else f'{name} ({copy + 1} of {entry["quantity"]})'
            parts.append(dict(name=name, label=label, profile=profile, vertices=vertices - centre,
                              triangles=triangles, size=(hi - lo).tolist(), offset=centre.tolist(),
                              stl_min_z=float(lo[2]), orientation=entry['print_orientation']))
    shelf_pack(parts, spec['bed_mm'], spec['margin_mm'], spec['gap_mm'])

    C = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
    head = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
            f'xmlns="{C}" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
            'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n')
    files = {}
    resources, items, rels = [], [], []
    config = E.Element('config')
    plate = E.Element('plate')
    for k, v in [('plater_id', '1'), ('plater_name', stamp), ('locked', 'false'), ('filament_map_mode', 'Auto For Flush')]:
        E.SubElement(plate, 'metadata', key=k, value=v)
    assemble = E.Element('assemble')
    layout = []
    for i, p in enumerate(parts):
        mesh_id, object_id = 2 * i + 1, 2 * i + 2
        u = lambda tag: str(uuid.uuid5(NS, f'{stamp}/{p["label"]}/{tag}'))
        path = f'3D/Objects/object_{i + 1}.model'
        files[path] = (head + ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
                       f'  <object id="{mesh_id}" p:UUID="{u("mesh")}" type="model">'
                       + mesh_xml(p['vertices'], p['triangles']) + '</object>\n </resources>\n <build/>\n</model>\n')
        resources.append(f'  <object id="{object_id}" p:UUID="{u("object")}" type="model">\n   <components>\n'
                         f'    <component p:path="/{path}" objectid="{mesh_id}" p:UUID="{u("component")}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                         '   </components>\n  </object>\n')
        z = p['size'][2] / 2  # lowest vertex on the bed
        cx, cy = p['center']
        transform = f'1 0 0 0 1 0 0 0 1 {cx:.6f} {cy:.6f} {z:.6f}'
        items.append(f'  <item objectid="{object_id}" p:UUID="{u("item")}" transform="{transform}" printable="1"/>\n')
        rels.append(f' <Relationship Target="/{path}" Id="rel-{i + 1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')

        obj = E.SubElement(config, 'object', id=str(object_id))
        E.SubElement(obj, 'metadata', key='name', value=p['label'])
        E.SubElement(obj, 'metadata', key='extruder', value='1')
        E.SubElement(obj, 'metadata', face_count=str(len(p['triangles'])))
        part = E.SubElement(obj, 'part', id=str(mesh_id), subtype='normal_part', uuid=u('part'))
        for k, v in [('name', p['label']), ('matrix', '1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1'),
                     ('source_file', f'{p["name"]}.stl'), ('source_object_id', '0'), ('source_volume_id', '0'),
                     ('source_offset_x', repr(p['offset'][0])), ('source_offset_y', repr(p['offset'][1])),
                     ('source_offset_z', repr(p['offset'][2]))]:
            E.SubElement(part, 'metadata', key=k, value=v)
        E.SubElement(part, 'mesh_stat', face_count=str(len(p['triangles'])), edges_fixed='0', degenerate_facets='0',
                     facets_removed='0', facets_reversed='0', backwards_edges='0')
        overrides = spec['profiles'][p['profile']]['settings']
        for k, v in overrides.items():
            E.SubElement(obj, 'metadata', key=k, value=v)
        inst = E.SubElement(plate, 'model_instance')
        for k, v in [('object_id', str(object_id)), ('instance_id', '0'), ('identify_id', str(100 + i))]:
            E.SubElement(inst, 'metadata', key=k, value=v)
        E.SubElement(assemble, 'assemble_item', object_id=str(object_id), instance_id='0', transform=transform, offset='0 0 0')
        layout.append({'object': p['label'], 'stl': f'hardware/stl/{p["name"]}.stl', 'profile': p['profile'],
                       'overrides': overrides, 'print_orientation': p['orientation'],
                       'size_mm': [round(s, 3) for s in p['size']], 'center_xy_mm': [round(cx, 3), round(cy, 3)],
                       'stl_lowest_z_mm': round(p['stl_min_z'], 3), 'triangles': len(p['triangles'])})
    config.append(plate)
    config.append(assemble)
    E.indent(config, space='  ')

    meta = [('Application', APP), ('BambuStudio:3mfVersion', '1'), ('CreationDate', today), ('ModificationDate', today),
            ('Title', f'SoleSense {stamp}'), ('Description', project['title'] + f'. {settings_template["printer_model"]}, '
             f'{settings_template["nozzle_diameter"][0]} mm nozzle, {settings_template["filament_settings_id"][0]}, '
             f'{settings_template["curr_bed_type"]}, {settings_template["layer_height"]} mm layers. Re-slice before printing.')]
    files['3D/3dmodel.model'] = (head + ''.join(f' <metadata name="{k}">{v}</metadata>\n' for k, v in meta)
                                 + ' <resources>\n' + ''.join(resources) + ' </resources>\n'
                                 + f' <build p:UUID="{uuid.uuid5(NS, stamp + "/build")}">\n' + ''.join(items) + ' </build>\n</model>\n')
    files['3D/_rels/3dmodel.model.rels'] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                                            + ''.join(rels) + '</Relationships>\n')
    files['_rels/.rels'] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                            ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    files['[Content_Types].xml'] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
                                    ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
                                    ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
                                    ' <Default Extension="png" ContentType="image/png"/>\n'
                                    ' <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n')
    files['Metadata/project_settings.config'] = json.dumps(settings_template, indent=4) + '\n'
    files['Metadata/model_settings.config'] = '<?xml version="1.0" encoding="UTF-8"?>\n' + E.tostring(config, encoding='unicode') + '\n'
    files['Metadata/filament_sequence.json'] = '{"plate_1":{"nozzle_sequence":[],"optimal_assignment":[],"sequence":[]}}'
    files['Metadata/slice_info.config'] = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <header>\n'
                                           '    <header_item key="X-BBL-Client-Type" value="slicer"/>\n'
                                           f'    <header_item key="X-BBL-Client-Version" value="{APP.split("-")[1]}"/>\n  </header>\n</config>\n')

    dest = PRINTING / project['file']
    order = ['[Content_Types].xml', '_rels/.rels', '3D/3dmodel.model', '3D/_rels/3dmodel.model.rels']
    order += sorted(n for n in files if n.startswith('3D/Objects/')) + sorted(n for n in files if n.startswith('Metadata/'))
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in order:
            info = zipfile.ZipInfo(n, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[n])
    check_archive(dest, spec['bed_mm'], spec['margin_mm'], layout)
    return {'file': project['file'], 'plate': stamp, 'title': project['title'], 'objects': layout}


def check_archive(path, bed, margin, layout):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        root = E.fromstring(z.read('3D/3dmodel.model'))
        assert root.get('unit') == 'millimeter'
        E.fromstring(z.read('Metadata/model_settings.config'))
        json.loads(z.read('Metadata/project_settings.config'))
    boxes = []
    for o in layout:
        (cx, cy), (w, h, _) = o['center_xy_mm'], o['size_mm']
        box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        assert box[0] >= margin - 1e-3 and box[1] >= margin - 1e-3 and box[2] <= bed[0] - margin + 1e-3 and box[3] <= bed[1] - margin + 1e-3, o['object']
        for other in boxes:
            assert box[2] <= other[0] or other[2] <= box[0] or box[3] <= other[1] or other[3] <= box[1], o['object']
        boxes.append(box)


def main():
    spec = json.loads((HERE / 'projects.json').read_text())
    settings = json.loads((HERE / spec['settings_template']).read_text())
    manifest = {d['name']: d for d in json.loads(MANIFEST.read_text())}
    printed = {n for n, d in manifest.items() if d['kind'] == 'print'}
    listed = [n for p in spec['projects'] for n in p['parts']]
    assert len(listed) == len(set(listed)), 'a part is on two plates'
    assert set(listed) == printed, f'missing {sorted(printed - set(listed))}, unknown {sorted(set(listed) - printed)}'
    assert {p.stem for p in STL.glob('*.stl')} == printed, 'hardware/stl/ and the manifest disagree'
    today = datetime.date.today().isoformat()
    report = [build_project(spec, p, settings, manifest, today) for p in spec['projects']]
    (PRINTING / 'records').mkdir(exist_ok=True)
    (PRINTING / 'records/layouts.json').write_text(json.dumps(report, indent=2) + '\n')
    for r in report:
        print(f"{r['file']}: {len(r['objects'])} objects")
    print('PROJECTS', len(report), 'OBJECTS', sum(len(r['objects']) for r in report))


if __name__ == '__main__':
    main()
