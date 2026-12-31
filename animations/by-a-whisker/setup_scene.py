import bpy,os
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type="METAL";p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
s.render.engine='CYCLES'; s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('SPP',6))
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
s.cycles.sample_clamp_indirect=3
s.render.use_persistent_data=True
s.render.resolution_x=int(os.getenv('W',864))
s.render.resolution_y=int(s.render.resolution_x*16/9)
s.render.resolution_percentage=100
s.render.fps=24;s.frame_end=384
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.36
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=14
