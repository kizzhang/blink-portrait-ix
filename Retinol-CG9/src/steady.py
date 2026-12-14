"""Optional temporal pass for the Cycles sequence. Run in Blender with an OpenCV abi3 wheel.
Only full 3D camera renders are used. The target's time and geometry never change.
"""
import os,sys,time,numpy as np
from pathlib import Path
from functools import lru_cache
import bpy
base=Path(__file__).resolve().parent.parent
os.chdir(base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'modules' in args:sys.path.append(args[args.index('modules')+1])
import cv2 as cv
cv.setNumThreads(2)
(base/'clean').mkdir(exist_ok=True)
h,w=1080,1920
xx,yy=np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f'))
def smooth(x):
 x=np.clip(x,0,1)
 return x*x*(3-2*x)
def eye(x,y,a,b):
 return smooth((1.27-((xx-x)/a)**2-((yy-y)/b)**2)/.59)
eyes=np.maximum(eye(482,668,425,267),eye(1478,632,405,260))
skin=1.-eyes
flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
flow.setFinestScale(0)
flow.setPatchStride(4)
flow.setVariationalRefinementIterations(3)
@lru_cache(maxsize=10)
def get(n):
 src=base/'frames'/('cg_%04d.png'%n)
 for _ in range(1200):
  try:
   with src.open('rb') as f:
    f.seek(-8,2)
    if f.read(4)==b'IEND':break
  except (ValueError,OSError):pass
  time.sleep(.5)
 else:raise TimeoutError(str(src))
 im=cv.imread(str(src))
 y=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 g=cv.GaussianBlur(cv.resize(y,(w//2,h//2),interpolation=cv.INTER_AREA),(5,5),.96)
 return im,y,g
def align(ref,neighbor):
 im,y,g=neighbor
 field=flow.calc(ref,g,None)
 field=cv.GaussianBlur(field,(17,17),3.4)*2.
 field=cv.resize(field,(w,h),interpolation=cv.INTER_LINEAR)
 return cv.remap(im,xx+field[:,:,0],yy+field[:,:,1],cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT101)
def steady(n,last):
 im,y,ref=get(n)
 target=im.astype('f')
 weights=np.ones_like(y,dtype='f')
 sumw=target.copy()
 # Suppress only fluctuations within a locally plausible interval. Make the
 # acceptance stricter over the iris, sclera, lid edge and catchlight.
 local=cv.GaussianBlur(y,(19,19),4.).astype('f')
 tolerance=(6.4+.066*local)*(1.-.24*eyes)
 for dt in [-1,1,-2,2,-3,3]:
  j=n+dt
  if not 1<=j<=last:continue
  nei=align(ref,get(j))
  dy=cv.absdiff(cv.cvtColor(nei,cv.COLOR_BGR2GRAY),y).astype('f')
  err=cv.boxFilter(dy,-1,(11,11))
  vote=[0,.94,.75,.46][abs(dt)]/(1+(err/tolerance)**4)
  vote*=1./(1.+(dy/(3.4*tolerance))**4)
  # Keep original eyelids, lashes and iris during occlusion and saccades.
  if any(min(j,n)<=b and max(j,n)>=a for a,b in [(28,39),(66,75),(88,97),(174,187),(286,299)]):
   vote*=skin
  sumw+=nei*vote[:,:,None]
  weights+=vote
 delta=sumw/weights[:,:,None]-target
 result=(target+np.clip(delta,-24.,24.)+.5).clip(0,255).astype(np.uint8)
 dst=base/'clean'/('cg_%04d.png'%n)
 assert cv.imwrite(str(dst),result,[cv.IMWRITE_PNG_COMPRESSION,2])
start,end=map(int,args[:2]) if args else (1,144)
for i in range(start,end+1):
 t=time.time()
 steady(i,end)
 print('TEMPORAL',i,round(time.time()-t,3),flush=True)
