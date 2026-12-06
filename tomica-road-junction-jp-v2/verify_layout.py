"""Check the actual assembly, neighboring flat roads, and plan-view vehicle sweeps."""
import json
import math
import struct
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build import CAD, ROOT, io

def mesh_expr(name):
    return 'import(' + json.dumps(str(ROOT/'parts'/(name+'.stl')),ensure_ascii=False) + ');'

def collision_volume(folder,a,b):
    source=folder/'check.scad'
    dst=folder/'overlap.stl'
    dst.unlink(missing_ok=True)
    source.write_text('intersection(){'+a+b+'}')
    result=subprocess.run(CAD+['--backend','Manifold','--export-format','binstl','-o',str(dst),str(source)],capture_output=True,text=True)
    if not dst.exists():
        assert 'empty' in result.stderr.lower() and 'ERROR' not in result.stderr, result.stderr
        return 0.
    assert result.returncode==0, result.stderr
    v,f,_=io.mesh_read(dst,'overlap')
    tri=v[f]
    return abs(float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6))

def turning_check(compact):
    # Mask the actual raised curbs and landings above the white paint.
    scale=5
    size=1800
    mask=Image.new('1',(size,size))
    draw=ImageDraw.Draw(mask)
    def pixels(points):
        return [tuple(p) for p in (points*np.array([scale,-scale])+size/2)]
    def kerbs(name,angle):
        v,f,_=io.mesh_read(ROOT/'parts'/(name+'.stl'),name)
        tri=v[f]
        # For the car paths, include the entire sloped curb-cut triangles.
        t=tri[tri[:,:,2].max(1)>2.601]
        ang=math.radians(angle)
        R=np.array([[math.cos(ang),math.sin(ang)],[-math.sin(ang),math.cos(ang)]])
        for q in t: draw.polygon(pixels(q[:,:2]@R),fill=1)
    if compact:
        kerbs('compact_cross',0)
    else:
        kerbs('centre',0)
        for a in range(0,360,90): kerbs('approach',a)
    obstacles=np.array(mask)
    swept={}
    half_length,half_width=37.5,16
    corners=np.array([[-half_length,-half_width],[half_length,-half_width],
                      [half_length,half_width],[-half_length,half_width]])
    for route in ('straight','left','right'):
        path=[(-23.75,y,90) for y in np.arange(-175,-64.5,0.5)]
        if route=='straight':
            path.extend((-23.75,y,90) for y in np.arange(-64.5,175.1,.5))
        else:
            sign=-1 if route=='left' else 1
            cx=64.5*sign
            radius=abs(-23.75-cx)
            for angle in np.linspace(0,math.pi/2,361):
                path.append((cx-sign*radius*math.cos(angle),-64.5+radius*math.sin(angle),
                             90-sign*math.degrees(angle)))
            path.extend((cx+sign*u,-64.5+radius,180 if sign<0 else 0) for u in np.arange(0,111,.5))
        swept_mask=Image.new('1',(size,size))
        pen=ImageDraw.Draw(swept_mask)
        for x,y,heading in path:
            a=math.radians(heading)
            rot=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
            pen.polygon(pixels(corners@rot+[x,y]),fill=1)
        hits=int((np.array(swept_mask)&obstacles).sum())
        assert hits==0, (compact,route,hits)
        swept[route]=hits
    return swept

def measured_bars(name):
    v,f,_=io.mesh_read(ROOT/'parts'/(name+'.stl'),name)
    t=v[f]
    hi=t[np.all(np.isclose(t[:,:,2],2.6,atol=1e-5),axis=1)]
    start=70.5 if name=='approach' else -31.25
    xs=hi[:,:,0]
    zebras=hi[(xs.min(1)>=start-.001)&(xs.max(1)<=start+62.501)&(np.max(abs(hi[:,:,1]),axis=1)<47.5)]
    intervals=sorted({(round(float(t[:,1].min()),4),round(float(t[:,1].max()),4)) for t in zebras})
    assert len(intervals)==7, intervals
    assert np.allclose([b-a for a,b in intervals],7.03125,atol=.0002)
    assert np.allclose([c-b for (_,b),(c,_) in zip(intervals,intervals[1:])],7.03125,atol=.0002)
    assert np.allclose(np.ptp(zebras[:,:,0],axis=1),62.5,atol=.0002)
    stop=hi[(xs.min(1)>start+62.5+15.9)&(abs(hi[:,:,1].min(1)+45)<.001)&(abs(hi[:,:,1].max(1)+1.5)<.001)]
    assert len(stop)>=2
    assert abs(stop[:,:,0].min()-(start+62.5)-16)<.001
    return {'bars':7,'length_mm':62.5,'bar_width_mm':7.03125,'gap_mm':7.03125,'near_edge_setback_mm':16}

def main():
    legacy='import('+json.dumps(str(ROOT/'source/flat_straight.stl'),ensure_ascii=False)+');'
    def next_road(seam): return f'translate([{seam-15.5},-56,0])'+legacy
    jobs={'centre/approach':(mesh_expr('centre'),mesh_expr('approach')),
          'adjacent approaches':(mesh_expr('approach'),'rotate(90)'+mesh_expr('approach')),
          'approach/old straight':(mesh_expr('approach'),next_road(160))}
    for deg in range(0,360,90):
        jobs[f'compact/{deg}']=(mesh_expr('compact_cross'),f'rotate({deg})'+next_road(80))
    for deg in [0,180]:
        jobs[f'straight/{deg}']=(mesh_expr('straight_crosswalk'),f'rotate({deg})'+next_road(80))
    with tempfile.TemporaryDirectory() as work:
        intersections={name:collision_volume(Path(work),*pair) for name,pair in jobs.items()}
    assert max(intersections.values())<.001, intersections
    report=dict(overlap_mm3=intersections,
                marking_measurements={n:measured_bars(n) for n in ['approach','straight_crosswalk']},
                vehicle_mm=[75,32],swept_mask_step_mm=.2,turn_sampling_deg=.25,
                curb_overlap_pixels={'main':turning_check(False),'compact':turning_check(True)})
    (ROOT/'layout_checks.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
