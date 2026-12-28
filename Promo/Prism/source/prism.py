"""PRISM | 60p negative, optical effects, primary cuts and additional 1/2 and 1/4-beat accents."""
from finish import *
import finish as old, travel
P=Path(os.getenv("PRISM_TMP","/tmp/prism"))
here=Path(__file__).resolve().parent
root=here.parent
stub=ct.CDLL(str(P/'glass.so'))
stub.optics.argtypes=[imptr,imptr]+[ct.c_int]*3+[ct.c_float]*5+[ct.c_int]
stub.optics.restype=None
stub.drops.argtypes=[imptr,imptr,ct.c_int,ct.c_int,ct.c_float,ct.c_int];stub.drops.restype=None
spare=np.empty_like(pix)
nt=int(os.getenv('THREADS','3'))
def optic(mode,n,count,z=1,r=0,x=860,y=470,alpha=1.):
 spare[:]=pix
 stub.optics(pix,spare,mode,n,count,z,r,x,y,alpha,nt)
def strong(q,size=8):return (1-clamp(q/size))**2
def cap(q,a,b,f=7):
 return smooth((q-a)/f)*(1-smooth((q-b+f)/f))
def length(ver):return 1728 if ver=='short' else 4272
labels={'launch':'序 · 万象','river':'旧日银幕','gravity':'穿楼翻梁','street':'套色街景','window':'车窗接力','alps':'雪山','ink':'丹青','span':'落日镜桥','tunnel':'通向地铁','depot':'七线出库','portal':'开门与客室','cabsee':'驾驶室会车','storm':'骤雨','night':'水上霓虹','trace':'工程蓝图','freight':'微缩货场','race':'追车 · 破格','atlas':'磁浮','table':'沙盘点灯','arcade':'像素快车'}
def shots(ver):
 result=[]
 for b,name,i,j in old.shots(ver):
  if (ver,b) in [('short',12),('all',25)]:name='arcade'
  if (ver,b) in [('short',24),('all',122)]:name='ink'
  if b==61:name='portal'
  if name=='atlas':
   result.append((b,name,i,i+120))
   result.append((200,'table',i+120,length(ver)))
  else:result.append((b,name,i,j))
 return result
def shot(ver,n):return next(s for s in shots(ver) if s[2]<=n<s[3])
def print_copy(q,end):
 r=random.Random(q//2+77)
 for j in range(74):
  x=r.uniform(35,1885);y=r.uniform(0,1080)
  c=r.choice(['#FFEACA','#1A1014'])
  cv.drawCircle(x,y,r.uniform(.63,2.55),paint(c,r.uniform(.09,.49)))
 for x in [49,1870]:
  box(x,0,1.4,1080,'#FFB270',.54)
 # Stagger a second frame across the gate at the splice, leaving the head legible.
 if q%24>20 and q<end-12:
  off=4+17*(q%24-20)**2
  box(58,off,1803,8,SHADE,.97)
  box(58,off+8,1803,2,'#FBCE7F',.7)
def launch(q,talk):
 if q<24:optic(0,q,24,1.19-.18*smooth(q/24),0,955,538,.42*strong(q))
 elif q<48:
  optic(1,q-24,26,1.09+.16*smooth((q-24)/24),-.65,970,526)
  print_copy(q-24,24)
 elif q<70:
  optic(4,q-48,22,1.11-.095*smooth((q-48)/22),.52,928,467,(1-smooth((q-62)/8))*.92)
  glow2(334+(q-48)*73,509,74,1100,ICE,.63)
 else:
  v=strong(q-70,11)
  optic(0,q,96,1.001+v*.104,1.46*v,823,490,v)
 if q<54:
  a=smooth((q+4)/8)*(1-smooth((q-44)/10))
  shade(0,666,W,413,SHADE,0,.81*a)
  cv.save();cv.translate(935,864)
  z=.86+.12*smooth(q/13)+.02*(q/24)
  cv.scale(z,z)
  wordmark(-316,0,165,a,1+7*strong(q,10))
  quad(128,-113,6,122,26,APR,a)
  txt('万象',187,-22,82,PAPER,a,0,-.16)
  cv.restore()
  txt('M T R    /    C H I N A   T R A I N S',960,946,27,ICE,a,1,-.125,.5,0,True)
 if talk:txt('AI 配音    曼波',1837,89,27,PAPER,smooth((q+3)/8)*(1-smooth((q-63)/14)),0,-.095,1,0,True)
 if q>90:glow2(1920-96*(95-q),465,870,1080,'#F37935',.4*(q-90)/6)
def river(ver,q,N):
 d=96 if ver=='all' else 72
 if 24<=q<24+d:
  k=q-24
  optic(1,k,d,1.015+.022*sin(k*.021)**2,.14*sin(k*.052),860,437)
  print_copy(k,d)
 elif q<24:
  optic(0,q,24,1.045+.35*strong(q,22),-1.4*(1-q/24),843,512,.94*strong(q))
  glow2(1460-q*108,540,675,980,'#FF872D',.57*strong(q,12))
 else:
  t=(q-24-d)/(N-d-24)
  hit=strong(q%48,9)
  optic(0,q,N,1.05+.18*smooth(t)+.05*hit,-.64+2.2*t,790,522,hit*.8)
  if q>=N-7:travel.wipe((q-N-1)/40,.95)
def scanner(q,N):
 # An entire blueprint is visible between sweeps. Next car inherits the drawing and rebuilds.
 j=q%48
 a=smooth((j-11)/9)*(1-smooth((j-28)/9))
 # In the second pair, a spline accelerates the reverse sweep.
 return a*.274 if q//48%2==0 else 1-a*.26
def plan_lines(q,amount,ver):
 a=amount
 if a<.02:return
 c='#8BDCFB';x=329+16*sin(q/20)
 for y in (202,769):
  stroke(141,y,558,y,c,1.6,.76*a)
  stroke(152,y-8,164,y+7,c,2,.87*a)
  stroke(1659,y,1832,y,c,1,.68*a)
 stroke(157,187,157,784,c,1.4,.86*a)
 for y in range(216,763,20):stroke(155,y,155+(13 if y%80==16 else 7),y,c,1.5,.63*a)
 for i in range(2):
  x=166+1651*i;y=213
  stroke(x-8,y,x+8,y,c,1.5,a);stroke(x,y-9,x,y+8,c,1.5,a)
def doors(q):
 # An independent vertical strip for CD3. The left readout never projects onto opening doors.
 u=smooth((q-48)/11)*(1-smooth((q-161)/19))
 if u<=0:return
 age=q-48
 x=1964-905*u
 cv.save()
 path=sk.Path();path.moveTo(x+147,0);path.lineTo(x,1080);path.lineTo(W,H);path.lineTo(W,0);path.close()
 cv.clipPath(path,True)
 if age<48:
  im=travel.plate('doors/cd3_%02d.jpg'%round(24*smooth((age-6)/39)))
  z=.99+.09*smooth(age/48);tag='停站开门'
 else:
  im=travel.plate('inside_cd3.jpg')
  z=1.14-.14*smooth((age-48)/66);tag='熊猫吊环'
 a=H/im.height()*z
 box(x,0,W-x,H,'#152035')
 cv.drawImageRect(im,sk.Rect.MakeXYWH(1534-im.width()*a*.5,540-im.height()*a*.50,im.width()*a,H*z),travel.sample)
 shade(x,0,1230,220,SHADE,.57,0)
 shade(x,648,1230,432,SHADE,0,.84)
 txt('成都 3 号线',1836,897,36,ICE,1,0,-.05,1,540,True)
 txt(tag,1833,977,60,PAPER,1,0,-.11,1,680,True)
 cv.restore()
 quad(x-1,0,18,H,147,SHADE)
 quad(x+10,0,5,H,147,ICE)
def local_scene(ver,name,n,q,N):
 k,d,p,phase=detail(ver,n)
 amount=strong(q%24,10)
 heat=p/len(sheets[ver]);u=q/N
 tunnel=float(name in ('portal','tunnel'))
 if name=='river':tunnel=1-smooth(q/29)
 if name=='trace':tunnel=.79;u=scanner(q,N)
 if name=='storm':d+=1633
 if name=='alps':d-=56
 mode={'river':0,'portal':0,'tunnel':3,'storm':1,'trace':6,'alps':2}[name]
 travel.frame(k,d,heat,amount,n/60,mode,u,tunnel)
 if name=='river':river(ver,q,N)
 if name=='trace':
  strength=smooth((min(u,1-u)-.02)/.25)
  optic(0,q,N,1.07+.14*strength+.06*sin(pi*q/N)**2,1.62*cos(q*pi/N),781,489,.41*strength)
  plan_lines(q,strength,ver)
 if name=='alps':
  optic(0,q,N,1.23-.204*smooth(u),-1.39+1.8*u,725,501,.28*amount)
  travel.weather(n/60,False,.94*sin(u*pi)**.4)
  box(0,0,W,H,'#044BA1',.12)
 if name in ('portal','tunnel'):
  if name=='portal':
   a=cap(q,44,187,18)
   optic(0,q,N,1.03+.24*u+max(0,a)*.12,-.61+1.17*u,1194+510*a,453,.17*amount)
  else:optic(0,q,N,1.062+.36*smooth(u),-1.46+6.1*u,791,474,.68*amount)
 if name=='storm':
  optic(0,q,N,1.19-.14*sin(u*pi),2.83*sin(u*2*pi),834,538,amount*.3)
  travel.weather(n/60,True,.98)
  blizzard(n)
  for flash in (.22,.72):shade(0,0,W,H,'#AEDCFF',.27*exp(-abs(u-flash)*46),0)
  if q>N-11:travel.wipe((q-N-1)/48)
def blizzard(n):
 q=n-1944
 vis=smooth((q+13)/22)
 spare[:]=pix
 stub.drops(pix,spare,q+12,0,vis,nt)
 if q>0:
  r=random.Random(1661)
  path=sk.Path()
  for i in range(177):
   x=(r.uniform(0,2400)-q*47)%2400-190;y=(r.uniform(0,1280)+q*23)%1280-66
   s=r.uniform(12,62)
   path.moveTo(x,y);path.lineTo(x-s,y+.43*s)
  cv.drawPath(path,sk.Paint(Style=sk.Paint.kStroke_Style,StrokeWidth=2,AntiAlias=True,Color=ccol('#BDDDFF',.31)))


# Full-width montage of moving details. The two side panels remain locked to the same train.
def slices(q,N,location):
 a=smooth(q/7)*(1-smooth((q-N+8)/8))
 if not a:return
 pic=surf.makeImageSnapshot()
 for j in range(2):
  p=(q-6*j)/N;w=370*a
  x=-160+w if j==0 else W-w
  if j==0:x=w-45
  slant=149
  path=sk.Path();path.moveTo(x+slant,0);path.lineTo(x,H);path.lineTo(0 if j==0 else W,H);path.lineTo(0 if j==0 else W,0);path.close()
  cv.save();cv.clipPath(path,True)
  xx,yy=location[j]
  cx=137 if j==0 else W-141
  z=1.95+.37*strong((q+j*5)%24,16)+p*.2
  cv.translate(cx,517);cv.scale(z,z);cv.translate(-xx+48*sin(3*p),-yy+41*cos(p*4));cv.drawImage(pic,0,0,travel.sample)
  cv.restore()
  cv.save();cv.clipPath(path,True);box(0,0,W,H,('#FF8744','#16B5EB')[j],.12)
  cv.restore()
  quad(x-10,0,23,H,slant,SHADE)
  quad(x-6,0,7,H,slant,(APR,ICE)[j])
def pulse(q,N):
 # Asymmetrical low-amplitude push on the snare and the last offbeat.
 return (.075*strong(q%96,11)+.043*strong((q-42)%96,8)+.079*strong((q-72)%96,10))
def ext(name,q,N):
 if name=='street':
  if q<96:
   if q>48:slices(q-48,48,((724,556),(1167,438)))
  elif q<220:
   f=cap(q,96,220,12)
   optic(2,q,N,1.03+pulse(q,N),-.56,836,528,f*.935)
  elif 278<=q<326:
   slices(q-278,48,((798,502),(1198,541)))
 if name=='depot':
  if 92<=q<294:
   p=1-clamp(abs(q-191)/102)
   k=strong((q-96)%48,10)
   optic(0,q,N,1.024+.097*p+.048*k,.42*sin(q*pi/48),933,590,k*.64)
  if q>=N-15:travel.wipe((q-N-2)/58,.94)
 if name=='cabsee':
  if q>=N-12:blizzard(q+1752)
 if name=='freight':
  if q<75 or q>315:
   a=pulse(q,N)
   if a>.001:optic(0,q,N,1.+a,-a*3,900,531,a*9)
  if 96<=q<144:slices(q-96,48,((799,590),(1238,420)))
  if 185<=q<=242:
   # Rush through the box as it wipes across the camera and reveal a different scale.
   k=1-smooth(abs(q-239)/9)
   if k>0:optic(0,q,N,1+.36*k,-3*k,950,467,k)
 if name=='atlas' and q>=75:shade(0,0,W,142,SHADE,.82,0)
def stamp(ver,name,n,i,j,talk):
 q=n-i;N=j-i
 if name=='launch':return launch(q,talk)
 if name=='table':
  if q>=212:finale(q-212,N-212)
  return
 if name=='atlas' and q>=72:return
 k,d,p,phase=detail(ver,n)
 if name in ('ink','mirror','span','night','race','arcade','alps','street'):
  shade(0,0,W,205,SHADE,.46 if name=='ink' else .16,0)
  shade(0,786,W,294,SHADE,0,.32 if name=='ink' else .115)
 if name=='portal' and 48<=q<180:
  doors(q)
  # Keep the speed on the left. Full unit and service qualifier remain readable.
  mast();shade(0,744,1010,336,SHADE,0,.78)
  label,model=machine(catalog[k])
  txt(label,74,936,66,PAPER,1,0,-.105,0,608,True)
  txt(model,79,995,32,'#D9E7FA',.98,0,-.055,0,606,True)
  numerals(f'{p+1:03} / 154',81,853,36,ICE)
  numerals(str(catalog[k]['speed']),873,985,149,PAPER,1,1)
  txt('km/h',997,982,37,ICE,1,3,-.03,1,0,True)
  basis={'最高运营':'运营上限','最高运行':'运行上限','车型运营':'车型运营','历史运营':'历史运营','车辆最高':'车辆上限','机车最高':'机车上限','设计时速':'设计时速'}[catalog[k]['basis']]
  txt(basis,1002,927,27,PAPER,1,0,-.12,1,0,True)
  return
 dash(k,p,len(sheets[ver]),phase,name)
def finale(q,n):
 a=smooth(q/15)
 cv.drawRect(sk.Rect.MakeWH(W,H),gradient(0,0,1388,0,[(SHADE,.87*a),(SHADE,.72*a),(SHADE,.39*a),(SHADE,0)],[0,.39,.685,1]))
 shade(0,0,W,152,SHADE,.37*a,0)
 shade(0,804,W,276,SHADE,0,.51*a)
 cv.save();cv.translate(96-124*(1-a),0)
 tag(18,193,38,a)
 txt('MTR',96,233,54,PAPER,a,3)
 txt('中国列车追加包',254,229,45,PAPER,a,0,-.09)
 wordmark(3,506,219,a,1+11*(1-a))
 quad(554,344,7,169,33,APR,a)
 txt('万象',631,471,102,PAPER,a,0,-.17)
 txt('154 款编组',6,672,61,PAPER,a,0,-.11)
 quad(347,624,6,47,11,ICE,a)
 txt('开源免费',396,672,60,PAPER,a,0,-.108)
 txt('github.com/xingzihai/MTR-China-Trains',9,756,42,ICE,a,2,0,0,976,True)
 txt('powered by xingzihai',6,914,30,PAPER,a,1,-.09)
 txt('追加包模型离线渲染',6,961,25,PAPER,a*.86,0)
 cv.restore()
 if q>n-14:box(0,0,W,H,SHADE,.9*smooth((q-n+14)/14))
paths={'table':P/'table/end.mp4','night':P/'mirror/night.mp4','launch':D/'launch.mp4','atlas':D/'atlas/all.mp4'}
def video_path(ver,name):
 if name in paths:return paths[name]
 if name in ['gravity','street','depot','cabsee','freight']:return D/name/(ver+'.mp4')
 if name in ['ink','span','race','arcade']:return P/{'span':'mirror','race':'comic'}.get(name,name)/(ver+'.mp4')
 return None
def timeline_frames(ver,name,b,i,j,seek=None):
 path=video_path(ver,name)
 if path is None:
  for n in range(i,j) if seek is None else (seek,):
   if name=='window':travel.local(ver,n)
   else:local_scene(ver,name,n,n-i,j-i)
   yield n
 else:
  with av.open(str(path)) as file:
   st=file.streams.video[0]
   assert st.frames==(j-i if name!='atlas' else 264) and st.average_rate==60,(name,j-i,st.frames)
   st.thread_count=2;st.thread_type='AUTO'
   if seek is not None:file.seek(int((seek-i)/60/st.time_base),stream=st)
   for fr in file.decode(video=0):
    n=i+round(fr.time*60)
    if n>=j:break
    if seek is not None and n!=seek:continue
    pix[:]=fr.to_ndarray(format='bgra',src_colorspace=Colorspace.ITU709)
    ext(name,n-i,j-i)
    yield n
    if seek is not None:break
def still(ver,n,size=816):
 b,name,i,j=shot(ver,n)
 for _ in timeline_frames(ver,name,b,i,j,n):
  stamp(ver,name,n,i,j,True)
  save(P/f'{ver}-{n:04}.jpg',size)
if __name__=='__main__':
 for f in sys.argv[2:]:still(sys.argv[1],int(f))
