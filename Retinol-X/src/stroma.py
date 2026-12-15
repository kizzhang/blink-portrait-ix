"""A sculpted insert for the cut from the gilded mesh to the iris. Procedural 3D stroma."""
import bpy as b,sys,os,numpy as np,math
from pathlib import Path
from mathutils import Vector,Euler
root=Path(__file__).resolve().parent.parent;os.chdir(root)
for folder in ('raw','edit','test','delivery'):(root/folder).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;d=b.data
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU'
s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.denoising_use_gpu=True
s.cycles.samples=10 if 'proof' in args else 24
s.cycles_curves.shape='THICK';s.cycles_curves.subdivisions=1
s.cycles.max_bounces=3;s.cycles.sample_clamp_indirect=4.5
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.resolution_percentage=45 if 'proof' in args else 100
s.view_settings.exposure=1.11;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=4
s.camera=cam=d.objects.new('Iris | 120',d.cameras.new('Photomacro'))
s.collection.objects.link(cam)
cam.data.clip_start=.025;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.29
cam.data.dof.aperture_blades=9
rng=np.random.default_rng(170379)
twopi=2*np.pi
def palette(name,col,polish=.49,metal=.08):
 m=d.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1.)
 p.inputs['Roughness'].default_value=polish
 p.inputs['Metallic'].default_value=metal
 p.inputs['Specular IOR Level'].default_value=.28
 return m
def ease(x):
 x=np.clip(x,0,1);return x*x*(3.-2.*x)
def gauss(t):return np.exp(-(t*t))
def ridges(r,a):
 x=1.76+ .036*np.sin(23*a+np.sin(7*a))
 ring=3.03+.256*np.sin(11*a+2*np.sin(5*a))+.205*np.cos(17*a+.51*np.sin(43*a))+.063*np.sin(64*a+1.2)
 mass=(.042*np.sin(71*a+.76*r+.194*np.sin(6*r))+.035*np.sin(131*a+1.34*np.sin(4*r+a*4))+.031*np.cos(43*a+1.3*r))
 depth=.34*gauss((r-3.21)/2.12)+.22*gauss((r-ring)/.247)+.16*gauss((r-1.99)/.21)
 depth+=.041*np.sin(21*r+1.42*np.cos(13*a)+.75*np.cos(7*a))*ease((r-3.7)/1.2)
 return depth+mass-.4*(1.-ease((r-x)/.183))-.5*ease((r-5.23)/1.05)
def strands(label,m,path,radius):
 n,k=radius.shape
 c=d.hair_curves.new(label);c.add_curves([k]*n);c.set_types(type='CATMULL_ROM')
 c.attributes['position'].data.foreach_set('vector',np.ascontiguousarray(path,'f').ravel())
 rr=c.attributes.new('radius','FLOAT','POINT');rr.data.foreach_set('value',np.ascontiguousarray(radius,'f').ravel())
 c.materials.append(m);ob=d.objects.new(label,c);s.collection.objects.link(ob)
 return ob
def shell():
 # A depressed central pupil and raised collarette, under crossed fibres.
 v=1408;u=172
 a=np.linspace(0,twopi,v,endpoint=False)[None,:]
 r=np.linspace(1.685,6.49,u)[:,None]
 z=ridges(r,a)-.062
 pts=np.stack([r*np.cos(a),r*np.sin(a),z],axis=2)
 k=np.arange(u*v,dtype='i').reshape(u,v)[:-1]
 f=np.stack((k,k+v,np.roll(k,-1,axis=1)+v,np.roll(k,-1,axis=1)),axis=2).reshape(-1,4)
 m=d.meshes.new('Umber | stroma');m.vertices.add(pts.size//3);m.vertices.foreach_set('co',np.ascontiguousarray(pts,'f').ravel())
 m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*4)
 m.polygons.foreach_set('use_smooth',np.ones(len(f),dtype='?'))
 m.update(calc_edges=True);m.materials.append(palette('Umber',(.029,.009,.005)))
 ob=d.objects.new('Iris relief',m);s.collection.objects.link(ob)
shell()
for kind,n,color,radius in [('deep',3740,(.045,.016,.008),.018),('bronze',2110,(.124,.047,.019),.014),('rust',1810,(.18,.059,.016),.012),('hazel',1330,(.226,.131,.066),.009),('amber',784,(.412,.176,.055),.008),('gold',386,(.85,.524,.193),.007),('cool',580,(.067,.085,.073),.01)]:
 K=32
 mat=palette('Fibre | '+kind,color,.447 if kind!='gold' else .32,.13 if kind!='gold' else .49)
 def u(l,h):return rng.uniform(l,h,(n,1))
 t=np.linspace(0,1,K)[None,:]
 a=u(0,twopi)
 phase=u(0,twopi)
 r0=u(1.72,2.2) if kind=='deep' else u(1.79,4.54)
 end=u(5.13,6.25)
 if kind not in ('deep','bronze'):end=np.minimum(end,r0+u(.35,3.3))
 if kind=='gold':
  r0=u(1.92,3.34);end=r0+u(.15,1.45)
 if kind=='cool':r0=u(3.44,5.34)
 r=r0+(end-r0)*t
 ang=a+.011*np.sin(8.*r+phase)+.005*np.cos(17*r+phase)+.016*np.sin(3.*r+27.*a)+u(-.034,.034)*t
 ang+=.016*np.sin(4*r+17*a)*ease((r-2.25)/.74)
 high=u(.005,.063) if kind!='deep' else u(-.014,.041)
 lift=high+.021*np.sin(17*r+phase)+.008*np.cos(32*r+phase)
 if kind=='gold':lift+=.027
 z=ridges(r,ang)+lift-.041*np.cos(2*np.pi*t)**8
 path=np.stack([r*np.cos(ang),r*np.sin(ang),z],axis=-1)
 thick=radius*u(.67,1.54)*(.3+.72*np.sin(t*np.pi)**.45)*(.92+.21*np.sin(13.*r+phase))
 strands('Fibre bundle | '+kind,mat,path,thick)
def light(name,col,w,h):
 a=d.lights.new(name,'AREA');a.shape='RECTANGLE';a.size=w;a.size_y=h;a.color=col
 o=d.objects.new(name,a);s.collection.objects.link(o);return o
def beam(o,pos,pow):
 o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=pow
key=light('Sunrise',(1.,.719,.389),3.1,5.91)
returnlight=light('Return',(.413,.724,1.),2.2,6.7)
fill=light('Ambient',(1.,.865,.754),12.,12.)
def render(i):
 t=(i-108)/36.
 f=t*t*(3.-2.*t)
 a=math.radians
 prot=Euler((a(7.+29.*f),a(18.-34.*t),a(-7.+30.*t)),'YXZ').to_matrix()
 target=Vector((.13+2.29*t*t,.08-2.37*t,.36))
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=prot.to_quaternion()
 cam.location=target+prot@Vector((0,0,22.))
 cam.data.lens=36.*22./(13.08-8.77*t**.85)
 cam.data.dof.focus_distance=22.-.16*t
 beam(key,(9.*math.cos(.34-1.89*t),9.*math.sin(.34-1.89*t),3.65+2.1*t),805.)
 beam(returnlight,(-8.,-.7-6.*t,2.75),652.)
 beam(fill,(2,-5.,11.),231.)
 s.render.filepath=str(root/(('test/'+args[1]) if 'proof' in args else 'raw/f'))+'%03d.png'%i
 if i==108 and 'save' in args:
  b.context.preferences.filepaths.save_version=0
  b.ops.wm.save_as_mainfile(filepath=str(root/'edit'/'Stroma.blend'),compress=True)
 b.ops.render.render(write_still=True)
for i in (list(map(int,args[2:])) if 'proof' in args else range(108,144)):render(i)
