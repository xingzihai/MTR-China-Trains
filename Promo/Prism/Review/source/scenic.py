"""Eight illustrated tram cities. Draw the district vista behind actual vehicle geometry.
Each panorama is a local landmark study and does not imply a street-level view of the line.
Run with the same paths as Prism, using python3 scenic.py or python3 scenic.py test.
"""
from prism import *
from PIL import ImageDraw as Draw,ImageFilter
work=Path(os.getenv('SCENIC_TMP','/tmp/prism-firstwatch/scenic'))
work.mkdir(exist_ok=True,parents=True)
srcdir=Path(__file__).resolve().parents[3]/'Velocity/source'
source=(srcdir/'speed.cpp').read_text().replace('(int)(metres*2.7f+36)','(int)(187.f-3.3*phase)').replace('645+((j-597)*.91f)','j').replace('row*8192','row*2200').replace('V{.87f,.95f,1.04f}','V{1.09f,1.f,1.f}').replace('if(track!=3 && h<7.05f)','if(track!=3 && h<2.5f)').replace('float e=v.spot;', 'float e=v.spot;').replace('ht<2.95f','ht<.48f')
source=source.replace('if(exhaust>.001f){','if(j>=615&&j<880){base=base+V{249,209,169}*(.092f*glow((i-296.f-89.f*cosf(j*1.9f+phase*.16f))*.009f));} if(exhaust>.001f){')
(work/'scenic.cpp').write_text(source)
sp.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-std=c++17','-fPIC',str(work/'scenic.cpp'),'-o',str(work/'scenic.so')])
sc=ct.CDLL(str(work/'scenic.so'))
sc.frame.argtypes=lib.frame.argtypes
sc.frame.restype=None
keys='lr5 sy ha hs njql ts gzhp sytr'.split()
def rgb(s):return tuple(bytes.fromhex(s)) if isinstance(s,str) else s
def tint(u,v,a):return tuple(round((1-a)*i+a*j) for i,j in zip(rgb(u),rgb(v)))
def scenery(k):
 n=keys.index(k)
 r=random.Random(809+n)
 a=r.randint;u=r.uniform;pick=r.choice
 W=2200
 top,sky,lit,sea,deep=('163259 3899C9 FFAE8F 3287A7 152542','395EA7 5FB2E4 FFC8B2 4A82B6 272041','1E4567 48A59F FFC894 2C8684 102B41','2C2B56 9D526D FF9F51 993A43 351C34','221F50 A45F8B FFA064 635984 211D40','38326E B97862 FFD094 8A5363 35213F','282F61 CE597A FFAA61 C44168 241D41','483B8A F1677F FFD46C 2099B8 1A1646')[n].split()
 xx,yy=np.ogrid[0:1080:4,0:W:4]
 y=np.interp(np.arange(0,1080,4),[0,210,535,616,618,705,1079],[0,1,2,2,3,3,4])
 ss=[rgb(q) for q in [top,sky,lit,sea,deep]]
 grad=np.stack([np.interp(y,range(5),ch) for ch in zip(*ss)],1)[:,None,:].astype('f')
 sx,sy=[(713,319),(565,345),(560,330),(520,373),(618,368),(699,342),(405,357),(338,425)][n]
 radi=(yy-sx)**2+(xx-sy)**2
 glow=(np.exp(-radi/65039.)*.51+np.exp(-radi/200000.)*.18)[:,:,None].astype('f')
 im=Image.fromarray((grad*(1-glow)+glow*np.array([255,231,175],dtype='f')).clip(0,255).astype('u1')).resize((W,1080))
 dr=Draw.Draw(im)
 def P(p,c):dr.polygon(p,fill=rgb(c))
 def L(p,c,t=2):dr.line(p,fill=rgb(c),width=t,joint='curve')
 def B(x,y,w,h,c):dr.rectangle((x,y,x+w,y+h),fill=rgb(c))
 def O(x,y,rx,ry,c):dr.ellipse((x-rx,y-ry,x+rx,y+ry),fill=rgb(c))
 for j in range(65):
  x=a(0,2200);v=a(124,437);width=a(22,337)
  O(x,v,width,a(1,5),tint(sky,lit,min(.99,v/514.+u(.00,.27))))
 R=91 if n in (3,7) else 61
 O(sx,sy,R,R,'FFFCCE')
 for j in range(7):B(sx-R-30,sy+11+j*10,2*R+60,1+j//4,tint('FFFCCD',lit,.56))
 for j in range(3):
  v=(357 if n in (0,5) else 481 if n!=7 else 573)+j*38
  y2=lambda x: v+38*sin(x*.009+n+j)+20*sin(x*.015+1.2*j)+6*sin(x*.051+j*4)+a(-3,4)
  P([(i,y2(i)) for i in range(0,W+8,7)]+[(W,617),(0,617)],tint(lit,deep,.28+j*.17))
 def tower(x,y,w,c,s=10):
  B(x,y,w,620-y,c)
  B(x,y,w*.25,620-y,tint(c,deep,.5));B(x,y,w,2,lit)
  for i in range(int(x)+3,int(x+w-3),s):
   for j in range(int(y)+5,616,s):
    B(i,j,s*.54,s*.45,tint(c,pick(['A3EAFF',lit,'FFFFBD']),pick([.094,.123,.142,.6,1,.17])))
 for x in range(-50,W,32):
  tower(x,a(382 if n in [0,4,6] else 499,580),a(21,55),tint(sky,deep,.55),8)
 def eave(x,y,w,h,roof):
  grid=[]
  for m in range(-25,26):
   z=m/25
   grid.append((x+z*w,y-abs(z)**4*h*.54))
  P([(x-w*.5,y-h),(x+w*.5,y-h)]+grid[::-1],roof)
  for m,p in enumerate(grid):L([(x+(m-25)*w/50.,y-h),p],tint(roof,deep,.28),2)
  L(grid,'FEC779',4)
  L([(x-w*.5,y-h),(x+w*.5,y-h)],'FFEFAC',3)
 if n==0:
  # Tall slab estates facing the mountains of the New Territories.
  for x in range(205,2170,172):
   y=pick([177,235,286,323,399]); c=pick(['476594','458EBA','C79A85','5286A3'])
   tower(x,y,137,c,14)
   for j in (0,42,91,131):
    B(x+j,y-6,7,619-y,tint(c,'FFD7AB',.47))
    B(x+j+7,y-1,3,616-y,tint(c,deep,.63))
   B(x+19,y-17,56,17,c)
  for x in range(80,2150,462):
   B(x,434,84,176,'1C334D')
   for j,col in enumerate(('E5374E','299DA5','F76039')):
    B(x+4,439+j*57,74,49,col)
    for l in range(8):B(x+6+l*8,441+j*57,4,38,tint(col,'FFEDB5',.58))
 elif n==1:
  # Shenyang palace pavilion
  for x,v in [(53,452),(819,444),(1500,460),(418,332)]:
   B(x-168,v,336,610-v,'B33235')
   for i in range(-141,142,47):
    B(x+i,v+23,25,609-v-23,'4C243B')
    B(x+i,v+28,22,48,'F79251')
    for j in range(0,22,6):B(x+i+j,v+28,2,48,'8C243A')
   B(x-183,v-10,366,33,'236370')
   for j in range(-181,182,10):B(x+j,v-7,5,23,'B9CDA2')
   eave(x,v,241,77,'C95B24')
   if x==418:
    B(x-111,v-100,222,22,'17636A')
    P([(x,v-189),(x+120,v-180),(x+134,v-146),(x-120,v-146)],'DD6B27')
    eave(x,v-91,184,79,'DF8625')
    B(x-6,v-198,12,29,'FFB539')
    O(x,v-200,10,8,'FFEF84')
  B(0,548,W,70,'963440')
  for j in range(350):
   x=a(0,W);v=a(537,612)
   O(x,v,16,8,'E7F7FE')
 elif n==2:
  x=404
  for i in range(7):
   v=549-54*i;w=81-i*6
   B(x-w,v,2*w,65,'E48C42')
   B(x-w,v,w*.55,62,'A15843')
   B(x+w*.60,v,w*.4,62,'FFBC67')
   for j in (-.65,0,.65):
    O(x+w*j,v+30,6,10,'703234');B(x+w*j-6,v+29,12,13,deep)
   eave(x,v+6,w*1.46,16 if i<6 else 39,'23626A')
  P([(x,176),(x-40,199),(x+40,199)],deep);O(x,177,5,5,lit)
  for j in [15,175,598,843,1075,1490]:
   B(j-60,541,139,78,'EBCC9C');eave(j,534,114,39,'225468')
   for k2 in range(-40,64,20):B(j+k2,559,14,33,'8B4943')
 elif n==3:
  for x,v in [(230,236),(343,148),(531,339),(785,267)]:
   P([(x-14,v),(x+13,v),(x+34,617),(x-35,617)],'462839')
   L([(x+13,v),(x+33,617)],'D86436',5)
   for j in range(v,586,38):B(x-16,j,33,4,'BA5144')
  x=449
  P([(x-33,278),(x+34,278),(x+82,496),(x+51,577),(x-56,577),(x-88,492)],'341F37')
  for j in range(189,601,43):
   B(x-86,j,175,7,deep);B(x-87,j,175,2,'F98D3A')
   L([(x-82,j),(x+86,j+43),(x+86,j),(x-82,j+43)],'794042',4)
  for i in [-90,-26,26,81]:
   B(x+i,192,8,424,'211F38')
  for dx in range(-480,113,28):
   y2=273-dx*.435
   L([(x+dx,y2),(x+dx+29,y2-13),(x+dx,y2+36),(x+dx+29,y2+23)],deep,6)
   L([(x+dx,y2+33),(x+dx+29,y2+20)],'FB8739',3)
 elif n==4:
  x=412
  tower(x-82,282,149,'572F5B',10)
  tower(x-60,231,99,'354673',10)
  tower(x-13,171,40,'5F4563',7)
  B(x+12,108,4,88,'FDC465')
  for dx in [-64,-10,34,53]:
   B(x+dx,249 if dx!=53 else 295,4,299,'EE9869')
  for x in [133,701,995,1384]:tower(x,a(343,452),92,'4D335E',8)
  B(0,550,W,78,'322643')
  for j in range(0,W,26):B(j,535,16,22,'322643')
  for x in [224,891,1610]:
   B(x-60,449,120,89,'AA383C')
   for v in [421,465,505]:eave(x,v,95+(v-421)*.31,42,'60344C')
 elif n==5:
  P([(12,632),(125,496),(201,432),(247,227),(376,136),(558,149),(679,205),(730,392),(697,468),(836,621)],'994630')
  for j in range(1450):
   x=a(215,711);y=a(153+round((x-462)**2*.00168),580)
   L([(x,y),(x+a(-17,19),y+a(4,46))],pick(['743F38','BA6243','E28953','9D5A45','AB4231']),a(1,5))
  for j in range(237,500,53):
   for x in range(a(263,288),659,32):
    O(x,j,9,11,'522B2C');B(x-9,j,18,15,'522B2C')
   L([(231,j+17),(693,j+17)],deep,6);L([(232,j+15),(689,j+15)],lit,2)
   L([(522,j+17),(420,j+67)],deep,5)
  for j in range(781):
   x=a(66,847);v=a(0,60)+((602 if j%3 else 138)+round((x-435)**2*.00188))
   O(x,v,a(4,21),a(1,11),pick(['614534','4F4833','374533','756440']))
 elif n==6:
  for x,v in [(83,355),(546,242),(1360,266),(1900,324)]:
   L([(x-39,636),(x,v-85),(x+46,617)],'6C294B',16)
   L([(x+122,v),(x-379,v)],'702345',20)
   L([(x+128,v-8),(x-376,v-8)],'FF8C50',5)
   B(x-29,v-38,56,67,'7C263B');B(x-54,v+14,121,28,'C6372F')
   for dx in [-352,-235,-107,116]:
    L([(x+dx,v),(x,v-89)],'612145',4)
   L([(x-203,v),(x-201,v+132),(x-174,v+132),(x-174,v)],'602044',3)
   B(x-241,v+122,109,44,'AD352D')
   for i in range(0,109,8):B(x-241+i,v+124,2,37,'FC885C')
  for j in range(4):
   for i in range(-67,2200,128):
    c=pick(['883241','175C7F','214065','D34932'])
    B(i,596-j*36,125,35,c)
    for p2 in range(0,123,6):B(i+p2,597-j*36,2,33,tint(c,'FFB675',.45))
 else:
  for x,v,w in [(137,277,94),(598,238,92),(748,314,86),(914,390,65),(1578,290,94)]:
   for y2 in range(v,618,6):
    z=(y2-v)/(616-v);q=w*(.23+.56*sin(z*pi*.85))**.56
    mid=x-44*z
    B(mid-q,y2,2*q,6,'733262')
    B(mid-q,y2,1.44*q,3,'F78B7B')
    B(mid-q,y2,6,6,'FFDC86')
    B(mid+q-5,y2,4,6,'FDD999')
 # Horizon, shoreline, stepped ripples and reflection.
 if n!=1:
  ref=np.asarray(im).copy()
  z,x=np.ogrid[0:273,0:W]
  fy=(z*.83+7*np.sin(z*.97+x*.009)).astype('i2')
  fx=(x+10*np.cos(z*.42+sin(n))).astype('i2')%W
  ref[618:891]=.51*ref[618:891]+.49*ref[615-fy,fx]
  im=Image.fromarray(ref);dr=Draw.Draw(im)
  for j in range(1220):
   x=a(0,W);v=a(618,830)
   B(x,v,a(6,90),1,pick([sky,sea,tint(sea,deep,.44)]))
  for j in range(88):
   x=round(r.gauss(sx,38))
   B(x,a(618,810),a(3,38),1,'FFE5A6')
 if n==7:
  def palm(x,y,s):
   L([(x-100*s,780),(x-56*s,y+188*s),(x,y)],'242047',round(24*s))
   for i in range(12):
    ang=(i%6)*.41-.75
    pts=[]
    for j in range(32):
     q=j/31
     u=x+(1 if i<6 else -1)*s*q*cos(ang)*257
     v=y+s*((sin(ang)*202)*q+111*q*q)
     pts.append((u,v))
     L([(u,v),(u+(1 if i<6 else -1)*24*s,v+30*s*sin(pi*q))],'252047',int(s*6)+1)
    L(pts,'252047',5)
  palm(212,193,.94);palm(1658,143,1.23);palm(618,337,.58)
 # Film grain and atmospheric background softness.
 seed=np.random.default_rng(313+n)
 arr=np.asarray(im.filter(ImageFilter.GaussianBlur(1.05))).astype('i2')
 arr+=seed.integers(-4,5,size=(1080,W,1),dtype='i2')
 return arr.clip(0,255).astype('u1')
def go(test=False):
 start=time.monotonic()
 if not test:
  cmd='ffmpeg -v error -y -nostdin -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  proc=sp.Popen(cmd+[str(work/'scenic.mp4')],stdin=sp.PIPE)
 board=Image.new('RGB',(1120,1260))
 for j,k in enumerate(keys):
  bg=scenery(k)
  for i in ([11] if test else range(24)):
   n=792+j*24+i
   key,d,p,h=detail('all',n)
   assert k==key and catalog[k]['speed']==70
   sc.frame(pix,car(k),bg,bytype[catalog[k]['kind']],d,70.,strong(i,7),.11+j*.076,i,0,1,0.,0.)
   if k=='sy':travel.weather(n/60,False,.85)
   if not test and n>=977:travel.wipe((n-985)/42,.87)
   stamp('all','alps',n,792,984,True)
   if not test:proc.stdin.write(memoryview(pix))
   if i==11:
    board.paste(Image.fromarray(pix[:,:,2::-1]).resize((560,315),Image.Resampling.LANCZOS),(j%2*560,j//2*315))
    print(j,k,round(time.monotonic()-start,2),flush=True)
    board.save(work/('preview.jpg' if test else 'scenic.jpg'),quality=94)
 if not test:
  proc.stdin.close()
  assert proc.wait()==0
if __name__=='__main__':go('test' in sys.argv)
