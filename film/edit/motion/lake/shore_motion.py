"""Render the final bridge pans with a rail-locked world camera and real reflected geometry.
Run at the MTR root. Only trimmed, silent, 24-frame RGB-to-BT.709 sources are written.
"""
import os, sys, subprocess as sp, time
from pathlib import Path
import numpy as np
base=Path.cwd()/'Promo/Prism/Focus/source/lake'
sys.path.insert(0,str(base))
export=Path(__file__).resolve().parent
os.environ['LAKE_TMP']=str(export)
os.environ.setdefault('MIRROR_AA','4')
os.environ.setdefault('LP_NUM_THREADS','2')
source=(base/'focus.py').read_text().split('from prism import pix,stamp,save')[0]
ns={'__file__':str(base/'focus.py'),'__name__':'night_chase'}
exec(compile(source,str(base/'focus.py'),'exec'),ns)
world=ns['space']
script=ns['s']
old="""  C['vp'].write(cam.T.astype('f').tobytes())
  C['eye'].value=tuple(e)"""
new="""  # Keep the character of the foreground dolly, but track the river bank from
  # the centre of the shot. This prevents the backswing overwhelming parallax.
  mid=movement((idx*24+11)/191., True)
  anchor=mid[:3]
  # Retain the live pitch and roll so the reflected bank meets the water.
  a=mid[3:6]-mid[:3]
  b=pose[3:6]-pose[:3]
  a[1]=b[1]*np.linalg.norm(a[[0,2]])/np.linalg.norm(b[[0,2]])
  anchor[1]=eye[1]
  view=camera(anchor,anchor+a,mid[6],pose[7])[0]
  bank=view if not r else view@Hmirror
  C['vp'].write(bank.T.astype('f').tobytes())
  C['eye'].value=tuple(anchor if not r else (Hmirror@np.append(anchor,1.))[:3])"""
assert script.count(old)==1
run=script[script.index('def render(ver,i):'):script.index('C=ctx.program(vertex_shader=(base/')]
exec(compile(run.replace(old,new),str(base/'focus.py'),'exec'),world)
world['allocate'](1920)
start=time.monotonic()
for key in sys.argv[1:] or ['sh11','bj19','ss4g']:
 idx=world['fleet']['night'].index(key)
 cmd='ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -g 24 -keyint_min 24 -sc_threshold 0 -preset veryfast -crf 11 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000 -movflags +faststart'.split()
 tmp=export/(key+'-render.mp4')
 p=sp.Popen(cmd+[str(tmp)],stdin=sp.PIPE)
 for q in range(24):
  raw=world['render']('night',idx*24+q)
  p.stdin.write(raw)
  if q in (0,11,23):print(key,q,round(time.monotonic()-start,2),flush=True)
 p.stdin.close()
 assert p.wait()==0
 tmp.replace(export/(key+'.mp4'))
