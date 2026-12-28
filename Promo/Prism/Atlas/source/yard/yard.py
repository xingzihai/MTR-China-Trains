"""Hall of light. Original architectural landscape art projected on the shed's panorama wall.
The camera and train formations come from Shift. The title safe areas come from Prism."""
from prism import *
from pathlib import Path
import os,sys,csv
from PIL import Image
src=Path(__file__).resolve().parent
y=Path(os.getenv("YARD_TMP","/tmp/patlas/yard"))
y.mkdir(parents=True,exist_ok=True)
# Read just the numeric camera from the prior scene; leave its EGL renderer and caches untouched.
code=(src.parents[3]/'Shift/source/depot.py').read_text()
m=dict(globals())
exec(code[code.index('roster='):code.index('ctx=gl.')],m)
rig=m['rig']
roster=m['roster']
cities="青岛 长沙 郑州 武汉 芜湖 贵阳 深圳 合肥 北京 广州 无锡 太原 大连 上海 杭州 香港".split()
stations=list(csv.reader((src/'routes.tsv').open(),delimiter='\t'))
assert all(detail('all',1176+i*24)[0]==k==stations[i][0] for i,k in enumerate(roster))
colours=('55E7EB FF865B FF5358 76E89A F67466 80EB91 5DEA92 FF5454 FDA8C1 FFE165 FF5D5D FC595C 68B2FF 9FED60 FF6B7C 4ED987').split()
# Accent colours are art directed to keep exposure perceptually even on the backlit lightbox.
plates=('MAY FOURTH SQUARE','JUZIZHOU','ERQI SQUARE','JIANGHAN ROAD','JIUZI SQUARE','GUANSHANHU PARK','WINDOW OF THE WORLD','BAOGONG PARK','GARDEN EXPO PARK','CHEN CLAN ACADEMY','NANCHANSI','KAIHUASI STREET','ZHONGSHAN SQUARE','LUJIAZUI','LONGXIANGQIAO','WHAMPOA')
orange='#FF753A';aqua='#5DF4FF';warm='#FFDB88';night='#09182B';roof='#05101F';cream='#FFF4D6'
tex=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(src/'skyline.png')))
assert (tex.width(),tex.height())==(1672,941)
def clip(x,y,w,h):cv.clipRect(sk.Rect.MakeXYWH(x,y,w,h))
def fill(x,y,w,h,g):cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),g)
def beam(x,y,w,h,g):fill(x,y,w,h,gradient(x,y,x+w,y,g))
def vent(x,y0,w,h,a):
 # Split anodized mounting brackets. Paired top and lower faces catch reflections.
 beam(x,y0,w,h,[(roof,1),('#44658A',1),('#101D2D',1),('#102539',1),('#010715',1)])
 box(x+w*.25,y0,1,h,'#C2DDFB',.5)
 box(x+w-1,y0,1,h,a,.58)
 box(x-5,y0+h-12,w+10,11,'#0D1726')
 box(x-5,y0+h-12,w+10,1.5,'#A5C4DD',.65)
def mural(i):
 j=i//24
 a='#'+colours[j]
 t=(i%24)/24
 u=13*sin(i*.019)-12*cos(i*.03)
 # Each painting has edge bleed allowance. The Xiangjiang view isolates the city, bridge and green of
 # Orange Isle. The detailed image and broad out-of-focus side light are mapped independently.
 x=(j%4)*418+2
 y=(0,235,470,706)[j//4]+3
 w=414 if j!=1 else 180
 h=228
 im=sk.Rect.MakeXYWH(x,y,w,h)
 cv.save();clip(0,0,W,255)
 # Ceiling spill and backlight. Suppress excessive repeated detail in the reflection.
 box(0,0,W,260,night)
 xmid=1111-30*(t-.5)+u
 cv.drawImageRect(tex,im,sk.Rect.MakeXYWH(-240+u,-301,W+400,861),travel.sample)
 box(0,0,W,259,roof,.8)
 fill(0,0,W,259,gradient(0,0,W,0,[(night,.69),(a,.045),(night,.15),(a,.04),(night,.7)]))
 # Luminous central landscape in an inlaid curved lightbox. Keep buildings upright.
 zoom=1+.036*t
 sw=(w*1.19 if j!=1 else 444)*zoom
 sh=(h*1.12 if j!=1 else 540)*zoom
 if j==1:xmid+=8
 left=xmid-sw/2
 cv.drawImageRect(tex,im,sk.Rect.MakeXYWH(left,-2 if j!=1 else -137,sw,sh),travel.sample)
 # Feather into dark polished aluminium instead of a hard photo edge.
 fill(left-3,0,117,254,gradient(left-3,0,left+114,0,[(night,1),(night,.67),(night,0)]))
 fill(left+sw-98,0,102,254,gradient(left+sw-98,0,left+sw+4,0,[(night,0),(night,.7),(night,1)]))
 fill(left+sw+2,0,211,254,gradient(left+sw+2,0,left+sw+213,0,[(night,1),(night,0)]))
 fill(left-198,0,196,254,gradient(left-198,0,left-2,0,[(night,0),(night,1)]))
 shade(0,190,W,66,roof,0,.26)
 # Separate grazing rays on smoked, laminated glazing.
 for side in [-1,1]:
  X=966+side*600
  for q in range(6):
   X+=side*(63+q*27)
   quad(X+u,0,16+q*12,246,side*62,a,.034)
   quad(X+u,0,1.25,246,side*62,a,.34)
  glow2(960+side*615,223,382,134,a,.18)
 # Line-colour light moving behind the enamel face, with a reflected floor glow.
 go=-330+i%96*30
 glow2(go,230,459,45,cream,.35)
 glow2(591+u,142,314,178,a,.11)
 for z in range(2,241,3):box(0,z,W,1,roof,.039)
 glow2(xmid,152,300,250,warm,.064)
 # Station wall, machined rails, inlaid LED diffuser and metal trim. A single, fixed focal area.
 xx=696+u*.45
 cv.save();cv.translate(xx,0)
 for pos in (-206,193):vent(pos,0,14,57,a)
 for dx,dy,w,h,c in [(-242,42,477,172,roof),(-240,44,474,164,'#55748A'),(-239,46,472,160,'#192D44'),(-231,53,456,148,'#061225')]:
  cv.drawRoundRect(sk.Rect.MakeXYWH(dx,dy,w,h),9,9,paint(c))
 shade(-226,54,448,147,'#243E61',.46,0)
 box(-225,191,445,6,a)
 glow2(-10,193,252,27,a,.38)
 for pos in (-235,225):
  for k in (67,183):
   cv.drawCircle(pos,k,2.5,paint('#9BAFC8'))
   cv.drawCircle(pos,k-1,2.1,paint('#243351'))
 # Glints are reflections in the station glass. Station names remain set on the physical face.
 cv.save();clip(-228,54,450,137)
 for pos in (-33,47):
  quad(1800-((i*21)%2490)+pos,-10,29+pos/3,300,-140,'#A8CAFF',.066)
 cv.restore()
 txt(stations[j][1],-5,137,74,'#FFFFFF',1,0,0,.5,410,True)
 txt(plates[j],-5,176,24,a,1,1,0,.5,412,False)
 cv.restore()
 for X in (43,380,1478,1863):vent(X+u,0,19,242,a)
 box(0,238,W,24,roof)
 box(0,238,W,3,'#C1E6FF',.6)
 box(0,244,W,5,a,.84)
 for x in range(3,1921,115):box(x,244,3,6,roof,.88)
 box(0,252,W,2,'#447FA7',.75)
 cv.restore()
 # Soft caustic projected from the line light onto the moving shed.
 shade(0,255,W,103,roof,.18,0)
 glow2(988+sin(i*.056)*333,256,910,201,a,.24)
 for side in (-1,1):
  glow2(960+side*1020,470+88*sin(i*.067),455,435,a,.17)
 glow2(go,247,200,32,'#EFEEFF',.61)
def project(i):
 eye,v=rig(i)
 def xy(x,z):
  a=v@np.array([x,.07,z,1])
  return 960*(1+a[0]/a[3]),540*(1-a[1]/a[3])
 return xy
def process(i,a):
 p=i/384
 up=smooth((i-57)/94)*(1-smooth((i-270)/91))
 offset=35+round(59*up+51*smooth((i-290)/40))
 # Soft buoyancy in the wall and passing light, synchronized to camera crane.
 u=round(19*sin(i*.031)+7*cos(i*.019))
 pix[offset:]=a[:-offset]
 mural(i)
 fade=1-smooth((i-357)/21)
 q=project(i)
 if i>=41:
  alpha=smooth((i-41)/32)*fade
  v=i%24/24
  for d in (-1,1):
   x=d*2.45
   h,j=q(x,.5);l,b=q(x,3.74)
   for width,color,amount in [(42,orange,.24),(21,orange,.78),(9,warm,.98),(4,cream,1.)]:
    stroke(h,j+offset,l,b+offset,color,width,alpha*amount)
   for k in range(3):
    e=(v+k)*2.65+.55
    X,Y=q(x,e);X2,Y2=q(x,e+.58)
    stroke(X,Y+offset,X2,Y2,cream,8,alpha*(1-.24*k))
   x1,y1=q(x,1.3+v*2.24)
   glow2(x1,y1+offset,57,138,orange,alpha*.92)
 if i>=369:travel.wipe((i-386)/58,.94)
 stamp('all','depot',1176+i,1176,1560,True)
if __name__=='__main__':
 start=time.time()

 board=Image.new('RGB',(1600,900))
 if 'test' in sys.argv:
  for j,i in enumerate(range(10,384,24)):
   pic=Image.open(D/f'depot/qa{i:03}.jpg').resize((1920,1080))
   a=np.array(pic.convert('RGBA'))[:,:,[2,1,0,3]]
   process(i,a)
   board.paste(Image.fromarray(pix[:,:,2::-1]).resize((400,225)),(400*(j%4),225*(j//4)))
  board.save(y/'test.jpg',quality=94)
 else:
  reader=sp.Popen('ffmpeg -nostdin -loglevel error -threads 1 -i'.split()+[str(D/'depot/all.mp4')]+'-filter_threads 1 -f rawvideo -pix_fmt bgra -'.split(),stdout=sp.PIPE)
  cmd='ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -crf 13 -g 96 -keyint_min 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 60000'.split()
  write=sp.Popen(cmd+[str(y/'all.mp4')],stdin=sp.PIPE)
  a=np.empty_like(pix)
  gold={}
  for i in range(384):
   assert reader.stdout.readinto(a)==a.nbytes
   process(i,a)
   if i%24 in (0,11,23):gold[str(i+1176)]=pix[::9,::9,2::-1].copy()
   if i%24==10:
    if i in (10,34,130,202):save(y/f"shot-{i}.jpg",1280)
    print(i,cities[i//24],time.time()-start,flush=True)
    j=i//24
    board.paste(Image.fromarray(pix[:,:,2::-1]).resize((400,225)),(400*(j%4),225*(j//4)))
   write.stdin.write(memoryview(pix))
  write.stdin.close();assert write.wait()==reader.wait()==0
  board.save(y/'final.jpg',quality=94)
  np.savez(y/'samples.npz',**gold)
