"""Rebuild Japanese-reference kit: OpenSCAD, NumPy, Pillow. Geometry only, no G-code."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys, os, json, struct, subprocess, zipfile, hashlib
import xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from mesh_check import inspect_stl
import render_mesh
render_mesh.ROOT=ROOT
BOM={
 'cone':(8,[6,6,11]), 'foot':(4,[10,14,4]), 'barrier':(4,[19,8,13]),
 'sign_work':(1,[10.2,25,3.4]), 'sign_closed':(1,[10.2,25,3.4]),
 'arrow_left':(1,[14.1,5.6,7.6]), 'arrow_right':(1,[14.1,5.6,7.6]),
 'signal_stop':(1,[11,33,9]), 'signal_go':(1,[11,33,9]),
 'road_plate':(1,[47.625,23.8125,1]), 'generator':(1,[8,4.6,6.7]),
 'storage_tray':(1,[160,119.2,25.2])}
OPTIONAL={'foot_tight':[10,14,4], 'foot_loose':[10,14,4], 'test_stem':[8,18,3], 'sign_blank':[10.2,25,3]}
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
def mesh_read(path,name):
 data=path.read_bytes(); n=struct.unpack_from('<I',data,80)[0]
 v=np.array([struct.unpack_from('<12fH',data,84+50*i)[3:12] for i in range(n)]).reshape(-1,3)
 f=np.arange(len(v)).reshape(-1,3); p=v[f].mean(1)
 c=np.tile((205,46,40),(n,1))
 if name.startswith('foot') or name=='test_stem': c[:]=(95,104,110)
 if name=='road_plate': c[:]=(119,130,139)
 if name=='storage_tray': c[:]=(162,185,185)
 if name=='barrier':
  c[:]=(240,155,39)
  normal_depth=.5+.284*p[:,2]-p[:,1]
  panel=(p[:,2]>=8)&(p[:,2]<=11.71)&(p[:,0]>1)&(p[:,0]<18)
  c[panel]=(246,201,48)
  c[panel&(normal_depth>.01)]=(41,46,47)
  c[panel&(normal_depth>.26)]=(250,249,230)
 if name.startswith('sign'):
  c[:]=(111,119,123)
  panel=(p[:,2]>2.98)&(p[:,1]>3.59)&(p[:,1]<24.41)&(p[:,0]>.59)&(p[:,0]<9.61)
  c[panel]=(246,220,48) if name!='sign_closed' else (248,245,235)
  c[p[:,2]>3.01]=(209,39,38)
  if name=='sign_work': c[(p[:,2]>3.01)&(p[:,1]>18.05)&(p[:,1]<23.95)&(p[:,0]>1.5)&(p[:,0]<8.7)]=(32,38,38)
 if name.startswith('arrow'): c[p[:,1]<.39]=(248,245,232)
 if name.startswith('signal'):
  c[:]=(155,161,163); c[p[:,1]>18]=(241,190,47)
  lamp=(p[:,2]>3.01)&(p[:,1]>20.6)
  c[lamp]=(34,40,43)
  active=(p[:,1]>26) if name=='signal_stop' else ((p[:,1]<26)&(p[:,1]>20.6))
  c[lamp&(p[:,2]>3.61)&active]=(238,50,48) if name=='signal_stop' else (34,196,141)
  c[(p[:,2]>3.01)&(p[:,1]>=18.49)&(p[:,1]<20.51)]=(48,40,29)
  solar=(p[:,1]>5.4)&(p[:,1]<14.1)&(p[:,2]>3)
  c[solar]=(43,69,102)
  surface=9-(p[:,1]-5.5)*5.5/8.5
  c[solar&(p[:,2]>surface+.015)]=(166,182,197)
 if name=='generator':
  c[(p[:,2]<1.1)|(p[:,2]>5.19)|(p[:,0]<.5)|(p[:,0]>7.45)]=(43,49,51)
 return v,f,c
def moved(mesh,shift=(0,0,0),upright=False,quarter=False):
 v,f,c=mesh; v=v.copy()
 if upright:v=np.column_stack((v[:,0],-v[:,2],v[:,1]))
 if quarter:
  v=np.column_stack((-v[:,1],v[:,0],v[:,2])); v-=v.min(0)
 return v+np.array(shift),f,c
def write_3mf(path,objects,plain=False):
 ET.register_namespace('',NS)
 root=ET.Element(f'{{{NS}}}model',unit='millimeter')
 resources=ET.SubElement(root,f'{{{NS}}}resources')
 colors=[(164,164,164)] if plain else sorted({tuple(int(x) for x in col) for _,(_,_,c) in objects for col in c})
 lookup={c:i for i,c in enumerate(colors)}
 mat=ET.SubElement(resources,f'{{{NS}}}basematerials',id='1')
 for col in colors:ET.SubElement(mat,f'{{{NS}}}base',name='Preview paint only',displaycolor='#'+''.join(f'{x:02X}' for x in col)+'FF')
 build=ET.SubElement(root,f'{{{NS}}}build')
 for oid,(name,(v,f,c)) in enumerate(objects,2):
  obj=ET.SubElement(resources,f'{{{NS}}}object',id=str(oid),type='model',name=name,pid='1',pindex='0')
  mesh=ET.SubElement(obj,f'{{{NS}}}mesh'); vs=ET.SubElement(mesh,f'{{{NS}}}vertices'); ts=ET.SubElement(mesh,f'{{{NS}}}triangles')
  unique,inv=np.unique(np.round(v,5),axis=0,return_inverse=True)
  for p in unique:ET.SubElement(vs,f'{{{NS}}}vertex',**{k:f'{x:.5f}' for k,x in zip(('x','y','z'),p)})
  for face,col in zip(inv[f],c):ET.SubElement(ts,f'{{{NS}}}triangle',v1=str(face[0]),v2=str(face[1]),v3=str(face[2]),pid='1',p1=str(0 if plain else lookup[tuple(col)]))
  ET.SubElement(build,f'{{{NS}}}item',objectid=str(oid))
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('3D/3dmodel.model',ET.tostring(root,encoding='utf-8',xml_declaration=True))
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  doc=ET.fromstring(z.read('3D/3dmodel.model'))
  assert doc.get('unit')=='millimeter'
  found=doc.findall(f'.//{{{NS}}}object'); assert len(found)==len(objects)
  for obj,(_, (v,f,c)) in zip(found,objects):
   read=np.array([[float(p.get(k)) for k in ('x','y','z')] for p in obj.findall(f'.//{{{NS}}}vertex')])
   assert np.allclose(read.min(0),v.min(0),atol=1e-4) and np.allclose(read.max(0),v.max(0),atol=1e-4)
def pack(names,meshes):
 out=[]; x=y=5.; row=0
 for i,name in enumerate(names):
  m=meshes[name]; d=np.ptp(m[0],axis=0)
  if x+d[0]>175:x=5.;y+=row+5;row=0
  assert y+d[1]<=175
  out.append((f'{i+1:02d}_{name}',moved(m,(x,y,0))));x+=d[0]+5;row=max(row,d[1])
 boxes=[(m[0].min(0),m[0].max(0)) for _,m in out]
 for i,(a,b) in enumerate(boxes):
  assert abs(a[2])<1e-4 and np.all(a[:2]>=4.999) and np.all(b[:2]<=175.001)
  for c,d in boxes[i+1:]:assert any(b[k]+4.99<=c[k] or d[k]+4.99<=a[k] for k in [0,1])
 return out
def main():
 for folder in ['parts','optional','plates','output']:(ROOT/folder).mkdir(exist_ok=True)
 cmd=['/usr/bin/arch','-x86_64','/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'] if sys.platform=='darwin' else ['openscad']
 def export(name):
  path=ROOT/('parts' if name in BOM else 'optional')/(name+'.stl')
  backend=['--backend','CGAL'] if name=='storage_tray' else []
  r=subprocess.run(cmd+backend+['--hardwarnings','--export-format','binstl','-D',f'part="{name}"','-o',str(path),str(ROOT/'kit.scad')],capture_output=True,text=True)
  (ROOT/'output'/f'{name}_export.log').write_text(r.stdout+r.stderr)
  assert r.returncode==0,(name,r.stderr)
  check=inspect_stl(path); m=mesh_read(path,name);v,f,c=m
  tri=v[f]; areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
  assert np.isfinite(v).all() and areas.min()>1e-9,(name,float(areas.min()))
  assert check['connected_shells']==1,(name,check)
  assert np.allclose(check['min_mm'],[0,0,0],atol=1e-4),(name,check)
  dims=BOM[name][1] if name in BOM else OPTIONAL[name]
  assert np.allclose(check['size_mm'],dims,atol=1e-4),(name,check)
  contact=float(areas[np.all(abs(tri[:,:,2])<1e-5,axis=1)].sum());assert contact>1
  check.update(bed_contact_area_mm2=contact,min_triangle_area_mm2=float(areas.min()),quantity=BOM[name][0] if name in BOM else 0)
  print(name,check['size_mm'],'closed / single shell / Z0',flush=True)
  return name,check,m
 results=list(ThreadPoolExecutor(max_workers=2).map(export,list(BOM)+list(OPTIONAL)))
 checks={n:c for n,c,m in results};meshes={n:m for n,c,m in results}
 # All panel geometry entering the foot must stay inside the socket.
 for n in ['sign_work','sign_closed','sign_blank','signal_stop','signal_go']:
  v=meshes[n][0]; center=5.1 if n.startswith('sign_') else 5.5
  entering=v[v[:,1]<=3.00001]
  assert np.all(abs(entering[:,0]-center)<=2.0001) and np.all(entering[:,2]<=3.0001),(n,'socket interference')
 groups={
  '00_fit_trial':['foot_tight','foot','foot_loose','test_stem','cone','sign_work'],
  '01_cones_feet':['cone']*8+['foot']*4,
  '02_signs_signals':['sign_work','sign_closed','signal_stop','signal_go'],
  '03_barriers_support_required':['barrier']*4,
  '04_equipment':['arrow_left','arrow_right','road_plate','generator'],
  '05_storage_optional':['storage_tray']}
 plates={}
 for name,items in groups.items():
  objects=pack(items,meshes);write_3mf(ROOT/'plates'/(name+'.3mf'),objects,plain=True)
  v=np.vstack([m[0] for _,m in objects]);plates[name]={'objects':items,'bounds_mm':[v.min(0).tolist(),v.max(0).tolist()],'bed_mm':[180,180],'object_gap_mm':5}
 assert {n:sum(g.count(n) for k,g in groups.items() if not k.startswith('00')) for n in BOM}=={n:q for n,(q,d) in BOM.items()}
 scene=[]
 def add(n,xyz=(0,0,0),up=False):scene.append((n,moved(meshes[n],xyz,up)))
 def panel(n,cx,cy):
  add('foot',(cx-5,cy-7,0));add(n,(cx-(5.1 if n.startswith('sign_') else 5.5),cy+1.5,1),True)
 for i in range(8):add('cone',(5+11*i,0,0))
 for i in range(4):add('barrier',(3+25*i,23,0))
 panel('sign_work',9,58);panel('sign_closed',30,58)
 panel('signal_stop',57,58);panel('signal_go',78,58)
 add('arrow_left',(102,32,0));add('arrow_right',(124,32,0))
 add('road_plate',(98,0,0));add('generator',(118,46,0))
 write_3mf(ROOT/'output'/'assembly_VIEW_ONLY.3mf',scene)
 render_mesh.render([m for _,m in scene],'kit_preview.png','JAPAN CONSTRUCTION ZONE / JP v2',
  'Real Japanese product references | Nominal 1:64 | 24 props + optional organiser',
  'Actual exported meshes / Paint colours are illustrative / Not a certified toy',yaw=8,elevation=29)
 detail=[]
 for n,cx,cy in [('sign_work',8,0),('sign_closed',27,0),('signal_stop',49,0),('signal_go',69,0)]:
  detail.append(moved(meshes['foot'],(cx-5,cy-7,0)));detail.append(moved(meshes[n],(cx-(5.1 if n.startswith('sign_') else 5.5),cy+1.5,1),True))
 detail+=[moved(meshes['barrier'],(0,-28,0)),moved(meshes['arrow_right'],(29,-28,0)),moved(meshes['generator'],(56,-28,0))]
 render_mesh.render(detail,'japanese_detail.png','JAPANESE ROADWORK DETAILS',
  'SL-style signs / Two-lamp temporary signals / A-frame barrier / Low arrow board',
  'Raised Japanese text may need decals or a fine nozzle / See print notes',yaw=5,elevation=38)
 # Disassembled storage check with non-overlapping bounding boxes.
 stored=[]
 def stash(n,x,y,quarter=False):
  m=moved(meshes[n],(x,y,2.4),quarter=quarter);a=m[0].min(0);b=m[0].max(0)
  assert any(a[0]>=cx+.49 and b[0]<=cx+77-.49 and a[1]>=cy+.49 and b[1]<=cy+27.3-.49 for cx in [2,81] for cy in [2,31.3,60.6,89.9]),(n,a,b)
  assert b[2]<24.7
  for _,old in stored:
   c=old[0].min(0);d=old[0].max(0)
   assert any(b[k]<=c[k] or d[k]<=a[k] for k in range(3)),(n,'storage overlap')
  stored.append((n,m))
 stash('road_plate',3,3)
 for i in range(8):stash('cone',83+8*i,5)
 for i in range(4):stash('barrier',3+20*(i%3),33+10*(i//3))
 for i in range(4):stash('foot',83+15*i,33)
 stash('sign_work',3,61.5);stash('sign_closed',17,61.5)
 stash('arrow_left',35,65);stash('arrow_right',54,65);stash('generator',35,76)
 stash('signal_stop',83,63,True);stash('signal_go',120,63,True)
 assert {n:sum(k==n for k,m in stored) for n in BOM if n!='storage_tray'}=={n:q for n,(q,d) in BOM.items() if n!='storage_tray'}
 storage=[('storage_tray',meshes['storage_tray'])]+stored
 write_3mf(ROOT/'output'/'storage_VIEW_ONLY.3mf',storage)
 render_mesh.render([m for _,m in storage],'storage_preview.png','STORAGE / 24 LOOSE PARTS',
  '160 x 119.2 x 25.2 mm | MEIHO compartment-case inspired | Not a scale scenery object',
  'Bounding-box placement verified / Fixed partitions / No lid / Existing tray may be reused',yaw=0,elevation=88)
 layout=[]
 for i,(group,items) in enumerate(groups.items()):
  layout.extend(moved(m,((i%3)*185,(i//3)*185,0)) for _,m in pack(items,meshes))
 render_mesh.render(layout,'print_layout.png','PRINT ORIENTATIONS / SIX PLATES',
  '00 fit trial / 01 cones + feet / 02 signs / 03 barriers / 04 equipment / 05 organiser',
  '180 x 180 mm bed assumed / 5 mm clearance / Barrier supports must be added in slicer',yaw=0,elevation=88)
 report={'revision':'jp-v2','scale':64,'parts':checks,'plates':plates,
  'total_main_pieces':sum(q for q,d in BOM.values()),'storage_bounding_boxes':'PASS',
  'physical_validation':'NOT DONE','slicing_toolpaths':'NOT DONE','toy_safety_certification':'NONE',
  'assembly_socket_mm':[4.4,3.4],'stem_mm':[4,3],'insertion_mm':3,'panel_insertion_envelope':'PASS','sign_shoulder_clearance_mm':0.1,
  'support_review':{'barrier':'REQUIRED: horizontal rails and apron; removal strength untested','other_parts':'review small bridges and glyphs in slicer'},
  'source_sha256':hashlib.sha256((ROOT/'kit.scad').read_bytes()).hexdigest()}
 (ROOT/'output'/'validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
 print(f'COMPLETE: {len(BOM)+len(OPTIONAL)} STL variants, {len(groups)} geometry-only plates, {sum(q for q,d in BOM.values())} main pieces',flush=True)
if __name__=='__main__':main()
