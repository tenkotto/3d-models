"""Audit source-preserved ends, actual mesh routes and assembled seams; package."""
from pathlib import Path
import sys,json,subprocess,zipfile,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from build import CMD,NAMES,io,transform,generate_path,route_samples
def maximum_surface_distance(points,mesh):
 tri=mesh[0][mesh[1]];a=tri[:,0];b=tri[:,1];c=tri[:,2];ab=b-a;ac=c-a
 norm=np.cross(ab,ac);norm/=np.linalg.norm(norm,axis=1)[:,None]
 d00=(ab*ab).sum(1);d01=(ab*ac).sum(1);d11=(ac*ac).sum(1);den=d00*d11-d01*d01
 good=den>1e-15;worst=0
 for p in np.unique(points,axis=0):
  ap=p-a;dist=(ap*norm).sum(1);proj=ap-dist[:,None]*norm
  d20=(proj*ab).sum(1);d21=(proj*ac).sum(1)
  v=np.divide(d11*d20-d01*d21,den,out=np.full_like(den,2),where=good)
  w=np.divide(d00*d21-d01*d20,den,out=np.full_like(den,2),where=good)
  inside=(v>=-1e-7)&(w>=-1e-7)&(v+w<=1+1e-7)
  distances=np.where(inside,abs(dist),np.inf)
  for x,y in [(a,b),(b,c),(c,a)]:
   d=y-x;u=np.clip(((p-x)*d).sum(1)/(d*d).sum(1),0,1)
   distances=np.minimum(distances,np.linalg.norm(p-x-u[:,None]*d,axis=1))
  worst=max(worst,float(distances.min()))
 return worst
def height_at(meshes,xy):
 tri=np.concatenate([m[0][m[1]] for m in meshes]);a,b,c=tri[:,0],tri[:,1],tri[:,2]
 den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);use=abs(den)>1e-10
 a,b,c,den=a[use],b[use],c[use],den[use];out=[]
 for x,y in xy:
  u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den
  v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den;w=1-u-v
  inside=(u>=-1e-7)&(v>=-1e-7)&(w>=-1e-7)
  out.append(float((u*a[:,2]+v*b[:,2]+w*c[:,2])[inside].max()) if inside.any() else np.nan)
 return np.array(out)
def main():
 s,p,h=generate_path();end=p[-1];source=io.mesh_read(ROOT/'reference'/'straight.stl','source')
 meshes={name:io.mesh_read(ROOT/'output'/f'{name}_assembly_coordinates.stl',name) for name in NAMES}
 results={'connector_surface_checks':{},'joint_intersections':{},'wheel_tracks':{}}
 for name,m in meshes.items():
  sign=1 if 'left' in name else -1
  first=transform(m,shift=(15.5,56,0))
  last=transform(transform(m,shift=(-end[0],-sign*end[1],0)),-sign*15,(175.5,56,0))
  checks={}
  for label,local,mask in [('first',first,lambda v:v[:,0]<38.9),('last',last,lambda v:v[:,0]>152.1)]:
   deviation=max(maximum_surface_distance(local[0][mask(local[0])],source),maximum_surface_distance(source[0][mask(source[0])],local))
   assert deviation<.0001,(name,label,deviation)
   checks[label+'_max_sampled_surface_deviation_mm']=deviation
  results['connector_surface_checks'][name]=checks
 for mode in ['LL','LR']:
  target=ROOT/'output'/f'{mode}_intersection_diagnostic.stl'
  r=subprocess.run(CMD+['--backend','Manifold','--export-format','binstl','-D','part="none"','-D',f'mode="{mode}"','-o',str(target),str(ROOT/'check_joint.scad')],capture_output=True,text=True)
  (ROOT/'output'/f'{mode}_joint.log').write_text(r.stdout+r.stderr)
  if 'Current top level object is empty.' in r.stderr:volume=0
  else:
   assert r.returncode==0 and 'ERROR' not in r.stderr,r.stderr
   v,f,c=io.mesh_read(target,'intersection');q=v[f];volume=abs(float(np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()/6))
  assert volume<.01,(mode,volume)
  results['joint_intersections'][mode]={'overlap_volume_mm3':volume,'numerical_tolerance_mm3':.01}
  second='bend_left_15' if mode=='LL' else 'bend_right_15';signs=[1,1] if mode=='LL' else [1,-1]
  centre,ang=route_samples(signs,s,p,h);t=np.column_stack((np.cos(ang),np.sin(ang)));n=np.column_stack((-np.sin(ang),np.cos(ang)))
  exit_xy=end+np.array([[np.cos(h[-1]),-np.sin(h[-1])],[np.sin(h[-1]),np.cos(h[-1])]])@np.array([end[0],signs[1]*end[1]])
  scene=[meshes['bend_left_15'],transform(meshes[second],15,(*end,0)),transform(source,shift=(-175.5,-56,0)),transform(transform(source,shift=(-15.5,-56,0)),sum(signs)*15,(*exit_xy,0))]
  # Four wheel-centre tracks, 40 mm wheelbase / 24 mm track, each lane.
  xy=np.vstack([centre[120:-120:4]+(lane+side)*n[120:-120:4]+long*t[120:-120:4] for lane in [-23.25,23.25] for side in [-12,12] for long in [-20,20]])
  heights=height_at(scene,xy);missing=~np.isfinite(heights)
  # End sockets intentionally have assembly clearance, so a wheel centre can
  # lie above a narrow gap. Do not invent a surface: bracket actual mesh support
  # on BOTH sides along travel and report the simplified R5 rolling-wheel dip.
  directions=np.tile(t[120:-120:4],(8,1));brackets=[]
  for point,direction in zip(xy[missing],directions[missing]):
   found=None
   for distance in [.1,.2,.3,.4,.5,.6, .8,1.0]:
    sides=height_at(scene,np.array([point-distance*direction,point+distance*direction]))
    if np.isfinite(sides).all() and np.max(abs(sides-2.4))<.0001:found=distance;break
   assert found is not None,(mode,point.tolist())
   brackets.append(found)
  finite=heights[np.isfinite(heights)]
  assert np.max(abs(finite-2.4))<.0001,(mode,float(finite.min()),float(finite.max()))
  half=max(brackets,default=0)
  results['wheel_tracks'][mode]={'samples':len(heights),'min_supported_surface_z_mm':float(finite.min()),'max_supported_surface_z_mm':float(finite.max()),'samples_above_connector_clearance':int(missing.sum()),'max_two_sided_support_distance_mm':half,'max_R5_wheel_dip_bound_mm':5-float(np.sqrt(25-half*half)),'sampling_pose_step_mm':2,'note':'Actual exported surfaces including adjoining original flat tiles. Narrow clearance gaps are explicitly bracketed, not filled. Simplified rolling wheel only; no physical/dynamic validation.'}
 # Every supplied geometry archive is checked before the distribution ZIP.
 for file in ROOT.rglob('*.3mf'):
  with zipfile.ZipFile(file) as z:assert z.testzip() is None
 assert (ROOT/'reference'/'straight.stl').read_bytes()==(ROOT.parent/'tomica-road-kit-v5'/'straight.stl').read_bytes()
 (ROOT/'output'/'release_checks.json').write_text(json.dumps(results,indent=2))
 files=sorted(f for f in ROOT.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.suffix!='.zip' and f.name!='manifest.json')
 manifest={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
 (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2));files.append(ROOT/'manifest.json')
 archive=ROOT/'tomica-road-flow-v1.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
  for f in files:z.write(f,Path(ROOT.name)/f.relative_to(ROOT))
 with zipfile.ZipFile(archive) as z:assert z.testzip() is None
 print(json.dumps(results,indent=2));print(archive)
if __name__=='__main__':main()
