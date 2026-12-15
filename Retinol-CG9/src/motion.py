"""Read-only motion checks. Gracefully handle sub-pixel motion inside low contrast hair."""
from pathlib import Path
import numpy as np,cv2 as cv,sys,json
cv.setNumThreads(2)
def read_frames(p,N):
 if Path(p).is_dir():
  for k in range(1,N+1):
   yield cv.imread(str(Path(p)/('cg_%04d.png'%k)),cv.IMREAD_GRAYSCALE)
 else:
  cap=cv.VideoCapture(p)
  for k in range(1,N+1):
   ok,im=cap.read();assert ok
   yield cv.cvtColor(im,cv.COLOR_BGR2GRAY)
  cap.release()
def check(p,N):
 names=['L curls','L hairline','L temple','R fringe','R temple','R orbital rim','R iris highlight']
 points=np.float32([[66,106],[121,172],[136,275],[1865,93],[1879,269],[1792,462],[1515,613]])
 a=None;all_mad=[]
 for b in read_frames(p,N):
  if a is not None:
   pts,ok,err=cv.calcOpticalFlowPyrLK(a,b,points,None,winSize=(69,69),maxLevel=2,criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,22,.001))
   vals=[]
   for x,q,s in zip(points,pts,ok):
    if not s[0] or np.linalg.norm(q-x)>10:
     vals.append(np.nan);continue
    px=cv.getRectSubPix(a,(51,51),tuple(x),patchType=cv.CV_32F)
    py=cv.getRectSubPix(b,(51,51),tuple(q),patchType=cv.CV_32F)
    vals.append(float(abs(px-py).mean()))
   all_mad.append(vals)
  a=b
 a=np.asarray(all_mad)
 report={'median':dict(zip(names,np.round(np.nanmedian(a,axis=0),3))),'p95':dict(zip(names,np.round(np.nanpercentile(a,95,axis=0),3)))}
 print(p, list(zip(names,map(float,np.round(np.nanmedian(a,axis=0),2)))))
 return report
N=int(sys.argv[1])
out={p:check(p,N) for p in sys.argv[2:]}
Path('test/hair_'+str(N)+'.json').write_text(json.dumps(out,indent=2))
