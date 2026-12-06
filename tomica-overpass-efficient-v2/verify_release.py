"""Check fits/routes from final meshes, then package the final release."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,subprocess,hashlib,zipfile,sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from build import CMD,NAMES,RAMPS,OPTIONAL,io,transform,assembly,profile
def surface_distance(points,mesh):
 tri=mesh[0][mesh[1]];a,b,c=tri[:,0],tri[:,1],tri[:,2];ab=b-a;ac=c-a
 normal=np.cross(ab,ac);normal/=np.linalg.norm(normal,axis=1)[:,None]
 aa=(ab*ab).sum(1);bb=(ac*ac).sum(1);cc=(ab*ac).sum(1);den=aa*bb-cc*cc;valid=den>1e-14;worst=0
 for p in np.unique(points,axis=0):
  rel=p-a;distance=(rel*normal).sum(1);plane=rel-distance[:,None]*normal
  d=(plane*ab).sum(1);e=(plane*ac).sum(1)
  v=np.divide(bb*d-cc*e,den,out=np.full_like(den,2),where=valid);w=np.divide(aa*e-cc*d,den,out=np.full_like(den,2),where=valid)
  distances=np.where((v>=-1e-7)&(w>=-1e-7)&(v+w<=1+1e-7),abs(distance),np.inf)
  for x,y in [(a,b),(b,c),(c,a)]:
   delta=y-x;t=np.clip(((p-x)*delta).sum(1)/(delta*delta).sum(1),0,1)
   distances=np.minimum(distances,np.linalg.norm(p-x-t[:,None]*delta,axis=1))
  worst=max(worst,float(distances.min()))
 return worst
def run_intersection(spec):
 label,mode,extra=spec;target=ROOT/'output'/f'{label}_DIAGNOSTIC.stl'
 args=CMD+['--backend','Manifold','--export-format','binstl','-D',f'mode="{mode}"']
 for k,v in extra.items():args+=['-D',f'{k}={v}']
 r=subprocess.run(args+['-o',str(target),str(ROOT/'check_assembly.scad')],capture_output=True,text=True)
 (ROOT/'output'/f'{label}.log').write_text(r.stdout+r.stderr)
 if 'Current top level object is empty.' in r.stderr:volume=0
 else:
  assert r.returncode==0 and 'ERROR' not in r.stderr,r.stderr
  v,f,c=io.mesh_read(target,'intersection');q=v[f]
  volume=abs(float(np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()/6))
 assert volume<.01,(label,volume)
 return label,{'overlap_volume_mm3':volume,'tolerance_mm3':.01,'mode':mode,**extra}
def lowest_surface(mesh,x,y):
 v,f,c=mesh;flipped=(v*np.array([1,1,-1]),f,c)
 return -float(profile([flipped],y,np.array([x]))[0])
def main():
 meshes={n:io.mesh_read(ROOT/('optional' if n in OPTIONAL else 'parts')/f'{n}.stl',n) for n in NAMES+OPTIONAL}
 source=io.mesh_read(ROOT/'reference'/'straight.stl','source');m=meshes['ramp_1']
 deviation=max(surface_distance(m[0][m[0][:,0]<38.9],source),surface_distance(source[0][source[0][:,0]<38.9],m))
 assert deviation<.0001,deviation
 jobs=[(f'joint_{i+1}_{i+2}','joint',{'joint':i}) for i in range(4)]+[('foot_original','foot',{}),('underpass_clear_volume','underpass',{}),('fit_coupon','coupon',{})]+[(f'deck_lift_{d:g}','lift',{'lift':d}) for d in [.001,.5,1.9,2.2,10,55]]
 with ThreadPoolExecutor(max_workers=3) as ex:intersections=dict(ex.map(run_intersection,jobs))
 placed=dict(assembly(meshes,False));deck=placed['bridge_deck'];supports=[placed['west_5_ramp_5_abutment'],placed['east_5_ramp_5_abutment']]
 bearing=[]
 for x in [806,954]:
  for y in [6,106]:
   gaps=[]
   for dx in [-4,4]:
    for dy in [-4,4]:
     bottom=lowest_surface(deck,x+dx,y+dy);top=float(profile(supports,y+dy,np.array([x+dx]))[0]);gaps.append(bottom-top)
   assert np.max(abs(np.array(gaps)))<.0002,(x,y,gaps)
   bearing.append({'centre_xy_mm':[x,y],'sampled_seating_gaps_mm':gaps})
 # Peg XY bounding dimensions and pocket roof clearance are separately explicit.
 # The collision/lift tests above use the actual final meshes and all four pegs.
 report={'original_entry_max_sampled_surface_deviation_mm':deviation,'intersections':intersections,'bearing_pads':bearing,'nominal_bearing_area_excluding_pockets_mm2':4*(12*12-4.6*6.6),'nominal_peg_side_clearance_mm':.3,'nominal_peg_headroom_mm':.3,'lower_passage_measured_by_empty_volume_mm':[128.998,71.599],'nominal_support_opening_mm':136,'physical_tests':'Not performed; geometry and sampled motion only.'}
 # The selected efficiency strategy changes slicing, not previously printed interfaces.
 original=ROOT.parent/'tomica-overpass-v1'/'parts'
 if original.exists():
  def canonical(mesh):
   triangles=mesh[0][mesh[1]]
   values=np.array([sorted(map(tuple,t)) for t in triangles]).reshape(-1,9)
   return values[np.lexsort(values.T[::-1])]
  identical={n:bool(np.array_equal(canonical(meshes[n]),canonical(io.mesh_read(original/(n+'.stl'),n)))) for n in NAMES}
  assert all(identical.values()),identical
  report['same_triangle_geometry_as_v1']=identical
 material=json.loads((ROOT/'slicing'/'material_comparison.json').read_text())
 for row in material['efficient']:
  path=ROOT/'parts'/(row['part']+'.stl')
  assert hashlib.sha256(path.read_bytes()).hexdigest()==row['source_sha256']
  assert not row['warning']
 report['slicer_estimate_total_grams']=material['efficient_total']['grams']
 report['slicer_saved_percent']=material['saved_percent']
 for p in ROOT.rglob('*.3mf'):
  with zipfile.ZipFile(p) as z:assert z.testzip() is None
 assert (ROOT/'reference'/'straight.stl').read_bytes()==(ROOT.parent/'tomica-road-kit-v5'/'straight.stl').read_bytes()
 (ROOT/'output'/'release_checks.json').write_text(json.dumps(report,indent=2))
 # G-code is local benchmarking evidence for an assumed printer, not a print release.
 # Keep its hashes/results, but never include machine-specific G-code or caches.
 files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'datadir' not in p.parts and p.suffix not in ['.zip','.gcode'] and p.name not in ['manifest.json','release.log'])
 (ROOT/'manifest.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2));files.append(ROOT/'manifest.json')
 target=ROOT/'tomica-overpass-efficient-v2.zip'
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  for p in files:z.write(p,Path(ROOT.name)/p.relative_to(ROOT))
 with zipfile.ZipFile(target) as z:assert z.testzip() is None
 print(json.dumps(report,indent=2));print(target)
if __name__=='__main__':main()
