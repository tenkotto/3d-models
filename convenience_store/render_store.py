"""Render the actual 3MF meshes with a software depth buffer (Pillow + NumPy)."""
from pathlib import Path
import math
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
N={'m':NS}


def load(path,shift=(0,0,0)):
    with zipfile.ZipFile(path) as z:
        root=ET.fromstring(z.read('3D/3dmodel.model'))
    materials={e.get('id'):[tuple(bytes.fromhex(b.get('displaycolor')[1:7])) for b in e] for e in root.findall('.//m:basematerials',N)}
    vertices=[]; faces=[]; colors=[]
    for obj in root.findall('.//m:object',N):
        mesh=obj.find('m:mesh',N)
        if mesh is None:
            continue
        offset=len(vertices)
        vertices.extend([tuple(float(v.get(k))+shift[j] for j,k in enumerate(('x','y','z'))) for v in mesh.findall('.//m:vertex',N)])
        for t in mesh.findall('.//m:triangle',N):
            faces.append(tuple(int(t.get(k))+offset for k in ('v1','v2','v3')))
            pid=t.get('pid',obj.get('pid'))
            idx=int(t.get('p1',obj.get('pindex','0')))
            colors.append(materials[pid][idx] if pid else (180,180,180))
    return np.array(vertices),np.array(faces),np.array(colors)


def font(size):
    for p in ['/System/Library/Fonts/Supplemental/Arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()


def render(meshes,filename,title,subtitle,footer,yaw=25,elevation=24):
    S=2; W=1800*S; H=1150*S
    im=Image.new('RGB',(W,H),'#ECEDE8')
    pixels=np.array(im)
    depth=np.full((H,W),-np.inf,dtype=np.float32)
    yaw=math.radians(yaw); el=math.radians(elevation)
    right=np.array([math.cos(yaw),math.sin(yaw),0])
    up=np.array([-math.sin(yaw)*math.sin(el),math.cos(yaw)*math.sin(el),math.cos(el)])
    camera=np.cross(right,up)
    light=np.array([-.35,-.65,1]); light/=np.linalg.norm(light)
    allv=np.vstack([m[0] for m in meshes])
    xy=np.column_stack((allv@right,-allv@up))
    low=xy.min(axis=0); high=xy.max(axis=0)
    scale=min((W-180*S)/(high[0]-low[0]),(H-350*S)/(high[1]-low[1]))
    center=(low+high)/2
    screen_center=np.array([W/2,620*S])
    for vertices,faces,colors in meshes:
        pos=(np.column_stack((vertices@right,-vertices@up))-center)*scale+screen_center
        z=vertices@camera
        for ids,rgb in zip(faces,colors):
            a,b,c=vertices[ids]
            normal=np.cross(b-a,c-a)
            length=np.linalg.norm(normal)
            if length<1e-10 or normal@camera<=0: continue
            shade=.64+.36*max(0,normal@light/length)
            color=np.clip(rgb*shade,0,255).astype(np.uint8)
            points=pos[ids]
            x0=max(0,int(np.floor(points[:,0].min()))); x1=min(W-1,int(np.ceil(points[:,0].max())))
            y0=max(0,int(np.floor(points[:,1].min()))); y1=min(H-1,int(np.ceil(points[:,1].max())))
            if x1<x0 or y1<y0: continue
            xx,yy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            (ax,ay),(bx,by),(cx,cy)=points
            den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            if abs(den)<1e-10: continue
            wa=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/den
            wb=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/den
            wc=1-wa-wb
            zz=wa*z[ids[0]]+wb*z[ids[1]]+wc*z[ids[2]]
            area=depth[y0:y1+1,x0:x1+1]
            mask=(wa>=-1e-7)&(wb>=-1e-7)&(wc>=-1e-7)&(zz>=area)
            pixels[y0:y1+1,x0:x1+1][mask]=color
            area[mask]=zz[mask]
    im=Image.fromarray(pixels)
    draw=ImageDraw.Draw(im)
    draw.text((75*S,48*S),title,font=font(45*S),fill='#293A3E')
    draw.text((78*S,115*S),subtitle,font=font(23*S),fill='#657477')
    draw.line((75*S,1065*S,1725*S,1065*S),fill='#BBC6C2',width=2*S)
    draw.text((78*S,1090*S),footer,font=font(22*S),fill='#405154')
    im.resize((1800,1150),Image.Resampling.LANCZOS).save(ROOT/'output'/filename)
    print(filename,flush=True)


def write_scene(meshes):
    ET.register_namespace('',NS)
    root=ET.Element(f'{{{NS}}}model',unit='millimeter')
    resources=ET.SubElement(root,f'{{{NS}}}resources')
    palette=sorted({tuple(c) for mesh in meshes for c in mesh[2]})
    mat=ET.SubElement(resources,f'{{{NS}}}basematerials',id='1')
    mapping={c:i for i,c in enumerate(palette)}
    for i,c in enumerate(palette): ET.SubElement(mat,f'{{{NS}}}base',name=f'Color {i}',displaycolor='#'+''.join(f'{v:02X}' for v in c)+'FF')
    build=ET.SubElement(root,f'{{{NS}}}build')
    for i,(vertices,faces,colors) in enumerate(meshes,2):
        obj=ET.SubElement(resources,f'{{{NS}}}object',id=str(i),type='model',name='Store' if i==2 else 'Existing six-space parking',pid='1',pindex='0')
        mesh=ET.SubElement(obj,f'{{{NS}}}mesh'); vs=ET.SubElement(mesh,f'{{{NS}}}vertices'); ts=ET.SubElement(mesh,f'{{{NS}}}triangles')
        for v in vertices: ET.SubElement(vs,f'{{{NS}}}vertex',**{k:f'{val:.6f}' for k,val in zip(('x','y','z'),v)})
        for face,c in zip(faces,colors):
            ET.SubElement(ts,f'{{{NS}}}triangle',**{k:str(val) for k,val in zip(('v1','v2','v3'),face)},pid='1',p1=str(mapping[tuple(c)]))
        ET.SubElement(build,f'{{{NS}}}item',objectid=str(i))
    with zipfile.ZipFile(ROOT/'output/store_with_parking.3mf','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('3D/3dmodel.model',ET.tostring(root,encoding='utf-8',xml_declaration=True))
        z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')


if __name__=='__main__':
    store=load(ROOT/'output/store_assembled.3mf')
    render([store],'store_preview.png','SEVEN-ELEVEN / 1:64',
           'Reference: Misato Kamihikona store, official 2024 photograph',
           '300 x 202 x 67 mm  |  Split printable parts + removable roof  |  Photo-based dimensions')
    render([store],'store_front.png','STOREFRONT DETAILS',
           'Brick courses / metal frames / corner glazing / striped fascia / six guardrails',
           'Actual CAD geometry  |  Glazing shown tinted; use clear sheet for a realistic finish',yaw=0,elevation=0)
    shifted=load(ROOT/'output/store_assembled.3mf',(0,128,0))
    parking=load(ROOT.parent/'output/parking_6.3mf',(42,0,0))
    render([shifted,parking],'store_with_parking.png','YOUR 1:64 CONVENIENCE STORE',
           'Seven-Eleven-inspired storefront + the original six-space parking lot',
           'Combined footprint: 300 x 330 mm  |  Parking stays at its original 216 x 128 mm size',yaw=22,elevation=31)
    write_scene([shifted,parking])
