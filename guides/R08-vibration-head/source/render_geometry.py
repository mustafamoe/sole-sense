"""Actual R08 CAD meshes, new isolated Blender scene; explanatory assembly poses."""
import bpy,sys,json,math,argparse
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from content import ROOT,GUIDE
A=GUIDE/'assets';R=ROOT/'revisions/R08'
p=argparse.ArgumentParser();p.add_argument('--preview',action='store_true');p.add_argument('--render',action='store_true');p.add_argument('--only');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.name='R08 vibration head assembly guide';s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1400;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.fps=24
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='OBJECT';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.15;sh.curvature_valley_factor=1.05
s.view_settings.view_transform='Standard';s.view_settings.look='None'
O={};names=['10_Vibration_Head_Body','11_Vibration_Dome_Cap','REF_CoinMotor_10x2p7','REF_Vibration_Driver_Reserve_6x20x10','01_Handle_Lower','02_Handle_Upper','12_Button_Cap','32_Collar_Safety_Slider','33_Captive_Collar_Right','40_Captive_Collar_Left','REF_OLED_Adafruit938_35p6x33x6p2']
for n in names:
 bpy.ops.wm.stl_import(filepath=str(R/'reference'/f'{n}.stl'));o=bpy.context.object;o.name=n;O[n]=o
 for f in o.data.polygons:f.use_smooth=True
 mod=o.modifiers.new('CAD sharp edges','EDGE_SPLIT');mod.split_angle=.52
 c=(.80,.83,.82)
 if n.startswith(('32_','33_','40_')):c=(.12,.62,.53)
 if n.startswith('REF_Coin'):c=(.90,.65,.27)
 if n.startswith('REF_Vibration'):c=(.13,.54,.43)
 if n.startswith('REF_OLED'):c=(.07,.13,.15)
 o.color=(*c,1)
BODY='10_Vibration_Head_Body';CAP='11_Vibration_Dome_Cap';MOTOR='REF_CoinMotor_10x2p7';DRIVER='REF_Vibration_Driver_Reserve_6x20x10';SLIDE='32_Collar_Safety_Slider';COLLAR=['33_Captive_Collar_Right','40_Captive_Collar_Left'];HANDLE=['01_Handle_Lower','02_Handle_Upper','12_Button_Cap','REF_OLED_Adafruit938_35p6x33x6p2']
# Copies are display-only cutaways; all printed meshes remain unchanged.
def cut_copy(n,new,loc,size):
 o=O[n].copy();o.data=O[n].data.copy();s.collection.objects.link(o);o.name=new
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);c=bpy.context.object;c.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('Illustrative cutaway','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=c;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(c,do_unlink=True);O[new]=o
cut_copy(BODY,'Body_cutaway',(169,-17,22),(31,36,32))
for n in ['01_Handle_Lower','02_Handle_Upper']:cut_copy(n,n+'_cropped',(0,0,0),(222,150,150))
# Fastener envelopes: diameter/length from historical starting suggestion only.
def cylinder(n,r,depth,loc,color,axis='X'):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth,location=loc);o=bpy.context.object;o.name=n
 if axis=='X':o.rotation_euler.y=math.pi/2
 bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);o.color=(*color,1)
 for f in o.data.polygons:f.use_smooth=True
 mod=o.modifiers.new('Edges','EDGE_SPLIT');mod.split_angle=.52;O[n]=o;return o
SCREWS=[]
for i,deg in enumerate([90,210,330],1):
 y=22*math.cos(math.radians(deg));z=22*math.sin(math.radians(deg));shank=cylinder(f'Cap_screw_{i}_shank',1.25,8,(170,y,z),(.86,.69,.36));head=cylinder(f'Cap_screw_{i}_head',2.4,1.7,(174.85,y,z),(.86,.69,.36));SCREWS += [shank.name,head.name]
cylinder('Adhesive_film',4.8,.15,(171.375,0,0),(.18,.7,.66))
# Lead routes are explanatory, with service slack; no connector pin allocation is invented.
wire_orig={}
def curve(n,pts,color,r=.42):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for q,pt in zip(sp.bezier_points,pts):q.co=pt;q.handle_left_type='AUTO';q.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,cu);s.collection.objects.link(o);o.color=(*color,1);O[n]=o;wire_orig[n]=[Vector(pt) for pt in pts]
for k,z in enumerate([-.55,.55]):
 color=(.85,.19,.14) if k==0 else (.13,.36,.8)
 curve('Motor_lead_'+str(k),[(168.55,-4.6,z),(167.8,-6,z),(166,-10,z)],color)
 curve('Route_'+str(k),[(168.55,-4.6,z),(167.8,-7,z),(166,-12,3+z),(164,-21,7+z),(158,-21,7+z),(155,-15,10+z),(156,-10,12+z)],color)
# Draw restraint straps through the documented anchor region, as illustrative envelopes.
for i,x in enumerate([157.5,163.5]):curve('Tie_'+str(i),[(x,-20,8.4),(x,-18.6,5.5),(x,-20,-1.5),(x,-23.4,-1.5),(x,-23.4,5.8),(x,-21.6,8.4),(x,-20,8.4)],(.15,.20,.21),.4)
WIRE=['Route_0','Route_1'];TIES=['Tie_0','Tie_1'];SHORT=['Motor_lead_0','Motor_lead_1'];HEAD=[BODY,CAP,MOTOR,DRIVER]+SCREWS
ALLHEAD=HEAD+WIRE+TIES
REST={n:o.location.copy() for n,o in O.items()}
VIEWS=['hero','parts','motor','driver','route','close','joint']
DIRS={'hero':(.9,-1.6,1.2),'parts':(1,-1.8,1.1),'motor':(-2,-1.0,1.0),'driver':(2,-1.6,1.5),'route':(2,-1.5,1.5),'close':(1.5,-1.7,1.1),'joint':(.8,-2.0,1.35)}
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=4000

def smooth(q):q=max(0,min(1,q));return q*q*(3-2*q)
def ramp(q,a,b):return smooth((q-a)/(b-a))
def show(ns):
 for n in ns:O[n].hide_render=False

def shift(ns,v):
 for n in ns:O[n].location+=Vector(v)

def pose(view,q):
 for n,o in O.items():o.hide_render=True;o.location=REST[n].copy();o.rotation_euler=(0,0,0)
 for n,pts in wire_orig.items():
  for v,pt in zip(O[n].data.splines[0].bezier_points,pts):v.co=pt
 if view=='hero':show(HEAD+HANDLE+COLLAR+[SLIDE]);return
 if view=='parts':
  show([BODY,CAP,MOTOR,DRIVER]);shift([BODY],(-22,0,0));shift([CAP],(30,0,0));shift([MOTOR],(20,-38,-12));shift([DRIVER],(-32,-38,-30));return
 if view=='motor':
  show([CAP,MOTOR,'Adhesive_film']+SHORT);shift([MOTOR]+SHORT,(-17*(1-smooth(q)),0,0));return
 if view=='driver':
  show(['Body_cutaway',DRIVER]);shift([DRIVER],(17*(1-smooth(q)),0,14*(1-smooth(q))));return
 if view=='route':
  show(['Body_cutaway',DRIVER,CAP,MOTOR]+WIRE+TIES);shift([CAP,MOTOR],(26,0,0))
  for n in WIRE:
   for i,(v,pt) in enumerate(zip(O[n].data.splines[0].bezier_points,wire_orig[n])):v.co=pt+Vector((26*[1,1,.85,.6,.3,.1,0][i],0,0))
  for n in TIES:O[n].hide_render=q<.3
  return
 if view=='close':
  show(ALLHEAD);delta=26*(1-ramp(q,0,.45));shift([CAP,MOTOR],(delta,0,0))
  for n in WIRE:
   for i,(v,pt) in enumerate(zip(O[n].data.splines[0].bezier_points,wire_orig[n])):v.co=pt+Vector((delta*[1,1,.85,.6,.3,.1,0][i],0,0))
  for j in range(3):shift(SCREWS[j*2:j*2+2],(delta+19*(1-ramp(q,.45+j*.16,.61+j*.16)),0,0))
  return
 if view=='joint':
  show(HEAD+['01_Handle_Lower_cropped','02_Handle_Upper_cropped',SLIDE]+COLLAR)
  # Start with head seated: retract slider, unlock collar, withdraw, reinsert, lock, relatch.
  slide=-5*ramp(q,0,.12)+5*ramp(q,.90,1)
  turn=-math.radians(30)*ramp(q,.14,.28)+math.radians(30)*ramp(q,.76,.88)
  head=24*ramp(q,.30,.46)-24*ramp(q,.53,.70)
  O[SLIDE].location.x=slide
  for n in COLLAR:O[n].rotation_euler.x=turn
  shift(HEAD,(head,0,0));return

def fit(view):
 rot=Vector(DIRS[view]).to_track_quat('Z','Y').to_matrix();cam.rotation_euler=rot.to_euler();inv=rot.inverted();pts=[]
 for q in [0,.2,.4,.6,.8,1]:
  pose(view,q);bpy.context.view_layer.update()
  for o in O.values():
   if not o.hide_render:pts.extend(inv@(o.matrix_world@Vector(c)) for c in o.bound_box)
 mn=Vector([min(p[i] for p in pts) for i in range(3)]);mx=Vector([max(p[i] for p in pts) for i in range(3)]);mid=(mn+mx)/2
 cam.data.ortho_scale=max((mx.x-mn.x)*1.18,(mx.y-mn.y)*1.18*1.4);cam.location=rot@Vector((mid.x,mid.y,mx.z+400));bpy.context.view_layer.update()
def pt(n,v):
 p=world_to_camera_view(s,cam,O[n].matrix_world@Vector(v));return [round(p.x*1400,2),round((1-p.y)*1000,2)]
def labels(view):
 if view=='hero':return {'10 body':pt(BODY,(164,-26,0)),'11 dome cap':pt(CAP,(182,0,4))}
 if view=='parts':return {'10 body':pt(BODY,(164,-22,9)),'11 dome cap':pt(CAP,(180,0,5)),'1201 coin motor':pt(MOTOR,(170,0,0)),'Driver size reserve':pt(DRIVER,(158,0,19))}
 if view=='motor':return {'Rear of cap 11':pt(CAP,(171,15,0)),'Seat flat in the pocket':pt(MOTOR,(168.55,0,0)),'Leads through the notch':pt('Motor_lead_0',(167.8,-6,0))}
 if view=='driver':return {'20 x 10 x 6 mm reserve':pt(DRIVER,(158,0,19)),'Three screw bosses':pt('Body_cutaway',(170,19.05,-11))}
 if view=='route':return {'Two tie anchors':pt('Body_cutaway',(161,-21,5)),'Leave service slack':pt(CAP,(170,-7,0)),'Board stays fixed':pt(DRIVER,(158,-8,14))}
 if view=='close':return {'Align the cap spigot':pt(CAP,(170.8,20,4)),'Screws enter from front':pt('Cap_screw_3_head',(0,0,0))}
 if view=='joint':return {'Slide back / forward 5 mm':pt(SLIDE,(134,0,34)),'Turn collar 30 degrees':pt(COLLAR[1],(153,-30,0)),'Keep head key aligned':pt(BODY,(147,0,23))}
 return {}
def render(file):s.render.filepath=str(file);bpy.ops.render.render(write_still=True)
report=[]
for view in VIEWS:
 if a.only and view not in a.only.split(','):continue
 fit(view)
 if a.preview:
  for phase,q in [('start',0),('detail',.45),('end',1)]:
   pose(view,q);bpy.context.view_layer.update();render(A/f'{view}_{phase}.png');(A/f'{view}_{phase}.json').write_text(json.dumps(labels(view)))
 if a.render and view not in ['hero','parts']:
  folder=A/'motion'/view;folder.mkdir(parents=True,exist_ok=True);count=241 if view=='joint' else 121
  for f in range(count):
   q=f/(count-1);pose(view,q);bpy.context.view_layer.update();dest=folder/f'{f:04}.png'
   if not dest.exists():render(dest)
   if view=='joint':
    report.append({'frame':f,'head_rotation_deg':math.degrees(O[BODY].rotation_euler.x),'collar_rotation_deg':math.degrees(O[COLLAR[0]].rotation_euler.x),'slider_dx_mm':O[SLIDE].location.x,'head_dx_mm':O[BODY].location.x})
  print('VIEW_COMPLETE',view,flush=True)
if report:
 assert all(abs(r['head_rotation_deg'])<1e-7 for r in report)
 assert min(r['collar_rotation_deg'] for r in report)>=-30.00001
 assert min(r['slider_dx_mm'] for r in report)>=-5.00001
 assert all(r['slider_dx_mm']<-4.999 for r in report if abs(r['collar_rotation_deg'])>.001)
 (GUIDE/'motion_checks.json').write_text(json.dumps({'description':'Kinematic illustration only. Head remains stationary in rotation; collar rotates only with slider retracted.','samples':report},indent=2))
pose('hero',1);fit('hero');bpy.ops.wm.save_as_mainfile(filepath=str(GUIDE/'SoleSense_Vibration_Head_Guide.blend'))
print('GEOMETRY_READY',flush=True)
