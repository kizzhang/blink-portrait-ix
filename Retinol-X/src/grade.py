"""Optional photographic finishing via Blender 4.5's CPU compositor. All inputs are Cycles passes."""
import bpy as b, sys, time, os, math, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent.parent
os.chdir(root)
(root/'optics').mkdir(exist_ok=True)
d=b.data
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=1;s.cycles.device='CPU';s.cycles.use_denoising=False
s.render.compositor_device='CPU';s.render.use_compositing=True
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=5
s.render.dither_intensity=.91
s.view_settings.view_transform='Standard';s.view_settings.look='None'
s.use_nodes=True
s.camera=d.objects.new('Optics',d.cameras.new('Camera'))
s.collection.objects.link(s.camera)
tree=s.node_tree;tree.nodes.clear()
def node(kind,x,y,label=''):
 n=tree.nodes.new('CompositorNode'+kind);n.location=(x,y)
 if label:n.label=label
 return n
def setto(n,id,a):
 if hasattr(a,'is_output'):tree.links.new(a,n.inputs[id])
 else:n.inputs[id].default_value=a
def mix(x,y,op,alpha,a,c,label):
 n=node('MixRGB',x,y,label);n.blend_type=op
 setto(n,0,alpha);setto(n,1,a);setto(n,2,c);return n.outputs[0]
def blur(x,y,a,r):
 n=node('Blur',x,y);n.filter_type='GAUSS';setto(n,0,a);setto(n,1,(r,r));return n.outputs[0]
src=node('Image',-1568,345,'Cycles plate')
mask=node('Image',-1035,729,'Lens transmission')
base=src.outputs[0]
broad=blur(-1354,62,base,6.33)
crisp=mix(-1130,128,'SUBTRACT',1.,base,broad,'Local contrast')
shaped=mix(-901,299,'ADD',.065,base,crisp,'Mid-scale detail')
sheen=node('Glare',-637,-226,'Diffusion in bright speculars')
sheen.glare_type='BLOOM';sheen.quality='MEDIUM'
setto(sheen,0,shaped);setto(sheen,'Size',.176)
setto(sheen,'Threshold',.553);setto(sheen,'Smoothness',.203);setto(sheen,'Strength',.404)
lens=blur(-661,74,shaped,2.53)
blended=mix(-409,344,'MIX',.46,shaped,lens,'Finite optical resolution')
z=mix(-182,296,'ADD',1.,blended,sheen.outputs['Glare'],'Highlight bloom')
z=mix(45,388,'MULTIPLY',1.,z,mask.outputs[0],'Directional light falloff')
z=mix(505,432,'ADD',1.,z,(.0047,.0053,.0056,1.),'Film toe')
out=node('Composite',620,305);setto(out,0,z)
def dataimage(name,arr):
 im=d.images.new(name,width=arr.shape[1],height=arr.shape[0],alpha=False,float_buffer=True)
 im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(arr.ravel());im.update()
 return im
def setup(w,h,port):
 global maps
 s.render.resolution_x=w;s.render.resolution_y=h
 y,x=np.ogrid[-1:1:h*1j,-1:1:w*1j]
 r=(1.025*(x-.083))**2+(.64*(y-.05))**2
 v=1.-.081*r-.097*r*r
 v*=1.-.142*np.clip((-x-.041)/.956,0.,1.)**1.46
 if not port:
  # Photographic upper and lower lens falloff for the clean window lighting study.
  def clipstep(t):
   t=np.clip(t,0,1)
   return t*t*(3.-2.*t)
  v*=1.-.908*clipstep((y-.592)/.463)-.964*clipstep((-.317-y+.046*np.tanh(-x*4.3))/.683)
  v*=1.-.123*clipstep((-.214-x)/.582)
 if port:v=1.-.049*r
 transmission=np.ones((h,w,4),'f')
 transmission[:,:,:3]=np.maximum(v,.052)[:,:,None]*np.array([1.137,1.084,1.009])
 def spot(cx,cy,w,h):return np.exp(-((x-cx)/w)**2-((y-cy)/h)**2)
 if not port:
  f=spot(.91,-.04,.314,1.0)+spot(-.88,-.02,.205,1.2)
  shadow=spot(.54,-.68,.395,.26)+spot(-.51,-.62,.48,.246)
  nose=spot(.026,.36,.341,.43)+.896*spot(.067,-.114,.191,.29)
  transmission[:,:,:3]*=1.-.139*spot(-.64,.44,.36,.37)[:,:,None]-.127*spot(.715,.54,.36,.39)[:,:,None]
  transmission[:,:,:3]*=1.-.11*spot(.385,.638,.342,.265)[:,:,None]-.102*spot(.556,-.572,.467,.289)[:,:,None]
  # A gentle central flag on the light keeps the forehead and radix below the catchlights.
  flag=spot(.068,.081,.155,.595)
  arc=spot(-.505,.083,.14,.097)
  edge=spot(-.183,.105,.106,.24)
  transmission[:,:,:3]*=1.-.136*flag[:,:,None]-.138*arc[:,:,None]-.085*spot(.807,-.645,.386,.292)[:,:,None]+.073*spot(.56,.26,.258,.115)[:,:,None]
  transmission[:,:,:3]*=1.+edge[:,:,None]*np.array([.019,.097,.155])
  transmission[:,:,:3]*=1.+(f[:,:,None]*np.array([-.029,.094,.247])+shadow[:,:,None]*np.array([-.104,-.055,-.004])+nose[:,:,None]*np.array([.052,-.044,-.139]))
 maps={216:transmission}
 def optic(key,cx,cy,c1,c2,c3,lift,strength,color):
  v=(1.09*(x-cx))**2+(.77*(y-cy))**2
  f=1.-c1*v-c2*v*v
  top=clipstep((y-.49)/.59)
  bottom=clipstep((-y-.41)/.68)
  side=clipstep((abs(x)-.67)/.41)
  f*=1.-strength*(.5*top+.68*bottom+.23*side)
  f=(f+c3*spot(.04,-.02,.54,.68))*lift
  rgb=np.ones((h,w,4),'f')
  rgb[:,:,:3]=np.maximum(f,.082)[:,:,None]*np.array(color)
  maps[key]=rgb
 optic(0,.05,.01,.244,.033,.05,1.01,.82,[1.14,1.071,1.016])
 optic(36,.021,.01,.192,.032,.028,1.,.64,[1.031,1.039,1.063])
 optic(108,.01,.0,.128,.021,.04,1.09,.39,[1.04,1.083,1.144])
 optic(144,-.12,-.015,.141,.014,.075,1.11,.67,[1.11,1.077,1.04])
 mask.image=dataimage('Optical shading',transmission)
def illum(i):
 if i<36:arr=maps[0]
 elif i<108:arr=maps[36]
 elif i<144:arr=maps[108]
 elif i<=169:arr=maps[144]
 elif i>=215:arr=maps[216]
 else:
  # Follow the profile rim-light fade, then the camera pullback in scene.py.
  u=min(1.,(i-169)/21.)
  u=u*u*(3.-2.*u)
  t=max(0.,(i-180)/35.)
  g=t*t*(3.-2.*t)+3.*t**3*(1.-t)**2
  arr=(1.-u)*maps[144]+u*maps[0] if i<190 else maps[0]
  if g>0.:arr=(1.-g)*arr+g*maps[216]
 mask.image.pixels.foreach_set(arr.ravel());mask.image.update()
def plate(inputpath,outputpath,n=0,port=False):
 t0=time.time()
 im=d.images.load(str(root/inputpath));w,h=im.size[:]
 if not mask.image or mask.image.size[:]!=im.size[:]:setup(w,h,port)
 # Scene is Standard because the incoming PNG has already been tone mapped in Cycles.
 illum(n)
 src.image=im
 s.render.filepath=str(root/outputpath)
 b.ops.render.render(write_still=True)
 src.image=None;d.images.remove(im)
 print('OPTICS',outputpath,round(time.time()-t0,3),flush=True)

def process(p,dest,n,port=False):
 for _ in range(1800):
  try:
   with p.open('rb') as fp:
    fp.seek(-8,2)
    if fp.read(4)==b'IEND':break
  except (OSError,ValueError):pass
  time.sleep(.5)
 else:raise TimeoutError(str(p))
 plate(p,dest,n,port)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
(root/'plates').mkdir(exist_ok=True)
if args[0]=='draft':
 for k in args[1:]:
  process(Path('test/'+k+'.png'),'test/g'+k+'.png',int(k[-3:]))
else:
 for n in range(int(args[0]),int(args[1])+1):process(Path(f'clean/f{n:03d}.png'),f'plates/f{n:03d}.png',n)
