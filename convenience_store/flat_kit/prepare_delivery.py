"""Pack actual STL geometry on generic beds, render diagrams, and package files."""
from pathlib import Path
import json
import math
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import render_store as renderer
renderer.ROOT=ROOT
NS=renderer.NS
BED=180.0
MARGIN=5.0
GAP=5.0
COLORS={'A':(217,213,201),'B':(192,188,176),'C':(134,155,149),
        'D':(73,68,67),'E':(160,172,168),'F':(98,107,105),
        'G':(179,206,208),'J':(73,68,67),'K':(108,104,98),'R':(73,68,67)}


def read_stl(path):
    data=path.read_bytes(); count=struct.unpack_from('<I',data,80)[0]
    vertices=[]; faces=[]; lookup={}
    for i in range(count):
        face=[]
        for j in range(3):
            p=struct.unpack_from('<3f',data,84+50*i+12+12*j)
            if p not in lookup:
                lookup[p]=len(vertices); vertices.append(p)
            face.append(lookup[p])
        faces.append(face)
    return np.array(vertices),np.array(faces)


def write_3mf(path,items):
    ET.register_namespace('',NS)
    model=ET.Element(f'{{{NS}}}model',unit='millimeter')
    resources=ET.SubElement(model,f'{{{NS}}}resources')
    mats=ET.SubElement(resources,f'{{{NS}}}basematerials',id='1')
    families=list(COLORS)
    for name,rgb in COLORS.items():
        ET.SubElement(mats,f'{{{NS}}}base',name=f'Group {name} - assign filament',displaycolor='#'+''.join(f'{x:02X}' for x in rgb)+'FF')
    build=ET.SubElement(model,f'{{{NS}}}build')
    for ident,item in enumerate(items,2):
        vertices,faces=item['mesh']
        obj=ET.SubElement(resources,f'{{{NS}}}object',id=str(ident),name=item['label'],type='model',pid='1',pindex=str(families.index(item['name'][0])))
        mesh=ET.SubElement(obj,f'{{{NS}}}mesh'); vs=ET.SubElement(mesh,f'{{{NS}}}vertices'); ts=ET.SubElement(mesh,f'{{{NS}}}triangles')
        for v in vertices: ET.SubElement(vs,f'{{{NS}}}vertex',**{k:f'{x:.6f}' for k,x in zip(('x','y','z'),v)})
        for f in faces: ET.SubElement(ts,f'{{{NS}}}triangle',**{k:str(x) for k,x in zip(('v1','v2','v3'),f)})
        ET.SubElement(build,f'{{{NS}}}item',objectid=str(ident))
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')


def pack(parts):
    plates=[]
    candidates=[]
    for name,info in parts.items():
        if name.startswith('G'): continue # use clear film by default
        for i in range(info['copies']):
            candidates.append((name,i+1,info['size_mm'][0],info['size_mm'][1]))
    candidates.sort(key=lambda item:item[2]*item[3],reverse=True)
    for name,copy,w,h in candidates:
        best=None
        for pi,plate in enumerate(plates):
            for fi,(x,y,fw,fh) in enumerate(plate['free']):
                for rotate,pw,ph in [(False,w,h),(True,h,w)]:
                    if pw<=fw+1e-4 and ph<=fh+1e-4:
                        score=(fw*fh-pw*ph,min(fw-pw,fh-ph))
                        candidate=(score,pi,fi,rotate,pw,ph)
                        if best is None or candidate[0]<best[0]: best=candidate
        if best is None:
            plates.append({'free':[(MARGIN,MARGIN,BED-2*MARGIN,BED-2*MARGIN)],'items':[]})
            best=((0,0),len(plates)-1,0,False,w,h)
        _,pi,fi,rotate,pw,ph=best
        plate=plates[pi]; x,y,fw,fh=plate['free'].pop(fi)
        # Disjoint guillotine regions, with a 5 mm gap between items.
        if fw-pw-GAP>0: plate['free'].append((x+pw+GAP,y,fw-pw-GAP,ph))
        if fh-ph-GAP>0: plate['free'].append((x,y+ph+GAP,fw,fh-ph-GAP))
        vertices,faces=read_stl(ROOT/'parts'/f'{name}.stl')
        if rotate: vertices=vertices[:,[1,0,2]]*np.array([-1,1,1])
        vertices-=vertices.min(axis=0)
        vertices+=np.array([x,y,0])
        item=dict(name=name,label=f'{name} ({copy})',copy=copy,xy=[x,y],size=[pw,ph],rotated=rotate,mesh=(vertices,faces))
        assert vertices[:,0].min()>=MARGIN-1e-4 and vertices[:,1].min()>=MARGIN-1e-4
        assert vertices[:,0].max()<=BED-MARGIN+1e-4 and vertices[:,1].max()<=BED-MARGIN+1e-4
        for other in plate['items']:
            ox,oy=other['xy']; ow,oh=other['size']
            assert x+pw<=ox-GAP+1e-4 or ox+ow<=x-GAP+1e-4 or y+ph<=oy-GAP+1e-4 or oy+oh<=y-GAP+1e-4
        plate['items'].append(item)
    return plates


def sheet(plates):
    # Top-down preview of the ACTUAL exported triangles, not proxy rectangles.
    cols=3; cell=570; rows=math.ceil(len(plates)/cols)
    im=Image.new('RGB',(cols*cell,rows*cell+110),'#ECEDE8'); draw=ImageDraw.Draw(im)
    draw.text((35,25),'FLAT PRINT KIT / 180 mm BED LAYOUTS',font=renderer.font(37),fill='#293A3E')
    scale=2.6
    for p,plate in enumerate(plates):
        px=(p%cols)*cell+50; py=(p//cols)*cell+150
        draw.text((px,py-42),f'PLATE {p+1:02d}',font=renderer.font(24),fill='#293A3E')
        draw.rectangle((px,py,px+BED*scale,py+BED*scale),fill='#FAFBF8',outline='#A0AFAC',width=2)
        for item in plate['items']:
            vertices,faces=item['mesh']; rgb=COLORS[item['name'][0]]
            # Depth order is sufficient for orthographic top faces of these flat parts.
            for face in sorted(faces,key=lambda ids:vertices[ids,2].mean()):
                a,b,c=vertices[face]
                normal=np.cross(b-a,c-a)
                if normal[2]<=1e-10: continue
                shade=.65+.35*normal[2]/np.linalg.norm(normal)
                color=tuple(int(v*shade) for v in rgb)
                draw.polygon([(px+v[0]*scale,py+(BED-v[1])*scale) for v in (a,b,c)],fill=color)
            x,y=item['xy']; w,h=item['size']
            label=item['name'].split('_')[0]
            draw.text((px+(x+w/2)*scale,py+(BED-y-h/2)*scale),label,
                      anchor='mm',font=renderer.font(16),fill='#183E3B',stroke_width=2,stroke_fill='#FFFFFF')
    im.save(ROOT/'output/print_layouts.png')


def main():
    (ROOT/'plates').mkdir(exist_ok=True)
    report=json.loads((ROOT/'output/validation.json').read_text())
    plates=pack(report['parts'])
    manifest=[]
    for i,plate in enumerate(plates,1):
        path=ROOT/'plates'/f'plate_{i:02d}_180mm.3mf'
        write_3mf(path,plate['items'])
        with zipfile.ZipFile(path) as z: assert z.testzip() is None
        manifest.append(dict(file=path.name,items=[{k:v for k,v in item.items() if k!='mesh'} for item in plate['items']]))
    (ROOT/'output/plate_manifest.json').write_text(json.dumps(dict(bed_mm=[BED,BED],edge_margin_mm=MARGIN,part_gap_mm=GAP,plates=manifest),indent=2)+'\n')
    sheet(plates)
    renderer.render([renderer.load(ROOT/'output/exploded.3mf')],'exploded_preview.png',
        'INTERACTIVE CONVENIENCE STORE KIT','Insertion tabs + lift-off roof cap + two sliding doors',
        'Max part: 150 x 101 x 5 mm | Yellow = CAD cut surfaces | Actual exported geometry',yaw=24,elevation=24)
    renderer.render([renderer.load(ROOT/'output/assembly_open.3mf')],'interactive_preview.png',
        'LIFT-OFF ROOF + WORKING SLIDING DOORS','Two 18 mm leaves travel outward in one 72 mm track',
        'Door shown fully open | Cap locator clearance: 0.35 mm per side | CAD geometry',yaw=18,elevation=20)
    package=ROOT/'output/seven_eleven_interactive_print_kit.zip'
    include=[ROOT/'README.md',ROOT/'flat_kit.scad',ROOT/'build_flat_kit.py',ROOT/'prepare_delivery.py']
    include += sorted((ROOT/'parts').glob('*.stl'))
    include += sorted((ROOT/'plates').glob('*.3mf'))
    include += sorted((ROOT/'templates').glob('*'))
    include += [ROOT/'output'/name for name in [
        'assembly.3mf','assembly_open.3mf','exploded.3mf','interactive_preview.png',
        'exploded_preview.png','print_layouts.png','validation.json','plate_manifest.json']]
    dependencies=[ROOT.parent/'store.scad',ROOT.parent/'build_store.py',
                  ROOT.parent/'render_store.py',ROOT.parent.parent/'verify_model.py']
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
        for path in include:
            z.write(path,'seven_eleven_interactive_print_kit/'+str(path.relative_to(ROOT)))
        for path in dependencies:
            z.write(path,'seven_eleven_interactive_print_kit/source_dependencies/'+path.name)
        assert z.testzip() is None
    print(f'Package: {package.name} ({package.stat().st_size} bytes)')
    print(f'{len(plates)} generic 180 mm bed layouts validated; diagrams generated.')


if __name__=='__main__': main()
