"""Slim pen-style heads, twist-lock joint and built-in 4-pin plug. Millimetres.

X runs along the device axis (handle heel at X0, filament tip at +X), Z up; the same frame as build_model.py.
Everything here is a plain Part solid; build_model.py registers and exports them.
"""
import math
import FreeCAD as App
import Part

V = App.Vector
TAU = 2 * math.pi

J = dict(
    # Joint: handle nose socket and head spigot
    joint_face_x=150.0, head_shoulder_x=150.3, spigot_r=10.2, spigot_rear_x=133.25, socket_bore_r=10.35,
    lug_r=11.6, lug_x=(141.2, 143.0), lug_deg=[(70, 110), (195, 225), (315, 345)],
    channel_r=11.85, channel_x=(141.0, 143.2), twist_deg=35,
    handle_cut_x=122.0, grip_r=23.0, grip_wall=2.4, nose_front_r=13.6,
    handle_screw=(128.5, 16.0), handle_screw_len=16,
    # Built-in plug: a 2.54 mm 1 x 4 Dupont pair. Pins 1-4 keep the order of the earlier harness.
    plug_signals=['3V3', 'GND', 'SIG', 'DRV'], plug_pitch=2.54,
    skirt_bore_r=8.6, lip_x=(140.0, 140.6), lip_r=7.8, holder_r=8.5, holder_x=(140.65, 143.45),
    header_body_x=(140.75, 143.25), header_mate_len=6.0, header_tail_ph=1.5, header_tail_vh=3.0, pin_sq=.64,
    female_face_x=140.2, female_len=14.0, female_body=(2.54, 10.16), female_hole_sq=1.02,
    carrier_r=10.8, carrier_x=(131.05, 132.85), carrier_groove=(130.95, 132.95, 10.9), nose_floor_x=129.0, floor_hole_r=5.8,
    centring_r=8.5, centring_top_x=139.4,
    key_deg=[150, 270], key_half_deg=6.5, key_slot_half_deg=7.5, key_top_x=141.4, key_slot_x=142.0,
    carrier_tab_deg=(25, 35), carrier_pocket_deg=(-10.75, 36.5),
    # Pressure head: sensor, magnet, springs, stops
    puck_x=(145.55, 150.5), puck_r=4.0, puck_flange_r=4.5, hall_face_x=150.5, gap=5.0,
    carriage_r=3.0, flex_x=(161.5, 181.5), flex_t=.8, flex_rim_t=1.6, flex_w=1.0, flex_w_alternatives=[.8, 1.2],
    flex_sweep_deg=240, flex_hub_r=(1.6, 3.6), flex_rim_r=(8.0, 9.5), flex_root_fillet=0.0, groove_r=9.65, cavity_r=8.8,
    stop_compression=2.0, stop_extension=.6, collar_x=(189.0, 191.0), collar_r=5.5,
    tip_r=3.4, tip_front_x=200.5, nose_front_x=196.2, cartridge_plug_r=2.0, cartridge_twist_deg=30,
    filament_free_length=38.0, filament_d=.9, roof_z=9.4,
    # Clamshell screws from below: (x, y, length). Heads are recessed 0.4 mm inside the outer surface.
    ph_screws=[(146.5, 6.6, 8), (146.5, -6.6, 8), (172.3, 6.6, 12), (172.3, -6.6, 12), (185.6, 6.3, 8), (185.6, -6.3, 8)],
    vh_screws=[(146.5, 6.6, 8), (146.5, -6.6, 8), (166.0, 7.6, 12), (166.0, -7.6, 12)],
    # Vibration head
    vh_cavity_x=(149.6, 171.6), vh_end_x=171.5, vh_tip_x=181.6, vh_groove=(168.9, 170.1, 9.7), vh_wire_slot=(3.4, 6.0),
    driver_board=(149.8, 169.6, 10.0, 1.6),
)
X_RIB = J['collar_x'][0] - J['stop_compression']     # compression stop face
X_EXT = J['collar_x'][1] + J['stop_extension']       # extension stop face
PLUG_Z = [(i - 1.5) * J['plug_pitch'] for i in range(4)]


# ---------------------------------------------------------------- primitives
def box(x0, y0, z0, x1, y1, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def cylx(r, x0, x1, y=0, z=0): return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))
def cylz(r, x, y, z0, z1): return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))
def ringx(ri, ro, x0, x1): return cylx(ro, x0, x1).cut(cylx(ri, x0 - 1, x1 + 1))
def fuse(*s):
    out = s[0]
    for t in s[1:]: out = out.fuse(t)
    return out.removeSplitter()
def cut(s, *tools):
    for t in tools: s = s.cut(t)
    return s.removeSplitter()
def sector_x(ri, ro, a0, a1, x0, x1):
    """Annular sector about X; angles in the YZ plane from +Y towards +Z."""
    s = Part.makeCylinder(ro, x1 - x0, V(0, 0, 0), V(0, 0, 1), a1 - a0)
    if ri > 0: s = s.cut(Part.makeCylinder(ri, x1 - x0 + 2, V(0, 0, -1), V(0, 0, 1)))
    s.rotate(V(0, 0, 0), V(0, 0, 1), a0)
    s.rotate(V(0, 0, 0), V(1, 1, 1), 120)        # local X,Y,Z -> world Y,Z,X
    s.translate(V(x0, 0, 0)); return s
def hexx(af, x0, x1):
    r = af / math.sqrt(3); pts = [V(x0, r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(x1 - x0, 0, 0))
def prism_x(poly, x0, x1):
    pts = [V(x0, y, z) for y, z in poly]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(x1 - x0, 0, 0))
def P3(p): return V(p[0], 0, p[1])
def profile_edges(spec):
    """spec: start point, then (x, r) points joined by lines, ('B', c1, c2, end) cubic Beziers or ('A', mid, end) arcs. Closes itself."""
    edges = []; cur = spec[0]
    for s in spec[1:]:
        if s[0] == 'B':
            c = Part.BezierCurve(); c.setPoles([P3(cur), P3(s[1]), P3(s[2]), P3(s[3])]); edges.append(c.toShape()); cur = s[3]
        elif s[0] == 'A':
            edges.append(Part.Arc(P3(cur), P3(s[1]), P3(s[2])).toShape()); cur = s[2]
        else:
            if (abs(s[0] - cur[0]) + abs(s[1] - cur[1])) > 1e-9: edges.append(Part.makeLine(P3(cur), P3(s)))
            cur = s
    if (abs(cur[0] - spec[0][0]) + abs(cur[1] - spec[0][1])) > 1e-9: edges.append(Part.makeLine(P3(cur), P3(spec[0])))
    return edges
def lathe(spec):
    """Revolve a closed (x, r) profile about the X axis."""
    return Part.Face(Part.Wire(profile_edges(spec))).revolve(V(0, 0, 0), V(1, 0, 0), 360)
def outer_radius(spec, x):
    """Largest radius of a revolved profile at X, from its sampled edges."""
    best = 0
    for e in profile_edges(spec):
        pts = e.discretize(Deflection=.005)
        for a, b in zip(pts, pts[1:]):
            if min(a.x, b.x) - 1e-9 <= x <= max(a.x, b.x) + 1e-9:
                r = a.z if abs(b.x - a.x) < 1e-9 else a.z + (b.z - a.z) * (x - a.x) / (b.x - a.x)
                best = max(best, r)
    return best
def halves(s, gap=0.0):
    """Split at Z0 into upper and lower solids."""
    return s.common(box(-500, -500, gap, 500, 500, 500)).removeSplitter(), s.common(box(-500, -500, -500, 500, 500, -gap)).removeSplitter()


# ---------------------------------------------------------------- shared head rear: spigot + plug shroud, lugs, plug
def head_outer_rear():
    sr = J['spigot_rear_x']; sh = J['head_shoulder_x']
    k = .6 * math.sqrt(.5)
    return [(sr, 0), (sr, 9.7), (sr + .5, J['spigot_r']), (sh, J['spigot_r']), (sh, 11.8), ('A', (sh + .6 - k, 11.8 + k), (sh + .6, 12.4))]

def lugs():
    return [sector_x(J['spigot_r'] - .1, J['lug_r'], a0, a1, *J['lug_x']) for a0, a1 in J['lug_deg']]

def cavity_rear():
    """Shroud bore (slides over the handle's centring sleeve), a lip, then the groove that captures the plug holder."""
    sr, b = J['spigot_rear_x'], J['skirt_bore_r']
    return [(sr - .35, 0), (sr - .35, 8.95), (sr, 8.95), (sr + .35, b), (J['lip_x'][0], b), (J['lip_x'][0], J['lip_r']),
            (J['lip_x'][1], J['lip_r']), (J['lip_x'][1], b), (143.5, b)]

def key_slots():
    """Two slots in the shroud; the carrier's key posts ride in them so the carrier turns with the head."""
    return [sector_x(8.2, 10.6, a - J['key_slot_half_deg'], a + J['key_slot_half_deg'], J['spigot_rear_x'] - .5, J['key_slot_x']) for a in J['key_deg']]

def shell_screws(body, outer, stations):
    """Clamshell screws from below. Returns the cut body and the screw envelopes with their head heights."""
    screws = []
    for x, y, length in stations:
        rout = min(outer_radius(outer, x + dx) for dx in (-2.1, -1, 0, 1, 2.1))
        corner = abs(y) + 1.9
        zc = -math.sqrt((rout - .4) ** 2 - corner ** 2) + 1.3                 # head underside, head fully recessed
        top = math.sqrt(rout ** 2 - y ** 2)
        assert zc + length <= top - .8 and zc + length >= 3.0, ('screw', x, y, zc, length, top)
        body = cut(body, cylz(1.1, x, y, -20, 0), cylz(.8, x, y, -.5, zc + length + .5), cylz(2.1, x, y, -20, zc))
        screws.append(dict(x=x, y=y, length=length, head_z=zc,
                           shape=fuse(cylz(1.0, x, y, zc, zc + length), cylz(1.9, x, y, zc - 1.3, zc))))
    return body, screws

def plug_holder():
    bw, bh = J['female_body']
    h = cylx(J['holder_r'], *J['holder_x'])
    return cut(h, box(J['holder_x'][0] - .1, -bw / 2 - .05, -bh / 2 - .05, J['holder_x'][1] + .1, bw / 2 + .05, bh / 2 + .05))

def male_header(tail):
    """Header body and its four pins (pins along Z on the axis)."""
    bw, bh = J['female_body']; x0, x1 = J['header_body_x']; s = J['pin_sq'] / 2
    body = box(x0, -bw / 2 + .02, -bh / 2 + .02, x1, bw / 2 - .02, bh / 2 - .02)
    pins = [box(x0 - J['header_mate_len'], -s, z - s, x1 + tail, s, z + s) for z in PLUG_Z]
    return body, pins


# ---------------------------------------------------------------- pressure head
def ph_outer():
    return head_outer_rear() + [('B', (165, 12.35), (176, 11.7), (183.6, 11.0)), ('B', (189.5, 10.3), (194.6, 7.9), (J['nose_front_x'], 5.0)), (J['nose_front_x'], 0)]

def ph_shell():
    outer = ph_outer()
    body = fuse(lathe(outer), *lugs())
    cr, gr = J['cavity_r'], J['groove_r']
    cav = lathe(cavity_rear() + [(143.5, 1.5), (145.5, 1.5), (145.5, 4.6), (146.3, 4.6), (146.3, 4.1), (157.5, 4.1), (159.0, cr), (161.45, cr), (161.45, gr), (163.15, gr),
                                 (163.15, cr), (181.45, cr), (181.45, gr), (183.15, gr), (183.15, cr), (184.2, cr), (184.2, 3.6), (X_RIB, 3.6), (X_RIB, 6.1),
                                 (X_EXT, 6.1), (X_EXT, 3.85), (196.5, 3.85), (196.5, 0)])
    # Anti-rotation key slot, the solder pocket where the 49E leads meet the plug pins, and a print-friendly roof over the spring chamber.
    rz = J['roof_z']; e = cr * math.sqrt(.5); f = e - (rz - e)
    roof = prism_x([(-e, e), (-f, rz), (f, rz), (e, e), (e, -e), (f, -rz), (-f, -rz), (-e, -e)], 163.3, 181.3)
    cav = fuse(cav, box(X_RIB, -1.4, 5.0, X_EXT, 1.4, 7.2), box(143.45, -1.8, -4.8, 145.5, 1.8, 4.8), roof)
    cav = cut(cav, cylz(2.2, 172.3, 6.6, -12, 12), cylz(2.2, 172.3, -6.6, -12, 12))
    body = cut(body, cav, *key_slots())
    body, screws = shell_screws(body, outer, J['ph_screws'])
    up, lo = halves(body)
    return up, lo, screws, outer

def hall_puck(hall_body):
    ht, hw, hh = hall_body
    p = fuse(cylx(J['puck_flange_r'], J['puck_x'][0], 146.3), cylx(J['puck_r'], 146.2, J['puck_x'][1]))
    p = cut(p, box(J['hall_face_x'] - ht, -hw / 2 - .05, -hh / 2 - .05, J['hall_face_x'] + .1, hw / 2 + .05, hh / 2 + .05))
    for y in (-1.27, 0, 1.27): p = cut(p, cylx(.35, 145.0, 150.0, y, 0))
    return p

def magnet_cap(mr, ml):
    x_mag = J['hall_face_x'] + J['gap']
    p = cylx(J['carriage_r'], x_mag, J['flex_x'][0])
    return cut(p, cylx(mr + .075, x_mag - .1, x_mag + ml + .1), hexx(4.2, 159.9, J['flex_x'][0] + .1), cylx(1.1, x_mag + ml, J['flex_x'][0] + .1))

def carriage_spacer():
    x0, x1 = J['flex_x']
    sp = fuse(cylx(J['carriage_r'], x0 + J['flex_rim_t'], x1), cylx(1.55, x0 + .8, x0 + 1.7), cylx(1.55, x1 - .1, x1 + .8))
    return cut(sp, cylx(1.1, 160, 184))

def carriage_front():
    x2 = J['flex_x'][1] + J['flex_rim_t']
    p = fuse(cylx(J['carriage_r'], x2, J['collar_x'][0] + .1), cylx(J['collar_r'], *J['collar_x']),
             box(J['collar_x'][0], -1.0, 0, J['collar_x'][1], 1.0, 6.6).common(cylx(6.6, 180, 200)),
             cylx(J['tip_r'], J['collar_x'][1] - .1, J['tip_front_x']))
    p = cut(p, cylx(2.05, 189.7, 210), cylx(1.1, 180, 190))
    for a in (-30, 150):   # cartridge mini-bayonet: axial entry slot + 30 deg locking channel
        p = cut(p, sector_x(1.9, 3.6, a - 12, a + 12, 197.4, 210), sector_x(1.9, 3.6, a - 12, a + 42, 197.4, 198.8))
    return p

def diaphragm(x0, w=None, sweep=None, t=None, T=None, fillet=True):
    w = w or J['flex_w']; sweep = sweep or J['flex_sweep_deg']; t = t or J['flex_t']; T = T or J['flex_rim_t']
    r0, r1 = J['flex_hub_r'][1], J['flex_rim_r'][0]; k = (r1 - r0) / math.radians(sweep)
    pa, pb = (3.0 - r0) / k, (8.6 - r0) / k
    parts = [ringx(J['flex_rim_r'][0], J['flex_rim_r'][1], x0, x0 + T), ringx(J['flex_hub_r'][0], J['flex_hub_r'][1], x0, x0 + T)]
    for j in range(3):
        off = TAU * j / 3; L, R = [], []
        for i in range(61):
            p = pa + (pb - pa) * i / 60; r = r0 + k * p; a = p + off
            cy, cz = r * math.cos(a), r * math.sin(a)
            dy, dz = k * math.cos(a) - r * math.sin(a), k * math.sin(a) + r * math.cos(a); n = math.hypot(dy, dz); ny, nz = -dz / n, dy / n
            L.append(V(x0, cy + ny * w / 2, cz + nz * w / 2)); R.append(V(x0, cy - ny * w / 2, cz - nz * w / 2))
        cl = Part.BSplineCurve(); cl.interpolate(L); cr = Part.BSplineCurve(); cr.interpolate(R)
        edges = [cl.toShape(), Part.makeLine(L[-1], R[-1]), cr.toShape(), Part.makeLine(R[0], L[0])]
        parts.append(Part.Face(Part.Wire(Part.__sortEdges__(edges))).extrude(V(t, 0, 0)))
    s = fuse(*parts)
    if fillet and J['flex_root_fillet'] > 0:
        roots = [e for e in s.Edges if abs(e.BoundBox.XLength - t) < 1e-4 and e.BoundBox.YLength < 1e-4 and e.BoundBox.ZLength < 1e-4
                 and (abs(math.hypot(e.BoundBox.Center.y, e.BoundBox.Center.z) - r0) < .02 or abs(math.hypot(e.BoundBox.Center.y, e.BoundBox.Center.z) - r1) < .02)]
        try:
            f = s.makeFillet(J['flex_root_fillet'], roots)
            if f.isValid() and len(f.Solids) == 1: s = f
        except Exception as ex:
            print('DIAPHRAGM_FILLET_SKIPPED', ex)
    return s

def arm_sweep_zone(x0):
    """Space the spiral arms sweep through between the two stops; nothing fixed may enter it."""
    return ringx(J['flex_hub_r'][1] - .05, J['flex_rim_r'][0] + .05, x0 - J['stop_compression'] - .05, x0 + J['flex_t'] + J['stop_extension'] + .05)

def cartridge(tip=None):
    c = fuse(cylx(J['cartridge_plug_r'], 194.5, J['tip_front_x'] + .1), cylx(J['tip_r'], J['tip_front_x'], 201.7))
    if tip == 'pad':     # rigid bench-calibration tip: broad flat pad for pressing on a balance
        c = fuse(c, cylx(2.0, 201.6, 207.0), cylx(4.0, 207.0, 208.5))
    else:
        c = fuse(c, lathe([(201.6, 0), (201.6, J['tip_r']), (205.7, .9), (205.7, 0)]))
    for a in (0, 180): c = fuse(c, sector_x(1.9, 2.85, a - 10, a + 10, 197.6, 198.6))
    if tip != 'pad': c = cut(c, cylx(.65, 202.5, 206))
    return c


# ---------------------------------------------------------------- vibration head
def vh_outer():
    e = J['vh_end_x']
    return head_outer_rear() + [('B', (e - 12.0, 12.4), (e - 5.0, 12.2), (e, 11.6)), (e, 0)]

def vh_shell():
    outer = vh_outer()
    body = fuse(lathe(outer), *lugs())
    c0, c1 = J['vh_cavity_x']; g0, g1, gr = J['vh_groove']
    # Solid wall behind the driver chamber carries the rear screws; a slot passes the four pin wires.
    sy, sz = J['vh_wire_slot']; xf = J['vh_screws'][2][0]
    cav = fuse(lathe(cavity_rear() + [(143.5, 0)]), box(143.4, -sy, -sz, c0 + .1, sy, sz),
               lathe([(c0, 0), (c0, 8.8), (g0, 8.8), (g0, gr), (g1, gr), (g1, 8.8), (c1, 8.8), (c1, 0)]))
    cav = cut(cav, cylz(1.9, xf, 7.6, -12, 12), cylz(1.9, xf, -7.6, -12, 12))
    body = cut(body, cav, *key_slots())
    body, screws = shell_screws(body, outer, J['vh_screws'])
    up, lo = halves(body)
    return up, lo, screws, outer

def vh_dome(motor_d, motor_t):
    g0, g1, gr = J['vh_groove']; e = J['vh_end_x']
    dome = lathe([(e, 0), (e, 11.6), ('B', (e + 5.0, 11.4), (e + 9.5, 8.0), (J['vh_tip_x'], 0))])
    spigot = fuse(cylx(8.7, g0 + .1, e + .05), cylx(gr - .1, g0 + .1, g1 - .1))
    pocket_end = e + 5.7
    return cut(fuse(dome, spigot), cylx(motor_d / 2 + .25, g0, pocket_end)), pocket_end


# ---------------------------------------------------------------- handle nose and plug carrier
def nose_r(x):
    u = (x - J['handle_cut_x']) / (J['joint_face_x'] - J['handle_cut_x'])
    return J['nose_front_r'] + (J['grip_r'] - J['nose_front_r']) * (1 + math.cos(math.pi * u)) / 2

def nose_outer():
    x0, x1 = J['handle_cut_x'], J['joint_face_x']
    pts = [V(x0 + (x1 - .6 - x0) * i / 40, 0, nose_r(x0 + (x1 - .6 - x0) * i / 40)) for i in range(41)]
    curve = Part.BSplineCurve(); curve.interpolate(pts)
    end = V(x1 - .6, 0, nose_r(x1 - .6))
    edges = [Part.makeLine(V(x0, 0, 0), pts[0]), curve.toShape(),
             Part.Arc(end, V(x1 - .6 + .6 * math.sin(math.radians(45)), 0, end.z - .6 + .6 * math.cos(math.radians(45))), V(x1, 0, end.z - .6)).toShape(),
             Part.makeLine(V(x1, 0, end.z - .6), V(x1, 0, 0)), Part.makeLine(V(x1, 0, 0), V(x0, 0, 0))]
    return Part.Face(Part.Wire(edges)).revolve(V(0, 0, 0), V(1, 0, 0), 360)

def handle_nose():
    """Solid nose that replaces the collar, its slider and the joint flare. Split with the handle at Z0."""
    x0, x1 = J['handle_cut_x'], J['joint_face_x']
    outer = nose_outer()
    xs, ys = J['handle_screw']
    pillars = [cylz(3.5, xs, y, -30, 30).common(outer) for y in (ys, -ys)]
    # Hollow behind the floor, matching the grip's 2.4 mm wall.
    inner = [V(x0 - 1 + (J['nose_floor_x'] - x0 + 1) * i / 12, 0, nose_r(max(x0, x0 - 1 + (J['nose_floor_x'] - x0 + 1) * i / 12)) - J['grip_wall']) for i in range(13)]
    ci = Part.BSplineCurve(); ci.interpolate(inner)
    hollow = Part.Face(Part.Wire([Part.makeLine(V(x0 - 1, 0, 0), inner[0]), ci.toShape(), Part.makeLine(inner[-1], V(J['nose_floor_x'], 0, 0)),
                                  Part.makeLine(V(J['nose_floor_x'], 0, 0), V(x0 - 1, 0, 0))])).revolve(V(0, 0, 0), V(1, 0, 0), 360)
    g0, g1, gr = J['carrier_groove']
    bore = lathe([(g0, 0), (g0, gr), (g1, gr), (g1, J['socket_bore_r']), (149.5, J['socket_bore_r']), (150.1, 10.95), (150.1, 0)])
    nose = cut(outer, hollow)
    nose = fuse(nose, *pillars)
    nose = cut(nose, bore, cylx(J['floor_hole_r'], J['nose_floor_x'] - .5, g0 + .1), sector_x(gr - .1, 11.9, *J['carrier_pocket_deg'], g0, g1))
    for a0, a1 in J['lug_deg']:
        nose = cut(nose, sector_x(10.0, J['channel_r'], a0 - J['twist_deg'] - 1, a1 - J['twist_deg'] + 1, J['channel_x'][0], 150.2),
                   sector_x(10.0, J['channel_r'], a0 - J['twist_deg'] - 1, a1 + 1, *J['channel_x']))
    return nose

def handle_nose_halves(seam=.15, head_z=10.0):
    """Nose split like the handle (0.15 mm each side of Z0), with two M3 x 16 screws from the top into heat-set inserts below."""
    nose = handle_nose(); xs, ys = J['handle_screw']; L = J['handle_screw_len']
    up, lo = halves(nose, seam)
    screws, inserts = [], []
    for y in (ys, -ys):
        up = cut(up, cylz(1.7, xs, y, 0, head_z), cylz(3.05, xs, y, head_z, 40))
        lo = cut(lo, cylz(2.05, xs, y, -4.35, 0), cylz(1.7, xs, y, head_z - L - 1.0, -4.3))
        screws.append(fuse(cylz(1.5, xs, y, head_z - L, head_z), cylz(2.75, xs, y, head_z, head_z + 3.0)))
        inserts.append(cut(cylz(2.0, xs, y, -4.3, -.2), cylz(1.5, xs, y, -5, 1)))
    return up, lo, screws, inserts

def plug_carrier():
    c0, c1 = J['carrier_x']; ct = J['centring_top_x']; kh = J['key_half_deg']
    car = fuse(cylx(J['carrier_r'], c0, c1),
               lathe([(c1 - .05, 0), (c1 - .05, J['centring_r']), (ct - .5, J['centring_r']), (ct, J['centring_r'] - .5), (ct, 0)]),
               sector_x(J['carrier_r'] - .2, 11.7, *J['carrier_tab_deg'], c0 + .1, c1 - .1))
    for a in J['key_deg']:
        car = fuse(car, sector_x(8.3, 10.0, a - kh, a + kh, c1 - .05, ct - .1), sector_x(8.7, 10.0, a - kh, a + kh, ct - .2, J['key_top_x'] - .5),
                   sector_x(8.7, 10.0, a - kh + 2.5, a + kh - 2.5, J['key_top_x'] - .6, J['key_top_x']))
    bw, bh = J['female_body']
    return cut(car, box(c0 - .2, -bw / 2 - .06, -bh / 2 - .06, ct + .1, bw / 2 + .06, bh / 2 + .06))

def female_plug():
    bw, bh = J['female_body']; f0 = J['female_face_x'] - J['female_len']; hs = J['female_hole_sq'] / 2
    fem = box(f0, -bw / 2, -bh / 2, J['female_face_x'], bw / 2, bh / 2)
    for z in PLUG_Z: fem = cut(fem, box(J['female_face_x'] - 7.3, -hs, z - hs, J['female_face_x'] + .1, hs, z + hs))
    return fem

def carrier_rest_deg():
    return J['carrier_pocket_deg'][0] - J['carrier_tab_deg'][0]
def carrier_lock_stop_deg():
    return J['carrier_pocket_deg'][1] - J['carrier_tab_deg'][1]
