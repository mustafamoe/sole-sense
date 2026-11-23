"""Compare the FreeCAD model part by part with the same model at a Git ref.

Run from anywhere with FreeCAD's Python:
  /Applications/FreeCAD.app/Contents/Resources/bin/python hardware/source/check_changes.py [REF] [CAD_AT_REF] [MANIFEST_AT_REF]
REF defaults to HEAD, so uncommitted CAD edits are listed. Pass the repository-relative
paths at REF when the files lived elsewhere then. Prints a JSON report; writes nothing.
"""
import sys,json,subprocess,tempfile
from pathlib import Path
sys.path.append('/Applications/FreeCAD.app/Contents/Resources/lib')
import FreeCAD as A
O=Path(__file__).resolve().parents[1];ROOT=O.parent
args=sys.argv[1:]+[None]*3
ref=args[0] or 'HEAD'
cad_at_ref=args[1] or 'hardware/cad/SoleSense.FCStd'
manifest_at_ref=args[2] or 'hardware/source/assembly_manifest.json'
def at_ref(path):return subprocess.run(['git','-C',str(ROOT),'show',f'{ref}:{path}'],check=True,capture_output=True).stdout
snapshot=Path(tempfile.mkdtemp(prefix='solesense-ref-'))/'SoleSense.FCStd'
snapshot.write_bytes(at_ref(cad_at_ref))
previous=A.openDocument(str(snapshot))
current=A.openDocument(str(O/'cad/SoleSense.FCStd'))
md=json.loads((O/'source/assembly_manifest.json').read_text())
oldmd=json.loads(at_ref(manifest_at_ref))
report={'ref':ref,'unchanged_parts':[],'changed_parts':[],'new_parts':[],'removed_parts':[],'dimensions':{}}
for d in md:
    n=d['name'];b=current.getObject('P_'+n).Shape
    old=previous.getObject('P_'+n)
    if old is None:report['new_parts'].append(n);continue
    a=old.Shape
    diff=a.cut(b).Volume+b.cut(a).Volume
    report['changed_parts' if diff>.001 else 'unchanged_parts'].append({'name':n,'symmetric_difference_mm3':diff})
names={d['name'] for d in md}
report['removed_parts']=[d['name'] for d in oldmd if d['name'] not in names]
def shape(n):return current.getObject('P_'+n).Shape
u=shape('61_Pressure_Shell_Upper').optimalBoundingBox();l=shape('62_Pressure_Shell_Lower').optimalBoundingBox()
gap=shape('REF_Magnet_Stack').BoundBox.XMin-shape('REF_49E_Hall_TO92S').BoundBox.XMax
report['dimensions']={'pressure_head_diameter_mm':max(u.YLength,l.YLength),'pressure_head_shell_length_mm':max(u.XMax,l.XMax)-min(u.XMin,l.XMin),'pressure_head_height_mm':u.ZMax-l.ZMin,'hall_package_gap_mm':gap,'overall_tip_x_mm':shape('REF_Nylon_Filament').BoundBox.XMax}
print(json.dumps(report,indent=2))
print('CHANGES_CHECKED',{k:len(report[k]) for k in ['unchanged_parts','changed_parts','new_parts','removed_parts']})
