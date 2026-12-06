"""Read-only audit of the lowest downward-facing STL surfaces. Units: mm."""
from pathlib import Path
import json, struct, hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
STEP=.5
def audit(path):
    data=path.read_bytes();n=struct.unpack_from('<I',data,80)[0]
    dt=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')])
    t=np.frombuffer(data,dt,count=n,offset=84)['v'].astype(float)
    cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);length=np.linalg.norm(cross,axis=1)
    nz=np.divide(cross[:,2],length,out=np.zeros_like(length),where=length>0)
    lo=t.min((0,1));hi=t.max((0,1))
    xs=np.arange(lo[0]+STEP/2,hi[0],STEP);ys=np.arange(lo[1]+STEP/2,hi[1],STEP)
    bottom=np.full((len(ys),len(xs)),np.inf)
    for q in t[nz<-.01]:
        a,b,c=q
        xi=np.flatnonzero((xs>=q[:,0].min()-1e-6)&(xs<=q[:,0].max()+1e-6))
        yi=np.flatnonzero((ys>=q[:,1].min()-1e-6)&(ys<=q[:,1].max()+1e-6))
        if not len(xi) or not len(yi):continue
        xx,yy=np.meshgrid(xs[xi],ys[yi])
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-10:continue
        u=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
        v=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den
        w=1-u-v;inside=(u>=-1e-7)&(v>=-1e-7)&(w>=-1e-7)
        z=u*a[2]+v*b[2]+w*c[2]
        region=bottom[np.ix_(yi,xi)];region[inside]=np.minimum(region[inside],z[inside]);bottom[np.ix_(yi,xi)]=region
    solid=np.isfinite(bottom);raised=solid&(bottom>.01)
    # Horizontal faces report exact ceiling heights, not only raster samples.
    horizontal=(nz<-.9999)&(t[:,:,2].min(1)>.01)
    heights=np.unique(np.round(t[horizontal,:,2].ravel(),4)).tolist()
    row=dict(file=str(path.relative_to(BASE)),sha256=hashlib.sha256(data).hexdigest(),minimum_z_mm=float(lo[2]),size_mm=(hi-lo).tolist(),sample_step_mm=STEP,sampled_recess_xy_area_mm2=float(raised.sum()*STEP**2),sampled_bed_xy_area_mm2=float((solid&~raised).sum()*STEP**2),lowest_surface_above_bed_mm=np.unique(np.round(bottom[raised],4)).tolist(),horizontal_downward_face_heights_mm=heights,flat_at_sampled_points=not bool(raised.any()))
    return row,bottom
def main():
    folders=['tomica-overpass-efficient-v2/parts','tomica-road-flow-v1/parts','tomica-road-terrain-v1/parts','tomica-road-kit-v5']
    rows=[];maps={}
    for folder in folders:
        for p in sorted((BASE/folder).glob('*.stl')):
            row,m=audit(p);rows.append(row);maps[p.stem]=m
    (ROOT/'results.json').write_text(json.dumps(dict(method='Lowest downward surface raster, 0.5 mm grid. Exact horizontal face heights also reported. Grid can miss sub-grid features; not a physical or slicer-support guarantee.',parts=rows),indent=2))
    font='/System/Library/Fonts/Supplemental/Arial.ttf'
    f=lambda n:ImageFont.truetype(font,n)
    im=Image.new('RGB',(1400,1040),'#f5f5f0');d=ImageDraw.Draw(im)
    d.text((40,25),'ROAD UNDERSIDE CHECK / actual STL geometry',font=f(34),fill='#24373e')
    d.text((40,78),'XY projection: green = bed contact; orange = recessed / elevated underside',font=f(23),fill='#36444a')
    selected=[('straight','Existing straight / 1.2 mm recess'),('ramp_1','Overpass ramp 1 / 1.2 mm recess'),('ramp_2','Overpass ramp 2 / flat bottom'),('bridge_deck','Bridge deck / locating pockets')]
    for i,(name,title) in enumerate(selected):
        x=40+(i%2)*690;y=140+(i//2)*420
        m=maps[name];rgb=np.full((*m.shape,3),(224,226,224),dtype=np.uint8)
        rgb[np.isfinite(m)&(m<=.01)]=(63,153,125);rgb[np.isfinite(m)&(m>.01)]=(232,133,68)
        tile=Image.fromarray(rgb).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        tile.thumbnail((620,335));tile=tile.resize((620,round(620*m.shape[0]/m.shape[1])),Image.Resampling.NEAREST)
        d.text((x,y),title,font=f(26),fill='#24373e');im.paste(tile,(x,y+48))
    d.text((40,1000),'Grey = outside material / through-opening. Small details require CAD review; no geometry was modified.',font=f(20),fill='#46565b')
    im.save(ROOT/'underside_check.png')
    for row in rows:print(row['file'],row['lowest_surface_above_bed_mm'],row['sampled_recess_xy_area_mm2'])
if __name__=='__main__':main()
