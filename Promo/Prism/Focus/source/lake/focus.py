"""Track-level night crossing: all architecture is projected 3D geometry.
Uses the unmodified PRISM renderer as a base, the existing 3D fleet, timetable,
graphics and HUD.  Focus set dressing lives in shore.py. No painted plates.
"""
import gc,sys,time,os,subprocess as sp
from ctypes import CDLL
from pathlib import Path
import numpy as np
from shore import build_city

base=Path(__file__).resolve().parent
classic=base.parents[2]/'source/mirror.py'
work=Path(os.environ.get('LAKE_TMP','/tmp/pfocus/lake'));work.mkdir(exist_ok=True,parents=True)
s=classic.read_text()
def mod(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
def section(a,b,c):
 global s
 i=s.index(a);j=s.index(b,i)
 s=s[:i]+c+s[j:]
mod("LP_NUM_THREADS='2'","LP_NUM_THREADS=os.environ.get('LP_NUM_THREADS','1')")
mod("folder=Path(os.environ.get('PRISM_TMP','/tmp/prism'))/'mirror'",'folder=work')
mod('1.00061','1.00014')
mod('@lru_cache(maxsize=2)\ndef stock', '@lru_cache(maxsize=1)\ndef stock')
mod('def bridge(mag):','def bridge(mag,idx):')
mod('bar(.0,-.22','''orange=[0xEFA65A,0xF662AD,0xFB8030,0xDDD2AC,0xEF522D,0xFF600E,0xE52832,0xF29C49][idx]
 blue=[0x30E9D1,0x6881FF,0x6D7AFF,0x118DFF,0x3985D1,0x515CA5,0x53F6FF,0x2471BF][idx]
 bar(.0,-.22''')
section(' # The parallel span',' return geometry(s.triangles(),False)', ''' # Leave the sightline clear for the far bank, with a closer parapet
 # and separate coloured utility lights on the service walkway.
 if idx in (1,3,5,6):
  bar(-14.2,.17,1.4,.28,wall)
  bar(-13.4,.28,.07,.04,orange,1)
  for z in range(-142,151,4):
   box(-13.65,.44,z,.08,.08,.08,white,1)
   if z%12==2:
    box(-14.,-.1,z,.8,.88,1.,frame)
    box(-13.72,2.17,z,.06,3.68,.06,wall)
    box(-13.7,4.,z,.08,.08,.25,white,1)
''')
# No image sampler, no repeated patch of sky. Project the sky in world space.
mod("uniform sampler2D sky;", "uniform vec3 zenith,glow;")
section(' float u=atan(v.x,-v.z);',' rgba=vec4(c,down?', '''
 float t=smoothstep(.0,.29,v.y);
 vec3 c=mix(glow,zenith,sqrt(t));
 float s=length(v-sun);
 c+=vec3(.11,.2,.44)*.28/(1.+55.*s*s);
''')
section("sky=bindimage(root/'Promo/Velocity/source/sky.png',2)",'rng=np.random','')
mod('(S,dict(sky=2)),','')
# Only soften actual water reflections. Non-reflected, MSAA-resolved
# architecture bypasses the 4px approximation for moving steel struts.
mod('if(a.a>.68&&a.a<.88)d=vec2(dx*4.,dx*(.35+q.y));','if(a.a>.68&&a.a<.88)d=vec2(dx*1.2,dx*.45);')
mod('col=col*.48+', 'if(a.a<.94)col=col*.48+')
mod('col+=glow*(.205+beat*.064)','col+=glow*(.113+beat*.045)')
mod('col=mix(vec3(dot(col,vec3(.25,.67,.08))),col,1.16);','col=mix(vec3(dot(col,vec3(.25,.67,.08))),col,1.035);')
mod('col+=vec3(.009,.02,.053);','col+=vec3(.013,.026,.033);')
mod("g=bridge(k=='fhm');solid,glass,tex=stock(k)",'''idx=i//24
 if idx!=last:
  release()
  globals()['last']=idx
  globals()['city']=city_mesh(idx)
 g=bridge(k=='fhm',idx);solid,glass,tex=stock(k)
 S['zenith'].value=city[1]; S['glow'].value=city[2]''')
mod('  g.render()','''  g.render()
  C['vp'].write(cam.T.astype('f').tobytes())
  C['eye'].value=tuple(e)
  C['dist']=d
  C['ref']=float(r)
  city[0].render()''')
section('def main():','if __name__', '''
C=ctx.program(vertex_shader=(base/'build.vert').read_text(),fragment_shader=(base/'build.frag').read_text())
last=-1;city=None
def release():
 if city: city[0].release()
 stock.cache_clear();bridge.cache_clear()
 gc.collect(); ctx.gc()
 CDLL(None).malloc_trim(0)
def city_mesh(idx):
 n=idx*24+11
 pose=movement(n/191,True)
 eye=pose[:3]
 vp,D,X,Y=camera(eye,pose[3:6],pose[6],pose[7])
 def anchor(x,range_,angle):
  h=D+X*(x/960-1.)
  axis=unit(h-Y*h[1]/Y[1])
  right=np.cross(axis,[0.,1.,0.])
  s=sin(radians(angle));c=cos(radians(angle))
  R=np.column_stack([right*c+axis*s,[0,1,0],axis*c-right*s])
  p=eye+axis*range_
  p[2]+=sum(velo[:idx])*.4/3.6+velo[idx]*11/216.-57.
  p[1]=sea
  return R,p
 geom,z,g=build_city(idx,anchor)
 ar=ctx.vertex_array(C,[(ctx.buffer(geom),'3f 3f 4f','point','local','albedo')])
 return ar,z,g
''')
s=s.split("if __name__")[0]
space=globals().copy()
space.update(__file__=str(classic),__name__='mirror')
exec(compile(s,str(classic),'exec'),space)
from prism import pix,stamp,save
def run():
 start=time.monotonic()
 full='all' in sys.argv
 sample=[int(k)for k in sys.argv[1:]if k.isdigit()]or list(range(11,192,24))
 space['allocate'](1920)
 if full:
  cmd='ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -g 96 -keyint_min 12 -preset veryfast -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  wr=sp.Popen(cmd+[work/'rendering.mp4'],stdin=sp.PIPE)
 gold={}
 for i in (range(192) if full else sample):
  data=space['render']('night',i)
  pix[:,:,:3]=np.frombuffer(data,dtype='u1').reshape(1080,1920,3)[::-1,:,::-1];pix[:,:,3]=255
  stamp('all','night',2136+i,2136,2328,True)
  if not full or i%24 in (0,11,23):
   gold[str(2136+i)]=pix[::9,::9,2::-1].copy()
   save(work/f'f{i:03d}.jpg',1920)
   print(i,round(time.monotonic()-start,2),flush=True)
  if full:wr.stdin.write(memoryview(pix))
 if full:
  wr.stdin.close();assert wr.wait()==0
  np.savez(work/'all.npz',**gold)
  (work/'rendering.mp4').replace(work/'all.mp4')
if __name__=='__main__':run()
