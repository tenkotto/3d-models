"""Rebuild printable STLs, geometry-only 3MF plates, mesh previews and validation.
Requires OpenSCAD and Python with NumPy + Pillow. No printer profile is assumed.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
import platform
import re
import shutil
import struct
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
from mesh_check import inspect_stl
import render_mesh
render_mesh.ROOT = ROOT

# Each mesh is in millimetres, at Z=0, in the supplied print orientation.
BOM = {
    'cone': (8, [10,10,14]),
    'foot': (14, [10,14,4]),
    'barrier': (4, [32,16,3.6]),
    'reversible_sign': (2, [26,36,3.6]),
    'arrow_left': (1, [26,36,3.6]),
    'arrow_right': (1, [26,36,3.6]),
    'signal_stop': (1, [14,42,4]),
    'signal_go': (1, [14,42,4]),
    'road_plate': (1, [50,36,1.6]),
    'generator': (1, [26,16,18]),
    'storage_tray': (1, [160,116,30]),
}
OPTIONAL = {'foot_tight':[10,14,4], 'foot_loose':[10,14,4], 'test_stem':[8,18,3]}
PALETTE = {'cone':(241,111,37), 'foot':(55,66,74), 'barrier':(246,194,44),
           'reversible_sign':(246,242,220), 'arrow_left':(245,194,43),
           'arrow_right':(245,194,43), 'signal_stop':(66,80,89),
           'signal_go':(66,80,89), 'road_plate':(110,124,130),
           'generator':(225,163,45), 'storage_tray':(125,150,145)}
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'

def stl_mesh(path, name):
    data = path.read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    verts=[]
    for i in range(count):
        vals=struct.unpack_from('<12fH', data, 84+50*i)
        verts.extend([vals[3:6],vals[6:9],vals[9:12]])
    verts=np.array(verts, dtype=float)
    faces=np.arange(len(verts)).reshape(-1,3)
    colors=np.tile(PALETTE.get(name,(90,110,120)),(count,1))
    centers=verts.reshape(-1,3,3).mean(axis=1)
    if name=='cone':
        colors[(centers[:,2]>6.0)&(centers[:,2]<9.0)] = (247,244,220)
    if name=='barrier': colors[centers[:,2]>3.01]=(46,52,60)
    if name=='reversible_sign': colors[centers[:,2]>3.01]=(210,52,50)
    if name.startswith('arrow'): colors[centers[:,2]>3.01]=(40,49,57)
    if name.startswith('signal'):
        raised=centers[:,2]>3.01
        colors[raised]=(35,43,47)
        active_y=37 if name=='signal_stop' else 23
        colors[raised & (abs(centers[:,1]-active_y)<2.6)]=(225,62,54) if name=='signal_stop' else (59,186,115)
    return verts,faces,colors

def moved(mesh, shift=(0,0,0), upright=False):
    v,f,c=mesh
    v=v.copy()
    if upright: v=np.column_stack((v[:,0],-v[:,2],v[:,1]))
    return v+np.array(shift),f,c

def write_3mf(path, objects):
    """Object names and millimetre units survive import; no slicer settings."""
    ET.register_namespace('',NS)
    root=ET.Element(f'{{{NS}}}model',unit='millimeter')
    resources=ET.SubElement(root,f'{{{NS}}}resources')
    palette=sorted({tuple(int(x) for x in c) for _,mesh in objects for c in mesh[2]})
    materials=ET.SubElement(resources,f'{{{NS}}}basematerials',id='1')
    lookup={c:i for i,c in enumerate(palette)}
    for c,i in lookup.items(): ET.SubElement(materials,f'{{{NS}}}base',name=f'Preview paint {i}',displaycolor='#'+''.join(f'{x:02X}' for x in c)+'FF')
    build=ET.SubElement(root,f'{{{NS}}}build')
    for idx,(name,(v,f,c)) in enumerate(objects,2):
        obj=ET.SubElement(resources,f'{{{NS}}}object',id=str(idx),type='model',name=name,pid='1',pindex='0')
        mesh=ET.SubElement(obj,f'{{{NS}}}mesh')
        vs=ET.SubElement(mesh,f'{{{NS}}}vertices'); ts=ET.SubElement(mesh,f'{{{NS}}}triangles')
        # Weld duplicated STL vertices for portable 3MF topology.
        unique,inverse=np.unique(np.round(v,5),axis=0,return_inverse=True)
        for p in unique: ET.SubElement(vs,f'{{{NS}}}vertex',**{k:f'{x:.5f}' for k,x in zip(('x','y','z'),p)})
        for face,col in zip(inverse[f],c):
            ET.SubElement(ts,f'{{{NS}}}triangle',v1=str(face[0]),v2=str(face[1]),v3=str(face[2]),pid='1',p1=str(lookup[tuple(col)]))
        ET.SubElement(build,f'{{{NS}}}item',objectid=str(idx))
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('3D/3dmodel.model',ET.tostring(root,encoding='utf-8',xml_declaration=True))
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        doc=ET.fromstring(z.read('3D/3dmodel.model'))
        assert doc.get('unit')=='millimeter'
        assert len(doc.findall(f'.//{{{NS}}}object'))==len(objects)
        for obj,(_, (v,f,c)) in zip(doc.findall(f'.//{{{NS}}}object'),objects):
            vs=np.array([[float(p.get(k)) for k in ('x','y','z')] for p in obj.findall(f'.//{{{NS}}}vertex')])
            assert np.allclose(vs.min(0),v.min(0),atol=1e-4)
            assert np.allclose(vs.max(0),v.max(0),atol=1e-4)

def pack(names, meshes):
    objects=[]; x=5.; y=5.; row=0.
    for index,name in enumerate(names):
        mesh=meshes[name]; dims=np.ptp(mesh[0],axis=0)
        if x+dims[0]>175:
            x=5.; y+=row+5; row=0.
        assert y+dims[1]<=175, f'Plate overflow: {name}'
        placed=moved(mesh,(x,y,0)); objects.append((f'{index+1:02d}_{name}',placed))
        x+=dims[0]+5; row=max(row,dims[1])
    boxes=[(m[0].min(0),m[0].max(0)) for _,m in objects]
    for i,(lo,hi) in enumerate(boxes):
        assert abs(lo[2])<1e-4 and np.all(lo[:2]>=5-1e-4) and np.all(hi[:2]<=175+1e-4)
        for lo2,hi2 in boxes[i+1:]:
            assert any(hi[k]+4.99<=lo2[k] or hi2[k]+4.99<=lo[k] for k in [0,1]), 'Plate objects too close'
    return objects

def main():
    for folder in ['parts','optional','output','plates']: (ROOT/folder).mkdir(exist_ok=True)
    exe=os.environ.get('OPENSCAD') or shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'
    cmd=[exe]
    probe=subprocess.run(cmd+['--version'],capture_output=True,text=True)
    if probe.returncode and platform.system()=='Darwin': cmd=['/usr/bin/arch','-x86_64',exe]
    names=list(BOM)+list(OPTIONAL)
    def export(name):
        folder='parts' if name in BOM else 'optional'
        dest=ROOT/folder/f'{name}.stl'
        result=subprocess.run(cmd+['--hardwarnings','--export-format','binstl','-D',f'part="{name}"','-o',str(dest),str(ROOT/'kit.scad')],capture_output=True,text=True)
        if result.returncode: raise RuntimeError(name+'\n'+result.stdout+result.stderr)
        check=inspect_stl(dest)
        mesh=stl_mesh(dest,name); v,f,c=mesh
        assert np.isfinite(v).all()
        triangle=v[f]
        areas=np.linalg.norm(np.cross(triangle[:,1]-triangle[:,0],triangle[:,2]-triangle[:,0]),axis=1)/2
        assert areas.min()>1e-9, name+' degenerate area'
        assert check['connected_shells']==1
        assert np.allclose(check['min_mm'],[0,0,0],atol=1e-4), (name,check)
        dims=BOM[name][1] if name in BOM else OPTIONAL[name]
        assert np.allclose(check['size_mm'],dims,atol=1e-4), (name,check)
        check['min_triangle_area_mm2']=float(areas.min())
        check['bed_180_with_5mm_margin']=all(d<=170 for d in dims[:2])
        flat=np.all(abs(triangle[:,:,2])<1e-5,axis=1)
        check['bed_contact_area_mm2']=float(areas[flat].sum())
        assert check['bed_contact_area_mm2']>10
        check['quantity']=BOM[name][0] if name in BOM else 0
        print(name,check['size_mm'],'closed, 1 shell, Z=0',flush=True)
        return name,check,mesh
    exported=list(ThreadPoolExecutor(max_workers=2).map(export,names))
    checks={n:c for n,c,m in exported}; meshes={n:m for n,c,m in exported}
    groups={
        '00_fit_trial':['foot_tight','foot','foot','foot_loose','test_stem','cone','barrier','barrier'],
        '01_cones_and_feet':['cone']*8+['foot']*14,
        '02_barriers_and_signs':['barrier']*4+['reversible_sign']*2+['arrow_left','arrow_right','signal_stop','signal_go'],
        '03_equipment':['road_plate','generator'],
        '04_storage':['storage_tray'],
    }
    plates={}
    for group,items in groups.items():
        objects=pack(items,meshes)
        # Plate files are unpainted, single-material geometry. Preview colours are separate.
        plain=[(n,(v,f,np.tile((165,165,165),(len(f),1)))) for n,(v,f,c) in objects]
        write_3mf(ROOT/'plates'/f'{group}.3mf',plain)
        allv=np.vstack([m[0] for _,m in objects])
        plates[group]={'objects':items,'bounds_mm':[allv.min(0).tolist(),allv.max(0).tolist()],
                       'minimum_object_gap_mm':5,'assumed_bed_mm':[180,180], 'margin_mm':5}
    actual={name:sum(items.count(name) for group,items in groups.items() if not group.startswith('00')) for name in BOM}
    assert actual=={name:qty for name,(qty,_) in BOM.items()}
    # Upright assembled scene from the same final print meshes.
    scene=[]
    def add(name,shift=(0,0,0),upright=False):
        scene.append((name,moved(meshes[name],shift,upright)))
    def foot_at(x,y): add('foot',(x-5,y-7,0))
    def panel(name,cx,cy):
        center=13 if name in ['reversible_sign','arrow_left','arrow_right'] else 7
        foot_at(cx,cy); add(name,(cx-center,cy+1.5,1),True)
    def barricade(x,y):
        for cx in [x+6,x+22]: foot_at(cx,y)
        add('barrier',(x,y+1.5,1),True)
    for i in range(4): barricade(15+28.2*i,58)
    for i in range(8): add('cone',(20+18*i,12,0))
    for i,name in enumerate(['reversible_sign','reversible_sign','arrow_left','arrow_right']): panel(name,22+40*i,90)
    panel('signal_stop',185,58); panel('signal_go',210,58)
    add('road_plate',(175,10,0)); add('generator',(175,90,0))
    add('storage_tray',(25,125,0))
    write_3mf(ROOT/'output'/'assembly_VIEW_ONLY.3mf',scene)
    render_mesh.render([m for _,m in scene],'kit_preview.png','CONSTRUCTION ZONE / STARTER KIT',
        '8 cones / 4 linked barriers / 4 signs / 2 signals / road plate / generator / storage',
        'Actual exported meshes | Colours indicate optional paint | Assembly view, not a print plate',yaw=12,elevation=44)
    # Close-up makes the shared foot and connector reviewable.
    detail=[]
    for name,shift,up in [('foot',(8,4,0),False),('reversible_sign',(0,30,0),False),
                           ('foot',(48,4,0),False),('arrow_right',(40,30,0),False),
                           ('barrier',(80,30,0),False),('barrier',(125,30,0),False)]:
        detail.append(moved(meshes[name],shift,up))
    render_mesh.render(detail,'assembly_detail.png','SHARED FOOT / FLAT-PRINTED PANELS',
        '4 x 3 mm stem -> 4.4 x 3.4 mm socket | Insert 3 mm | Slide barrier tongues sideways',
        'Standard socket: 0.2 mm clearance per side | Flat backs go on the bed | Test physical fit first',yaw=3,elevation=68)
    plates_mesh=[]
    for index,group in enumerate(groups):
        for _,m in pack(groups[group],meshes): plates_mesh.append(moved(m,((index%3)*185,(index//3)*185,0)))
    render_mesh.render(plates_mesh,'print_layout.png','PRINT LAYOUT / FIVE SEPARATE PLATES',
        '00 fit trial / 01 cones + feet / 02 panels / 03 equipment / 04 storage',
        '180 x 180 mm bed assumed | Minimum 5 mm object spacing | Geometry layout, not sliced G-code',yaw=0,elevation=88)
    # A conservative packing proof uses bounding boxes of DISASSEMBLED parts.
    stored=[]; cells=[]
    def stash(name,xyz,cell):
        m=moved(meshes[name],xyz)
        lo=m[0].min(0); hi=m[0].max(0)
        x0,x1,y0,y1=cell
        assert lo[0]>=x0+.49 and hi[0]<=x1-.49
        assert lo[1]>=y0+.49 and hi[1]<=y1-.49
        assert lo[2]>=2.4-1e-4 and hi[2]<=29.5
        for _,other in stored:
            a=other[0].min(0); b=other[0].max(0)
            assert any(hi[k]<=a[k]+1e-4 or b[k]<=lo[k]+1e-4 for k in range(3)), 'Stored parts overlap'
        stored.append((name,m)); cells.append({'part':name,'bounds_mm':[lo.tolist(),hi.tolist()]})
    cell1=(2,55,2,57); cell2=(57,109,2,57); cell3=(111,158,2,57)
    cell4=(2,55,59,114); cell5=(57,109,59,114)
    stash('road_plate',(3.5,3.5,2.4),cell1); stash('generator',(4,40,2.4),cell1)
    for i in range(4): stash('barrier',(59,4,2.4+i*3.6),cell2)
    stash('signal_stop',(93,4,2.4),cell2); stash('signal_go',(93,4,6.4),cell2)
    for i in range(8): stash('cone',(113+11*(i%4),5+14*(i//4),2.4),cell3)
    for i,name in enumerate(['reversible_sign','reversible_sign','arrow_left','arrow_right']):
        stash(name,(4,61,2.4+i*3.6),cell4)
    for i in range(14):
        j=i%12
        stash('foot',(59+12*(j%4),61+16*(j//4),2.4+4*(i//12)),cell5)
    assert {n:sum(name==n for name,_ in stored) for n in BOM if n!='storage_tray'}=={n:q for n,(q,_) in BOM.items() if n!='storage_tray'}
    packed=[('storage_tray',meshes['storage_tray'])]+stored
    write_3mf(ROOT/'output'/'storage_VIEW_ONLY.3mf',packed)
    render_mesh.render([m for _,m in packed],'storage_preview.png','PACKING PLAN / DISASSEMBLE FIRST',
        'All 34 loose parts fit inside the 160 x 116 x 30 mm tray by bounding-box checks',
        'Remove feet, stack flat panels | One cell remains free | Real stacking and handling not yet tested',yaw=8,elevation=67)
    report={'revision':'construction-zone-kit-v1','units':'mm','parts':checks,'plates':plates,
        'interface':{'stem_mm':[4,3],'socket_mm':[4.4,3.4],'total_clearance_mm':.4,'insertion_mm':3,
                     'foot_floor_mm':1,'barrier_tongue_mm':[4,3,4],'barrier_slot_mm':[4.4,3,4.4],
                     'barrier_pitch_mm':28.2,'tongue_engagement_mm':3.8,'adjacent_feet_gap_mm':2.2},
        'storage_cells_mm':[[53,55,27.6],[52,55,27.6],[47,55,27.6]],
        'storage_packing':{'all_parts_accounted_for':True,'bounding_boxes_overlap':False,'placements':cells},
        'road_plate':{'height_mm':1.6,'nose_mm':.4,'bevel_run_mm':5,'max_grade_degrees':round(math.degrees(math.atan2(1.2,5)),2),
                      'use':'loose ground overlay; not a structural bridge; vehicle belly/bumper clearance untested'},
        'scene_anchors':{'road_straight_width_mm':112,'road_connection_pitch_mm':160,
                         'toy_envelope_assumed_mm':[80,35,35], 'actual_toy_measured':False,
                         'suggested_unobstructed_lane_mm':45,'lateral_clearance_each_side_for_35mm_toy_mm':5},
        'scale_audit':[{'item':'cone','model_height_mm':14,'full_size_height_m':.896,'reference_height_m':.7,
                       'model_base_width_mm':10,'full_size_base_width_m':.64,'reference_base_width_m':.38,
                       'verdict':'Deliberately enlarged for handling: height +28%, base +68%; not strict 1/64'},
                       {'item':'barrier','model_panel_width_mm':28,'model_assembled_height_mm':17,
                        'full_size_m':[1.792,1.088],'reference_example_m':[1.2,.8],
                        'verdict':'Deliberately enlarged toy barrier: panel width +49%, height +36% at 1/64'},
                       {'item':'sign','model_panel_mm':[26,18],'full_size_m':[1.664,1.152],
                        'verdict':'Uncertain scale: stylized readable sign, no matched real product'},
                       {'item':'signal','model_assembled_height_mm':43,'full_size_m':2.752,
                        'verdict':'Uncertain scale: stylized temporary signal, no matched real product'}],
        'reference_url':'https://www.tougu.co.jp/files/digest_catalogue_2023.pdf',
        'validation_levels':{'cad':'checked','exported_meshes':'checked','geometric_bed_layout':'checked against assumed 180 x 180 bed',
                             'slicer_profile_and_toolpaths':'not checked','physical_print_and_fit':'not checked',
                             'strength_stability_and_child_play':'not checked'},
        'release_verdict':'Ready for test print; not physically verified'}
    (ROOT/'output'/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'output'/'bill_of_materials.csv').write_text('part,quantity,print_x_mm,print_y_mm,print_z_mm\n'+''.join(
        f'{n},{q},{d[0]},{d[1]},{d[2]}\n' for n,(q,d) in BOM.items()))
    # Printable reverse labels; print at 100%, not fit-to-page. SVG is a 2D label sheet.
    labels=['<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
            '<rect width="210" height="297" fill="white"/>',
            '<text x="12" y="15" font-family="sans-serif" font-size="5">DETOUR — reverse labels / print at 100%</text>']
    for x in [12,42]:
        labels += [f'<rect x="{x}" y="25" width="24" height="16" rx="1" fill="#f5ca34" stroke="black" stroke-width=".2"/>',
                   f'<text x="{x+12}" y="31" text-anchor="middle" font-family="sans-serif" font-size="3.6" font-weight="bold">DETOUR</text>',
                   f'<path d="M{x+4},36 H{x+19} M{x+15},33 L{x+19},36 L{x+15},39" stroke="black" stroke-width="1.3" fill="none"/>']
    labels+=['<path d="M12,55 H62 M12,53 V57 M62,53 V57" stroke="black" stroke-width=".3"/>',
             '<text x="12" y="63" font-family="sans-serif" font-size="3">Check this line measures 50 mm before cutting.</text>','</svg>']
    (ROOT/'output'/'detour_labels.svg').write_text('\n'.join(labels))
    bambu=Path('/Applications/BambuStudio.app/Contents/MacOS/BambuStudio')
    if bambu.exists():
        result=subprocess.run([str(bambu),'--info']+[str(ROOT/'plates'/f'{g}.3mf') for g in groups],capture_output=True,text=True)
        log=result.stdout+'\n'+result.stderr
        (ROOT/'output'/'bambu_import_check.txt').write_text(log)
        findings=re.findall(r'manifold = (\w+)',log)
        expected=sum(len(items) for items in groups.values())
        assert result.returncode==0 and len(findings)==expected and all(x=='yes' for x in findings), log[-3000:]
        report['bambu_geometry_import']={'exit_code':result.returncode,'objects':len(findings),'manifold_yes':len(findings),
                                          'scope':'Geometry import only; no printer profile or toolpaths checked'}
        (ROOT/'output'/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
        print(f'Bambu geometry import: {len(findings)} / {expected} manifold objects',flush=True)
    package()

def package():
    with zipfile.ZipFile(ROOT/'output'/'construction_zone_kit_v1.zip','w',zipfile.ZIP_DEFLATED) as z:
        for path in sorted(ROOT.rglob('*')):
            if path.is_file() and path.suffix not in ['.zip','.pyc'] and '__pycache__' not in path.parts and not path.name.startswith('.'):
                z.write(path,'construction-zone-kit-v1/'+str(path.relative_to(ROOT)))
    print('Validated and packaged.',flush=True)

if __name__=='__main__': main()
