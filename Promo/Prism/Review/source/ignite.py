"""MAGNET | a camera mounted directly in front of the leading maglev lamp.
Shot with the pack mesh, then cut to the common tunnel approach and passby.
python3 Promo/Prism/Review/source/ignite.py [assemble]
"""
import os,sys,inspect,time
from pathlib import Path
__here=Path(__file__).resolve().parent
# The camera source and its track meshes live in the shared project.
promo=__here.parents[2]
for sub in ['Velocity','Shift','Prism']:sys.path.insert(0,str(promo/sub/'source'))
import launch as camera
from prism import *
work=Path(os.getenv('IGNITE_TMP','/tmp/prism-firstwatch/ignite'))
work.mkdir(exist_ok=True,parents=True)
src=inspect.getsource(camera.shot)
start=src.index(' translate=')
stop=src.index(' cam=view(')
# Keep the original deferred materials and the physically attached lights. Dolly
# alongside the curved nose, finish dead on the bright star in the headlamp.
src=src[:start]+''' u=i/24
 ride=u*.62+.38*u*u*u
 h=np.array([2.94-2.06*ride,1.53+.58*ride,3.3-3.25*ride-1.11*ride**5])
 focus=np.array([.10+.495*ride,1.97+.095*ride,-1.635])
 ray=unit(h-focus)
 a=atan2(ray[0],ray[2])
 pitch=asin(ray[1])
 roll=-.092+.156*ride
 F=1760+214*ride+1477*max(0,(i-19)/4.)**3
''' +src[stop:]
src=src.replace('dist=t*430/3.6+4.15','dist=t*430/3.6+1.9').replace('min(52,6+98/pos[3])','min(115,6+121/pos[3])')
namespace=vars(camera).copy()
exec(src,namespace)
dolly=namespace['shot']
def go(i):
 fr,vp=dolly(i)
 pix[:]=fr[:,:,[2,1,0,3]]
 return vp
def macro():
 print("MAGNET",work,flush=True)
 t0=time.monotonic()
 for n in range(24):
  vp=go(n)
  pix.tofile(work/f"lamp{n:02}.buf")
  print(n,'time',time.monotonic()-t0,flush=True)
  save(work/f'raw{n}.jpg',832)
# Flight lines occupy the tunnel circumference. Projecting both ends at
# shutter time keeps the streaks short in the distance and long near camera.
def rush(q):
 t=q/60;v=smooth((t-.38)/.9)
 y=540-124*v;x=960+485*smooth((t-.68)/.5)
 span=1100
 a=(1-smooth((q-52)/13))*(.62+.38*strong(q-24,11))
 if a<.001:return
 r=random.Random(221)
 cv.save()
 for j in range(92):
  h=j*2*pi/92
  rad=6+r.random()*2.
  z=(r.random()*46-(q-24)*1.52)%46+2.5
  tx=rad*cos(h)-v*2;ty=(rad*.69)*sin(h)+v*1.1
  u=span/z;w=span/(z+.98+r.random()*2.9)
  c=('#6AEBFF','#F2AC6C','#E1F6FF')[j%3]
  amp=a*clamp((u-44)/81)*(.28+r.random()*.4)
  if amp<.001:continue
  ax=x+u*tx;ay=y+u*ty;bx=x+w*tx;by=y+w*ty
  stroke(ax,ay,bx,by,c,9,amp*.13)
  stroke(ax,ay,bx,by,c,2.3,amp)
 cv.restore()
def pillar(t):
 if not 0<=t<1:return
 # Two chevrons of a near trackside marker fly past in opposite
 # screen direction to the carriage lettering.
 x=-413+2698*t;dx=40+155*t
 quad(x-120,0,476,H,dx,SHADE,.22)
 quad(x-38,0,312,H,dx,SHADE,.38)
 quad(x,0,218,H,dx,SHADE,.92)
 quad(x+49,0,48,H,dx,'#213E52',.76)
 quad(x+192,0,10,H,dx,ICE,.58)
 quad(x+151,0,34,H,dx,ICE,.11)
 for y in [170,510,850]:
  p=x+dx*(1-y/H)
  quad(p-18,y,196,66,-40,'#F55A25',.71)
  quad(p-10,y,192,25,-19,'#FED181',.9)
  glow2(p+70,y+7,534,109,'#FE6129',.47)
def finish(q):
 if q<24:
  j=smooth((q-19)/5)
  if q<8:optic(0,q,24,1+.085*strong(q),-.65*strong(q),982,513,.4*strong(q))
  glow2(1045,535,1420,281,'#3BCFFF',.11+.32*j)
  glow2(1014,534,1400,9+77*j,'#ADEEFF',.4*j)
  glow2(1014,534,970,590,'#D1EFFF',.60*j)
 elif q<48:
  rush(q)
  v=(q-24)/24
  optic(1,q-24,26,1.83-.68*smooth(v),-.65-2*strong(q-24,20),970,520)
  print_copy(q-24,24)
  glow2(960,531,1700,421,'#FFEBD0',.54*strong(q-24,8))
 elif q<70:
  rush(q)
  optic(4,q-48,22,1.24-.23*smooth((q-48)/22),.52,928,467,(1-smooth((q-62)/8))*.96)
  glow2(334+(q-48)*73,509,74,1100,ICE,.63)
 else:
  v=strong(q-70,11)
  optic(0,q,96,1.001+v*.104,1.46*v,823,490,v)
  pillar((q-79.0)/5.2)
 if q<58:
  a=smooth((q+6)/10)*(1-smooth((q-44)/14))
  shade(0,576,W,504,SHADE,0,.96*a)
  cv.save();cv.translate(936,844)
  z=.98+.205*smooth(q/14)+.038*(q/24)
  cv.scale(z,z)
  wordmark(-316,0,165,a,1+5*strong(q,11))
  quad(128,-113,6,122,26,APR,a)
  txt('万象',187,-22,82,PAPER,a,0,-.16)
  cv.restore()
  txt('MTR 中国列车追加包   /   154 款编组',960,966,44,ICE,a,0,-.082,.5,0,True)
 if 'music' not in sys.argv:txt('AI 配音    曼波',1837,89,32,PAPER,smooth((q+3)/8)*(1-smooth((q-63)/14)),0,-.095,1,0,True)
 if q>90:glow2(1920-96*(95-q),465,870,1080,'#F37935',.55*(q-90)/6)
def compile_intro():
 t1=time.monotonic()
 board=Image.new('RGB',(4*400,5*225))
 grid=[0,7,16,23,24,32,38,46,48,55,62,70,73,75,78,80,81,82,88,95]
 path=work/('intro-music.mp4' if 'music' in sys.argv else 'intro.mp4')
 cmd=['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','60','-i','-','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-g','96','-keyint_min','12','-crf','14','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','60000',str(path)]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 for n in timeline_frames('short','launch',-1,0,96):
  if n<24:pix[:]=np.fromfile(work/f'lamp{n:02}.buf',dtype='u1').reshape(H,W,4)
  finish(n)
  if n in grid:
   j=grid.index(n)
   board.paste(Image.fromarray(pix[:,:,2::-1]).resize((400,225),Image.Resampling.LANCZOS),(j%4*400,j//4*225))
   print('frame',n,time.monotonic()-t1,flush=True)
  p.stdin.write(memoryview(pix))
 p.stdin.close();assert p.wait()==0
 board.save(work/('overview-music.jpg' if 'music' in sys.argv else 'overview.jpg'),quality=94,subsampling=0)
if __name__=='__main__':
 if 'assemble' not in sys.argv:macro()
 compile_intro()
