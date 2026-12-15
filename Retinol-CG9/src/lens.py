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
setto(sheen,'Threshold',.553);setto(sheen,'Smoothness',.203);setto(sheen,'Strength',.343)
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
 mask.image=dataimage('Optical shading',transmission)
def plate(inputpath,outputpath,n=0,port=False):
 t0=time.time()
 im=d.images.load(str(root/inputpath));w,h=im.size[:]
 if not mask.image or mask.image.size[:]!=im.size[:]:setup(w,h,port)
 # Scene is Standard because the incoming PNG has already been tone mapped in Cycles.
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
if 'hero' in args:
 (root/'delivery').mkdir(exist_ok=True)
 process(Path('test/uhd.png'),'delivery/Portrait_IX_2_UHD.png',0)
if 'look' in args:
 for n in args[1:]:process(Path('test/'+n+'.png'),'test/'+n+'p.png',0)
if 'still' in args:
 for n in ['hero','studio','lid','end','other']:
  process(Path('test/'+n+'.png'),'optics/'+n+'.png',0)
if 'pure' in args:
 (root/'pure').mkdir(exist_ok=True)
 for n in range(1,145):
  p=Path(f'frames/cg_{n:04d}.png')
  process(p,'pure/'+p.name,n)
if 'short' in args:
 for n in range(1,145):
  p=Path(f'clean/cg_{n:04d}.png')
  process(p,'optics/'+p.name,n)
if 'movie' in args:
 first,last=map(int,args[args.index('movie')+1:args.index('movie')+3])
 for n in range(first,last+1):
  p=Path(f'frames/cg_{n:04d}.png')
  process(p,'optics/'+p.name,n)
if 'macro' in args:
 for n in ['before','after']:process(Path('test/'+n+'.png'),'optics/'+n+'.png',0,True)
