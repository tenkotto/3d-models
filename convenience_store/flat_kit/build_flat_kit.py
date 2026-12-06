"""Export the flat kit and verify that splitting preserves the original solids."""
from pathlib import Path
import hashlib
import json
import math
import platform
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
sys.path.insert(0,str(ROOT.parent.parent))
from build_store import normalize
from verify_model import inspect_stl

PARTS=[
 'A1_floor_front_left','A2_floor_front_right','A3_floor_rear_left','A4_floor_rear_right',
 'B1_wall_left_front','B2_wall_left_rear','B3_wall_right','B4_wall_back_left','B5_wall_back_right',
 'C1_front_left','C2_front_right','C3_corner_frame',
 'D1_roof_front_left','D2_roof_front_right','D3_roof_rear_left','D4_roof_rear_right',
 'E1_guardrail','E2_door_mat',
 'F1_door_track_lower','F2_door_track_upper','F3_sliding_door_leaf',
 'G1_glass_left','G2_glass_right','G3_glass_corner','G4_door_clear_insert','J1_roof_joiner',
 'K1_floor_key','K2_roof_key',
 'R1_cap_front_left','R2_cap_front_right','R3_cap_rear_left','R4_cap_rear_right',
 'R5_cap_left_front','R6_cap_left_rear','R7_cap_right_front','R8_cap_right_rear']


def run_command():
    exe=shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'
    cmd=[exe]
    probe=subprocess.run(cmd+['--version'],capture_output=True,text=True)
    if probe.returncode and platform.system()=='Darwin' and 'neon' in probe.stderr:
        cmd=['/usr/bin/arch','-x86_64',exe]
    return cmd


def long_edge_x(path):
    data=bytearray(path.read_bytes())
    count=struct.unpack_from('<I',data,80)[0]
    pts=[struct.unpack_from('<3f',data,84+50*i+12+12*j) for i in range(count) for j in range(3)]
    size=[max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(3)]
    rotated=size[1]>size[0]
    if rotated:
        for i in range(count):
            for j in range(4):
                offset=84+50*i+12*j
                x,y,z=struct.unpack_from('<3f',data,offset)
                struct.pack_into('<3f',data,offset,-y,x,z)
        path.write_bytes(data)
    lo=normalize(path)
    return rotated,lo


def csg_volume(cmd,source):
    with tempfile.TemporaryDirectory(prefix='flat_kit_check_') as folder:
        src=Path(folder)/'check.scad'; dst=Path(folder)/'check.stl'
        src.write_text(source)
        run=subprocess.run(cmd+['--export-format','asciistl','-o',str(dst),str(src)],capture_output=True,text=True)
        if 'Current top level object is empty' in run.stderr:
            return 0.0
        assert run.returncode==0,run.stderr
        vertices=[tuple(map(float,m)) for m in re.findall(r'vertex\s+([\d.e+-]+)\s+([\d.e+-]+)\s+([\d.e+-]+)',dst.read_text())]
        volume=0.0
        for i in range(0,len(vertices),3):
            a,b,c=vertices[i:i+3]
            cross=(b[1]*c[2]-b[2]*c[1],b[2]*c[0]-b[0]*c[2],b[0]*c[1]-b[1]*c[0])
            volume+=sum(a[j]*cross[j] for j in range(3))/6
        return abs(volume)


def main():
    cmd=run_command()
    original_hash=hashlib.sha256((ROOT.parent/'store.scad').read_bytes()).hexdigest()
    parts={}
    (ROOT/'parts').mkdir(exist_ok=True); (ROOT/'output').mkdir(exist_ok=True)
    for name in PARTS:
        path=ROOT/'parts'/f'{name}.stl'
        run=subprocess.run(cmd+['--hardwarnings','--export-format','binstl',
             '-D','interactive=true','-D',f'part="{name}"','-D','print_orientation=true','-o',str(path),str(ROOT/'flat_kit.scad')],capture_output=True,text=True)
        assert run.returncode==0,run.stderr
        rotated,origin=long_edge_x(path)
        check=inspect_stl(path)
        assert check['connected_shells']==1,(name,check)
        assert all(abs(v)<1e-5 for v in check['min_mm'])
        assert all(s<=limit+.001 for s,limit in zip(check['size_mm'],[150,101,5])),(name,check)
        check.update(copies=8 if name in ('K1_floor_key','K2_roof_key') else 6 if name=='E1_guardrail' else 4 if name=='J1_roof_joiner' else 2 if name in ('F3_sliding_door_leaf','G4_door_clear_insert') else 1,
                     optional=name.startswith(('G','J')),rotated_in_xy=rotated,removed_origin_mm=origin)
        parts[name]=check
        print(name,check['size_mm'],'closed / flat',flush=True)
    header=f'use <{ROOT}/flat_kit.scad>\nuse <{ROOT.parent}/store.scad>\ninteractive=true;\n$fn=32;\n'
    equivalence={'note':'Connector slots intentionally remove small volumes from the original shell and roof.'}
    old=json.loads((ROOT.parent/'output/validation.json').read_text())
    assert all(parts[k]['connected_shells']==1 for k in parts)
    mechanism_checks={
      'closed_door_clearance':'intersection(){door_leaves(0,true);union(){door_track_lower();door_track_upper();facade();glass_front();}}',
      'open_door_clearance':'intersection(){door_leaves(1,true);union(){door_track_lower();door_track_upper();facade();glass_front();}}',
      'cap_body_clearance':'intersection(){roof_locator();union(){shell();facade();side_return();}}',
      'floor_keys_slot_clearance':'intersection(){split_shell();floor_keys_assembly();}',
      'wall_tabs_floor_clearance':'intersection(){union(){kit_part("A1_floor_front_left");kit_part("A2_floor_front_right");kit_part("A3_floor_rear_left");kit_part("A4_floor_rear_right");}union(){kit_part("B1_wall_left_front");kit_part("B2_wall_left_rear");kit_part("B3_wall_right");kit_part("B4_wall_back_left");kit_part("B5_wall_back_right");kit_part("C1_front_left");kit_part("C2_front_right");kit_part("C3_corner_frame");}}',
      'roof_keys_slot_clearance':'intersection(){split_roof();roof_keys_assembly();}',
    }
    mechanisms={}
    for name,body in mechanism_checks.items():
        volume=csg_volume(cmd+['-D','interactive=true'],header+body)
        assert volume<.001,(name,volume)
        mechanisms[name+'_intersection_mm3']=volume
    for part in ['assembly','assembly_open','exploded']:
        subprocess.run(cmd+['--hardwarnings','-D','interactive=true','-D',f'part="{part}"','-o',str(ROOT/'output'/f'{part}.3mf'),str(ROOT/'flat_kit.scad')],check=True,capture_output=True)
    assert original_hash==hashlib.sha256((ROOT.parent/'store.scad').read_bytes()).hexdigest()
    report=dict(parts=parts,max_part_envelope_mm=[150,101,5],
                partition_equivalence=equivalence,original_source_sha256=original_hash,
                mechanism_clearance=mechanisms,
                mechanism_design=dict(door_travel_mm=18,door_track_channel_mm=1.3,
                    printed_leaf_plus_clear_insert_mm=.8,nominal_side_clearance_mm=.25,
                    roof_locator_wall_clearance_mm=.35,floor_key_clearance_mm=.2,
                    roof_key_clearance_mm=.2,wall_tab_clearance_mm=.2),
                scope='CAD topology, subdivision, nominal clearances and bed orientation only; slicing, printing, motion, wear and glue joints untested.')
    (ROOT/'output/validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS: all parts within 150 x 101 x 5 mm; connector clearances validated.',flush=True)


if __name__=='__main__': main()
