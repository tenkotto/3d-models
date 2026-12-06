"""Fit the actual STLs together, then sweep a rectangular car along the traffic lanes."""
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from build import ROOT, io

sys.path.insert(0, str(ROOT.parent/'tomica-road-junction-jp-v2'))
from verify_layout import collision_volume

def rotation(angle):
    a = math.radians(angle)
    return np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])

def turn_end():
    return np.array([160*math.sin(math.pi/4),160*(1-math.cos(math.pi/4))])

def shape(path):
    return 'import('+json.dumps(str(path),ensure_ascii=False)+');'

def place(expr, xy, angle):
    return f'translate([{xy[0]},{xy[1]},0]) rotate({angle}) ' + expr

def mesh(name):
    v,f,_=io.mesh_read(ROOT/'parts'/(name+'.stl'), name)
    return v[f]

def joints():
    t, c = (shape(ROOT/'parts'/(name+'.stl')) for name in ('t_junction','curve_45'))
    next_road = place(shape(ROOT/'source/flat_straight.stl'), [-15.5,-56], 0)
    end = turn_end()
    second = place(c, end, 45)
    final = end + end@rotation(45)
    assert np.allclose(final,[160,160])
    pairs={f't/straight {a}': (t,place(next_road,np.array([80,0])@rotation(a),a)) for a in (0,90,180)}
    pairs.update({'curve/start': (c,place(next_road,[0,0],180)),
                  'curve/curve': (c,second), 'curve/end': (second,place(next_road,final,90)),
                  't/curve': (t,place(c,[80,0],0))})
    with tempfile.TemporaryDirectory() as work:
        overlap = {name:collision_volume(Path(work),*p) for name,p in pairs.items()}
    assert max(overlap.values()) < .005, overlap
    return overlap

resolution = .2
def blank(): return Image.new('1',(2400,2400))
def polygon(pen, xy):
    pen.polygon([tuple(p) for p in xy/resolution+[1170,1170]],fill=1)

def obstacles(tr, height):
    img=blank()
    pen=ImageDraw.Draw(img)
    for face in tr[np.min(tr[:,:,2],axis=1)>height]:
        polygon(pen,face[:,:2])
    return np.asarray(img)

def sweep(path):
    img=blank()
    pen=ImageDraw.Draw(img)
    corners=np.array([[-37.5,-16],[37.5,-16],[37.5,16],[-37.5,16]])
    for centre,heading in path: polygon(pen,corners@rotation(heading)+centre)
    return np.asarray(img)

def t_routes():
    curb=obstacles(mesh('t_junction'),3.99)
    hits={}
    # For a reference arrival from the south, rotate each valid route to its port.
    for entry,angle in [('north',180),('east',90),('west',270)]:
        for route,exit_angle in [('left',180),('right',0),('straight',90)]:
            if (angle+exit_angle)%360==270: continue  # closed side
            path=[([-23.75,y],90) for y in np.arange(-135,-64.5,.5)]
            if route=='straight':
                path.extend(([-23.75,y],90) for y in np.arange(-64.5,135,.5))
            else:
                sign=-1 if route=='left' else 1
                cx=64.5*sign
                r=abs(-23.75-cx)
                for a in np.linspace(0,np.pi/2,361):
                    path.append(([cx-sign*r*np.cos(a),-64.5+r*np.sin(a)],90-sign*np.degrees(a)))
                path.extend(([cx+sign*u,-64.5+r],exit_angle) for u in np.arange(0,71,.5))
            mask=sweep((p@rotation(angle),h+angle) for p,h in path)
            hits[f'{entry} {route}']=int((curb & mask).sum())
    assert len(hits)==6 and max(hits.values())==0, hits
    return hits

def curved_routes():
    tr=mesh('curve_45')
    second=tr.copy()
    second[:,:,:2]=tr[:,:,:2]@rotation(45)+turn_end()
    both=np.concatenate((tr,second))
    markings=obstacles(both,2.79)
    radius=160-20/math.tan(math.pi/8)
    masks=[]
    for offset in (24.5,-22.5):
        path=[]
        for origin,yaw in [([0,0],0),(turn_end(),45)]:
            segment=[([x,offset],0) for x in np.arange(0,20,.5)]
            for a in np.linspace(0,np.pi/4,181):
                segment.append(([20+(radius-offset)*np.sin(a),radius-(radius-offset)*np.cos(a)],np.degrees(a)))
            for u in np.arange(-20,.1,.5):
                segment.append((turn_end()+np.array([u,offset])@rotation(45),45))
            path.extend((p@rotation(yaw)+origin,h+yaw) for p,h in segment)
        masks.append(sweep(path))
    hits=[int((m & markings).sum()) for m in masks]
    common=int((masks[0]&masks[1]).sum())
    assert max(hits)==0 and common==0, (hits,common)
    return dict(footprint_mm=np.ptp(both.reshape(-1,3),axis=0).tolist(), lane_offsets_mm=[24.5,-22.5],
                painted_line_overlap_pixels=hits,opposing_sweeps_overlap_pixels=common)

if __name__=='__main__':
    report=dict(solid_overlap_mm3=joints(),end_seam_offset_mm=[160,160],end_heading_deg=90,
                assumed_car_mm=[75,32],mask_pixel_mm=resolution, t_curb_hits=t_routes(), curve=curved_routes())
    (ROOT/'layout_checks.json').write_text(json.dumps(report,indent=2))
