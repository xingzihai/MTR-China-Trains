"""Six hand-illustrated travelling wayfinding panels and a lit Chengdu skyline."""
import os,sys,subprocess as sp,random,math
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
from math import *
home=Path(os.getenv("TRIAL_TMP","/tmp/prism-firstwatch"))/'cargocity'
src=Path(os.getenv("PRISM_TMP","/tmp/prism"))/'segments'
home.mkdir(exist_ok=True,parents=True)
def panel(k):
 seed=random.Random(k*299+109)
 W=800;H=200
 im=Image.new('RGB',(W,H),'#101421')
 d=ImageDraw.Draw(im)
 def b(x,y,w,h,c):d.rectangle([x,y,x+w,y+h],fill=c)
 def poly(c,*p):d.polygon(p,fill=c)
 def l(c,w,*p):d.line(p,fill=c,width=w,joint='curve')
 def o(x,y,r,c):d.ellipse([x-r,y-r,x+r,y+r],fill=c)
 cold='#2e6d91';sky='#4acad8';aqua='#8dfafa';ink='#11253f';wh='#fef5ca';dark='#15223d';gold='#ffc16e';hilite='#ff6b44'
 for y in range(H):
  u=min(1,y/152)
  c=(62+int(81*u),40+int(11*u),92+int(62*u)) if k in [0,4] else (30+int(20*u),44+int(91*u),92+int(73*u))
  l(c,1,(0,y),(800,y))
 for _ in range(110):
  x,y=seed.randrange(10,792),seed.randrange(10,130)
  o(x,y,seed.choice([.7,1]),sky)
 o(266,88,61,'#e57553');o(266,88,54,gold)
 for y in [80,106,121,132]:l('#e1906a',3,(190,y),(342,y))
 for j in range(5):
  y=seed.randrange(45,117)
  b(seed.randrange(175,699),y,seed.randint(40,125),2,'#faab83')
 for j in range(2):
  p=[(0,179)]
  for x in range(0,826,25):
   y=135+13*j+19*sin(j+x/82)+seed.randrange(-6,6)
   p.append((x,y))
  poly([cold,ink][j],*p,(800,180))
 for idx in range(38):
  x=idx*21+2;h=seed.randint(18,75)
  if k in [1,3]:h=h//3
  c=seed.choice([dark,cold,ink])
  b(x,171-h,seed.randrange(12,32),h,c)
  for j in range(174-h,166,7):
   b(x+3,j,seed.randint(3,17),2,seed.choice([sky,ink,wh,cold]))
 def pagoda(x,y,n,w=62,hh=17):
  for j in range(n):
   q=int(w*(1-j*.062))
   y-=hh
   b(x-int(q*.61),y,2*int(q*.61),hh,ink)
   for a in [-2,-1,0,1,2]:b(x+a*q*.19-2,y+3,5,hh*.6,gold)
   poly(ink,(x-q,y-5),(x-q*.65,y-3),(x,y-hh+1),(x+q*.65,y-3),(x+q,y-5),(x+q*.63,y+3),(x-q*.63,y+3))
   l(gold,3,(x-q,y-5),(x-q*.65,y),(x+q*.65,y),(x+q,y-5))
  b(x-2,y-hh-9,4,hh+6,wh);o(x,y-hh-11,3,wh)
 if k==0:
  for x,h in [(386,111),(423,76),(568,92),(609,119),(656,74),(341,88)]:
   b(x,171-h,33,h,ink)
   for i in range(174-h,164,6): b(x+3,i,24,2,cold)
   l(aqua,3,(x,171),(x,171-h),(x+33,171-h))
  poly(ink,(452,170),(461,62),(490,12),(517,62),(530,170))
  for dx in [-35,-22,-14,-7,0,7,14,22,35]:
   l(aqua if abs(dx)>16 else gold,3,(490+dx,170),(490+dx*.6,63),(490,12))
  o(490,14,3,wh)
 elif k==1:
  pagoda(409,174,7,89,17)
  for x in [123,170,215]:
   b(x,136,8,30,ink);o(x+4,132,7,gold)
 elif k==2:
  for x in [286,531]:
   poly(ink,(x-20,169),(x-12,41),(x+12,41),(x+20,169))
   l(gold,5,(x-16,168),(x-10,41),(x+10,41),(x+16,168))
   b(x-13,75,26,8,gold)
   for v in [-9,9]:o(x+v,40,5,wh)
  for a,h in [(41,168),(286,41),(531,41)]:
   curve=[]
   for i in range(246):
    q=i/245
    y=h+((168 if a==531 else 41)-h)*q+(61 if a==286 else 22)*4*q*(1-q)
    curve.append((a+i,y))
    if i%12==0 and y<139:l(wh,1,(a+i,y),(a+i,139))
   l(gold,5,*curve)
  b(0,133,800,14,ink);b(0,133,800,3,wh);b(0,143,800,3,gold)
 elif k==3:
  pagoda(240,171,7,51,17);pagoda(589,171,7,40,14)
  for x in [349,416,483]:pagoda(x,171,1,46,23)
 else:
  c=425
  for idx in range(18):
   a=idx*pi/9
   l([aqua,gold,wh,'#fb5ca4'][idx%4],3,(c+64*cos(a),175),(c+46*cos(a+2.25),53))
  for i in range(8):b(c-38,49+i,77,1,wh)
  l(wh,5,(c,49),(c,11));o(c,10,4,gold)
  b(549,74,38,93,ink);b(549,74,38,3,aqua)
  for i in range(80,171,6):b(552,i,30,2,sky)
 b(0,169,800,31,ink)
 for i in range(370):
  x=seed.randint(0,799)
  c=seed.choice([sky,gold,cold,ink,ink])
  b(x,seed.randint(170,197),seed.randint(5,31),2,c)
 for x in [0,782]:b(x,0,18,200,dark);b(x+5,4,5,191,aqua)
 for y in [0,191]:b(0,y,800,9,dark);b(0,y+3,800,2,gold)
 for y in range(1,200,4):l((29,46,78),1,(0,y),(800,y))
 return Image.blend(im,im.filter(ImageFilter.GaussianBlur(3)),.18)
def tower():
 im=Image.new('RGBA',(190,472))
 d=ImageDraw.Draw(im)
 def l(c,w,*pts):d.line(pts,fill=c,width=w)
 for x in [-1,0,1]:
  l('#102647',15,(93+x*42,472),(93+x*14,168))
  l('#65cbff',4,(93+x*42,472),(93+x*14,168))
 l('#ffc74d',8,(93,180),(93,9));l('#ef70e9',16,(93,155),(93,70))
 for i in range(9):
  q=76-abs(i-3)*8
  h=120+i*8
  l('#061530',9,(93-q,h),(93+q,h))
  l(['#5cfaff','#f774e7','#ffc965'][i%3],4,(93-q,h),(93+q,h))
 d.ellipse([85,4,102,17],fill='#ffffff')
 return im
# Plane extents specified on a 440-wide reference. Vertical edges stay vertical.
poses=[(112,39,195,45,.132,17),(111,38,197,45,.131,18),(18,47,199,55,.132,27),(17,91,186,58,.351,19),(11,109,174,64,.463,15),(61,34,48,117,0,6)]
def art(k):
 x,y,w,h,s,move=poses[k];f=1920/440
 width,height=round(w*f),round(h*f)
 im=(tower() if k==5 else panel(k)).convert('RGBA').resize((width,height),Image.Resampling.LANCZOS)
 out=im.transform((width,height+round(width*s)),Image.Transform.AFFINE,(1,0,0,s,1,-width*s),Image.Resampling.BILINEAR)
 out.save(home/f'{k}.png')
 return [round(x*f),round((y-w*s)*f),round(move*f),s]
beats=[4,5,6,12,15,18]
def process():
 ins=[]
 graph=['[0:v][1:v]concat=n=2:v=1:a=0,settb=1/60,setpts=N[side0]']
 for k,n in enumerate(beats):
  x,y,m,s=art(k)
  ins.extend(['-threads','1','-i',str(home/f'{k}.png')])
  dt=f'({m}*(n-{n*24+12})/24)'
  graph.append(f"[side{k}][{k+2}:v]overlay=x='{x}+{dt}':y='{y}-{s}*{dt}':enable='between(n,{n*24},{n*24+23})':eof_action=repeat[side{k+1}]")
 args=['ffmpeg','-loglevel','error','-nostdin','-y','-filter_complex_threads','1']
 for key in ['101','118']:args.extend(['-threads','1','-i',str(src/('all-'+key+'.mp4'))])
 args.extend(ins+['-filter_complex',';'.join(graph),'-map','[side6]'])
 args.extend('-an -r 60 -c:v libx264 -threads 1 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p -video_track_timescale 60000'.split()+[str(home/'cargocity.mp4')])
 sp.run(args,check=True)
if __name__=='__main__':process()
