"""Rebuild both print meshes and check their first-layer contact."""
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

NAMES = ('t_junction', 'curve_45')
CAD = ['/usr/bin/arch', '-x86_64', '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'] if sys.platform == 'darwin' else ['openscad']

def build():
    underside_audit.BASE = ROOT
    results = {}
    for name in NAMES:
        path = ROOT / 'parts' / (name + '.stl')
        subprocess.run(CAD + ['--backend', 'Manifold', '--hardwarnings', '--export-format',
                       'binstl', '-D', f'part="{name}"', '-o', str(path), str(ROOT/'source/roads.scad')], check=True)
        clean(path)
        mesh = io.mesh_read(path, name)
        topo = inspect_stl(path)
        assert topo['connected_shells'] == 1 and max(topo['size_mm'][:2]) <= 210
        under, _ = underside_audit.audit(path)
        assert under['flat_at_sampled_points'] and under['minimum_z_mm'] == 0
        vertices, faces, _ = mesh
        t = vertices[faces]
        n = np.cross(t[:,1]-t[:,0], t[:,2]-t[:,0])
        elevated = (n[:,2]<0) & (t[:,:,2].max(1)>0.001)
        area = float(-n[elevated,2].sum()/2)
        assert area < 0.002, (name, area)
        io.write_3mf(path.with_suffix('.3mf'), [(name,mesh)], plain=True)
        results[name] = dict(topology=topo, underside=under, raised_downface_projected_mm2=area)
    (ROOT/'mesh_checks.json').write_text(json.dumps(results,indent=2))
if __name__ == '__main__':
    build()
