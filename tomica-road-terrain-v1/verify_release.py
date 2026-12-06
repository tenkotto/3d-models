"""Non-print validation, then create the delivery archive."""
from pathlib import Path
import sys, subprocess, json, hashlib, zipfile
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from build import NAMES,CMD,io
def main():
 checks={}
 for name in NAMES:
  target=ROOT/'output'/f'{name}_end_difference.stl'
  r=subprocess.run(CMD+['--backend','CGAL','--export-format','binstl','-D',f'name="{name}"','-o',str(target),str(ROOT/'check_connections.scad')],capture_output=True,text=True)
  (ROOT/'output'/f'{name}_connection.log').write_text(r.stdout+r.stderr)
  if 'Current top level object is empty.' in r.stderr:
   checks[name]={'retained_end_zone_symmetric_difference':'empty'}
  else:
   assert r.returncode==0 and 'ERROR:' not in r.stderr,r.stderr
   v,f,c=io.mesh_read(target,'difference');t=v[f]
   volume=abs(float(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6))
   # Imported/exported STL coordinates use float32; Boolean re-tessellation
   # leaves thin numerical residues even when the retained CAD zone is unchanged.
   assert volume<.0001,(name,volume)
   checks[name]={'retained_end_zone_difference_volume_mm3':volume,'note':'Float32/Boolean numerical residue; tolerance 0.0001 mm3.'}
  r=subprocess.run(['/Applications/BambuStudio.app/Contents/MacOS/BambuStudio','--info',str(ROOT/'parts'/f'{name}.3mf')],capture_output=True,text=True)
  (ROOT/'output'/f'{name}_bambu_info.log').write_text(r.stdout+r.stderr)
  assert r.returncode==0 and 'manifold = yes' in r.stdout+r.stderr,r.stdout+r.stderr
  checks[name]['bambu_geometry_import']='manifold=yes; not sliced'
 for p in (ROOT/'reference').glob('*.stl'):
  assert p.read_bytes()==(ROOT.parent/'tomica-road-kit-v5'/p.name).read_bytes()
 for p in ROOT.rglob('*.3mf'):
  with zipfile.ZipFile(p) as z:assert z.testzip() is None
 (ROOT/'output'/'release_checks.json').write_text(json.dumps(checks,indent=2))
 files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.zip' and p.name!='manifest.json')
 manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
 (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2))
 target=ROOT/'tomica-road-terrain-v1.zip'
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  for p in files+[ROOT/'manifest.json']:z.write(p,Path(ROOT.name)/p.relative_to(ROOT))
 with zipfile.ZipFile(target) as z:assert z.testzip() is None
 print(checks);print(target)
if __name__=='__main__':main()
