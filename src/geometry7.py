import bpy as b
sc=b.context.scene
D=b.context.evaluated_depsgraph_get()
K=1.34*2**.5
def campus(x,y,z):return np.array([K*(x-660.),K*(y+60.),z],np.float32)
def meshes():
 Q=np.float32([[.70710678,-.70710678,0,20*K],[.70710678,.70710678,0,100*K],[0,0,1,0]])
 # X+Y=1.34*(2v+80), yielding v+60 after the 20 unit translation
 Q[1,3]=20*K
 cache={};out=[];counts=[];bbox=[];labels=[]
 def arr(coll,attr,n,dtype=np.float32):
  a=np.empty((len(coll),n),dtype=dtype);coll.foreach_get(attr,a.ravel());return a
 def mode(name):
  if name.startswith('水体'):return 1
  if name.startswith('无边泳池 / 釉') or '浅水滩' in name:return 2
  if name.startswith(('玻璃','天璇 / 反光','天璇 / 深色')):return 3
  if name.startswith(('植被','书院 / 立面绿')):return 4
  if name.startswith(('场地 / 草坪','场地 / 山坡','场地 / 屋顶绿')):return 5
  if name.startswith(('屋顶 / 光伏',)):return 6
  if name.startswith(('场地 / 沥青','场地 / 花岗','场地 / 米白','路面 / 透')):return 7
  return 0
 for ob in D.object_instances:
  o=ob.object
  if o.type!='MESH' or o.hide_render:continue
  m=o.data
  if not len(m.polygons):continue
  key=m.as_pointer()
  if key not in cache:
   tris=m.loop_triangles
   ids=arr(tris,'vertices',3,np.int32).ravel()
   vs=arr(m.vertices,'co',3)[ids]
   normals=arr(m.vertices,'normal',3)[ids] if ob.is_instance and not o.name.startswith(('水生草','驳岸')) else arr(tris,'normal',3).repeat(3,0)
   cols=np.array([[*ma.diffuse_color[:3],mode(ma.name)] for ma in m.materials])
   mat=cols[arr(m.polygons,'material_index',1,np.int32).ravel()[arr(tris,'polygon_index',1,np.int32).ravel()]]
   mat[:,:3]=np.clip(np.sqrt(mat[:,:3])*255+.5,0,255)
   cache[key]=vs,normals,mat.astype(np.uint8).repeat(3,0)
  vs,normals,colors=cache[key];mw=Q@np.array(ob.matrix_world,dtype='f');A=mw[:,:3]
  norm=normals@A.T;norm/=np.maximum(.0001,np.linalg.norm(norm,axis=1,keepdims=True))
  vv=vs@A.T+mw[:,3];n=len(vv)
  buf=np.empty((n,20),np.uint8);buf[:,:12]=np.ascontiguousarray(vv).view(np.uint8);buf[:,12:15]=(norm*127).astype(np.int8).view(np.uint8);buf[:,15]=0;buf[:,16:]=colors
  out.append(buf);counts.append(n);bbox.append([vv.min(axis=0),vv.max(axis=0)]);labels.append(o.name)
 return np.concatenate(out),np.array(counts,np.int32),np.array(bbox),labels
V,counts,bb,labels=meshes()
print('SCENE',len(V),bb[:,0].min(axis=0),bb[:,1].max(axis=0),flush=True)
starts=np.int32(counts.cumsum()-counts)

