import sys,json
from pathlib import Path
sys.path.append('/Applications/FreeCAD.app/Contents/Resources/lib')
import FreeCAD as App,Part
ROOT=Path(__file__).resolve().parents[3];G=ROOT/'guides/R08-vibration-head';R=ROOT/'revisions/R08'
b=Part.read(str(R/'cad/10_Vibration_Head_Body.step'));c=Part.read(str(R/'cad/11_Vibration_Dome_Cap.step'))
def cylindrical(s,r):
 rows=[]
 for f in s.Faces:
  sf=f.Surface
  if isinstance(sf,Part.Cylinder) and abs(sf.Radius-r)<.001 and abs(sf.Axis.x)>.99:
   p=sf.Center;bb=f.BoundBox;rows.append({'radius':sf.Radius,'center_yz':[p.y,p.z],'x_extent':[bb.XMin,bb.XMax]})
 return rows
motor=Part.makeCylinder(5,2.7,App.Vector(168.55,0,0),App.Vector(1,0,0))
report={'body_pilot_diameter_mm':2.5,'body_pilots':cylindrical(b,1.25),'cap_clearance_diameter_mm':3.4,'cap_holes':cylindrical(c,1.7),'nominal_flange_gap_mm':172.3-171.95,'body_cap_overlap_mm3':b.common(c).Volume,'motor_cap_overlap_mm3':motor.common(c).Volume,'fastener_status':'Historical M2.5 x 8 suggestion is NOT verified: pilot diameter alone does not establish thread engagement. Physical print/fastener fit required.','motor_supply':'Use datasheet-rated 3.0 V bench motor rail; legacy 5 V motor note is not used.'}
assert len(report['body_pilots'])==3
assert report['body_cap_overlap_mm3']<.01 and report['motor_cap_overlap_mm3']<.01
(G/'geometry_checks.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
