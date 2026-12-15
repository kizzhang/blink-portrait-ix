"""AFTERIMAGE / 12.000 second original instrumental and tactile sound design for the BLINK short film.
Run with Python, NumPy, SciPy, PyLoudNorm and SoundFile in any directory.
No external recordings, models or downloads. Repeatable seeded oscillators, modal resonance,
shaped noise and hand-scored events. Every event, reverb and filter wraps across the edit point.
"""
from pathlib import Path
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from scipy.signal import sosfilt,butter,fftconvolve,resample_poly
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
import soundfile as sf
import pyloudnorm as pyln
out=Path(__file__).resolve().parent
sr=48000;dur=12;S=sr*dur; beat=60/80
rng=np.random.default_rng(3145918)
U=rng.uniform
pi=np.pi; tau=2*pi
def T(d):return np.arange(round(d*sr))/sr
def sine(phase):return np.sin(phase*tau)
def hz(note):return 440*2**((note-69)/12)
def flow(x):return np.cumsum(x)/sr
def clip(x):return np.clip(x,0,1)
def sm(x):x=clip(x);return x*x*(3-2*x)
def env(t,a,r,k=1):return sm(t/a)*sm((t[-1]-t)/r)**k
def filt(x,lo=0,hi=0,n=2,loop=False):
 if lo and hi:sos=butter(n,[lo,hi],fs=sr,btype='bandpass',output='sos')
 elif lo:sos=butter(n,lo,fs=sr,btype='highpass',output='sos')
 else:sos=butter(n,hi,fs=sr,btype='lowpass',output='sos')
 return sosfilt(sos,np.concatenate((x[-sr//2:],x)),axis=0)[sr//2:] if loop else sosfilt(sos,x,axis=0)
def rand(t,lo=0,hi=0,n=2):
 x=filt(rng.standard_normal(len(t)),lo,hi,n)
 return x/(1e-8+x.std())
def stereo(x,p=0):
 if x.ndim==1:x=x[:,None]
 return x*np.sqrt([1-p,1+p])[None]
def phase(t,f,vibrato=.0):
 return t*f if vibrato==0 else flow(f*(1+vibrato*sine(t*U(3.9,5.7)+U(-.5,.5))*sm(t/.37)))
def make():return np.zeros((S,2))
pad,glow,lead,echo,keys,drums,low,perc,fx,fxverb,sheen=[make() for _ in range(11)]
def place(bus,t0,x,g=1,p=0,aux=None,send=.0):
 y=stereo(x,p)*g;j=round(t0*sr)%S;z=min(len(x),S-j)
 bus[j:j+z]+=y[:z]
 if z<len(y):bus[:len(y)-z]+=y[z:]
 if aux is not None:place(aux,t0,y,send)
def ir(d,lowcut,hicut,start):
 t=T(d);ir=rand(t,lowcut,hicut,2)*np.exp(-t*6.4/d)*sm((t-start)/.038)
 for k in range(34):
  i=round((start+.001+k*U(.0028,.004))*sr)
  ir[i]+=U(1.7,6.2)*rng.choice([-1,1])*np.exp(-k/22)
 ir=filt(ir,lowcut,hicut)
 return ir/np.linalg.norm(ir)
def reverb(bus,rt,lo=200,hi=5900,start=.024):
 m=bus.mean(axis=1);wet=make()
 for j in (0,1):
  r=ir(rt,lo,hi,start);z=fftconvolve(.58*m+.42*bus[:,j],r)
  wet[:,j]=z[:S];wet[:len(r)-1,j]+=z[S:]
 return wet
def doubler(bus,a=.5625,b=.375,feedback=.25):
 wet=make()
 delay=bus.copy()
 for i in range(4):
  delay=filt(delay[:,::-1],330,4500,2,True)*feedback
  delay[:,0]=np.roll(delay[:,0],round(a*sr))
  delay[:,1]=np.roll(delay[:,1],round(b*sr))
  wet+=delay
 return wet
# Slow hand-detuned partials with evolving band emphasis.
def halo(start,duration,note,level):
 t=T(duration+1.46);f=hz(note)
 for j,p in enumerate([-.72,.51,-.14]):
  pitch=f*2**((U(-4.1,4.1)+.8*sine(.55*t+U(0,1))+1.35*sine(.14*t+U(0,1)))/1200)
  ph=flow(pitch)
  v=0
  for k in range(1,8):
   c=U(.12,.62)
   w=.7+.3*sine(t*U(.11,.49)+c)
   v+=sine(k*ph+U(0,1))*w*[0,1.,.38,.22,.116,.059,.037,.024][k]
  v+=rand(t,1000,3000)*.022
  a=(.76+.24*sine(t*.25+U(0,1)))*env(t,.59,1.36)
  place(pad,start-.45+U(-.15,.06),a*v,.033*level,p,glow,.46)
for start,span,notes in [(0,3,[45,52,56,61,68]),(3,3,[45,52,54,61,66]),(6,3,[47,50,57,61,64]),(9,1.5,[49,52,56,59,66]),(10.5,1.5,[49,53,56,59,64])]:
 for i,n in enumerate(notes):halo(start,span,n,[1.08,1,.87,.65,.34][i])
# A rounded bass wave with folded harmonics for small speakers.
def body(start,d,note,level,glide=.0):
 t=T(d);f=hz(note)
 contour=1+glide*np.exp(-t/.045)+.0006*sine(5*t)
 ph=flow(f*contour)
 w=np.exp(-t/.44);fund=sine(ph+.007*w)
 tone=fund+(.26+.15*w)*sine(2*ph+.055)+(.15+.12*w)*sine(3*ph-.025)+.048*sine(4*ph)
 tone=np.tanh(tone*1.45)*.87
 a=env(t,.038,.144)*(.51+.49*np.exp(-t/.57))
 place(low,start,tone*a,.223*level)
for i,n in enumerate([30,38,35,37]):
 off=i*3
 body(off+.022,1.382,n,1.01,.03)
 body(off+1.477,.81,n,.95,.00)
 body(off+2.22,.51,[37,33,30,44][i],.72,.042)
 body(off+2.755,.25,[32,37,37,32][i],.46,.006)
# Soft struck glass and silk-covered tine. Short, quiet key travel belongs to each note.
def tine(a,n,g=1,p=0,length=1,breath=False):
 f=hz(n);t=T(2.32*length)
 v=0
 for ratio,lev,dec,attack in [(1,1,.305,.0033),(2.001,.41,.182,.001),(3.023,.154,.115,.0005),(4.041,.08,.186,.001),(5.89,.075,.091,.0008),(8.19,.041,.04,.0005)]:
  ph=flow(f*ratio*(1+.008*np.exp(-t/.019)+.0016*sine(t*4.8)*sm(t/.31)))
  ph+=.042*sine(t*f*2.011)*np.exp(-t/.055)
  v+=sine(ph+.01)*lev*env(t,attack,.15)*np.exp(-t/(dec*length))
 v+=.21*sine(t*f*1.0037-.04)*env(t,.034,.37)*np.exp(-t/(.72*length))
 v+=.095*rand(t,2500,9200)*np.exp(-t/.006)*sm(t/.0012)
 v+=.11*rand(t,480,1300)*np.exp(-t/.017)*sm(t/.0006)
 if breath:
  ph=phase(t,f,.0033)
  v+=(.34*sine(ph)+.14*sine(ph*2)+.09*sine(ph*3)+.06*rand(t,660,1800))*np.exp(-t/.61)*env(t,.115,.28)
 v=filt(v,220,6400)
 place(lead,a-.002,v,.134*g,p,echo,.44)
melody=[
 (0,73,1.05,-.05,1.23,1),(.5625,68,.67,.18,.68,0),(1.5,69,.87,-.13,1.25,1),
 (2.25,64,.57,.21,.81,0),(2.8125,68,.31,-.18,.42,0),
 (3.,73,.98,.04,1,0),(3.5625,68,.55,-.21,.6,0),(3.9375,69,.63,.14,.61,0),
 (4.5,78,.84,-.13,1.24,1),(5.25,76,.56,.23,.77,0),(5.8125,73,.4,-.22,.78,0),
 (6.,76,.93,-.03,1.04,1),(6.5625,73,.66,.12,.61,0),(7.5,69,.88,-.15,.98,1),
 (8.25,66,.57,.16,.71,0),(8.8125,69,.39,-.13,.45,0),
 (9.,73,1.,-.1,1.29,1),(9.5625,68,.56,.22,.51,0),(9.9375,71,.68,-.17,.72,0),
 (10.5,68,.81,.09,1.34,1),(11.625,65,.33,-.08,.45,0)]
for a,n,g,p,l,br in melody:tine(a,n,g,p,l,br)
# Muted lower plucks with a bit of fret noise.
def pluck(a,n,g,p):
 t=T(.61);f=hz(n)
 ph=flow(f*(1+.017*np.exp(-t/.024)))
 y=sine(ph)+.48*sine(2*ph+.008)+.31*sine(3.02*ph)+.24*sine(5*ph)+.14*sine(8.03*ph)
 y=y*np.exp(-t/.095)+.15*rand(t,1700,4500)*np.exp(-t/.012)
 y*=env(t,.003,.176)
 place(keys,a,y,g*.051,p,echo,.37)
for i,notes in enumerate([[54,61,64,68],[50,57,64,66],[47,54,61,62],[49,56,61,65]]):
 for a,j,g,p in [(.188,0,.68,-.21),(.379,1,.89,.33),(1.125,2,.63,-.27),(1.319,1,.57,.1),(1.867,0,.77,-.18),(2.059,2,.54,.31),(2.626,3,.64,-.12)]:
  pluck(i*3+a+U(-.004,.006),notes[j],g*(.52 if i==0 else 1.),p)
# Heart and tactile percussion.
def kick(start,level):
 t=T(.51);f=47.4+79*np.exp(-t/.032)+117*np.exp(-t/.006)+8*np.exp(-t/.13)
 a=sm(t/.0012)*np.exp(-t/.113)*sm((.46-t)/.19)
 p=flow(f)
 v=np.tanh(1.47*sine(p)+.19*sine(2.02*p+.034)+.045*sine(3.04*p))*a
 v+=(.108*rand(t,700,1950)+.056*rand(t,2100,5300))*sm(t/.00075)*np.exp(-t/.009)
 place(drums,start,v,.47*level)
def wood(start,level,p):
 t=T(.168);v=.0
 for f,m,d in [(264,.51,.022),(412,.46,.039),(719,.2,.021),(1203,.09,.019),(1860,.064,.03)]:
  v+=m*sine(flow(f*(1.+.12*np.exp(-t/.008))))*np.exp(-t/d)
 v+=rand(t,1600,7200)*(.19*np.exp(-t/.009)+.05*np.exp(-t/.054))
 v+=.233*rand(t,560,1890)*np.exp(-t/.018)
 place(perc,start,v*env(t,.00072,.033),level*.151,p,echo,.26)
 for j in range(4):
  t=T(.082);v=rand(t,U(1300,4100),U(4800,8000))*np.exp(-t/U(.006,.021))*env(t,.001,.023)
  place(perc,start+U(.006,.033),v,.013*level,U(-.64,.64),echo,.25)
def grit(a,g,p,l):
 t=T(.145*l);v=rand(t,5600,15100)*(1.+.51*rand(t,200,560))*env(t,.004,.035)*np.exp(-t/(.026*l))
 place(perc,a,v,.032*g,p,echo,.25)
kicks=[(0,1),(.376,.39),(1.5,.64),(2.625,.33),(3,1),(3.375,.4),(4.5,.9),(5.0625,.48),(5.624,.38),(6,.89),(6.375,.38),(7.5,.96),(8.25,.4),(8.625,.22),(9,1.0),(9.375,.42),(10.5,.79),(11.625,.31)]
for ev in kicks:kick(*ev)
for a,g in [(.75,.42),(2.25,.83),(3.75,.87),(4.3125,.34),(5.25,.99),(5.8125,.25),(6.75,.8),(8.25,.93),(8.827,.27),(9.75,.67),(10.5,.59),(11.25,.3)]:
 wood(a+U(-.003,.003),g,U(-.26,.26))
for i in range(16):
 for q,g,p in [(.185,.27,-.46),(.375,.68,.33),(.57,.33,-.28)]:
  if i in (0,1,2,14,15) and q!=.375:continue
  grit(i*.75+q+U(-.008,.007),g*U(.71,1.12),p,U(.6,1.5))
# Skin rustle and a light sweep. All sounds synthesized, no samples.
def whoosh(a,b,g,lr,lowmid,peak):
 # Broad and aperiodic, like the air moved by silk or fingertips.
 t=T(a+b);u=t/a
 env0=sm(u**1.3)*sm((a+b-t)/b)
 noise=rand(t,0,352)
 ph=flow(lowmid+(peak-lowmid)*sm((u-.24)/1.31))
 x=(sine(ph)*noise*.115+.31*rand(t,3900,10700)*sm(u))*env0
 x+=rand(t,770,4600)*env0*.43
 x+=rand(t,165,920)*env0*.46
 x*=1.+.08*rand(t,16,78)
 pan=np.tanh((u-1)*3)*lr
 return np.column_stack([x*np.sqrt(1.-pan),x*np.sqrt(1.+pan)])*g
for a,b,c,g,p,f0,f1 in [(0,.307,.15,.025,.55,350,1450),(.776,.096,.046,.027,-.25,510,1480),(1.5,.33,.37,.027,.51,290,1640),(3,.43,.32,.021,-.3,570,2700),(4.5,.24,.107,.017,.41,980,4280),(6.,.43,.54,.024,-.63,480,1990),(7.5,.235,.09,.025,.48,470,2600),(9,.87,.36,.032,-.65,460,1400),(10.5,.17,.06,.012,.39,890,2370)]:
 place(fx,a-b,whoosh(b,c,g,p,f0,f1),1.,0,fxverb,.36)
# Hair, lid and dry Foley. A tiny series of contact sounds.
for a,n,g in [(.734,22,.049),(1.446,28,.027),(5.911,46,.023),(7.433,30,.024),(8.924,25,.023),(10.473,11,.022)]:
 for i in range(n):
  t=T(.053);x=rand(t,U(2300,5140),U(5800,9800))*np.exp(-t/U(.002,.011))*env(t,.0008,.018)
  place(fx,a+rng.normal(.0,.043),x,U(.08,.94)*g,U(-.36,.36),fxverb,.24)
# Fine scanning chime across topology and a liquid glissando across the cornea.
for start,span,count,g,water in [(2.947,.77,21,.054,0),(4.324,.178,8,.026,0),(5.96,.71,19,.064,1),(7.34,.16,7,.019,0),(8.966,.49,10,.021,0),(10.49,.25,6,.026,0)]:
 for k in range(count):
  q=(k/count)**1.53
  a=start+q*span
  t=T(.391)
  f=hz(rng.choice([66,69,73,76,80,85])+rng.choice([0,12]))*(1+.0015*rng.normal())
  if water:
   f*=.69
   ph=flow(f*(1+.53*(1-np.exp(-t/.012))))
   y=(sine(ph)+.17*sine(ph*2.5))*np.exp(-t/.028)
  else:
   y=(sine(f*t)+.33*sine(f*2.72*t)+.06*sine(f*4.71*t))*np.exp(-t/U(.022,.091))
  y*=env(t,U(.0009,.003),.062)
  place(fx,a,y,g*(1-.76*q)*U(.21,.91),(-.58+1.16*q)*(-1 if water else 1),fxverb,.78)
# A layer of dark felt grows into the sculpture. Miss the higher notes for a moment.
for a,g,f in [(0,.82,49.),(1.5,.58,55.),(3,.79,73.416),(4.5,.34,73.416),(6,.67,61.735),(7.5,.23,61.735),(9,1.,69.296),(10.5,.22,69.296)]:
 t=T(1.1)
 s1=sine(flow(f*(1+2.71*np.exp(-t/.049)+.11*np.exp(-t/.19))))*np.exp(-t/.234)
 s2=rand(t,160,1270)*np.exp(-t/.047)+rand(t,2700,6700)*np.exp(-t/.021)*.36
 v=(.103*s1+.078*s2)*env(t,.004,.51)
 place(fx,a,v,g,0,fxverb,.53)
# Fine air sparkling above the sound field. Felt hits at the blink and type.
for a,rise,decay,g,fr in [(.775,.022,.061,.63,2270),(1.5,.29,.281,.29,1498),(3.,.054,.67,.54,2945),(6.,.51,.93,.52,1770),(9.,.57,1.34,.47,2750),(10.50,.007,.44,.42,3480)]:
 t=T(rise+decay)
 for side in (-.76,.76):
  x=rand(t,fr,15800)*(.72+.31*rand(t,69,176))
  x*=sm(t/rise)*np.exp(-np.maximum(t-rise,0)*4.77/decay)*env(t,.001,.024)
  place(fx,a-rise,x,.029*g,side,fxverb,.34)
# Gold line draw. A tuned set of bell bowings swells to its highest note.
for a,f,g in [(1.5,hz(69),.51),(3,hz(73),.76),(4.5,hz(78),.57),(7.5,hz(69),.44),(9,hz(73),.7)]:
 t=T(.64)
 for k,p in [(1,-.4),(2.001,.36),(2.998,-.13)]:
  ph=phase(t,f*k,.0021)
  x=(sine(ph)+.61*sine(ph*1.004+.12)+.19*sine(ph*2.004))
  x*=sm(t/.58)**2*sm((.64-t)/.115)
  place(fx,a-.606,x,g*.032/k,p,fxverb,.55)
# Two falling drops. Initial air cavities contract in pitch.
for a,f,p in [(6.021,721.,-.23),(6.262,922.,.36)]:
 t=T(.26);ph=flow(f*(.68+.32*sm(t/.032)))
 x=sine(ph)+.18*sine(2*ph)
 x*=env(t,.002,.07)*np.exp(-t/.036)
 place(fx,a,x,.082,p,fxverb,.53)
# Convolved spaces. Duck the foreground gently at each bass transient.
t=T(dur);duck=np.ones(S)
for a,g in kicks:
 r=(t-a+.01)%dur
 duck-=.34*g*sm(r/.009)*np.exp(-r/.101)
duck=duck[:,None]
air=glow+echo*.38
swell=reverb(air,3.39,310,4620,.037)
room=reverb(echo,1.48,271,6850,.018)
taps=doubler(lead+.36*keys,.5625,.375,.196)
# A breath before the visual reveal.
# Measure-long dynamics let the pulse retreat before the eye opens.
break1=sm((t-5.33)/.36)*sm((6.04-t)/.18)
break2=sm((t-8.25)/.42)*sm((9.04-t)/.14)
breath=(1-.46*break1-.72*break2)[:,None]
mus=((pad+.89*swell+room+lead+taps+1.19*keys)*duck +drums+1.1*perc+low*(duck**1.9))*breath
dry=fx+reverb(fxverb,1.89,395,7100,.025)+doubler(fxverb,.1875,.375,.19)
mus=filt(mus,27,18100,2,True);dry=filt(dry,106,18300,2,True)
meter=pyln.Meter(sr)
mix=mus+dry
# Transparent common gain curve, keeping stems additive and matched at the loop boundary.
print('raw LUFS',meter.integrated_loudness(mix),'peak',abs(mix).max())
def tp(x):return np.max(np.abs(resample_poly(x,4,1,axis=0)))
gain=(10**((-14.94-meter.integrated_loudness(mix))/20))*np.ones(S)
for i in range(3):
 x=mix*gain[:,None]
 peaks=maximum_filter1d(abs(x).max(axis=1),size=round(sr*.018),mode='wrap')
 red=np.minimum(1,.824/(peaks+1e-6))
 w=np.hanning(round(sr*.012));w/=w.sum()
 extend=len(w)
 red=fftconvolve(np.pad(red,extend,mode='wrap'),w,mode='same')[extend:-extend]
 gain*=red
 gain*=10**((-14.95-meter.integrated_loudness(mix*gain[:,None]))/20)
gain*=min(1.,.865/tp(mix*gain[:,None]))
for key,data in [('music',mus),('sfx',dry),('mix',mix)]:
 x=data*gain[:,None]
 sf.write(out/(key+'.wav'),x,sr,subtype='PCM_24')
 print(key,'LUFS-I',round(meter.integrated_loudness(x),2),'dBTP',round(20*np.log10(tp(x)),2),'corr',round(np.corrcoef(x.T)[0,1],2))
