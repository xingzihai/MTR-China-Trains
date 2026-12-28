"""Conform all plates at 60p. Titles, colour, contact sheets, clean soundtrack and voice exports."""
from timeline import *
from travel import gradient,glow2
import av
from av.video.reformatter import Colorspace
from PIL import ImageDraw
ICE='#56F6FF';APR='#FF6637';PAPER='#F5F9FD';SHADE='#020813';LIME='#E2FF74'
narrow=sk.Typeface.MakeFromFile('/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf')
assert narrow
def numerals(s,x,y,sz,c=PAPER,a=1,align=0,skew=-.18):
 ft=sk.Font(narrow,sz,1,skew)
 x-=ft.measureText(s)*align
 cv.drawString(s,x+1,y+4,ft,paint(SHADE,.32*a))
 cv.drawString(s,x,y,ft,paint(c,a))
def tag(x,y,h,a=1):
 for j in range(3):
  quad(x+h*(j-1)*.45,y,h*.31,h,h*.50,[APR,PAPER,ICE][j],a)
def stroke(x,y,xx,yy,col,w=2,a=1):
 cv.drawLine(x,y,xx,yy,sk.Paint(Color=ccol(col,a),AntiAlias=True,StrokeWidth=w))
def logo(x,y,z=1,a=1):
 cv.save()
 cv.translate(x,y);cv.scale(z,z)
 tag(10,-28,28,a)
 txt('MTR',71,1,39,PAPER,a,3)
 txt('中国列车',190,-1,31,PAPER,a,0,-.11)
 cv.restore()
def mast():
 shade(0,0,W,212,SHADE,.58,0)
 logo(79,90,.93)
 txt('powered by xingzihai',1841,89,24,PAPER,.95,1,-.092,1,0,True)
def dash(k,index,count,phase,name):
 c=catalog[k]
 v=c['speed'];label,sub=machine(c)
 if k=='hkq':label='香港 觀塘線'
 accent=ICE if v<100 else (LIME if v<200 else '#FFB447' if v<310 else '#FF673E')
 fade=(1-clamp(phase/.44))**3
 mast()
 shade(0,735,W,345,SHADE,0,.875)
 # The strip of four segments is tied to the drum's quarter-note pulse.
 for i in range(4):
  quad(80+i*23,849,17,5,2,accent if i==index%4 else PAPER,1 if i==index%4 else .45)
 numerals(f'{index+1:03}',177,858,34,PAPER,.98,0,-.135)
 txt(' / '+str(count),229,858,22,PAPER,.89,1,-.11)
 txt(label,74,942,75,PAPER,1,0,-.105,0,1130,True)
 txt(sub,79,997,34,'#D9E7FA',.98,0,-.055,0,1000,True)
 # Fixed baseline. Use an independent readout for the source of each speed.
 basis={'最高运营':'运营上限','最高运行':'运行上限','车型运营':'车型运营','历史运营':'历史运营','车辆最高':'车辆上限','机车最高':'机车上限','设计时速':'设计时速'}[c['basis']]
 if k=='byd':basis='园区限速'
 numerals(str(v),1647,983,203,PAPER,1,1)
 quad(1667,876,6,107,22,accent)
 txt(basis,1840,922,30,PAPER,.97,0,-.085,1,0,True)
 numerals('km/h',1830,984,67,accent,1,1)
 # A thin measuring rule occupies the safe title edge.
 x=1343+v*1.15
 quad(1344,1009,495,3,1,PAPER,.37)
 quad(1344,1008,v*1.15,5,2,accent)
 quad(x-5,1004,9,13,3,PAPER)
 if fade>.001:glow2(x,1010,147,26,accent,.44*fade)
def wordmark(x,y,h,a=1,swoop=0):
 # The cut in both glyphs follows a strip of reflected light along the body.
 cv.save();cv.translate(x,y);cv.scale(h/200,h/200)
 for lo,hi,shift in ((-198,-65,5),(-65,-50,-6),(-50,34,-1)):
  cv.save()
  cv.clipRect(sk.Rect.MakeLTRB(-200,lo,560,hi))
  cv.translate(shift*swoop,0)
  cv.scale(1.16,1)
  for xx,cc in ((-6,APR),(6,ICE),(0,PAPER)):
   txt('轨变',xx,0,200,cc,a*(1 if not xx else .81),0,-.207)
  cv.restore()
 cv.restore()
def open_title(i,talk):
 # Headlights and the windscreen remain visible throughout.
 f=smooth((i+4)/9)*(1-smooth((i-40)/11))
 if f>.002:
  a=smooth(i/19)
  scale=.76+.24*a+.024*i/48
  shade(0,662,W,418,SHADE,0,.74*f)
  cv.save();cv.translate(945,854+28*(1-f));cv.scale(scale,scale)
  wordmark(-239,0,166,f,1.+8*(1-f));cv.restore()
  txt('M T R     /     C H I N A   T R A I N S',960,944,26,ICE,f,1,-.125,.5,0,True)
 if talk:
  txt('AI 配音    曼波',1840,89,27,PAPER,.95*smooth((i+3)/10)*(1-smooth((i-63)/14)),0,-.095,1,0,True)
 if i>78:
  shade(0,0,W,H,SHADE,.03,.32*smooth((i-78)/14))
  if i>90:glow2(1920-96*(95-i),465,870,1080,'#F37935',.41*(i-90)/6)
def end_title(q,n):
 a=smooth(q/11)
 shade(0,0,W,155,SHADE,.78,0)
 shade(0,861,W,219,SHADE,0,.59)
 cv.drawRect(sk.Rect.MakeWH(W,H),gradient(0,0,1420,0,[(SHADE,.84*a),(SHADE,.61*a),(SHADE,.32*a),(SHADE,0)],[0,.473,.72,1]))
 cv.save()
 dx=-120*(1-a)
 cv.translate(103+dx,0)
 tag(19,175,39,a)
 txt('MTR',102,217,55,PAPER,a,3)
 txt('中国列车追加包',270,215,46,PAPER,a,0,-.10)
 wordmark(3,501,242,a,1+11*(1-a))
 txt('S H I F T',650,502,41,ICE,a,3)
 txt('154 款编组',3,674,67,PAPER,a,0,-.114)
 quad(374,622,6,53,11,ICE,a)
 txt('开源免费',423,674,62,PAPER,a,0,-.114)
 txt('github.com/xingzihai/MTR-China-Trains',7,769,42,ICE,a,2,0,0,976,True)
 txt('powered by xingzihai',6,924,30,PAPER,a,1,-.09)
 txt('追加包模型离线渲染',6,973,24,PAPER,a*.83,0,0)
 cv.restore()
 if q>n-9:box(0,0,W,H,SHADE,.75*smooth((q-n+9)/9))
def paint_frame(ver,n,name,i,j,talk=True):
 if n<96:
  open_title(n,talk);return
 k,d,p,phase=detail(ver,n)
 num=len(sheets[ver])
 q=n-i
 if name in external:
  if name in ('street','gravity','race','cabsee','freight'):shade(0,0,W,H,'#1D2246',.038,.046)
  if name=='atlas':
   if q>=72:
    shade(0,0,W,169,SHADE,.94,0)
    a=88 if ver=='short' else 114
    if q>=a:end_title(q-a,j-i-a)
    return
 dash(k,p,num,phase,name)
def frames(ver,name,b,i,j,seek=None):
 if name in external or name=='launch':
  path=D/name/(ver+'.mp4') if name!='launch' else D/'launch.mp4'
  with av.open(str(path)) as file:
   st=file.streams.video[0]
   assert st.frames==j-i and st.average_rate==60,(path,st.frames,j-i)
   st.thread_count=3;st.thread_type='AUTO'
   if seek is not None:file.seek(int((seek-i)/60/st.time_base),stream=st)
   count=0
   for fr in file.decode(video=0):
    n=i+round(fr.time*60)
    if seek is not None and n!=seek:continue
    pix[:]=fr.to_ndarray(format='bgra',src_colorspace=Colorspace.ITU709)
    yield n
    count+=1
    if seek is not None:break
   assert count==(1 if seek!=None else j-i),(name,count)
 else:
  path=D/f'clip-{ver}-{b}.raw'
  if seek is not None and (not path.exists() or path.stat().st_size<(seek-i+1)*W*H*4):
   from travel import local
   local(ver,seek)
   yield seek
   return
  assert path.stat().st_size==(j-i)*W*H*4,path
  with path.open('rb') as f:
   if seek is not None:f.seek((seek-i)*W*H*4)
   for n in (range(i,j) if seek is None else [seek]):
    assert f.readinto(pix)==pix.nbytes
    yield n
def still(ver,n,out=None,size=960):
 b,name,i,j=shot(ver,n)
 for _ in frames(ver,name,b,i,j,n):
  paint_frame(ver,n,name,i,j)
  save(out or D/f'pic{ver}{n:04}.jpg',size)
if __name__=='__main__':
 for frame_no in sys.argv[2:]:still(sys.argv[1],int(frame_no))
