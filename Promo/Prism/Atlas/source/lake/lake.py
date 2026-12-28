"""NIGHT CROSSINGS | A configurable lighting rig for the original 3D Prism race.
Each place is a different plate on a moving cylindrical sky. Its reflection
is sampled in world coordinates before postprocess, never painted over trains.
"""
import os,sys
from pathlib import Path
import ctypes
from ctypes import CDLL
src=Path(__file__).resolve().parent
classic=src.parents[2]/'source/mirror.py'
work=Path(os.environ.get('LAKE_TMP','/tmp/patlas/lake'))
work.mkdir(parents=True,exist_ok=True)
s=classic.read_text()
def mod(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
mod("LP_NUM_THREADS='2'", "LP_NUM_THREADS='1'")
mod("folder=Path(os.environ.get('PRISM_TMP','/tmp/prism'))/'mirror'", 'folder=work')
mod('@lru_cache(maxsize=2)\ndef stock','@lru_cache(maxsize=1)\ndef stock')
mod("k=f[i//24];t=","""k=f[i//24]
 if i%24==0 or 'test' in sys.argv:
  stock.cache_clear(); gc.collect(); ctx.gc()
  CDLL(None).malloc_trim(0)
 t=""")
mod('def bridge(mag):' ,'def bridge(mag,idx):')
mod("g=bridge(k=='fhm')","idx=i//24\n g=bridge(k=='fhm',idx)")
mod('bar(.0,-.22', '''orange=[0xEFA65A,0xF662AD,0xFB8030,0xDDD2AC,0xEF522D,0xFF600E,0xE52832,0xF29C49][idx]
 blue=[0x30E9D1,0x6881FF,0x6D7AFF,0x118DFF,0x3985D1,0x515CA5,0x53F6FF,0x2471BF][idx]
 bar(.0,-.22''')
mod('for z in range(-171,173,38):','for z in range(-171,173,38) if idx in (4,6) else []:')
mod('bar(-20,.40,3.75,.44,wall)\n bar(-18,.53,.078,.13,cyan,1)', '''if idx in (4,6):
  bar(-20,.40,3.75,.44,wall)
  bar(-18,.53,.078,.13,blue,1)
 if idx in (1,3,5):
  bar(-18.2,.4,2.,.32,wall)
  bar(-17.1,.5,.085,.04,orange,1)
  for z in range(-142,151,4):
   box(-17.1,.64,z,.08,.08,.08,white,1)
   if z%12==2:
    box(-17.2,.01,z,.8,1.,1.,frame)
    box(-17.2,2.74,z,.05,4.4,.05,wall)
    box(-17.21,4.93,z,.08,.08,.22,white,1)''')
mod("sky=bindimage(root/'Promo/Velocity/source/sky.png',2)","sky=bindimage(src/'banks.png',2)")
mod('uniform sampler2D sky;', '''uniform sampler2D sky;
uniform vec4 shore;
uniform vec4 portion;
uniform vec3 film;
''')
s=s[:s.index(' vec3 bg=texture(sky')] + r"""
 // Local panorama, subtending an angle of about 16 degrees. Roll and
 // horizon follow the exact reflected camera. Clip on texel centres.
 float px=(u-shore.x)*shore.z+.5;
 float py=shore.w-asin(clamp(v.y,0.,1.))*shore.y;
 vec2 co=vec2(1.-abs(mod(px,2.)-1.),clamp(py,.008,.97));
 co=clamp(co,vec2(.008),vec2(.986));
 vec2 uvw=mix(portion.xy,portion.zw,co);
 float away=max(0.,px-1.);
 // Secondary panoramic sky and buildings, under the edges of the main set.
 float arc=abs(mod(px*1.33,2.)-1.);
 vec2 corner=vec2(.25+.004+.085*arc,clamp(.45-v.y*1.38-.035*arc,.009,.474));
 vec3 outer=textureLod(sky,corner,2.5).rgb*vec3(.44,.60,.79);
 vec3 clouds=textureLod(sky,vec2(.25+.009+.09*arc,.155-.12*abs(sin(v.y*12.))),1.2).rgb;
 outer=mix(outer,clouds*vec3(.13,.24,.42),1.-smoothstep(-.19,.16,py));
 vec3 a=textureLod(sky,uvw,min(5.,.34+away*1.8)).rgb;
 a*=film;
 a=mix(a,vec3(.077,.143,.357),smoothstep(1.,2.,px)*.62);
 a=mix(outer,a,smoothstep(-.009,.023,py)*smoothstep(.0,.106,px)*(1.-smoothstep(.91,.997,px)));
 a+=vec3(.014,.026,.044);
 // A few footlamps pulse across the rail as it travels through puddles.
 float shoreglow=1./(1.+v.y*v.y*2100.);
 a+=film*vec3(.024,.026,.049)*shoreglow*(.9+.1*sin(62.*u+.04*dist));
 float s=length(v-sun);
 vec3 c=mix(vec3(.23,.45,.93),a,night);
 c+=vec3(.11,.24,.49)*.245/(1.+55.*s*s);
""" + s[s.index(' rgba=vec4(c,down?'):]
mod("S['sun'].value=tuple(sun)","""S['sun'].value=tuple(sun)
 # Horizon placement is driven by camera intrinsics at each crossing.
 a=movement((24*idx+11.5)/191,True)
 x0=[254,245,267,265,243,339,211,222][idx]
 def azi(ds,xs,ys):
  r=ds+xs*(x0/960.-1)
  r=r-ys*(r[1]/ys[1])
  return atan2(r[0],-r[2])
 u=azi(D,X,Y)
 w=azi(*camera(a[:3],a[3:6],a[6],a[7])[1:])
 f=1920/(2*np.linalg.norm(X))
 cx=(u*.94+w*.06)+.00095*(i%24-11.5)
 S['shore'].value=(cx, (f*.42+1200)/heights[idx], (f*.31+1580)/widths[idx], bases[idx])
 S['portion'].value=crops[idx]
 S['film'].value=tones[idx]
""")
mod('uniform sampler2D env;', '''uniform sampler2D env;
uniform sampler2D skyplate;
uniform vec4 port;''')
mod('refl+=vec3(.14,.41,.70)*f;', '''refl+=vec3(.14,.41,.70)*f;
 // Keep a glancing reflection of the city's lamps on lacquer and windows.
 vec2 glance=vec2(fract(.85*atan(r.x,-r.z)+pos.z*.004+.1),.8-.53*abs(r.y));
 vec3 spot=textureLod(skyplate,mix(port.xy,port.zw,glance),1.65).rgb;
 refl=refl*.84+spot*vec3(.39,.35,.36);
 light+=.046*spot;''')
mod("dict(texmap=0,env=1)", "dict(texmap=0,env=1,skyplate=2)")
mod("S['film'].value=tones[idx]", "S['film'].value=tones[idx]\n T['port'].value=crops[idx]")
mod('col=mix(vec3(dot(col,vec3(.25,.67,.08))),col,1.16);','col=mix(vec3(dot(col,vec3(.25,.67,.08))),col,1.045);')
mod('col+=vec3(.009,.02,.053);','col+=vec3(.013,.026,.044);')
mod("vec2(.0035,.014)*w*f", "vec2(.0045,.018)*w*f")
w4=[0,.25,.5,.75,1.]
h2=[0,.5,1.]
crops=[(w4[k%4],h2[k//4],w4[1+k%4],h2[1+k//4])for k in range(8)]
bases=[.92,.916,.91,.87,.925,.93,.875,.92]
heights=[495,448,509,552,478,529,623,501]
widths=[637,620,643,594,595,613,624,577]
tones=[(.96,.91,.95)]*8
d=globals().copy()
d.update(__file__=str(classic),__name__='quarter')
exec(compile(s,str(classic),'exec'),d)
from prism import pix,stamp,save
import time,subprocess as sp,numpy as np
def run():
 t=time.monotonic()
 test='test' in sys.argv
 d['allocate'](1920)
 if not test:
  cmd='ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -g 96 -keyint_min 12 -preset veryfast -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  wr=sp.Popen(cmd+[work/'all.mp4'],stdin=sp.PIPE)
 gold={}
 for i in (range(11,192,24) if test else range(192)):
  data=d['render']('night',i)
  pix[:,:,:3]=np.frombuffer(data,dtype='u1').reshape(1080,1920,3)[::-1,:,::-1]
  pix[:,:,3]=255
  stamp('all','night',2136+i,2136,2328,True)
  if i%24 in (0,11,23):
   gold[str(2136+i)]=pix[::9,::9,2::-1].copy()
   save(work/f'f{i:03d}.jpg',960)
   print(i,time.monotonic()-t,flush=True)
  if not test:wr.stdin.write(memoryview(pix))
 if not test:
  wr.stdin.close();assert wr.wait()==0
  np.savez(work/'all.npz',**gold)
if __name__=='__main__':run()
