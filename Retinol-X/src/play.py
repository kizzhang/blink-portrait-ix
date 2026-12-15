"""Offline player check of the encoded edit at natural speed in a headless browser."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os,json,base64
root=Path(__file__).resolve().parent.parent
os.chdir(root)
Path('reviews').mkdir(exist_ok=True)
page_html=Path('reviews/offline.html')
page_html.write_text("""<!doctype html><html lang="en"><meta charset="utf-8"><title>BLINK / Portrait IX</title>
<style>body{margin:0;background:black}video{display:block;width:100vw;height:100vh;object-fit:contain}</style>
<video preload="auto" playsinline muted controls src="../delivery/BLINK_IX_2_X.mp4"></video></html>""",encoding='utf8')
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
server=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 try:b=p.chromium.launch(headless=True)
 except Exception:b=p.chromium.launch(headless=True,channel='msedge')
 page=b.new_page(viewport={'width':960,'height':540})
 page.goto(f'http://127.0.0.1:{server.server_port}/reviews/offline.html')
 r=page.evaluate("""async()=>{
 const v=document.querySelector('video')
 v.playbackRate=1
 v.controls=false
 const ctx=document.createElement('canvas')
 const w=208,h=117
 ctx.width=w*6
 ctx.height=h*8
 const g=ctx.getContext('2d')
 let t=performance.now(),count=0,pts=[]
 let ticker=(now,md)=>{
   pts.push(Math.round(md.mediaTime*24))
   if(count<48&&md.mediaTime>=count*.25-.006){
     g.drawImage(v,count%6*w,Math.floor(count/6)*h,w,h)
     count++
   }
   if(!v.ended)v.requestVideoFrameCallback(ticker)
 }
 v.requestVideoFrameCallback(ticker)
 const done=new Promise((yes,no)=>{v.onended=yes;v.onerror=no;setTimeout(()=>no(new Error('Playback timeout')),35000)})
 await v.play()
 await done
 let quality=v.getVideoPlaybackQuality()
 return {thumbs:ctx.toDataURL('image/jpeg',.93).split(',')[1],duration:v.duration,seconds:(performance.now()-t)/1000,count,pts,dropped:quality.droppedVideoFrames,total:quality.totalVideoFrames}
}""")
 b.close()
 server.shutdown();server.server_close()
Path('reviews/playback.jpg').write_bytes(base64.b64decode(r.pop('thumbs')))
Path('reviews/playback.json').write_text(json.dumps(r))
r.pop('pts')
print(r)
