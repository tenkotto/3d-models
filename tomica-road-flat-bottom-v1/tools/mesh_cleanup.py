"""Float32 export cleanup with tightly bounded numerical changes."""
import numpy as np,struct
import kit_support as io
def clean(path):
 v,f,c=io.mesh_read(path,'raw');rounded=np.round(v,4)
 shift=float(np.linalg.norm(rounded-v,axis=1).max());assert shift<.00009
 unique,inv=np.unique(rounded,axis=0,return_inverse=True);faces=inv[f]
 good=np.array([len(set(row))==3 for row in faces]);removed=int((~good).sum());faces=faces[good]
 collapses=0;max_plane_error=0;max_edge=0;edge_splits=0
 for _ in range(500):
  q=unique[faces];area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2
  bad=np.flatnonzero(area<1e-9)
  if not len(bad):break
  idx=int(bad[0]);face=faces[idx]
  edge=max([(face[0],face[1]),(face[1],face[2]),(face[2],face[0])],key=lambda ab:np.linalg.norm(unique[ab[0]]-unique[ab[1]]))
  a,b=edge;middle=next(v for v in face if v not in edge)
  delta=unique[b]-unique[a];t=float((unique[middle]-unique[a])@delta/(delta@delta))
  error=float(np.linalg.norm(unique[middle]-(unique[a]+t*delta)))
  neighbours=np.flatnonzero(np.any(faces==a,axis=1)&np.any(faces==b,axis=1))
  neighbours=neighbours[neighbours!=idx]
  if len(neighbours)==1 and -.00001<=t<=1.00001 and error<.00009:
   ni=int(neighbours[0]);other=faces[ni]
   added=[]
   for j in range(3):
    start,end,third=other[j],other[(j+1)%3],other[(j+2)%3]
    if {start,end}=={a,b}:
     for tri in [[start,middle,third],[middle,end,third]]:
      if len(set(tri))==3:added.append(tri)
     break
   faces=np.delete(faces,[idx,ni],axis=0)
   if added:faces=np.vstack((faces,np.array(added)))
   edge_splits+=1;max_plane_error=max(max_plane_error,error);removed+=1
   continue
  face=faces[bad[0]];pairs=[(a,b) for a in face for b in face if a!=b]
  pairs.sort(key=lambda ab:np.linalg.norm(unique[ab[0]]-unique[ab[1]]))
  accepted=False
  for a,b in pairs:
   incident=np.any(faces==a,axis=1);old=unique[faces[incident]]
   normals=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]);lens=np.linalg.norm(normals,axis=1);valid=lens>1e-9
   errors=abs(normals[valid]@(unique[b]-unique[a]))/lens[valid]
   error=float(errors.max()) if len(errors) else 0
   # Collinear vertices may be far apart but lie on exactly the same boundary.
   # Only remove one if every incident nondegenerate face keeps its plane and
   # orientation; no arbitrary edge-length-based simplification is allowed.
   if error>.00009:continue
   remap=faces[incident].copy();remap[remap==a]=b;new=unique[remap]
   newnorm=np.cross(new[:,1]-new[:,0],new[:,2]-new[:,0]);newlen=np.linalg.norm(newnorm,axis=1)
   if np.any((normals*newnorm).sum(1)<-1e-9):continue
   # Any newly collinear neighbour is handled by the next iteration, with
   # the same plane/orientation checks and final closed-manifold validation.
   faces[faces==a]=b;collapses+=1;max_plane_error=max(max_plane_error,error)
   max_edge=max(max_edge,float(np.linalg.norm(unique[a]-unique[b])));accepted=True;break
  assert accepted,(path,unique[face])
  good=np.array([len(set(row))==3 for row in faces]);removed+=int((~good).sum());faces=faces[good]
 groups={}
 for face in faces:
  key=tuple(sorted(face));order=[key.index(i) for i in face]
  sign=1 if sum(order[i]>order[j] for i in range(3) for j in range(i+1,3))%2==0 else -1
  groups.setdefault(key,{1:[],-1:[]})[sign].append(face)
 out=[];pairs=0
 for g in groups.values():
  k=min(len(g[1]),len(g[-1]));pairs+=k;out.extend(g[1][k:]+g[-1][k:])
 faces=np.array(out);data=bytearray(b'TOMICA FLAT BOTTOM'.ljust(80,b'\0'));data.extend(struct.pack('<I',len(faces)))
 for q in unique[faces]:
  n=np.cross(q[1]-q[0],q[2]-q[0]);length=np.linalg.norm(n);assert length>1e-12;n/=length
  data.extend(struct.pack('<12fH',*n,*q.flatten(),0))
 path.write_bytes(data)
 return dict(grid_mm=.0001,maximum_grid_shift_mm=shift,collinear_triangle_edge_splits=edge_splits,plane_preserving_edge_collapses=collapses,maximum_incident_plane_error_mm=max_plane_error,maximum_collinear_edge_length_mm=max_edge,collapsed_faces_removed=removed,opposite_pairs_removed=pairs)
