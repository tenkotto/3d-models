"""Verify slicer geometry import, audit final archive manifest, then package JP v2."""
from pathlib import Path
import sys, json, hashlib, subprocess, zipfile, re
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import build
from mesh_check import inspect_stl
report=json.loads((ROOT/'output'/'validation.json').read_text())
assert report['source_sha256']==hashlib.sha256((ROOT/'kit.scad').read_bytes()).hexdigest(),'Rebuild after editing SCAD'
for folder,expected in [('parts',build.BOM),('optional',build.OPTIONAL)]:
 assert {p.stem for p in (ROOT/folder).glob('*.stl')}==set(expected)
 for name in expected:
  c=inspect_stl(ROOT/folder/(name+'.stl'))
  assert c['connected_shells']==1 and c['min_mm']==[0,0,0]
  assert c['size_mm']==report['parts'][name]['size_mm']
exe='/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'
imports={}
for path in sorted((ROOT/'plates').glob('*.3mf')):
 result=subprocess.run([exe,'--info',str(path)],capture_output=True,text=True)
 log=result.stdout+result.stderr
 (ROOT/'output'/(path.stem+'_import.log')).write_text(log)
 assert result.returncode==0,log
 expected=len(report['plates'][path.stem]['objects'])
 assert len(re.findall(r'manifold = yes',log))==expected,(path,log)
 assert not re.search(r'manifold = no',log)
 imports[path.name]={'import_exit_code':0,'manifold_objects':expected,'sliced':False}
 print(path.name,expected,'manifold objects imported',flush=True)
(ROOT/'output'/'import_validation.json').write_text(json.dumps({'application':'Bambu Studio --info','scope':'geometry import only; not toolpaths','plates':imports},indent=2)+'\n')
# Only authored files and generated artifacts. Reference photos / downloaded HTML excluded.
files=[ROOT/p for p in ['README.md','REFERENCES.md','kit.scad','labels.scad','build.py']]
for folder in ['parts','optional','plates','tools']:
 files += [p for p in (ROOT/folder).iterdir() if p.is_file() and p.suffix in ['.stl','.3mf','.py']]
files += [p for p in (ROOT/'output').iterdir() if p.suffix in ['.png','.svg','.json','.3mf','.log'] and p.name!='manifest.json']
assert len(set(files))==len(files)
manifest={str(p.relative_to(ROOT)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(files)}
(ROOT/'output'/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
files.append(ROOT/'output'/'manifest.json')
archive=ROOT/'output'/'construction-zone-kit-jp-v2_print_kit.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(files):z.write(p,str(Path(ROOT.name)/p.relative_to(ROOT)))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert set(z.namelist())=={str(Path(ROOT.name)/p.relative_to(ROOT)) for p in files}
 for rel,info in manifest.items():assert hashlib.sha256(z.read(str(Path(ROOT.name)/rel))).hexdigest()==info['sha256']
 assert sum(n.endswith('.stl') for n in z.namelist())==len(build.BOM)+len(build.OPTIONAL)
 assert sum('/plates/' in n and n.endswith('.3mf') for n in z.namelist())==6
print('ZIP verified:',archive,archive.stat().st_size,'bytes;',len(files),'files',flush=True)
