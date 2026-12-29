"""Rephotograph the Taoyuan commuter and express on the original mirror bridge.
Run at the MTR project root, using the Focus and Island source trees.
"""
from pathlib import Path
import sys,os,time,subprocess as sp
from PIL import Image
import numpy as np
work=Path(__file__).resolve().parent
base=Path('Promo/Prism/Focus/source/lake').resolve()
scenic=Path('Promo/Prism/Island/source/city').resolve()
os.environ.update(LAKE_TMP=str(work),MIRROR_AA='4')
sys.path[:0]=[str(base),str(scenic)]
from scenery import build_city
focus=base/'focus.py'
# Use the original lake shader assembly but defer its launch to patch in new geometry.
parts=focus.read_text().split('space=globals().copy()')[0]
ns=dict(__file__=str(focus),__name__='lake')
exec(compile(parts,str(focus),'exec'),ns)
s=ns['s']
def mod(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
mod('k=f[i//24];t=i/(len(f)*24.-1)', '''# Optical match inserts: both adjoining cuts use exactly the same jamb and dolly poses.
 k=key
 q=i%24
 t=(cut-.5+(q-11.5)/24)/191''')
mod('idx=i//24','idx=slot')
mod(' d=sum(speed[:i//24])*.4/3.6+speed[i//24]*(i%24)/216-57.', ' d=distance(q)')
mod("orange=[0xEFA65A,0xF662AD,0xFB8030,0xDDD2AC,0xEF522D,0xFF600E,0xE52832,0xF29C49][idx]",'orange=[0x4797FF,0xA767FF][idx]')
mod("blue=[0x30E9D1,0x6881FF,0x6D7AFF,0x118DFF,0x3985D1,0x515CA5,0x53F6FF,0x2471BF][idx]",'blue=[0x7C86FF,0x49C8FC][idx]')
mod('if idx in (1,3,5,6):','if idx==1:')
mod('C=ctx.program(vertex_shader=(base/\'build.vert\').read_text(),',"""city_v=(base/'build.vert').read_text().replace('uniform vec3 eye;', 'uniform vec3 eye,flight;')
city_v=city_v.replace('gl_Position=vp*vec4(p,1.);','if(albedo.a>=10.)p+=flight; gl_Position=vp*vec4(p,1.);').replace('paint=albedo;', 'paint=vec4(albedo.rgb,mod(albedo.a,10.));')
C=ctx.program(vertex_shader=city_v,""")
mod("  C['vp'].write(cam.T.astype('f').tobytes())", """  # Keep the view direction locked to the optical centre for the far shore.
  shore_cam=city[4] if not r else city[4]@Hmirror
  C['vp'].write(shore_cam.T.astype('f').tobytes())
  C['flight'].value=tuple(city[3]*((q+1)/60.))""")
mod(' n=idx*24+11',' n=cut-.5')
mod('  p[2]+=sum(velo[:idx])*.4/3.6+velo[idx]*11/216.-57.', '  p[2]+=distance(11.5)')
# Move the descending aircraft clear of the front windshield and the upper-left HUD.
mod('  h=D+X*(x/960-1.)',"""  flight=idx==1 and range_==181
  if flight:x+=192
  if idx==1 and range_==188:x+=18
  h=D+X*(x/960-1.)""")
mod('  p[1]=sea','  p[1]=sea+(16.2 if flight else 0.)')
mod(' geom,z,g=build_city(idx,anchor)', ' geom,z,g=build_city(idx+4,anchor)')
mod(' return ar,z,g', """ return ar,z,g,anchor(363,181,-15)[0]@np.array([19.,-.77,0.]),vp
def distance(q):
 # The trains are tracked at 100 km/h; one frame of actual rail travel is 100/216 metres.
 return sum(velo[:cut//24])*.4/3.6+100.*q/216.-57.
""")
ns.update(__file__=str(ns['classic']),__name__='mirror',build_city=build_city)
exec(compile(s,str(ns['classic']),'exec'),ns)
def produce(selected,full):
 t0=time.monotonic()
 w=1920 if full else 960
 ns['allocate'](w)
 for j,(k,cut) in enumerate([('tyloc',72),('tyexp',168)]):
  if selected and k not in selected:continue
  ns.update(slot=j,key=k,cut=cut)
  if full:
   cmd='ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -g 24 -keyint_min 24 -sc_threshold 0 -preset veryfast -crf 11 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000 -movflags +faststart'.split()
   pipe=sp.Popen(cmd+[str(work/(k+'-part.mp4'))],stdin=sp.PIPE)
  for i in (range(24) if full else [0,11,23]):
   raw=ns['render']('night',i)
   if i in (0,11,23):
    frame=Image.frombytes('RGB',(w,w*9//16),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    frame.save(work/f'{k}-{i}.jpg',quality=96,subsampling=0)
    print(k,i,'elapsed',round(time.monotonic()-t0,2),flush=True)
   if full:pipe.stdin.write(raw)
  if full:
   pipe.stdin.close()
   assert pipe.wait()==0
   (work/(k+'-part.mp4')).replace(work/(k+'.mp4'))
if __name__=='__main__':produce([i for i in sys.argv[1:] if i in ('tyloc','tyexp')], 'render' in sys.argv)
