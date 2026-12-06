"""Place the existing town kits in millimetres. Run with NumPy and Pillow."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'tomica-road-flat-bottom-v1/tools'))
import kit_support as io
import render_mesh

FLAT = ROOT / 'tomica-road-flat-bottom-v1/parts'
JP = ROOT / 'tomica-road-junction-jp-v2/parts'
SITE = ROOT / 'construction-zone-kit-jp-v2/parts'
FLOW = json.loads((ROOT/'tomica-road-flow-v1/output/validation.json').read_text())
ASSETS = {
    'ST': FLAT/'v5/straight.stl', 'H': FLAT/'v5/straight_half.stl',
    'C': FLAT/'v5/curve.stl', 'G': FLAT/'terrain/gentle_hill.stl',
    'R': FLAT/'terrain/rolling_road.stl', 'L15': FLAT/'flow/bend_left_15.stl',
    'R15': FLAT/'flow/bend_right_15.stl', 'X': JP/'compact_cross.stl',
    'Z': JP/'straight_crosswalk.stl', 'J': JP/'centre.stl', 'A': JP/'approach.stl',
    'store': ROOT/'convenience_store/flat_kit/output/assembly.3mf',
    'parking': ROOT/'parking_300/output/parking_300.3mf',
    'work': ROOT/'construction-lift-off-road-v1/output/open_VIEW_ONLY.3mf',
    'cone': SITE/'cone.stl', 'barrier': SITE/'barrier.stl',
}
ROAD_CODES = tuple(ASSETS)[:11]

def rot(angle):
    c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
    return np.round([[c,s,0],[-s,c,0],[0,0,1]], 14)

@lru_cache(None)
def source(code):
    path = ASSETS[code]
    if path.suffix == '.3mf':
        return render_mesh.load(path)
    v, f, col = io.mesh_read(path, path.stem)
    if code not in ROAD_CODES:
        return v, f, col
    p = v[f].mean(axis=1)
    x,y,z = p.T
    col[:] = (68,79,81)
    col[z < 2.38] = (113,123,119)
    if code in ('G','R'):
        t = np.clip((x-36)/119,0,1)
        level = 2.4+(4 if code=='G' else 1.5)*np.sin(np.pi*t*(1 if code=='G' else 2))**2
    else:
        level = 2.4
    col[z > level+.08] = (247,244,222)
    if code in ('Z','J','A','X'):
        col[z>2.62] = (193,187,170)
        if code in ('Z','A'):
            mid = 101.75 if code=='A' else 0
            floor = np.minimum(4,2.6+1.4*(np.abs(y)-47.5)/9)
            dots = (np.abs(x-mid)<28.2)&(np.abs(y)>52.17)&(np.abs(y)<61.6)&(z>floor+.11)
            col[dots]=(239,187,67)
    return v, f, col

def local_point(xy, anchor, angle, datum):
    return (np.r_[xy,0.] - np.r_[datum,0.]) @ rot(angle) + np.r_[anchor,0.]

def compose():
    items, placed = [], []
    def put(code, at, angle=0, datum=(0,0), ports=()):
        v, f, col = source(code)
        offset = local_point((0,0),at,angle,datum)
        world = v @ rot(angle) + offset
        record = dict(code=code, file=str(ASSETS[code].relative_to(ROOT)),
                      angle=angle, translation=offset.tolist(),
                      label_xy=((world.min(0)+world.max(0))[:2]/2).tolist(),
                      ports=[(local_point(xy,at,angle,datum)[:2].round(5).tolist(),(direction+angle)%360)
                             for xy,direction in ports])
        items.append((f'{len(items)+1:02d}_{code}',(world,f,col)))
        placed.append(record)

    def straight(code,x,y,a=0):
        span = 80 if code=='H' else 160
        datum=(0,0) if code=='Z' else (span/2+15.5,56)
        put(code,(x,y),a,datum, [((datum[0]-span/2,datum[1]),180),((datum[0]+span/2,datum[1]),0)])

    # The compact junction sits at the origin. The four-crossing centre is 640 mm east.
    directions=[(1,0,0),(0,1,90),(-1,0,180),(0,-1,270)]
    for code,x,r in [('X',0,80),('J',640,68)]:
        put(code,(x,0),ports=[((r*dx,r*dy),a) for dx,dy,a in directions])
    for _,_,a in directions:
        put('A',(640,0),a,ports=[((68,0),180),((160,0),0)])

    for code,x in [('ST',160),('ST',320),('H',440)]:
        straight(code,x,0)
    straight('Z',-160,0)
    for code,x,y in [('ST',0,160),('ST',0,320),('ST',640,240),('H',640,360),
                     ('ST',0,-160),('H',640,-200)]:
        straight(code,x,y,90)
    for code,x,y in [('ST',160,480),('G',320,480),('ST',480,480),
                     ('ST',160,-320),('R',320,-320),('ST',480,-320)]:
        straight(code,x,y)
    for at,angle in [((0,400),0),((560,480),-90),((640,-240),180),((80,-320),90)]:
        put('C',at,angle,(56,15.5), [((56,15.5),270),((136,95.5),0)])

    dx,dy,angle = FLOW['end_pose_left']
    at=np.array([800.,0.])
    for code,sign,a in [('L15',1,0),('R15',-1,angle)]:
        datum=np.array(FLOW['parts'][ASSETS[code].stem]['assembly_to_print_translation_mm'][:2])
        end=datum+[dx,sign*dy]
        put(code,at,a,datum,[(datum,180),(end,sign*angle)])
        at=local_point(end,at,a,datum)[:2]

    put('parking',(156,56))
    put('store',(156,184))
    put('work',(229,-209))
    for x in (204,260,316,372,414):
        put('cone',(x,-86))
    for x in (188,295,408):
        put('barrier',(x,-260))
    return items, placed

def verify(items, records):
    seams=defaultdict(list)
    road_count=sum(bool(r['ports']) for r in records)
    for i,r in enumerate(records[:road_count]):
        for point,angle in r['ports']:
            seams[tuple(point)].append((i,angle))
    graph=defaultdict(set)
    open_ports=[]
    for point,ends in seams.items():
        if len(ends)==1:
            open_ports.append(point)
        else:
            assert len(ends)==2 and abs((ends[0][1]-ends[1][1])%360-180)<1e-5, (point,ends)
            a,b=[p[0] for p in ends]
            graph[a].add(b)
            graph[b].add(a)
    reached={0}
    frontier=[0]
    while frontier:
        unseen=graph[frontier.pop()]-reached
        reached.update(unseen); frontier.extend(unseen)
    links=len(seams)-len(open_ports)
    assert len(reached)==road_count and links-road_count+1==2 and len(open_ports)==2
    vertices=np.vstack([m[0] for _,m in items])
    return dict(road_parts=road_count, matched_seams=links, independent_loops=2,
                open_ends_mm=open_ports, scene_bounds_mm=[vertices.min(0).round(4).tolist(),vertices.max(0).round(4).tolist()],
                size_mm=np.ptp(vertices,0).round(4).tolist(),counts=Counter(r['code'] for r in records))

if __name__=='__main__':
    items,records=compose()
    audit=verify(items,records)
    io.write_3mf(HERE/'town_VIEW_ONLY.3mf',items)
    (HERE/'placement.json').write_text(json.dumps(dict(**audit,placements=records), indent=2))
    print(audit)
