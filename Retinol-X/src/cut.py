"""Frame-accurate finishing for BLINK. All pictures come from the two Blender scenes."""
from pathlib import Path
import os,sys,subprocess
import cv2 as cv,numpy as np,skia as sk
os.chdir(Path(__file__).resolve().parent.parent)
for folder in ('delivery','reviews'):Path(folder).mkdir(exist_ok=True)
cv.setNumThreads(2)
W,H=1920,1080
fontdir=Path('C:/Windows/Fonts')
faces=[sk.Typeface.MakeFromFile(str(fontdir / f)) for f in ('BASKVILL.TTF','GOTHICB.TTF')]
def ease(t):
 t=np.clip(t,0,1)
 return t*t*(3-2*t)
def text(c,x,y,label,pt,font,color,a,track):
 f=sk.Font(faces[font],pt)
 f.setSubpixel(True);f.setEdging(sk.Font.Edging.kAntiAlias);f.setHinting(sk.FontHinting.kNone)
 x-=.5*(f.measureText(label)+track*(len(label)-1))
 p=sk.Paint(Color=(int(255*np.clip(a,0.,1.))<<24)+color,AntiAlias=True)
 for ch in label:
  c.drawString(ch,float(x),float(y),f,p);x+=f.measureText(ch)+track
def rule(c,x1,x2,y,alpha,col):
 c.drawLine(x1,y,x2,y,sk.Paint(Color=(int(alpha*255)<<24)+col,AntiAlias=True,StrokeWidth=1.47))
def title(im,t):
 # Fade in over the existing cheek falloff. Do not cover the eyelids.
 au=ease((t-9.32)/.61)*ease((11.82-t)/.32)
 av=ease((t-9.74)/.78)*ease((11.76-t)/.34)
 if au<.001:return im
 ink=cv.cvtColor(im,cv.COLOR_BGR2BGRA)
 surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.Make(W,H,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType),ink)
 c=surf.getCanvas()
 shader=sk.GradientShader.MakeLinear([(0.,787.),(0.,1078.)],[0x00090806,(int(au*98)<<24)+0x090806,(int(au*157)<<24)+0x090806],[0.,.58,1.])
 c.drawRect(sk.Rect.MakeXYWH(0,785,W,295),sk.Paint(Shader=shader))
 lift=15.*(1.-au)
 text(c,960.,933.+lift,'Made in Blender.',94.,0,0xfff7ea,au,.2)
 text(c,960.,991.,'PORTRAIT   IX.2',24.,1,0xf2c48e,av,7.75)
 rule(c,785.-85.*av,785.,982.,av*.79,0xe8bc87)
 rule(c,1135.,1135.+85.*av,982.,av*.79,0xe8bc87)
 return ink[:,:,:3].copy()
def shot(i):
 if i>=216:
  p=Path('hero')/('cg_%04d.png'%(59+i-216))
  if not p.exists():p=Path('../Retinol-CG9/optics')/p.name
 else:p=Path('plates')/('f%03d.png'%i)
 a=cv.imread(str(p))
 assert a is not None and a.shape==(H,W,3),str(p)
 return a
def poster():
 im=title(shot(251),10.63)
 cv.imwrite('reviews/title.jpg',cv.resize(im,(1024,576),interpolation=cv.INTER_AREA),[1,97])
def writer(file,kind):
 cmd=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-s','1920x1080','-r','24','-pix_fmt','bgr24','-i','-','-i','audio/mix.wav','-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-profile:v','high','-level:v','4.1','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-threads','4','-preset','medium' if kind=='social' else 'fast','-crf','15' if kind=='social' else '12','-g','48','-force_key_frames','0,1.5,3,4.5,6,7.5,9,10.5','-c:a','aac','-ar','48000','-b:a','256k','-t','12','-metadata','title=BLINK / Portrait IX.2','-movflags','+faststart']
 if kind=='social':cmd+=['-maxrate','18M','-bufsize','29M']
 return subprocess.Popen(cmd+[file],stdin=subprocess.PIPE)
if __name__=='__main__':
 poster()
 if 'test' in sys.argv:sys.exit(0)
 social=writer('delivery/BLINK_IX_2_X.mp4','social')
 clean=writer('delivery/BLINK_IX_2_clean.mp4','master')
 for i in range(288):
  im=shot(i)
  clean.stdin.write(memoryview(im))
  social.stdin.write(memoryview(title(im,i/24.)))
  if i%36==0:print(i,flush=True)
 for p in (clean,social):p.stdin.close()
 for p in (clean,social):assert p.wait()==0
