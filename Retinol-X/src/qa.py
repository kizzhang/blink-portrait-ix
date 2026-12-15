import cv2 as cv,numpy as np,subprocess,json,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
for folder in ('delivery','reviews'):Path(folder).mkdir(exist_ok=True)
cv.setNumThreads(2)
results={}
for clip in ['BLINK_IX_2_X','BLINK_IX_2_clean']:
 file='delivery/'+clip+'.mp4'
 meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,pix_fmt,profile,start_time,nb_frames,duration,bit_rate,sample_rate,channels','-of','json',file]))
 v,a=meta['streams']
 assert v['codec_name']=='h264' and v['width']==1920 and v['height']==1080 and int(v['nb_frames'])==288 and v['r_frame_rate']=='24/1'
 assert float(v['duration'])==12.0 and abs(float(a['duration'])-12)<.025
 assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000
 cap=cv.VideoCapture(file)
 last=None;log=[];rows=[];cut=[];end=[]
 for i in range(288):
  ok,img=cap.read()
  assert ok
  g=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
  diff=cv.absdiff(g,last).mean() if i else 0
  log.append((i,float(g.mean()),float(g.std()),float(diff)))
  if i in [0,18,30,35,36,41,54,64,72,78,91,107,108,118,134,143,144,155,168,179,180,186,199,215,216,228,240,252,260,269,282,287]:
   rows.append(cv.resize(img,(320,180),interpolation=cv.INTER_AREA))
  if i in [33,34,35,36,37,38,105,106,107,108,109,110,141,142,143,144,145,146,177,178,179,180,181,182,213,214,215,216,217,218,285,286,287,0,1,2]:
   cut.append(cv.resize(img,(256,144),interpolation=cv.INTER_AREA))
  if i in [208,215,216,217,234,255,267,287]:end.append(cv.resize(img,(480,270),interpolation=cv.INTER_AREA))
  last=g
 assert not cap.read()[0]
 cap.release()
 data=np.asarray(log);assert min(data[1:,3])>0 and min(data[:,1])>6.
 np.savetxt('reviews/'+clip+'_frames.csv',data,fmt=['%d','%.4f','%.4f','%.4f'],delimiter=',',header='n,Y_mean,Y_std,temporal_absdiff')
 if clip=='BLINK_IX_2_X':
  def grid(x,k):return np.vstack([np.hstack(x[i:i+k]) for i in range(0,len(x),k)])
  cv.imwrite('reviews/timeline.jpg',grid(rows,4),[1,96])
  cv.imwrite('reviews/cuts.jpg',grid(cut[3:]+cut[:3],6),[1,96])
  cv.imwrite('reviews/end.jpg',grid(end,2),[1,96])
 audio=subprocess.run(['ffmpeg','-v','info','-i',file,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True,encoding='utf8',errors='replace').stderr
 aj=json.loads(audio[audio.rindex('{'):audio.rindex('}')+1])
 vals={'streams':meta['streams'],'LUFS':aj['input_i'],'true_peak':aj['input_tp'],'luma_range':[min(data[:,1]),max(data[:,1])],'max_changes':list(map(int,data[:,3].argsort()[-10:])),'nbytes':Path(file).stat().st_size}
 results[clip]=vals
 print(clip,vals)
Path('reviews/qa.json').write_text(json.dumps(results,indent=2))
