import bpy,time,sys
print(bpy.app.version_string, bpy.app.build_options.cycles, bpy.app.build_options.openimagedenoise if hasattr(bpy.app.build_options,'openimagedenoise') else '?')
bpy.ops.wm.read_factory_settings(use_empty=False)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=32; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.render.resolution_x=640; s.render.resolution_y=480; s.render.filepath='/home/claude/film/t0.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('s',time.time()-t)
