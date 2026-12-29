"""Block railway scenery · two independently projected 3D layers and a material ray pass."""
import lens_compat
from prism import *
import time
src=Path(__file__).resolve().parent
out=Path(os.getenv('FOCUS_FREIGHT_OUT',str(src/'shots')))
out.mkdir(parents=True,exist_ok=True)
def build():
 s=(D/'lens.cpp').read_text()
 def patch(a,b):
  nonlocal s
  assert a in s
  s=s.replace(a,b,1)
 patch('extern "C" void frame',(src/'world.hpp').read_text()+'\nextern "C" void frame')
 patch('const bool wet=', 'const int panel=mode-10; const Atlas atls(sky,panel,u,kph); const bool wet=')
 patch('int worldOffset=', 'hue=mix(hue,atls.sample(20,330,.3f),.56f); accent=mix(accent,atls.sample(340,470,.6f),.39f);int worldOffset=')
 a=s.index('  auto scn=')
 b=s.index('  for(int i=0;',a)
 s=s[:a]+s[b:]
 a=s.index('    int ix=(i+worldOffset)')
 b=s.index('    float ht=',a)
 s=s[:a]+'    base=atls.skyat(i,j);\n'+s[b:]
 patch('color=color*(1-cover)+car;', '''if(material>.12f || j<378){
        V tint=atls.sample(i+int(g[1])*.14f,j,u);
        float amount=cover*(.11f*refl+.07f*sat((304.f-j)/41.f));
        car=car+tint*amount;
      }
      color=color*(1-cover)+car;''')
 if not (out/'ray.so').exists() or not (out/'ray.cpp').exists() or (out/'ray.cpp').read_text()!=s:
  (out/'ray.cpp').write_text(s)
  sp.run(['g++','-shared','-fPIC','-O3','-ffast-math','-std=c++17','-fopenmp','-march=native',str(out/'ray.cpp'),'-o',str(out/'ray.so')],check=True)
 dll=ct.CDLL(str(out/'ray.so'));dll.frame.restype=None
 dll.frame.argtypes=travel.lens.frame.argtypes
 return dll
renderer=build()
# 102–122 by exact order in Prism.
trains='c70 hxd3 25b hxd3c sz11 hz19 dg2 hxd2 hxd1 25g nx70 gq70 wzs1 p70 hxd1c gz3 x70 25k cd18 df4d hxd1d'.split()

from terrain import make,palette
import av
renderer.bake.argtypes=[imptr,np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')]+[ct.c_int]*6
renderer.bake.restype=None
atlas=np.empty((2,1000,2240,4),dtype='u1')
def scene(k):
 layers=make(k)
 for i,v in enumerate(layers):
  blocks=np.asarray(v.cubes,dtype='f')
  renderer.bake(atlas[i],blocks,len(blocks),*palette[k],i)
 return sum(len(v.cubes) for v in layers)
panel0={'sz11':0,'hz19':1,'dg2':2,'wzs1':3,'gz3':4,'cd18':5,'25b':6,'25g':7,'25k':8,'df4d':9,'hxd1d':10}
def view0(n,k,j,f):
 u=f/24.
 key,d,p,a=detail('all',n)
 assert k==key
 i=panel0[k]
 z0=(1.015,1.09,1.033,1.097,1.014,1.0,1.14,1.103,1.0,1.0,1.)[i]
 z1=(1.096,1.02,1.138,1.015,1.105,1.,1.025,1.019,1.,1.,1.)[i]
 renderer.frame(pix,car(k),atlas,0,longitudinal(k,f),catalog[k]['speed'],strong(f,9),p/154.,n/60.,0,nt,0.,.0,10+i,u)
 if i==8:
  travel.weather(n/60.,False,.81)
 warm=('#ff9957','#f78255','#ffedce','#ff7d52','#df6cfe','#ff9451','#ffaf47','#ffcf87','#ed9851','#ffad45','#ffee91')[i]
 # A desaturated streak crosses roof and windshield, synchronized to contact masts.
 z=strong((f+5)%24,8)
 x=530+692*u
 glow2(x,281,453,301,warm,.14+.105*z)
 glow2(x,280,735,8,warm,.062+.13*z)
 if j>=17:
  q=(j-17)*24+f
  # Window mullions and interior reflections, moving independently of the train and scenery.
  travel.optic(1.014+.037*sin(pi*q/96.)**4)
  travel.window(q/96.,n/60.)
  if j==20 and f>16:travel.wipe((f-25)/32.,.90)
 else:
  travel.optic((z0+z1)*.5+(z1-z0)*(u-.5)*.31,(u-.5)*.85*(-1 if i%2 else 1),ax=846,ay=480)
  # Mirror a hard cut with a brief train reflection at the edge of the glazing.
  if i in (0,3,4,7):
   if f<=4:travel.wipe((f+2)/29.,.72)
  if i in (2,3,4,6):
   if f>=20:travel.wipe((f-26)/29.,.84)
 shade(0,0,W,250,SHADE,.24,0)
 shade(0,681,W,399,SHADE,0,.14)
panel1={'c70':0,'hxd3':1,'hxd3c':2,'hxd2':3,'hxd1':4,'gq70':5,'p70':6,'hxd1c':7}
def view1(n,k,j,f):
 u=f/24.
 key,d,p,a=detail('all',n)
 assert k==key
 i=panel1[k]
 z0=(1.10,1.03,1.14,1.044,1.15,1.17,1.056,1.119,1.0,1.0,1.)[i]
 z1=(1.015,1.20,1.021,1.20,1.035,1.02,1.198,1.03,1.,1.,1.)[i]
 renderer.frame(pix,car(k),atlas,0,longitudinal(k,f),catalog[k]['speed'],strong(f,9),p/154.,n/60.,0,nt,0.,.0,10+i,u)
 if i==8:
  travel.weather(n/60.,False,.81)
 warm=('#ff9957','#f78255','#ffedce','#ff7d52','#df6cfe','#ff9451','#ffaf47','#ffcf87','#ed9851','#ffad45','#ffee91')[i]
 # A desaturated streak crosses roof and windshield, synchronized to contact masts.
 z=strong((f+5)%24,8)
 x=530+692*u
 glow2(x,281,453,301,warm,.14+.105*z)
 glow2(x,280,735,8,warm,.062+.13*z)
 if j>=17:
  q=(j-17)*24+f
  # Window mullions and interior reflections, moving independently of the train and scenery.
  travel.optic(1.014+.037*sin(pi*q/96.)**4)
  travel.window(q/96.,n/60.)
  if j==20 and f>16:travel.wipe((f-25)/32.,.90)
 else:
  travel.optic((z0+z1)*.5+(z1-z0)*(u-.5)*.31,(-1 if i%2 else 1)*(u-.43)*(1.08 if i in (3,6) else .64),ax=(790,1280,363,1060,540,377,1310,511)[i],ay=(261,740,315,271,737,302,670,522)[i])
  # Coal dust, foundry embers and glancing firelight.
  if i==7:
   glow2(159+145*u,538,697,436,'#FF5E17',.41)
   glow2(1580+115*u,734,790,455,'#FF7119',.19)
   rnd=random.Random(281)
   for a in range(128):
    x=(rnd.random()*2436+u*rnd.uniform(131,588))%2560-432
    y=rnd.uniform(165,993)-u*rnd.uniform(100,244)
    if x>545 and y<703 and a%5:continue
    stroke(x,y,x+rnd.uniform(3,15),y-rnd.uniform(1,5),'#FFA339',rnd.uniform(.5,1.9),rnd.uniform(.4,.89))
  if i in (0,4):
   glow2(93+150*u,459,611,355,'#FFAD45',.22)
  if i==1:glow2(1332-483*u,210,745,265,'#FFE396',.22)
  # Mirror a hard cut with a brief train reflection at the edge of the glazing.
  if i in (0,3,7):
   if f<=4:travel.wipe((f+2)/29.,.72)
  if i in (2,4,6):
   if f>=20:travel.wipe((f-26)/29.,.84)
 shade(0,0,W,250,SHADE,.24,0)
 shade(0,681,W,399,SHADE,0,.14)
# Port lighting tracks the camera's changing elevation and the gantries crossing overhead.
looks={0:(.97,'#FFD14A',.21,750,181),1:(1.,'#FF903F',.20,430,204),3:(.94,'#73F5F9',.21,1378,251),7:(.95,'#FFC389',.26,1203,225),8:(1.,'#FB611E',.19,811,310),10:(1.,'#FFB447',.20,949,335),11:(.92,'#00C7E8',.17,690,480),13:(.98,'#FF7549',.16,624,121),14:(.87,'#5EACFF',.21,812,399),16:(1.,'#FFA545',.15,1254,168)}
def port(j,f):
 light,c,v,x,y=looks[j]
 if light<1:box(0,0,W,H,'#082043',1.-light)
 x+=(f-12)*(13 if j<10 else -29)
 glow2(x,y,1070,620,c,v)
 glow2(x,y,590,22,c,.49*v)
 if j in [7,8]:
  x=1288+(j-7)*410+f*18
  glow2(x,320,534,342,'#FFD3A5',.13)
 ext('freight',j*24+f,408)
def bare_port(j):
 with av.open(str(D/'freight/all.mp4')) as fp:
  vv=fp.streams.video[0];vv.thread_count=1
  lo=j*24
  fp.seek(round(lo/60/vv.time_base),stream=vv)
  for frame in fp.decode(video=0):
   n=round(frame.pts*frame.time_base*60)
   if n<lo:continue
   if n>=lo+24:return
   pix[:]=frame.reformat(format='bgra',src_colorspace='ITU709',dst_colorspace='ITU709').to_ndarray()
   yield n-lo

# Record with a single continuous longitudinal coordinate, even when models
# switch across speed classes. No titles are baked into these moving plates.
order='c70 hxd3 25b hxd3c sz11 hxd2 hxd1 25g nx70 gq70 p70 hxd1c x70 emu800 gz3 emu900 dg2 temu1000 wzs1 temu2000 hz19 emu3000 25k cd18 df4d hxd1d'.split()
def speed(k):
 return catalog[k]['speed'] if k in catalog else 130
def longitudinal(k,f):
 return detail('all',2520)[1]+sum(speed(e)/9 for e in order[:order.index(k)])+speed(k)*f/216.
def render():
 start=time.monotonic()
 for key in (sys.argv[1:] or order):
  if key not in trains or key in ('nx70','x70'):continue
  fn=out/(key+'.mp4')
  if fn.exists():continue
  j=trains.index(key)
  count=scene(key)
  cmd='ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 24 -sc_threshold 0 -crf 11 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  temp=out/(key+'.pending.mp4')
  op=sp.Popen(cmd+[str(temp)],stdin=sp.PIPE)
  for f in range(24):
   n=2520+j*24+f
   if key in panel0:view0(n,key,j,f)
   else:view1(n,key,j,f)
   op.stdin.write(memoryview(pix))
  op.stdin.close();assert op.wait()==0
  temp.replace(fn)
  print(key,count,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':render()
