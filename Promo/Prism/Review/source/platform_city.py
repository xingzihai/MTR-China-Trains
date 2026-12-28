"""City lightboxes. Author original vector art at wall resolution, then project
into the portal and the driver's side glass before the oncoming consist passes.
Accepts the two conformed PRISM plates and the Velocity head transparency."""
import os,sys,math,random,subprocess as sp,csv
from pathlib import Path
from math import sin,cos,pi
import numpy as np
import skia as sk
from PIL import Image
out=Path(os.environ.get('PLATFORM_TMP','/tmp/prism-firstwatch/platform'))
out.mkdir(exist_ok=True,parents=True)
prism=Path(os.getenv('PRISM_TMP','/tmp/prism'))/'segments'
vel=Path(os.getenv('VELOCITY_TMP','/tmp/speed'))/'frames'
source=Path(__file__).resolve().parents[2]
rows=list(csv.reader((source/'逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[62:78]
cities=[r[3].split()[0]for r in rows]
keys=[r[-1] for r in rows]
assert keys=='sh14 cz1 cd3 xz1 xa2 sh1 fz1 lz1 bs1 nb1 cd1 sy1 nt1 hh1 nn1 sjz1'.split()
hues='56F4FF FFD16F FF9AAD A1F0E2 FFC180 83D9FF 7FF1C9 FFBA6D 75E4FF 82DEFF F6AFCE FDB776 FAD491 97FFF1 82FFD6 EAB488'.split()
font=sk.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',2)
w,h=1920,1080
white='ECF9FF';black='071527';blue='144067'
def paint(c,a=1):return sk.Paint(Color=(min(255,max(0,round(255*a)))<<24)|int(c,16),AntiAlias=True)
def rect(x,y,w,h,c,a=1):cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),paint(c,a))
def line(x,y,x2,y2,c,width=3,a=1):
 p=paint(c,a);p.setStrokeWidth(width);cv.drawLine(x,y,x2,y2,p)
def dot(x,y,r,c,a=1):cv.drawCircle(x,y,r,paint(c,a))
def path(points,c,a=1):
 p=sk.Path();p.moveTo(*points[0])
 for x,y in points[1:]:p.lineTo(x,y)
 p.close();cv.drawPath(p,paint(c,a))
def word(text,x,y,size,c,a=1,al=.5):
 ft=sk.Font(font,size);cv.drawString(text,x-al*ft.measureText(text),y,ft,paint(c,a))
def arch(x,y,l,r,c,width=5):
 p=sk.Path();p.moveTo(x-l,y)
 for i in range(1,61):
  t=i/30-1;p.lineTo(x+t*l,y-r*(1-t*t))
 pen=paint(c);pen.setStyle(sk.Paint.kStroke_Style);pen.setStrokeWidth(width);cv.drawPath(p,pen)
def mural(j,wide):
 global cv
 W,H=(1160,285) if wide else (568,518)
 s=sk.Surface(W,H);cv=s.getCanvas();c=hues[j];rnd=random.Random(551+j)
 rect(0,0,W,H,'051023');rect(4,4,W-8,H-8,c,.22);rect(10,10,W-20,H-20,black)
 rect(0,7,W,5,c);rect(0,H-18,W,7,c)
 rect(15,14,W-30,14,c,.28)
 for q in range(23):rect(15,H-30-q*8,W-30,8,c,.18*(1-q/24))
 for q in range(10):rect(q*W/10,0,1.5,H,c,.14)
 for y in range(15,H-16,5):rect(9,y,W-19,1,c,.05)
 for n in range(50):
  x=rnd.randint(30,W-35);y=rnd.randint(35,H-39);dot(x,y,rnd.choice([1,1,2]),white,.58)
 # Large destination name and independent branch colours.
 if wide:
  word(cities[j],278,203,140,white)
  rect(55,65,17,164,c)
  for n in range(3):line(492+n*24,201,524+n*24,89,c,11,.5+.21*n)
  cv.translate(837,146);cv.scale(.96,.93)
 else:
  word(cities[j],284,164,137,white)
  line(112,190,456,190,c,3,.69)
  cv.translate(284,340);cv.scale(1.04,1.09)
 dot(80,-31,86,c,.17);dot(80,-31,76,c,.22)
 for n in range(24):
  x=-238+n*20;k=rnd.randrange(13,92)
  rect(x,75-k,17,k,'1A354E');rect(x,75-k,2,k,c,.65)
  for r in range(k//10):rect(x+6,70-r*10,7,3,c,rnd.uniform(.2,.6))
 def tower(x,y,L,levels):
  rect(x-3,y-38*levels-15,6,40*levels+14,c)
  for n in range(levels):
   r=L*(1-n*.11);v=y-38*n
   rect(x-r*.63,v-18,1.26*r,22,black)
   for q in range(-3,4):rect(x+r*q*.196-2.5,v-19,5,24,c)
   path([(x-r,v-26),(x-.71*r,v-25),(x,v-54),(x+r*.71,v-25),(x+r,v-26),(x+.77*r,v-15),(x-r*.77,v-15)],c)
   line(x-r*.64,v+1,x+r*.64,v+1,white,3)
 def bridge(style):
  line(-218,48,218,48,white,7)
  if style==0:
   for i in [-1,0,1]:
    x=i*128;arch(x,45,64,59,c,6)
    for r in range(-5,6):line(x+10*r,42,x+10*r,-14+59*(10*r/64)**2,c,2)
    rect(x-64,50,11,32,c)
  elif style==1:
   for x in [-91,91]:
    for dx in (-1,1):
     for n in range(7):line(x+dx*(15+12*n),46,x,-62+n*9,c,2.5)
    rect(x-6,-73,12,154,white)
  else:
   arch(0,45,191,120,c,9)
   for x in range(-162,180,18):line(x,45,x,45-120*(1-(x/191)**2),c,2)
   for x in [-161,161]:rect(x-4,47,8,34,c)
 if j in (0,5):
  for y,r in ((21,37),(-63,21)):
   dot(-84,y,r,c);dot(-84,y,r*.75,black);line(-84-r,y,-84+r,y,white)
  rect(-87,-113,5,195,white)
  for x in [-1,1]:line(-84,18,-84+x*51,80,c,7)
  path([(0,82),(1,-66),(49,-71),(66,82)],c)
  path([(13,-55),(38,-56),(31,-33),(15,-33)],black)
  for n in range(6):rect(85+3*n,45-22*n,69-6*n,24,c)
  rect(118,-113,3,136,c)
  if j==5: tower(-177,80,52,2)
 elif j==1: # sculptural lotus
  for i in [3,-3,2,-2,1,-1,0]:
   cv.save();cv.translate(0,82);cv.rotate(i*20)
   path([(0,0),(-47,-83),(-33,-146),(0,-188),(33,-146),(47,-83)],c)
   path([(0,-13),(-39,-83),(-26,-145),(0,-176),(26,-145),(39,-83)],black)
   line(0,-13,0,-173,c,2);cv.restore()
 elif j in (2,10):
  for sgn in [-1,1]:
   dot(sgn*71,-47,43,c);dot(sgn*71,-47,35,black)
  dot(0,0,88,white)
  for sgn in [-1,1]:
   dot(sgn*39,5,25,black);dot(sgn*36,-1,7,white)
  dot(0,37,10,black)
 elif j in (3,4,6,8,11,12,13):
  if j in (4,8): # square gatehouses
   rect(-154,38,308,44,c)
   for x in [-90,0,90]:dot(x,67,18,black);rect(x-18,67,36,17,black)
   tower(0,38,154 if j==8 else 102,2 if j==8 else 3)
  elif j==13:
   path([(-178,78),(-149,-6),(0,-93),(149,-6),(178,78)],c)
   path([(-163,74),(-134,0),(0,-82),(134,0),(163,74)],black)
   for x in [-110,-70,-30,30,70,110]:line(0,-86,x,-1,c,3)
   line(-152,0,152,0,c,8);rect(-30,13,60,65,c)
  elif j==6:
   tower(0,82,83,4)
   for x in [-145,145]:tower(x,82,56,2)
  elif j==12:
   path([(-196,77),(-99,-4),(0,-5),(67,-66),(196,77)],black);tower(51,8,48,3)
  elif j==3:
   tower(0,82,125,3);rect(-190,70,380,9,c)
   for x in [-151,151]:tower(x,82,59,2)
  else:
   tower(0,82,96,2)
   for x in [-146,146]:tower(x,82,52,1)
   line(-218,13,218,13,c,5);rect(-3,-106,6,104,c)
 else:bridge({7:0,9:1,14:2,15:2}[j])
 line(-246,82,246,82,c,5)
 for i in range(22):
  x=rnd.randrange(-200,175);rect(x,89+i%4*6,rnd.randrange(12,52),2,c,.5)
 return s.makeImageSnapshot()
samp=sk.SamplingOptions(sk.FilterMode.kLinear)
def sign(img,x,y,w,h,skew,alpha=1):
 cv.save();cv.translate(x,y);cv.skew(0,skew)
 cv.drawImageRect(img,sk.Rect.MakeXYWH(0,0,w,h),samp,paint(white,alpha))
 cv.restore()
def orient(j,i):
 global cv
 q=j*24+i
 c=hues[j]
 if j<8:
  # A continuous illuminated fascia, following the receding ceiling.
  y=8+5*sin(q*.065);x=450+5*sin(q*.14)
  sign(wide[j],x,y,690,158,.037,.98)
  for idx in range(2):
   line(x+idx*5,y+161+idx*7,x+686,y+185+idx*7,c,3,.53)
  # Where the lens is wide enough, an illuminated lattice through the moving wall.
  d=left[j][i]
  for z in range(9):
   a=(z*63+q*11)%(9*63)
   if a>=d:continue
   rect(a,235+a*.17,6,420-a*.17,c,.36)
   rect(a,242+a*.17,2,390-a*.17,white,.28)
   dot(a,364+65*sin(a*.018+q*.07),6,c,.86)
  if 59<=q<=160:
   # Refit the location on the right-hand, independently parked panel.
   rect(1352,828,507,83,black,.89)
   rect(1352,828,8,83,'FFA0B8')
   word('成都 3 号线',1833,893,59,'77F6FF',1,1)
   for u in range(3):rect(1381+19*u,863,12,12,'FFABCF',1-.2*u)
 else:
  # Approach from the left tunnel wall. Pass the lens before the opposing train.
  cv.save()
  clip=sk.Path()
  for i0,(xx,yy) in enumerate([(82,160),(149,128),(742,126),(742,596),(117,650),(42,610)]):
   if i0==0:clip.moveTo(xx,yy)
   else:clip.lineTo(xx,yy)
  clip.close();cv.clipPath(clip,True)
  a=i/16
  right=607-80*a-588*a**6
  z=1.+.41*a
  if right>0:
   x=right-388*z
   sign(tall[j],x,354-196*z,388*z,378*z,.083)
   line(right+2,109,right+2,660,c,7,.85)
  cv.restore()
  rect(412,802,182,63,black,.9)
  line(414,854,583,854,c,3)
  word('迎面列车',501,846,37,c)
def compose():
 global cv,wide,tall,left
 wide=[mural(j,True) for j in range(8)]
 tall=[mural(j,False)for j in range(16)]
 left=[]
 for j,k in enumerate(keys[:8]):
  xx=np.memmap(vel/(k+'.buf'),dtype='u1',mode='r',shape=(1080,1920,4))[:,:,3]
  l=np.where(xx>80)[1].min()
  def sm(f):f=min(1.,max(0.,f));return f*f*(3-2*f)
  def edge(n):
   a=sm((n-44)/18)*(1-sm((n-169)/18))
   return l-(1194+510*a-l)*(.03+.24*n/192+.12*a)-20
  left.append([edge(n) for n in range(j*24,(j+1)*24)])
 cmd='ffmpeg -nostdin -y -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
 preview='test' in sys.argv
 if not preview:op=sp.Popen(cmd+[str(out/'platform.mp4')],stdin=sp.PIPE)
 pix=np.empty((1080,1920,4),dtype='u1')
 surface=sk.Surface(pix,colorType=sk.ColorType.kBGRA_8888_ColorType)
 cv=surface.getCanvas()
 board=Image.new('RGB',(4*464,4*261))
 refs={}
 for h0 in range(2):
  p=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(prism/('all-061.mp4'if h0==0 else 'all-069.mp4')),'-filter_threads','1','-pix_fmt','bgra','-f','rawvideo','-'],stdout=sp.PIPE)
  for n in range(192):
   assert p.stdout.readinto(pix)==pix.nbytes
   j=h0*8+n//24;i=n%24
   orient(j,i)
   if i in (0,10,23):refs[str(j*24+i)]=pix[::9,::9,2::-1].copy()
   if i==8:
    print(j,keys[j],flush=True)
    im=Image.fromarray(pix[:,:,2::-1]).resize((464,261),Image.Resampling.LANCZOS)
    board.paste(im,(j%4*464,j//4*261))
    board.save(out/'frames.jpg',quality=95)
   if not preview:op.stdin.write(memoryview(pix))
  assert p.wait()==0
 if not preview:
  op.stdin.close();assert op.wait()==0
  np.savez(out/'platform.npz',**refs)
if __name__=='__main__':compose()
