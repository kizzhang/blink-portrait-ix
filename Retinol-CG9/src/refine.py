"""Portrait IX.2 • sculpted canthi, wetted lid and synchronized eyelid rig.
Run on the original IX scene. All geometry is in millimetres, in head space.
"""
from pathlib import Path
import bpy as b, numpy as np, os,sys
root=Path(__file__).resolve().parent.parent
os.chdir(root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
sys.path.insert(0,str(root/'src'))
from canthus import sculpt
from lid_motion import slide,relax
s=b.context.scene;D=b.data
s.frame_set(1)
def sm(t):
 t=np.clip(t,0.,1.);return t*t*(3-2*t)
def G(t):return np.exp(-t*t)
def xyz(a):
 p=np.empty((len(a),3),'f');a.foreach_get('co',p.ravel());return p
def put(a,p,field='co'):a.foreach_set(field,np.ascontiguousarray(p,'f').ravel())
def curve(o,k=1):
 ks=o.data.shape_keys
 return next(f for f in ks.animation_data.action.fcurves if f.data_path==ks.key_blocks[k].path_from_id('value'))
def values(o,k=1):return np.array([pt.co.y for pt in curve(o,k).keyframe_points])
def animate(o,k,v):
 f=curve(o,k)
 assert len(f.keyframe_points)==len(v)
 for pt,x in zip(f.keyframe_points,v):
  pt.co.y=x;pt.interpolation='BEZIER';pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
 f.update()
def newpose(o,name,delta,v):
 k=o.shape_key_add(name=name,from_mix=False)
 put(k.data,xyz(o.data.shape_keys.key_blocks[0].data)+delta)
 for n,x in enumerate(v,1):
  k.value=x;k.keyframe_insert('value',frame=n)
 animate(o,-1,v)
def material():
 m=D.materials['Lacrimal caruncle'];nt=m.node_tree;p=nt.nodes['Principled BSDF']
 def node(t,x,y):
  n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
 def val(n,k,v):n.inputs[k].default_value=v
 def wire(n,k,m,j):nt.links.new(n.outputs[k],m.inputs[j])
 # A moving specular highlight replaces the original baked light pattern.
 edge=node('Attribute',-180,-838);edge.attribute_name='Fornix'
 clear=node('BsdfTransparent',148,-574)
 blend=node('MixShader',430,-79)
 wire(edge,'Fac',blend,0);wire(p,0,blend,1);wire(clear,0,blend,2)
 wire(blend,0,nt.nodes['Material Output'],0)
 # Low frequency return of light under the sheltered nasal fold.
 trans=node('Attribute',-680,-461);trans.attribute_name='Mucosal translucency'
 tint2=node('MixRGB',-290,-516);tint2.blend_type='MULTIPLY'
 val(tint2,0,1.);val(tint2,1,(.366,.212,.162,1.))
 wire(trans,'Fac',tint2,2);wire(tint2,'Color',p,'Emission Color');val(p,'Emission Strength',1.)

 for k,v in [('Roughness',.242),('Specular IOR Level',.42),('Coat Weight',.26),('Coat Roughness',.151),('Subsurface Weight',.28),('Subsurface Scale',.31)]:val(p,k,v)
 col=node('Attribute',-770,285);col.attribute_name='Mucosa'
 uv=node('Attribute',-1110,-63);uv.attribute_name='Fossa UV'
 noise=node('TexNoise',-871,-108);val(noise,'Scale',4.9);val(noise,'Detail',3.2);val(noise,'Roughness',.54);wire(uv,'Vector',noise,'Vector')
 tint=node('MixRGB',-462,213);tint.blend_type='MULTIPLY';val(tint,0,.26);wire(col,'Color',tint,1);wire(noise,'Fac',tint,2);wire(tint,'Color',p,'Base Color')
 bump=node('Bump',-372,-122);val(bump,'Strength',.413);val(bump,'Distance',.032)
 wire(noise,'Fac',bump,'Height');wire(bump,'Normal',p,'Normal');wire(bump,'Normal',p,'Coat Normal')
 # Small return of the catchlight reflected in the wet surface. Driven by view,
 # surface normals and optical roughness instead of stored points on the mesh.
 geom=node('NewGeometry',-1410,-1280)
 refl=node('VectorMath',-1178,-1126);refl.operation='REFLECT'
 wire(geom,'Incoming',refl,0);wire(bump,'Normal',refl,1)
 def lobe(direction,width):
  k=node('VectorMath',-939,-1196);k.operation='DOT_PRODUCT'
  val(k,1,tuple(np.array(direction)/np.linalg.norm(direction)));wire(refl,0,k,0)
  power=node('Math',-718,-1178);power.operation='POWER';power.use_clamp=True
  clamp=node('Math',-720,-1350);clamp.operation='MAXIMUM';val(clamp,1,0.)
  wire(k,'Value',clamp,0);wire(clamp,0,power,0);val(power,1,width)
  return power
 a=lobe((-.865,-.025,.393),97.)
 c=lobe((-.228,-.085,-.928),93.)
 total=node('Math',-517,-1220);total.operation='ADD';wire(a,0,total,0);wire(c,0,total,1)
 contribution=node('MixRGB',-280,-1283);contribution.blend_type='ADD'
 grazing=node('Math',-459,-1441);grazing.operation='MULTIPLY'
 wire(total,0,grazing,0)
 wet=node('Attribute',-882,-1674);wet.attribute_name='Tear return'
 wire(wet,'Fac',grazing,1)
 wire(grazing,0,contribution,0);wire(tint2,'Color',contribution,1)
 val(contribution,2,(1.224,1.121,1.037,1.))
 wire(contribution,'Color',p,'Emission Color')
 m=D.materials['Tear meniscus'];nt=m.node_tree;p=nt.nodes['Principled BSDF']
 val(p,'Roughness',.157);val(p,'Specular IOR Level',.74);val(p,'Coat Weight',.44);val(p,'Coat Roughness',.13)
 val(nt.nodes['Map Range'],'To Max',.245)
 # A softer, vascular fold continues the lash bed at the outer commissure.
 skin=next(x for x in D.materials if x.name.startswith('Complexion'))
 nt=skin.node_tree
 p=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED' and x.inputs['Base Color'].is_linked)
 a=node('Attribute',p.location.x-690,p.location.y+290);a.attribute_name='Canthal tint'
 mix=node('MixRGB',p.location.x-338,p.location.y+287)
 wire(a,'Fac',mix,0);nt.links.new(p.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
 val(mix,2,(.292,.109,.086,1.));wire(mix,0,p,'Base Color')
 lip=node('Attribute',-883,-1284);lip.attribute_name='Lid roll'
 pit=node('Attribute',-611,-1498);pit.attribute_name='Punctum'
 colour=node('MixRGB',-354,-1292);val(colour,2,(.119,.037,.03,1.));wire(pit,'Fac',colour,0);wire(mix,0,colour,1);wire(colour,0,p,'Base Color')
 for i,socket in enumerate(('Roughness','Normal','Coat Normal')):
  r=node('MixRGB',-108-i*320,-1742)
  wire(lip,'Fac',r,0)
  nt.links.new(p.inputs[socket].links[0].from_socket,r.inputs[1])
  if i==0:val(r,2,(.247,.247,.247,1.))
  else:
   r.blend_type='MIX'
   # Vector Mix retains negative components of the world-space normal.
   nt.nodes.remove(r)
   r=node('Mix',-108-i*320,-1742);r.data_type='VECTOR'
   wire(lip,'Fac',r,0)
   nt.links.new(p.inputs[socket].links[0].from_socket,r.inputs[4])
   q=node('NewGeometry',-1201,-2002)
   wire(q,'Normal',r,5)
  wire(r,0 if i==0 else 1,p,socket)
def nose(p):
 # Unfold and lift the nasal canthus as a whole, taper at the bridge and away from the lid.
 x,y,z=p.T
 a=abs(x)
 action=G((a-16.88)/3.594)*G((y+3.21)/4.11)
 dy=(.778+.067*np.sign(x))*action+.207*G((a-17.1)/1.03)*G((y+4.07)/.912)
 dx=np.sign(x)*.144*action
 dz=.084*action-.097*G((y+4.81+.135*(a-17.3))/.285)*G((a-18.52)/2.64)
 return np.stack((dx,dy,dz),axis=1)
def outside(p,side,isUpper,closed):
 x,y,z=p.T
 a=x*side
 t=sm((a-40.15)/2.97)*sm((45.38-a)/1.75)
 # Extend the tiny fold towards the tail, eliminating the right-angle notch.
 q=(y+3.08-.152*(a-43.74))
 line=sm((a-43.2)/.75)*sm((48.65-a)/3.75)
 dz=line*(-.221*G(q/.193)+.123*G((q+.54)/.419)+.065*G((q-.43)/.45))
 dz+=.091*sm((a-41.74)/1.19)*sm((45.6-a)/1.76)*G((q+.86)/.76)
 if isUpper or closed:return np.stack((0*x,0*y,dz),axis=1)
 h=t*sm((-3.039-y)/1.896)*G((y+4.57)/2.96)
 return np.stack((-.625*side*h,.263*h,dz+.095*h),axis=1)
def arcLift(x):
 u=abs(x)-31.5
 return 1.194*G((u+.81)/6.88)+.107*G((u-.3)/8.74)
def reshape(o,side,upper,motion):
 mesh=o.data;ks=mesh.shape_keys
 hair=o.name.startswith('Lashes.')
 film=o.name.startswith('Lacrimal')
 skin=o.name.startswith(('Left |','Right |'))
 fuzz=o.name.startswith('Vellus')
 count=o.get('strand_count')
 data=[]
 for j,key in enumerate(ks.key_blocks):
  p=xyz(key.data)
  if hair:
   g=p.reshape(count,-1,6,3)
   r=g[:,0].mean(axis=1)
   if j==0:
    length=.21+.79*sm((abs(r[:,0])-18.79)/3.78)
    length*=1.-.194*sm((abs(r[:,0])-40.87)/2.36)
   g[:]=r[:,None,None,:]+(g-r[:,None,None,:])*length[:,None,None,None]
   g+=(outside(r,side,upper,j==1)+nose(r))[:,None,None,:]
  else:p+=outside(p,side,upper,j==1)+nose(p)
  if skin:
   g=p.reshape(424,690,3)
   a=abs(g[:,:,0])
   d=abs(g[:,:,1]-g[0:1,:,1])
   g[:,:,2]+=.13*G((a-17.21)/1.2)*G((d-.191)/.232)
   if not upper:
    g[:,:,2]+=(.037 if j==1 else .145)*G((a-18.645)/1.31)*G((d-.064)/.411)
   lac=a-(16.36 if side>0 else 15.24)
   soft=G((lac-1.15)/2.246)*G(d/.965)*sm((lac+.071)/.76)
   front=G((lac-.458)/1.071)*G(d/1.45)
   # Curve the inner seam back towards the nose rather than ending at an acute angle.
   g[:,:,0]+=side*(.383+.135*(side<0))*front
   g[:,:,2]+=.113*front*G((d-.38)/.571)
   # Roll the inner lip into the wet area and break up the sharp corner.
   g[:,:,2]+=.060*soft*G((d-.174)/.29)-.035*soft*G(d/.123)
   if j!=1:
    g[:,:,1]+=(-1 if upper else 1)*(.048+.025*(side<0))*G((lac-.16)/.396)*sm((lac+.18)/.418)*G(d/1.021)
    if not upper:g[:,:,1]+=.059*G((lac-1.692)/1.238)*G(d/1.19)*sm(lac/.63)
    g[:,:,2]+=.078*soft
   if side<0:
    # Lift the tip but let the lower lid descend a little sooner. Preserve
    # a small, convex nasal mound opposite the upper marginal overhang.
    g[:,:,1]+=(.363*G((lac-.392)/1.483)-.096*G((lac-2.51)/1.23))*G(d/2.54)
    if not upper and j!=1:
     g[:,:,1]-=(.199*G((lac-2.172)/.96)+.135*G((lac-.848)/.642))*sm(lac/.474)*G(d/1.453)
    g[:,:,2]-=.072*G((lac-1.36)/1.22)*G((d-.14)/.518)
   if not upper:
    r2=((a-(20.441 if side>0 else 19.931))/.256)**2+((d-.146)/.13)**2
    g[:,:,2]+=.056*np.exp(-r2*.47)-.072*np.exp(-r2*2.16)
   if j!=1:
    g[:,:,1]+=(-1 if upper else 1)*.116*G((a-17.645)/1.13)*G(d/1.1)
  if not j:put(mesh.vertices,p)
  put(key.data,p)
  if j<2:data.append(p)
 if skin:
  a=data[0].reshape(424,690,3)
  x=abs(a[:,:,0]);gap=abs(a[:,:,1]-a[0:1,:,1])
  pigment=sm((x-38.85)/3.35)*sm((45.7-x)/2.6)*G(gap/.544)*(.604 if upper else .646)
  pigment+=.489*G((x-17.68)/2.83)*G(gap/.365)
  roll=.442*sm((x-(16.13 if side>0 else 14.99))/.981)*sm((24.53-x)/4.2)*G((gap-.065)/.279)
  pit=0*x if upper else G((x-(20.441 if side>0 else 19.931))/.122)*G((gap-.145)/.074)
  put(mesh.attributes.new('Lid roll','FLOAT','POINT').data,roll,'value')
  put(mesh.attributes.new('Punctum','FLOAT','POINT').data,pit,'value')
  put(mesh.attributes.new('Canthal tint','FLOAT','POINT').data,pigment,'value')
 if film and not upper:
  a=mesh.attributes['Fluid reflection'].data
  strength=np.empty(len(a),'f');a.foreach_get('value',strength)
  put(a,strength*.316,'value')
 if upper:
  cen=data[0];delta=np.zeros_like(cen)
  if hair:
   a,c=[e.reshape(count,-1,6,3).mean(axis=2) for e in data]
   # Keep the shaft length as the fans rotate through their intermediate pose.
   left,right=np.diff(a,axis=1),np.diff(c,axis=1)
   norm=lambda q:np.linalg.norm(q,axis=2,keepdims=True)
   bis=(left+right)*.5
   excess=bis*((norm(left)+norm(right))/(2*np.maximum(norm(bis),1.e-6))-1)
   temp=np.zeros_like(a);temp[:,1:]=np.cumsum(excess,axis=1)*.947
   temp[:,:,2]+=arcLift(a[:,0,0])[:,None]
   delta.reshape(count,-1,6,3)[:]=temp[:,:,None,:]
  elif film:delta[:,2]=arcLift(cen[:,0])
  elif skin:
   g=cen.reshape(424,690,3);depth=g[:,:,1]-g[0:1,:,1]
   delta[:,2]=(arcLift(g[:,:,0])*(1.-sm((depth-1.03)/4.71))).ravel()
  elif fuzz:
   d=cen[:,1]-5+.045*(abs(cen[:,0])-31.5)**2
   delta[:,2]=arcLift(cen[:,0])*(1.-sm((d-.75)/4.6))
  if not fuzz:newpose(o,'Lid travel | corneal arc',delta,motion)
 mesh.update()
def side_rig(side):
 suffix='R' if side>0 else 'L'
 label='Right | ' if side>0 else 'Left | '
 U=s.objects[label+'Brow and upper eyelid'];L=s.objects[label+'Infraorbital and cheek']
 T=s.objects['Caruncle.001' if side>0 else 'Caruncle']
 u,l=values(U),values(L)
 oldl=l.copy()
 u[26:40]=np.array([.077,.08,.136,.402,.812,1,.936,.704,.469,.301,.206,.15,.13,.126])+(side-1)*np.array([.006,.006,.003,-.008,-.007,0,.004,.006,.005,.007,.007,.007,.007,.007])
 l[26:40]=np.array([.061,.061,.094,.28,.697,1,.987,.828,.546,.306,.168,.098,.073,.071])+(1-side)*np.array([.008,.008,.007,.003,.004,0,0,.003,.005,.006,.006,.007,.007,.007])
 # Release the pad after the upper lid has started rising.
 lowcurves=[]
 for i in ('Lower lid | elevation','Lower lid | temporal arc'):
  w=values(L,i)
  env=np.interp(np.arange(26,40),[26,31,39],[w[26]/(1-sm((oldl[26]-.057)/.841)),w[38]*1.12,w[39]/(1-sm((oldl[39]-.057)/.841))])
  w[26:40]=env*(1.-sm((l[26:40]-.057)/.841))
  lowcurves.append(w)
 c=np.clip((u-.092)/.908,0.,1.)
 travel=4*c*(1-c)*sm((u-.098)/.12)
 for upper,skin,lash,wet in [(True,U,'Upper','Lacrimal film.002' if side>0 else 'Lacrimal film'),(False,L,'Lower','Lacrimal film.003' if side>0 else 'Lacrimal film.001')]:
  for o in [skin,s.objects['Lashes.'+lash+'.'+suffix],s.objects[wet]]:
   animate(o,1,u if upper else l)
   if not upper:
    for j,v in enumerate(lowcurves):animate(o,['Lower lid | elevation','Lower lid | temporal arc'][j],v)
   reshape(o,side,upper,travel)
   if o!=L:slide(o,L,side,upper)
   if not upper and o.name.startswith("Lacrimal"):relax(o,newpose)
  if not upper:slide(L,L,side,False)
 sculpt(T,U,L,side,u,l,newpose)
 commissure(side,U,L,u,l)
def commissure(side,U,L,u,l):
 # Continuation of the conjunctiva beneath the outer commissure. The central
 # arc is recessed and the two edges end behind the eyelid margin.
 body=D.meshes.new('Canthal web')
 obj=D.objects.new('Canthus | temporal fold '+('R' if side>0 else 'L'),body)
 s.collection.objects.link(obj)
 obj.parent=U.parent;obj.matrix_parent_inverse=U.matrix_parent_inverse.copy()
 obj.matrix_basis=U.matrix_basis.copy()
 X,Y=64,29
 f,v=np.meshgrid(np.linspace(0,1,X),np.linspace(0,1,Y))
 # The outer web recedes beneath the lid on both ends.
 j=385.+f*45.5
 def pts(skin,idx):
  row=xyz(skin.data.shape_keys.key_blocks[idx].data)[:690]
  return np.stack([np.interp(j,np.arange(690),col) for col in row.T],axis=-1)
 def profile(i):
  a=pts(L,i);b=pts(U,i)
  p=a+(b-a)*(v[:,:,None]*1.12-.06)
  z=p[:,:,2]
  dome=G((v-.411)/.416)
  z-=.092+.052*(1.-dome)+1.98*(1.-sm((f-.472+.106*(1.-dome)+.061*v)/.487))+.38*sm((f-.86)/.147)
  z+=.037*G((v-.207)/.136)*G((f-.78)/.225)
  if i==1:z-=.34
  return p
 p=profile(0)
 faces=[]
 for iy in range(Y-1):
  for ix in range(X-1):
   k=iy*X+ix;row=(k,k+1,k+1+X,k+X)
   faces.append(row if side>0 else row[::-1])
 body.from_pydata(p.reshape(-1,3).tolist(),[],faces)
 body.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype='?'))
 body.update()
 mat=D.materials.get('Canthal veil')
 if mat is None:
  mat=D.materials.new('Canthal veil');mat.use_nodes=True
  nt=mat.node_tree;pr=nt.nodes['Principled BSDF']
  pr.inputs['Base Color'].default_value=(.243,.101,.079,1.)
  pr.inputs['Roughness'].default_value=.261
  pr.inputs['Coat Weight'].default_value=.215
  pr.inputs['Coat Roughness'].default_value=.159
  pr.inputs['Subsurface Weight'].default_value=.331
  pr.inputs['Subsurface Scale'].default_value=.285
 body.materials.append(mat)
 obj.shape_key_add(name='Rest')
 newpose(obj,'Contact',profile(1).reshape(-1,3)-p.reshape(-1,3),.58*u+.42*l)
 for sidekey in ('Lower lid | elevation','Lower lid | temporal arc'):
  d=(pts(L,sidekey)-pts(L,0))*(1-v[:,:,None])
  newpose(obj,sidekey,d.reshape(-1,3),values(L,sidekey))
def sclera():
 for o in s.objects:
  if not o.name.startswith('Cornea |'):continue
  m=o.data
  x,y,z=xyz(m.vertices).T
  x=x*np.sign(o.location.x)
  c=m.color_attributes['Tissue'].data
  col=np.empty((len(c),4),'f');c.foreach_get('color',col.ravel())
  a=G((x+11.128-.19*np.cos(1.71*y))/1.96)*G((y+1.88)/3.936)
  col[:,:3]+=a[:,None]*np.array([.612,.509,.477])
  if o.location.x<0:
   # The far nasal sclera faces the softbox. Feather it into a half-tone
   # under the orbital rim rather than overexposing the limbal fold.
   q=sm((-x-8.16)/3.02)*G((y+1.76)/4.106)
   col[:,:3]*=1.-q[:,None]*np.array([.552,.591,.605])
  fold=G((x+11.19+.23*np.sin(1.61*y))/.406)*G((y+1.79)/1.92)
  col[:,:3]+=fold[:,None]*np.array([.066,.011,.003])
  col[:,:3]+=G((x-11.04)/1.58)[:,None]*np.array([.068,.026,.018])
  put(c,col,'color')
  m.update()
def prefs():
 cycles=b.context.preferences.addons['cycles'].preferences
 cycles.compute_device_type='OPTIX';cycles.get_devices()
 for dv in cycles.devices:dv.use=dv.type=='OPTIX'
 s.cycles.device='GPU';s.cycles.denoising_use_gpu=True
 s.render.use_persistent_data=True
 s.render.resolution_percentage=100
 s.render.use_motion_blur=True
 s.render.motion_blur_shutter=.0
 for o in s.objects:
  if o.type=='MESH':
   o.cycles.use_deform_motion=o.name.startswith(('Left |','Right |','Lacrimal','Caruncle','Canthus |','Lashes','Iris','Cornea'))
   o.cycles.motion_steps=1
 for blink in (32,178,290):
  for dt,w in [(-5,.0),(-4,.066),(-3,.23),(-2,.242),(-1,.259),(0,.196),(1,.223),(2,.27),(4,.232),(6,.12),(8,.0)]:
   s.render.motion_blur_shutter=w;s.render.keyframe_insert('motion_blur_shutter',frame=blink+dt)
 for n in (1,360):
  s.render.motion_blur_shutter=0.;s.render.keyframe_insert('motion_blur_shutter',frame=n)
 s.frame_set(1)
def trial():
 tag=args[args.index('proof')+1]
 for frame in map(int,args[args.index('proof')+2:]):
  s.frame_set(frame)
  s.render.use_motion_blur='still' not in args and s.render.motion_blur_shutter>.02
  s.cycles.samples=32 if s.render.use_motion_blur else 28
  s.render.use_border=True;s.render.use_crop_to_border=True
  s.render.border_min_x=.60;s.render.border_max_x=.955
  s.render.border_min_y=.174;s.render.border_max_y=.646
  if 'wide' in args:s.render.border_min_x=.072
  if 'detail' in args:s.render.resolution_percentage=191
  if 'pair' in args:
   s.render.resolution_percentage=209
   s.render.border_min_x=.302;s.render.border_max_x=.754
   s.render.border_min_y=.289;s.render.border_max_y=.45
  if 'left' in args:
   s.render.resolution_percentage=205
   s.render.border_min_x=.302;s.render.border_max_x=.45
   s.render.border_min_y=.21;s.render.border_max_y=.449
  if 'duct' in args:
   s.render.resolution_percentage=242
   s.render.border_min_x=.615;s.render.border_max_x=.763
   s.render.border_min_y=.253;s.render.border_max_y=.47
  s.render.filepath=str(root/'test'/(tag+str(frame)+'.png'))
  b.ops.render.render(write_still=True)
  print('TEST',frame,flush=True)
material()
sclera()
for side in [-1,1]:side_rig(side)
prefs()
s.frame_set(1)
s.name='Portrait IX.2 | blink and canthi'
if 'save' in args:
 s.cycles.samples=24
 s.render.filepath='//frames/cg_'
 b.context.preferences.filepaths.save_version=0
 for im in D.images:
  if im.source=='FILE' and im.packed_file:im.filepath='//maps/'+Path(im.filepath).name
 b.ops.wm.save_as_mainfile(filepath=str(root/'Portrait_IX_2.blend'),compress=True)
if 'proof' in args:trial()
