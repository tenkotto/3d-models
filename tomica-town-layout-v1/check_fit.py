"""Intersect road pairs with overlapping 3D bounds, using the placed STL solids."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from build import ASSETS, HERE, ROOT, compose, io

def intersections():
    items, records=compose()
    bounds=[(m[0].min(0),m[0].max(0)) for _,m in items]
    pairs=[]
    for i,(lo,hi) in enumerate(bounds):
        for j,(other_low,other_high) in enumerate(bounds[:i]):
            if np.min(np.minimum(hi,other_high)-np.maximum(lo,other_low))<0.0001:
                continue
            assert records[i]['ports'] and records[j]['ports'], (i,j,'scenery overlap')
            pairs.append((i,j))
    def solid(i):
        r=records[i]
        filepath=json.dumps(str(ROOT/r['file']),ensure_ascii=False)
        return f'translate({r["translation"]}) rotate([0,0,{r["angle"]}]) import({filepath});'
    def check(pair):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            scad=path/'pair.scad'
            scad.write_text('intersection(){'+''.join(solid(i) for i in pair)+'}')
            stl=path/'overlap.stl'
            binary='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'
            cmd=['/usr/bin/arch','-x86_64',binary,'--backend','Manifold','--export-format','binstl','-o',str(stl),str(scad)]
            run=subprocess.run(cmd,capture_output=True,text=True)
            if not stl.exists():
                assert 'empty' in run.stderr.lower() and 'ERROR' not in run.stderr, run.stderr
                return 0.
            assert run.returncode==0,run.stderr
            v,f,_=io.mesh_read(stl,'overlap')
            q=v[f]-v.mean(0)
            return float(abs(np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum())/6)
    with ThreadPoolExecutor(max_workers=3) as workers:
        values=list(workers.map(check,pairs))
    result={f'{items[i][0]} / {items[j][0]}':round(value,7) for (i,j),value in zip(pairs,values)}
    print(sorted(result.items(),key=lambda x:-x[1])[:10], flush=True)
    (HERE/'mesh_fit.json').write_text(json.dumps(result,indent=2))
    assert max(values)<.01,'Inspect the reported overlaps.'

if __name__=='__main__':
    intersections()
