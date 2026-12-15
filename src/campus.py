import bpy as b,sys
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX'
pref.refresh_devices()
for dev in pref.devices:
 print(dev.name,dev.type,flush=True);dev.use=dev.type=='OPTIX'
s=b.context.scene
s.cycles.device='GPU'
s.cycles.samples=16
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
s.render.use_persistent_data=True
from mathutils import Vector
for i,name in [(36,'Gate'),(37,'College'),(38,'Tianxuan'),(41,'Overview'),(50,'Hills'),(40,'Lake'),(0,'Sports')]:
 if i:
  s.camera=next(o for o in s.objects if o.name.startswith(str(i)+' '))
 else:
  cam=s.camera.copy()
  cam.data=s.camera.data.copy()
  s.collection.objects.link(cam)
  def world(u,v,z):
   return Vector((1.34*(u+v-640),1.34*(720-u+v),z))
  cam.location=world(410,-146,118)
  cam.rotation_euler=(world(509,-73,4)-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=29
  s.camera=cam
 s.render.filepath='//V10_'+name+'.jpg'
 b.ops.render.render(write_still=True)
