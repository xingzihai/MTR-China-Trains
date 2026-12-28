"""Original postcard architecture for the first eight city portraits."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,random,math,os
out=Path(os.getenv('SILVER_TMP','/tmp/prism-firstwatch/silver'))
out.mkdir(parents=True,exist_ok=True)
skies=[['120F39','BF6248','FFAB64','492033'],['171830','7A9494','FAD891','223348'],['1A4154','FFA556','FFC483','341A38'],['273750','F05D31','FFBE72','472646'],['171936','575BAC','FC997C','2D2857'],['081336','3B3798','F75D91','34265E'],['0B1732','263B85','FF995F','41295D'],['121442','443599','ED5C98','212255']]
def rgb(c):return np.array(list(bytes.fromhex(c)))
def shade(c,t):return tuple(np.clip(rgb(c)*t,0,255).astype(int))
def sky(v):
 r=random.Random(v+2)
 p=skies[v]
 arr=np.array([np.interp(np.arange(870),[0,235,526,655,870],[rgb(c)[j] for c in p+[p[0]]]) for j in range(3)],dtype=np.uint8).T
 im=Image.fromarray(np.tile(arr[:,None,:],(1,2130,1)))
 d=ImageDraw.Draw(im)
 def rec(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),c)
 def line(pts,c,w=2):d.line(pts,c,w)
 def poly(pts,c):d.polygon(pts,c)
 def disk(x,y,a,c):d.ellipse((x-a,y-a,x+a,y+a),c)
 sunx=[255,350,313,285,362,366,418,379][v]
 suny=[302,282,270,276,327,325,304,287][v]
 gold='#FFBC59';white='#FFECB2';red='#DF3E28';dark='#121933';cyan='#80DAFF';pink='#FF478B';ink='#222039'
 disk(sunx,suny,[121,77,122,115,60,48,73,40][v],white)
 for j in range(56):
  y=r.randint(156,410);x=r.randint(0,2048)
  rec(x,y,r.randint(45,265),r.randint(1,4),shade(p[2],.93))
 for t in range(3):
  points=[(-40,620)]
  for j in range(111):
   x=j*20;b=411+36*t+math.sin(j*.312+t*1.17)*30+r.randint(-11,11)
   points.append((x,b))
  poly(points+[(2180,660)],shade(p[3],2.1-t*.48))
 for j in range(97):
  x=r.randrange(2120);w=r.randint(20,74);h=r.randint(48,305 if x>600 else 134)
  c=shade(p[3],r.uniform(.66,1.54));rec(x,577-h,w,h,c)
  rec(x+w-10,579-h,9,h,shade(p[3],.58));rec(x,577-h,w,3,shade(p[2],.65))
  for y in range(583-h,572,11):
   for k in range(x+3,x+w-10,10):
    if r.random()<.41:rec(k,y,5,3,r.choice([gold,cyan,white]))
 def roof(x,y,w,h,a=gold):
  poly([(x-w,y),(x-w*.8,y+6),(x-w*.58,y-2),(x-w*.28,y-h),(x+w*.28,y-h),(x+w*.58,y-2),(x+w*.8,y+6),(x+w,y),(x+w*.82,y+17),(x-w*.82,y+17)],dark)
  line([(x-w,y-4),(x-w*.8,y+3),(x-w*.58,y-5),(x-w*.28,y-h-2),(x+w*.28,y-h-2),(x+w*.58,y-5),(x+w*.8,y+3),(x+w,y-4)],a,5)
  rec(x-w*.68,y+12,1.36*w,4,a)
  for a1 in range(8):rec(x-w*.5+a1*w*.143,y+23,4,20,white)
 def pagoda(x,y,ht,levels,w):
  rec(x-3,y-58,6,62,dark);disk(x,y-42,5,gold)
  for j in range(levels):
   z=y+ht*(j+1)/levels;u=w*(.47+.53*(j+1)/levels)
   rec(x-u*.58,z,u*1.16,ht/levels+6,'#96242E')
   rec(x-u*.48,z,u*.96,ht/levels+6,ink)
   roof(x,z,u,ht/levels*.85)
 def facade(x,y,w,h,c,light,cols=8):
  rec(x,y,w,h,c)
  rec(x+w*.71,y,w*.29,h,'#192745')
  for j in range(0,cols):
   for k in range(6,h-4,11):
    rec(x+j*w/cols+2,y+k,w/cols*.58,4,r.choice([light,c,'#C6DEEF']))
  rec(x,y,w,3,light)
 if v==0:
  # Yinchuan. Paired pagodas over the lake.
  for x in [221,356]:
   pagoda(x,202,303,9,55)
   rec(x-36,500,72,94,'#702D24')
   rec(x-23,518,46,41,dark)
  roof(282,497,210,29)
  rec(150,517,258,67,'#852D1E')
  for x in range(170,402,31):rec(x,528,11,42,white)
 if v==1:
  # Victoria Harbour skyline with the Bank of China Tower's cross bracing.
  facade(99,314,70,253,dark,white)
  facade(226,189,99,385,'#0C3151',gold)
  rec(243,125,4,75,white);rec(289,143,4,68,white)
  for z in range(193,530,90):
   line([(227,z),(323,z+89)],white,5)
   line([(323,z),(227,z+89)],white,5)
  for x in [353,377,401]:facade(x,247-55*(x!=353),24,382,dark,cyan,3)
  facade(158,397,56,180,ink,white,5)
 if v==2:
  # Dalian coastal cable bridge and radial steel lattice.
  for x in [190,399]:
   rec(x-14,237,28,326,dark);rec(x-6,251,12,134,white)
   rec(x-18,235,36,8,red)
  for i in range(-1,2):
   pts=[]
   for j in range(210):
    x=190+i*209+j;z=257+141*math.sin(math.pi*j/209.)
    pts.append((x,z))
    if j%12==0:line([(x,z),(x,454)],dark,2)
   line(pts,dark,6)
  rec(0,454,670,19,ink);rec(0,454,664,6,gold)
 if v==3:
  pagoda(262,184,278,5,124)
  rec(0,500,780,33,dark)
  for j in range(27):line([(j*25,499+33*(j%2)),(25+j*25,532-33*(j%2))],gold,3)
  for j in range(4):rec(36+j*157,532,29,110,ink)
 if v==4:
  # Changchun, a symmetrical clock tower over the old tram roofs.
  facade(86,384,354,198,'#70373F',gold,22)
  for x in range(92,442,24):rec(x,398,7,137,'#E7C78E')
  for x in [163,379]:poly([(x-47,387),(x,342),(x+47,387)],'#6A2625')
  facade(206,289,110,212,'#A25443',white)
  poly([(193,289),(228,243),(261,173),(294,243),(329,289)],ink)
  rec(193,289,137,9,gold);disk(260,337,38,ink);disk(260,337,33,white)
  line([(258,309),(260,338),(277,341)],ink,5)
 if v==5:
  for j in range(2):
   a=153+147*j
   for y in range(154,592,2):
    x=a+19*math.sin((y-164)*.011)*(1-2*j);w=91+11*math.cos(y*.018)
    rec(x,y,w,2,dark)
    if y%6==0:rec(x,y,w,2,cyan if y<304 else pink)
    rec(x,y,6,2,white);rec(x+w-7,y,6,2,cyan)
   rec(a+20,149,54,7,pink)
 if v==6:
  for x,y,w,h in [(100,282,47,248),(365,244,51,296)]:facade(x,y,w,h,ink,gold,4)
  for y in range(125,481,3):
   w=33+25*((y-261)/151)**2
   rec(267-w,y,w*2,3,dark);rec(267-w,y,w*2,1,cyan);rec(267-w,y,5,3,white)
  rec(218,124,101,6,gold)
  rec(93,462,356,77,'#BA2B1B')
  for y,w in [(367,139),(432,174)]:
   rec(268-w*.64,y,1.28*w,99,'#B32423')
   for x in range(186,373,23):rec(x,y+26,11,32,white)
   roof(268,y,w,34)
  rec(20,523,507,62,'#A32D23')
  rec(20,515,507,7,gold)
  for x in range(150,416,58):disk(x,569,18,dark);rec(x-18,567,36,33,dark)
 if v==7:
  # Guangzhou Canton Tower hyperboloid with a radio mast and illuminated lattice.
  for y in range(92,172,4):rec(264,y,6,4,white if y%8 else pink)
  for y in range(171,560):
   t=(y-171)/389;w=30+180*(t-.389)**2
   rec(266-w,y,2*w,1,'#291966')
   c=pink if t<.29 else cyan if t<.59 else gold
   for j in range(14):
    phi=j*math.pi/7+t*math.pi
    if math.cos(phi)>0:rec(264+w*math.sin(phi),y,5,1,white)
   if y%7<3:rec(266-w,y,2*w,1,c)
  for k in range(4):rec(217,164+k*9,96,6,gold if k%2 else pink)
  facade(92,336,73,261,dark,cyan,6);facade(372,279,68,330,dark,cyan,6)
 # River and roads below skyline.
 arr=np.array(im);dy=np.arange(225)
 row=np.maximum(0,573-dy)
 dx=np.arange(2130)[None,:]+np.int32(7*np.sin(dy*1.81))[:,None]
 arr[575:800]=np.uint8(np.minimum(255.,arr[row[:,None],dx%2130]*(.46-dy[:,None,None]*.001)+rgb(p[3])*.54))
 im=Image.fromarray(arr);d=ImageDraw.Draw(im)
 for j in range(780):
  x=r.randrange(2130);y=r.randrange(574,741);rec(x,y,r.randrange(3,55),1,r.choice([gold,pink,cyan,ink]))
 rec(0,569,2129,4,white)
 im=im.filter(ImageFilter.GaussianBlur(.82))
 im.resize((681,278)).save(out/f'sky{v}.jpg',quality=93)
 np.ascontiguousarray(np.array(im)[:,:,::-1]).tofile(out/f'sky{v}.buf')
if __name__=='__main__':
 for v in range(8):sky(v)
