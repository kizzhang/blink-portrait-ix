from pathlib import Path
import os,zipfile
os.chdir(Path(__file__).resolve().parent.parent)
p9=Path('../Retinol-CG9')
spec=['README.md','project.json','prompts/direction.md','edit/Stroma.blend','audio/score.py','audio/music.wav','audio/sfx.wav','audio/mix.wav','delivery/BLINK_X.mp4','delivery/BLINK_clean.mp4','delivery/BLINK_cover.jpg','delivery/X_copy.txt','reviews/playback.jpg','reviews/playback.json','reviews/cuts.jpg','reviews/qa.json','reviews/timeline.jpg','reviews/technical.md','reviews/visual.md','reviews/audio.md']
spec+=['src/'+p+'.py' for p in ['scene','stroma','steady','grade','cover','cut','qa','project','pack','play']]
spec+=['plates/f%03d.png'%i for i in range(216)]
other=['Portrait_IX.blend','src/render.py','src/steady.py','src/lens.py','README.txt']+['optics/cg_%04d.png'%i for i in range(59,131)]
dest=Path('delivery/BLINK_Source.zip')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_STORED,allowZip64=True) as z:
 for p in ['raw','clean','test']:z.writestr('Retinol-X/'+p+'/',b'')
 for p in spec:z.write(p,'Retinol-X/'+p)
 for p in other:z.write(p9/p,'Retinol-CG9/'+p)
with zipfile.ZipFile(dest) as z:assert z.testzip() is None
print('Verified',dest,dest.stat().st_size)
