"""16 platforms / 3D station hall and cab interiors. See README.md."""
from prism import *
from pathlib import Path
import csv
job=Path(__file__).resolve().parent
dst=Path(os.environ.get('PLATFORM_FOCUS_TMP','/tmp/pfocus/platform'))
dst.mkdir(parents=True,exist_ok=True)
rows=list(csv.reader((job/'routes.tsv').open(),delimiter='\t'))
keys,stops,refs,descriptions=zip(*rows)
assert list(keys)==[x[0] for x in sheets['all'][61:77]]
colour='7C9142 CE3134 CF006F D83931 D93930 E32B3A D71533 C92937 935A3E 287CD6 123F8D C32939 C52141 C23243 119F62 F4A833'.split()
stext=['Yuyuan Garden','Wenhuagong','Xiongmao Avenue','Pengchengguangchang','Zhonglou','People’s Square','Dongjiekou','Xiguan','Jin’anqiao','Gulou','Tianfu Square','Zhongjie','Hepingqiao','Xinhua Square','Convention Center','Beiguo Shangcheng']
lines='14 1 3 1 2 1 1 1 S1 1 1 1 1 1 1 1'.split()
ambient=[(233,181,214),(255,177,99),(159,228,216),(255,151,87),(255,186,99),(229,220,211),(118,219,222),(254,184,102)]
sampler=sk.SamplingOptions(sk.FilterMode.kLinear)
face=sk.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',2)
def pen(c,alpha=1):return sk.Paint(Color=(min(255,max(0,round(255*alpha)))<<24)|int(c,16),AntiAlias=True)
def flat(canvas,x,y,w,h,c,a=1):
 canvas.drawRect(sk.Rect.MakeXYWH(x,y,w,h),pen(c,a))
def textline(ctx,st,x,y,sz,c,al=.5):
 face1=sk.Font(face,sz)
 ctx.drawString(st,x-face1.measureText(st)*al,y,face1,pen(c))
def material(i):
 # 2x oversampled station signs. Triple edge bevel, inclined brackets, amber
 # reflections on the steel perimeter and shadows in the steel mount.
 s=sk.Surface(1120,290)
 c=s.getCanvas()
 def inset(x,y,w,h,col,a=1):flat(c,x,y,w,h,col,a)
 glow=colour[i]
 for x0 in (125,948):
  inset(x0,0,20,70,'161D21')
  inset(x0+6,0,5,70,'808994')
  inset(x0-9,46,37,20,'071627')
  inset(x0-6,48,34,3,'C0C4C7')
 inset(16,70,1100,211,'01060A',.52)
 inset(8,63,1102,212,'070D13')
 inset(0,57,1101,208,'9BA8AF')
 inset(3,62,1096,201,'303341')
 inset(6,67,1091,192,'0D1521')
 inset(13,74,1075,178,'213346')
 inset(14,76,1072,172,'101723')
 inset(14,229,1072,20,glow)
 inset(14,75,202,157,glow)
 textline(c,lines[i],113,201,121,'FFFFFF')
 x=583
 textline(c,stops[i],x,179,103,'FFFFFF')
 textline(c,stext[i],x,219,34,'E0EAF4')
 # Route directional rail painted into the fascia
 for k in range(4):inset(956+k*27,132,13,45,glow,1-k*.16)
 for n in range(48):inset(15,77+n,1070,1,'B8D4E7',.10*(1.-n/48))
 for x in (10,1092):
  for y in (72,250):
   c.drawCircle(x,y,3,pen('03070B'))
 return s.makeImageSnapshot()
signs=[material(i)for i in range(16)]
architecture_color=np.empty((660,1440,3),'u1')
a=(D/'lens.cpp').read_text()
a=a.replace('int mode,float u){','int mode,float u,const byte8*art){')
a=a[:a.index('    if(tunnel>0.f){')]+(job/'alcove.cpp').read_text()+'\n'+a[a.index('    if(track<2&&!sonic)'):]
a=a.replace('const bool wet=mode==1, alpine=mode==2||mode==4, bridge=mode==4||mode==5, sonic=mode==3;', 'const bool wet=false,alpine=false,bridge=false,sonic=false;')
a=a.replace('if(mode==6 ', 'if(false ').replace('if(mode==0)', 'if(false)')
# No city plate is sampled. The third parameter remains for the shared ABI.
a=a.replace('auto scn=sky+row*8192*3;','')
a=a[:a.index('    int ix=(i+worldOffset)')]+'    base=V{10,20,29};\n'+a[a.index('    float ht=1.6f+pY*v.extra;'):]
assert 'scn' not in a
a=a.replace('int worldOffset=', 'const V areas[8]={'+','.join('V{%d,%d,%d}'%x for x in ambient)+'}; hue=mix(areas[mode],ice,.23f);accent=areas[mode];int worldOffset=')
a=a.replace('spec=spec+ice*(refl*.48f*t*tunnel*cover);','spec=spec+hue*(refl*.34f*t*tunnel*cover);')
a=a.replace('color=color*(1-cover)+car;', '''if(refl>.28f){
      int tx=clamp((int)(690.f+(b-128)*3.2f+(i-509.f)*.6f+u*4.3f),0,1919);
      int ty=clamp((int)(600.f-j*.54f),0,889);
      V light=rgb(art+3*(int(tx*.75f)+1440*min(659,int(ty*.75f))));
      car=car+light*(sat((refl-.28f)*1.67f)*.057f*cover);
    }
    color=color*(1-cover)+car;''')
a=a.replace('.41f-.26f*t','.295f-.19f*t')
(dst/'alight.cpp').write_text(a)
if __name__=='__main__' or not (dst/'alight.so').exists():sp.run(['g++','-std=c++17','-O3','-ffast-math','-fPIC','-shared',str(dst/'alight.cpp'),'-o',str(dst/'alight.so')],check=True)
stage=ct.CDLL(str(dst/'alight.so'))
stage.frame.argtypes=travel.lens.frame.argtypes+[imptr]
stage.frame.restype=None
def station(q):
 j=q//24;i=q%24
 k,d,p,phase=detail('all',1560+q)
 import architecture
 architecture.render(j,i,architecture_color)
 stage.frame(pix,car(k),architecture_color,0,d,catalog[k]['speed'],strong(i,9),p/154,(1560+q)/60,0,1,1.,0.,j,i,architecture_color)
 # Camera shifts slightly wider when the cab door demonstration opens.
 density=cap(q,43,188,14)
 optic(0,q,192,1.016+.076*q/192+.068*density,-.53+.78*q/192,1100+240*density,498,.20*strong(i,11))
 x=475+i*5.;y=-3+sin(.17*q)*3
 cv.save();cv.translate(x,y);cv.skew(0,.047)
 cv.drawImageRect(signs[j],sk.Rect.MakeXYWH(0,0,548,149),sampler)
 cv.restore()
 shade(0,0,W,136,SHADE,.20,0)
 stamp('all','portal',1560+q,1560,1752,True)
 if 59<=q<=160:
  box(1352,828,507,83,'#071627',.90)
  box(1352,828,8,83,'#FC7DB3')
  txt('成都 3 号线',1831,890,58,ICE,1,0,-.02,1,0,True)
  for u in range(3):box(1381+19*u,863,12,12,'#FFABCF',1-.20*u)
if __name__=='__main__' and 'peek' in sys.argv:
 for q in [11,35,59,83,107,131,155,179]:
  station(q)
  save(dst/f'st{q}.jpg',768)
  print(q,flush=True)

flags='-an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
def stream(s):
 return sp.Popen('ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i -'.split()+flags+[str(dst/(s+'.mp4'))],stdin=sp.PIPE)
def archive(s,render,delta):
 ref={}
 p=stream(s)
 tt=time.monotonic()
 for q in range(192):
  render(q)
  if q%24 in (0,10,23):
   ref[str(q+delta)]=pix[::9,::9,2::-1].copy()
  p.stdin.write(memoryview(pix))
  if q%24==10:
   save(dst/f'{s}-{q}.jpg',800)
   print(q,time.monotonic()-tt,flush=True)
 p.stdin.close();assert p.wait()==0
 np.savez(dst/(s+'.npz'),**ref)
if __name__=='__main__' and 'peek' not in sys.argv:archive("station",station,0)
