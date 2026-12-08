"""Render the assembly meshes for the device guide in a background Blender process.
Exploded offsets show order only; they do not certify insertion clearance or tool access.
"""
import bpy, sys, json, math, argparse
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from content import ROOT,GUIDE,PARTS,NAME
R=ROOT/'hardware';A=GUIDE/'assets';A.mkdir(exist_ok=True)
p=argparse.ArgumentParser();p.add_argument('--preview',action='store_true');p.add_argument('--render',action='store_true');p.add_argument('--only');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.name='SoleSense device assembly guide';s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1400;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.display.shading.light='STUDIO';s.display.shading.studio_light='paint.sl';s.display.shading.color_type='OBJECT';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.curvature_ridge_factor=1.15;s.display.shading.curvature_valley_factor=1.05;s.display.shading.cavity_ridge_factor=1.1;s.display.shading.cavity_valley_factor=1.1;s.display.shading.show_specular_highlight=True
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.world.color=(.8,.8,.8)
# Lower halves are a shade darker so the side seam, and the head's twist against it, stays readable.
SHELLC=(.79,.82,.82);SHELL_LOW=(.6,.66,.66);TRAY=(.13,.65,.56);BOARD=(.16,.42,.3);BLUE=(.28,.58,.78);GOLD=(.85,.68,.33);BRASS=(.78,.6,.25);DARKC=(.12,.14,.16)
O={}
for d in json.loads((R/'source/assembly_manifest.json').read_text()):
 if d['group']=='Fit_coupons':continue
 bpy.ops.wm.stl_import(filepath=str(R/d['assembly_mesh']));o=bpy.context.object;o.name=d['name'];O[o.name]=o
 for face in o.data.polygons:face.use_smooth=True
 mod=o.modifiers.new('Sharp CAD edges','EDGE_SPLIT');mod.split_angle=.52
 n=o.name;c=SHELLC
 if n.startswith(('01_','62_','75_')):c=SHELL_LOW
 if n.startswith(('03_','04_','05_','12_','14_','20_','29_','30_','60_','63_','64_','66_','67_','76_','77_')):c=TRAY
 if n.startswith(('65_','68_','69_','71_')):c=BLUE
 if n.startswith('70_'):c=(.92,.92,.89)
 if n.startswith(('REF_ESP32','REF_TPS61088','REF_MicroSD','REF_TP4056','REF_Vibration_Driver')):c=BOARD
 if n.startswith(('REF_OLED','REF_Button','REF_Power_Slide','REF_Female_Dupont','REF_PH_Male_Header','REF_VH_Male_Header')):c=DARKC
 if n.startswith('REF_18650'):c=(.2,.33,.62)
 if n.startswith('REF_49E'):c=(.48,.35,.65)
 if n.startswith('REF_CoinMotor'):c=(.68,.66,.6)
 if n.startswith('REF_Magnet_Stack'):c=(.8,.2,.15)
 if d['group']=='Fasteners' or n.startswith(('REF_PH_Pin','REF_VH_Pin','REF_Hall_Lead','REF_Nylon')):c=GOLD
 if n.startswith(('REF_Brass','REF_Nose_Insert','REF_Heel_Insert')):c=BRASS
 if n.startswith('REF_Handle_Wire'):c=tuple(d['color'])
 o.color=(*c,1)
def cylinder(name,r,p0,p1,color=GOLD):
 # Baked at world coordinates so poses can offset location from zero.
 p0,p1=Vector(p0),Vector(p1);v=p1-p0
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=v.length,location=(p0+p1)/2,rotation=v.to_track_quat('Z','Y').to_euler())
 o=bpy.context.object;o.name=name;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.color=(*color,1);O[name]=o;return o
def screw(name,axis_head,axis_tip,head_r,head_h,r):
 h,t=Vector(axis_head),Vector(axis_tip);u=(h-t).normalized()
 cylinder(name+'_shank',r,t,h);cylinder(name+'_head',head_r,h,h+u*head_h)
# Purchased fasteners and inserts that the CAD does not model as solids. The nose and heel screws and inserts are in the CAD.
BOSSES=[(85,-16),(85,16)]
for i,(x,y) in enumerate(BOSSES,1):
 cylinder(f'Insert_{i}',2.15,(x,y,-4.35),(x,y,-.1),BRASS);screw(f'HScrew_{i}',(x,y,10),(x,y,-6),2.85,1.65,1.5)
for i,x in enumerate([23.4,56.6],1):screw(f'RetScrew_{i}',(x,0,21),(x,0,29),1.75,1.3,1)
for i,(x,y) in enumerate([(89.4,-11),(89.4,11),(116.6,-11),(116.6,11)],1):screw(f'ShelfScrew_{i}',(x,y,9.9),(x,y,1.9),1.75,1.3,1)
for i,y in enumerate([-6.5,6.5],1):screw(f'PlatScrew_{i}',(81.5,y,14),(81.5,y,6),1.75,1.3,1)
for i,y in enumerate([-16,-4],1):screw(f'ClampScrew_{i}',(117,y,.8),(117,y,-7.2),1.75,1.3,1)
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='Guide camera';cam.data.type='ORTHO';cam.data.clip_end=5000;s.camera=cam

def keys(*prefix):return [n for n in O if n.startswith(prefix)]
# Handle groups.
LOW=keys('01_');INSERTS=keys('Insert_','REF_Nose_Insert');BATT=keys('REF_18650');CHG=keys('04_','REF_TP4056')
SDT=keys('05_','REF_MicroSD');SHELF=keys('20_','REF_TPS61088');SHELFS=keys('ShelfScrew');CTRL=keys('03_','REF_ESP32')
BUTTON=keys('29_','REF_Button');PLATS=keys('PlatScrew');CLAMP=keys('14_');CLAMPS=keys('ClampScrew')
CARRIER=keys('60_','REF_Female_Dupont','REF_Handle_Wire');FEMALE=keys('REF_Female_Dupont','REF_Handle_Wire')
UP=keys('02_');HEEL_INS=keys('REF_Heel_Insert');OLED=keys('REF_OLED');RET=keys('30_');RETS=keys('RetScrew');CAP=keys('12_');SWITCH=keys('REF_Power_Slide')
TOP_SCREWS=keys('HScrew','REF_Nose_Screw');HEEL_SCREWS=keys('REF_Heel_Screw');HSCREWS=TOP_SCREWS+HEEL_SCREWS
LOWER_ALL=LOW+INSERTS+BATT+CHG+SDT+SHELF+SHELFS+CTRL+BUTTON+PLATS+CLAMP+CLAMPS+CARRIER
UPPER_ALL=UP+HEEL_INS+OLED+RET+RETS+CAP+SWITCH
CLOSED=LOWER_ALL+UPPER_ALL+HSCREWS
# Pressure head groups.
PH_UP=keys('61_');PH_LO=keys('62_');PH_PLUG=keys('63_','REF_PH_Male_Header','REF_PH_Pin');PH_HDR=keys('REF_PH_Male_Header','REF_PH_Pin')
PH_SENS=keys('64_','REF_49E','REF_Hall_Lead');HALL=keys('REF_49E','REF_Hall_Lead')
PH_CAP=keys('65_','REF_Magnet_Stack','REF_Brass_Nut');PH_STACK=PH_CAP+keys('66_','67_','68_','69_','REF_Brass_Screw')
PH_SCREWS=keys('REF_PH_Shell_Screw');CART=keys('70_','REF_Nylon');TIP=keys('71_')
PHEAD=PH_UP+PH_LO+PH_PLUG+PH_SENS+PH_STACK+PH_SCREWS+CART
# Vibration head groups.
VH_UP=keys('74_');VH_LO=keys('75_');VH_PLUG=keys('76_','REF_VH_Male_Header','REF_VH_Pin');VH_BOARD=keys('REF_Vibration_Driver')
VH_DOME=keys('77_','REF_CoinMotor');VH_SCREWS=keys('REF_VH_Shell_Screw')
VIEWS=['inserts','power','storage','controller','display','plug','close','magnet','carriage','sensor','layin','shell','cartridge','vibration','vibclose','attach','check']
DIRS={'hero':(1.0,-1.7,1.0),'inserts':(.55,-1.2,1.6),'power':(.55,-1.3,1.6),'storage':(.75,-1.1,1.6),'controller':(.5,-1.2,1.7),'display':(.45,-1,-1.6),'plug':(.85,-1.0,1.6),'close':(.6,-1.4,1.3),
 'magnet':(-1.0,-1.6,.9),'carriage':(.6,-1.4,.85),'sensor':(.7,-1.5,.8),'layin':(.5,-1.2,1.6),'shell':(.55,-1.5,-.8),'cartridge':(1.0,-1.5,.9),
 'vibration':(.5,-1.2,1.6),'vibclose':(.55,-1.5,-.8),'attach':(.8,-1.7,1.0),'check':(1.0,-1.6,1.1),
 'ports':(-1.4,-1.3,.7),'sensor_close':(.3,-2,.7),'carrier_detail':(1.4,-1,.8),'spigot_detail':(-1.6,-1,.7),'diaphragm_detail':(1,-.22,.16),'stack_detail':(.3,-1.6,.7)}
DETAIL_VIEWS=['ports','sensor_close','carrier_detail','spigot_detail','diaphragm_detail','stack_detail']
def ease(q):q=max(0,min(1,q));return q*q*(3-2*q)
def ramp(q,a,b):return ease((q-a)/(b-a))
def show(names):
 for n in names:O[n].hide_render=False
def shift(names,v):
 for n in names:O[n].location+=Vector(v)
def rotx(names,deg):
 # About the device axis (X through the origin), which is every mesh's origin.
 for n in names:O[n].rotation_euler.x=math.radians(deg)

def pose(view,q):
 for o in O.values():o.hide_render=True;o.location=(0,0,0);o.rotation_euler=(0,0,0)
 if view=='ports':show(CLOSED);return
 if view=='sensor_close':show(HALL+keys('REF_Magnet_Stack'));return
 if view=='carrier_detail':show(CARRIER);return
 if view=='spigot_detail':show(PH_UP+PH_LO+PH_PLUG);return
 if view=='diaphragm_detail':show(keys('66_'));return
 if view=='stack_detail':show(PH_STACK);return
 if view=='hero':show(CLOSED+PHEAD);return
 if view=='inserts':
  # The upper half lies turned over beside the lower half, split face up, for its two heel inserts.
  show(LOW+INSERTS+UP+HEEL_INS)
  for n in UP+HEEL_INS:O[n].rotation_euler.x=math.pi;O[n].location.y=UPPER_BESIDE
  shift(INSERTS+HEEL_INS,(0,0,16*(1-ramp(q,0,1))))
 elif view=='power':
  show(LOW+INSERTS+BATT+CHG);shift(CHG,(0,0,26*(1-ramp(q,0,.5))));shift(BATT,(0,0,36*(1-ramp(q,.5,1))))
 elif view=='storage':
  show(LOW+INSERTS+BATT+CHG+SDT+SHELF+SHELFS)
  shift(SDT,(0,0,30*(1-ramp(q,0,.35))));shift(SHELF+SHELFS,(0,0,30*(1-ramp(q,.35,.7))));shift(SHELFS,(0,0,14*(1-ramp(q,.7,1))))
 elif view=='controller':
  show(LOW+INSERTS+BATT+CHG+SDT+SHELF+SHELFS+CTRL);shift(CTRL,(0,0,36*(1-ramp(q,0,1))))
 elif view=='display':
  show(UPPER_ALL)
  shift(OLED,(0,0,-22*(1-ramp(q,0,.35))));shift(RET+RETS,(0,0,-26*(1-ramp(q,.35,.65))));shift(RETS,(0,0,-14*(1-ramp(q,.65,.8))))
  shift(CAP,(0,0,-18*(1-ramp(q,.8,1))));shift(SWITCH,(0,0,-18*(1-ramp(q,.8,1))))
 elif view=='plug':
  # The carrier waits above the nose; it goes into its groove when the handle is closed.
  show(LOWER_ALL);shift(CARRIER,(14,0,30))
  shift(BUTTON,(0,0,22*(1-ramp(q,0,.25))));shift(PLATS,(0,0,22*(1-ramp(q,0,.25))+12*(1-ramp(q,.25,.35))))
  shift(FEMALE,(-18*(1-ramp(q,.35,.65)),0,0))
  shift(CLAMP,(0,0,16*(1-ramp(q,.65,.85))));shift(CLAMPS,(0,0,16*(1-ramp(q,.65,.85))+12*(1-ramp(q,.85,1))))
 elif view=='close':
  show(LOWER_ALL+UPPER_ALL+HSCREWS);k=1-ramp(q,0,.25);shift(CARRIER,(14*k,0,30*k))
  shift(UPPER_ALL,(0,0,48*(1-ramp(q,.3,.7))));shift(TOP_SCREWS,(0,0,48*(1-ramp(q,.3,.7))+26*(1-ramp(q,.7,1))))
  shift(HEEL_SCREWS,(0,0,-HEEL_DROP*(1-ramp(q,.7,1))))   # the heel screws go in from below
 elif view=='magnet':
  show(PH_CAP);shift(keys('REF_Magnet_Stack'),(-14*(1-ramp(q,0,.5)),0,0));shift(keys('REF_Brass_Nut'),(12*(1-ramp(q,.5,1)),0,0))
 elif view=='carriage':
  # Screw through front 69 first, then 67, spacer 68, 66 and the magnet cap slide on from the rear.
  show(PH_STACK);shift(keys('REF_Brass_Screw'),(30*(1-ramp(q,0,.2)),0,0))
  shift(keys('67_'),(-8*(1-ramp(q,.2,.4)),0,0));shift(keys('68_'),(-16*(1-ramp(q,.4,.6)),0,0))
  shift(keys('66_'),(-24*(1-ramp(q,.6,.8)),0,0));shift(PH_CAP,(-32*(1-ramp(q,.8,1)),0,0))
 elif view=='sensor':
  show(PH_PLUG+PH_SENS);shift(PH_HDR,(14*(1-ramp(q,0,.35)),0,0))
  shift(HALL,(10*(1-ramp(q,.35,.6)),0,0));shift(PH_SENS,(16*(1-ramp(q,.65,1)),0,0))
 elif view=='layin':
  show(PH_LO+PH_PLUG+PH_SENS+PH_STACK)
  shift(PH_PLUG+PH_SENS,(0,0,24*(1-ramp(q,0,.45))));shift(PH_STACK,(0,0,24*(1-ramp(q,.5,1))))
 elif view=='shell':
  show(PH_LO+PH_PLUG+PH_SENS+PH_STACK+PH_UP+PH_SCREWS)
  shift(PH_UP,(0,0,30*(1-ramp(q,0,.5))));shift(PH_SCREWS,(0,0,-16*(1-ramp(q,.55,.9))))
 elif view=='cartridge':
  show(PHEAD);shift(CART,(24*(1-ramp(q,0,.5)),0,0));rotx(CART,-30*(1-ramp(q,.55,.9)))
 elif view=='vibration':
  show(VH_LO+VH_PLUG+VH_BOARD+VH_DOME)
  shift(keys('REF_CoinMotor'),(-14*(1-ramp(q,0,.25)),0,0));shift(VH_PLUG,(0,0,22*(1-ramp(q,.3,.5))))
  shift(VH_BOARD,(0,0,22*(1-ramp(q,.5,.7))));shift(VH_DOME,(0,0,26*(1-ramp(q,.75,1))))
 elif view=='vibclose':
  show(VH_LO+VH_PLUG+VH_BOARD+VH_DOME+VH_UP+VH_SCREWS)
  shift(VH_UP,(0,0,28*(1-ramp(q,0,.55))));shift(VH_SCREWS,(0,0,-16*(1-ramp(q,.6,.95))))
 elif view=='attach':
  # Head enters 35 deg clockwise seen from the tip (negative about +X), then twists to 0; the plug carrier turns with it.
  show(CLOSED+PHEAD);shift(PHEAD,(40*(1-ramp(q,0,.45)),0,0))
  turn=1-ramp(q,.5,.9);rotx(PHEAD,-35*turn);rotx(CARRIER,-35.75*turn)
 elif view=='check':
  show([n for n in PHEAD if n not in CART]+TIP);shift(TIP,(20*(1-ramp(q,0,.45)),0,0));rotx(TIP,-30*(1-ramp(q,.5,.85)))

CROP_X={'attach':98};UPPER_BESIDE=62;HEEL_DROP=30
def fit(view):
 cam.rotation_euler=Vector(DIRS[view]).to_track_quat('Z','Y').to_euler();rot=cam.rotation_euler.to_matrix();inv=rot.inverted();pts=[]
 for q in [0,.4,.7,1]:
  pose(view,q);bpy.context.view_layer.update()
  for n,o in O.items():
   if not o.hide_render:pts.extend(inv@w for w in (o.matrix_world@Vector(c) for c in o.bound_box) if w.x>=CROP_X.get(view,-1e9))
 mn=Vector(tuple(min(p[i] for p in pts) for i in range(3)));mx=Vector(tuple(max(p[i] for p in pts) for i in range(3)));mid=(mn+mx)/2
 cam.data.ortho_scale=max((mx.x-mn.x)*1.18,(mx.y-mn.y)*1.18*1.4);cam.location=rot@Vector((mid.x,mid.y,mx.z+400));bpy.context.view_layer.update()

def project(pt):
 v=world_to_camera_view(s,cam,Vector(pt));return [round(v.x*1400,2),round((1-v.y)*1000,2)]
def objpoint(n,pt):return project(O[n].matrix_world@Vector(pt))
def annotations(view):
 L={
 'inserts':{'Heel inserts, upper half':objpoint('REF_Heel_Insert_M3_1',(5.6,-17.6,.2)),'Middle inserts':objpoint('Insert_2',(85,16,-.1)),'Nose inserts':objpoint('REF_Nose_Insert_M3_1',(128.5,16,-.2))},
 'power':{'18650 cell':objpoint('REF_18650_67x18p6',(45,0,-.4)),'TP4056 on tray 04':objpoint('REF_TP4056_USB_C_Protected',(104,-8,-9.4)),'USB-C side slot':project((104.5,-25.4,-7.8))},
 'storage':{'microSD, card slot forward':objpoint('REF_MicroSD_Mini_SPI',(108,0,7.2)),'Boost on shelf 20':objpoint('REF_TPS61088_Boost_40x22',(115,5,14.4)),'4 x M2 x 8':objpoint('ShelfScrew_4_head',(116.6,11,11.2))},
 'controller':{'ESP32, header pins down through tray 03':objpoint('REF_ESP32_DevKit_38pin',(45,0,9)),'USB-C toward the heel':objpoint('REF_ESP32_DevKit_38pin',(1.4,0,8.8)),'Cable-tie passage':objpoint('03_Controller_Tray',(15.9,-15.4,2.55))},
 'display':{'Display face-down':objpoint('REF_OLED_096in_SSD1306',(40,0,23.1)),'Retainer 30 + 2 x M2 x 8':objpoint('RetScrew_1_head',(23.4,0,19.7)),'Slide switch':objpoint('REF_Power_Slide_Switch',(9.5,0,17.6))},
 'plug':{'Button platform 29':objpoint('29_Button_Platform',(77,8,14)),'Plug into carrier 60':objpoint('60_Plug_Carrier',(135,-6,6)),'Wire clamp 14':objpoint('14_Handle_Wire_Clamp',(117,-10,.8))},
 'close':{'Carrier disc into the nose groove':objpoint('60_Plug_Carrier',(132,-7.6,7.6)),'4 x M3 x 16 from above':objpoint('HScrew_2_head',(85,16,11.6)),'2 x M3 x 16 from below':objpoint('REF_Heel_Screw_M3x16_1',(5.6,-17.6,-10.5))},
 'magnet':{'Magnet stack, flush at the rear':objpoint('REF_Magnet_Stack',(155.5,0,-1)),'Magnet cap 65':objpoint('65_Magnet_Cap',(158,-2,2.2)),'Brass M2 nut':objpoint('REF_Brass_Nut_M2',(161.4,-1,1.6))},
 'carriage':{'Brass M2 x 30 from the tip end':objpoint('REF_Brass_Screw_M2x30',(191,0,1.9)),'Spacer 68 between 66 and 67':objpoint('68_Carriage_Spacer',(172,0,3)),'Magnet cap 65 last':objpoint('65_Magnet_Cap',(158,0,3))},
 'sensor':{'Pin 1 (3V3) at the bottom':objpoint('REF_PH_Pin_1_3V3',(136,0,-3.8)),'Plug holder 63':objpoint('63_Pressure_Plug_Holder',(142,-4,7)),'49E, flat face forward':objpoint('REF_49E_Hall_TO92S',(150.5,-1,1.2))},
 'layin':{'Holder + puck behind the lip':objpoint('64_Hall_Puck',(148,-3,3)),'Rims in both grooves':objpoint('67_Spiral_Diaphragm_B',(182,-6.7,6.7)),'Key points up':objpoint('69_Carriage_Front',(190,0,6.6))},
 'shell':{'Upper shell 61':objpoint('61_Pressure_Shell_Upper',(165,-8.8,8.8)),'M2 x 8: rear + front pairs':objpoint('REF_PH_Shell_Screw_2_M2x8',(146.5,-6.6,-4.9)),'M2 x 12: middle pair':objpoint('REF_PH_Shell_Screw_4_M2x12',(172.3,-6.6,-7.4))},
 'cartridge':{'Hold the blue tip':objpoint('69_Carriage_Front',(198,-2.4,-2.4)),'Cartridge 70: push, twist 30 degrees':objpoint('70_Filament_Cartridge',(203,-2,2)),'38 mm filament':objpoint('REF_Nylon_Filament',(225,0,.4))},
 'vibration':{'Holder 76, pin 1 down':objpoint('76_Vibration_Plug_Holder',(142,-4,7)),'Driver board, parts up':objpoint('REF_Vibration_Driver_20x10',(160,0,4.8)),'Motor inside dome 77':objpoint('REF_CoinMotor_10x2_Fafeicy',(175.2,-2,3))},
 'vibclose':{'Upper shell 74':objpoint('74_Vibration_Shell_Upper',(155,-8.8,8.8)),'M2 x 8: rear pair':objpoint('REF_VH_Shell_Screw_2_M2x8',(146.5,-6.6,-4.9)),'M2 x 12: front pair':objpoint('REF_VH_Shell_Screw_4_M2x12',(166,-7.6,-6.5))},
 'attach':{'Head seam':objpoint('62_Pressure_Shell_Lower',(178,-11.6,0)),'Handle seam':project((100,-23,0)),'Push in, twist 35 degrees':project((150,-9.6,9.6))},
 'check':{'Bench tip 71: push, twist 30 degrees':objpoint('71_Bench_Calibration_Tip',(206,-2.8,2.8)),'Hold the blue tip':objpoint('69_Carriage_Front',(198,-2.4,-2.4)),'Hall sensor inside':project((150.5,-12,4))},
 }
 return L.get(view,{})

def render(path):s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
CARD_AXIAL=['60','63','64','65','68','69','70','71','76','77']
# Individual identification views; each card is scaled separately.
if a.preview and not a.only:
 for pid,title in PARTS:
  n=next(n for n in O if n.startswith(pid+'_'))
  for o in O.values():o.hide_render=True;o.location=(0,0,0);o.rotation_euler=(0,0,0)
  O[n].hide_render=False;pts=[O[n].matrix_world@Vector(c) for c in O[n].bound_box]
  direction=Vector((1,-1.3,.9)) if pid in CARD_AXIAL else Vector((.5,-.8,1.5))
  if pid in ['66','67']:direction=Vector((1,-.25,.2))
  if pid in ['02','61','74']:direction=Vector((.5,-.8,-1.5))
  cam.rotation_euler=direction.to_track_quat('Z','Y').to_euler();rot=cam.rotation_euler.to_matrix();inv=rot.inverted();pp=[inv@c for c in pts];mn=Vector(tuple(min(c[i] for c in pp) for i in range(3)));mx=Vector(tuple(max(c[i] for c in pp) for i in range(3)));mid=(mn+mx)/2
  cam.data.ortho_scale=max(mx.x-mn.x,(mx.y-mn.y)*1.4)*1.2;cam.location=rot@Vector((mid.x,mid.y,mx.z+400));s.render.resolution_percentage=50
  render(A/f'part_{pid}.png')
 s.render.resolution_percentage=100
for view in ['hero']+VIEWS+(DETAIL_VIEWS if a.preview else []):
 if a.only and view not in a.only.split(','):continue
 fit(view)
 if a.preview:
  for label,q in ([('end',1)] if view=='hero' or view in DETAIL_VIEWS else [('start',0),('detail',.28),('end',1)]):
   pose(view,q);bpy.context.view_layer.update();render(A/f'{view}_{label}.png');(A/f'{view}_{label}.json').write_text(json.dumps(annotations(view)))
 if a.render and view in VIEWS:
  dest=A/'motion24'/view;dest.mkdir(parents=True,exist_ok=True)
  for f in range(97):
   file=dest/f'{f:04}.png'
   if file.exists():continue
   pose(view,f/96);bpy.context.view_layer.update();render(file)
  print('VIEW_COMPLETE',view,flush=True)
pose('hero',1);fit('hero');bpy.ops.wm.save_as_mainfile(filepath=str(GUIDE/f'{NAME}.blend'))
print('GUIDE_GEOMETRY_COMPLETE',flush=True)
