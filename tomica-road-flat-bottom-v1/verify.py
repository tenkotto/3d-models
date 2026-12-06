"""Verify unchanged road surfaces and open connectors against frozen originals."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,json,subprocess,hashlib,zipfile
import numpy as np
from build import ROOT,CMD,io,UNCHANGED,split_components
from mesh_check import inspect_stl
from underside_audit import audit
def top_map(mesh):
 v,f,c=mesh;t=v[f];lo=v.min(0);hi=v.max(0)
 # Avoid evaluating exactly on decimal-grid marking edges (a height step).
 xs=np.arange(lo[0]+.251731,hi[0],.5);ys=np.arange(lo[1]+.247319,hi[1],.5);out=np.full((len(ys),len(xs)),-np.inf)
 norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);normlen=np.linalg.norm(norm,axis=1)
 for q in t[norm[:,2]/normlen>.01]:
  a,b,c=q;xi=np.flatnonzero((xs>=q[:,0].min()-1e-6)&(xs<=q[:,0].max()+1e-6));yi=np.flatnonzero((ys>=q[:,1].min()-1e-6)&(ys<=q[:,1].max()+1e-6))
  if not len(xi) or not len(yi):continue
  xx,yy=np.meshgrid(xs[xi],ys[yi]);den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(den)<1e-10:continue
  u=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den;w=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;s=1-u-w
  inside=(u>=-1e-7)&(w>=-1e-7)&(s>=-1e-7);z=u*a[2]+w*b[2]+s*c[2];region=out[np.ix_(yi,xi)];region[inside]=np.maximum(region[inside],z[inside]);out[np.ix_(yi,xi)]=region
 return out
def run(item):
 group,name,mode=item;target=ROOT/'output'/f'{group}_{name}_{mode}_DIAGNOSTIC.stl'
 components=sorted(str(p.relative_to(ROOT)) for p in (ROOT/'reference_components'/group/name).glob('*.stl'))
 args=CMD+['--backend','Manifold','--export-format','binstl','-D',f'mode="{mode}"','-D',f'source_file="reference/{group}/{name}.stl"','-D',f'finished_file="parts/{group}/{name}.stl"','-D','component_files='+json.dumps(components),'-o',str(target),str(ROOT/'model.scad')]
 r=subprocess.run(args,capture_output=True,text=True);(ROOT/'output'/f'{group}_{name}_{mode}.log').write_text(r.stdout+r.stderr)
 if 'Current top level object is empty.' in r.stderr:volume=0;bounds=None
 else:
  assert r.returncode==0 and 'ERROR' not in r.stderr,r.stderr
  v,f,c=io.mesh_read(target,'check');q=v[f];volume=abs(float(np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()/6));bounds=[v.min(0).tolist(),v.max(0).tolist()]
  # Thin whole-surface residues accumulate after float32 triangulation/welding.
  # Independently constrain top heights to 0.0002 mm and check footprint volume.
  assert volume<.2,(group,name,mode,volume,bounds)
 return f'{group}/{name}/{mode}',dict(volume_mm3=volume,bounds_mm=bounds,numerical_volume_limit_mm3=.2)
def main():
 mesh=json.loads((ROOT/'output'/'mesh_validation.json').read_text());jobs=[]
 for key,row in mesh.items():
  group,name=key.split('/');p=ROOT/'parts'/group/(name+'.stl')
  check=inspect_stl(p);assert check['closed'] and check['connected_shells']==1
  v,f,c=io.mesh_read(p,name);q=v[f];norm=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);length=np.linalg.norm(norm,axis=1)
  assert np.isfinite(v).all() and length.min()/2>1e-9
  if name!='bridge_deck':
   assert row['underside']['flat_at_sampled_points'],key
   down=(norm[:,2]/length<-.01)&(q[:,:,2].max(1)>.001)
   area=float(-norm[down,2].sum()/2)
   projected=q[down,:,:2]
   edges=np.maximum.reduce([np.linalg.norm(projected[:,i]-projected[:,j],axis=1) for i,j in [(0,1),(1,2),(2,0)]]) if len(projected) else np.array([])
   width=float(np.max(-norm[down,2]/edges)) if len(edges) else 0
   # Float32/weld residues at boundaries are narrower than two 0.0001 mm cells.
   assert area<.02 and width<.0002,(key,area,width)
   row['maximum_projected_numerical_sliver_width_mm']=width
   row['elevated_downward_projected_area_mm2']=area
  if row['unchanged_copy']:assert p.read_bytes()==(ROOT/'reference'/group/(name+'.stl')).read_bytes()
  else:
   source=ROOT/'reference'/group/(name+'.stl');oldtop=top_map(io.mesh_read(source,name));newtop=top_map((v,f,c));both=np.isfinite(oldtop)&np.isfinite(newtop)
   error=float(abs(oldtop[both]-newtop[both]).max());assert error<.0002,(key,error)
   extra=np.isfinite(newtop)&~np.isfinite(oldtop);lost=np.isfinite(oldtop)&~np.isfinite(newtop)
   assert not extra.any(),(key,'extra plan area',int(extra.sum()))
   if lost.any():
    assert name=='cross_crosswalk' and np.all(oldtop[lost]>=2.38),(key,'unexpected missing top')
   row['top_surface_check']=dict(grid_mm=.5,maximum_height_difference_mm=error,removed_overhanging_marking_sample_area_mm2=float(lost.sum()*.25))
   jobs.extend((group,name,mode) for mode in ['check_added','check_removed','check_footprint'])
  r=subprocess.run(['/Applications/BambuStudio.app/Contents/MacOS/BambuStudio','--info',str(p.with_suffix('.3mf'))],capture_output=True,text=True)
  (ROOT/'output'/f'{group}_{name}_3mf_import.log').write_text(r.stdout+r.stderr)
  assert r.returncode==0 and 'manifold = yes' in r.stdout+r.stderr
  with zipfile.ZipFile(p.with_suffix('.3mf')) as z:assert z.testzip() is None
 with ThreadPoolExecutor(max_workers=3) as pool:checks=dict(pool.map(run,jobs))
 slices=json.loads((ROOT/'slicing'/'results.json').read_text())
 for key,row in slices['parts'].items():
  assert not row['warning'] and row['support'] is False
  assert row['stl_sha256']==hashlib.sha256((ROOT/'parts'/(key+'.stl')).read_bytes()).hexdigest()
 report=dict(parts=mesh,geometry_differences=checks,slicer=slices,physical_tests='Not performed; no physical fit, strength or play approval.')
 (ROOT/'output'/'validation.json').write_text(json.dumps(report,indent=2));print('Validated',len(mesh),'types;',len(checks),'geometry differences;',len(slices['parts']),'support-off slices.')
if __name__=='__main__':main()
