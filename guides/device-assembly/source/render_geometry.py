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
SHELLC=(.79,.82,.82);TRAY=(.13,.65,.56);BOARD=(.16,.42,.3);BLUE=(.28,.58,.78);ORANGE=(.91,.34,.20);GOLD=(.85,.68,.33);BRASS=(.78,.6,.25);DARKC=(.12,.14,.16)
O={}
for d in json.loads((R/'source/assembly_manifest.json').read_text()):
 if d['group']=='Legacy_contact_concept' or d['name'].startswith(('38_','39_','52_','53_','58_','59_')):continue
 bpy.ops.wm.stl_import(filepath=str(R/d['assembly_mesh']));o=bpy.context.object;o.name=d['name'];O[o.name]=o
 for face in o.data.polygons:face.use_smooth=True
 mod=o.modifiers.new('Sharp CAD edges','EDGE_SPLIT');mod.split_angle=.52
 n=o.name;c=SHELLC
 if n.startswith(('03_','04_','05_','14_','20_','29_','30_','12_','47_','51_','56_','57_','32_','33_','40_')):c=TRAY
 if n.startswith(('44_','46_','49_')):c=BLUE
 if n.startswith(('50_','55_','REF_Magnet_Stack')):c=ORANGE
 if n.startswith(('REF_ESP32','REF_TPS61088','REF_MicroSD','REF_TP4056','REF_Vibration_Driver')):c=BOARD
 if n.startswith(('REF_OLED','REF_Head_Harness','REF_Button','REF_Power_Slide')):c=DARKC
 if n.startswith('REF_18650'):c=(.2,.33,.62)
 if n.startswith('REF_49E'):c=(.48,.35,.65)
 if n.startswith(('REF_Hall','REF_CoinMotor')):c=(.68,.66,.6)
 if d['group']=='Fasteners' or n.startswith(('REF_Service','REF_Sensor_Adjust','REF_Cartridge_Lock')):c=GOLD
 o.color=(*c,1)
def cylinder(name,r,p0,p1,color=GOLD):
 # Baked at world coordinates so poses can offset location from zero.
 p0,p1=Vector(p0),Vector(p1);v=p1-p0
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=v.length,location=(p0+p1)/2,rotation=v.to_track_quat('Z','Y').to_euler())
 o=bpy.context.object;o.name=name;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.color=(*color,1);O[name]=o;return o
def screw(name,axis_head,axis_tip,head_r,head_h,r):
 h,t=Vector(axis_head),Vector(axis_tip);u=(h-t).normalized()
 cylinder(name+'_shank',r,t,h);cylinder(name+'_head',head_r,h,h+u*head_h)
# Purchased fasteners and inserts that the CAD does not model as solids.
BOSSES=[(6,-13),(6,13),(85,-16),(85,16),(132,-18),(132,18)]
for i,(x,y) in enumerate(BOSSES,1):
 cylinder(f'Insert_{i}',2.15,(x,y,-4.35),(x,y,-.1),BRASS);screw(f'HScrew_{i}',(x,y,10),(x,y,-6),2.85,1.65,1.5)
for i,x in enumerate([23.4,56.6],1):screw(f'RetScrew_{i}',(x,0,21),(x,0,29),1.75,1.3,1)
for i,(x,y) in enumerate([(89.4,-11),(89.4,11),(116.6,-11),(116.6,11)],1):screw(f'ShelfScrew_{i}',(x,y,9.9),(x,y,1.9),1.75,1.3,1)
for i,y in enumerate([-6.5,6.5],1):screw(f'PlatScrew_{i}',(81.5,y,14),(81.5,y,6),1.75,1.3,1)
for i,y in enumerate([-16,-4],1):screw(f'ClampScrew_{i}',(117,y,.8),(117,y,-7.2),1.75,1.3,1)
for i,z in enumerate([-29,29],1):
 screw(f'CollarBolt_{i}',(151.5,-11.8,z),(151.5,13.2,z),1.75,1.3,1);cylinder(f'CollarNut_{i}',2.3,(151.5,11.8,z),(151.5,13.4,z),GOLD)
screw('SliderScrew_1',(129.5,0,30.4),(129.5,0,22.4),1.75,1.3,1)
for i,ang in enumerate([90,210,330],1):
 y=22*math.cos(math.radians(ang));z=22*math.sin(math.radians(ang));screw(f'DomeScrew_{i}',(174,y,z),(166,y,z),2.85,1.65,1.5)
# Additional nut envelopes at the pressure-head pocket centres.
def clone_nut(name,src,at):
 base=O[src];o=base.copy();o.data=base.data.copy();s.collection.objects.link(o);o.name=name
 pts=[v.co for v in o.data.vertices];c=(Vector((min(v.x for v in pts),min(v.y for v in pts),min(v.z for v in pts)))+Vector((max(v.x for v in pts),max(v.y for v in pts),max(v.z for v in pts))))/2
 for v in o.data.vertices:v.co+=Vector(at)-c
 O[name]=o;return o
for i,y in enumerate([0,14],1):clone_nut('Sensor_Nut_'+str(i),'REF_Lid_Nut_1_1',(170,y,-17.8))
clone_nut('Cartridge_Nut','REF_Flexure_Moving_Nut_1',(240,0,11.6))
clone_nut('Cover_Service_Nut','REF_Lid_Nut_1_1',(226,7,17.4))
for i,(x,y) in enumerate([(235.5,-15.8),(235.5,15.8),(226,7)],1):clone_nut('Bridge_Nut_'+str(i),'REF_Lid_Nut_1_1',(x,y,17.4))
# Illustrative sensor wires along fixed structure to the rear opening.
for i,y in enumerate([5.73,7,8.27]):
 cu=bpy.data.curves.new('Wire route','CURVE');cu.dimensions='3D';cu.bevel_depth=.42;cu.bevel_resolution=2
 sp=cu.splines.new('POLY');pts=[(170.2,y,-9),(170.2,y,-12),(167.6,y,-12),(167.6,y,-6),(160,y,-6),(150,y*.15,-1.3)]
 sp.points.add(len(pts)-1)
 for v,pt in zip(sp.points,pts):v.co=(*pt,1)
 o=bpy.data.objects.new('Wire_'+str(i),cu);s.collection.objects.link(o);o.color=(*[(.7,.24,.17),(.18,.23,.26),(.85,.61,.18)][i],1);O[o.name]=o
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='Guide camera';cam.data.type='ORTHO';cam.data.clip_end=5000;s.camera=cam

def keys(*prefix):return [n for n in O if n.startswith(prefix)]
# Handle groups.
LOW=keys('01_');INSERTS=keys('Insert_');BATT=keys('REF_18650');CHG=keys('04_','REF_TP4056')
SDT=keys('05_','REF_MicroSD');SHELF=keys('20_','REF_TPS61088');SHELFS=keys('ShelfScrew');CTRL=keys('03_','REF_ESP32')
BUTTON=keys('29_','REF_Button');PLATS=keys('PlatScrew');CLAMP=keys('14_');CLAMPS=keys('ClampScrew');HARN=keys('REF_Head_Harness')
UP=keys('02_');OLED=keys('REF_OLED');RET=keys('30_');RETS=keys('RetScrew');CAP=keys('12_');SWITCH=keys('REF_Power_Slide')
HSCREWS=keys('HScrew');COLLAR=keys('33_','40_','CollarBolt','CollarNut');SLIDER=keys('32_','SliderScrew')
LOWER_ALL=LOW+INSERTS+BATT+CHG+SDT+SHELF+SHELFS+CTRL+BUTTON+PLATS+CLAMP+CLAMPS+HARN
UPPER_ALL=UP+OLED+RET+RETS+CAP+SWITCH
CLOSED=LOW+UP+CAP+HSCREWS+INSERTS
# Pressure head groups.
SHELL=keys('41_','42_','REF_Adaptor','REF_Flexure_Fixed_Nut','Sensor_Nut')
CARR=keys('44_','46_','REF_Magnet','REF_Flexure_Moving_Nut')
LOCK=keys('51_','REF_Cartridge','Cartridge_Nut')
MOVING=CARR+keys('57_','REF_Flexure_Moving_Screw')+LOCK
SENSOR=keys('47_','REF_49E','REF_Hall','REF_Sensor','Wire_')
BRIDGE=keys('55_','Bridge_Nut','REF_Lid_Screw_2')
PIN=keys('50_','REF_Service')
FIXED=keys('REF_Flexure_Fixed_Screw')
COVER=keys('43_','56_','REF_Lid_','Cover_Service')
BASE=SHELL+MOVING+FIXED
HEAD=BASE+SENSOR+COVER+keys('49_')
VIB=keys('10_','11_','REF_CoinMotor','REF_Vibration_Driver','DomeScrew')
VIEWS=['inserts','power','storage','controller','display','harness','close','collar','chassis','magnet','moving','lower','bridge','fixed','sensor','cover','vibration','attach','check']
DIRS={'hero':(1.0,-1.7,1.0),'inserts':(.55,-1.2,1.6),'power':(.55,-1.3,1.6),'storage':(.75,-1.1,1.6),'controller':(.5,-1.2,1.7),'display':(.45,-1,-1.6),'harness':(.85,-1.0,1.6),'close':(.6,-1.4,1.3),'collar':(-.9,-1.5,1.0),
 'chassis':(-1.1,-1.2,-1.5),'magnet':(-1.2,-1.8,1.25),'moving':(.65,-1.4,-1.6),'lower':(.65,-1.3,1.65),'bridge':(.8,-1.2,1.65),'fixed':(.15,-.5,2.6),'sensor':(-.9,1.4,1.5),'cover':(.6,-1.4,1.5),
 'vibration':(1.2,-1.4,1.1),'attach':(.8,-1.7,1.0),'check':(1.0,-1.6,1.3),
 'post_nuts':(.4,1,-1.5),'cover_nuts':(.4,-.8,-1.8),'bridge_nuts':(.2,-.8,-1.8),'sensor_close':(1.2,-2,1.5),'cassette':(0,-.15,2),'ports':(-1.4,-1.3,.7)}
DETAIL_VIEWS=['post_nuts','cover_nuts','bridge_nuts','sensor_close','cassette','ports']
def ease(q):q=max(0,min(1,q));return q*q*(3-2*q)
def ramp(q,a,b):return ease((q-a)/(b-a))
def show(names):
 for n in names:O[n].hide_render=False
def shift(names,v):
 for n in names:O[n].location+=Vector(v)
def visibility(names,state):
 for n in names:O[n].hide_render=not state
def rotx(names,deg):
 for n in names:O[n].rotation_euler.x=math.radians(deg)

def pose(view,q):
 for o in O.values():o.hide_render=True;o.location=(0,0,0);o.rotation_euler=(0,0,0)
 if view=='post_nuts':show(keys('44_','REF_Magnet_Nut','REF_Flexure_Moving_Nut'));return
 if view=='cover_nuts':show(keys('43_','REF_Lid_Nut','Cover_Service'));return
 if view=='bridge_nuts':show(keys('55_','Bridge_Nut'));return
 if view=='sensor_close':show(keys('47_','REF_49E','REF_Hall','REF_Magnet_Stack','46_'));return
 if view=='cassette':show(keys('57_'));return
 if view=='ports':show(CLOSED+COLLAR+SLIDER);return
 if view=='hero':show(CLOSED+COLLAR+SLIDER+HEAD);return
 if view=='inserts':
  show(LOW+INSERTS);shift(INSERTS,(0,0,16*(1-ramp(q,0,1))))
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
 elif view=='harness':
  show(LOWER_ALL)
  shift(BUTTON,(0,0,22*(1-ramp(q,0,.3))));shift(PLATS,(0,0,22*(1-ramp(q,0,.3))+12*(1-ramp(q,.3,.45))))
  shift(CLAMP,(0,0,16*(1-ramp(q,.45,.75))));shift(CLAMPS,(0,0,16*(1-ramp(q,.45,.75))+12*(1-ramp(q,.75,1))))
 elif view=='close':
  show(LOWER_ALL+UPPER_ALL+HSCREWS);shift(UPPER_ALL,(0,0,48*(1-ramp(q,0,.6))));shift(HSCREWS,(0,0,48*(1-ramp(q,0,.6))+26*(1-ramp(q,.6,1))))
 elif view=='collar':
  show(CLOSED+COLLAR+SLIDER)
  shift(keys('33_','CollarNut'),(0,26*(1-ramp(q,0,.5)),0));shift(keys('40_'),(0,-26*(1-ramp(q,0,.5)),0))
  shift(keys('CollarBolt'),(0,-26*(1-ramp(q,0,.5))-20*(1-ramp(q,.5,.75)),0));shift(keys('CollarNut'),(0,14*(1-ramp(q,.5,.75)),0))
  shift(SLIDER,(0,0,16*(1-ramp(q,.75,.9))));shift(keys('SliderScrew'),(0,0,12*(1-ramp(q,.9,1))))
 elif view=='chassis':
  show(SHELL)
  shift(keys('41_'),(-15*(1-ramp(q,.1,.5)),0,0));shift(keys('REF_Adaptor_Screw'),(-28*(1-ramp(q,.5,1)),0,0))
  shift(keys('REF_Flexure_Fixed_Nut','Sensor_Nut'),(0,0,-10*(1-ramp(q,0,.4))))
 elif view=='magnet':
  show(CARR)
  shift(keys('REF_Magnet_Stack'),(-14*(1-ramp(q,0,.35)),0,0));shift(keys('46_','REF_Magnet_Stack'),(-24*(1-ramp(q,.35,.7)),0,0));shift(keys('REF_Magnet_Screw'),(-34*(1-ramp(q,.7,1)),0,0))
 elif view=='moving':
  show(CARR+keys('57_','REF_Flexure_Moving_Screw'))
  shift(keys('57_'),(0,0,-11*(1-ramp(q,0,.5))));shift(keys('REF_Flexure_Moving_Screw'),(0,0,-25*(1-ramp(q,.5,1))))
 elif view=='lower':
  show(SHELL+MOVING)
  shift(keys('51_','REF_Cartridge'),(0,0,16*(1-ramp(q,0,.3))+3));shift(['Cartridge_Nut'],(-10*(1-ramp(q,0,.15)),0,0))
  shift(MOVING,(0,0,33*(1-ramp(q,.3,1))))
 elif view=='bridge':
  show(BASE+BRIDGE+PIN);visibility(FIXED,False)
  shift(keys('55_','Bridge_Nut'),(0,0,22*(1-ramp(q,0,.4))));shift(keys('REF_Lid_Screw_2'),(0,0,-15*(1-ramp(q,.4,.7))));shift(PIN,(0,0,42*(1-ramp(q,.7,1))))
 elif view=='fixed':
  show(BASE+BRIDGE+PIN);shift(FIXED,(0,0,20*(1-ramp(q,0,1))))
 elif view=='sensor':
  show(BASE+SENSOR);visibility(keys('41_','REF_Adaptor'),False)
  shift(SENSOR,(0,0,17*(1-ramp(q,0,1))));visibility(keys('Wire_'),q>.9)
 elif view=='cover':
  show(BASE+SENSOR+COVER)
  shift(keys('43_','REF_Lid_Nut','Cover_Service'),(0,0,26*(1-ramp(q,0,.55))))
  shift(keys('56_'),(0,0,39*(1-ramp(q,.7,1))));shift(keys('REF_Lid_Screw'),(0,0,-20*(1-ramp(q,.55,.85))))
 elif view=='vibration':
  show(VIB)
  cap=keys('11_','REF_CoinMotor','DomeScrew');shift(cap,(30*(1-ramp(q,.6,.85)),0,0))
  shift(keys('REF_CoinMotor'),(-16*(1-ramp(q,0,.3)),0,0));shift(keys('REF_Vibration_Driver'),(0,0,22*(1-ramp(q,.3,.55))))
  shift(keys('DomeScrew'),(16*(1-ramp(q,.85,1)),0,0))
 elif view=='attach':
  show(CLOSED+COLLAR+SLIDER+HEAD+PIN);visibility(PIN,False)
  shift(HEAD,(46*(1-ramp(q,0,.55)),0,0));rotx(COLLAR,-30*(1-ramp(q,.6,.85)));shift(SLIDER,(-5*(1-ramp(q,.85,1)),0,0))
 elif view=='check':
  show(HEAD+PIN);shift(PIN,(0,0,40*ramp(q,.65,1)))
  shift(keys('51_','REF_Cartridge'),(0,0,3*(1-ramp(q,.5,.6))))
  for n in keys('49_'):
   o=O[n];o.location.x=24*(1-ramp(q,0,.35));o.rotation_euler.x=math.radians(30)*(1-ramp(q,.35,.5))

def fit(view):
 cam.rotation_euler=Vector(DIRS[view]).to_track_quat('Z','Y').to_euler();rot=cam.rotation_euler.to_matrix();inv=rot.inverted();pts=[]
 for q in [0,.4,.7,1]:
  pose(view,q);bpy.context.view_layer.update()
  for n,o in O.items():
   if not o.hide_render:pts.extend(inv@(o.matrix_world@Vector(c)) for c in o.bound_box)
 mn=Vector(tuple(min(p[i] for p in pts) for i in range(3)));mx=Vector(tuple(max(p[i] for p in pts) for i in range(3)));mid=(mn+mx)/2
 cam.data.ortho_scale=max((mx.x-mn.x)*1.18,(mx.y-mn.y)*1.18*1.4);cam.location=rot@Vector((mid.x,mid.y,mx.z+400));bpy.context.view_layer.update()

def project(pt):
 v=world_to_camera_view(s,cam,Vector(pt));return [round(v.x*1400,2),round((1-v.y)*1000,2)]
def objpoint(n,pt):return project(O[n].matrix_world@Vector(pt))
def annotations(view):
 L={
 'inserts':{'Heel inserts':objpoint('Insert_2',(6,13,-.1)),'Middle inserts':objpoint('Insert_4',(85,16,-.1)),'Front inserts':objpoint('Insert_6',(132,18,-.1))},
 'power':{'18650 cell':objpoint('REF_18650_67x18p6',(45,0,-.4)),'TP4056 on tray 04':objpoint('REF_TP4056_USB_C_Protected',(104,-8,-9.4)),'USB-C side opening':project((104.5,-26,-7.8))},
 'storage':{'microSD, card slot forward':objpoint('REF_MicroSD_Mini_SPI',(108,0,7.2)),'Boost on shelf 20':objpoint('REF_TPS61088_Boost_40x22',(115,5,14.4)),'4 x M2 x 8':objpoint('ShelfScrew_4_head',(116.6,11,11.2))},
 'controller':{'ESP32 on tray 03':objpoint('REF_ESP32_DevKit_38pin',(45,0,9)),'USB-C toward the heel':objpoint('REF_ESP32_DevKit_38pin',(9,0,8.8)),'Heel stops':objpoint('03_Controller_Tray',(9.4,-8,5.6))},
 'display':{'Display face-down':objpoint('REF_OLED_096in_SSD1306',(40,0,23.1)),'Retainer 30 + 2 x M2 x 8':objpoint('RetScrew_1_head',(23.4,0,19.7)),'Slide switch':objpoint('REF_Power_Slide_Switch',(9.5,0,17.6))},
 'harness':{'Button platform 29':objpoint('29_Button_Platform',(77,8,14)),'Wire clamp 14':objpoint('14_Handle_Wire_Clamp',(117,-10,.8)),'4-way connector':objpoint('REF_Head_Harness_Dupont_1x4',(150,0,1.3))},
 'close':{'6 x M3 x 16':objpoint('HScrew_4_head',(85,16,11.6)),'Display pod':objpoint('02_Handle_Upper',(40,0,30)),'Heel USB-C opening':project((0,0,7.25))},
 'collar':{'Collar halves 33 + 40':objpoint('33_Captive_Collar_Right',(150,26,10)),'2 x M2 x 25 + nuts':objpoint('CollarBolt_2_head',(151.5,-13,29)),'Slider 32 + M2 x 8':objpoint('32_Collar_Safety_Slider',(135,0,32))},
 'chassis':{'M2 rail nuts':objpoint('REF_Flexure_Fixed_Nut_1',(185.5,-21.6,-15.3)),'M3 sensor nuts':objpoint('Sensor_Nut_1',(170,0,-17.8)),'41 adaptor':objpoint('41_R04_Joint_Adaptor',(159,0,23))},
 'magnet':{'Magnet stack':objpoint('REF_Magnet_Stack',(176,7,0)),'46 holder':objpoint('46_Magnet_Retainer',(178,7,4)),'Post nut slots':project((215,11,-5.4))},
 'moving':{'Wide moving rail':objpoint('57_Printed_Flexure_080',(203,7.4,-11)),'Narrow fixed rail':objpoint('57_Printed_Flexure_080',(203,-22,-10)),'UP from below':objpoint('REF_Flexure_Moving_Screw_2',(215,7.4,-12))},
 'lower':{'Fixed-rail pads':project((185.5,-21.6,-11)),'Cartridge lock':objpoint('51_Cartridge_Lock_Knob',(240,0,18)),'Shoulder between stops':objpoint('44_Moving_Carriage',(226,7,-7))},
 'bridge':{'55 bridge':objpoint('55_Spring_Assembly_Bridge',(235,0,19)),'M3 x 20 service pin':objpoint('50_Service_Lock_Knob',(226,7,28)),'Two screws from below':objpoint('REF_Lid_Screw_2_1',(235.5,-15.8,-18))},
 'fixed':{'DOWN from above':objpoint('REF_Flexure_Fixed_Screw_1',(185.5,-21.6,-7)),'Front screw access notch':project((222.5,-21.6,19))},
 'sensor':{'Flat face toward magnet':objpoint('REF_49E_Hall_TO92S',(171,7,0)),'47 mount, 2 x M3 x 8':objpoint('47_Adjustable_Hall_Mount',(169,15,-11)),'Wires to rear opening':objpoint('Wire_1',(160,7,-6))},
 'cover':{'43 cover + 5 nuts':objpoint('43_Removable_Lid',(205,-13,23)),'Four M3 x 35 from below':objpoint('REF_Lid_Screw_2_1',(235.5,-15.8,-18))},
 'vibration':{'Motor in dome pocket':objpoint('REF_CoinMotor_10x2_Fafeicy',(170.3,0,5)),'Driver board':objpoint('REF_Vibration_Driver_Reserve_6x20x10',(158,0,19)),'3 x M3 x 8':objpoint('DomeScrew_1_head',(175.6,0,22))},
 'attach':{'Slider back first':objpoint('32_Collar_Safety_Slider',(140,0,36)),'Turn collar 30 degrees':objpoint('33_Captive_Collar_Right',(150,20,24)),'Plug in before pushing on':objpoint('REF_Head_Harness_Dupont_1x4',(150,0,1.3))},
 'check':{'Remove the WHOLE pin':objpoint('REF_Service_Pin_M3x20',(226,7,18)),'49 bench cartridge':objpoint('49_Bench_Calibration_Cartridge',(255.3,0,0)),'Lock tightened':project((240,0,18))},
 }
 out=L.get(view,{})
 if view=='moving':out['__arrows__']=[[project((x,7.4,-34)),project((x,7.4,-15))] for x in [188,215]]
 if view=='fixed':out['__arrows__']=[[project((x,-21.6,12)),project((x,-21.6,-4))] for x in [185.5,222.5]]
 return out

def render(path):s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
# Individual identification views; each card is scaled separately.
if a.preview and not a.only:
 for pid,title in PARTS:
  n=next(n for n in O if n.startswith(pid+'_'))
  for o in O.values():o.hide_render=True;o.location=(0,0,0);o.rotation_euler=(0,0,0)
  O[n].hide_render=False;pts=[O[n].matrix_world@Vector(c) for c in O[n].bound_box]
  direction=Vector((-1,-1.5,1.1)) if pid in ['44','46','47','48','49','10','11','33','40'] else Vector((.5,-.8,1.5))
  if pid=='57':direction=Vector((0,-.15,2))
  if pid=='02':direction=Vector((.5,-.8,-1.5))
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
