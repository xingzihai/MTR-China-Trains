from pathlib import Path
import os,sys,subprocess as sp,numpy as np
work=Path(__file__).resolve().parent
os.environ.update(MIRROR_AA='4',ISLE_HARBOR=str(work))
src=Path('Promo/Prism/Island/source').resolve()
def camera(key,q):
 t=(q-11.5)/23
 a=np.array(dict(tcgreen=[6.12,1.68,10.78,0,1.85,-4.9,48.5,-1.5],tp301=[8.9,1.60,11.7,0,1.95,-4.0,42.,0],tpbr=[5.5,1.45,11.,0,1.87,-5.1,47.,-.8])[key])
 a[6]*=1-.011*t
 a[1]+=.032*t
 return a
if 'port' in sys.argv:
 sys.path.insert(0,str(src/'harbor'))
 import port
 def pose(idx,q):
  a=camera('tpbr',q)
  return a[:3],a[3:6],a[6],a[7]
 port.quays.pose=pose
 ns=dict(__file__=str(port.prism/'mirror.py'),__name__='assembly',here=port.here,w=port.w,fine=port.fine,fleet=port.fleet,speeds=port.speeds,quays=port.quays,CDLL=port.CDLL)
 exec(compile(port.source(),str(port.prism/'mirror.py'),'exec'),ns)
 frames={'tpbr':48}
 get=ns['render']
else:
 file=src/'city/camera.py'
 sys.path.insert(0,str(file.parent))
 ns={'__file__':str(file), '__name__':'local'}
 exec(compile(file.read_text().replace("Path('/tmp/isle/city')",'Path('+repr(work.as_posix())+')'),str(file),'exec'),ns)
 ns=ns['space']
 def pose(t,night=True):
  i=round(t*143)
  return camera('tp301' if i<24 else 'tcgreen',i%24)
 ns['movement']=pose
 frames={'tcgreen':72,'tp301':0}
 get=lambda i:ns['render']('city',i)
ns['allocate'](1920)
for k,start in frames.items():
 cmd='ffmpeg -v error -nostdin -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1'.split()
 if 'test' in sys.argv:sp.run(cmd+['-vf','vflip,scale=768:-2','-q:v','2',work/(k+'.jpg')],input=get(start+11),check=True)
 else:
  enc=sp.Popen(cmd+'-vf vflip,scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -g 24 -keyint_min 24 -preset veryfast -crf 11 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()+[work/(k+'.mp4')],stdin=sp.PIPE)
  if k=="tp301":from canopy import add
  for q in range(24):
   raw=get(start+q); enc.stdin.write(add(raw,q) if k=="tp301" else raw)
  enc.stdin.close();assert enc.wait()==0
 print(k,flush=True)
