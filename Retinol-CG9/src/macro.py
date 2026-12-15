"""Native 4x sensor crop with quarter-frame temporal sampling, no interpolation in post."""
from pathlib import Path
import bpy as b,sys,os
root=Path(__file__).resolve().parent.parent
os.chdir(root)
(root/'macro').mkdir(exist_ok=True)
s=b.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
a,bx=(map(int,args[:2]) if len(args)>=2 else (0,71))
cycles=b.context.preferences.addons['cycles'].preferences
cycles.compute_device_type='OPTIX'
cycles.get_devices()
for dv in cycles.devices:dv.use=(dv.type=='OPTIX')
s.cycles.device='GPU';s.cycles.denoising_use_gpu=True
r=s.render
r.use_persistent_data=True
r.resolution_x=7680;r.resolution_y=4320;r.resolution_percentage=100
r.use_border=True;r.use_crop_to_border=True
# Align the crop to integer pixel boundaries, allowing for float32 rounding.
r.border_min_x=(4632+.125)/7680;r.border_max_x=(5912+.125)/7680
r.border_min_y=(1240+.125)/4320;r.border_max_y=(1960+.125)/4320
s.cycles.samples=30
s.cycles.use_animated_seed=False
r.image_settings.compression=4
s.animation_data.action.fcurves.find('render.motion_blur_shutter').mute=True
for i in range(a,bx+1):
 f=27+i*.25
 s.frame_set(int(f),subframe=f%1)
 r.use_motion_blur=28.25<=f<=38
 r.motion_blur_shutter=.085 if r.use_motion_blur else 0.
 r.filepath=str(root/'macro'/('m%03d.png'%i))
 b.ops.render.render(write_still=True)
 print('MACRO',i,f,flush=True)
