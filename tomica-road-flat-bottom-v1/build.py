"""Create a standalone flat-bottom derivative; never overwrite original kits."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,json,subprocess,shutil,hashlib,struct
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import kit_support as io
from mesh_cleanup import clean
from mesh_check import inspect_stl
from underside_audit import audit
CMD=['/usr/bin/arch','-x86_64','/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD']
GROUPS={'v5':'tomica-road-kit-v5','flow':'tomica-road-flow-v1/parts','terrain':'tomica-road-terrain-v1/parts','overpass':'tomica-overpass-efficient-v2/parts'}
UNCHANGED={'ramp_2','ramp_3','ramp_4','ramp_5_abutment','bridge_deck'}
def split_components(source,group,name):
 m=io.mesh_read(source,name);v,f,c=m
 unique,inv=np.unique(np.round(v,5),axis=0,return_inverse=True);faces=inv[f]
 parent=list(range(len(unique)))
 def find(a):
  while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
  return a
 for face in faces:
  for b in face[1:]:parent[find(int(b))]=find(int(face[0]))
 groups={}
 for i,face in enumerate(faces):groups.setdefault(find(int(face[0])),[]).append(i)
 if len(groups)==1:return []
 folder=ROOT/'reference_components'/group/name;folder.mkdir(parents=True,exist_ok=True);paths=[]
 for i,indices in enumerate(groups.values()):
  data=bytearray(b'Original connected shell'.ljust(80,b'\0'));data.extend(struct.pack('<I',len(indices)))
  for tri in v[f[indices]]:
   n=np.cross(tri[1]-tri[0],tri[2]-tri[0]);n/=np.linalg.norm(n)
   data.extend(struct.pack('<12fH',*n,*tri.flatten(),0))
  p=folder/f'{i:02d}.stl';p.write_bytes(data);paths.append(str(p.relative_to(ROOT)))
 return paths
def export(item):
 group,name=item;source=ROOT/'reference'/group/(name+'.stl');target=ROOT/'parts'/group/(name+'.stl')
 same=group=='overpass' and name in UNCHANGED
 if same:shutil.copyfile(source,target);cleanup=None
 else:
  components=split_components(source,group,name)
  clip=name in ['cross_crosswalk','curve','hill_curve']
  args=CMD+['--backend','Manifold','--hardwarnings','--export-format','binstl','-D',f'source_file="reference/{group}/{name}.stl"','-D','component_files='+json.dumps(components),'-D','clip_top='+str(clip).lower(),'-o',str(target),str(ROOT/'model.scad')]
  r=subprocess.run(args,capture_output=True,text=True);(ROOT/'output'/f'{group}_{name}_export.log').write_text(r.stdout+r.stderr)
  assert r.returncode==0 and 'ERROR' not in r.stderr and 'WARNING' not in r.stderr,r.stderr
  cleanup=clean(target)
 m=io.mesh_read(target,name);check=inspect_stl(target);old=io.mesh_read(source,name)
 assert check['connected_shells']==1,(name,check)
 assert np.allclose(m[0].min(0),old[0].min(0),atol=.0002) and np.allclose(m[0].max(0),old[0].max(0),atol=.0002)
 assert m[0][:,2].min()==0 and np.all(np.ptp(m[0],axis=0)[:2]<=210)
 io.write_3mf(target.with_suffix('.3mf'),[(name,m)],plain=True)
 auditrow,bottom=audit(target)
 check.update(unchanged_copy=same,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),cleanup=cleanup,underside=auditrow)
 print(group,name,'recess heights',auditrow['lowest_surface_above_bed_mm'],flush=True)
 return f'{group}/{name}',check
def main():
 jobs=[]
 for group,folder in GROUPS.items():
  (ROOT/'reference'/group).mkdir(parents=True,exist_ok=True);(ROOT/'parts'/group).mkdir(parents=True,exist_ok=True)
  # Copies are frozen build inputs; a delivered archive rebuilds without sibling kits.
  if not list((ROOT/'reference'/group).glob('*.stl')):
   for source in (ROOT.parent/folder).glob('*.stl'):shutil.copyfile(source,ROOT/'reference'/group/source.name)
  jobs.extend((group,p.stem) for p in sorted((ROOT/'reference'/group).glob('*.stl')))
 with ThreadPoolExecutor(max_workers=3) as pool:report=dict(pool.map(export,jobs))
 (ROOT/'output'/'mesh_validation.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
