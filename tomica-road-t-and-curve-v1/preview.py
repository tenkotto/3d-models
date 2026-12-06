"""Right-side-up top views made directly from the print meshes."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from build import ROOT, io

S = 2
im = Image.new('RGB', (1300*S, 720*S), '#f7f6f2')
draw = ImageDraw.Draw(im)
def label(x,y,msg,size,bold=False):
    face = 'Arial Bold' if bold else 'Arial'
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/'+face+'.ttf',size*S)
    draw.text((x*S,y*S),msg,font=font,fill='#263534')

def render(name, placement, angle, origin, scale, second=False):
    v,f,_=io.mesh_read(ROOT/'parts'/(name+'.stl'),name)
    tri=v[f]
    norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    tri=tri[norm[:,2]>1e-7]
    z=tri[:,:,2].mean(axis=1)
    a=np.radians(angle)
    xy=tri[:,:,:2]@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+placement
    xy=(xy*[scale,-scale]+origin)*S
    for i in np.argsort(z):
        col='#596f73' if second else '#424e51'
        if z[i]<2.399: col='#778384'
        if z[i]>2.401: col='#f5f0d9'
        if z[i]>3.99: col='#b5b3a9'
        draw.polygon([tuple(p) for p in xy[i]],fill=col)

label(44,26,'T-junction and two-piece corner',36,True)
label(46,78,'1:64 Tomica roads   /   Assembled top views from the print files',21)
label(58,153,'T-junction',26,True)
label(694,153,'90-degree curve',26,True)
render('t_junction',[0,0],0,[313,426],2.55)
origin=[758,521]
scale=1.82
end=np.array([160*np.sin(np.pi/4),160*(1-np.cos(np.pi/4))])
render('curve_45',[0,0],0,origin,scale)
render('curve_45',end,45,origin,scale,True)
label(60,632,'1 tile   /   Stop line on the side road',20)
label(692,632,'2 identical tiles   /   45 degrees each',20)
label(60,678,'Colours indicate paint and the joint between tiles.',16)
im.resize((1300,720),Image.Resampling.LANCZOS).save(ROOT/'preview.png')
