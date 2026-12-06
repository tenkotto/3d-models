"""Draw top views from delivered STL triangles. Paint colours are suggestions."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from build import ROOT, io

SS = 2
FONT = Path('/System/Library/Fonts/Supplemental')
canvas = Image.new('RGB', (1440*SS, 890*SS), '#f5f3ed')
draw = ImageDraw.Draw(canvas)

def label(x,y,s,size,bold=False,colour='#283231'):
    font = ImageFont.truetype(str(FONT / ('Arial Bold.ttf' if bold else 'Arial.ttf')),size*SS)
    draw.text((x*SS,y*SS),s,font=font,fill=colour)

def view(name,origin,scale,angle=0,neighbour=False):
    src = ROOT/'source/flat_straight.stl' if neighbour else ROOT/'parts'/(name+'.stl')
    vertices,faces,_ = io.mesh_read(src,name)
    if neighbour: vertices += [144.5,-56,0]
    tri = vertices[faces]
    normals = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    tri = tri[normals[:,2]>0.0000001]
    centers=tri.mean(1)
    tops=np.ptp(tri[:,:,2],axis=1)<0.0001
    z=centers[:,2]
    cols=np.tile([60,67,68],(len(tri),1))
    cols[z<2.39]=[98,106,104]
    cols[(z>2.41)&tops&(z<2.81)]=[250,248,232]
    cols[(z>2.42)&(~tops)]=[182,177,165]
    cols[z>3.98]=[191,187,176]
    if name in ('approach','straight_crosswalk') and not neighbour:
        mid=101.75 if name=='approach' else 0
        # Paver plate and stud faces occur only inside the stamped rows.
        inside=(np.abs(centers[:,0]-mid)<28.2)&(abs(centers[:,1])>52.17)&(abs(centers[:,1])<61.6)
        # Gaps are the underlying sidewalk. The slope reaches full height at curb+9.
        floor=np.minimum(4.0,2.6+1.4*(abs(centers[:,1])-47.5)/9)
        cols[inside&(z>floor+0.11)]=[211,165,61]
        cols[inside&(z>floor+0.30)]=[242,197,96]
    if neighbour:
        cols=(cols*0.88+np.array([195,196,184])*0.12).astype(int)
    radians=np.deg2rad(angle)
    rot=np.array([[np.cos(radians),np.sin(radians)],[-np.sin(radians),np.cos(radians)]])
    xy=tri[:,:,:2]@rot
    xy=(xy*np.array([scale,-scale])+origin)*SS
    for k in np.argsort(z):
        draw.polygon([tuple(p) for p in xy[k]], fill=tuple(cols[k]))

# Crop connected reference straights to a common square around the junction.
label(42,22,'Japanese street crossings',37,True)
label(43,74,'1:64   /   Top views from the printable meshes',19)
base=canvas.copy()
for a in (0,90,180,270): view('existing',(420,482),1.74,a,True)
crop=(int(44*SS),int(108*SS),int(796*SS),int(846*SS))
patch=canvas.crop(crop)
canvas.paste(base);canvas.paste(patch,(crop[0],crop[1]))
view('centre',(420,482),1.74)
for a in (0,90,180,270): view('approach',(420,482),1.74,a)
label(56,122,'Four-way crossing',25,True)
label(56,158,'1 centre + 4 approaches',17)
label(842,115,'Mid-block crossing',24,True)
view('straight_crosswalk',(1118,332),2.38)
label(842,543,'Compact junction',24,True)
view('compact_cross',(1118,712),1.36)
label(45,855,'Pale road ends show adjoining tiles. Colours show a suggested paint finish.',16)
canvas.resize((1440,890),Image.Resampling.LANCZOS).save(ROOT/'preview.png')
