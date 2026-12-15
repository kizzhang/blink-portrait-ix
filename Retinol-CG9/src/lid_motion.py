"""Local closure correction and a small relaxing tear-meniscus profile."""
import numpy as np
from canthus import sm,G,coords
def setkey(o,k,p):
 o.data.shape_keys.key_blocks[k].data.foreach_set('co',np.ascontiguousarray(p,'f').ravel())
def slide(o,L,side,upper):
 # Same displacement field on both margins and tear films. The shafts
 # inherit the root transform so the blink does not shrink individual hairs.
 hair=o.name.startswith('Lashes.')
 q=coords(o,1)
 if hair:
  strands=q.reshape(o['strand_count'],-1,6,3)
  p=strands[:,0].mean(axis=1)
 else:p=q
 x,y,z=p.T
 r=abs(x)
 edge=coords(L,1)[117:438]
 dist=np.abs(y-np.interp(r,abs(edge[:,0]),edge[:,1]))
 a=sm((r-18.65)/9.)*sm((43.37-r)/8.34)*(1-sm((dist-.16)/(7.53 if upper else 6.78)))
 dx=-.719*a*(1-.132*G((r-37.46)/3.36))
 dy=-.536*a*(1-.066*side)
 # Move along the local tangent to the eye, fading outside of the lid base.
 dz=-((r-31.5+.5*dx)*dx+(y+.5*dy)*dy)/np.sqrt(np.maximum(52,149.-(r-31.5)**2-y**2))
 dz+=.105*a*G((r-31.5)/6.9)
 delta=np.column_stack([side*dx,dy,dz])
 if hair:strands+=delta[:,None,None,:]
 else:q+=delta
 setkey(o,1,q)
 o.data.update()
def relax(o,newpose):
 p=coords(o,0).reshape(20,461,3)
 w=p[:,:,1:].astype('d')
 # Circumcircle per strip. Fit to the measured positions of both edges
 # and the middle. Leave endpoints fixed and suppress ill-conditioned arcs.
 a=w[0];b=w[10];c=w[-1]
 A=np.stack([b-a,c-a],axis=1);d=np.sum(A*A,axis=2)*.5
 ctr=a+(np.linalg.pinv(A)@d[:,:,None])[:,:,0]
 norm=lambda a:np.linalg.norm(a,axis=-1,keepdims=True)
 angular=w-ctr
 offset=angular*(norm(a-ctr)/np.maximum(norm(angular),.00001)-1.)
 r=np.abs(p[0,:,0])
 influence=.80*sm((r-18.21)/5.36)*sm((42.61-r)/4.96)
 offset*=influence[None,:,None]
 delta=np.zeros_like(p)
 delta[:,:,1:]=offset*np.minimum(1,.011/np.maximum(norm(offset),1.e-6))
 time=np.arange(1,361)
 span=np.zeros(360)
 for f in [32,178,290]:span+=sm((time-f+.1)/3.7)*(1-sm((time-f-5)/18.1))
 newpose(o,'Meniscus | relaxation',delta.reshape(-1,3),span)
