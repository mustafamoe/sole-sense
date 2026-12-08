"""Render verified CAD exports in background Blender; all dimensions are mm."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT=Path(__file__).resolve().parents[1];W,H=1800,1200
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.name='SoleSense slim-head prototype';s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=48
s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.world.color=(.6,.6,.6)
M={};objects={};md=json.loads((OUT/'source/assembly_manifest.json').read_text())
def smooth(o):
 for face in o.data.polygons:face.use_smooth=True
 mod=o.modifiers.new('Display normals at sharp edges','EDGE_SPLIT');mod.split_angle=math.radians(30);mod.use_edge_angle=True
def mat(key,c,metal=0,emit=False):
 if key in M:return M[key]
 m=bpy.data.materials.new(key);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=.4
 if emit:b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=1
 M[key]=m;return m
HIDDEN=['Vibration_head','Accessories']
for d in md:
 if d['group']=='Fit_coupons':continue
 bpy.ops.wm.stl_import(filepath=str(OUT/d['assembly_mesh']));o=bpy.context.object;o.name=d['name'];o['group']=d['group'];o['moving']=d['moving'];o['description']=d['description'];objects[o.name]=o
 smooth(o)
 o.data.materials.append(mat(str(d['color']),d['color'],.5 if d['group']=='Fasteners' or d['name'].startswith(('REF_PH_Pin','REF_VH_Pin','REF_Brass','REF_Hall_Lead')) else .05))
 o.hide_render=d['group'] in HIDDEN
def cube(name,loc,size,ma):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma);return o
floor=cube('Studio floor',(140,0,-31),(2000,2000,1),mat('Floor',(.83,.87,.86)))
for loc,power,size in [((80,-150,230),550000,230),((230,150,160),220000,180),((290,-60,110),180000,120)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.size=size;o.rotation_euler=(Vector((185,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=5000
fontpath='/System/Library/Fonts/Supplemental/Arial.ttf'
font=bpy.data.fonts.load(fontpath) if Path(fontpath).exists() else None
INK=mat('Ink',(.02,.055,.065),emit=True);MUTED=mat('Muted',(.16,.23,.25),emit=True);PAPER=mat('Paper',(.98,.99,.98),emit=True);ACCENT=mat('Accent',(.015,.36,.31),emit=True)
annotations=[]
def pworld(x,y,d=4):return cam.matrix_world@Vector(((x/W-.5)*cam.data.ortho_scale,(.5-y/H)*cam.data.ortho_scale*H/W,-d))
def text(body,x,y,size=28,ma=INK):
 cu=bpy.data.curves.new(body[:30],'FONT');cu.body=body;cu.size=size*cam.data.ortho_scale/W;cu.align_y='TOP'
 if font:cu.font=font
 ob=bpy.data.objects.new(body[:30],cu);s.collection.objects.link(ob);ob.location=pworld(x,y);ob.rotation_euler=cam.rotation_euler;cu.materials.append(ma);annotations.append(ob)
def panel(x,y,w,h):
 me=bpy.data.meshes.new('Panel');me.from_pydata([pworld(x,y,4.5),pworld(x+w,y,4.5),pworld(x+w,y+h,4.5),pworld(x,y+h,4.5)],[],[(0,1,2,3)]);o=bpy.data.objects.new('Panel',me);s.collection.objects.link(o);me.materials.append(PAPER);annotations.append(o)
def leader(x,y,target):
 pt=world_to_camera_view(s,cam,Vector(target));end=(pt.x*W,(1-pt.y)*H)
 cu=bpy.data.curves.new('Leader','CURVE');cu.dimensions='3D';cu.bevel_depth=cam.data.ortho_scale/W*.9;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(1)
 for v,p in zip(sp.points,[(x,y),end]):v.co=(*pworld(*p,d=4.2),1)
 ob=bpy.data.objects.new('Leader',cu);s.collection.objects.link(ob);cu.materials.append(ACCENT);annotations.append(ob)
def label(title,detail,x,y,target,width=440):
 panel(x-10,y-8,width,82);text(title,x,y,27,ACCENT);text(detail,x,y+36,21,MUTED)
 pt=world_to_camera_view(s,cam,Vector(target));ex,ey=pt.x*W,(1-pt.y)*H
 # Connect from the nearest panel edge so leaders never cross their own text.
 sx=max(x-10,min(x+width-10,ex));sy=max(y-8,min(y+74,ey))
 leader(sx,sy,target)
def setup(loc,target,scale,title,subtitle):
 for o in annotations:bpy.data.objects.remove(o,do_unlink=True)
 annotations.clear()
 for o in objects.values():o.location=(0,0,0);o.rotation_euler=(0,0,0);o.hide_render=o['group'] in HIDDEN
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;bpy.context.view_layer.update()
 panel(0,0,W,150);text('SOLESENSE  /  SLIM HEAD PROTOTYPE',48,23,22,ACCENT);text(title,48,62,42);text(subtitle,49,114,23,MUTED)
 panel(0,1084,W,116);text('Swappable slim heads + built-in 4-pin plug + real magnet and Hall sensor',48,1107,27,INK)
 text('Bench prototype. Fit and 1 / 10 / 75 gf performance require physical calibration. Dimensions are millimetres.',48,1153,21,MUTED)
def render(name):
 s.render.filepath=str(OUT/'previews'/f'{name}.png');bpy.ops.render.render(write_still=True)
G=json.loads((OUT/'source/design_dimensions.json').read_text())
PH_NAMES=[n for n,o in objects.items() if o['group'] in ['Pressure_head','Flexures'] or n.startswith(('REF_PH_','REF_49E','REF_Hall_Lead','REF_Magnet','REF_Brass','REF_Nylon'))]
VH_NAMES=[n for n,o in objects.items() if o['group']=='Vibration_head' or n.startswith('REF_VH_')]
JOINT_HANDLE=['60_Plug_Carrier','REF_Female_Dupont_1x4']+[n for n in objects if n.startswith('REF_Handle_Wire')]
def show(names):
 for n,o in objects.items():o.hide_render=n not in names
def section(names,cut_y=0.0):
 """Display-only copies with the near half (y < cut_y) removed; originals are hidden while they render."""
 # Cut 0.05 mm off the mid-plane: the meshes have vertices exactly on it, which folds the exact boolean's cut face.
 cutter=cube('Display-only cutaway',(150,cut_y+.05-60,0),(400,120,200),PAPER);cutter.hide_render=True;dups=[]
 for n in names:
  o=objects[n];d=o.copy();d.data=o.data.copy();s.collection.objects.link(d);bpy.context.view_layer.objects.active=d
  m=d.modifiers.new('cut','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=cutter
  bpy.ops.object.modifier_move_to_index(modifier=m.name,index=0);bpy.ops.object.modifier_apply(modifier=m.name);d.hide_render=False;o.hide_render=True;dups.append(d)
 bpy.data.objects.remove(cutter,do_unlink=True)
 # Backdrop wall behind a side-on view (the world background is dark).
 wall=cube('Backdrop',(150,45,0),(800,1,400),mat('Floor',(.83,.87,.86)));dups.append(wall);return dups

setup((330,-370,290),(122,0,0),330,'SoleSense with the slim pressure head',f'Ø{G["pressure_head_max_diameter_mm"]:.1f} mm head on a Ø{G["nose_tip_diameter_mm"]:.1f} mm twist-lock nose. {G["overall_length_with_reference_filament_mm"]:.0f} mm long with the filament.')
label('Slim pressure head','Sensor, magnet and springs on one axis',1150,880,(178,-11,3),560)
label('Push in, twist 35°','The 4-pin plug connects as it locks',600,205,(150,-9,8),540)
label('Swappable filament tip','Push in, twist 30°',1210,230,(204,0,3),480)
label('Existing handle and screen','Electronics unchanged',55,880,(60,-20,12),470)
render('00_Design_Hero')

setup((300,-290,230),(150,0,0),190,'The vibration head on the same joint','Same rear: shroud, lugs and 4-pin plug. Swap heads by twisting one off and the other on.')
show([n for n in objects if objects[n]['group'] in ['Handle'] or n in VH_NAMES or n in JOINT_HANDLE])
label('Vibration head','Coin motor in the dome; driver board behind it',1150,880,(176,-6,6),560)
label('Same twist-lock and plug','Head ID resistor tells the firmware which head is on',55,205,(150,-9,8),620)
render('01_Vibration_Head')

setup((170,-300,10),(170,0,0),96,'Inside the pressure head','Section through the axis, near half removed for this view. Printed files keep complete walls.')
show([])
dups=section(PH_NAMES+['01_Handle_Lower','02_Handle_Upper']+JOINT_HANDLE)
label('49E Hall sensor, fixed','Leads solder to the plug pins behind it',40,900,(149.6,0,-1.2),520)
label('Magnet on the moving carriage','2 × Ø3 × 2 mm discs, 5 mm gap',590,900,(157.5,0,-1.4),470)
label('Two printed spiral diaphragms','Identical parts, 20 mm apart',1150,900,(182.3,0,-8.7),520)
label('Travel stops','2.0 mm compression / 0.6 mm extension',1170,205,(190,0,5.2),540)
label('Built-in plug','Male pins in the head, female plug on a turning disc',40,205,(137,0,3.81),600)
render('02_Inside_Head')
for d in dups:bpy.data.objects.remove(d,do_unlink=True)

setup((160,-300,40),(160,0,0),120,'Fitting a head: push in, then twist','Head shown 30 mm off at its one entry angle; section, near half removed. The plug disc in the handle turns with the head.')
show([])
for n in PH_NAMES:o=objects[n];o.rotation_euler=(math.radians(-35),0,0);o.location.x=30
for n in JOINT_HANDLE:objects[n].rotation_euler=(math.radians(-35.75),0,0)
bpy.context.view_layer.update()
dups=section(PH_NAMES+['01_Handle_Lower','02_Handle_Upper']+JOINT_HANDLE)   # booleans work in world space, so the moved copies cut correctly
label('Male pins inside the shroud','Tips 1.5 mm inside, so they are hard to bend',1150,205,(164.75,0,2.0),560)
label('Female plug on a turning disc','Two posts line it up with the head first',40,900,(134,0,-3.2),560)
label('Twist-lock socket','Three channels; the head goes in one way only',40,205,(147,0,11.5),600)
label('Three lugs','Push in at the entry angle, twist 35°',660,205,(172.1,2.5,11.0),450)
render('03_Joint_And_Plug')
for d in dups:bpy.data.objects.remove(d,do_unlink=True)

setup((250,-34,30),(162.3,0,0),38,'The printed spring','Spiral diaphragm, Ø19 mm, 1.6 mm thick at rim and hub. Print flat, arms on the bed. Two per head.')
show(['66_Spiral_Diaphragm_A'])
label('Three spiral arms','1.0 mm wide (0.8 / 1.2 mm options), 0.8 mm thick, 240° sweep',40,230,(162.3,-2.9,5.0),700)
label('Rim clamps in the shell','Fixed',1350,230,(163.1,6.2,6.2),380)
label('Hub clamps on the carriage','Moves with the magnet and tip',40,900,(163.1,1.8,-1.8),530)
render('04_Spiral_Diaphragm')

setup((330,-370,290),(122,0,0),330,'SoleSense with the slim pressure head','Actual CAD-derived geometry. Force performance requires physical testing.')
if font:font.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'cad/SoleSense_Review.blend'))
for old in (OUT/'previews').glob('*.png'):
 if old.stem not in ['00_Design_Hero','01_Vibration_Head','02_Inside_Head','03_Joint_And_Plug','04_Spiral_Diaphragm']:old.unlink()
print('PREVIEWS_COMPLETE')
