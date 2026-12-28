"""Intercut the 3D container port with ten panoramic plates in Shift's deferred renderer.
The plates are projections for the horizon and reflection probes, never the actual train."""
from prism import *
import time
src=Path(__file__).resolve().parent
out=Path(os.getenv("FREIGHT_OUT","/tmp/patlas/freight"))
out.mkdir(parents=True,exist_ok=True)
def build():
 s=(D/'lens.cpp').read_text()
 def patch(a,b):
  nonlocal s
  assert a in s
  s=s.replace(a,b,1)
 patch('extern "C" void frame',(src/'fragment.hpp').read_text()+'\nextern "C" void frame')
 patch('const bool wet=', 'const int panel=mode-10; const Atlas atls(sky,panel,u); const bool wet=')
 patch('int worldOffset=', 'hue=mix(hue,atls.sample(20,330,.3f),.56f); accent=mix(accent,atls.sample(340,470,.6f),.39f);int worldOffset=')
 a=s.index('  auto scn=')
 b=s.index('  for(int i=0;',a)
 s=s[:a]+s[b:]
 a=s.index('    int ix=')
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
city={'sz11':0,'hz19':1,'dg2':2,'wzs1':3,'gz3':4,'cd18':5,'25b':6,'25g':7,'25k':8,'df4d':9,'hxd1d':10}
atlas=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(src/'plates.png'),'-filter_threads','1','-pix_fmt','rgb24','-f','rawvideo','-']),dtype=np.uint8).reshape(1536,1024,3)
def portrait(n,k,j,f):
 u=f/24.
 key,d,p,a=detail('all',n)
 assert k==key
 i=city[k]
 z0=(1.015,1.09,1.033,1.097,1.014,1.0,1.14,1.103,1.0,1.0,1.)[i]
 z1=(1.096,1.02,1.138,1.015,1.105,1.,1.025,1.019,1.,1.,1.)[i]
 if i<10:
  renderer.frame(pix,car(k),atlas,0,d,catalog[k]['speed'],strong(f,9),p/154.,n/60.,0,nt,0.,.0,10+i,u)
 else:
  travel.frame(k,d,p/154.,strong(f,8),n/60.,2,u,0.)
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
  travel.optic(1.014+.071*sin(pi*q/96.)**4)
  travel.window(q/96.,n/60.)
  if j==20 and f>16:travel.wipe((f-25)/32.,.90)
 else:
  travel.optic(z0+(z1-z0)*u,(u-.5)*1.38*(-1 if i%2 else 1),ax=846,ay=480)
  # Mirror a hard cut with a brief train reflection at the edge of the glazing.
  if i in (0,3,4,7):
   if f<=4:travel.wipe((f+2)/29.,.72)
  if i in (2,3,4,6):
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
def go():
 test='test' in sys.argv
 start=time.time()
 raw=sp.Popen('ffmpeg -nostdin -v error -threads 1 -i'.split()+[str(D/'freight/all.mp4')]+ '-filter_threads 1 -vf scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgra -'.split(),stdout=sp.PIPE)
 flags='-an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
 if not test:op=sp.Popen('ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i -'.split()+flags+[str(out/'all.mp4')],stdin=sp.PIPE)
 for j,k in enumerate(trains):
  for f in range(24):
   if j<17:
    assert raw.stdout.readinto(pix)==pix.nbytes
   if test and f!=12:continue
   n=2520+j*24+f
   assert detail('all',n)[0]==k
   if k in city:portrait(n,k,j,f)
   else:port(j,f)
   if j<17:stamp('all','freight',n,2520,2928,True)
   else:stamp('all','window',n,2928,3024,True)
   if f==12:
    save(out/('p%02d.jpg'%j),824)
    print(k,n,round(time.time()-start,1),flush=True)
   if not test:op.stdin.write(memoryview(pix))
 assert raw.wait()==0
 if not test: op.stdin.close();assert op.wait()==0
if __name__=='__main__':go()
