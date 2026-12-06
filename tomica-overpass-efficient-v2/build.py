"""Export the overpass, sample its actual wheel-track mesh, and render assemblies."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,subprocess,json,struct,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import kit_support as io
import render_mesh
from mesh_check import inspect_stl
render_mesh.ROOT=ROOT
CMD=['/usr/bin/arch','-x86_64','/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD']
RAMPS=['ramp_1','ramp_2','ramp_3','ramp_4','ramp_5_abutment']
NAMES=RAMPS+['bridge_deck'];OPTIONAL=['fit_male','fit_female']
def height(s):
 t=np.clip((np.asarray(s)-24)/752,0,1)
 return 2.4+78*t*t*(3-2*t)
def write_stl(path,mesh):
 v,f,c=mesh;data=bytearray(b'TOMICA OVERPASS v1'.ljust(80,b'\0'));data.extend(struct.pack('<I',len(f)))
 for q in v[f]:
  n=np.cross(q[1]-q[0],q[2]-q[0]);length=np.linalg.norm(n);assert length>1e-12
  n/=length
  data.extend(struct.pack('<12fH',*n,*q.flatten(),0))
 path.write_bytes(data)
def clean(path):
 v,f,c=io.mesh_read(path,'raw');rounded=np.round(v,4);shift=float(np.linalg.norm(rounded-v,axis=1).max());assert shift<.00009
 unique,inv=np.unique(rounded,axis=0,return_inverse=True);faces=inv[f]
 good=np.array([len(set(row))==3 for row in faces]);removed=int((~good).sum());faces=faces[good]
 short_collapses=0
 for _ in range(3):
  q=unique[faces];area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2
  bad=np.flatnonzero(area<1e-9)
  if not len(bad):break
  mapping=np.arange(len(unique))
  for idx in bad:
   face=faces[idx];pairs=[(face[0],face[1]),(face[1],face[2]),(face[2],face[0])]
   a,b=min(pairs,key=lambda ab:np.linalg.norm(unique[ab[0]]-unique[ab[1]]))
   assert np.linalg.norm(unique[a]-unique[b])<.00025,(path,unique[face])
   mapping[max(a,b)]=min(a,b);short_collapses+=1
  faces=mapping[faces];good=np.array([len(set(row))==3 for row in faces]);removed+=int((~good).sum());faces=faces[good]
 groups={}
 for face in faces:
  key=tuple(sorted(face));order=[key.index(i) for i in face]
  sign=1 if sum(order[i]>order[j] for i in range(3) for j in range(i+1,3))%2==0 else -1
  groups.setdefault(key,{1:[],-1:[]})[sign].append(face)
 out=[];pairs=0
 for g in groups.values():
  k=min(len(g[1]),len(g[-1]));pairs+=k;out.extend(g[1][k:]+g[-1][k:])
 f=np.array(out);m=(unique,f,np.tile((130,138,140),(len(f),1)));write_stl(path,m)
 return {'grid_mm':.0001,'maximum_grid_shift_mm':shift,'short_edges_collapsed':short_collapses,'short_edge_limit_mm':.00025,'collapsed_faces_removed':removed,'opposite_pairs_removed':pairs}
def transform(m,angle=0,shift=(0,0,0)):
 v,f,c=m;a=np.radians(angle);r=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
 return v@r.T+np.array(shift),f,c
def export(name):
 folder='optional' if name in OPTIONAL else 'parts';target=ROOT/folder/f'{name}.stl'
 r=subprocess.run(CMD+['--backend','CGAL','--hardwarnings','--export-format','binstl','-D',f'part="{name}"','-o',str(target),str(ROOT/'model.scad')],capture_output=True,text=True)
 (ROOT/'output'/f'{name}_export.log').write_text(r.stdout+r.stderr)
 assert r.returncode==0 and not any(t in r.stderr for t in ['ERROR','WARNING','assertion']),r.stderr
 cleanup=clean(target);check=inspect_stl(target);m=io.mesh_read(target,name);v,f,c=m;p=v[f].mean(1);c[:]=(153,158,155)
 if name in RAMPS:
  z=height(RAMPS.index(name)*160+p[:,0]-15.5)
 elif name=='bridge_deck':z=np.full(len(p),6.)
 else:z=np.full(len(p),100.)
 road=(p[:,1]>3.01)&(p[:,1]<108.99)&(p[:,2]>=z-.005)
 c[road]=(68,78,81);c[road&(p[:,2]>z+.05)]=(239,237,219)
 tri=v[f];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
 assert np.isfinite(v).all() and area.min()>1e-9 and check['connected_shells']==1,(name,check)
 assert np.allclose(v.min(0),0,atol=.0001) and np.all(np.ptp(v,axis=0)[:2]<=210)
 check.update(quantity=2 if name in RAMPS else 1,contact_area_mm2=float(area[np.all(abs(tri[:,:,2])<1e-6,axis=1)].sum()),min_triangle_area_mm2=float(area.min()),cleanup=cleanup,fits_220_bed_with_5mm_margin=True)
 io.write_3mf(ROOT/folder/f'{name}.3mf',[(name,m)],plain=True)
 r=subprocess.run(['/Applications/BambuStudio.app/Contents/MacOS/BambuStudio','--info',str(ROOT/folder/f'{name}.3mf')],capture_output=True,text=True)
 (ROOT/'output'/f'{name}_bambu_info.log').write_text(r.stdout+r.stderr)
 assert r.returncode==0 and 'manifold = yes' in r.stdout+r.stderr,r.stdout+r.stderr
 print(name,check['size_mm'],'closed / single shell / Z=0',flush=True)
 return name,m,check
def assembly(meshes,lower=True):
 out=[]
 for i,name in enumerate(RAMPS):
  out.append((f'west_{i+1}_{name}',transform(meshes[name],shift=(i*160-15.5,0,0))))
  out.append((f'east_{i+1}_{name}',transform(meshes[name],180,(1760-i*160+15.5,112,0))))
 out.append(('bridge_deck',transform(meshes['bridge_deck'],shift=(784.5,0,74.4))))
 if lower:
  old=io.mesh_read(ROOT/'reference'/'straight.stl','source');v,f,c=old;c[:]=(68,78,81);c[v[f].mean(1)[:,2]>2.45]=(239,237,219)
  for k in [-1,0,1]:out.append((f'existing_lower_road_{k+2}',transform(old,90,(936,-39.5+k*160,0))))
 return out
def profile(meshes,y,xs):
 tri=np.concatenate([m[0][m[1]] for m in meshes]);a,b,c=tri[:,0],tri[:,1],tri[:,2]
 den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
 use=(abs(den)>1e-10)&(tri[:,:,1].min(1)<=y)&(tri[:,:,1].max(1)>=y)
 a,b,c,den=a[use],b[use],c[use],den[use];out=[]
 for x in xs:
  u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den
  v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den;w=1-u-v
  inside=(u>=-1e-7)&(v>=-1e-7)&(w>=-1e-7)
  out.append(float((u*a[:,2]+v*b[:,2]+w*c[:,2])[inside].max()) if inside.any() else np.nan)
 return np.array(out)
def wheel_audit(meshes):
 # One ascending side plus bridge is enough; the descent is its 180-degree copy.
 old=io.mesh_read(ROOT/'reference'/'straight.stl','source')
 ms=[transform(old,shift=(-175.5,0,0))]+[transform(meshes[n],shift=(i*160-15.5,0,0)) for i,n in enumerate(RAMPS)]+[transform(meshes['bridge_deck'],shift=(784.5,0,74.4))]
 xs=np.arange(-70,951,.2);results={}
 for label,ys in [('lane_1',[20.75,44.75]),('lane_2',[67.25,91.25])]:
  tracks=[profile(ms,y,xs) for y in ys];ground=np.fmax.reduce(tracks);missing=~np.isfinite(ground)
  assert missing.sum()<50,(label,missing.sum())
  # Only short connector gaps may be interpolated for the conservative upper
  # body-clearance envelope. Require support within 0.6 mm on either side.
  for idx in np.flatnonzero(missing):
   left=np.flatnonzero(np.isfinite(ground[:idx]));right=np.flatnonzero(np.isfinite(ground[idx+1:]))+idx+1
   assert len(left) and len(right) and xs[right[0]]-xs[left[-1]]<=1.2,(label,xs[idx])
  ground=np.interp(xs,xs[~missing],ground[~missing])
  centers=np.full_like(xs,-np.inf)
  for off in range(-25,26):centers=np.maximum(centers,np.interp(xs+off*.2,xs,ground)+np.sqrt(max(0,25-(off*.2)**2)))
  worst=100;where=0
  for rear in np.arange(-40,881,1):
   rz=np.interp(rear,xs,centers);lo=rear+35;hi=rear+40
   for _ in range(24):
    front=(lo+hi)/2;fz=np.interp(front,xs,centers)
    if (front-rear)**2+(fz-rz)**2>1600:hi=front
    else:lo=front
   slope=(fz-rz)/(front-rear);co=1/np.sqrt(1+slope*slope);points=np.linspace(rear-15*co,front+15*co,101)
   clearance=rz+slope*(points-rear)-3/co-np.interp(points,xs,ground)
   if clearance.min()<worst:worst=float(clearance.min());where=float(rear)
  assert worst>.5,(label,worst)
  results[label]={'minimum_sampled_body_clearance_mm':worst,'rear_axle_x_mm':where,'interpolated_gap_samples':int(missing.sum()),'max_sampled_grade_percent':float(abs(np.diff(ground)/.2).max()*100)}
 results['assumed_vehicle']={'body_mm':[70,35],'wheelbase_mm':40,'wheel_radius_mm':5,'track_mm':24,'body_clearance_mm':2,'overhang_mm':15}
 results['limits']='0.2 mm mesh profiles, 1 mm poses, ideal rigid car. Short connector voids interpolated as an upper surface only; physical tire contact/strength not validated. Descent geometry is symmetric.'
 return results
def main():
 for d in ['parts','optional','output']:(ROOT/d).mkdir(exist_ok=True)
 with ThreadPoolExecutor(max_workers=3) as ex:rows=list(ex.map(export,NAMES+OPTIONAL))
 meshes={n:m for n,m,c in rows};checks={n:c for n,m,c in rows}
 assembled=assembly(meshes);io.write_3mf(ROOT/'output'/'overpass_ASSEMBLY_VIEW_ONLY.3mf',assembled)
 render_mesh.render([m for n,m in assembled],'overview.png','JAPANESE-INSPIRED ROAD OVERPASS','Five 160 mm ramp sections per side / One removable bridge deck / Existing road below','Actual meshes | ~1.79 m overall | 72 mm nominal lower-road clearance | Not physically tested',yaw=-9,elevation=23)
 close=[(n,m) for n,m in assembled if '_5_' in n or n=='bridge_deck' or n.startswith('existing_lower')]
 io.write_3mf(ROOT/'output'/'bridge_detail_VIEW_ONLY.3mf',close)
 render_mesh.render([m for n,m in close],'bridge_detail.png','REMOVABLE DECK / FOUR BEARING PADS','Abutments are integral with the two highest ramp blocks','Actual mesh | Lower road reused | Deck lifts vertically off locating pegs',yaw=32,elevation=26)
 exploded=[(n,transform(m,shift=(0,0,55)) if n=='bridge_deck' else m) for n,m in close]
 render_mesh.render([m for n,m in exploded],'assembly_exploded.png','ASSEMBLY / LOWER THE DECK LAST','Place lower roads, align both approaches, then seat the deck on all four pads','Four integrated pegs | 0.3 mm nominal pocket clearance per side | Test fit first',yaw=32,elevation=28)
 report={'parts':checks,'assembled_bounds_mm':np.ptp(np.vstack([m[0] for n,m in assembled]),axis=0).tolist(),'upper_route_bounds_mm':np.ptp(np.vstack([m[0] for n,m in assembly(meshes,False)]),axis=0).tolist(),'wheel_audit':wheel_audit(meshes),'underpass':{'clear_continuous_corridor_mm':129,'support_opening_mm':136,'lower_road_width_mm':112,'clear_height_above_asphalt_mm':72,'clear_height_above_raised_markings_mm':71.6,'assumed_lower_vehicle_mm':[70,35,55]},'support':{'bearing_pads':4,'nominal_each_pad_mm':[12,12],'peg_mm':[4,6,2],'pocket_mm':[4.6,6.6,2.3]},'source_sha256':hashlib.sha256((ROOT/'reference'/'straight.stl').read_bytes()).hexdigest()}
 (ROOT/'output'/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report['wheel_audit'],indent=2),flush=True)
 args=[sys.executable,str(ROOT/'tools'/'check_scale.py'),'--scale','64','--dimension','road_width=112','--dimension','underpass_clear_height=72','--dimension','support_span=136','--dimension','clear_corridor=129','--dimension','nominal_deck_length=160','--dimension','approach_length=800','--dimension','parapet_height=16','--bed','220x220','--json']
 for n in NAMES:args+=['--part',n+'='+'x'.join(str(v) for v in checks[n]['size_mm'])]
 (ROOT/'output'/'scale_audit.json').write_text(subprocess.run(args,capture_output=True,text=True,check=True).stdout)
if __name__=='__main__':main()
