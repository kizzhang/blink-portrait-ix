"""Review reel. Compare actual Cycles plates at the same frame indices, with no optical interpolation."""
import cv2 as cv, numpy as np, skia as sk,os,sys,subprocess
from pathlib import Path
from functools import lru_cache
root=Path(__file__).resolve().parent.parent
os.chdir(root)
cv.setNumThreads(1)
dest=root/'delivery';dest.mkdir(exist_ok=True)
W,H=1920,1080
def face(f):return sk.Typeface.MakeFromFile('C:/Windows/Fonts/'+f)
zh=face('msyh.ttc')
latin=face('GOTHICB.TTF')
ser=face('BASKVILL.TTF')
ink=0xfff4e9dc
accent=0xfff1ba87
stone=0xffc0bbb6
paper=np.full((H,W,4),255,np.uint8)
surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.Make(W,H,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType),paper)
g=surf.getCanvas()
def text(x,y,line,font,size,color,spread=0,align='left'):
 f=sk.Font(font,size)
 f.setSubpixel(True)
 f.setHinting(sk.FontHinting.kNone)
 p=sk.Paint(Color=color,AntiAlias=True)
 if align=='right':x-=sum(f.measureText(c)+spread for c in line)-spread
 for c in line:
  g.drawString(c,x,y,f,p);x+=f.measureText(c)+spread
def rule(x,y,X,Y,col,w):g.drawLine(x,y,X,Y,sk.Paint(Color=col,AntiAlias=True,StrokeWidth=w))
complete=all((base/'optics'/('cg_%04d.png'%n)).is_file() for base in (root,root.parent/'Retinol-CG9.1') for n in range(1,61))
@lru_cache(10)
def plate(n,new):
 f=(root if new else root.parent/'Retinol-CG9.1')/'optics'/('cg_%04d.png'%n)
 if complete:im=cv.imread(str(f))
 else:
  # The offline review kit includes the two portrait movies. Prefer PNGs
  # when both full sequences are available to avoid a change of source.
  path=(root if new else root.parent/'Retinol-CG9.1')/'delivery'/('Portrait_IX_2.mp4' if new else 'Portrait_IX_1.mp4')
  cap=cv.VideoCapture(str(path))
  cap.set(cv.CAP_PROP_POS_FRAMES,n-1)
  ok,im=cap.read()
  cap.release()
  if not ok:raise FileNotFoundError(f'Extract the review kit first. Missing frame {n} from {path}')
 assert im is not None and im.shape==(1080,1920,3),f
 return im
def box(img,target,source):
 x,y,w,h=target
 cx,cy,sw,sh=source
 assert w*sh==h*sw,(target,source)
 paper[y:y+h,x:x+w,:3]=cv.resize(img[cy:cy+sh,cx:cx+sw],(w,h),interpolation=cv.INTER_LANCZOS4)
def frame(n,slow=False,still=False):
 g.clear(0xff171513)
 for new,x in enumerate((48,972)):
  im=plate(n,new)
  stillfile=root/'delivery/Portrait_IX_2_UHD.png' if new else root.parent/'Retinol-CG9.1/delivery/Portrait_IX_1_UHD.png'
  if still and stillfile.is_file():
   full=cv.imread(str(stillfile))
   assert full.shape==(2160,3840,3)
   def renderbox(target,source):box(full,target,tuple(x*2 for x in source))
  else:
   def renderbox(target,source):box(im,target,source)
  col=accent if new else stone
  rule(x,55,x+29,55,col,3)
  text(x+48,66,('上版','新版')[new],zh,31,col,2)
  text(x+170,68,('IX.1','IX.2')[new],ser,42,ink,2)
  if not still:
   text(x+900,64,('原速','四分之一速')[slow] if not new else 'F %03d'%n,zh if not new else latin,24,col,2,align='right')
  else:
   text(x+900,64,'PORTRAIT   /   BLINK' if not new else 'BLENDER   CYCLES',latin,21,col,3,align='right')
  renderbox((x,98,900,540),(1191,438,650,390))
  for j,(xx,yy) in enumerate([(712,700),(1323,680)]):
   x0=x+j*462
   renderbox((x0,659,438,318),(xx-73,yy-53,146,106))
   text(x0,1029,('画面左侧 · 内眼角','画面右侧 · 内眼角')[j],zh,26,ink,2)
   text(x0+438,1029,'UHD' if still and stillfile.is_file() else '3 ×',latin,22,col,1,align='right')
 if not still:
  t=(n-20)/23 if slow else (n-1)/59
  rule(48,1059,1872,1059,0xff453e36,2)
  rule(48,1059,48+1824*t,1059,accent,2)
 return paper
if __name__=='__main__':
 if 'still' in sys.argv:
  cv.imwrite(str((root/'test'/'draft.jpg') if 'draft' in sys.argv else (dest/'Corners_IX_2.jpg')),frame(1,still=True)[:,:,:3],[1,98])
  raise SystemExit
 name=dest/'Blink_IX_1_vs_IX_2.mp4'
 enc=subprocess.Popen(['ffmpeg','-y','-nostdin','-loglevel','error','-f','rawvideo','-s','1920x1080','-r','24','-pix_fmt','bgra','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','4','-crf','13','-preset','fast','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',str(name)],stdin=subprocess.PIPE)
 for slow in [False,True,False]:
  for n in (range(20,44) if slow else range(1,61)):
   pl=frame(n,slow)
   for repeat in range(4 if slow else 1):enc.stdin.write(memoryview(pl))
 enc.stdin.close()
 assert enc.wait()==0
 print(name)
