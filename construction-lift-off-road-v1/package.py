"""Audit and package authored files; excludes caches and generated ZIPs."""
from pathlib import Path
import sys, subprocess, json, hashlib, zipfile
ROOT=Path(__file__).resolve().parent
report=json.loads((ROOT/'output'/'validation.json').read_text())
assert report['source_sha256']==hashlib.sha256((ROOT/'model.scad').read_bytes()).hexdigest()
assert hashlib.sha256((ROOT/'parts'/'road_plate_reuse.stl').read_bytes()).hexdigest()=='c273ded45cf6c345637e88fd56a2db51f9fed366e5ef55ea90fc3ddc2df03a90'
args=['--scale','64','--dimension','plate_length=47.625','--dimension','plate_width=23.8125','--dimension','pipe_od=2.8125',
 '--reference','plate_length=3.047:3.049','--reference','plate_width=1.523:1.525','--reference','pipe_od=0.179:0.181',
 '--part','road_base=160x112x6.7','--part','plate=47.625x23.8125x1','--part','fit_coupon=32x62x6.4','--bed','180x180','--json']
r=subprocess.run([sys.executable,str(ROOT/'tools'/'check_scale.py')]+args,capture_output=True,text=True)
assert r.returncode==0,r.stderr
scale=json.loads(r.stdout);assert scale['overall']=='plausible'
(ROOT/'output'/'scale_audit.json').write_text(r.stdout)
files=[p for p in ROOT.rglob('*') if p.is_file() and p.suffix in ['.py','.scad','.md','.json','.stl','.3mf','.png','.log'] and p.name!='manifest.json']
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
(ROOT/'output'/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');files.append(ROOT/'output'/'manifest.json')
archive=ROOT/'output'/'construction-lift-off-road-v1_print_kit.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(files):z.write(p,str(Path(ROOT.name)/p.relative_to(ROOT)))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(files)
 assert sum(n.endswith('.stl') for n in z.namelist())==3
 assert sum('/plates/' in n and n.endswith('.3mf') for n in z.namelist())==3
 for name,digest in manifest.items():assert hashlib.sha256(z.read(str(Path(ROOT.name)/name))).hexdigest()==digest
print('ZIP verified:',archive,'/',len(files),'files /',archive.stat().st_size,'bytes')
