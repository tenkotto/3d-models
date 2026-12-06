"""Export three terrain roads and audit the actual meshes. No slicing or G-code."""
from pathlib import Path
import sys, subprocess, json, hashlib, zipfile, math, struct
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import kit_support as io
import render_mesh
from mesh_check import inspect_stl
render_mesh.ROOT=ROOT
CMD=['/usr/bin/arch','-x86_64','/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD']
NAMES=['gentle_hill','rolling_road','hill_curve']
def height(name,p):
 if name=='hill_curve':
  t=np.degrees(np.arctan2(p[:,1]-15.5,136-p[:,0]));q=np.clip((t-18)/54,0,1)
  return 2.4+1.5*np.sin(np.pi*q)**2
 q=np.clip((p[:,0]-36)/119,0,1)
 return 2.4+(1.5 if name=='rolling_road' else 4)*np.sin((2 if name=='rolling_road' else 1)*np.pi*q)**2
def export(name):
 path=ROOT/'parts'/f'{name}.stl'
 r=subprocess.run(CMD+['--backend','CGAL','--hardwarnings','--export-format','binstl','-D',f'part="{name}"','-o',str(path),str(ROOT/'model.scad')],capture_output=True,text=True)
 (ROOT/'output'/f'{name}_export.log').write_text(r.stdout+r.stderr)
 assert r.returncode==0 and not any(s in r.stderr for s in ['ERROR:','Assertion','WARNING:']),r.stderr
 # CGAL can emit coincident, oppositely wound zero-thickness face pairs.
 # Cancel ONLY exact-coordinate opposite pairs; never close holes or move vertices.
 data=path.read_bytes();n=struct.unpack_from('<I',data,80)[0];groups={}
 for i in range(n):
  record=data[84+50*i:134+50*i];q=struct.unpack('<12fH',record)
  vv=[tuple(q[3+j*3:6+j*3]) for j in range(3)];key=tuple(sorted(vv))
  ids=[key.index(v) for v in vv];sign=1 if sum(ids[a]>ids[b] for a in range(3) for b in range(a+1,3))%2==0 else -1
  groups.setdefault(key,{1:[],-1:[]})[sign].append(record)
 out=[];removed=0
 for group in groups.values():
  k=min(len(group[1]),len(group[-1]));removed+=2*k
  out+=group[1][k:]+group[-1][k:]
 if removed:path.write_bytes(data[:80]+struct.pack('<I',len(out))+b''.join(out))
 (ROOT/'output'/f'{name}_mesh_cleanup.json').write_text(json.dumps({'exact_opposite_face_pairs_cancelled':removed//2,'vertices_moved':0}))
 return path
def profile(mesh,xy):
 tri=mesh[0][mesh[1]];a,b,c=tri[:,0],tri[:,1],tri[:,2]
 den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
 mask=abs(den)>1e-9;a,b,c,den=a[mask],b[mask],c[mask],den[mask];out=[]
 for x,y in xy:
  wa=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den
  wb=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den
  wc=1-wa-wb;m=(wa>=-1e-7)&(wb>=-1e-7)&(wc>=-1e-7)
  out.append(float(np.max((wa*a[:,2]+wb*b[:,2]+wc*c[:,2])[m])) if m.any() else np.nan)
 return np.array(out)
def wheel_check(mesh):
 # A simplified 70 x 35 mm rigid car, WB40, R5, track24, clearance2.
 xs=np.arange(-75,267,.1);inside=(xs>=15.5)&(xs<=175.5);ground=np.full_like(xs,2.4)
 ground[inside]=np.maximum.reduce([profile(mesh,np.column_stack((xs[inside],np.full(inside.sum(),y)))) for y in [20.75,44.75,67.25,91.25]])
 assert np.isfinite(ground[(xs>=31)&(xs<=160)]).all()
 # At the inherited end sockets the adjoining original tile supplies the deck.
 ground[~np.isfinite(ground)]=2.4
 centers=np.zeros_like(xs)
 for off in range(-50,51):centers=np.maximum(centers,np.interp(xs+off*.1,xs,ground)+np.sqrt(max(0,25-(off*.1)**2)))
 worst=100
 for rear in np.arange(-40,211,.5):
  rz=np.interp(rear,xs,centers);lo=rear+35;hi=rear+40
  for _ in range(24):
   front=(lo+hi)/2;fz=np.interp(front,xs,centers)
   if (front-rear)**2+(fz-rz)**2>1600:hi=front
   else:lo=front
  slope=(fz-rz)/(front-rear);co=1/np.sqrt(1+slope*slope)
  p=np.linspace(rear-15*co,front+15*co,101)
  clearance=rz+slope*(p-rear)-3/co-np.interp(p,xs,ground)
  worst=min(worst,float(clearance.min()))
 return {'minimum_sampled_clearance_mm':worst,'max_sampled_grade_percent':float(abs(np.diff(ground)/.1).max()*100),'passes_simplified_test':worst>0}
def main():
 for d in ['parts','plates','output']:(ROOT/d).mkdir(exist_ok=True)
 with ThreadPoolExecutor(max_workers=3) as ex:paths=list(ex.map(export,NAMES))
 checks={};meshes={}
 for name,path in zip(NAMES,paths):
  check=inspect_stl(path);v,f,c=io.mesh_read(path,name);tri=v[f];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
  assert np.isfinite(v).all() and area.min()>1e-9 and check['connected_shells']==1
  assert abs(v[:,2].min())<1e-6
  p=tri.mean(1);c[:]=(70,80,84);c[p[:,2]>height(name,p)+.05]=(240,237,218)
  m=(v,f,c);meshes[name]=m
  check['min_triangle_area_mm2']=float(area.min());check['contact_area_mm2']=float(area[np.all(abs(tri[:,:,2])<1e-6,axis=1)].sum())
  check['fits_220_bed_with_5mm_margin']=bool(np.all(np.ptp(v,axis=0)[:2]<=210))
  check['fits_180_bed_with_5mm_margin']=bool(np.all(np.ptp(v,axis=0)[:2]<=170))
  if name!='hill_curve':check['vehicle']=wheel_check(m)
  else:
   results={}
   for r in [44.75,56.75,103.25]:
    a=np.linspace(1,89,1761);rad=np.radians(a);xy=np.column_stack((136-r*np.cos(rad),15.5+r*np.sin(rad)))
    z=profile(m,xy);assert np.isfinite(z[(a>=15)&(a<=75)]).all()
    z[~np.isfinite(z)]=2.4  # sockets are filled by the adjoining original tile
    grade=float(abs(np.diff(z)/(r*np.radians(.05))).max()*100)
    assert grade<12,(r,grade)
    results[str(r)]={'max_sampled_grade_percent':grade}
   check['arc_profiles']=results
   check['inner_lane_outer_corner_radius_70x35_mm']=math.hypot(56.75+17.5,35)
   check['inner_lane_outer_boundary_radius_mm']=78.5
   check['vehicle_status']='REVIEW: large car inner-lane sweep crosses centre marking; full 3D rigid-car clearance not validated.'
  checks[name]=check
  io.write_3mf(ROOT/'parts'/f'{name}.3mf',[(name,m)],plain=True)
  io.write_3mf(ROOT/'plates'/f'{name}_220bed.3mf',[(name,io.moved(m,(5,5,0)))],plain=True)
  render_mesh.render([m],f'{name}.png',name.replace('_',' ').upper(),'Actual exported mesh / Original v5 end connections',f"Size: {' x '.join(str(x) for x in check['size_mm'])} mm | Preview colors only | Not physically tested",yaw=-16,elevation=12)
  print(name,check,flush=True)
 io.write_3mf(ROOT/'output'/'comparison_view_only.3mf',[(n,io.moved(meshes[n],(0,i*160,0))) for i,n in enumerate(NAMES)])
 render_mesh.render([io.moved(meshes[n],(0,i*160,0)) for i,n in enumerate(NAMES)],'comparison.png','TERRAIN ROAD VARIATIONS','Front: gentle hill / Middle: rolling road / Back: hill curve','Actual meshes, no vertical exaggeration | White = suggested paint | 1:64 scenery',yaw=-18,elevation=28)
 # Source copies are hashed, never changed by the build.
 checks['reference_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'reference').glob('*.stl')}
 (ROOT/'output'/'validation.json').write_text(json.dumps(checks,indent=2))
 args=[sys.executable,str(ROOT/'tools'/'check_scale.py'),'--scale','64','--dimension','pitch=160','--dimension','width=112','--dimension','clear_lane=43.5','--dimension','hill_rise=4','--dimension','curve_radius=80','--bed','220x220','--json']
 for n in NAMES:args+=['--part',n+'='+'x'.join(str(x) for x in checks[n]['size_mm'])]
 result=subprocess.run(args,capture_output=True,text=True,check=True)
 (ROOT/'output'/'scale_audit.json').write_text(result.stdout)
if __name__=='__main__':main()
