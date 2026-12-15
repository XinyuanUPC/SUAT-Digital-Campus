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
for i,name in enumerate(['TianxuanView','Library','Water','Dining','Turn','Entrance','Aerial','Tianshu','Layout'],52):
 s.camera=next(o for o in s.objects if o.name.startswith(str(i)+' '))
 s.view_settings.exposure=1.85 if i==57 else 0
 if i==60:s.render.resolution_x=1440;s.render.resolution_y=1920;s.camera.data.ortho_scale=404
 s.render.filepath='//V10_'+name+'.jpg'
 b.ops.render.render(write_still=True)
