"""SoleSense: slim pen-style heads on a push-and-twist joint with a built-in 4-pin plug. First physical prototype.
Millimetres; FreeCAD 1.1 bundled Python. No physical qualification implied.
Head, nose and plug geometry lives in head_geometry.py; this script registers, checks and exports every part.
"""
import sys, json, math
from pathlib import Path
sys.path.append('/Applications/FreeCAD.app/Contents/Resources/lib')
sys.path.insert(0, str(Path(__file__).resolve().parent))
import FreeCAD as App, Part, MeshPart
import head_geometry as H
from head_geometry import J, PLUG_Z, X_RIB, X_EXT
V=App.Vector
OUT=Path(__file__).resolve().parents[1]; ROOT=OUT.parents[1]
OLD=OUT/'source/retained'
for folder in ['cad','stl','reference','previews','validation','docs','print_first']:
    (OUT/folder).mkdir(exist_ok=True)
doc=App.newDocument('SoleSense_Slim_Prototype')
items={}; groups={}
WHITE=[.74,.81,.80]; TEAL=[.025,.32,.34]; BLUE=[.055,.39,.66]
BRONZE=[.64,.38,.12]; GOLD=[.87,.61,.20]; RED=[.75,.09,.06]; DARK=[.045,.065,.08]; GREEN=[.03,.24,.17]; YELLOW=[.90,.72,.08]
P=json.loads((OUT/'source/purchased_parts.json').read_text())
def box(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def cyl(r,l,x,y=0,z=0,axis=V(1,0,0)):return Part.makeCylinder(r,l,V(x,y,z),axis)
def fuse(*shapes):
    s=shapes[0]
    for t in shapes[1:]:s=s.fuse(t)
    return s.removeSplitter()
def cut(s,*tools):
    for t in tools:s=s.cut(t)
    return s.removeSplitter()
def hexz(x,y,z,af,length):
    r=af/math.sqrt(3)
    pts=[V(x+r*math.cos(math.radians(30+60*i)),y+r*math.sin(math.radians(30+60*i)),z) for i in range(6)]
    return Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,length))
# Print orientations: flat = as modelled; flip = turned over (split face down); axial = front (+X) end down; axial_rev = rear end down.
ORIENT={'flat':None,'flip':(V(1,0,0),180),'axial':(V(0,1,0),90),'axial_rev':(V(0,1,0),-90)}
def add(n,s,g,color=WHITE,kind='print',note='',orient='flat',moving=False,qty=1):
    assert orient in ORIENT,orient
    if g not in groups:groups[g]=doc.addObject('App::DocumentObjectGroup',g)
    o=doc.addObject('PartDesign::Feature','P_'+n);o.Label=n.replace('_',' ');o.Shape=s
    o.addProperty('App::PropertyString','DesignNotes');o.DesignNotes=note
    o.addProperty('App::PropertyString','ReleaseStatus');o.ReleaseStatus='First-build bench prototype; physical fit and force not verified'
    o.addProperty('App::PropertyInteger','PrintQuantity');o.PrintQuantity=qty
    groups[g].addObject(o)
    items[n]=dict(shape=s,object=o,group=g,color=color,kind=kind,note=note,orient=orient,moving=moving,qty=qty)
    return s
oldmanifest=json.loads((OLD/'source/assembly_manifest.json').read_text())
old=App.openDocument(str(OLD/'cad/Retained_Geometry.FCStd'))
# Retained handle solids are reused as-is, except those refitted to the purchased electronics below.
# The collar, its slider, the old joint coupons, the old vibration head and the unfinished spring-contact parts are not carried over.
REFIT={'01_Handle_Lower','02_Handle_Upper','03_Controller_Tray','05_SD_Tray','20_Boost_Shelf','30_OLED_13in_Retainer','31_Battery_Protection_Tray'}
REPLACED_REFS={'REF_OLED_Adafruit938_35p6x33x6p2','REF_Controller_52x28x12','REF_TP4056_28x17x5','REF_MicroSD_24x25x5','REF_Pololu_U3V40F5','REF_1S_Protection_16x12x5','REF_CoinMotor_10x2p7'}
DROPPED={'32_Collar_Safety_Slider','06_Fixed_Contact_Carrier'}
retained={}
for d in oldmanifest:
    if d['group']!='Handle' or d['name'] in DROPPED or d['name'].startswith('REF_Handle_Pad_'):continue
    o=old.getObject('P_'+d['name'])
    if o is None or d['name'] in REPLACED_REFS:continue
    if d['name'] in REFIT:retained[d['name']]=o.Shape.copy();continue
    add(d['name'],o.Shape.copy(),'Handle',d['color'],d['kind'],d['description'])
App.closeDocument(old.Name);App.setActiveDocument(doc.Name)

# Handle refitted to the purchased electronics in purchased_parts.json.
Z=V(0,0,1)
def rounded(x,y,z,dx,dy,dz,r):
    s=box(x,y,z,dx,dy,dz)
    return s.makeFillet(r,[e for e in s.Edges if e.BoundBox.ZLength>dz-.01 and e.BoundBox.XLength<.01 and e.BoundBox.YLength<.01])
low=retained['01_Handle_Lower'];up=retained['02_Handle_Upper']
# Both USB-C ports open through a 10 x 4 mm rounded slot (OpenAT Design Guide USB-C knockout). Each socket sits no more than
# 2 mm behind the outside surface, so the plug's plastic grip rests on the case and the plug still goes fully in.
USB_W,USB_H=10.0,4.0;PORT_WALL=1.2
def slot(axis,a,z,s0,length,w=USB_W,h=USB_H):
    """Rounded slot w wide x h tall, ends fully rounded, from s0 for `length` along +X (centred at Y=a) or +Y (centred at X=a)."""
    s=(w-h)/2;r=h/2
    if axis=='x':return fuse(box(s0,a-s,z-r,length,2*s,h),cyl(r,length,s0,a-s,z),cyl(r,length,s0,a+s,z))
    return fuse(box(a-s,s0,z-r,2*s,length,h),cyl(r,length,a-s,s0,z,V(0,1,0)),cyl(r,length,a+s,s0,z,V(0,1,0)))
BARREL=cyl(23.0,40,-1);RING=cut(cyl(23.0,12,1),cyl(20.6,14,0))   # barrel outside and wall at the heel end
# Heel screws sit beside the ESP32. The retained posts at (6, +/-13) stood where the board now goes: remove them and restore
# the barrel wall their holes broke through. New posts at (5.6, +/-17.6); the screws go in from below into inserts in the upper half.
HS_X,HS_Y,HS_HEAD_Z=5.6,17.6,-7.5
for y in [-13,13]:
    up=cut(up,cyl(3.55,30,6,y,.1,Z));low=cut(low,cyl(3.55,30,6,y,-30.1,Z))
    patch=RING.common(box(2.4,y-3.6,-30,7.2,7.2,60))
    up=fuse(up,patch.common(box(0,-30,.15,20,60,40)));low=fuse(low,patch.common(box(0,-30,-40,20,60,39.85)))
heel_screws,heel_inserts=[],[]
for y in [-HS_Y,HS_Y]:
    web=lambda z0,h:box(2.0,y-2.0,z0,HS_X-2.0,4.0,h)   # ties each post to the heel wall
    up=cut(fuse(up,fuse(cyl(3.0,14,HS_X,y,.15,Z),web(.15,14)).common(BARREL)),cyl(2.05,4.25,HS_X,y,.1,Z),cyl(1.7,6,HS_X,y,4.3,Z))
    # The lower post is wider so 0.6 mm or more of plastic surrounds the head recess, which opens on the side of the barrel.
    low=cut(fuse(low,fuse(cyl(4.0,20,HS_X,y,-20.15,Z),web(-20.15,20)).common(BARREL)),cyl(1.7,9,HS_X,y,HS_HEAD_Z,Z),cyl(3.05,30,HS_X,y,HS_HEAD_Z-30,Z))
    heel_screws.append(fuse(cyl(1.5,16,HS_X,y,HS_HEAD_Z,Z),cyl(2.75,3.0,HS_X,y,HS_HEAD_Z-3.0,Z)))
    heel_inserts.append(cut(cyl(2.0,4.1,HS_X,y,.2,Z),cyl(1.5,5,HS_X,y,0,Z)))
# ESP32 lies USB-C toward the heel, its socket 0.2 mm behind the heel wall. Behind the port the wall is thinned to 1.2 mm,
# from the split upward, so the upper half drops straight on past the board end. The tray's two heel stops set the position.
ctl=P['controller'];cl,cw,ct=ctl['pcb_mm'];CZ=4.05;USB_Z=CZ+ct+1.6
T0=PORT_WALL+.2;CX=T0+ctl['usb_c_overhang_mm']
assert CX-T0>=.5,'usb_c_overhang_mm under 0.5 mm: the tray heel stops get too thin; rework them before building'
up=cut(up,box(PORT_WALL,-cw/2-.5,.1,2.5-PORT_WALL,cw+1,USB_Z+USB_H/2+.25),slot('x',0,USB_Z,-1,PORT_WALL+1))
# The board's two header strips are soldered on, long pins down. Each row drops through its own slot in the tray floor and
# hangs in the channel between the battery cradle and the barrel wall. The floor is widened outboard of the slots from
# TRAY_WIDE_X on; nearer the heel the screw posts leave no room, so there each slot opens out through the side.
hdr=ctl['header'];PITCH=hdr['pitch_mm'];ROW_Y=hdr['row_spacing_mm']/2
PIN_X=[CX+hdr['first_pin_from_usb_edge_mm']+i*PITCH for i in range(hdr['pins_per_row'])]
HDR_BOT=CZ-hdr['plastic_mm'];PIN_TIP=HDR_BOT-hdr['pin_below_plastic_mm']
SLOT_HALF=PITCH/2+.33;SLOT_X0=PIN_X[0]-PITCH/2-.33-1.0;SLOT_X1=PIN_X[-1]+PITCH/2+.33+1.0   # 1 mm either way for the unmeasured pin position
TRAY_WIDE_X,TRAY_HALF_W=9.0,17.2;STRAP_X,STRAP_LEN,STRAP_OUT_Y=[CX+12,CX+46],3.0,15.9
assert SLOT_X0>=T0+.5,'Pin slot reaches the heel stops: check first_pin_from_usb_edge_mm'
assert ROW_Y-SLOT_HALF-5.5>=2.0,'Pin slots too close to the rails: check row_spacing_mm'
tray=fuse(box(T0,-14.5,.35,70-T0,29,2.2),box(TRAY_WIDE_X,-TRAY_HALF_W,.35,70-TRAY_WIDE_X,2*TRAY_HALF_W,2.2))
for y in [-5.5,4.0]:tray=fuse(tray,box(CX+3,y,2.55,cl-6,1.5,CZ-2.55))
for y in [-9.6,6.6]:tray=fuse(tray,box(T0,y,.35,CX-T0,3.0,CZ+ct-.35))
for sy in [-1,1]:
    y_in=sy*(ROW_Y-SLOT_HALF)
    tray=cut(tray,box(SLOT_X0,sy*ROW_Y-SLOT_HALF,-1,SLOT_X1-SLOT_X0,2*SLOT_HALF,6),
             box(SLOT_X0,min(y_in,sy*20),-1,TRAY_WIDE_X-SLOT_X0,abs(sy*20-y_in),6),
             *[box(x,min(sy*ROW_Y,sy*STRAP_OUT_Y),-1,STRAP_LEN,STRAP_OUT_Y-ROW_Y,6) for x in STRAP_X])
for y in [-HS_Y,HS_Y]:tray=cut(tray,cyl(3.3,10,HS_X,y,-1,Z))
add('03_Controller_Tray',tray,'Handle',TEAL,note=f'ESP32 board sits on two 1.5 mm rails between its pin rows, USB-C end against the two heel stops so the port sits just behind the heel slot. Its soldered header pins drop through two {SLOT_X1-SLOT_X0:.1f} x {2*SLOT_HALF:.1f} mm slots. Strap it with a cable tie up through the passage at the outer edge of each slot and over the board. Lift out, board and all, to reach the battery.')
pins=[box(x-hdr['pin_square_mm']/2,sy*ROW_Y-hdr['pin_square_mm']/2,PIN_TIP,hdr['pin_square_mm'],hdr['pin_square_mm'],CZ+ct+hdr['pin_above_board_mm']-PIN_TIP) for sy in [-1,1] for x in PIN_X]
strips=[box(PIN_X[0]-PITCH/2,sy*ROW_Y-PITCH/2,HDR_BOT,len(PIN_X)*PITCH,PITCH,hdr['plastic_mm']) for sy in [-1,1]]
esp=fuse(box(CX,-cw/2,CZ,cl,cw,ct),box(CX+1.5,-cw/2+2,CZ+ct,cl-3,cw-4,ctl['top_components_mm']),slot('x',0,USB_Z,CX-ctl['usb_c_overhang_mm'],7.5,9.0,3.2),*strips,*pins)
add('REF_ESP32_DevKit_38pin',esp,'Handle',GREEN,'reference',ctl['part']+'. '+ctl['status']+f' USB-C socket modelled as its 9 x 3.2 mm rounded shell. Header pins reach {CZ-PIN_TIP:g} mm below the board (assumed).')
# Smaller display pod for the 0.96 in module; the old 1.3 in pod is removed and the shell restored.
dsp=P['display'];dw,dd,dt=dsp['pcb_mm'];gw,gd,gt=dsp['glass_mm'];aw,ad=dsp['active_area_mm'];hx,hy=dsp['mounting_hole_offsets_mm']
DX=40.0;GLASS_TOP=27.3;GY=-dsp['glass_center_offset_from_pin_edge_mm']
old_pod=box(18.8,-19.8,13.9,42.4,39.6,20)
up=cut(up,old_pod)
up=fuse(up,cut(cyl(23,42.4,18.8),cyl(20.6,44.4,17.8)).common(old_pod))
up=cut(up,box(17.7,-14.3,2.6,52.6,28.6,12.5))
up=fuse(up,rounded(19,-17,14,42,34,16,3))
up=cut(up,box(21.4,-14.6,13.5,37.2,29.2,14))
up=cut(up,box(DX-(aw+2)/2,GY-(ad+2)/2,27,aw+2,ad+2,4),box(DX-(aw+4)/2,GY-(ad+4)/2,29.2,aw+4,ad+4,1))
for x in [23.4,56.6]:
    up=fuse(up,cyl(2.3,4.55,x,0,23.0,Z))
    up=cut(up,cyl(.8,6.5,x,0,22.8,Z))
ret=box(21.8,-14.2,21.0,36.4,28.4,2.0)
ret=cut(ret,box(31,-9.5,20.5,18,19,3),box(33,9.5,20.5,14,5,3))
for x in [23.4,56.6]:ret=cut(ret,cyl(1.15,3,x,0,20.5,Z))
for sx in [-1,1]:
    for sy in [-1,1]:ret=fuse(ret,cyl(2,1.2,DX+sx*hx,sy*hy,23.0,Z))
add('30_OLED_096in_Retainer',ret,'Handle',TEAL,note='Drop the display face-down into the pod, pins toward +Y, then fit this frame with two M2 x 8 screws. Four pads press the module corners; the slot passes the four pin wires.')
oled=fuse(box(DX-dw/2,-dd/2,GLASS_TOP-gt-dt,dw,dd,dt),box(DX-gw/2,GY-gd/2,GLASS_TOP-gt,gw,gd,gt),box(31.2,-9.3,GLASS_TOP-gt-dt-1.1,17.6,18.6,1.1))
add('REF_OLED_096in_SSD1306',oled,'Handle',DARK,'reference',dsp['part']+'. '+dsp['status'])
# Boost board on a longer shelf above the microSD module; rails lift it clear of the shelf screw heads.
bst=P['boost'];bl,bw,bt=bst['pcb_mm'];il,iw,ih=bst['inductor_mm'];ix,iy=bst['inductor_offset_mm'];BX=85.0;BZ=11.5
shelf=box(84,-12,8.7,42,24,1.2)
for y in [-5,3.5]:shelf=fuse(shelf,box(86,y,9.9,38,1.5,BZ-9.9))
for x in [89.4,116.6]:
    for y in [-11,11]:shelf=cut(shelf,cyl(1.1,4,x,y,8,Z))
for x in [96,114]:shelf=cut(shelf,box(x,-9,8,2.5,18,4))
add('20_Boost_Shelf',shelf,'Handle',TEAL,note='Four M2 x 8 screws into the microSD tray columns; remove for card access. Strap the TPS61088 board, VIN end toward the heel, through the two slots.')
boost=fuse(box(BX,-bw/2,BZ,bl,bw,bt),box(BX,-bw/2,BZ+bt,bl,bw,1.3),box(BX+bl/2+ix-il/2,iy-iw/2,BZ+bt,il,iw,ih))
add('REF_TPS61088_Boost_40x22',boost,'Handle',GREEN,'reference',bst['part']+'. '+bst['status'])
sdd=P['microsd'];sl,sw,st=sdd['pcb_mm']
sd=retained['05_SD_Tray']
# Shelf screw pilots run the full column height so M2 x 8 screws do not bottom out.
for x in [89.4,116.6]:
    for y in [-11,11]:sd=cut(sd,cyl(.8,8,x,y,1.0,Z))
for y in [-6,4.5]:sd=fuse(sd,box(94,y,3.15,18,1.5,1.0))
add('05_SD_Tray',sd,'Handle',TEAL,note='microSD module on two 1 mm rails, card slot toward the front (+X). Strap through the slots; the four columns carry the boost shelf.')
add('REF_MicroSD_Mini_SPI',fuse(box(92,-sw/2,4.15,sl,sw,st),box(99,-7,4.15+st,15,14,sdd['socket_height_mm'])),'Handle',GREEN,'reference',sdd['part']+'. '+sdd['status'])
# TP4056 keeps the side pod. The retained opening is closed, the pod face shaved to Y -25.4 (1.2 mm wall, socket 1.3 mm behind it)
# and the same 10 x 4 mm slot cut in line with the socket.
chg=P['charger'];kx,ky,kt=chg['pcb_mm'];POD_FACE_Y=-25.4;CHG_X,CHG_Z=104.5,-11.0+kt+1.6
low=fuse(low,box(97.0,-26.0,-10.6,15.0,1.8,5.7))
low=cut(low,box(85,-27,-20,40,27+POD_FACE_Y,20),slot('y',CHG_X,CHG_Z,-27,3.0))
# Kit screws throughout: wire-clamp insert bores become M2 pilots; button and slider pilots run deeper.
for y in [-16,-4]:low=cut(fuse(low,cyl(1.7,4.2,117,y,-7.35,Z).common(box(110,-30,-12,15,40,8.85))),cyl(.8,5,117,y,-7.6,Z))
for y in [-6.5,6.5]:low=cut(low,cyl(.85,7.2,81.5,y,5.0,Z))
add('REF_TP4056_USB_C_Protected',fuse(box(95.75,-23.5,-11.0,kx,ky,kt),box(96.5,-19.5,-11.0+kt,kx-1.5,ky-4.5,1.5),box(100.0,-24.1,-11.0+kt,9.0,7.4,3.2)),'Handle',GREEN,'reference',chg['part']+'. Its DW01 protection replaces the separate protection board.')

# Slim nose replaces the 62 mm collar, its slider and the joint flare. It is split with the handle (0.15 mm each side of Z0).
CUT_X=J['handle_cut_x']
nose_up,nose_lo,nose_screws,nose_inserts=H.handle_nose_halves()
keep=box(-10,-60,-60,CUT_X+10,120,120)
low=fuse(low.common(keep),nose_lo)
up=fuse(up.common(keep),nose_up)
add('01_Handle_Lower',low,'Handle',WHITE,note='Battery saddles, board supports and four M3 heat-set insert seats (two mid-grip, two in the nose). Two heel screws go in from below; their heads sit in recesses low on each side of the heel. 10 x 4 mm USB-C slot for the TP4056 charger in the side pod. The tapered nose ends in the twist-lock socket; its lower half of the groove holds the plug carrier.')
add('02_Handle_Upper',up,'Handle',WHITE,note='0.96 in display pod with two retainer bosses, button opening, 10 x 4 mm heel USB-C slot for programming the ESP32 (wall thinned to 1.2 mm behind it), two heat-set insert seats for the heel screws, four recessed M3 screw channels (two in the nose). Upper half of the nose socket and the carrier groove.')
for i,(s,ins) in enumerate(zip(heel_screws,heel_inserts),1):
    add(f'REF_Heel_Screw_M3x16_{i}',s,'Fasteners',GOLD,'reference','M3 x 16 from below into a heat-set insert in the upper half; the head sits in a recess low on the side of the heel.')
    add(f'REF_Heel_Insert_M3_{i}',ins,'Fasteners',BRONZE,'reference','M3 heat-set insert, 4 mm long, pressed into the upper heel seat from the split face.')
for i,(s,ins) in enumerate(zip(nose_screws,nose_inserts),1):
    add(f'REF_Nose_Screw_M3x16_{i}',s,'Fasteners',GOLD,'reference','M3 x 16 from the top into a heat-set insert; same screw and insert as the other four handle screws.')
    add(f'REF_Nose_Insert_M3_{i}',ins,'Fasteners',BRONZE,'reference','M3 heat-set insert, 4 mm long, pressed into the lower nose seat.')

# Built-in plug, handle side: the female end of a 4-way Dupont jumper glued into a printed disc that turns 35 deg with the head.
add('60_Plug_Carrier',H.plug_carrier(),'Handle',TEAL,orient='axial_rev',note=f'Glue the female 4-way Dupont housing into the slot, wire 1 (3V3) at the bottom (-Z, the lower handle half), flush with the sleeve end. Lay the disc in the lower nose groove before closing the handle. It turns 35 deg in the groove; a tab stops it at the entry angle ({H.carrier_rest_deg():.2f} deg) and 1.5 deg past the locked angle. Two posts ride in the head shroud slots so the plug turns with the head and the pins never twist in it. Print disc down, no support.')
fem=H.female_plug(); F0=J['female_face_x']-J['female_len']
add('REF_Female_Dupont_1x4',fem,'Hardware',DARK,'reference','Female end of a 4-way female-male Dupont jumper (2.54 mm pitch), cut about 60 mm behind the housing. The handle harness ends here. Measure your housing; it must slide into the carrier slot.')
for i,(z,sig,col) in enumerate(zip(PLUG_Z,J['plug_signals'],[RED,DARK,YELLOW,BLUE]),1):
    add(f'REF_Handle_Wire_{i}_{sig}',cyl(.45,F0-121.0,121.0,0,z),'Hardware',col,'reference',f'Jumper wire {i} ({sig}) leaving the female housing; route it to the controller with a 35 deg twist allowance. Only the stub inside the nose is modelled.')

# Pressure head: Hall sensor fixed in the shell, magnet on a carriage hung on two printed spiral diaphragms.
hs=P['hall_sensor'];ht,hw,hh=hs['body_mm']
mag=P['magnet'];MR=mag['diameter_mm']/2;ML=mag['thickness_mm']*mag['stack']
HALL_FACE=J['hall_face_x'];GAP=J['gap'];X_MAG=HALL_FACE+GAP
SPEC_NOTE='Experimental PLA bench spring; not calibrated or fatigue-qualified.'
ph_up,ph_lo,ph_screws,ph_outer=H.ph_shell()
SHELL_NOTE='Clamshell barrel split at the side seam (Z0). Captures the plug holder, Hall puck and both diaphragm rims in grooves. Screws from below: {}.'
ph_list=', '.join(f'M2 x {s["length"]} at X{s["x"]:g}' for s in ph_screws[::2])
add('61_Pressure_Shell_Upper',ph_up,'Pressure_head',WHITE,note=SHELL_NOTE.format(ph_list+' (pairs)')+' Print split face down; the spring chamber has a pointed roof so no support is needed inside.')
add('62_Pressure_Shell_Lower',ph_lo,'Pressure_head',WHITE,orient='flip',note=SHELL_NOTE.format(ph_list+' (pairs)')+' Six screw pilots and recessed heads. Printed turned over, split face down.')
add('63_Pressure_Plug_Holder',H.plug_holder(),'Pressure_head',TEAL,orient='axial',note='Holds a 4-pin male header, long pins pointing back into the shroud, pin 1 (3V3) at the bottom (-Z, lower shell side). Captured between the shroud lip and the step in front of it.')
hb,pins=H.male_header(J['header_tail_ph']);hb=cut(hb,*pins)
add('REF_PH_Male_Header_1x4',hb,'Hardware',DARK,'reference','2.54 mm 1 x 4 male header: the male end of a female-male Dupont jumper with its housing removed, or 4 pins cut from a header strip. Long side 6 mm toward the handle.')
for i,(p,sig) in enumerate(zip(pins,J['plug_signals']),1):
    add(f'REF_PH_Pin_{i}_{sig}',p,'Hardware',GOLD,'reference',f'Pin {i} ({sig}). Short end soldered in the pocket behind the Hall puck.')
add('64_Hall_Puck',H.hall_puck(hs['body_mm']),'Pressure_head',TEAL,orient='axial_rev',note=f'49E pocket, branded face forward at X{HALL_FACE:g}, {GAP:g} mm from the magnet. Leads pass out the back to the solder pocket: VCC to pin 1, GND to pin 2, OUT to pin 3. Solder on the bench, then drop holder and puck into the lower shell together. A longer or shorter puck changes the gap.')
add('REF_49E_Hall_TO92S',box(HALL_FACE-ht,-hw/2,-hh/2,ht,hw,hh),'Hardware',DARK,'reference',f'{hs["part"]}; pins VCC, GND, OUT. Flat face at X{HALL_FACE:g} toward the magnet, nominal {GAP:g} mm gap.')
for i,y in enumerate([-1.27,0,1.27],1):
    add(f'REF_Hall_Lead_{i}',cyl(.2,HALL_FACE-ht-144.9,144.9,y,0),'Hardware',GOLD,'reference','Sensor lead, trimmed and soldered to a header pin in the pocket behind the puck. No wire reaches the moving carriage.')
add('65_Magnet_Cap',H.magnet_cap(MR,ML),'Pressure_head',BLUE,orient='axial',moving=True,note=f'Rear of the carriage. Glue {mag["stack"]} discs (Ø{mag["diameter_mm"]:g} x {mag["thickness_mm"]:g} mm, all poles the same way) flush with the rear face. Brass M2 nut pressed into the front hex pocket.')
add('REF_Magnet_Stack',cyl(MR,ML,X_MAG),'Hardware',RED,'reference',f'{mag["stack"]} x Ø{mag["diameter_mm"]:g} x {mag["thickness_mm"]:g} mm axially magnetized discs ({mag["status"]}); pole faces normal to the device axis. Fix orientation before calibration.',moving=True)
add('REF_Brass_Nut_M2',cut(H.hexx(4.0,159.95,161.45),H.cylx(.8,159,162)),'Fasteners',GOLD,'reference','Brass M2 hex nut (non-magnetic) in the magnet cap.',moving=True)
FLEX_NOTE='Spiral diaphragm: three 240 deg arms, {w} mm wide, 0.8 mm thick (four 0.2 mm layers); rim and hub 1.6 mm. Print flat, arms on the bed, no support. '
for n,tag,x0 in [('66','A',J['flex_x'][0]),('67','B',J['flex_x'][1])]:
    add(f'{n}_Spiral_Diaphragm_{tag}',H.diaphragm(x0),'Flexures',TEAL,orient='axial_rev',note=FLEX_NOTE.format(w=f'{J["flex_w"]:.1f}')+f'Parts 66 and 67 are identical; either goes in either groove. {SPEC_NOTE}')
for n,w in [('72',.8),('73',1.2)]:
    add(f'{n}_Spiral_Diaphragm_{int(w*100):03d}',H.diaphragm(J['flex_x'][0],w=w),'Fit_coupons',TEAL,orient='axial_rev',qty=2,note=FLEX_NOTE.format(w=f'{w:.1f}')+f'Alternative pair: {"softer" if w<1 else "stiffer"} than the 1.0 mm baseline. Fit a matched pair only. Width is not a force rating. {SPEC_NOTE}')
add('68_Carriage_Spacer',H.carriage_spacer(),'Pressure_head',BLUE,orient='axial',moving=True,note='Sets the 20 mm spacing between the diaphragms; its two 0.8 mm bosses centre both hubs.')
add('69_Carriage_Front',H.carriage_front(),'Pressure_head',BLUE,orient='axial',moving=True,note=f'Stop collar, anti-rotation key and the moving tip with the cartridge socket. The collar works between a {J["stop_compression"]:g} mm compression stop and a {J["stop_extension"]:g} mm extension stop. The key rides in a slot so twisting the cartridge loads the shell, not the springs. Print tip down; the collar ledge is a 2.1 mm overhang.')
add('REF_Brass_Screw_M2x30',fuse(cyl(1.0,30,159.7),cyl(1.9,1.3,189.7)),'Fasteners',GOLD,'reference','Brass M2 x 30 cheese/pan head (non-magnetic, it passes close to the magnet). Clamps magnet cap, diaphragm hubs, spacer and front as one stack. Snug only; do not crush the hubs.',moving=True)
add('70_Filament_Cartridge',H.cartridge(),'Pressure_head',WHITE,orient='axial_rev',moving=True,note=f'Push in and twist 30 deg. Pot the filament in the 1.3 mm bore with {J["filament_free_length"]:g} mm free. Hold the blue tip while twisting.')
add('REF_Nylon_Filament',cyl(J['filament_d']/2,205.7+J['filament_free_length']-203.0,203.0),'Hardware',GOLD,'reference',f'{J["filament_d"]:g} mm / {J["filament_free_length"]:g} mm free length is an uncalibrated layout reference. A monofilament that buckles below a target cannot apply that target force.',moving=True)
add('71_Bench_Calibration_Tip',H.cartridge('pad'),'Accessories',BLUE,orient='axial',moving=True,note='Rigid flat pad on the cartridge bayonet, for pressing on a kitchen balance during calibration. NEVER a skin-testing substitute. Swap for the filament cartridge after calibrating.')
for i,s in enumerate(ph_screws,1):
    add(f'REF_PH_Shell_Screw_{i}_M2x{s["length"]}',s['shape'],'Fasteners',GOLD,'reference',f'M2 x {s["length"]} thread-forming (or machine screw into the printed pilot), from below. Head recessed 0.4 mm inside the barrel.')

# Vibration head on the same rear: shroud, lugs and plug. Coin motor in the dome; driver board behind it.
mot=P['motor']
vh_up,vh_lo,vh_screws,vh_outer=H.vh_shell()
vh_list=', '.join(f'M2 x {s["length"]} at X{s["x"]:g}' for s in vh_screws[::2])
add('74_Vibration_Shell_Upper',vh_up,'Vibration_head',WHITE,note=f'Same rear shroud, lugs and plug holder groove as the pressure head. Screws from below: {vh_list} (pairs). Print split face down.')
add('75_Vibration_Shell_Lower',vh_lo,'Vibration_head',WHITE,orient='flip',note=f'Lower half; screw pilots and recessed heads. Printed turned over, split face down.')
add('76_Vibration_Plug_Holder',H.plug_holder(),'Vibration_head',TEAL,orient='axial',note='Same part as 63, for the vibration head. Holds its male header.')
vhb,vpins=H.male_header(J['header_tail_vh']);vhb=cut(vhb,*vpins)
add('REF_VH_Male_Header_1x4',vhb,'Hardware',DARK,'reference','Second 4-pin male header. Pin 1 3V3 to motor + and driver; pin 2 GND; pin 3 SIG through 10 k to GND (head ID); pin 4 DRV to the MOSFET gate.')
for i,(p,sig) in enumerate(zip(vpins,J['plug_signals']),1):
    add(f'REF_VH_Pin_{i}_{sig}',p,'Hardware',GOLD,'reference',f'Pin {i} ({sig}). Short end wired to the driver board.')
dome,pocket_end=H.vh_dome(mot['diameter_mm'],mot['thickness_mm'])
add('77_Vibration_Dome_Cap',dome,'Vibration_head',TEAL,orient='axial_rev',note='Dome cap. Its rib sits in the front groove of the shell and is captured when the halves close. Coin motor glued to the inside of the dome face. Print spigot down, no support.')
add('REF_CoinMotor_10x2_Fafeicy',cyl(mot['diameter_mm']/2,mot['thickness_mm'],pocket_end-mot['thickness_mm']),'Vibration_head',GOLD,'reference',mot['part']+'. Adhesive face against the dome face; leads back to the driver board.')
bx0,bx1,bw_,bt_=J['driver_board']
add('REF_Vibration_Driver_20x10',fuse(box(bx0,-bw_/2,-bt_/2,bx1-bx0,bw_,bt_),box(bx0+1.2,-4.5,bt_/2,bx1-bx0-2.4,9,4.0)),'Vibration_head',GREEN,'reference','20 x 10 mm perfboard: AO3400A MOSFET, flyback diode, gate resistor and 100 k pull-down, 10 k ID resistor. Parts on one side, 4 mm max.')
for i,s in enumerate(vh_screws,1):
    add(f'REF_VH_Shell_Screw_{i}_M2x{s["length"]}',s['shape'],'Fasteners',GOLD,'reference',f'M2 x {s["length"]} from below; head recessed.')

# Print-first coupons: hardware fits, then the joint itself.
coupon=box(0,0,0,72,28,5)
for i,(d,depth) in enumerate([(1.6,6),(2.2,6),(3.4,6),(4.1,4.2)]):coupon=cut(coupon,cyl(d/2,depth+1,6+8*i,7,5-depth,V(0,0,1)))
coupon=cut(coupon,cyl(MR+.075,ML+.2,40,7,5-(ML+.2),V(0,0,1)),box(46,5,5-(ht+.1),hw+.1,hh+.1,ht+.2),hexz(58,7,5-1.7,4.2,1.8),
           box(64-(2.54+.1)/2,14-(10.16+.1)/2,-1,2.54+.1,10.16+.1,7),box(6-(2.54+.12)/2,21-(10.16+.12)/2,-1,10.16+.12,2.54+.12,7))
add('52_Hardware_Fit_Coupon',coupon,'Fit_coupons',TEAL,note='Holes left to right: 1.6 mm M2 pilot, 2.2 mm M2 clearance, 3.4 mm M3 clearance, 4.1 mm M3 insert seat. Then the magnet-stack pocket (part 65), the 49E pocket (part 64), the brass-nut hex (part 65), the male-header slot (parts 63/76, upright) and the female-housing slot (part 60, lying). Print before anything else.')
sock=H.handle_nose().common(H.box(134.0,-30,-30,150.5,30,30))
add('53_Joint_Socket_Coupon',sock,'Fit_coupons',TEAL,orient='axial',note='Front 16 mm of the handle nose: socket bore and twist-lock channels. Try it with coupon 54 before printing the handle halves. Print joint face down.')
sp=fuse(H.lathe(H.head_outer_rear()+[(152.5,12.4),(152.5,0)]),*H.lugs())
sp=cut(sp,H.lathe(H.cavity_rear()+[(143.5,7.4),(153,7.4),(153,0)]),*H.key_slots())
add('54_Joint_Spigot_Coupon',sp,'Fit_coupons',TEAL,orient='axial',note='Rear of either head: spigot, three lugs, plug shroud and key slots, with a plug-holder seat. Push into coupon 53 at the one entry angle and twist 35 deg. Print shoulder down.')

# Export solids and print-oriented meshes.
report={'status':'FIRST-BUILD BENCH PROTOTYPE','parts':{}}
manifest=[]
for n,d in items.items():
    s=d['shape'];b=s.BoundBox
    report['parts'][n]={'valid':s.isValid(),'closed':s.isClosed(),'solids':len(s.Solids),'volume_mm3':s.Volume,'bbox_mm':[b.XLength,b.YLength,b.ZLength],'kind':d['kind']}
    if d['kind']=='print':
        s.exportStep(str(OUT/'cad'/f'{n}.step'))
        pr=s.copy();rot=ORIENT[d['orient']]
        if rot:pr.rotate(V(),rot[0],rot[1])
        b=pr.BoundBox;pr.translate(V(-b.XMin,-b.YMin,-b.ZMin))
        mesh=MeshPart.meshFromShape(Shape=pr,LinearDeflection=.04,AngularDeflection=.12,Relative=False)
        mesh.write(str(OUT/'stl'/f'{n}.stl'))
        if d['group'] in ['Fit_coupons','Flexures']:mesh.write(str(OUT/'print_first'/f'{n}.stl'))
    mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.04,AngularDeflection=.12,Relative=False)
    mesh.write(str(OUT/'reference'/f'{n}.stl'))
    d['object'].Visibility=d['group'] not in ['Vibration_head','Fit_coupons','Accessories']
    manifest.append({'name':n,'group':d['group'],'kind':d['kind'],'color':d['color'],'description':d['note'],'moving':d['moving'],'print_orientation':d['orient'],'quantity':d['qty'],'assembly_mesh':f'reference/{n}.stl'})
doc.recompute();(OUT/'cad/SoleSense.FCStd').unlink(missing_ok=True);doc.saveAs(str(OUT/'cad/SoleSense.FCStd'))  # unlink first: no .FCBak copies
printed=lambda gs:[d['shape'] for d in items.values() if d['kind']=='print' and d['group'] in gs]
Part.makeCompound(printed(['Pressure_head','Flexures'])).exportStep(str(OUT/'cad/SoleSense_Pressure_Head_Assembly.step'))
Part.makeCompound(printed(['Pressure_head','Flexures','Handle'])).exportStep(str(OUT/'cad/SoleSense_Pressure_Assembly.step'))
Part.makeCompound(printed(['Vibration_head','Handle'])).exportStep(str(OUT/'cad/SoleSense_Vibration_Assembly.step'))
(OUT/'source/assembly_manifest.json').write_text(json.dumps(manifest,indent=2))
# Remove exports of parts that no longer exist, so the folders only hold the current design.
current={'cad':{n for n,d in items.items() if d['kind']=='print'},'stl':{n for n,d in items.items() if d['kind']=='print'},'reference':set(items),
         'print_first':{n for n,d in items.items() if d['kind']=='print' and d['group'] in ['Fit_coupons','Flexures']}}
for folder,keep_names in current.items():
    for f in list((OUT/folder).glob('*.step'))+list((OUT/folder).glob('*.stl')):
        if f.stem not in keep_names and not f.stem.startswith('SoleSense'):f.unlink()
def extent(names,axis):
    bbs=[items[n]['shape'].optimalBoundingBox() for n in names]
    return min(getattr(b,axis+'Min') for b in bbs),max(getattr(b,axis+'Max') for b in bbs)
ph_names=['61_Pressure_Shell_Upper','62_Pressure_Shell_Lower']
ph_x=extent(ph_names,'X');ph_y=extent(ph_names,'Y');vh_x=extent(['74_Vibration_Shell_Upper','77_Vibration_Dome_Cap'],'X')
dimensions={'joint':'push in at the one entry angle, twist {} deg; three lugs'.format(J['twist_deg']),'joint_face_x_mm':J['joint_face_x'],
    'nose_tip_diameter_mm':round(2*H.nose_r(J['joint_face_x']),2),'grip_diameter_mm':2*J['grip_r'],'nose_length_mm':J['joint_face_x']-CUT_X,
    'pressure_head_max_diameter_mm':round(2*max(H.outer_radius(ph_outer,J['head_shoulder_x']+i*.25) for i in range(184)),2),'pressure_head_shell_x_mm':[round(v,1) for v in ph_x],
    'pressure_head_length_from_joint_to_cartridge_tip_mm':round(205.7-J['joint_face_x'],2),
    'vibration_head_x_mm':[round(v,1) for v in vh_x],'overall_length_with_reference_filament_mm':round(205.7+J['filament_free_length'],2),
    'plug':'built-in 2.54 mm 1 x 4 Dupont pair; carrier turns with the head','plug_signals':J['plug_signals'],
    'plug_pin_engagement_mm':round(J['female_face_x']-(J['header_body_x'][0]-J['header_mate_len'])-.0,2),
    'carrier_rest_deg':H.carrier_rest_deg(),'carrier_lock_stop_deg':H.carrier_lock_stop_deg(),
    'flexure':'two identical printed spiral diaphragms, 20 mm apart','flexure_arm_width_mm':J['flex_w'],'flexure_alternative_widths_mm':J['flex_w_alternatives'],
    'flexure_thickness_mm':J['flex_t'],'flexure_sweep_deg':J['flex_sweep_deg'],'flexure_arms':3,'flexure_hub_rim_radii_mm':[J['flex_hub_r'][1],J['flex_rim_r'][0]],
    'flexure_material':'PETG for the first build; the actual filament and process must be tested','compression_stop_mm':J['stop_compression'],'extension_stop_mm':J['stop_extension'],
    'magnet_mm':[mag['diameter_mm'],mag['thickness_mm']],'magnet_stack':mag['stack'],'magnet_type':'axially magnetized neodymium discs, grade unknown',
    'hall_part':'49E linear Hall, TO-92S','package_face_gap_nominal_mm':GAP,'hall_face_x_mm':HALL_FACE,'magnet_face_x_mm':X_MAG,
    'pressure_shell_screws':[f'M2 x {s["length"]}' for s in ph_screws],'vibration_shell_screws':[f'M2 x {s["length"]}' for s in vh_screws],
    'carriage_screw':'brass M2 x 30 with brass M2 nut','nose_screws':'2 x M3 x 16 into heat-set inserts',
    'usb_c_slot_mm':[USB_W,USB_H],'usb_c_wall_at_slot_mm':PORT_WALL,'esp32_socket_face_x_mm':round(CX-ctl['usb_c_overhang_mm'],2),
    'esp32_header_pins_below_board_mm':round(CZ-PIN_TIP,2),'esp32_pin_slots_mm':[round(SLOT_X1-SLOT_X0,2),round(2*SLOT_HALF,2)],'controller_tray_width_mm':[29.0,2*TRAY_HALF_W],'pod_face_y_mm':POD_FACE_Y,
    'heel_screws':'2 x M3 x 16 from below into heat-set inserts in the upper half',
    'controller':ctl['part'],'display':dsp['part'],'charger':chg['part'],'boost':bst['part'],'storage':sdd['part'],'filament_axis_y_mm':0,
    'printer_assumption':'FDM 0.4 mm nozzle, 0.2 mm layer, PETG for bench prototype; coupons required','date':'2026-11-25'}
(OUT/'source/design_dimensions.json').write_text(json.dumps(dimensions,indent=2))
(OUT/'validation/geometry_build.json').write_text(json.dumps(report,indent=2))
bad={n:d for n,d in report['parts'].items() if not(d['valid'] and d['closed'] and d['solids']==1)}
print('INVALID_SOLIDS',json.dumps(bad),flush=True)
assert not bad,'Invalid/disconnected solid'
print('SOLIDS_EXPORTED',len(items),flush=True)
