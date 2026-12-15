import bpy as b, math
from pathlib import Path
from mathutils import Vector
s=b.context.scene
print(s.camera.name,s.frame_start,s.frame_end,len(s.timeline_markers),s['模型版本'])
assert s.camera.name.startswith('42 ') and s.frame_end==2280 and len(s.timeline_markers)==13
def lines(text):
 return [line.rstrip() for line in text.strip().splitlines()]
assert lines(b.data.texts['SUAT_source.py'].as_string())==lines(Path('SUAT_v10_source.py').read_text(encoding='utf8'))
assert not b.data.libraries
assert not [img for img in b.data.images if img.source=='FILE' and not img.packed_file]
exec(Path('flight10.py').read_text(encoding='utf-8-sig'))
delta=[]
def world(u,v,z):return Vector((1.34*(u+v-640),1.34*(720-u+v),z))
n=0
for i,(sec,*_) in enumerate(shots):
 for j in (0,sec*15,sec*30-1):
  s.frame_set(n+j+1)
  p,q,l=traj8(i,(j+.5)/(sec*30))
  delta.append((s.camera.location-world(*p)).length)
  assert abs(l-s.camera.data.lens)<.01
  assert (s.camera.rotation_euler.to_matrix()@Vector((0,0,-1))).dot((world(*q)-world(*p)).normalized())>.9999
 n+=sec*30
print('camera deviation',max(delta),'samples',len(delta),flush=True)
assert max(delta)<.001
for o in s.objects:
 if o.type=='MESH':assert all(math.isfinite(x) for v in o.bound_box for x in v)
print('PASS')
