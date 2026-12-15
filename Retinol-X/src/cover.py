"""Two matched camera renders. Combine the same physical eye in grid and finish passes."""
from pathlib import Path
import bpy as b,numpy as np,os
root=Path(__file__).resolve().parent.parent;os.chdir(root)
for folder in ('raw','edit','test','delivery'):(root/folder).mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.use_nodes=True
s.render.engine='CYCLES';s.cycles.samples=1;s.cycles.use_denoising=False
s.render.compositor_device='CPU'
s.camera=b.data.objects.new('Cover',b.data.cameras.new('Cover'));s.collection.objects.link(s.camera)
w,h=1920,1080
s.render.resolution_percentage=100;s.render.resolution_x=w;s.render.resolution_y=h
s.render.use_compositing=True;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='Standard';s.view_settings.look='None'
n=s.node_tree.nodes;n.clear();link=s.node_tree.links.new
def node(k):return n.new('CompositorNode'+k)
def pic(path):
 a=node('Image');a.image=b.data.images.load(str(root/path));return a.outputs[0]
def buffer(name,v):
 im=b.data.images.new(name,width=w,height=h,alpha=False,float_buffer=True)
 im.colorspace_settings.name='Non-Color'
 tmp=np.ones((h,w,4),'f');tmp[:,:,:3]=v
 im.pixels.foreach_set(tmp.ravel());im.update()
 q=node('Image');q.image=im;return q.outputs[0]
def mix(k,a,x,y):
 t=node('MixRGB');t.blend_type=k
 if isinstance(a,float):t.inputs[0].default_value=a
 else:link(a,t.inputs[0])
 link(x,t.inputs[1]);link(y,t.inputs[2]);return t.outputs[0]
y,x=np.mgrid[0:h,0:w]
d=x-909.+.287*(y-540.)
mask=buffer('Plane',np.clip(.5+d/3.,0.,1.)[:,:,None])
light=1.05*np.exp(-.5*(d/1.2)**2)+.17*np.exp(-.5*(d/5.8)**2)+.016*np.exp(-.5*(d/28.)**2)
glow=buffer('Edge scattering',light[:,:,None]*np.array([1.,.715,.399]))
shade=1.-.51*((x-960)/1060)**2-.32*((y-540)/640)**2
lens=buffer('Falloff',shade[:,:,None])
a=mix('MULTIPLY',1.,pic('test/grid.png'),lens)
f=mix('MIX',mask,a,pic('plates/f000.png'))
result=mix('ADD',1.,f,glow)
link(result,node('Composite').inputs[0])
s.render.filepath=str(root/'delivery'/'BLINK_IX_2_cover.jpg')
b.ops.render.render(write_still=True)
