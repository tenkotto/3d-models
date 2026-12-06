"""Draw the exported assembly at its actual aspect ratio and without Z exaggeration."""
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile
import json
import glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from build import HERE

PAPER='#F6F3EA'
INK='#223C38'
SAGE='#356457'
FAINT='#C4CBBB'
RUST='#9F512F'
MUTED='#55665E'
FONT='/System/Library/Fonts/Supplemental/'
JP=sorted(glob.glob('/System/Library/Fonts/*W5.ttc'))[0]
def font(size,face='normal'):
    path={'normal':FONT+'Arial.ttf','bold':FONT+'Arial Bold.ttf',
          'serif':FONT+'Baskerville.ttc','jp':JP,'mono':'/System/Library/Fonts/Menlo.ttc'}[face]
    return ImageFont.truetype(path,size)

def txt(draw,xy,message,size,face='normal',fill=INK,anchor='la'):
    draw.text(xy,message,font=font(size,face),fill=fill,anchor=anchor)

def read_scene():
    with zipfile.ZipFile(HERE/'town_VIEW_ONLY.3mf') as archive:
        assert archive.testzip() is None
        doc=ET.fromstring(archive.read('3D/3dmodel.model'))
    ns='{'+doc.tag.split('}')[0][1:]+'}'
    materials=doc.find(ns+'resources').find(ns+'basematerials')
    palette=np.array([tuple(bytes.fromhex(b.get('displaycolor')[1:7])) for b in materials])
    result=[]
    for obj in doc.findall('.//'+ns+'object'):
        v=np.array([[float(p.get(x)) for x in 'xyz'] for p in obj.iter(ns+'vertex')])
        faces=[p.attrib for p in obj.iter(ns+'triangle')]
        f=np.array([[int(t[x]) for x in ['v1','v2','v3']] for t in faces])
        col=palette[[int(t['p1']) for t in faces]]
        result.append((v,f,col))
    assert len(doc.findall('.//'+ns+'item'))==len(result)
    return result

def view(meshes,size,yaw,el,background=PAPER,padding=28,ground=False):
    w,h=size
    yaw,el=np.deg2rad([yaw,el])
    right=np.array([np.cos(yaw),np.sin(yaw),0])
    up=np.array([-np.sin(yaw)*np.sin(el),np.cos(yaw)*np.sin(el),np.cos(el)])
    camera=np.cross(right,up)
    basis=np.column_stack((right,-up))
    points=np.vstack([m[0] for m in meshes])@basis
    lo,hi=points.min(0),points.max(0)
    scale=np.min((np.array(size)-2*padding)/(hi-lo))
    center=np.array(size)/2-(hi+lo)*scale/2
    def project(p):
        return np.asarray(p)@basis*scale+center
    im=Image.new('RGB',size,background)
    d=ImageDraw.Draw(im)
    if ground:
        for box,color in [((0,0,640,480),'#DDE5CD'),((0,-320,640,0),'#E8DCCA')]:
            x,y,X,Y=box
            d.polygon([tuple(project(p)) for p in ((x,y,0),(X,y,0),(X,Y,0),(x,Y,0))],fill=color)
    shadow=Image.new('L',size)
    sd=ImageDraw.Draw(shadow)
    for v,f,_ in meshes:
        s=v.copy()
        s[:,:2]+=s[:,2:3]*[.36,.48]
        s[:,2]=0
        p=project(s)[f]
        area=(p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,1,1]-p[:,0,1])*(p[:,2,0]-p[:,0,0])
        for tri in p[area<-.04].round().astype(int):
            sd.polygon(tri.flatten().tolist(),fill=64)
    im.paste('#69716A',mask=shadow.filter(ImageFilter.GaussianBlur(3)))
    pixels=np.array(im)
    depth=np.full((h,w),-np.inf,dtype=np.float32)
    light=np.array([-.36,-.65,1.]);light/=np.linalg.norm(light)
    for v,f,colors in meshes:
        tri=v[f]
        norms=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        front=norms@camera>1e-8
        norms=norms[front];q=f[front]
        lighting=.70+.30*np.maximum(0,(norms@light)/np.maximum(1e-12,np.linalg.norm(norms,axis=1)))
        cols=(colors[front]*lighting[:,None]).clip(0,255).astype('uint8')
        pts=project(v)[q]
        zs=(v@camera)[q]
        lows=np.maximum(np.floor(pts.min(1)).astype(int),0)
        highs=np.minimum(np.ceil(pts.max(1)).astype(int),[w-1,h-1])
        for p,z,col,(x0,y0),(x1,y1) in zip(pts,zs,cols,lows,highs):
            (ax,ay),(bx,by),(cx,cy)=p
            den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            if abs(den)<1e-8 or x1<x0 or y1<y0:continue
            x=np.arange(x0,x1+1)+.5-cx
            y=np.arange(y0,y1+1)[:,None]+.5-cy
            a=((by-cy)*x+(cx-bx)*y)/den
            b=((cy-ay)*x+(ax-cx)*y)/den
            zz=z[2]+a*(z[0]-z[2])+b*(z[1]-z[2])
            region=depth[y0:y1+1,x0:x1+1]
            mask=(a>=-1e-8)&(b>=-1e-8)&(a+b<=1+1e-8)&(zz>=region)
            pixels[y0:y1+1,x0:x1+1][mask]=col
            region[mask]=zz[mask]
    return Image.fromarray(pixels),project,scale

def header(d,title,japanese,right):
    txt(d,(62,40),'TOMICA   /   1:64',22,'mono',SAGE)
    txt(d,(60,78),title,76,'serif')
    txt(d,(64,172),japanese,25,'jp',MUTED)
    txt(d,(1938,52),right,22,'mono',SAGE,'ra')
    d.line((62,225,1938,225), fill=FAINT,width=2)

def hero(meshes,records):
    im=Image.new('RGB',(2000,1200),PAPER)
    d=ImageDraw.Draw(im)
    header(d,'Two blocks, one main street','コンビニと道路工事のある街','TOWN LAYOUT   /   01')
    town,_,_=view(meshes,(1450,793),-17,43,ground=True)
    im.paste(town,(22,242))
    d.line((1496,263,1496,1016),fill=FAINT,width=2)
    for y, codes, label, ja,angle,bg in [
        (265,['store','parking'],'The corner store','コンビニと6台分の駐車場',-16,'#E2E8D8'),
        (656,['work','barrier','cone'],'Roadworks yard','鉄板を外して遊べる工事区画',-18,'#EADECD')]:
        chosen=[m for m,r in zip(meshes,records) if r['code'] in codes]
        patch,_,_=view(chosen,(406,245),angle,34,bg,16)
        im.paste(patch,(1530,y))
        txt(d,(1530,y+253),label,37,'serif')
        txt(d,(1531,y+304),ja,19,'jp',MUTED)
    d.line((62,1054,1938,1054),fill=FAINT,width=2)
    for x,big,small in [(64,'02','走れる周回コース'),(537,'28','接続する道路パーツ'),(1073,'1,387 × 912 mm','組立外寸・横 × 奥行（四捨五入）')]:
        txt(d,(x,1072),big,48,'serif')
        txt(d,(x,1138),small,19,'jp',MUTED)
    im.save(HERE/'town_preview.png')

def plan(meshes,records):
    im=Image.new('RGB',(2000,1300),PAPER);d=ImageDraw.Draw(im)
    header(d,'Assembly map','上から見た配置図　｜　同じ記号は同じ道路パーツ','TOWN LAYOUT   /   02')
    ox,oy=28,243
    patch,project,scale=view(meshes,(1480,972),0,90,ground=True)
    im.paste(patch,(ox,oy))
    def screen(p):
        x,y=project(p);return x+ox,y+oy
    for r in records:
        if not r['ports']:continue
        code=r['code']
        x,y=screen([*r['label_xy'],3])
        width=17+len(code)*13
        d.rounded_rectangle((x-width/2,y-15,x+width/2,y+15),radius=8,fill='#F8F5E8',outline=SAGE,width=2)
        txt(d,(x,y+1),code,19,'bold',SAGE,'mm')
    d.line((1517,274,1517,1188),fill=FAINT,width=2)
    txt(d,(1550,281),'Road pieces',43,'serif')
    txt(d,(1551,344),'部品記号と使用数',23,'jp',MUTED)
    counts=Counter(r['code'] for r in records)
    for i,(code,label) in enumerate([('ST','直線'),('H','ハーフ直線'),('C','90°カーブ'),('G','ゆるい丘'),('R','小さな起伏'),('X','小型十字路'),('Z','直線横断歩道'),('J','交差点中央板'),('A','横断歩道付き進入路'),('L15','左15°カーブ'),('R15','右15°カーブ')]):
        y=405+53*i
        txt(d,(1553,y),code,22,'mono',SAGE)
        txt(d,(1630,y),label,21,'jp')
        txt(d,(1935,y),str(counts[code]),23,'mono',INK,'ra')
    d.line((1550,1010,1936,1010),fill=FAINT,width=2)
    txt(d,(1551,1035),'西側と東側の先端は延長用。',22,'jp',MUTED)
    txt(d,(1551,1080),'North is up.',23,'normal',MUTED)
    x,y=95,1170
    d.line((x,y,x+160*scale,y),fill=INK,width=4)
    for xx in (x,x+160*scale):d.line((xx,y-7,xx,y+7),fill=INK,width=3)
    txt(d,(x,y+12),'160 mm',19,'mono',MUTED)
    d.line((62,1225,1938,1225),fill=FAINT,width=2)
    txt(d,(65,1244),'Full scale in the 3MF  /  100%・mm単位',21,'jp',MUTED)
    im.save(HERE/'assembly_map.png')

if __name__=='__main__':
    from collections import Counter
    meshes=read_scene()
    records=json.loads((HERE/'placement.json').read_text())['placements']
    assert len(meshes)==len(records)
    hero(meshes,records)
    plan(meshes,records)
