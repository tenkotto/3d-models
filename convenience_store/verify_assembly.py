"""Check nominal part interference; zero-thickness contact faces are allowed."""
from pathlib import Path
import json
import platform
import re
import shutil
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parent


def verify():
    exe=shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'
    cmd=[exe]
    probe=subprocess.run(cmd+['--version'],capture_output=True,text=True)
    if probe.returncode and platform.system()=='Darwin' and 'neon' in probe.stderr:
        cmd=['/usr/bin/arch','-x86_64',exe]
    checks={
      'shell_facade':'shell(); facade();',
      'facade_return':'facade(); side_return();',
      'shell_return':'shell(); side_return();',
      'roof_body':'roof(); union(){shell();facade();side_return();}',
      'front_glazing_frame':'glass_front(); union(){shell();facade();side_return();}',
      'side_glazing_frame':'glass_side(); union(){shell();facade();side_return();}',
      'glazing_corner':'glass_front(); glass_side();',
      'rail_sockets':'rails(); shell();',
    }
    results={}
    with tempfile.TemporaryDirectory(prefix='store_fit_') as folder:
        for name,body in checks.items():
            src=Path(folder)/f'{name}.scad'; dst=src.with_suffix('.stl')
            src.write_text(f'use <{ROOT}/store.scad>\nintersection(){{{body}}}\n')
            run=subprocess.run(cmd+['--export-format','asciistl','-o',str(dst),str(src)],capture_output=True,text=True)
            volume=0.0
            if 'Current top level object is empty' not in run.stderr:
                assert run.returncode==0,run.stderr
                vertices=[tuple(map(float,m)) for m in re.findall(r'vertex\s+([\d.e+-]+)\s+([\d.e+-]+)\s+([\d.e+-]+)',dst.read_text())]
                for i in range(0,len(vertices),3):
                    a,b,c=vertices[i:i+3]
                    cross=(b[1]*c[2]-b[2]*c[1],b[2]*c[0]-b[0]*c[2],b[0]*c[1]-b[1]*c[0])
                    volume+=sum(a[j]*cross[j] for j in range(3))/6
            assert abs(volume)<.001,(name,volume)
            results[name]=volume
            print(name,'no overlapping solid volume',flush=True)
    (ROOT/'output/assembly_clearance_checks.json').write_text(json.dumps({
        'intersection_volume_mm3':results,'tolerance_mm3':.001,
        'scope':'Nominal CAD interference checks only; physical fits not verified.'},indent=2)+'\n')


if __name__=='__main__': verify()
