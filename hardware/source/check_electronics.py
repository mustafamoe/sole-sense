"""Check access and clearances for the purchased electronics, plus a field estimate for the magnet stack."""
import sys,json,math
from pathlib import Path
sys.path.append('/Applications/FreeCAD.app/Contents/Resources/lib')
import FreeCAD as App,Part
V=App.Vector;OUT=Path(__file__).resolve().parents[1]
doc=App.openDocument(str(OUT/'cad/SoleSense.FCStd'))
md=json.loads((OUT/'source/assembly_manifest.json').read_text())
P=json.loads((OUT/'source/purchased_parts.json').read_text())
def shape(n):return doc.getObject('P_'+n).Shape
def box(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def worst(tool,names):
    hits=[{'part':n,'overlap_mm3':round(tool.common(shape(n)).Volume,4)} for n in names]
    return [h for h in hits if h['overlap_mm3']>.01]
handle=[d['name'] for d in md if d['group']=='Handle']
report={}
# USB-C plug overmould, 12.4 x 6.5 mm (USB-C specification maximum), must reach each receptacle face.
esp=shape('REF_ESP32_DevKit_38pin');port=esp.common(box(-50,-50,-50,50+esp.BoundBox.XMin+.8,100,100)).BoundBox
plug=box(port.XMin-35,-6.2,port.Center.z-3.25,35,12.4,6.5)
report['esp32_usb_plug']={'receptacle_face_x_mm':port.XMin,'collisions':worst(plug,handle)}
chg=shape('REF_TP4056_USB_C_Protected');port=chg.common(box(-50,-50,-50,300,50+chg.BoundBox.YMin+.3,100)).BoundBox
plug=box(port.Center.x-6.2,port.YMin-35,port.Center.z-3.25,12.4,35,6.5)
report['charger_usb_plug']={'receptacle_face_y_mm':port.YMin,'collisions':worst(plug,handle)}
# Nothing printed may cover the display's active area when viewed straight on.
d=P['display'];aw,ad=d['active_area_mm'];oled=shape('REF_OLED_096in_SSD1306').BoundBox
sight=box(40-aw/2,-d['glass_center_offset_from_pin_edge_mm']-ad/2,oled.ZMax,aw,ad,20)
report['display_view']={'collisions':worst(sight,handle)}
# Vibration configuration: motor and driver board against the vibration head's printed parts and its plug.
vib=[d['name'] for d in md if d['group']=='Vibration_head' and d['kind']=='print']+[d['name'] for d in md if d['name'].startswith('REF_VH_')]
report['vibration_head']={n:worst(shape(n),vib) for n in ['REF_CoinMotor_10x2_Fafeicy','REF_Vibration_Driver_20x10']}
# Plug: the four pins line up with the four female holes, in the same order, when the head is home.
pins=sorted([d['name'] for d in md if d['name'].startswith('REF_PH_Pin_')]);fem=shape('REF_Female_Dupont_1x4').BoundBox
report['plug']={'pins':[{'pin':n,'z_mm':round(shape(n).BoundBox.Center.z,3),'reach_into_female_mm':round(fem.XMax-shape(n).BoundBox.XMin,2),'touches_female':shape(n).common(shape('REF_Female_Dupont_1x4')).Volume>1e-4} for n in pins],
 'order_matches_handle_wires':[n.split('_')[-1] for n in pins]==[d['name'].split('_')[-1] for d in md if d['name'].startswith('REF_Handle_Wire_')]}
# On-axis field of a cylindrical magnet stack; remanence assumed 1.2 T (N35) because the grade is unknown.
m=P['magnet'];R=m['diameter_mm']/2;L=m['thickness_mm']*m['stack'];BR=1.2
def field_mT(z):return 1000*BR/2*((z+L)/math.hypot(R,z+L)-z/math.hypot(R,z))
gap=shape('REF_Magnet_Stack').BoundBox.XMin-shape('REF_49E_Hall_TO92S').BoundBox.XMax
rows=[{'compression_mm':c,'gap_mm':round(gap-c,3),'field_mT':round(field_mT(gap-c),1)} for c in [-.6,0,.5,1,1.5,2]]
report['magnet_field_estimate']={'assumption':'on-axis ideal cylinder, Br 1.2 T, package face gap (sensing element sits about 0.5 mm deeper)','nominal_gap_mm':round(gap,3),'samples':rows,'span_mT':round(rows[-1]['field_mT']-rows[1]['field_mT'],1),'linear_range_note':'Typical 49E datasheets guarantee linear output to about +/-65 mT; stay below that at full compression.'}
(OUT/'validation/electronics_checks.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2),flush=True)
assert not report['esp32_usb_plug']['collisions'] and not report['charger_usb_plug']['collisions'],'USB plug blocked'
assert not report['display_view']['collisions'],'Display active area covered'
assert not any(report['vibration_head'].values()),'Vibration head collision'
assert report['plug']['order_matches_handle_wires'] and all(not p['touches_female'] and p['reach_into_female_mm']>5 for p in report['plug']['pins']),'Plug alignment'
assert rows[-1]['field_mT']<65,'Magnet field exceeds typical 49E linear range at full compression'
print('ELECTRONICS_CHECKS_PASSED')
