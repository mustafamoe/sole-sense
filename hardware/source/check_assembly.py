"""Fit, travel and joint checks for the slim heads. Reads cad/SoleSense.FCStd; writes validation/assembly_checks.json.

Pressure configuration and vibration configuration are checked separately (both heads occupy the same joint).
Compression moves the carriage toward the handle (-X). Angles are about +X, from +Y toward +Z.
"""
import sys,json,math
from pathlib import Path
sys.path.append('/Applications/FreeCAD.app/Contents/Resources/lib')
sys.path.insert(0,str(Path(__file__).resolve().parent))
import FreeCAD as App,Part
import head_geometry as H
from head_geometry import J
V=App.Vector;OUT=Path(__file__).resolve().parents[1]
doc=App.openDocument(str(OUT/'cad/SoleSense.FCStd'))
md=json.loads((OUT/'source/assembly_manifest.json').read_text())
items={d['name']:{**d,'shape':doc.getObject('P_'+d['name']).Shape.copy()} for d in md}
TOL=.01
def shape(n):return items[n]['shape']
def overlap(a,b):
    if not a.BoundBox.intersect(b.BoundBox):return 0.0
    return a.common(b).Volume
def moved(s,dx=0,angle=0):
    s=s.copy()
    if angle:s.rotate(V(),V(1,0,0),angle)
    if dx:s.translate(V(dx,0,0))
    return s
def clashes(a_names,b_names,dx=0,angle=0,b_angle=None,b_shapes=None):
    rows=[]
    bs=b_shapes or {m:shape(m) for m in b_names}
    for n in a_names:
        a=moved(shape(n),dx,angle)
        for m,b in bs.items():
            if b_angle is not None:b=moved(b,0,b_angle)
            v=overlap(a,b)
            if v>TOL:rows.append({'a':n,'b':m,'mm3':round(v,4)})
    return rows

HANDLE_SIDE=[n for n,d in items.items() if d['group']=='Handle' or n.startswith(('REF_Female','REF_Handle_Wire','REF_Nose_','REF_Heel_'))]
PH=[n for n,d in items.items() if d['group'] in ['Pressure_head','Flexures'] or n.startswith(('REF_PH_','REF_49E','REF_Hall_Lead','REF_Magnet','REF_Brass','REF_Nylon'))]
VH=[n for n,d in items.items() if d['group']=='Vibration_head' or n.startswith('REF_VH_')]
MOVING=[n for n in PH if items[n]['moving']]
FLEX=['66_Spiral_Diaphragm_A','67_Spiral_Diaphragm_B']
FIXED_PH=[n for n in PH if n not in MOVING and n not in FLEX]
# Thread-forming screws cut their own thread in a smaller printed pilot; the brass screw threads into its nut.
THREADED={('REF_Brass_Screw_M2x30','REF_Brass_Nut_M2')}|{(n,'61_Pressure_Shell_Upper') for n in PH if n.startswith('REF_PH_Shell_Screw')}|{(n,'74_Vibration_Shell_Upper') for n in VH if n.startswith('REF_VH_Shell_Screw')}
def threaded(a,b):return (a,b) in THREADED or (b,a) in THREADED
report={}

# 1. Static fit, each configuration.
for config,names in [('pressure',HANDLE_SIDE+PH),('vibration',HANDLE_SIDE+VH)]:
    hits,thread=[],[]
    for i,n in enumerate(names):
        for m in names[i+1:]:
            v=overlap(shape(n),shape(m))
            if v>TOL:(thread if threaded(n,m) else hits).append({'a':n,'b':m,'mm3':round(v,4)})
    report[f'static_{config}']={'collisions':hits,'intended_thread_engagement':thread}

# Every screw must thread into one part and seat its head on the other (a screw lost in a cavity clamps nothing).
pairs=[(n,'61_Pressure_Shell_Upper','62_Pressure_Shell_Lower',.1) for n in PH if n.startswith('REF_PH_Shell_Screw')]
pairs+=[(n,'74_Vibration_Shell_Upper','75_Vibration_Shell_Lower',.1) for n in VH if n.startswith('REF_VH_Shell_Screw')]
pairs+=[(n,'REF_Nose_Insert_M3_'+n[-1],'02_Handle_Upper',-.1) for n in items if n.startswith('REF_Nose_Screw')]
pairs+=[(n,'REF_Heel_Insert_M3_'+n[-1],'01_Handle_Lower',.1) for n in items if n.startswith('REF_Heel_Screw')]   # heel screws go in from below
report['screws']=[]
for n,thread_part,seat_part,dz in pairs:
    sh=shape(n).copy();sh.translate(V(0,0,dz))
    if thread_part.startswith(('REF_Nose_Insert','REF_Heel_Insert')):   # machine screw in a brass insert: report the engaged length instead
        a,b=shape(n).BoundBox,shape(thread_part).BoundBox;thread=round(min(a.ZMax,b.ZMax)-max(a.ZMin,b.ZMin),2);key='engaged_length_mm'
    else:thread=round(overlap(shape(n),shape(thread_part)),3);key='thread_mm3'
    report['screws'].append({'screw':n,'threads_into':thread_part,key:thread,'head_seats_on':seat_part,'seat_mm3':round(overlap(sh,shape(seat_part)),3)})

# 2. Carriage travel. The hubs ride with the carriage; the arms are checked as a swept zone below.
hubs={f'hub_{t}':H.ringx(J['flex_hub_r'][0],J['flex_hub_r'][1],x0,x0+J['flex_rim_t']) for t,x0 in zip('AB',J['flex_x'])}
fixed={n:shape(n) for n in FIXED_PH+HANDLE_SIDE}
report['travel']=[]
for c in [-.55,-.3,0,.5,1.0,1.5,1.95]:
    rows=[]
    for n,s in [(n,shape(n)) for n in MOVING]+list(hubs.items()):
        a=moved(s,-c)
        for m,b in fixed.items():
            v=overlap(a,b)
            if v>TOL:rows.append({'moving':n,'fixed':m,'mm3':round(v,4)})
    report['travel'].append({'compression_mm':c,'overlaps':rows})
shell=Part.makeCompound([shape('61_Pressure_Shell_Upper'),shape('62_Pressure_Shell_Lower')])
front=shape('69_Carriage_Front')
report['stops']=[{'compression_mm':c,'collar_overlap_mm3':round(overlap(moved(front,-c),shell),4)} for c in [J['stop_compression']-.05,J['stop_compression']+.05,-J['stop_extension']+.05,-J['stop_extension']-.05]]

# 3. Spiral arms: the zone each diaphragm's arms sweep through between the stops must stay empty of everything else.
report['flexure_sweep']=[]
others=[n for n in HANDLE_SIDE+PH if n not in FLEX]
for t,x0 in zip('AB',J['flex_x']):
    zone=H.arm_sweep_zone(x0);rows=[]
    for n in others:
        for c in ([-J['stop_extension'],0,J['stop_compression']] if n in MOVING else [0]):
            v=overlap(zone,moved(shape(n),-c))
            if v>TOL:rows.append({'part':n,'compression_mm':c,'mm3':round(v,4)})
    report['flexure_sweep'].append({'diaphragm':t,'zone_x_mm':[round(x0-J['stop_compression']-.05,2),round(x0+J['flex_t']+J['stop_extension']+.05,2)],'overlaps':rows})

# 4. Cartridge mini-bayonet: twist 30 deg out, then withdraw.
cart=shape('70_Filament_Cartridge')
report['cartridge_swap']=[{'angle_deg':a,'mm3':round(overlap(moved(cart,0,a),front),4)} for a in range(0,-31,-5)]
report['cartridge_swap']+=[{'angle_deg':-J['cartridge_twist_deg'],'withdraw_mm':d,'mm3':round(overlap(moved(cart,d,-J['cartridge_twist_deg']),front),4)} for d in [1,3,6,10]]

# 5. Head joint and plug, for each head. The model is built locked; entry is -35 deg. The carrier rests 0.75 deg past entry.
ENTRY=-J['twist_deg'];REST=H.carrier_rest_deg();STOP=H.carrier_lock_stop_deg()
nose={n:shape(n).common(Part.makeBox(60,80,80,V(124,-40,-40))) for n in ['01_Handle_Lower','02_Handle_Upper']}
for n in HANDLE_SIDE:
    if n not in nose and not n.startswith('60_') and n not in ('REF_Female_Dupont_1x4',) and not n.startswith('REF_Handle_Wire'):nose[n]=shape(n)
turning=['60_Plug_Carrier','REF_Female_Dupont_1x4']+[n for n in HANDLE_SIDE if n.startswith('REF_Handle_Wire')]
for tag,head in [('pressure',PH),('vibration',VH)]:
    rigid=[n for n in head if shape(n).BoundBox.XMin<152]      # parts that reach into the joint
    j={}
    # Push in at the entry angle with the carrier at rest: nothing may touch.
    j['insert']=[{'withdrawn_mm':d,'head_vs_nose':clashes(rigid,None,d,ENTRY,b_shapes=nose),'head_vs_carrier':clashes(rigid,None,d,ENTRY,b_shapes={m:moved(shape(m),0,REST) for m in turning})} for d in [12,9,8.2,7,6.2,5.5,4,2,1,0]]
    # Twist to lock: the carrier turns with the head (its posts ride in the shroud slots).
    j['twist']=[{'angle_deg':a,'head_vs_nose':clashes(rigid,None,0,a,b_shapes=nose),'carrier_vs_nose':clashes(turning,None,0,a,b_shapes=nose),'head_vs_carrier':clashes(rigid,None,0,a,b_shapes={m:moved(shape(m),0,a) for m in turning})} for a in [ENTRY,-25,-15,-5,0]]
    lugs=[n for n in rigid if n.endswith(('Shell_Upper','Shell_Lower'))]
    j['locked_pull_0p3mm']=clashes(lugs,None,.3,0,b_shapes=nose)
    j['wrong_angle_6mm_in']=[{'angle_deg':ENTRY+o,'collides':bool(clashes(lugs,None,6,ENTRY+o,b_shapes=nose))} for o in [-15,15,60,120,180,240,300]]
    report[f'joint_{tag}']=j
carrier=shape('60_Plug_Carrier');nose_only={k:v for k,v in nose.items() if k.startswith(('01_','02_'))}
report['carrier_tab']={f'{a:+.2f}_deg':round(sum(overlap(moved(carrier,0,a),b) for b in nose_only.values()),4) for a in [REST-1,REST,0,STOP,STOP+1]}
report['plug_sequence_mm_before_home']={'posts_enter_slots':round(J['key_top_x']-J['spigot_rear_x'],2),'sleeve_enters_shroud':round(J['centring_top_x']-J['spigot_rear_x'],2),
    'pins_enter_plug':round(J['female_face_x']-(J['header_body_x'][0]-J['header_mate_len']),2),'pin_depth_in_plug_when_home':round(J['female_face_x']-(J['header_body_x'][0]-J['header_mate_len']),2)}

# 6. Thinnest printed skins over grooves and channels.
skin=lambda prof,x0,x1,r:min(H.outer_radius(prof,x0+(x1-x0)*i/8) for i in range(9))-r
report['thinnest_skin_mm']={'pressure_groove_A':round(skin(H.ph_outer(),161.45,163.15,J['groove_r']),2),'pressure_groove_B':round(skin(H.ph_outer(),181.45,183.15,J['groove_r']),2),
    'vibration_dome_groove':round(skin(H.vh_outer(),*J['vh_groove'][:2],J['vh_groove'][2]),2),
    'nose_over_channels':round(min(H.nose_r(J['channel_x'][0]+i*(J['joint_face_x']-.6-J['channel_x'][0])/16) for i in range(17))-J['channel_r'],2),
    'nose_over_carrier_groove':round(min(H.nose_r(x) for x in J['carrier_groove'][:2])-J['carrier_groove'][2],2)}

# 7. Closing the handle: the upper half is lowered straight onto the lower half with the ESP32 and its tray already in place.
# Behind the heel USB-C slot the wall is thinned from the split up, so nothing may touch on the way down.
heel_up=shape('02_Handle_Upper').common(Part.makeBox(16,60,40,V(-1,-30,-1)))
report['handle_closing']=[]
for i in range(1,81):
    v=sum(overlap(heel_up.translated(V(0,0,i*.25)),shape(m)) for m in ['REF_ESP32_DevKit_38pin','03_Controller_Tray'])
    if v>TOL:report['handle_closing'].append({'lift_mm':i*.25,'mm3':round(v,4)})

# 8. ESP32 header pins: below the tray floor they hang between the battery cradle and the barrel wall.
pins_below=shape('REF_ESP32_DevKit_38pin').common(Part.makeBox(200,100,50,V(-50,-50,-49.65)))   # under the tray floor (Z .35)
report['esp32_pins_below_tray_gap_mm']={m:round(pins_below.distToShape(shape(m))[0],2) for m in
    ['01_Handle_Lower','03_Controller_Tray','REF_18650_67x18p6','REF_Heel_Screw_M3x16_1','REF_Heel_Screw_M3x16_2']}

(OUT/'validation/assembly_checks.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=1),flush=True)
for config in ['pressure','vibration']:assert not report[f'static_{config}']['collisions'],f'Static collision ({config})'
for r in report['screws']:
    assert r['seat_mm3']>TOL,f"{r['screw']} head does not bear on {r['head_seats_on']}"
    assert r.get('thread_mm3',0)>TOL or r.get('engaged_length_mm',0)>=3.0,f"{r['screw']} does not engage {r['threads_into']}"
assert all(not r['overlaps'] for r in report['travel']),'Travel collision'
s=report['stops'];assert s[0]['collar_overlap_mm3']<TOL<s[1]['collar_overlap_mm3'] and s[2]['collar_overlap_mm3']<TOL<s[3]['collar_overlap_mm3'],'Stops'
assert all(not r['overlaps'] for r in report['flexure_sweep']),'Spiral arm sweep blocked'
assert all(r['mm3']<TOL for r in report['cartridge_swap']),'Cartridge swap'
for tag in ['pressure','vibration']:
    j=report[f'joint_{tag}']
    assert all(not r['head_vs_nose'] and not r['head_vs_carrier'] for r in j['insert']),f'Insertion ({tag})'
    assert all(not r['head_vs_nose'] and not r['carrier_vs_nose'] and not r['head_vs_carrier'] for r in j['twist']),f'Twist ({tag})'
    assert j['locked_pull_0p3mm'],f'Locked head pulls out ({tag})'
    assert all(r['collides'] for r in j['wrong_angle_6mm_in']),f'Head enters at a wrong angle ({tag})'
t=list(report['carrier_tab'].values());assert t[0]>TOL and t[-1]>TOL and max(t[1:-1])<TOL,'Carrier tab stops'
assert min(report['thinnest_skin_mm'].values())>=1.2,'Skin under 1.2 mm'
assert not report['handle_closing'],'Upper half hits the ESP32 or its tray while closing'
assert min(report['esp32_pins_below_tray_gap_mm'].values())>=.3,'ESP32 header pins under 0.3 mm from the handle, tray, cell or heel screws'
print('ASSEMBLY_AND_TRAVEL_PASSED')
