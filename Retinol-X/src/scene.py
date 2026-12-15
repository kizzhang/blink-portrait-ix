"""Blink. A twelve-second sequence of original camera and shading passes for Portrait IX."""
from pathlib import Path
import numpy as np, bpy as b,sys,os,math
from mathutils import Vector,Euler
root=Path(__file__).resolve().parent.parent
os.chdir(root)
for folder in ('raw','edit','test','delivery'):(root/folder).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
trial='proof' in args
poster='poster' in args
D=b.data;s=b.context.scene;cam=s.camera
cycles=b.context.preferences.addons['cycles'].preferences
cycles.compute_device_type='OPTIX';cycles.get_devices()
for device in cycles.devices:device.use=(device.type=='OPTIX')
s.cycles.device='GPU';s.cycles.denoising_use_gpu=True
s.render.use_persistent_data=True
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.resolution_percentage=45 if trial else 100
s.render.image_settings.compression=3
s.cycles.samples=9 if trial else 24
s.cycles.use_adaptive_sampling=False
s.cycles.use_animated_seed=False
s.frame_set(1)
cam.data.clip_start=.52
cam.data.dof.use_dof=True
cam.data.dof.aperture_blades=9
cam.data.dof.aperture_ratio=1.10
cam.data.sensor_width=36.
cam.animation_data_clear();cam.data.animation_data_clear()
orig={}
for o in list(s.objects):
 if o.type in ('MESH','CURVES') and o.active_material:orig[o]=o.active_material
lamps={o:o.data.energy for o in s.objects if o.type=='LIGHT'}
exp=s.view_settings.exposure
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,col,w,h):
 dat=D.lights.new(name,'AREA')
 dat.shape='RECTANGLE';dat.size=w;dat.size_y=h;dat.color=col
 o=D.objects.new(name,dat);s.collection.objects.link(o)
 return o
key=lamp('Museum | softbox',(1.,.881,.713),57,68)
rim=lamp('Museum | cool rim',(.62,.807,1.),20,94)
strip=lamp('Glint | amber',(1.,.664,.347),7,108)
def li(o,xyz,amt,look=(32,0,0)):
 o.location=xyz;o.data.energy=amt;point(o,look)
def clamp(t):return max(0.,min(1.,t))
def sm(t):
 t=clamp(t);return t*t*(3-2*t)
def rad(v):return math.radians(v)
def view(x,y,z,yaw,pitch,roll,fov,focus,fstop):
 # Real camera rotation about the anatomical orbit. Width is in scene units at the focus plane.
 r=251.+129.*pullback(frame)
 rot=Euler((rad(-pitch),rad(yaw),rad(roll)),'YXZ').to_matrix()
 target=Vector((x,y,z))
 cam.location=target+rot@Vector((0.,0.,r))
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=rot.to_quaternion()
 cam.data.lens=36.*r/fov
 cam.data.dof.focus_distance=r+focus;cam.data.dof.aperture_fstop=fstop
def mat(name):
 m=D.materials.new(name);m.use_nodes=True;m.cycles.emission_sampling='NONE'
 return m
sweeps=[]
def surface(kind):
 m=mat('Atelier | '+kind);nt=m.node_tree
 p=nt.nodes.get('Principled BSDF')
 def node(k):return nt.nodes.new('ShaderNode'+k)
 def put(n,i,v):
  if hasattr(v,'is_output'):nt.links.new(v,n.inputs[i])
  else:n.inputs[i].default_value=v
 def op(k,a,c=0.):
  n=node('Math');n.operation=k
  put(n,0,a);put(n,1,c)
  return n.outputs[0]
 def mix(a,c,v):
  t=node('MixRGB');put(t,0,v);put(t,1,a);put(t,2,c)
  return t.outputs[0]
 def split(v):
  n=node('SeparateXYZ');put(n,0,v);return n.outputs
 pos=split(node('NewGeometry').outputs['Position'])
 v=node('Value');sweeps.append(v)
 depth=op('ADD',pos[0],op('ADD',op('MULTIPLY',pos[1],.39),op('MULTIPLY',pos[2],.28)))
 offset=op('SUBTRACT',v.outputs[0],depth)
 sweep=op('MINIMUM',1.,op('MAXIMUM',0.,op('MULTIPLY',.63,op('ADD',offset,.8))))
 edge=op('MAXIMUM',0.,op('SUBTRACT',1.,op('MULTIPLY',op('ABSOLUTE',offset),2.8)))
 clay=(.44,.405,.34,1.)
 wire=(.008,.015,.018,1.)
 gold=(1.,.566,.205,1.)
 grid=0.
 if kind=='skin':
  att=node('Attribute');att.attribute_name='Weave'
  A=split(att.outputs['Vector'])
  def band(v):
   d=op('PINGPONG',v,.5)
   return op('MINIMUM',1.,op('MAXIMUM',0.,op('MULTIPLY',op('SUBTRACT',.042,d),44.)))
  grid=op('MAXIMUM',band(A[0]),band(A[1]))
 elif kind=='cornea':
  X=op('SUBTRACT',pos[0],31.5);Y=op('SUBTRACT',pos[1],.6)
  R=op('SQRT',op('ADD',op('MULTIPLY',X,X),op('MULTIPLY',Y,Y)))
  def ring(c,w):return op('LESS_THAN',op('ABSOLUTE',op('SUBTRACT',R,c)),w)
  iris=op('LESS_THAN',R,6.07);pupil=op('LESS_THAN',R,2.25)
  angle=op('ARCTAN2',Y,X)
  rays=op('POWER',op('ABSOLUTE',op('SINE',op('ADD',op('MULTIPLY',angle,79.),op('MULTIPLY',R,.55)))),13.)
  rays=op('MULTIPLY',rays,op('SUBTRACT',iris,pupil))
  grid=op('MAXIMUM',op('MAXIMUM',ring(6.11,.038),ring(2.3,.025)),op('MAXIMUM',op('MULTIPLY',rays,.96),op('LESS_THAN',op('PINGPONG',op('MULTIPLY',R,.927),.5),.018)))
  clay=mix((.54,.499,.462,1.),(.268,.242,.215,1.),iris)
  clay=mix(clay,(.108,.095,.082,1.),pupil)
  clay=mix(clay,(.433,.394,.329,1.),op('MULTIPLY',rays,.65))
  wire=(.0016,.0021,.0026,1.)
 elif kind=='caruncle':
  # Carry the same thin semilunar transition into the studio study.
  clay=(.412,.388,.345,1.)
  a=node('Attribute');a.attribute_name='Fornix'
  edge_alpha=op('MULTIPLY',a.outputs['Fac'],a.outputs['Fac'])
  t=node('BsdfTransparent')
  shader=node('MixShader')
  put(shader,0,edge_alpha);put(shader,1,p.outputs[0]);put(shader,2,t.outputs[0])
  put(nt.nodes['Material Output'],0,shader.outputs[0])
 elif kind=='lashes':
  clay=(.298,.269,.239,1.);wire=(.56,.305,.137,1.);grid=.23
 elif kind=='brow':
  clay=(.236,.203,.185,1.);wire=(.055,.035,.022,1.);grid=.041
 else:clay=(.365,.34,.32,1.);wire=(.016,.021,.021,1.);grid=.018
 ink=mix(wire,gold,grid)
 put(p,'Base Color',mix(clay,ink,sweep))
 put(p,'Metallic',op('MULTIPLY',sweep,.75))
 put(p,'Roughness',op('SUBTRACT',.572,op('MULTIPLY',.278,sweep)))
 put(p,'Emission Color',gold)
 put(p,'Emission Strength',op('ADD',op('MULTIPLY',edge,2.01),op('MULTIPLY',op('MULTIPLY',sweep,grid),.94 if kind!='cornea' else 1.37)))
 return m
sculpt={k:surface(k) for k in ['skin','cornea','lashes','brow','generic','caruncle']}
for o in orig:
 if o.name.startswith(('Right |','Left |')):
  mesh=o.data
  att=mesh.attributes.new('Weave','FLOAT_VECTOR','POINT')
  v=np.zeros((424,690,3),'f')
  v[:,:,0]=np.arange(690)[None,:]/10
  v[:,:,1]=np.arange(424)[:,None]/12
  att.data.foreach_set('vector',v.ravel())
def art(mode):
 for o,m in orig.items():
  if o.name.startswith(('Silk pane','Left temple |')):continue
  if o.type=='CURVES' or o.name.startswith(('Vellus','Iris |')):
   o.hide_render=mode
   continue
  kind='generic'
  if o.name.startswith(('Left |','Right |')):kind='skin'
  if o.name.startswith('Brows'):kind='brow'
  if o.name.startswith('Lashes'):kind='lashes'
  if o.name.startswith('Caruncle'):kind='caruncle'
  if o.name.startswith('Cornea'):kind='cornea'
  o.active_material=sculpt[kind] if mode else m
def hermite(t,a,b,da,db):
 # da and db are tangents in units of the whole interval.
 return a+(b-a)*t*t*(3.-2.*t)+t*(1.-t)*((1.-t)*da-t*db)

def source_frame(i):
 # Each knot is (edit frame, model frame, playback speed). The two blinks
 # reach closure on source 32 without repeating that sample at the cut.
 if i<108:
  knots=((0,8.,.5),(19,18.,.62),(31,27.5,.9),(36,32.,.9),
         (44,39.,.78),(72,54.212,.617))
 elif i<144:return 74.+(i-108)*.397
 else:
  # The finished portrait starts with source 59 on edit frame 216.
  knots=((144,15.,.35),(168,24.4,.51),(175,27.9,.68),(180,32.,.93),
         (189,40.,.78),(210,53.,1.))
 for (f0,a,va),(f1,b,vb) in zip(knots,knots[1:]):
  if i<=f1:
   n=f1-f0
   return hermite((i-f0)/n,a,b,n*va,n*vb)
 f,y,v=knots[-1]
 return y+(i-f)*v

def bridge(i,lo,hi,left,right):
 # Match the position and velocity of all nine camera parameters at both
 # ends. The outgoing shot and the incoming shot may have different orbits.
 if i<=lo:return left(i)
 if i>=hi:return right(i)
 step=.01
 n=hi-lo
 scale=n/(2.*step)
 samples=zip(left(lo),right(hi),left(lo+step),left(lo-step),
             right(hi+step),right(hi-step))
 return tuple(hermite((i-lo)/n,a,b,(ap-am)*scale,(bp-bm)*scale)
              for a,b,ap,am,bp,bm in samples)

def opening(i):
 t=i/36.
 return (31.7+.63*t,.31+1.01*t,-.4,8.1-7.3*t,1.3-2.2*t,-5.+3.3*t,
         43.-8.*t-1.6*t*t,-.98+.7*t,.16)

def turntable(i):
 t=(i-36)/72.
 orbit=math.sin(math.pi*t)
 yaw=1.-13.*orbit+31.*sm((t-.24)/.92)
 width=33.25+9.8*orbit-13.8*sm((t-.54)/.51)
 return (32+.84*t,1.25-.48*t,-.36,yaw,-1.+9.3*orbit,-1.7+7.3*t,width,-.42,.24)

def profile(i):
 t=(i-144)/36.
 return (36.1-3.1*t,2.13-1.51*t,.92,56.-28.*t,-12.+16.*t,-7.+3*t,
         25.7+6.7*t,-2.8+2.13*sm(t),.113)

def pullback(i):
 # Ease the last part of the move to a full stop on the final rendered
 # frame. Match the IX camera exactly before cutting to the original plates.
 t=clamp((i-180)/35.)
 return t*t*(3.-2.*t)+3.*t**3*(1.-t)**2

def portrait(i):
 g=pullback(i)
 t=clamp(((i-180)/35.-.06)/.94)
 a=sm(t)+3.*t**3*(1.-t)**2
 end=380.*36./116.73
 width=35.7+(end-35.7)*g
 return (31.65-34.28*a,.73+6.86*g,-.41+.41*g,11.*(1.-g),3.1*(1.-g),
         -4.+1.8*g,width,-.84+1.84*g,.148+7.482*g**3)

def render(i,prev):
 global frame
 frame=i
 mode=(36<=i<108) or poster
 fr=source_frame(i)
 s.frame_set(int(fr),subframe=fr%1)
 s.render.use_motion_blur=s.render.motion_blur_shutter>.022
 if prev!=mode:art(mode)
 for o,energy in lamps.items():o.data.energy=energy*(.065 if mode else 1.)
 key.data.energy=0.;rim.data.energy=0.;strip.data.energy=0.
 s.view_settings.exposure=exp
 if i<108:
  view(*bridge(i,29,43,opening,turntable))
  if i>=36:
   t=(i-36)/72.
   li(key,(-39.+79*t,71.,84.),89700.)
   li(rim,(134.,12.,-19.),60700.)
   li(strip,(-62.,19.,50.),14475.*t)
   for v in sweeps:v.outputs[0].default_value=4.+56.*sm((i-57)/32.)
   s.view_settings.exposure=exp+.28-.33*sm((i-66)/13.)
 elif i<144:
  t=(i-108)/36.
  view(31.78-1.07*t,.75-.67*t,.14,10.8-18.*t,1.45,-6.-4.7*t,17.1-3.37*t,-.5,.29)
  li(strip,(68.-141.*t,8.+5*t,83.),0.)
  li(key,(2.,-39.,49.),6500.)
 else:
  view(*bridge(i,164,184,profile,portrait))
  # Match the optical transition in grade.py as the side light recedes.
  mix=sm((i-169)/21.)
  side=.38+.29*(i-144)/36.
  front=.78+.22*sm((i-180)/15.)
  li(rim,(-100.,81.,4.),103200.*(1.-mix))
  for o,energy in lamps.items():o.data.energy=((1.-mix)*side+mix*front)*energy
 if poster:
  if i<36:
   li(key,(-24.,75.,84.),83700.);li(rim,(120,12,-19),49300.)
   for v in sweeps:v.outputs[0].default_value=62.
 if not trial:s.cycles.samples=16 if mode else 20 if i>=144 and i<206 else 24
 if not trial and s.render.use_motion_blur:s.cycles.samples=34 if mode else 40
 filename='test/grid.png' if poster else ('test/'+args[1] if trial else 'raw/f')+'%03d.png'%i
 s.render.filepath=str(root/filename)
 b.ops.render.render(write_still=True)
 print('SAVED',i,filename,flush=True)
 return mode
indices=[0] if poster else list(map(int,args[2:])) if trial else list(range(int(args[0]),int(args[1])+1))
prev=None
for i in indices:prev=render(i,prev)
