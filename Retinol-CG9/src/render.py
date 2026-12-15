"""Render from the saved IX scene using Blender in background mode."""
from pathlib import Path
import bpy as b,sys,os
root=Path(b.data.filepath).resolve().parent
os.chdir(root)
for key in ['frames','pure','clean','optics','test','delivery']:(root/key).mkdir(exist_ok=True)
scene=b.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
first,last=map(int,args[:2]) if len(args)>=2 else (1,144)
assert 1<=first<=last<=360
cycles=b.context.preferences.addons['cycles'].preferences
if 'cpu' not in args:
 try:
  cycles.compute_device_type='OPTIX'
  cycles.get_devices()
  scene.cycles.device='CPU'
  for dv in cycles.devices:
   dv.use=(dv.type=='OPTIX')
   if dv.use:scene.cycles.device='GPU'
 except (TypeError,ValueError,RuntimeError):scene.cycles.device='CPU'
else:scene.cycles.device='CPU'
scene.cycles.denoising_use_gpu=(scene.cycles.device=='GPU')
scene.render.use_persistent_data=True
for n in range(first,last+1):
 scene.frame_set(n)
 scene.render.use_motion_blur=scene.render.motion_blur_shutter>.022
 scene.cycles.samples=38 if scene.render.use_motion_blur else 24
 scene.render.filepath=str(root/'frames'/('cg_%04d.png'%n))
 b.ops.render.render(write_still=True)
