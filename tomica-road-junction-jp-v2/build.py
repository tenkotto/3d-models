"""Export from editable SCAD and run the workspace's road mesh checks."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'tomica-road-flat-bottom-v1/tools'))
import kit_support as io
from mesh_check import inspect_stl
from mesh_cleanup import clean
import underside_audit

NAMES = ('centre','approach','straight_crosswalk','compact_cross')
CAD = ['/usr/bin/arch','-x86_64','/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'] if sys.platform=='darwin' else ['openscad']

def build():
    report = {}
    underside_audit.BASE = ROOT
    for name in NAMES:
        path = ROOT / 'parts' / (name + '.stl')
        subprocess.run(CAD + ['--backend','Manifold','--hardwarnings','--export-format','binstl',
                       '-D',f'part="{name}"','-o',str(path),str(ROOT/'source/junction.scad')],check=True)
        clean(path)
        mesh = io.mesh_read(path,name)
        check = inspect_stl(path)
        assert check['connected_shells'] == 1
        assert max(check['size_mm'][:2]) <= 210
        underside, _ = underside_audit.audit(path)
        assert underside['flat_at_sampled_points']
        v,f,_ = mesh
        t = v[f]
        normal = np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        raised = (normal[:,2]<0) & (t[:,:,2].max(1)>0.001)
        assert (-normal[raised,2]/2).sum()<0.001, (name,(-normal[raised,2]/2).sum())
        io.write_3mf(path.with_suffix('.3mf'),[(name,mesh)],plain=True)
        report[name] = dict(mesh=check, underside=underside,raised_downface_projected_mm2=float(-normal[raised,2].sum()/2))
    (ROOT/'validation.json').write_text(json.dumps(report,indent=2))
if __name__ == '__main__':
    build()
