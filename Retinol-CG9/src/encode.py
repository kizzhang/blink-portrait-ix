"""Encode each complete 24 fps animation without frame rate conversion."""
import time,os,sys,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
def encode(folder,output):
 path=Path(folder)/'cg_0144.png'
 for _ in range(2400):
  try:
   with path.open('rb') as b:
    b.seek(-8,2)
    if b.read(4)==b'IEND':break
  except (ValueError,OSError): pass
  time.sleep(.5)
 else:raise TimeoutError(str(path))
 assert all((Path(folder)/('cg_%04d.png'%n)).exists() for n in range(1,145))
 command=['ffmpeg','-nostdin','-y','-v','error','-threads','4','-framerate','24','-start_number','1','-i',folder+'/cg_%04d.png','-frames:v','144','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','12','-preset','fast','-threads','5','-g','48','-movflags','+faststart','delivery/'+output+'.mp4']
 subprocess.run(command,check=True)
 print('Saved',output,flush=True)
if __name__=='__main__':
 Path('delivery').mkdir(exist_ok=True)
 if 'pure' in sys.argv or len(sys.argv)==1:encode('pure','Portrait_IX_2_Blender')
 if 'optics' in sys.argv or len(sys.argv)==1:encode('optics','Portrait_IX_2')

if 'macro' in sys.argv:
 subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-threads','3','-framerate','24','-start_number','0','-i','macro/m%03d.png','-frames:v','72','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','12','-preset','slow','-threads','5','-g','24','-movflags','+faststart','delivery/Canthus_IX_2.mp4'],check=True)
 print('Saved Canthus_IX_2',flush=True)
