"""Fresh 60p station exposure and fast trackside foreground over the original Prism chase."""
from prism import *
from scipy.interpolate import PchipInterpolator
out=Path(os.environ.get('SURGE_TMP','/tmp/prism-firstwatch/surge'))
src=Path(__file__).resolve().parent
so=out/'surge.so'
if not so.exists() or (src/'surge.cpp').stat().st_mtime>so.stat().st_mtime:
 sp.check_call(['g++','-fPIC','-shared','-O3','-ffast-math','-march=native','-fopenmp','-std=c++17','-I',str(src.parents[1]/'source'),str(src/'surge.cpp'),'-o',str(so)])
dll=ct.CDLL(str(so))
dll.chase.argtypes=[imptr,imptr,np.ctypeslib.ndpointer(dtype='f4',flags='C_CONTIGUOUS')]
dll.chase.restype=None
def interp(*points):
 x=np.asarray(points)
 return PchipInterpolator(x[:,0],x[:,1:],axis=0)
# Frame, magnification, anchor, roll, radial shutter. Cuts hidden by moving masts.
path=interp(
 (0,1.48,593,602,-3,1.25),(12,1.126,700,550,-.57,.08),(19,1.14,691,565,-.1,.22),
 (23,1.23,645,552,.75,.36),(26,1.42,695,548,1.12,.95),(41,1.17,806,537,1.18,.14),
 (46,1.186,844,538,.51,.33),(50,1.112,917,537,-.44,.7),(63,1.036,933,524,-.52,.24),
 (70,1.05,954,524,-.06,.22),(74,1.21,1195,474,1.26,.54),(85,1.108,1191,475,.52,.06),
 (92,1.179,1360,442,-.49,.44),(96,1.26,1310,498,-1.29,1.24),(105,1.06,1099,517,-.51,.04),
 (114,1.044,975,520,-.16,.02),(119,1.023,964,505,0,.22),(122,1.148,963,524,.24,.68),
 (135,1.014,955,528,.04,0),(143,1.02,1045,540,.1,.08),(151,1.14,1276,566,.47,.24),
 (163,1.049,1126,514,.26,.03),(178,1.072,1090,515,-.61,.09),(186,1.21,1263,548,-1.44,.21),
 (191,1.27,1352,595,-1.71,.4),(192,1.105,1190,519,.89,1.13),(198,1.04,1125,498,.43,.18),
 (211,1.27,995,556,-1.64,.18),(215,1.298,991,575,-1.36,.35),(216,1.414,987,580,-2.2,1.59),
 (224,1.16,976,557,-1.08,.18),(235,1.135,931,557,-.62,.35),(239,1.178,891,571,.06,.66),
 (242,1.324,854,606,2.71,.97),(253,1.084,887,549,1.01,.12),(262,1.253,716,596,-1.11,.44),
 (263,1.338,655,578,-1.45,1.34),(264,1.,960,540,0,0),(274,1.,960,540,0,0),
 (279,1.048,1020,525,-.48,.61),(282,1.077,1107,565,.39,1.21),(287,1.128,1176,571,-.8,.78))
def data(i):
 z,x,y,tilt,blur=path(i)
 accel=(strong(i-96,5) if 96<=i<103 else 0)+(strong(i-216,8) if i>=216 else 0)
 amp=sin((i-278)*pi/9.) if 278<i<287 else 0
 impulse=amp*.82+accel
 dx=12*cos(i*1.92)*impulse;dy=8*sin(i*1.71)*impulse
 wx=wy=r=0
 for j,vel,width,roll in [(23,373,197,-.148),(47,416,213,-.19),(91,439,127,-.12),(238,463,171,.127),(262.5,577,247,.128)]:
  if abs(i-j)<4:
   wx=960+(i-j)*vel;wy=width;r=roll
 dark=.26*smooth((i-184)/7) if i<192 else .088*max(0,sin((i-257)*pi/7)) if 257<=i<264 else 0.
 return np.array([z,x,y,tilt,dx,dy,blur,wx,wy,r,dark,amp],dtype='f4')
def main():
 start=time.monotonic()
 flags='-an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 14 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
 cmd='ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i -'.split()+flags+[str(out/'race.mp4')]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 refs={};n=0
 for movie,cnt in [(P/'comic/short.mp4',264),(out/'station.mp4',24)]:
  pipe=sp.Popen(['ffmpeg','-loglevel','error','-nostdin','-threads','1','-i',str(movie),'-frames:v',str(cnt),'-filter_threads','1','-f','rawvideo','-pix_fmt','bgra','-'],stdout=sp.PIPE)
  for j in range(cnt):
   assert pipe.stdout.readinto(spare)==spare.nbytes
   dll.chase(pix,spare,data(n))
   stamp('short','race',936+n,936,1224,True)
   if n%24 in (0,11,23):refs[str(936+n)]=pix[::9,::9,2::-1].copy()
   p.stdin.write(memoryview(pix))
   if n%24==9 or n in (0,23,48,96,120,191,192,216,238,263,264,276,279,281,284,287):
    save(out/f'f{n:03d}.jpg',640)
    print(n,round(time.monotonic()-start,2),flush=True)
   n+=1
  assert pipe.wait()==0
 p.stdin.close();assert p.wait()==0 and n==288
 np.savez(out/'race.npz',**refs)
if __name__=='__main__':main()
