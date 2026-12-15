"""Native-resolution 4K keyframe and sampling audit of the packed hairline."""
import bpy as b,os,sys,numpy as np,json
from pathlib import Path
root=Path(b.data.filepath).resolve().parent;os.chdir(root)
(root/'test').mkdir(exist_ok=True)
s=b.context.scene;d=b.data
s.frame_set(1)
h=s.objects['Head | breathing']
groom=list(d.collections['Groom | swept temporal curls'].objects)
audit={'packed':all(im.packed_file is not None for im in d.images if im.source=='FILE'),
 'strands':{o.name:len(o.data.curves) for o in groom},
 'point_count':sum(len(o.data.points) for o in groom),
 'missing':[im.name for im in d.images if im.source=='FILE' and not im.packed_file],
 'bound':all(o.parent==h for o in groom),
 'radius':{},'temple':{}}
for o in groom:
 r=np.empty(len(o.data.points),dtype='f')
 o.data.attributes['radius'].data.foreach_get('value',r)
 assert np.isfinite(r).all() and r.min()>0
 audit['radius'][o.name]=[float(r.min()),float(np.median(r)),float(r.max())]
for n in [1,32,71,79,80,92,127,144,360]:
 s.frame_set(n)
 dg=b.context.evaluated_depsgraph_get()
 cam=s.camera.evaluated_get(dg)
 p=cam.calc_matrix_camera(dg,x=1920,y=1080)@cam.matrix_world.inverted()
 side=s.objects['Right | Brow and upper eyelid'].evaluated_get(dg)
 co=np.empty((len(side.data.vertices),3),'f')
 side.data.vertices.foreach_get('co',co.ravel())
 m=np.asarray(p@side.matrix_world)
 q=co@m[:,:3].T+m[:,3]
 pixels=(((q[:,:2]/q[:,3:4])*[1,-1]+1.)*[960,540]).reshape(424,690,2)
 audit['temple'][n]={}
 for y in [10,100,170,225,300,370,420,465,510,600]:
  # Highest X intersecting a horizontal scan line in the true projected mesh.
  a=pixels[:,470:,:]
  p0=a[:-1];p1=a[1:]
  mask=(p0[:,:,1]>=y)&(p1[:,:,1]<=y)
  u=p0[mask];v=p1[mask]
  x=u[:,0]+(y-u[:,1])*(v[:,0]-u[:,0])/(v[:,1]-u[:,1])
  audit['temple'][n][y]=round(float(x.max()),2)
print('GROOM audit',audit['packed'],audit['bound'],sum(audit['strands'].values()),'temple',audit['temple'][1],flush=True)
(root/'test'/'geometry_IX.json').write_text(json.dumps(audit,indent=2))
s.frame_set(1)
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for dv in prefs.devices:dv.use=(dv.type=='OPTIX')
s.cycles.device='GPU';s.cycles.denoising_use_gpu=True
s.render.use_persistent_data=False
s.render.resolution_x=3840;s.render.resolution_y=2160
s.render.resolution_percentage=100
s.cycles.samples=48
s.render.filepath=str(root/'test'/'uhd.png')
b.ops.render.render(write_still=True)
