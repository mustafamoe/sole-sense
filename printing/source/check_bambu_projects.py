"""Slice every project in printing/ with the Bambu Studio command line and check the toolpaths.

For each project this records Bambu's result (return code, warnings, time and
filament estimates, layer count) and, from the G-code, what each object
actually gets: walls, infill, bridges, brim and support. For the spiral
diaphragms it rasterises each layer's extrusion and compares it with the arm
outline from the STL: every arm must be covered along its whole length in all
four 0.2 mm arm layers, as one connected path from hub to rim, with no brim.

For every part with 1 g or more of support it maps where the support touches
the part (records/support_contact.png and .json), which is where marks can be left.

With --support-audit it also slices a copy of each project with supports
turned on for every part except the diaphragms, to show where Bambu's
automatic supports would have gone on the parts set to print without them.

G-code and sliced copies go to a scratch folder (default: a temp dir), not the
repository. Records go to printing/records/. Needs numpy, scipy and matplotlib.

    python3 printing/source/check_bambu_projects.py [--work DIR] [--support-audit]
"""
from pathlib import Path
import argparse, json, math, re, subprocess, tempfile, zipfile
import xml.etree.ElementTree as E
import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
PRINTING = HERE.parent
REPO = PRINTING.parent
BAMBU = '/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'
DIAPHRAGMS = ('66_', '67_', '72_', '73_')
RES = 0.02  # mm per pixel for the diaphragm rasters


def slice_project(project, out):
    out.mkdir(parents=True, exist_ok=True)
    log = subprocess.run([BAMBU, '--slice', '0', '--outputdir', str(out), str(project)],
                         capture_output=True, text=True, timeout=1800)
    (out / 'slice.log').write_text(log.stdout + log.stderr)
    result = json.loads((out / 'result.json').read_text())
    assert log.returncode == 0 and result['return_code'] == 0, (project.name, result.get('error_string'))
    return result, out / 'plate_1.gcode'


def parse_gcode(path):
    """Extrusion segments per object label: (layer, z, h, feature, x0, y0, x1, y1, e)."""
    text = path.read_text()
    conf = dict(re.findall(r'^; (\w+) = (.*)$', text, re.M))
    header = dict(re.findall(r'^; (total layer number|model label id): (.*)$', text, re.M))
    segs = []
    x = y = 0.0
    layer, z, h, feature, label, absolute = 0, 0.0, 0.2, None, None, True
    for line in text.splitlines():
        if line.startswith(';'):
            if line.startswith('; CHANGE_LAYER'):
                layer += 1
            elif line.startswith('; Z_HEIGHT:'):
                z = float(line.split(':')[1])
            elif line.startswith('; LAYER_HEIGHT:'):
                h = float(line.split(':')[1])
            elif line.startswith('; FEATURE:'):
                feature = line.split(':', 1)[1].strip()
            elif line.startswith('; start printing object, unique label id:'):
                label = int(line.rsplit(':', 1)[1])
            elif line.startswith('; stop printing object'):
                label = None
            continue
        code = line.split(';', 1)[0].split()
        if not code:
            continue
        cmd = code[0]
        if cmd == 'G90':
            absolute = True
        elif cmd == 'G91':
            absolute = False
        if cmd not in ('G0', 'G1', 'G2', 'G3') or not absolute:
            continue
        w = {c[0]: float(c[1:]) for c in code[1:] if c[0] in 'XYZEIJ' and len(c) > 1}
        nx, ny, e = w.get('X', x), w.get('Y', y), w.get('E', 0.0)
        if e > 0 and (nx != x or ny != y):
            if cmd in ('G2', 'G3'):
                cx, cy = x + w.get('I', 0.0), y + w.get('J', 0.0)
                a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
                if cmd == 'G3' and a1 <= a0: a1 += 2 * math.pi
                if cmd == 'G2' and a1 >= a0: a1 -= 2 * math.pi
                r = math.hypot(x - cx, y - cy)
                n = max(2, int(abs(a1 - a0) * r / 0.1) + 1)
                angles = np.linspace(a0, a1, n + 1)
                px, py = cx + r * np.cos(angles), cy + r * np.sin(angles)
                for i in range(n):
                    segs.append((layer, z, h, feature, label, px[i], py[i], px[i + 1], py[i + 1], e / n))
            else:
                segs.append((layer, z, h, feature, label, x, y, nx, ny, e))
        x, y = nx, ny
    # Bambu writes G-code = plate position - extruder_offset (0x2 on the X1 series, 0x0 on the A1 mini).
    # Add it back so every check works in plate coordinates, the same frame as the 3MF layout and the STLs.
    ox, oy = (float(v) for v in conf.get('extruder_offset', '0x0').split(',')[0].split('x'))
    if ox or oy:
        segs = [(*s[:5], s[5] + ox, s[6] + oy, s[7] + ox, s[8] + oy, s[9]) for s in segs]
    return segs, conf, header


def grams(e_mm, conf):
    d, rho = float(conf['filament_diameter']), float(conf['filament_density'])
    return e_mm * math.pi * (d / 2) ** 2 * rho / 1000


def read_stl(path):
    raw = path.read_bytes()
    rec = np.frombuffer(raw[84:], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    return rec['v'].reshape(-1, 3, 3).astype(np.float64)


def raster_triangles(tris, origin, shape):
    """Fill the XY projection of the given triangles into a boolean grid."""
    grid = np.zeros(shape, bool)
    for t in tris:
        (x0, y0), (x1, y1), (x2, y2) = t[:, :2]
        lo = np.floor((t[:, :2].min(0) - origin) / RES).astype(int)
        hi = np.ceil((t[:, :2].max(0) - origin) / RES).astype(int) + 1
        lo, hi = np.maximum(lo, 0), np.minimum(hi, shape[::-1])
        if (hi <= lo).any():
            continue
        px = origin[0] + (np.arange(lo[0], hi[0]) + 0.5) * RES
        py = origin[1] + (np.arange(lo[1], hi[1]) + 0.5) * RES
        X, Y = np.meshgrid(px, py)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-14:
            continue
        a = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / d
        b = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / d
        inside = (a >= -1e-9) & (b >= -1e-9) & (a + b <= 1 + 1e-9)
        grid[lo[1]:hi[1], lo[0]:hi[0]] |= inside
    return grid


def raster_paths(segs, origin, shape, flow, fil_area):
    """Stroke extrusion segments at the width implied by their E value."""
    grid = np.zeros(shape, bool)
    for s in segs:
        h, x0, y0, x1, y1, e = s[2], s[5], s[6], s[7], s[8], s[9]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6:
            continue
        area = e * fil_area / flow / L
        width = min(max(area / h + h * (1 - math.pi / 4), 0.1), 1.2)
        r = width / 2
        lo = np.floor((np.array([min(x0, x1), min(y0, y1)]) - r - origin) / RES).astype(int)
        hi = np.ceil((np.array([max(x0, x1), max(y0, y1)]) + r - origin) / RES).astype(int) + 1
        lo, hi = np.maximum(lo, 0), np.minimum(hi, shape[::-1])
        if (hi <= lo).any():
            continue
        px = origin[0] + (np.arange(lo[0], hi[0]) + 0.5) * RES
        py = origin[1] + (np.arange(lo[1], hi[1]) + 0.5) * RES
        X, Y = np.meshgrid(px, py)
        t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / (L * L), 0, 1)
        grid[lo[1]:hi[1], lo[0]:hi[0]] |= (X - x0 - t * (x1 - x0)) ** 2 + (Y - y0 - t * (y1 - y0)) ** 2 <= r * r
    return grid


def check_diaphragm(obj, layout_entry, segs, conf, figure=None):
    t = read_stl(REPO / layout_entry['stl'])
    lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
    t = t - (lo + hi) / 2 + np.array([*layout_entry['center_xy_mm'], (hi[2] - lo[2]) / 2])  # plate coordinates
    cr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    nz = cr[:, 2] / np.maximum(np.linalg.norm(cr, axis=1), 1e-12)
    zc = t[:, :, 2].mean(1)
    tops = sorted({round(v, 3) for v in zc[nz > 0.999]})
    arm_top, full_top = tops[0], tops[-1]
    margin = 3.5
    origin = t[:, :, :2].reshape(-1, 2).min(0) - margin
    size = t[:, :, :2].reshape(-1, 2).max(0) + margin - origin
    shape = tuple(int(math.ceil(s / RES)) for s in size[::-1])
    footprint = raster_triangles(t[(nz < -0.999) & (zc < 1e-3)], origin, shape)
    rimhub = raster_triangles(t[(nz > 0.999) & (abs(zc - full_top) < 1e-3)], origin, shape)
    arms = footprint & ~rimhub
    rh_lab, n_rh = ndimage.label(rimhub)
    arm_lab, n_arms = ndimage.label(arms)
    centre = np.array(layout_entry['center_xy_mm'])
    yy, xx = np.indices(shape)
    dist = np.hypot(origin[0] + (xx + 0.5) * RES - centre[0], origin[1] + (yy + 0.5) * RES - centre[1])
    hub = rh_lab == min(range(1, n_rh + 1), key=lambda k: dist[rh_lab == k].mean())
    rim = rimhub & ~hub
    # Ignore sliver components from tessellation; real arms are many mm^2.
    real = [k for k in range(1, n_arms + 1) if (arm_lab == k).sum() * RES * RES > 1.0]
    fil_area = math.pi * (float(conf['filament_diameter']) / 2) ** 2
    flow = float(conf['filament_flow_ratio'].split(',')[0].strip('"'))
    layers = sorted({s[0] for s in segs})
    zs = {s[0]: s[1] for s in segs}
    report = {'object': obj, 'arm_layers': [], 'rim_hub_layers': [], 'arms_found': len(real),
              'arm_top_mm': arm_top, 'top_mm': full_top}
    ok = len(real) == 3
    touch = np.ones((3, 3), bool)
    hub_d = ndimage.binary_dilation(hub, touch, iterations=3)
    rim_d = ndimage.binary_dilation(rim, touch, iterations=3)
    panels = []
    for L in layers:
        lsegs = [s for s in segs if s[0] == L]
        cover = raster_paths(lsegs, origin, shape, flow, fil_area)
        z = zs[L]
        features = sorted({s[3] for s in lsegs})
        if z <= arm_top + 1e-6:
            arm_stats = []
            for k in real:
                a = arm_lab == k
                covered = cover & a
                frac = covered.sum() / a.sum()
                lab, n = ndimage.label(covered, touch)
                sizes = ndimage.sum(covered, lab, range(1, n + 1)) if n else [0]
                main = lab == (int(np.argmax(sizes)) + 1) if n else covered
                main_frac = float(max(sizes) / max(covered.sum(), 1))
                spans = bool((main & hub_d).any() and (main & rim_d).any())
                arm_stats.append({'covered': round(float(frac), 4), 'largest_connected_share': round(main_frac, 4),
                                  'hub_to_rim_continuous': spans})
                ok &= frac >= 0.97 and main_frac >= 0.995 and spans
            report['arm_layers'].append({'layer': L, 'z_mm': z, 'features': features, 'arms': arm_stats})
        else:
            stray = cover & arms & ~ndimage.binary_dilation(rimhub, touch, iterations=int(0.3 / RES))
            frac = (cover & rimhub).sum() / rimhub.sum()
            report['rim_hub_layers'].append({'layer': L, 'z_mm': z, 'features': features,
                                             'rim_hub_covered': round(float(frac), 4),
                                             'extrusion_over_arms_mm2': round(float(stray.sum() * RES * RES), 3)})
            ok &= frac >= 0.97
        if L == 1:
            outside = cover & ~ndimage.binary_dilation(footprint, touch, iterations=int(0.3 / RES))
            report['first_layer_outside_footprint_mm2'] = round(float(outside.sum() * RES * RES), 3)
            ok &= outside.sum() * RES * RES < 0.05
        panels.append((L, z, cover))
    report['brim_or_support_features'] = sorted({s[3] for s in segs if s[3] and ('Brim' in s[3] or 'Support' in s[3] or 'Skirt' in s[3])})
    ok &= not report['brim_or_support_features']
    report['pass'] = bool(ok)
    if figure is not None:
        figure.append((obj, footprint, rimhub, panels, origin))
    return report


def summarise(name, result, segs, conf, header, layout):
    plate = result['sliced_plates'][0]
    labels = [int(v) for v in header['model label id'].split(',')]
    names = [o['object'] for o in layout['objects']]
    label_name = dict(zip(labels, names))
    objects = {}
    for s in segs:
        n = label_name.get(s[4], '(no object: purge, wipe or shared)')
        objects.setdefault(n, {}).setdefault(s[3], 0.0)
        objects[n][s[3]] += s[9]
    per_object = {}
    for n in names + [k for k in objects if k not in names]:
        f = objects.get(n, {})
        per_object[n] = {
            'filament_g': round(grams(sum(f.values()), conf), 2),
            'support_g': round(grams(sum(v for k, v in f.items() if 'Support' in k), conf), 2),
            'brim_g': round(grams(sum(v for k, v in f.items() if 'Brim' in k or 'Skirt' in k), conf), 2),
            'features': sorted(f),
        }
    seconds = plate['total_predication']
    xs = [v for x in segs if x[4] is not None for v in (x[5], x[7])]  # objects, their brims and supports
    ys = [v for x in segs if x[4] is not None for v in (x[6], x[8])]
    bounds = [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)]
    bed = [float(v) for v in conf['printable_area'].split(',')[2].split('x')]
    assert bounds[0] >= 0 and bounds[1] >= 0 and bounds[2] <= bed[0] and bounds[3] <= bed[1], (name, bounds)
    return {
        'project': name,
        'bambu_studio': header.get('version', '02.08.02.61'),
        'result': result['error_string'], 'return_code': result['return_code'],
        'warning_message': plate.get('warning_message', ''),
        'estimated_time': f'{int(seconds // 3600)} h {int(seconds % 3600 // 60)} min' if seconds >= 3600 else f'{int(seconds // 60)} min',
        'estimated_seconds': round(seconds),
        'filament_g': round(sum(f['total_used_g'] for f in plate['filaments']), 2),
        'support_g': round(sum(v['support_g'] for v in per_object.values()), 2),
        'layers': int(header['total layer number']),
        'layer_height_mm': round(result['layer_height'], 3),
        'extrusion_xy_bounds_mm': bounds,
        'printer': conf['printer_settings_id'], 'process': conf['print_settings_id'],
        'filament': conf['filament_settings_id'].strip('"'), 'bed': conf['curr_bed_type'],
        'objects': per_object,
    }


def support_audit_copy(src, dest):
    """Same project with every object's support overrides removed (full automatic tree support), except the diaphragms."""
    with zipfile.ZipFile(src) as z:
        data = {n: z.read(n) for n in z.namelist()}
    root = E.fromstring(data['Metadata/model_settings.config'])
    for obj in root.findall('object'):
        name = obj.find("metadata[@key='name']").get('value')
        if name.startswith(DIAPHRAGMS):
            continue
        for m in obj.findall("metadata[@key='enable_support']") + obj.findall("metadata[@key='support_critical_regions_only']"):
            obj.remove(m)
    data['Metadata/model_settings.config'] = E.tostring(root, encoding='utf-8', xml_declaration=True)
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, b in data.items():
            z.writestr(n, b)


def draw(figures, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    picks = {}
    for f in figures:
        picks.setdefault(f[0].split(' ')[0], f)
    rows = list(picks.values())
    cols = max(len(f[3]) for f in rows)
    fig, axes = plt.subplots(len(rows), cols, figsize=(1.9 * cols, 2.05 * len(rows)), squeeze=False)
    for r, (obj, footprint, rimhub, panels, origin) in enumerate(rows):
        for c in range(cols):
            ax = axes[r][c]
            ax.axis('off')
            if c >= len(panels):
                continue
            L, z, cover = panels[c]
            img = np.ones(footprint.shape + (3,))
            img[footprint] = (0.86, 0.86, 0.86)
            img[cover] = (0.05, 0.45, 0.50)
            img[cover & ~footprint] = (0.85, 0.2, 0.1)
            ax.imshow(img[::-1], interpolation='nearest')
            ax.set_title(f'{obj.split(" ")[0][:2]} · layer {L} · Z{z:.1f}', fontsize=7)
    fig.suptitle('Diaphragm extrusion per layer (teal) over the STL footprint (grey). Bambu Studio 02.08.02.61, 0.20 mm', fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def support_contact(obj, segs, cell=0.5):
    """Where support touches one object: cells (cell x cell mm) where the part rests on support within one or two
    layers, or where a support stands on the part. Returns the report and the points for the picture."""
    part, top, bottom = {}, {}, {}
    for s in segs:
        if not s[3]:
            continue
        c = (round((s[5] + s[7]) / 2 / cell), round((s[6] + s[8]) / 2 / cell))
        if 'Support' in s[3]:
            top[c] = max(top.get(c, -1.0), s[1])
            bottom[c] = min(bottom.get(c, 1e9), s[1])
        else:
            part.setdefault(c, []).append(s[1])
    held, standing = [], []
    for c, zt in top.items():
        above = [z for z in part.get(c, []) if z > zt + 1e-6]
        if above and min(above) - zt < 0.65:
            held.append((c[0] * cell, c[1] * cell, min(above)))
        below = [z for z in part.get(c, []) if z < bottom[c] - 1e-6]
        if below and bottom[c] > 0.3 and bottom[c] - max(below) < 0.65:
            standing.append((c[0] * cell, c[1] * cell, max(below)))
    gaps = {}
    for c, zt in top.items():
        above = [z for z in part.get(c, []) if z > zt + 1e-6]
        if above:
            g = round(min(above) - zt - 0.2, 2)  # air gap below a 0.2 mm part layer
            if 0 < g < 0.65:
                gaps[g] = gaps.get(g, 0) + 1
    area = cell * cell
    report = {'object': obj, 'part_rests_on_support_mm2': round(len(held) * area, 1),
              'support_stands_on_part_mm2': round(len(standing) * area, 1),
              'top_gap_mm_cell_counts': {str(k): v for k, v in sorted(gaps.items())}}
    pts = np.array([(c[0] * cell, c[1] * cell, max(z)) for c, z in part.items()])
    return report, (obj, pts, np.array(held).reshape(-1, 3), np.array(standing).reshape(-1, 3))


def draw_contact(figures, path, title):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(len(figures), 2, figsize=(13, 3.6 * len(figures)), squeeze=False)
    for row, (obj, pts, held, standing) in enumerate(figures):
        for col, (i, j, view) in enumerate([(0, 1, 'from above (X, Y)'), (0, 2, 'from the front (X, Z)')]):
            ax = axes[row][col]
            ax.scatter(pts[:, i], pts[:, j], s=1, c='#cfcfcf', marker='s')
            if len(held):
                ax.scatter(held[:, i], held[:, j], s=3, c='#d62728', marker='s', label='part rests on support here')
            if len(standing):
                ax.scatter(standing[:, i], standing[:, j], s=3, c='#1f77b4', marker='s', label='support stands on the part here')
            ax.set_aspect('equal')
            ax.set_title(f'{obj}: {view}', fontsize=10)
            ax.tick_params(labelsize=7)
            if col == 0:
                ax.legend(fontsize=7, loc='upper right')
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', type=Path, default=None)
    ap.add_argument('--support-audit', action='store_true')
    args = ap.parse_args()
    work = args.work or Path(tempfile.mkdtemp(prefix='solesense-slices-'))
    layouts = {r['file']: r for r in json.loads((PRINTING / 'records/layouts.json').read_text())}
    summary, diaphragms, figures, audit, contacts, contact_figs = [], [], [], [], [], []
    for name, layout in layouts.items():
        project = PRINTING / name
        result, gcode = slice_project(project, work / project.stem)
        segs, conf, header = parse_gcode(gcode)
        s = summarise(name, result, segs, conf, header, layout)
        summary.append(s)
        labels = [int(v) for v in header['model label id'].split(',')]
        for label, entry in zip(labels, layout['objects']):
            if entry['object'].startswith(DIAPHRAGMS):
                d = check_diaphragm(entry['object'], entry, [x for x in segs if x[4] == label], conf, figures)
                diaphragms.append(d)
        for label, entry in zip(labels, layout['objects']):
            if s['objects'][entry['object']]['support_g'] >= 1.0:  # parts with real support: map where it touches
                c, f = support_contact(entry['object'], [x for x in segs if x[4] == label])
                contacts.append({'project': name, **c})
                contact_figs.append(f)
        print(f"{name}: {s['result']} {s['estimated_time']} {s['filament_g']} g (support {s['support_g']} g), {s['layers']} layers, warnings: {s['warning_message'] or 'none'}", flush=True)
        if args.support_audit:
            copy = work / f'{project.stem}_support_audit.3mf'
            support_audit_copy(project, copy)
            ar, ag = slice_project(copy, work / copy.stem)
            asegs, aconf, aheader = parse_gcode(ag)
            a = summarise(name, ar, asegs, aconf, aheader, layout)
            audit.append({'project': name, 'estimated_time': a['estimated_time'], 'filament_g': a['filament_g'],
                          'support_g_by_object': {k: v['support_g'] for k, v in a['objects'].items()
                                                  if v['support_g'] > 0 and k in [o['object'] for o in layout['objects']]}})
    records = PRINTING / 'records'
    (records / 'slicing_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    (records / 'diaphragm_toolpaths.json').write_text(json.dumps(diaphragms, indent=2) + '\n')
    if audit:
        (records / 'support_audit.json').write_text(json.dumps(audit, indent=2) + '\n')
    draw(figures, records / 'diaphragm_toolpaths.png')
    (records / 'support_contact.json').write_text(json.dumps(contacts, indent=2) + '\n')
    if contact_figs:
        draw_contact(contact_figs, records / 'support_contact.png',
                     f'Where tree support touches each part with 1 g or more of support. Grey = part. {summary[0]["printer"]}, {summary[0]["filament"]}.')
    for d in diaphragms:
        worst = min(a['covered'] for l in d['arm_layers'] for a in l['arms'])
        print(f"  {d['object']}: {'PASS' if d['pass'] else 'FAIL'} - {d['arms_found']} arms, {len(d['arm_layers'])} arm layers, lowest arm coverage {worst:.3f}")
    assert all(d['pass'] for d in diaphragms), 'diaphragm toolpath check failed'
    spec = {p['file']: p for p in json.loads((HERE / 'projects.json').read_text())['projects']}
    for s in summary:
        expected = {w['text'] for w in spec[s['project']].get('expected_warnings', [])}
        assert s['return_code'] == 0, s['project']
        assert (s['warning_message'] or None) in expected | {None}, (s['project'], s['warning_message'])
        assert not expected or s['warning_message'] in expected, (s['project'], 'expected warning no longer shown')
    print('SLICED', len(summary), 'DIAPHRAGMS_OK', len(diaphragms), 'work dir', work)


if __name__ == '__main__':
    main()
