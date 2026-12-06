"""Build and validate the lift-off road tile. Requires OpenSCAD, NumPy and Pillow."""
from pathlib import Path
import sys, subprocess, json, hashlib, zipfile
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import kit_support as io
import render_mesh
from mesh_check import inspect_stl
render_mesh.ROOT=ROOT
CMD=['/usr/bin/arch','-x86_64','/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD']
def export(name,folder):
 path=ROOT/folder/(name+'.stl')
 r=subprocess.run(CMD+['--backend','CGAL','--hardwarnings','--export-format','binstl','-D',f'part="{name}"','-o',str(path),str(ROOT/'model.scad')],capture_output=True,text=True)
 (ROOT/'output'/(name+'_export.log')).write_text(r.stdout+r.stderr)
 assert r.returncode==0,r.stderr
 return path
def paint(mesh,name):
 v,f,c=mesh;p=v[f].mean(1);c[:]=(77,83,88)
 if name=='fit_coupon':return v,f,np.tile((154,166,170),(len(f),1))
 if name=='road_plate_reuse':c[:]=(133,144,153)
 else:
  soil=(p[:,0]>67)&(p[:,0]<93)&(p[:,1]<62)&(p[:,2]<5.35)
  c[soil]=(155,113,77)
  pipe=(abs(p[:,0]-80)<1.81)&(p[:,1]>=8)&(p[:,1]<=52)&(p[:,2]>2.03)&(p[:,2]<3.81)
  c[pipe]=(39,140,199)
  def surface(x):
   t=np.minimum(np.minimum(x,160-x),64)/64
   return .4+6*t*t*(3-2*t)
  c[p[:,2]>surface(p[:,0])+.02]=(239,237,220)
 return v,f,c
def mesh_profile(meshes,y,xs):
 """Highest exported triangle surface along a longitudinal wheel track."""
 tris=np.concatenate([m[0][m[1]] for m in meshes]);a,b,c=tris[:,0],tris[:,1],tris[:,2]
 den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
 use=(abs(den)>1e-10)&(tris[:,:,1].min(1)<=y)&(tris[:,:,1].max(1)>=y)
 a,b,c,den=a[use],b[use],c[use],den[use];out=[]
 for x in xs:
  wa=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den
  wb=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den
  wc=1-wa-wb;mask=(wa>=-1e-8)&(wb>=-1e-8)&(wc>=-1e-8)
  out.append(max(0,float(np.max((wa*a[:,2]+wb*b[:,2]+wc*c[:,2])[mask]))) if mask.any() else 0)
 return np.array(out)
def wheel_audit(base,seated):
 xs=np.arange(-75,235.001,.1)
 # Closed lane wheel tracks and the unobstructed opposing lane.
 results={}
 for label,ys,meshes in [('covered_lane',[18,42],[base,seated]),('open_opposing_lane',[72,96],[base])]:
  ground=np.maximum.reduce([mesh_profile(meshes,y,xs) for y in ys])
  # Rolling wheel radius 5: upper envelope of all surface contact candidates.
  centers=np.zeros_like(xs)
  for offset in range(-50,51):
   height=np.sqrt(max(0,25-(offset*.1)**2))
   shifted=np.interp(xs+offset*.1,xs,ground,left=0,right=0)
   centers=np.maximum(centers,shifted+height)
  worst=100;position=None
  for rear_x in np.arange(-50,181,.5):
   rear_z=np.interp(rear_x,xs,centers);lo=rear_x+35;hi=rear_x+40
   for _ in range(25):
    front_x=(lo+hi)/2;front_z=np.interp(front_x,xs,centers)
    if (front_x-rear_x)**2+(front_z-rear_z)**2>40**2:hi=front_x
    else:lo=front_x
   slope=(front_z-rear_z)/(front_x-rear_x);cos=1/np.sqrt(1+slope*slope)
   points=np.linspace(rear_x-15*cos,front_x+15*cos,101)
   underside=rear_z+slope*(points-rear_x)-3*np.sqrt(1+slope*slope)
   clearance=underside-np.interp(points,xs,ground)
   if clearance.min()<worst:worst=float(clearance.min());position=float(rear_x)
  results[label]={'minimum_sampled_body_clearance_mm':worst,'rear_axle_x_at_min_mm':position}
  assert worst>.15,(label,results[label])
 results['assumed_vehicle']={'length_mm':70,'width_mm':35,'wheelbase_mm':40,'wheel_radius_mm':5,'flat_ground_body_clearance_mm':2,'front_rear_overhang_mm':15,'track_mm':24,'tire_width_mm':3}
 results['method']='Exported triangle profiles at tire tracks, 0.1 mm surface sampling, rolling-circle envelope, 0.5 mm pose sampling. Simplified rigid vehicle; not a measured Tomica.'
 return results
def main():
 for d in ['parts','optional','plates','output']:(ROOT/d).mkdir(exist_ok=True)
 paths={'road_base':export('road_base','parts'),'fit_coupon':export('fit_coupon','optional'),'road_plate_reuse':ROOT/'parts'/'road_plate_reuse.stl'}
 sizes={'road_base':[160,112,6.7],'fit_coupon':[32,62,6.4],'road_plate_reuse':[47.625,23.8125,1]}
 checks={};meshes={}
 for name,path in paths.items():
  check=inspect_stl(path);mesh=paint(io.mesh_read(path,name),name);v,f,c=mesh
  t=v[f];areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
  assert np.isfinite(v).all() and areas.min()>1e-9,(name,areas.min())
  assert check['connected_shells']==1 and np.allclose(check['min_mm'],0,atol=1e-5)
  assert np.allclose(check['size_mm'],sizes[name],atol=1e-4),(name,check)
  contact=float(areas[np.all(abs(t[:,:,2])<1e-5,axis=1)].sum());assert contact>50
  check['contact_mm2']=contact;check['min_triangle_area_mm2']=float(areas.min());checks[name]=check;meshes[name]=mesh
  print(name,check['size_mm'],'closed / single shell / Z0',flush=True)
 base=meshes['road_base'];plate=meshes['road_plate_reuse']
 seated=io.moved(plate,(68.09375,6.1875,5.4),quarter=True)
 # The original plate is reused without modification. 0.3 mm clearance per side.
 assert np.allclose(seated[0].min(0),[68.09375,6.1875,5.4],atol=1e-4)
 assert np.allclose(seated[0].max(0),[91.90625,53.8125,6.4],atol=1e-4)
 # Four retained support areas are outside both grip scoops and the central cutout.
 supports=[[69.3,16],[90.7,16],[69.3,44],[90.7,44]]
 for x,y in supports:
  z=mesh_profile([base],y,np.array([x]))[0];assert abs(z-5.4)<1e-4,(x,y,z)
 wheels=wheel_audit(base,seated);print('Wheel-envelope check:',wheels,flush=True)
 # Actual-mesh intersection at sampled lift heights; epsilon removes seating contact.
 motion=[]
 for lift in [.001,.25,.5,1,4,12]:
  target=ROOT/'output'/'clearance_intersection.stl'
  r=subprocess.run(CMD+['--backend','CGAL','--export-format','binstl','-D',f'lift={lift}','-o',str(target),str(ROOT/'tools'/'verify_clearance.scad')],capture_output=True,text=True)
  log=r.stdout+r.stderr
  assert 'Current top level object is empty' in log,(lift,log)
  motion.append({'lift_mm':lift,'intersection':'EMPTY'})
 (ROOT/'output'/'motion_checks.json').write_text(json.dumps(motion,indent=2)+'\n')
 groups={'00_fit_trial':[('fit_coupon',io.moved(meshes['fit_coupon'],(5,5,0))),('road_plate_reuse',io.moved(plate,(45,5,0)))],
         '01_road_base':[('road_base',io.moved(base,(10,10,0)))],
         '02_plate_only_if_needed':[('road_plate_reuse',io.moved(plate,(5,5,0)))]}
 imports={}
 for name,objects in groups.items():
  for _,(v,f,c) in objects:assert np.all(v.min(0)[:2]>=5) and np.all(v.max(0)[:2]<=175) and abs(v.min(0)[2])<1e-5
  path=ROOT/'plates'/(name+'.3mf');io.write_3mf(path,objects,plain=True)
  r=subprocess.run(['/Applications/BambuStudio.app/Contents/MacOS/BambuStudio','--info',str(path)],capture_output=True,text=True)
  log=r.stdout+r.stderr;(ROOT/'output'/(name+'_import.log')).write_text(log)
  assert r.returncode==0 and log.count('manifold = yes')==len(objects)
  imports[name]={'manifold_objects':len(objects),'toolpaths_generated':False}
 closed=[('road_base',base),('plate_seated',seated)]
 opened=[('road_base',base),('plate_removed',io.moved(plate,(63,-38,0)))]
 for name,scene in [('closed',closed),('open',opened)]:
  io.write_3mf(ROOT/'output'/(name+'_VIEW_ONLY.3mf'),scene)
  render_mesh.render([m for _,m in scene],name+'_preview.png','LIFT-OFF ROAD PLATE / '+name.upper(),
   'Japanese 5 x 10 steel plate reference / Fixed blue water pipe / Nominal 1:64',
   'Actual print meshes / Colours indicate paint / Standalone floor-use module / Physical tests pending',yaw=12,elevation=56)
 render_mesh.render([io.moved(meshes['fit_coupon'],(0,0,0)),io.moved(plate,(42,0,0))],
  'fit_detail.png','REUSABLE PLATE / DROP-IN SEAT','0.3 mm clearance per side / Four checked support locations / 14 mm grip scoops',
  'Do not glue the plate / No magnets or pins / Print the fit coupon before the full road',yaw=10,elevation=55)
 report={'revision':'lift-off-road-v1','parts':checks,'scale':64,'plate_side_clearance_mm':.3,'seat_height_mm':5.4,'deck_height_mm':6.4,
  'plate_support_points_xy_mm':supports,'maximum_open_span_travel_mm':19,'pipe_od_mm':2.8125,'coupler_to_plate_underside_gap_mm':1.6,
  'trench_floor_depth_from_road_mm':4.4,'grip_scoop_diameter_mm':14,'minimum_opposing_lane_clear_width_mm':106-61.1125,
  'ramp_run_mm':64,'ramp_rise_mm':6,'end_lip_mm':.4,'max_analytic_grade_percent':14.0625,
  'wheel_envelope':wheels,'plates':imports,'bed_assumed_mm':[180,180],'motion':motion,
  'existing_v5_connectors':'NOT PROVIDED; standalone floor section','physical_print_fit_strength_play':'NOT TESTED',
  'release_verdict':'READY FOR TEST PRINT, not physically verified',
  'plate_sha256':hashlib.sha256(paths['road_plate_reuse'].read_bytes()).hexdigest(),
  'source_sha256':hashlib.sha256((ROOT/'model.scad').read_bytes()).hexdigest()}
 (ROOT/'output'/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Build and geometry validation complete.',flush=True)
if __name__=='__main__':main()
