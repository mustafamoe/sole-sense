"""Spring sizing for the two spiral diaphragms. Beam model only; no measured material properties or calibration.
Runs with any Python that has numpy (the FreeCAD bundle has it). Writes validation/flexure_sizing.json.
"""
import json
from pathlib import Path
from spiral_flexure import arm
out=Path(__file__).resolve().parents[1]
# Kept in step with head_geometry.J (that module needs FreeCAD; this one does not).
HUB_R,RIM_R,SWEEP,T,ARMS,DIAPHRAGMS,STOP=3.6,8.0,240,.8,3,2,2.0
G=.00980665
rows=[]
for w in [.8,1.0,1.2]:
    for E in [1200,2000,2500,3500]:
        k_arm,eps,L=arm(HUB_R,RIM_R,SWEEP,w,T,E);k=k_arm*ARMS*DIAPHRAGMS
        rows.append({'arm_width_mm':w,'assumed_E_MPa':E,'k_N_per_mm':round(k,4),'um_per_gf':round(G/k*1000,2),
                     'force_at_stop_gf':round(k*STOP/G,1),'deflection_mm':{str(g):round(g*G/k,4) for g in [1,10,75]},
                     'peak_strain_at_stop':round(eps*STOP,5),'arm_arc_length_mm':round(L,2)})
report={'status':'SIZING ONLY; no measured spring or sensor performance',
        'model':f'{DIAPHRAGMS} diaphragms x {ARMS} spiral arms, {SWEEP} deg sweep, {T} mm thick, free span r {HUB_R}-{RIM_R} mm; beam bending + torsion, rim clamped, hub guided. Matches k = 12EI/L^3 for a straight arm. Ignores fillets, print variation, creep and tilt.',
        'E_values':'Assumed sensitivity inputs, not a certified PLA property range','stop_mm':STOP,'rows':rows}
(out/'validation/flexure_sizing.json').write_text(json.dumps(report,indent=2))
for r in rows:
    if r['assumed_E_MPa'] in (1200,2500):print(r['arm_width_mm'],r['assumed_E_MPa'],r['k_N_per_mm'],r['um_per_gf'],r['force_at_stop_gf'],r['peak_strain_at_stop'])
print('SIZING_TABLE_WRITTEN',len(rows),'assumed cases')
