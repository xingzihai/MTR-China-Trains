"""VELOCITY | 150 bpm / 60 fps. One downbeat = 24 frames. Camera travels with the nose."""
import os,json,sys,ctypes as ct, math,time,subprocess as sp,functools,random
from pathlib import Path
from PIL import Image
import numpy as np
import skia as sk
from math import *
src=Path(__file__).resolve().parent
root=src.parent
base=src.parents[2]
tmp=Path(os.getenv('VELOCITY_TMP','/tmp/speed'))
tmp.mkdir(parents=True,exist_ok=True)
W,H=1920,1080
FPS=60;beat=24
catalog={}
for d in ('Rail','Metro','Urban'):
 for c in json.loads((base/'Fine'/d/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';')):
  c['section']=d
  catalog[c['key']]=c
for f in sorted((src/'data').glob('*.tsv')):
 for row in f.read_text().splitlines():
  k,v,what,note,url=row.split('\t')
  catalog[k].update(speed=int(v),basis=what,note2=note,url=url)
assert len(catalog)==154
bytype={'emu':0,'loco':0,'metro':0,'tram':1,'heritage':1,'saddle':2,'sky':3,'maglev':4,'fast':5}
pix=np.empty((H,W,4),'u1')
sky=np.array(Image.open(src/'sky.png').convert('RGB'))
info=sk.ImageInfo.Make(W,H,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType)
surf=sk.Surface.MakeRasterDirect(info,pix)
cv=surf.getCanvas()
lib=ct.CDLL(str(tmp/'frame.so'))
imptr=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
lib.frame.argtypes=[imptr,imptr,imptr,ct.c_int]+[ct.c_float]*5+[ct.c_int]*2+[ct.c_float]*2
lib.frame.restype=None
@functools.lru_cache(3)
def car(k):return np.memmap(tmp/'frames'/(k+'.buf'),dtype='u1',mode='r')
def scene(k,d=0,pulse=1,heat=0,t=0,tunnel=0):
 c=catalog[k]
 lib.frame(pix,car(k),sky,bytype[c['kind']],d,c['speed'],pulse,heat,t,int(k in ('hkt','hkt2')),int(os.getenv("THREADS","6")),tunnel,max(0,min(1,(c["speed"]-100)/300)))
def save(fn,w=960):
 im=Image.fromarray(pix[:,:,2::-1])
 if w!=W:im=im.resize((w,w*9//16),Image.Resampling.LANCZOS)
 im.save(fn,quality=95,subsampling=0)


# Short run, 48 distinct beats. Gallery includes every example consist exactly once.
short='byd hkt dlold whsky cc54 cdt bj1 gzh cq2 cq3 red hkq cd3 sh2 wu2 gz5 df4b sh11 ss4g csm 25g hxd1c sz11 hxd3c cd18 25k df4d hxd3d gz18 cr200j ss8 df11 ss9g crh6a crh1a crh2a cr300bf crh5a cr300af crh380a crh380d crh3c crh380b cr400afz cr400bfc cr400bf cr400af smt'.split()
rng=random.Random(3870)
full=list(catalog)
rng.shuffle(full)
priority=('byd hkt hkt2 dlold ccold whsky cc54 cdsky dl202').split()
priority+=('crh6a crh1a cr300bf crh5a crh2e cr300af crh2eng crh2g crh2a crh380cl crh380a crh3c crh380d crh380b cr400afa cr400bfb cr400afz cr400bfa cr400afb cr400bfc cr400bf cr400af smt').split()
full.sort(key=lambda k:(catalog[k]['speed'],priority.index(k) if k in priority else 55))
assert len(short)==len(set(short))==48 and len(full)==154
for keys in (short,full):
 assert list(sorted(keys,key=lambda k:catalog[k]['speed']))==keys
def script(keys):
 n=len(keys)
 d=21.25
 seq=[]
 for i,k in enumerate(keys):
  v=catalog[k]['speed']/3.6
  seq.append((k,d,v))
  d+=v*.4
 return seq
sheets={sz:script(q) for sz,q in [('short',short),('all',full)]}
def length(version):return 1440 if version=='short' else 4032
F='#F8FAFF';black='#02060F';coral='#FF5534';yellow='#E7FF4C';aqua='#66FCFF'
clamp=lambda t:max(0,min(1,t))
def smooth(t):t=clamp(t);return t*t*(3-2*t)
def ccol(c,a=1):return (round(255*clamp(a))<<24)|int(c[1:],16)
def paint(c,a=1):return sk.Paint(AntiAlias=True,Color=ccol(c,a))
def box(x,y,w,h,c,a=1):cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),paint(c,a))
def quad(x,y,w,h,slant,col,alpha=1):
 p=sk.Path();p.moveTo(x+slant,y);p.lineTo(x+w+slant,y);p.lineTo(x+w,y+h);p.lineTo(x,y+h);p.close();cv.drawPath(p,paint(col,alpha))
def shade(x,y,w,h,cc,a,b):
 p=sk.Paint(Shader=sk.GradientShader.MakeLinear([(x,y),(x,y+h)],[ccol(cc,a),ccol(cc,b)]))
 cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),p)
@functools.lru_cache(None)
def tf(index):
 return sk.Typeface.MakeFromFile(['/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-BoldOblique.ttf'][index],2 if not index else 0)
@functools.lru_cache(255)
def font(size,typ,slope):return sk.Font(tf(typ),size,1,slope)
def txt(word,x,y,size,cc=F,a=1,typ=0,slope=0,align=0,mw=0,shadow=False):
 ft=font(size,typ,slope)
 width=ft.measureText(word)
 if mw and width>mw:
  ft=font(int(size*mw/width),typ,slope);width=ft.measureText(word)
 x=x-width*align
 if shadow:cv.drawString(word,x+2,y+6,ft,paint(black,a*.7))
 cv.drawString(word,x,y,ft,paint(cc,a))
 return width
def mark(x,y,h):
 for j,color in enumerate((coral,F,aqua)):quad(x+h*(2-j)*.22,y+h*j*.35,h*(1.47-j*.22),h*.24,h*.15,color)
def machine(c):
 if c['section']=='Rail':return c['label'].replace(' ', '  '), c['model']
 if c['section']=='Metro':return c['label'].replace(' ', '地铁  ') if c['city']!='香港' else c['label'],c['model']
 return c['label'],c['model']
def hud(k,index,amount,phase,heat):
 c=catalog[k]
 v=c['speed'];label,sub=machine(c)
 pulse=(1-clamp(phase/.32))**2
 ink=yellow if v<140 else ('#FFBA4D' if v<250 else '#FF613F')
 shade(0,0,W,206,black,.72,0)
 shade(0,713,W,367,black,0,.92)
 mark(62,58,37)
 txt('MTR',146,93,42,F,1,3)
 txt('中国列车',273,91,31,F,1,0,-.10)
 # Every figure is pinned. Only the numerals and the illuminated length of the scale change.
 txt(f'{index+1:03}',1714,95,48,F,1,3,0,1,shadow=True)
 txt('/ '+str(amount),1828,93,32,F,.84,3,0,1,shadow=True)
 for j in range(4):quad(1634+j*48,114,42,6,2,ink if j==index%4 else F,1 if j==index%4 else .36)
 # Car label
 quad(70,855,11,99,20,ink)
 txt(label,110,936,77,F,1,0,-.13,0,970,True)
 txt(sub,104,995,31,'#D3E6FF',1,0,-.075,0,860,True)
 # Speed readout
 n=f'{v}'
 cv.save();cv.translate(1629,965);cv.scale(.91,1.)
 txt(n,0,0,208,F,1,3,0,1,shadow=True);cv.restore()
 txt('km/h',1825,959,51,ink,1,3,0,1,shadow=True)
 basis={'最高运营':'运营上限','最高运行':'运行上限','车型运营':'车型运营','历史运营':'历史运营','车辆最高':'车辆上限','机车最高':'机车上限','设计时速':'设计时速'}[c['basis']]
 if k=='byd':basis='园区限速'
 txt(basis,1827,892,33,F,1,0,-.12,1,shadow=True)
 for j in range(43):
  pct=clamp((v-j*10)/10)
  quad(1176+j*15,992,11,15,4,F,.22)
  if pct:quad(1176+j*15,992,11*pct,15,4,ink,1.)
 if pulse>.01:
  quad(1178+v*1.5,985,3,27,6,F,pulse)
  box(0,0,6,1080,ink,pulse*.65)
 # Low-key author mark
 txt('powered by xingzihai',959,1052,22,F,.72,1,-.085,.5)
def title(seq,n,vers):
 hold=len(seq)
 shade(0,0,W,H,black,.37,.87)
 box(0,0,W,H,black,.30)
 mark(885,173,90)
 txt('MTR    /    CHINA TRAINS',960,349,40,aqua,1,3,0,.5)
 txt('中国列车追加包',936,563,164,F,1,0,-.16,.5,shadow=True)
 txt('154 款编组     /     开源 · 免费下载',958,684,48,yellow,1,0,-.08,.5)
 txt('github.com/xingzihai/MTR-China-Trains',958,808,45,F,1,2,0,.5)
 txt('powered by xingzihai',958,952,29,F,.98,1,-.08,.5)
 txt('追加包模型离线渲染',958,1013,24,F,.77,0,0,.5)
def intro(i):
 t=i/96
 scene('smt',-169.862+191.112*t,.7,1,t,.58*(1-t))
 ramp=smooth((t-.74)/.255)
 shade(0,0,W,H,black,.88-.36*ramp,.58-.15*ramp)
 box(0,0,W,H,black,.37*(1-t))
 if i>=1:
  txt('坐稳咯',914,565,208,F,smooth((i-1)/6)*(1-smooth((i-62)/7)),0,-.17,.5,shadow=True)
 if i>=70:
  txt('430',919,623,304,F,1,3,0,.5,shadow=True)
  txt('km/h',1323,622,62,yellow,1,3)
 txt('MTR   /   CHINA TRAINS',959,181,32,F,.94,3,0,.5)
 txt('AI 配音  /  曼波',960,983,27,F,.93,0,0,.5)
 if i>90:box(0,0,W,H,black,.82*clamp((i-90)/5))
def render(version,i):
 seq=sheets[version];size=len(seq)
 if i<96:return intro(i)
 pos=(i-96)/24
 index=min(size-1,int(pos));ph=pos-index
 k,d,v=seq[index]
 if size==48:
  lights=smooth((pos-9)/.73)-smooth((pos-17)/.69)+smooth((pos-30)/.6)-smooth((pos-33)/.67)
 else:
  lights=smooth((pos-22)/.8)-smooth((pos-30)/.75)+smooth((pos-43)/.72)-smooth((pos-63)/.76)+smooth((pos-74)/.69)-smooth((pos-84)/.7)+smooth((pos-104)/.7)-smooth((pos-113)/.8)
 pulse=(1-clamp(ph/.41))**2
 if i>=length(version)-96:
  scene(k,d+v*.4*(ph-.93*(i-length(version)+96)/24),0,1,i/60)
  return title(seq,i,version)
 scene(k,d+v*.4*ph,pulse,index/(size-1),i/60,lights)
 # Simulate the brief exposure of the tracking lens as a unit passes a section lamp.
 if pulse>.001:
  shade(0,0,W,380,aqua if index%8 else yellow,(.13 if index%4 else .27)*pulse,0)
 hud(k,index,size,ph,index/(size-1))


def video(version):
 start=time.time()
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','60','-i','-','-an','-filter_threads','2','-vf','scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p','-c:v','libx264','-threads','6','-preset','veryfast','-g','96','-keyint_min','12','-crf','15','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(tmp/(version+'.mp4'))]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 for i in range(length(version)):
  render(version,i)
  p.stdin.write(memoryview(pix))
  if i%600==0:print(version,i,round(time.time()-start,2),flush=True)
 p.stdin.close();assert p.wait()==0
 print(version,'done',round(time.time()-start,2),flush=True)
if __name__=='__main__':
 for version in sys.argv[1:]:video(version)
