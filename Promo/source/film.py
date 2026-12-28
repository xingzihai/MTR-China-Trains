"""下一站，你的世界 | MTR China Trains, 24 fps, 180 s. Run from source folder or project root."""
import os,sys,math,json,subprocess as sp
from pathlib import Path
from functools import lru_cache as cache
import numpy as np
import skia as s
import qrcode
from PIL import Image
src=Path(__file__).resolve().parent
promo=src.parent
home=promo.parent
tmp=Path(os.environ.get('FILM_TMP','/tmp/xzpromo'))
edit=tmp/'edit'
edit.mkdir(exist_ok=True,parents=True)
fine=home/'Fine'
url='github.com/xingzihai/MTR-China-Trains'
voices=[(int(i),float(a),float(b),cap) for i,a,b,_,cap in [r.split('\t') for r in (src/'voice.tsv').read_text().splitlines()]]
colors=['#FF685B','#F8BB6A','#68E7D3','#FF965D','#9BADFF','#5FDEFC']
titles=['高速与城际','机车与客货车辆','城市地铁','有轨电车','跨座与悬挂单轨','磁浮列车']
english=['HIGH SPEED','MAIN LINE','METRO','TRAMWAY','MONORAIL','MAGLEV']
r,m,u=trains=[json.loads((fine/d/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';')) for d in ('Rail','Metro','Urban')]
for a,d in zip(trains,('Rail','Metro','Urban')):
 for c in a: c['file']=fine/d/c['image']
shots={}
def sequence(start,cat,cars,groups):
 for nums in groups:
  shots[start]=(cat,[cars[i] for i in nums])
  start+=2
sequence(12,0,r,[[19,20],[21,22],[11,12,13],[16,17,18],[0,1],[2,3],[4,6],[5,7],[8,9,10],[14,15]])
sequence(40,1,r,[[23,24,25],[26,27,28],[29,30,31],[32,33,34],[35,36,37],[38,39,40],[41,42],[43,44,45],[46,47]])
for k,first,last in ((72,0,18),(88,18,42),(108,42,60)):
 sequence(k,2,m,[range(i,i+3) for i in range(first,last,3)])
sequence(124,3,u,[[4,38,9],[37,32,21],[0,24,16],[8,17,5],[34,35,13,12],[14,15,23],[18,19,20,22],[25,26,27],[28,29,30,31],[33,36,43]])
sequence(148,4,u,[[1,40,6],[10,39,41],[2,44,45]])
sequence(154,5,u,[[11,7],[42,3]])
flat=[c for k,(ch,group) in shots.items() for c in group]
assert len(flat)==len({c['key'] for c in flat})==sum(map(len,trains))==154
for i,c in enumerate(flat):c['index']=i+1
def stamp(n):
 ms=round(n*1000)
 return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
def metadata():
 tsv=['出场序号\t开始\t结束\t章节\t编组名称\t型号或特征\t示例车辆数\t图鉴编号']
 for k,(ch,group) in shots.items():
  for c in group:tsv.append('\t'.join(map(str,[c['index'],stamp(k)[3:8],stamp(k+2)[3:8],titles[ch],c['label'],c['model'],len(c['formation']),c['key']])))
 (promo/'列车出场表.tsv').write_text('\n'.join(tsv)+'\n',encoding='utf-8-sig')
 (promo/'中文字幕.srt').write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{cap}\n\n' for i,a,b,cap in voices))
W,H=1920,1080
BG='#091725'; FG='#FAF9F3';A='#5FE3CF';B='#FFCB73';muted='#A0B6C6';dark='#05101C'
pix=np.empty((H,W,4),np.uint8)
info=s.ImageInfo.Make(W,H,s.ColorType.kBGRA_8888_ColorType,s.AlphaType.kOpaque_AlphaType)
surf=s.Surface.MakeRasterDirect(info,pix)
cv=surf.getCanvas()
lin=s.SamplingOptions(s.FilterMode.kLinear)
clip=lambda x:max(0,min(1,x))
ease=lambda x:1-(1-clip(x))**3
smooth=lambda x:clip(x)**2*(3-2*clip(x))
R=s.Rect.MakeXYWH
def col(c,a=1):return int(c[1:],16)+round(255*clip(a))*16777216
def ink(c,a=1):return s.Paint(AntiAlias=True,Color=col(c,a))
def box(x,y,w,h,c,a=1,r=0):
 if r:cv.drawRoundRect(R(x,y,w,h),r,r,ink(c,a))
 else:cv.drawRect(R(x,y,w,h),ink(c,a))
def dot(x,y,r,c,a=1):cv.drawCircle(x,y,r,ink(c,a))
def grad(x,y,w,h,c=dark,a=1,b=0,across=False,c2=None):
 end=(x+w,y) if across else (x,y+h)
 p=s.Paint(Shader=s.GradientShader.MakeLinear([(x,y),end],[col(c,a),col(c2 or c,b)]))
 cv.drawRect(R(x,y,w,h),p)
@cache(8)
def face(idx):
 return s.Typeface.MakeFromFile(('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if idx==0 else 'Regular')+'.ttc') if idx<2 else '/usr/share/fonts/truetype/dejavu/'+('DejaVuSans-Bold.ttf' if idx==2 else 'DejaVuSansMono-Bold.ttf'),2 if idx<2 else 0)
@cache(300)
def font(size,idx):return s.Font(face(idx),size)
def txt(t,x,y,z,color=FG,a=1,f=0,align=0,mw=0,shadow=False):
 t=str(t)
 z=round(z)
 ft=font(z,f)
 w=ft.measureText(t)
 if mw and w>mw:ft=font(math.floor(z*mw/w),f);w=ft.measureText(t)
 x-=align*w
 if shadow:cv.drawString(t,x+1,y+4,ft,ink(dark,.52*a))
 cv.drawString(t,x,y,ft,ink(color,a))
 return w
@cache(13)
def load(fn):
 im=s.Image.open(str(fn))
 if im is None:raise FileNotFoundError(fn)
 return im.makeRasterImage()
def photo(ref,x=0,y=0,w=W,h=H,zoom=1,ax=.5,ay=.5,opacity=1,rect=None):
 im=ref if isinstance(ref,s.Image) else load(ref)
 l,t,iw,ih=rect or (0,0,im.width(),im.height())
 z=max(w/iw,h/ih)*zoom
 sw,sh=w/z,h/z
 cv.drawImageRect(im,R(l+(iw-sw)*ax,t+(ih-sh)*ay,sw,sh),R(x,y,w,h),lin,s.Paint(Alphaf=clip(opacity)))
paths={4:'rail/cr400af',36:'rail/hxd3d',62:'drive/cruise',66:'drive/brake',104:'drive/tunnel',120:'urban/hkt',144:'urban/cq2',158:'urban/smt',172:'formation/list',176:'rail/cr400bf'}
class Decode:
 def __init__(self):
  self.proc=None;self.i=None
 def get(self,k,t):
  i=round(24*(t-k))
  if self.i!=(k,i):
   if self.proc:self.proc.stdout.close();self.proc.wait()
   path=Path(paths[k]+'.mp4')
   fp=src/'clips'/path if (src/'clips'/path).exists() else tmp/path
   if not fp.exists():
    alt=fp.parent/(fp.stem+'-48.jpg')
    if k==4:alt=fp.parent/'cr400af-58.jpg'
    if testmode:return load(alt if alt.exists() else r[0]['file'])
    raise FileNotFoundError(fp)
   self.proc=sp.Popen(['ffmpeg','-v','fatal','-threads','2','-ss',str(i/24),'-i',str(fp),'-filter_threads','1','-vf','scale=1920:1080:flags=bicubic','-f','rawvideo','-pix_fmt','bgra','-'],stdout=sp.PIPE)
  data=self.proc.stdout.read(W*H*4)
  assert len(data)==W*H*4,(k,i,len(data))
  self.i=(k,i+1)
  return s.Image.MakeRasterCopy(s.Pixmap(info,data,W*4))
dec=Decode()
def flag(t1,t2,cc=A,x=72,y=62,opacity=1):
 w=font(28,0).measureText(t1)+46
 w2=font(27,0).measureText(t2)+46
 box(x,y,w+w2,56,dark,.89*opacity)
 box(x,y,w,56,cc,opacity)
 txt(t1,x+22,y+38,28,dark,opacity)
 txt(t2,x+w+22,y+38,27,FG,opacity)
def signature(x=1848,y=94):
 txt('powered by xingzihai',x,y,24,FG,.95,2,1,shadow=True)
def counter(k,x=72,y=60):
 for i,(a,b) in enumerate([(0,12),(12,32),(32,58),(58,72),(72,120),(120,144),(144,154),(154,162),(162,180)]):
  alpha=clip((k-a)/(b-a));w=(b-a)*6
  box(x,y,w,4,FG,.16);box(x,y,w*alpha,4,A);x+=w+7
def mark(x,y,z,cc=A):
 for i in range(3):
  path=s.Path()
  for j,(dx,dy) in enumerate([(0,0),(1.45-.25*i,0),(1.33-.25*i,.24),(-.12,.24)]):
   (path.moveTo if not j else path.lineTo)(x+z*(dx-i*.17),y+z*(dy+i*.36))
  path.close();cv.drawPath(path,ink([cc,FG,'#FF7153'][i]))

def gallery(k,t):
 ch,entries=shots[k];n=len(entries);c=colors[ch]
 dt=t-k;step=dt/2
 prev=shots.get(k-2)
 chp=prev and prev[0]==ch
 cv.clear(col(BG))
 grad(0,0,W,H,'#1C3549',.65,0,True)
 i0=entries[0]['index']
 mark(72,42,37,c)
 txt('MTR',145,76,38,FG,1,2)
 box(262,45,2,32,muted,.6)
 txt(titles[ch],298,76,38)
 txt(english[ch],310+font(38,0).measureText(titles[ch]),74,22,c,1,3)
 left=960
 for b,(start,end) in enumerate(((1,23),(24,48),(49,108),(109,141),(142,150),(151,154))):
  w=((end-start+1)**.65)*9
  box(left,56,w,6,colors[b],.23)
  box(left,56,w*clip((i0-start+n*step)/(end-start+1)),6,colors[b])
  left+=w+12
 txt(f'{i0:03}–{i0+n-1:03}',1718,76,36,FG,1,3,1)
 txt('/ 154',1845,76,32,muted,1,3,1)
 # Swap between a long platform, gallery of three, and four-panel contact print.
 split=(n==3 and k in (16,28,40,50,72,78,82,88,94,100,108,114,118,124,128,134,142,148,152))
 if n==2: rects=[(48,115,1824,407),(48,532,1824,407)]
 elif n==4:rects=[(48+(j%2)*916,115+(j//2)*417,908,407)for j in range(4)]
 elif split:rects=[(48,115,1824,407),(48,532,908,407),(964,532,908,407)]
 else:rects=[(48,115+j*278,1824,268)for j in range(3)]
 for j,(veh,(x,y,w,h)) in enumerate(zip(entries,rects)):
  label=veh['label'];number=veh['index'];key=veh['key'];cc='#'+veh['color']
  entering=ease((dt+.084-.018*j)/.305)
  if w>1000:
   width=1096 if h>300 else 938
   if n==3 and not split:width=856
   flip=bool((k//2+j)%2) if n==2 else bool(k%4) if not split else False
   px=x+(w-width)*int(flip)
   qx=px+width if not flip else x
   qw=w-width
   grad(x,y,w,h,'#172E40',1,1,True,'#253F54')
   grad(qx,y,qw,h,cc,.16,.02,True)
   photo(veh['file'],px,y,width,h,1.006+.058*step+.022*(1-entering),.48+.14*(step-.5),.52)
   box(qx if not flip else qx+qw-9,y,9,h,cc)
   tx=qx+48+24*(1-entering)
   baseline=y+h*.5
   box(tx,baseline-92,77,39,c,.98,3)
   txt(f'{number:03}',tx+38,baseline-63,26,BG,1,3,.5)
   tx2=tx+99
   if ch==2:dest=veh['start']+'   →   '+veh['dest']
   elif ch>=3:dest=veh['train']
   else:dest=veh['category']+'    /    '+f"{len(veh['formation']):02} 辆编组"
   txt(dest,tx2,baseline-63,26,'#C0D4E1',mw=qw-195)
   txt(label,tx,baseline+20,54,FG,mw=qw-94)
   txt(veh['model'],tx,baseline+82,34,c,mw=qw-95)
   if k==50:
    photo(fine/'Rail/gallery/compare/coach-new.jpg',tx+5,baseline+109,280,88,1+.06*step,.5,.53)
    photo(fine/'Rail/interior.png',tx+297,baseline+109,280,88,1+.06*step,.5,.67,1,(1035,1493,968,552))
   if h<300:
    tx+=qw-132
    for g in range(3):
     for y0 in range(6):dot(tx+g*11,y+30+11*y0,2.4,FG,.12)
  else:
   photo(veh['file'],x,y,w,h,1+.085*step,.47,.51)
   grad(x,y+h-158,w,158,dark,0,.97)
   box(x+26,y+h-71,78,42,c,.96,3)
   txt(f'{number:03}',x+65,y+h-39,28,BG,1,3,.5)
   tw=txt(label,x+125,y+h-34,39,FG,mw=w-328)
   txt(veh['model'],x+w-23,y+h-36,25,FG,.96,0,1,w-tw-177)
  if entering<1:
   box(x,y,w,h,BG,(1-entering)*.63)
   box(x,y,w*(1-entering),h,c,.38*(1-entering))
  box(x,y+h-4,w*clip(dt/2),4,c,.85)
 txt('模型离线渲染',62,1022,24,muted,.9,1)
 txt('powered by xingzihai',1858,1020,22,muted,.92,2,1)
def over():
 grad(0,0,W,244,dark,.67,0)
 grad(0,H-365,W,365,dark,0,.88)
def hero(t,k,tag,model,accent=A):
 dt=t-k
 photo(dec.get(k,t))
 over()
 flag(tag,model,accent,72,63+24*(1-ease(dt/.32)))
 signature()
 txt('MTR CHINA TRAINS    /    模型离线渲染',75,891,25,FG,.92,0,shadow=True)
 box(75,915,360,4,FG,.38);box(75,915,360*clip(dt/4),4,accent)
def title(t):
 dt=t-8
 photo(r[38]['file'],0,302,1920,756,1.145-.125*dt/4,.48,.54)
 grad(0,302,1920,203,BG,.96,0)
 grad(0,805,W,275,BG,0,.97)
 f=ease(dt/.5)
 y=85+60*(1-f)
 mark(128,y-31,45)
 txt('MTR CHINA TRAINS    /    V1.0.0',224,y+4,30,A,1,3)
 txt('中国列车追加包',100,y+171,136,FG)
 txt('MC 1.21.4    ×    MTR 4',1812,y+3,30,muted,1,2,1)
 txt('154',1594,y+166,130,B,1,2,1)
 txt('款编组',1813,y+159,62,FG,1,0,1)
 box(100,305,1712*ease(dt/.58),5,A)
 if not clean:txt('AI 合成配音  /  曼波',105,878,32,FG,1,0,shadow=True)
 txt('powered by xingzihai',1814,878,27,FG,.95,2,1,shadow=True)
def cold(t):
 pts=[0,1,2,2.6,3.25,4]
 ids=[r[0]['file'],m[17]['file'],u[2]['file'],r[23]['file'],u[3]['file']]
 j=max(i for i,p in enumerate(pts[:-1])if p<=t)
 f=(t-pts[j])/(pts[j+1]-pts[j])
 photo(ids[j],0,0,W,H,1.29-.20*ease(f*.76),[.17,.22,.85,.34,.2][j])
 over()
 grad(0,0,W,340,dark,.54,0)
 box(0,0,W,H,dark,.12)
 mark(101,77,38)
 txt('MTR    /    CHINA TRAINS',180,110,30,FG,1,3,shadow=True)
 signature(1835,111)
 if t>0.12:
  v=ease((t-.12)/.45)
  txt('下一站',86,844+40*(1-v),107,FG,v,shadow=True)
 if t>1.05:
  v=ease((t-1.05)/.45)
  txt('你的世界',470,844+40*(1-v),107,A,v,shadow=True)
 x=110
 for i in range(5):
  dot(x,904,12,FG,.4);dot(x,904,6,A if j>=i else dark)
  if i<4:
   box(x+12,902,390,4,FG,.42)
   if i<=j:box(x+12,902,390*(1 if j>i else f),4,A)
  x+=414
 box(0,0,W,H,BG,.85*(1-ease(t/.35)))
def interior(t):
 e=t-32
 for j in (0,1):
  x=j*967
  photo(fine/'Rail/interior.png',x,0,953,1080,1+(.065*(e/4 if j==0 else 1-e/4)),.5 if j==0 else .67,.55,1,(35+j*999,815,973,555))
  grad(x,626,953,454,dark,0,.96)
  txt(['四人软卧包间','纵向动卧'][j],x+70,865,65,FG,shadow=True)
  txt(['CRH2E-2121','CRH2E-2463'][j],x+74,920,33,A,1,3,shadow=True)
 grad(0,0,W,237,dark,.67,0)
 flag('动卧','客室细节',B);signature()
def author(t):
 dt=t-58
 ref='interior-cr400af' if dt<2.54 else 'plate-cr400af'
 photo(fine/'All'/f'{ref}.jpg',0,0,W,H,1.02+(dt%2.54)*.044)
 over();flag('复兴号', '行李架铭牌' if dt<2.54 else '驾驶台铭牌',B)
 signature()
def cab(t):
 k=62 if t<66 else (66 if t<72 else 104)
 dt=t-k;frame=dec.get(k,t)
 if k==66:
  photo(frame,132,38,1656,931.5)
  box(132,971,1656*(dt/6),3,A)
  txt('离线试驾',44,1020,26,A)
  txt('北京地铁 1 号线',1854,1020,25,FG,1,0,1)
 else:
  photo(frame);grad(0,0,W,243,dark,.69,0)
  flag('离线试驾',('CR400AF   /   加档过桥' if k==62 else '上海 14 号线   /   进站制动'),A)
  signature()
  if k==62:
   for j in range(3):
    z=ease((dt-(j+1)*.25)/.14)
    box(76+j*95,145,82,42,A,.18+.82*z,3)
    txt('↑',117+j*95,178,33,dark if z>.55 else FG,1,0,.5)
def panda(t):
 dt=t-84
 frame=round(smooth((dt-.15)/1.4)*24)
 photo(fine/'Metro/gallery/doors'/f'cd3_{frame:02d}.jpg',0,0,W,H,1.015+.12*dt/3)
 if dt>1.51:photo(fine/'Metro/gallery/inside_cd3.jpg',0,0,W,H,1.24-.2*(dt-1.5)/2.5,.63,.2,smooth((dt-1.51)/.36))
 over();flag('成都 3 号线','车门联动' if dt<1.68 else '熊猫吊环','#FFA5CD');signature()

def track(t):
 dt=t-162
 grad(0,0,W,H,'#163954',.95,.06,True)
 mark(96,71,42)
 txt('MTR   /   轨道样式',185,109,39)
 signature()
 a=ease(dt/.68)
 txt('568',86,338,172,A,1,2)
 txt('个车辆条目',485,329,73)
 box(968,211,3,130,FG,.28)
 txt('5',1071,338,172,B,1,2)
 txt('种轨道外观',1245,329,73)
 for j,(n,idx,focus) in enumerate(zip(['有轨电车','跨座式单轨','悬挂式空轨','中低速磁浮','高速磁浮'],[0,1,2,7,3],[.31,.33,.75,.4,.18])):
  v=ease((dt-.1*j)/.48)
  x=68+j*358
  y=411+int(100*(1-v))
  photo(u[idx]['file'],x,y,347,364,1+.03*dt,focus,.5,v)
  cc=colors[3+(j+1)//2]
  box(x,y+364,347,5,cc,v)
  txt(n,x+173,y+442,44,FG,v,0,.5)
  txt(u[idx]['track'].split(' · ')[1],x+173,y+495,30,cc,v,1,.5)
@cache(1)
def qr():
 code=qrcode.QRCode(version=None,error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=10,border=4)
 code.add_data('https://'+url+'/releases');code.make(fit=True)
 a=np.array(code.make_image(fill_color='#05101C',back_color='white').convert('RGBA'),dtype=np.uint8)
 return s.Image.fromarray(a,copy=True,colorType=s.ColorType.kRGBA_8888_ColorType)
def drawqr(x,y):
 im=qr()
 cv.drawImageRect(im,R(x,y,im.width(),im.height()))
def setup(t):
 dt=t-166
 grad(0,0,W,H,'#15394C',.96,.08,True)
 flag('安装追加包','Minecraft Java 1.21.4   /   Fabric   /   MTR 4.1.0-beta.2',A,102,83)
 signature(1810,121)
 txt('只需一个 ZIP',96,306,106,FG)
 txt('ChinaTrains-All-MTR4-1.21.4.zip',102,385,46,B,1,3)
 for i,(step,what) in enumerate([('01','下载合集，保留 ZIP 格式'),('02','放入游戏实例的 resourcepacks 文件夹'),('03','在「选项 → 资源包」启用合集')]):
  v=ease((dt-i*.34)/.48); y=540+133*i
  if i<2:box(153,y+28,4,114,A,.45)
  dot(155,y-15,40,A,v)
  txt(step,155,y-1,33,dark,v,3,.5)
  txt(what,240+50*(1-v),y,47,FG,v)
 drawqr(1344,256)
 txt('扫码免费下载',1549,746,48,A,1,0,.5)
 txt('GitHub  /  Releases',1549,810,28,muted,1,2,.5)
 txt('同车型的旧分包请先停用',108,903,32,muted,1,1)
def end(t):
 dt=t-176
 photo(dec.get(176,t))
 grad(0,0,W,H,dark,.64,.33)
 grad(0,475,W,H-475,dark,0,.95)
 mark(119,100,55)
 txt('MTR CHINA TRAINS',228,152,46,FG,1,2,shadow=True)
 a=ease(dt/.49)
 txt('下一站，你的世界',89,402+44*(1-a),126,FG,a,shadow=True)
 txt('中国列车追加包    /    源码开放 · 免费下载',100,516,51,A,shadow=True)
 txt('powered by xingzihai',100,736,54,FG,1,2,shadow=True)
 txt(url,104,818,43,FG,1,3,shadow=True)
 txt('模型离线渲染   ·   驾驶演示来自配套离线练习页',104,895,27,FG,.94,1,shadow=True)
 drawqr(1344,256)
 txt('GitHub    /    免费下载',1549,741,34,FG,1,0,.5,shadow=True)
 box(0,0,W,H,dark,.95*clip((dt-3.8)/.2))
def subtitle(t,gal):
 for i,a,b,cap in voices:
  if a<=t<b:
   if clean and i==1:cap=cap[3:]
   fade=min(1,(t-a)*14,(b-t)*14)
   by=1018
   w=font(48,0).measureText(cap)
   if not gal and not (66<=t<72 or 172<=t<176):
    box((W-w)/2-27,by-56,w+54,81,dark,.78*fade,9)
   txt(cap,960,by,48,FG,fade,0,.5,1208,shadow=True)
   break
def render(t):
 cv.clear(col(BG))
 k=2*int(t/2)
 if k in shots:gallery(k,t)
 elif t<4:cold(t)
 elif t<8:hero(t,4,'复兴号','CR400AF  ·  红神龙',colors[0])
 elif t<12:title(t)
 elif t<36:interior(t)
 elif t<40:hero(t,36,'干线客运','HXD3D  +  25G',B)
 elif t<62:author(t)
 elif t<72 or 104<=t<108:cab(t)
 elif t<88:panda(t)
 elif t<124:hero(t,120,'香港','双层电车  ·  叮叮车',colors[3])
 elif t<148:hero(t,144,'重庆 2 号线','跨座式单轨  ·  李子坝',colors[4])
 elif t<162:hero(t,158,'上海','磁浮示范线',colors[5])
 elif t<166:track(t)
 elif t<172:setup(t)
 elif t<176:photo(dec.get(172,t))
 else:end(t)
 subtitle(t,k in shots)
def cover():
 photo(src/'cover.jpg',0,0,W,H,1.08,.16,.55)
 grad(520,0,W-520,H,dark,0,.85,True)
 grad(0,0,W,210,dark,.45,0)
 grad(0,750,W,330,dark,0,.8)
 mark(103,69,60)
 txt('MTR CHINA TRAINS',220,123,45,FG,1,2,shadow=True)
 txt('154',1162,365,232,B,1,2,.5,shadow=True)
 txt('款编组',1775,355,102,FG,1,0,1,shadow=True)
 txt('中国列车',1794,586,176,FG,1,0,1,shadow=True)
 txt('追加包',1784,797,169,A,1,0,1,shadow=True)
 txt('高铁  /  普速  /  地铁  /  有轨电车  /  单轨  /  磁浮',107,993,43,FG,shadow=True)
 txt('powered by xingzihai',1780,994,34,FG,1,2,1,shadow=True)
 Image.fromarray(pix[:,:,2::-1]).save(promo/'封面.jpg',quality=96,subsampling=0)
def encode(k,end):
 import time
 start=time.time()
 enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','24','-i','-','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-threads','4','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(edit/f'part{k:03}.mp4')],stdin=sp.PIPE)
 for i in range(k*24,end*24):
  render(i/24)
  enc.stdin.write(memoryview(pix))
 enc.stdin.close()
 assert enc.wait()==0
 print(f'Encoded {k}–{end} in {time.time()-start:.2f}s',flush=True)
cuts=[0,12,32,40,58,72,84,104,120,144,162,180]
testmode=False
clean=os.environ.get('CLEAN','0')=='1'
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 args=sys.argv[1:]
 if not args or args[0]=='test':
  testmode=True;metadata();cover()
  for v in args[1:]:
   t=round(float(v)*24)/24
   render(t)
   Image.fromarray(pix[:,:,2::-1]).save(edit/f'{v}.jpg',quality=94)
 elif args[0]=='clean':
  assert clean
  edit=edit/'clean';edit.mkdir(exist_ok=True);encode(0,12)
 elif args[0]=='build':
  metadata();cover()
  todo=list(map(int,args[1:])) if len(args)>1 else cuts[:-1]
  with ProcessPoolExecutor(max_workers=3) as executor:
   list(executor.map(encode,todo,[cuts[cuts.index(k)+1] for k in todo]))
  (edit/'concat.txt').write_text(''.join(f"file 'part{n:03}.mp4'\n" for n in cuts[:-1]))
  sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(edit/'concat.txt'),'-c','copy','-movflags','+faststart',str(edit/'film.mp4')],check=True)
