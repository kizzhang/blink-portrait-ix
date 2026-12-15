"""An independent, lid-fitted caruncle, lacrimal lake and semilunar fold.
Head-space units are millimetres. No external assets or UV images required.
"""
import numpy as np,bpy as b
def sm(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def G(x):return np.exp(-x*x)
def coords(o,i):
 key=o.data.shape_keys.key_blocks[i].data
 p=np.empty((len(key),3),'f');key.foreach_get('co',p.ravel())
 return p
def field(m,name,kind,data):
 att=m.attributes.new(name,kind,'POINT')
 att.data.foreach_set({'FLOAT':'value','FLOAT_COLOR':'color','FLOAT_VECTOR':'vector'}[kind],np.ascontiguousarray(data,'f').ravel())
def sculpt(T,U,L,side,u,l,newpose):
 M=b.data.meshes.new('Canthus | lake, caruncle and plica '+('R' if side==1 else 'L'))
 mat=T.active_material
 n,h=178,87
 f,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,h))
 def margin(o,i,x):
  a=coords(o,i)[119:240]
  return tuple(np.interp(x,side*a[:,0],t) for t in a[:,1:].T)
 left=int(side<0)
 x0=16.324-1.127*left
 x=x0+f*(22.09-x0)
 lo,lz=margin(L,0,x)
 hi,hz=margin(U,0,x)
 # Bury both borders under the lid rolls. The tear lake recedes up into the
 # fornix, while the nasal pad projects forwards just below the centre.
 y=lo-.29+v*(np.maximum(hi-lo,.025)+.58)
 t=(y-lo)/np.maximum(.55,hi-lo)
 a=x-x0
 depth=(1-sm((t-.08)/.85))*lz+sm((t-.08)/.85)*hz
 d=x-(19.12-.253*left+.22*(y+1.85)**2+.051*np.sin(4.3*y+side))
 lobex=a-(1.579+.29*left-.089*np.sin(4*t+.2)+.059*np.sin(6.3*y))
 lobe=G(lobex/(.778+.12*left))*G((t-.394+.042*np.sin(a*3.5))/.404)
 w=sm((y-lo+.12)/.52)*sm((hi-y+.101)/.49)
 z=depth-.074-.351*sm((d+1.)/1.97)+.452*lobe
 z+=w*(.058*np.sin(5.6*a+2*y)+.028*np.sin(10*y-4.41*a+.8*side)+.016*np.sin(13.1*a+5.6*y))
 z+=.073*G((t-.269-.033*np.sin(5.3*a))/.115)*G((a-1.156)/.758)
 z+=.085*G((t-.604-.047*np.cos(4.3*a))/.193)*G((a-1.45)/.473)
 z+=.086*G((a-1.709-.104*left)/.33)*G((y+2.273-.15*left)/.296)
 z+=.042*G((a-1.242)/.263)*G((y+2.348)/.136)
 z-=.113*G((d+.354)/.182)*G((y+1.88)/1.33)
 z+=.175*G((d-.118)/.311)*G((y+1.85)/1.54)
 # Surface of the actual nasal globe, a local third-order fit. A smooth
 # maximum makes the thin temporal veil approach it at a grazing angle.
 dx=x-20;dy=y+2
 globe=-7.563+1.326*dx+.229*dy-.002*dx*dx-.055*dy*dy+.018*dx*dy-.005*dx**3-.001*dx*dx*dy-.004*dx*dy*dy
 ramp=sm((x-19.06)/1.86)
 z-=.534*ramp
 z=.5*(z+globe+.067+np.hypot(z-globe-.067,.273))
 z-=.185*(1.-w)*sm((20.71-x)/1.063)+.136*(1-sm(a/.542))
 # A shallow, irregular fluid meniscus where the lamella touches the lower lid.
 m=y-lo-.081-.042*np.sin(a*5.19-.82*side)
 z+=.124*G((a-.883)/.456)*G((t-.42)/.41)+.081*G(m/.133)*G((a-1.89)/1.26)
 z+=.018*G((m-.077)/.079)*np.sin(8.5*a+side)
 p=np.stack((x*side,y,z),axis=2)
 idx=np.arange(n*h).reshape(h,n)[:-1,:-1].ravel()
 faces=np.stack((idx,idx+1,idx+1+n,idx+n),axis=1)
 if side<0:faces=faces[:,::-1]
 M.from_pydata(p.reshape(-1,3).tolist(),[],faces.tolist())
 M.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype='?'))
 M.materials.append(mat)
 old=T.data;T.data=M
 if not old.users:b.data.meshes.remove(old)
 # Capillaries are defined on material coordinates and remain registered
 # through the blink. A buried branch subdivides near the semilunar fold.
 tissue=sm((d+.83)/2.36)
 fold=G((d-.14)/.29)*G((t-.51)/.41)
 furrow=G((d+.318)/.152)*G((t-.55)/.456)
 blood=G((y+2.195-.268*(a-2)+.047*np.sin(7*a+.19*side)+.028*np.cos(16*a))/.036)*G((a-3.3)/1.06)
 blood+=.65*G((y+2.12-.64*(a-2.445)-.062*np.sin(10.5*a))/.033)*G((a-2.88)/.61)
 blood+=.57*G((t-.2-.21*a+.045*np.sin(14.4*a))/.041)*G((a-1.45)/.369)
 rgb=np.array([.414,.181,.137])+(np.array([.506,.29,.253])-[.414,.181,.137])*tissue[:,:,None]
 rgb*=1+(.151*lobe+.117*fold-.234*furrow-.11*G((a-.26)/.639)+.039*np.sin(4.4*a-7.21*y)*w)[:,:,None]
 rgb*=1.-furrow[:,:,None]*np.array([0.,.121,.094])
 rgb*=1.-sm((t-.46)/.37)[:,:,None]*np.array([.072,.141,.111])
 rgb*=1.-blood[:,:,None]*np.array([.087,.262,.217])
 if left:rgb*=1.16
 field(M,'Mucosa','FLOAT_COLOR',np.dstack((rgb,np.ones_like(f))))
 field(M,'Fossa UV','FLOAT_VECTOR',np.dstack((a,.85*y,.03*a)))
 veil=sm((x-18.53-.123*(y+1.73)**2+.181*left+.05*np.sin(4*y+side))/2.417)
 field(M,'Fornix','FLOAT',np.maximum(veil,sm((x-21.34)/.58)))
 field(M,'Tear return','FLOAT',(.081+1.624*lobe+.18*G((m-.012)/.159))*sm((a-.19)/.47))
 field(M,'Mucosal translucency','FLOAT',.070+.065*G((a-.786)/.648)*G((t-.199)/.415)+.034*G((t-.781)/.205)+.154*G((a-1.9)/1.63)*G((t-.45)/.506)+tissue*(.168+.315*left)+.032*left)
 M.update()
 T.visible_shadow=False
 T.shape_key_add(name='Neutral')
 zlo,lz=margin(L,1,x);zhi,hz=margin(U,1,x)
 pc=np.stack((x*side,zlo*(1-v)+zhi*v+.033*(v-.5),np.minimum(lz,hz)-.214-.147*(1-w)-.65*sm((a-2.11)/1.15)),axis=2)
 newpose(T,'Close',(pc-p).reshape(-1,3),.776*u+.224*l)
