#!/usr/bin/env python3
"""Preserve the original four complete sunset locations in a stabilized forward tracking rig."""
from pathlib import Path
import time,sys,subprocess,os
root=Path.cwd()
out=Path(__file__).resolve().parent
srcdir=root/'Promo/Prism/Focus/source/sunset'
sys.path.insert(0,str(srcdir))
os.environ['PRISM_TMP']=str(out/'scene')
os.environ['FOCUS_SUNSET_TMP']=str(out)
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',LP_NUM_THREADS='2',MIRROR_AA='4')
# Keep the original bridge, projected real reflections, livery, light and MSAA.
source=srcdir/'sunset.py'
setup=source.read_text().split("m={'__file__':str(mirror)",1)[0]
setup=setup.replace('from prism import pix,detail,stamp','').replace("LP_NUM_THREADS='1'","LP_NUM_THREADS='2'")
script={'__file__':str(source),'out':out,'__name__':'scene'}
exec(compile(setup,str(source),'exec'),script)
src=script['src']
def update(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
update(' pose=movement(t,night)', '''
 # Keep a smooth vertical sweep while damping the forward-facing pan and breathing
 # that overpower the true motion of buildings at depths of 165–340 m.
 poses=movement(t,night)
 anchor=movement(((i//24)*24+11.)/(len(f)*24-1.),night)
 amount=[.08,.08,.065,.12][i//24]
 mix=np.array([amount,.68,amount,1.,.68,amount,amount,.52])
 pose=anchor+(poses-anchor)*mix''')
update('sun=unit(np.array([sin(phi+sx),sz,-cos(phi+sx)]))','''# The solar disk remains at infinity while lenses shift.
  sun=unit(np.array([sin(phi+sx),sz,-cos(phi+sx)]))''')
m={'__file__':str(script['mirror']),'__name__':'sunmirror','profiles':script['profiles'],'bank':script['bank']}
exec(compile(src,str(script['mirror']),'exec'),m)
m['allocate'](1920)
start=time.monotonic()
for j,key in enumerate(m['fleet']['all']):
 if len(sys.argv)>1 and key not in sys.argv[1:]:continue
 cmd='ffmpeg -v error -nostdin -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709:flags=lanczos,format=yuv420p -c:v libx264 -threads 1 -g 24 -keyint_min 24 -sc_threshold 0 -preset veryfast -crf 11 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000 -movflags +faststart'.split()
 filename=out/f'{key}.mp4'
 part=out/f'{key}.part.mp4'
 enc=subprocess.Popen(cmd+[str(part)],stdin=subprocess.PIPE)
 for step in range(24):
  f=24*j+step
  shot=m['render']('all',f)
  enc.stdin.write(shot)
  if step in (0,11,23):print('frame',f,key,round(time.monotonic()-start,2),flush=True)
 enc.stdin.close()
 assert enc.wait()==0
 part.replace(filename)
