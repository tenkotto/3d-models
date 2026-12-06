"""Software-render the exported 3MF. Requires Pillow and NumPy."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET
import zipfile
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = Path(__file__).resolve().parent
NS = {'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
with zipfile.ZipFile(ROOT/'output/parking_6.3mf') as archive:
    model = ET.fromstring(archive.read('3D/3dmodel.model'))
vertices = [tuple(float(v.get(k)) for k in ('x','y','z')) for v in model.findall('.//m:vertex',NS)]
colors = [tuple(bytes.fromhex(b.get('displaycolor')[1:7])) for b in model.findall('.//m:base',NS)]
faces = [(tuple(int(t.get(k)) for k in ('v1','v2','v3')), int(t.get('p1','0')))
         for t in model.findall('.//m:triangle',NS)]
S = 2
im = Image.new('RGB',(1600*S,1100*S),'#ECEDE8')
d = ImageDraw.Draw(im)


def font(size):
    for name in ['/System/Library/Fonts/Supplemental/Arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if Path(name).exists():
            return ImageFont.truetype(name,size*S)
    return ImageFont.load_default()


def text(x,y,value,size=24,fill='#34404A'):
    d.text((x*S,y*S),value,font=font(size),fill=fill)


def project(v):
    x,y,z = v
    return ((190+4.55*(.923*x+.385*y))*S,
            (630+4.55*(.292*x-.702*y-.65*z))*S)


text(90,65,'SIX-SPACE PARKING',52)
text(93,139,'1/64 scale play accessory  /  Actual exported CAD geometry',25,'#68747B')
camera=(.25025,-.59995,.760606)
light=(-.25,-.5,1)


pixels = np.array(im)
zbuffer = np.full((1100*S,1600*S), -np.inf, dtype=np.float32)
for indices, color_index in faces:
    a,b,c = [vertices[i] for i in indices]
    u = tuple(b[j]-a[j] for j in range(3))
    v = tuple(c[j]-a[j] for j in range(3))
    normal=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    if sum(normal[j]*camera[j] for j in range(3)) <= 0:
        continue
    length=math.sqrt(sum(n*n for n in normal))
    illumination=.60+.40*max(0,sum(normal[j]*light[j] for j in range(3))/length/math.sqrt(1.3125))
    color=tuple(round(channel*illumination) for channel in colors[color_index])
    points = [project(point) for point in (a,b,c)]
    x0=max(0,math.floor(min(p[0] for p in points)))
    x1=min(1600*S-1,math.ceil(max(p[0] for p in points)))
    y0=max(0,math.floor(min(p[1] for p in points)))
    y1=min(1100*S-1,math.ceil(max(p[1] for p in points)))
    xx,yy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
    (ax,ay),(bx,by),(cx,cy)=points
    denominator=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
    if abs(denominator)<1e-10:
        continue
    wa=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/denominator
    wb=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/denominator
    wc=1-wa-wb
    depths=[sum(point[j]*camera[j] for j in range(3)) for point in (a,b,c)]
    zz=wa*depths[0]+wb*depths[1]+wc*depths[2]
    region=zbuffer[y0:y1+1,x0:x1+1]
    visible=(wa>=-1e-7)&(wb>=-1e-7)&(wc>=-1e-7)&(zz>=region)
    pixels[y0:y1+1,x0:x1+1][visible]=color
    region[visible]=zz[visible]

im=Image.fromarray(pixels)
d=ImageDraw.Draw(im)

d.line([(90*S,949*S),(1510*S,949*S)],fill='#C6CCC8',width=2*S)
text(93,976,'216 x 128 mm',31)
text(93,1021,'Overall footprint',20,'#68747B')
text(610,976,'6 bays / 34 x 78 mm',31)
text(610,1021,'Open approach lane: 38 mm',20,'#68747B')
text(1170,976,'Wheel stops',31)
text(1170,1021,'22 x 4 x 3 mm each',20,'#68747B')
im.resize((1600,1100),Image.Resampling.LANCZOS).save(ROOT/'output/parking_6_preview.png')
print(ROOT/'output/parking_6_preview.png')
