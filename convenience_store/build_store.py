"""Export printable parts, normalize them to the bed, and check topology."""
from pathlib import Path
import hashlib
import json
import platform
import shutil
import struct
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from verify_model import inspect_stl

PARTS=['shell_left','shell_right','facade_left','facade_right','side_return',
       'roof_left','roof_right','glass_left','glass_right','glass_side','rail','mat']


def normalize(path):
    data=bytearray(path.read_bytes())
    n=struct.unpack_from('<I',data,80)[0]
    points=[struct.unpack_from('<3f',data,84+50*i+12+12*j) for i in range(n) for j in range(3)]
    lo=[min(p[k] for p in points) for k in range(3)]
    for i in range(n):
        for j in range(3):
            offset=84+50*i+12+12*j
            p=struct.unpack_from('<3f',data,offset)
            struct.pack_into('<3f',data,offset,*[p[k]-lo[k] for k in range(3)])
    path.write_bytes(data)
    return lo


def main():
    exe=shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'
    cmd=[exe]
    probe=subprocess.run(cmd+['--version'],capture_output=True,text=True)
    if probe.returncode and platform.system()=='Darwin' and 'neon' in probe.stderr:
        cmd=['/usr/bin/arch','-x86_64',exe]
    (ROOT/'output').mkdir(exist_ok=True)
    (ROOT/'print_parts').mkdir(exist_ok=True)
    manifest={}
    for part in PARTS:
        path=ROOT/'print_parts'/f'{part}.stl'
        run=subprocess.run(cmd+['--hardwarnings','--export-format','binstl','-D',f'part="{part}"',
             '-D','print_orientation=true','-o',str(path),str(ROOT/'store.scad')],capture_output=True,text=True)
        if run.returncode:
            raise RuntimeError(run.stdout+run.stderr)
        lo=normalize(path)
        result=inspect_stl(path)
        assert result['connected_shells']==1,(part,result)
        assert result['size_mm'][0] <= 210 and result['size_mm'][1] <= 210,(part,result)
        result['removed_origin_mm']=lo
        result['copies']=6 if part=='rail' else 1
        manifest[part]=result
        print(part,result['size_mm'],'closed solid',flush=True)
    for filename in ['store_assembled.3mf','store_assembled.stl']:
        args=['--export-format','binstl'] if filename.endswith('.stl') else []
        subprocess.run(cmd+['--hardwarnings']+args+['-o',str(ROOT/'output'/filename),str(ROOT/'store.scad')],check=True,capture_output=True)
    manifest['assembly']=inspect_stl(ROOT/'output/store_assembled.stl')
    assert manifest['assembly']['size_mm']==[300,202,67]
    manifest['existing_parking_sha256']=hashlib.sha256((ROOT.parent/'output/parking_6.stl').read_bytes()).hexdigest()
    assert manifest['existing_parking_sha256']=='5e319326afcdd566b73407cf144cc973a3f63244bcbbe5a1aa454baf637d855d'
    manifest['scope']='Mesh topology, dimensions and orientation checked. No slicer, print or physical fit verification.'
    (ROOT/'output/validation.json').write_text(json.dumps(manifest,indent=2)+'\n')
    from verify_assembly import verify
    verify()
    print('Validation passed. Assembly: 300 x 202 x 67 mm. Parking STL unchanged.')


if __name__=='__main__':
    main()
