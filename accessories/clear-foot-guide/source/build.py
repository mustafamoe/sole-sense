"""Generate millimetre SVG/DXF four-site, foot-contoured fit prototypes.

Run with Python 3, numpy, matplotlib and ezdxf. No device CAD is changed.
"""
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import ezdxf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.path import Path as MPath
from matplotlib.patches import Polygon
from matplotlib.textpath import TextPath

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / 'source/parameters.json').read_text())
REV = CFG['revision']


def outline(length, width, side='R'):
    """Five rounded toe lobes, recessed medial arch and rounded heel.

    Shallow rounded valleys keep the toe lobes joined to one continuous sheet.
    Normalized construction curves are an illustrative silhouette, not anatomy.
    """
    p = [(.29, 0.)]
    def curve(c1, c2, end):
        start = np.array(p[-1])
        for t in np.linspace(0, 1, 41)[1:]:
            q = (1-t)**3*start + 3*(1-t)**2*t*np.array(c1) + 3*(1-t)*t*t*np.array(c2) + t**3*np.array(end)
            p.append(tuple(q))
    curves = [
        ((.42,0),(.49,.025),(.49,.072)),
        ((.49,.13),(.43,.17),(.44,.22)),
        ((.50,.25),(.51,.29),(.49,.34)),
        ((.46,.44),(.20,.51),(.15,.63)),
        ((.10,.71),(.30,.78),(.29,.88)),
        ((.29,.96),(.16,1),(0,1)),
        ((-.18,1),(-.32,.97),(-.34,.90)),
        ((-.38,.80),(-.34,.70),(-.39,.60)),
        ((-.46,.48),(-.50,.40),(-.50,.30)),
        ((-.52,.25),(-.53,.20),(-.48,.18)),
        ((-.43,.16),(-.37,.18),(-.36,.22)),
        ((-.35,.235),(-.33,.235),(-.335,.21)),
        ((-.35,.17),(-.39,.125),(-.34,.105)),
        ((-.28,.08),(-.22,.11),(-.22,.15)),
        ((-.22,.18),(-.19,.19),(-.19,.16)),
        ((-.19,.12),(-.25,.075),(-.19,.055)),
        ((-.12,.03),(-.05,.055),(-.055,.10)),
        ((-.06,.13),(-.045,.15),(-.025,.13)),
        ((-.005,.11),(-.065,.055),(-.01,.025)),
        ((.05,-.005),(.12,.02),(.12,.06)),
        ((.12,.09),(.10,.12),(.12,.14)),
        ((.14,.16),(.16,.145),(.15,.12)),
        ((.11,.065),(.14,0),(.29,0)),
    ]
    for c1,c2,end in curves:
        curve(c1,c2,end)
    pts=np.array(p[:-1])
    rim=CFG['outline_allowance_mm']
    pts[:,0]=(pts[:,0]-(pts[:,0].max()+pts[:,0].min())/2)/np.ptp(pts[:,0])*(width+2*rim)
    pts[:,1]=(pts[:,1]-pts[:,1].min())/np.ptp(pts[:,1])*(length+2*rim)
    if side=='L':
        pts[:,0]*=-1
    return pts


def rounded_window(cx, cy, w, h, r=5):
    points = []
    for x, y, start in [(cx+w/2-r,cy-h/2+r,-90), (cx+w/2-r,cy+h/2-r,0),
                         (cx-w/2+r,cy+h/2-r,90), (cx-w/2+r,cy-h/2+r,180)]:
        for ang in np.linspace(start, start+90, 19):
            points.append((x+r*math.cos(math.radians(ang)), y+r*math.sin(math.radians(ang))))
    return np.array(points)


def text_paths(label, x, y, height):
    path = TextPath((0,0), label, size=height)
    bb = path.get_extents()
    return [np.column_stack((p[:,0]-(bb.x0+bb.x1)/2+x, y-p[:,1])) for p in path.to_polygons()]


def geometry(size, side, variant):
    l, w = size['foot_length_mm'], size['forefoot_width_mm']
    outer = outline(l,w,side)
    cuts = [outer]
    engrave = []
    windows = []
    sign = 1 if side == 'R' else -1
    if variant == 'concept':
        items = size.get('windows_mm', CFG['concept_windows'])
        assert sorted(item['id'] for item in items) == CFG['site_source']['required_site_ids'], 'Exactly four unique reference site IDs are required'
        for item in items:
            x = sign * item.get('x_mm', item.get('x_fraction_width', 0)*w+item.get('x_offset_mm',0))
            y = CFG['outline_allowance_mm'] + item.get('y_from_toe_mm', item.get('y_fraction_length_from_toe', 0)*l)
            ww, hh = item['width_mm'], item['height_mm']
            cuts.append(rounded_window(x,y,ww,hh))
            region = next(i['region'] for i in CFG['concept_windows'] if i['id']==item['id'])
            windows.append(dict(id=item['id'], region=region, x_mm=x, y_mm=y, width_mm=ww, height_mm=hh))
            label_x = x + sign * item.get('label_dx_mm', 0)
            label_y = y + item.get('label_y_offset_mm', hh/2+6)
            engrave.extend((p,True) for p in text_paths(item['id'],label_x,label_y,4))
    # Heel datum and center alignment ticks. These are registration marks, not anatomy.
    engrave.append((np.array([[-w*.12,l+8],[w*.12,l+8]]),False))
    for y in np.arange(l*.45+8,l*.68+5,8):
        engrave.append((np.array([[0,y],[0,y+3]]),False))
    for label, x, y, height in [
        (f"{size['id']} / {side}",0,l*.80+8,4),
        (f'{REV} FIT ONLY',0,l*.86+8,2.8),
        ('POSITION TBD' if variant=='concept' else 'BLANK',0,l*.91+8,2.5),
        ('HEEL',0,l+5,2.5)]:
        engrave.extend((p,True) for p in text_paths(label,x,y,height))
    # Vertical 50 mm import check along the outer side of the midfoot.
    x, y0 = -sign*w*.21, l*.45+8
    engrave.append((np.array([[x,y0],[x,y0+50]]),False))
    for n in range(0,51,10):
        engrave.append((np.array([[x,y0+n],[x-sign*2,y0+n]]),False))
    engrave.extend((p,True) for p in text_paths('50 mm',x-sign*7,y0+27,2.2))
    return cuts, engrave, windows


def segment_distance(p, a, b):
    delta=b-a
    t=np.clip(np.sum((p-a)*delta,axis=1)/np.sum(delta*delta,axis=1),0,1)
    return np.min(np.linalg.norm(p-(a+t[:,None]*delta),axis=1))


def simple_polygon(points):
    """Reject crossed nonadjacent edges in the exported polygon."""
    a=points; b=np.roll(points,-1,axis=0)
    def cross(u,v):
        return u[...,0]*v[...,1]-u[...,1]*v[...,0]
    u=b-a
    v=a[None,:,:]-a[:,None,:]
    o1=cross(u[:,None,:],v)
    o2=cross(u[:,None,:],b[None,:,:]-a[:,None,:])
    o3=cross(u[None,:,:],-v)
    o4=cross(u[None,:,:],b[:,None,:]-a[None,:,:])
    return not np.any((o1*o2 < -1e-12)&(o3*o4 < -1e-12))


def validate(cuts, engrave):
    outer=cuts[0]
    poly=MPath(np.vstack([outer,outer[0]]))
    assert all(simple_polygon(c) for c in cuts), 'Self-intersecting cut outline'
    assert all(poly.contains_points(c, radius=1e-6).all() for c in cuts[1:]), 'Window outside plate'
    gaps=[]
    for i in range(1,len(cuts)):
        hole_path=MPath(np.vstack([cuts[i],cuts[i][0]]))
        for other in cuts[1:i]:
            assert not hole_path.intersects_path(MPath(np.vstack([other,other[0]])),filled=True), 'Overlapping apertures'
        for j in range(i):
            a=cuts[j]; b=np.roll(a,-1,axis=0)
            c=cuts[i]; d=np.roll(c,-1,axis=0)
            gaps.append(min(min(segment_distance(p,a,b) for p in c), min(segment_distance(p,c,d) for p in a)))
    assert not gaps or min(gaps)>=CFG['minimum_web_mm'], 'Thin material web'
    for p,_ in engrave:
        assert poly.contains_points(p, radius=1e-6).all(), 'Engraving outside plate'
        for hole in cuts[1:]:
            assert not MPath(np.vstack([hole,hole[0]])).contains_points(p).any(), 'Engraving enters aperture'
            assert not MPath(p).intersects_path(MPath(np.vstack([hole,hole[0]])),filled=False), 'Engraving crosses aperture edge'
    return round(min(gaps),3) if gaps else None


def export(size, side, variant):
    cuts, engrave, windows = geometry(size,side,variant)
    web=validate(cuts,engrave)
    outer=cuts[0]
    shift=np.array([-outer[:,0].min()+4,4])
    width=outer[:,0].max()-outer[:,0].min()+8
    height=outer[:,1].max()+8
    name=f"{REV}_{size['id']}_{side}_{variant}_FIT_ONLY"
    dest=ROOT/'exports'/variant
    dest.mkdir(parents=True,exist_ok=True)
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=f'{width:g}mm',height=f'{height:g}mm',viewBox=f'0 0 {width:g} {height:g}')
    ET.SubElement(svg,'title').text=f'{name}: millimetres; red CUT, blue ENGRAVE; four user-reference sites, exact positions unvalidated'
    for layer, paths, color in [('CUT',[(p,True) for p in cuts],'#ff0000'),('ENGRAVE',engrave,'#0000ff')]:
        group=ET.SubElement(svg,'g',id=layer,fill='none',stroke=color,**{'stroke-width':'0.1'})
        for p,closed in paths:
            q=p+shift
            d='M '+' L '.join(f'{x:.4f},{y:.4f}' for x,y in q)+(' Z' if closed else '')
            ET.SubElement(group,'path',d=d)
    ET.indent(svg)
    ET.ElementTree(svg).write(dest/f'{name}.svg',encoding='utf-8',xml_declaration=True)
    doc=ezdxf.new('R2010'); doc.units=4; doc.header['$MEASUREMENT']=1
    doc.layers.new('CUT',dxfattribs={'color':1}); doc.layers.new('ENGRAVE',dxfattribs={'color':5})
    msp=doc.modelspace()
    for layer,paths in [('CUT',[(p,True) for p in cuts]),('ENGRAVE',engrave)]:
        for p,closed in paths:
            q=p+shift; q[:,1]=height-q[:,1]
            msp.add_lwpolyline(q.tolist(),close=closed,dxfattribs={'layer':layer})
    doc.saveas(dest/f'{name}.dxf')
    loaded=ezdxf.readfile(dest/f'{name}.dxf')
    assert not loaded.audit().has_errors
    assert len(loaded.modelspace().query('LWPOLYLINE[layer=="CUT"]'))==len(cuts)
    assert all(entity.closed for entity in loaded.modelspace().query('LWPOLYLINE[layer=="CUT"]'))
    assert len(cuts)==(5 if variant=='concept' else 1)
    assert loaded.units==4
    parsed=ET.parse(dest/f'{name}.svg')
    svg_cuts=parsed.findall('.//{http://www.w3.org/2000/svg}g[@id="CUT"]/{http://www.w3.org/2000/svg}path')
    assert len(svg_cuts)==len(cuts)
    assert all(p.attrib['d'].endswith(' Z') for p in svg_cuts)
    return dict(file=name,nominal_foot_length_mm=size['foot_length_mm'],nominal_forefoot_width_mm=size['forefoot_width_mm'],
                plate_width_mm=round(width-8,2),plate_length_mm=round(height-8,2),svg_canvas_mm=[width,height],
                min_sampled_web_mm=web,cut_loops=len(cuts),windows=windows)


def draw_plate(ax,size,side='R',variant='concept'):
    cuts,eng,windows=geometry(size,side,variant)
    ax.add_patch(Polygon(cuts[0],facecolor='#dceef0',edgecolor='#328383',lw=1.3,alpha=.85))
    for p in cuts[1:]:
        ax.add_patch(Polygon(p,facecolor='#fbfaf7',edgecolor='#328383',lw=1.2))
    for p,closed in eng:
        q=np.vstack([p,p[0]]) if closed else p
        ax.plot(q[:,0],q[:,1],color='#527575',lw=.45)
    ax.set_aspect('equal'); ax.axis('off')
    a=size['forefoot_width_mm']/2+12
    ax.set_xlim(-a-8,a+8); ax.set_ylim(size['foot_length_mm']+24,-8)
    return windows


def preview():
    fig=plt.figure(figsize=(16,11),facecolor='#fbfaf7')
    fig.text(.055,.94,'SOLE SENSE  /  CLEAR FOOT GUIDE',fontsize=24,weight='bold',color='#173e40')
    fig.text(.055,.906,f'{REV} · Four-site acrylic sole template · Sole view · All dimensions in mm',fontsize=12,color='#5b6f70')
    ax=fig.add_axes([.055,.31,.29,.54]); wins=draw_plate(ax,CFG['sizes'][3])
    for win in wins:
        ax.annotate(win['id'],(win['x_mm'],win['y_mm']),ha='center',va='center',fontsize=13,color='#173e40')
    fig.text(.36,.83,'Four points. A foot-shaped outline.',fontsize=19,weight='bold',color='#173e40')
    paragraphs=[('01  FIVE TOES + AN ARCH','Five rounded toe lobes, a recessed inner arch and a curved heel.\nOne continuous clear acrylic plate; 3 mm thickness assumed.'),
                ('02  FOUR POINTS FROM YOUR IMAGE','1: big toe · 2: first metatarsal · 3: third metatarsal\n4: fifth metatarsal. Numbered windows expose the four regions.'),
                ('03  ALIGN, THEN REMOVE','Heel mark and visible toe outline help registration.\nProposed workflow: locate / mark, lift away, then test.'),
                ('04  SIZE BY MEASUREMENT','Five nominal length / width pairs, plus custom dimensions.\nSeparate left and right files. No fixed age-to-size mapping.')]
    for i,(title,body) in enumerate(paragraphs):
        y=.765-i*.106
        fig.text(.36,y,title,fontsize=11,weight='bold',color='#287878')
        fig.text(.36,y-.042,body,fontsize=12,linespacing=1.6,color='#455b5c')
    fig.text(.055,.285,'FIVE STARTING SIZES',fontsize=11,weight='bold',color='#287878')
    # Common axis range keeps the lineup at a shared visual scale.
    for i,size in enumerate(CFG['sizes']):
        ax=fig.add_axes([.055+i*.12,.055,.10,.205]);draw_plate(ax,size)
        ax.set_ylim(325,-5);ax.set_xlim(-78,78)
        fig.text(.105+i*.12,.044,f"{size['id']}  ·  {size['foot_length_mm']} × {size['forefoot_width_mm']}",ha='center',fontsize=9,color='#455b5c')
    ax=fig.add_axes([.77,.09,.09,.17]);draw_plate(ax,CFG['sizes'][3],variant='blank')
    fig.text(.76,.065,'Blank version included',fontsize=10,color='#455b5c')
    fig.text(.76,.035,'For site planning before\ncutting access windows.',fontsize=9,color='#455b5c',linespacing=1.5)
    fig.text(.055,.012,'FIT PROTOTYPE ONLY  ·  Clinical locations, pediatric suitability, material and device clearance remain unvalidated.',fontsize=10,color='#8c5633')
    fig.savefig(ROOT/f'previews/{REV}_overview.png',dpi=160,facecolor=fig.get_facecolor())
    plt.close(fig)
    fig, axes=plt.subplots(2,5,figsize=(15,11),facecolor='#fbfaf7')
    for row,side in enumerate(['L','R']):
        for col,size in enumerate(CFG['sizes']):
            ax=axes[row,col];draw_plate(ax,size,side)
            ax.set_ylim(325,-5);ax.set_xlim(-78,78)
            ax.set_title(f"{size['id']} / {side}  |  {size['foot_length_mm']} × {size['forefoot_width_mm']} mm",fontsize=10,color='#173e40')
    fig.suptitle(f'{REV} · All ten four-window templates · Common scale',fontsize=19,color='#173e40')
    fig.text(.5,.015,'Four sites follow the user-supplied reference. Exact anatomical positions remain provisional. Fit prototypes only.',ha='center',fontsize=10,color='#8c5633')
    fig.tight_layout(rect=[0,.04,1,.95])
    fig.savefig(ROOT/f'previews/{REV}_all_sizes.png',dpi=150,facecolor=fig.get_facecolor())
    plt.close(fig)


def package():
    """Replace the known superseded prototypes, then package current sources."""
    for old in ['P01','P02']:
        for variant in ['blank','concept']:
            for size in CFG['sizes']:
                for side in ['L','R']:
                    for ext in ['svg','dxf']:
                        (ROOT/f"exports/{variant}/{old}_{size['id']}_{side}_{variant}_FIT_ONLY.{ext}").unlink(missing_ok=True)
        for suffix in ['overview','all_sizes']:
            (ROOT/f'previews/{old}_{suffix}.png').unlink(missing_ok=True)
        (ROOT/f'SoleSense_Clear_Foot_Guide_{old}.zip').unlink(missing_ok=True)
    dest=ROOT/f'SoleSense_Clear_Foot_Guide_{REV}.zip'
    with ZipFile(dest,'w',ZIP_DEFLATED) as archive:
        for p in sorted(ROOT.rglob('*')):
            if p.is_file() and p.suffix!='.zip' and '__pycache__' not in p.parts:
                archive.write(p,p.relative_to(ROOT.parents[1]))
    with ZipFile(dest) as archive:
        assert archive.testzip() is None
        assert len([n for n in archive.namelist() if n.endswith(('.svg','.dxf'))])==40


def main():
    reports=[]
    for size in CFG['sizes']:
        for side in ['L','R']:
            for variant in ['blank','concept']:
                reports.append(export(size,side,variant))
    # Check true mirrored cuts while lettering remains readable on each part.
    for size in CFG['sizes']:
        lc=geometry(size,'L','concept')[0]; rc=geometry(size,'R','concept')[0]
        for l,r in zip(lc,rc):
            assert abs(l[:,0].mean()+r[:,0].mean())<1e-8
            assert np.allclose(l[:,1],r[:,1])
    result={'status':'PASS: geometry and file integrity only','revision':REV,'site_source':CFG['site_source'],
            'units':'mm','physical_tests_performed':False,
            'checks':['Exactly four unique user-reference site IDs per windowed template','Simple cut polygons without crossed edges','Windows inside boundary',
                      'No overlapping apertures','Sampled material webs >= 5 mm','Engravings inside material and clear of apertures',
                      'Left/right outline and aperture mirroring','DXF audit and units','Five closed cut loops per windowed SVG/DXF','SVG XML parsing'],
            'not_checked':['Exact clinical site positions','Patient fit','Material suitability','Laser kerf','Probe clearance','Structural strength'],
            'parts':reports}
    (ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    preview()
    package()
    print(f'Generated {len(reports)} parts as SVG + DXF, two previews, validation.json and {REV} ZIP')


if __name__=='__main__':
    main()
