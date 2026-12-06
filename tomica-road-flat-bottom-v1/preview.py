"""Render previews directly from final STL files, not generated concept art."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from build import ROOT,io
from underside_audit import audit
import render_mesh
def bottom_compare():
 font='/System/Library/Fonts/Supplemental/Arial.ttf';f=lambda n:ImageFont.truetype(font,n)
 im=Image.new('RGB',(1400,1010),'#f5f5f0');d=ImageDraw.Draw(im)
 d.text((40,22),'FLAT-BOTTOM ROADS / before and after',font=f(35),fill='#24373e')
 d.text((40,75),'Actual STL undersides: green = bed contact; orange = raised underside',font=f(23),fill='#36444a')
 selections=[('v5','straight'),('overpass','ramp_1')]
 for row,(group,name) in enumerate(selections):
  for col,folder in enumerate(['reference','parts']):
   report,m=audit(ROOT/folder/group/(name+'.stl'));x=40+col*690;y=140+row*410
   title=f'{name} / '+('BEFORE: 1.2 mm recess' if col==0 else 'AFTER: flat bottom')
   d.text((x,y),title,font=f(26),fill='#24373e')
   rgb=np.full((*m.shape,3),(224,226,224),dtype=np.uint8)
   rgb[np.isfinite(m)&(m<=.01)]=(63,153,125);rgb[np.isfinite(m)&(m>.01)]=(232,133,68)
   tile=Image.fromarray(rgb).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   tile=tile.resize((620,round(620*m.shape[0]/m.shape[1])),Image.Resampling.NEAREST)
   im.paste(tile,(x,y+45))
 d.text((40,972),'Connector openings are retained. Bridge locating pockets are a separate functional feature.',font=f(21),fill='#46565b')
 im.save(ROOT/'output'/'underside_before_after.png')
def gallery():
 parts=[];names=[('v5',n) for n in ['straight','straight_half','straight_crosswalk','cross_crosswalk']]+[('flow','bend_left_15'),('flow','bend_right_15'),('terrain','gentle_hill'),('terrain','rolling_road')]+[('overpass','ramp_1'),('v5','cross'),('v5','curve'),('terrain','hill_curve')]
 for i,(group,name) in enumerate(names):
  v,f,c=io.mesh_read(ROOT/'parts'/group/(name+'.stl'),name);p=v[f].mean(1);tri=v[f];norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);c[:]=(133,143,145)
  if group in ['v5','flow']:
   c[(norm[:,2]>0)&(p[:,2]>2.35)]=(65,80,85);c[p[:,2]>2.45]=(239,237,219)
  else:
   if group=='overpass':
    t=np.clip((p[:,0]-15.5-24)/752,0,1);z=2.4+78*t*t*(3-2*t)
   elif name=='hill_curve':
    a=np.degrees(np.arctan2(p[:,1]-15.5,136-p[:,0]));z=2.4+np.where((a>18)&(a<72),1.5*np.sin(np.pi*(a-18)/54)**2,0)
   else:
    rolling=name=='rolling_road';x=p[:,0];z=2.4+np.where((x>36)&(x<155),(1.5 if rolling else 4)*np.sin((2 if rolling else 1)*np.pi*(x-36)/119)**2,0)
   surface=(p[:,2]>=z-.01)&(norm[:,2]>0)
   if group=='overpass':surface&=(p[:,1]>3.01)&(p[:,1]<108.99)
   c[surface]=(65,80,85);c[surface&(p[:,2]>z+.05)]=(239,237,219)
  v=v+np.array([(i%4)*235,(2-i//4)*220,0]);parts.append((v,f,c))
 render_mesh.ROOT=ROOT
 render_mesh.render(parts,'parts_overview.png','FLAT-BOTTOM ROAD VARIANTS','12 revised types / Existing outline and connector openings retained','Actual final meshes | Suggested paint only | Print individual files in parts/',yaw=-5,elevation=65)
if __name__=='__main__':bottom_compare();gallery()
