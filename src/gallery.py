import bpy as b,sys
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX'
pref.refresh_devices()
for dev in pref.devices:
 print(dev.name,dev.type,flush=True);dev.use=dev.type=='OPTIX'
s=b.context.scene
s.cycles.device='GPU'
s.cycles.samples=22
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
s.render.use_persistent_data=True
for i,name in [(34,'Link'),(36,'Gate'),(32,'Apartments'),(39,'Tianshu4'),(31,'East'),(33,'Loop'),(35,'Research'),(37,'College'),(38,'Tianxuan'),(40,'Lake'),(41,'Overview')]:
 s.camera=next(o for o in s.objects if o.name.startswith(str(i)+' '))
 s.render.filepath='//V08_'+name+'.jpg'
 b.ops.render.render(write_still=True)
