"""Sixteen live sets. Instanced blocks have integer colour variation, ornament and ambient shadows."""
from way import *
from solid import *
from math import *
import random
colors=[
('ffcd8a','7899d4','F89442'),('ffd395','79a4d5','ffb04a'),('b8d9ee','4788cf','ffeaa1'),('c2e2f8','3f7eb3','e1eff8'),
('f7e5ba','5391cd','fbb975'),('b8ccda','4389bc','f78343'),('b8e1dd','619bbe','d4ee99'),('dee3db','6398c6','6686b3'),
('ebffff','2764a8','a5ecff'),('ffeccb','5092c9','c5e5ab'),('b5ddfb','418ec5','e0e4eb'),('ebac8f','5766a1','f9a55d'),
('464756','252033','fff2ce'),('ffb0a2','677fc9','f17142'),('fad89a','5792b2','fee274'),('cc827d','2e367e','b5adff')]
autumn=(0xc73624,0xf8501c,0xea5c20,0xffa020,0xe47a18)
oak=(0x356f43,0x659740,0x7aac46,0x456c36,0x4e8334)
pine=(0x276045,0x2b7758,0x386d4c)
pink=(0xee899f,0xffb2c3,0xf4abad)
roof='2a3c51';dark='212936';gold='ffcb70';white='f4f0e4'
def landscape(j):
 s=Scene();q=s.box;b=s.beam;r=random.Random(7890+j)
 original=(j+.5)*70/9;d=original
 permanent(s,j,d)
 if j==12:
  station(s,d)
  q(1.5,-.20,d-42,12,.27,138,'302e31',11)
  q(1.,2.0,d-97,18,9.,1.,'20202d')
  q(.8,2.3,d-96,5.45,6.,1.,'05070b')
  for i in range(5):
   q(3.55,1.5,d-94+i*2,.23,.158,.37,'dc2417',6)
   q(-3.7,.35+i*.7,d-92,1.,.315,7,'373441')
  for t in range(-88,16,6):
   z=d+t
   q(-16.5,1.31,z,1.1,.12,4,'ebc046')
   def panel(x,*args):q(x+.99,*args)
   panel(4.93,2.93,z,.27,2.07,4.14,'2f2c2e',2)
   panel(4.81,2.93,z,.15,1.93,3.96,'ead2a9',8)
   for xx in range(13):
    h=.28+.5*abs(sin(xx*1.26)+.42*cos(xx*2.86))
    panel(4.718,2.07+h*.5,z-1.83+xx*.285,.051,h,.31,'696d78',8)
    panel(4.69,2.12+h*.22,z-1.83+xx*.285,.046,h*.47,.31,'454965',8)
   panel(4.707,3.36,z-1.18,.061,.56,.56,'bd3f23',8)
   for k in (-1,1):panel(4.704,3.36+k*.334,z-1.18,.063,.118,.38,'bd3f23',8)
   panel(5.15,.91,z,.24,.06,5.97,'ffb165',6)
   for y in [.58,.66,3.05,3.12,3.22,3.28]:q(5.59,y,z,.08,.05,6.0,'635a58',2)
  return s
 water=j in (3,5,6,7,9,10)
 level=-4.19 if 3<=j<=10 else -.06
 q(0,level-.15,d-28,335,.30,242,'3d8198' if water else '638941',4 if water else 3)
 if not 3<=j<=10:
  for i in (-1,1):
   q(7.8*i,-.12,d-31,9.08,.24,154,'464859' if j not in (0,2,14) else '8eb44a',11 if j not in (0,2,14) else 3)
   for z in range(-104,12,6):
    q(7.81*i,.013,d+z,.084,.024,2.71,'ebe6cb',0)
    q(3.44*i,.07,d+z,.56,.27,5.94,'a39984',0)
 def tree(x,z,sz=1,tones=oak,y=None,ever=False):
  if y==None:y=level
  trunk=3.82*sz
  q(x,y+trunk*.49,z,.45*sz,trunk,.45*sz,'70513c',7)
  if sz>.4 and not ever:
   for sign in (-1,1):
    q(x+sign*sz*.39,y+sz*2.55,z,.86*sz,.28*sz,.29*sz,'594232',7)
    q(x+sign*sz*.74,y+sz*2.96,z,.24*sz,.92*sz,.29*sz,'594232',7)
   for zi in (-1,1):
    for xi in (-1,1):
     q(x+xi*1.012*sz,y+sz*3.3,z+zi*sz*1.02,.792*sz,.755*sz,.752*sz,adjust(tones[1],.86),5)

  if ever:
   for k in range(6):
    w=(3.4-k*.49)*sz
    q(x,y+(1.64+k*.65)*sz,z,w,.78*sz,w,adjust(r.choice(pine),.8+k*.08),5)
    if j==8:q(x,y+(2.07+k*.65)*sz,z,w+.01,.134*sz,w+.01,'e2f2fa')
   return
  for y1,radius in [(2.7,1),(3.49,1.21),(4.24,.91),(4.97,.52)]:
   for ax,az in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]:
    w=sz*radius*r.uniform(1.14,1.45)
    x1=x+sz*ax*radius;z1=z+sz*az*radius
    q(x1,y+y1*sz,z1,w,sz*r.uniform(.89,1.22),w,adjust(r.choice(tones),.69+.079*y1),5)
 def home(x,z,w=6,h=4.7,y=None,tile=roof,walls=white):
  if y==None:y=level
  q(x,y+h*.5,z,w,h,w*.86,walls,0)
  for i in range(5):
   q(x,y+h+i*w*.057,z,w*1.18,w*.062,(.99-i*.183)*w,tile,7)
  q(x,y+h+w*.304,z,w*1.23,.22,w*.12,tile,7)
  for v in (-1,1):
   for xx in [-.32,-.15,.16,.32]:
    q(x+w*xx,y+h*.62,z+w*v*.43,w*.116,h*.316,.164,'352d2b')
    q(x+w*xx,y+h*.62,z+w*v*.452,w*.086,h*.254,.074,r.choice(('f2af55','476682','2e4554')),1)
   q(x+.50*w,y+h*.56,z+v*.204*w,.17,h*.23,w*.24,'28344a',1)
  q(x,y+.19,z,w+.29,.38,w*.86+.28,'463d3c')
  q(x,y+h*.38,z,w+.22,.13,w*.86+.21,'44352c')
 def pagoda(x,z,w,y):
  q(x,y+.29,z,w+.5,.58,w+.5,'a08f80')
  for lev in range(4):
   width=w*(1-lev*.135); yy=y+lev*2.8
   q(x,yy+1.65,z,width*.72,2.33,width*.72,'b44026')
   for a in (-1,1):
    for u in (-1,1):
     q(x+a*width*.35,yy+1.54,z+u*width*.35,.29,2.64,.29,'d04824',7)
     q(x+a*width*.492,yy+2.77,z+u*width*.493,.59,.49,.6,roof)
    for v in range(-2,3):
     q(x+a*.365*width,yy+1.64,z+v*width*.108,.11,1.22,width*.074,gold,6)
     q(x+v*width*.108,yy+1.64,z+a*.365*width,width*.074,1.22,.11,gold,6)
   for v in range(4):
    sz=(1.07-v*.149)*width
    q(x,yy+2.59+.227*v,z,sz,.275,sz,roof if v else '394e54',7)
   q(x,yy+2.46,z,width,.14,width,'ffc459',6)
   q(x,yy+.48,z,width*.89,.18,width*.89,'a0442e')
  q(x,y+12.45,z,.318,2.68,.318,'efbc5e',6)
 def high(x,z,w,h,c,levels=True,detail=False):
  # Painted floor infill, projecting facade piers, slab crowns, rooftop equipment.
  q(x,level+h/2,z,w,h,w*.97,c,12)
  q(x,level+h,z,w+.35,.463,w*1.01,c)
  q(x,level+h+.63,z,w*.51,1.24,w*.43,'56616a')
  for dx in [-.478,.478]:q(x+w*dx,level+h/2,z+w*.47,.392,h,.5,c)
  if detail:
   for n in range(1,floor(h/3.0)):
    yy=level+n*3
    q(x,yy,z,w+.39,.14,w*1.033,c,0)
    q(x+w*.55,yy+.32,z,.758,.61,w*.468,adjust(c,.84),2)
    q(x+w*.565,yy+.6,z,.74,.056,w*.494,'5f6360',2)
    for t in (-1,1):
     q(x+w*.54,yy+1.21,z+w*t*.381,.545,.576,.861,'eee5c6')
     q(x+w*.545,yy+1.21,z+w*t*.393,.601,.306,.485,'686662')
 if j in (1,3,4,5,10,11,13,14,15):
  for z in range(-118,28,13):
   high(-r.uniform(45,96),z+d,11,r.uniform(14,44),r.choice(('a3999f','9ca2b1','687693','6693ae')))
  for x in range(-55,85,10):high(x,d-r.uniform(106,127),8,r.uniform(9,33),'9aa9bc')
 for n in range(20):
  x,z=r.uniform(-80,69),d-r.uniform(69,149)
  h=r.uniform(13,39)
  for a in range(4):
   q(x+a*4.64,h+(a%2)*.84,z,5.39,1.76,4.22,'ffeedc' if j in (0,1,11,13,14,15) else 'e0edfc',13)
 if j==0:
  for a in range(23):
   x=-r.uniform(19,85);z=d-r.uniform(14,98)
   y=r.uniform(1,8)
   for l in range(5):
    q(x,y*.188*l,z,15.4-l*2.41,y*.43,17.-l*2.63,'86563b',3)
   tree(x,z,1.35,autumn,y)
  q(-42,3.2,d-47,20,6.4,17,'89563a',3);pagoda(-42,d-47,8.8,6.34)
  for z in range(-61,14,5):tree(-7.7,d+z,r.uniform(.75,1.04),autumn)
  for i in range(25):
   xx=r.uniform(-38,47);zz=d-r.uniform(84,102)
   yy=r.uniform(9.,19.)
   for n in range(7):q(xx,yy*n/7,zz,21.7-2.7*n,yy*.203,21.-2.67*n,'715442',3)
  for z in range(-35,8,2):
   tree(-5.36,d+z,.29,autumn)
  for z in range(-66,0,7):tree(12.2,d+z,r.uniform(1.1,1.88),autumn)
 if j==1:
  for i,col in enumerate(('d59b79','f9dfbc','e6a382','a3b6a5','dbcba9','b59376')):
   z=d-i*10-5
   high(-16,z,9.87,26+i%3*4,col,1,True)
   q(-10.45,2.43,z,1.8,.366,9.43,'2b806e')
   q(-10.65,1.4,z,1,1.91,9.06,'ffd078',1)
   for k in range(7):q(-10.08,1.4,z+(k-3)*1.28,.267,2,.108,'423631')
   q(-9.6,3.8,z+1.4,1.93,3.23,.34,'c64235')
   q(-9.6,3.8,z+1.57,1.49,2.96,.039,'fa9748',6)
  for z in range(-74,4,14):high(14.5,d+z,8.1,13+r.uniform(0,8),'d29873',1,True)
 if j==2:
  q(-25,.22,d-10,39,.61,78,'dca02b',3)
  for x in range(10,26,5):
   for z in range(-40,15,7):q(-x,.668,d+z,4.8,.416,6.53,'f8d54b',5)
  for n in range(630):
   x,z=-r.uniform(4.26,17),d+r.uniform(-24,6)
   h=r.uniform(.60,1.81);q(x,h*.5,z,.17,h,.18,'7d9232',5)
   q(x,h,z,.42,.32,.396,r.choice(['ffd647','e8c419','ffe67c']),5)
  for z in range(-71,12,10):home(-24,d+z,8,5.8);tree(-17,d+z+4,2)
  for z in range(-51,0,6):tree(10,d+z,1.25,pink)
  for z in range(-56,14,4):tree(-5.6,d+z,.48,oak)
  for x in range(-58,56,9):tree(x,d-r.uniform(70,94),r.uniform(1.55,3.53),oak)
 if j==3:
  for i in range(7):high(-35+i*1.21,d-12-i*11,8.21,r.uniform(10,16),'7fabc3')
  for i in range(7):
   x,z=-13,d-9*i
   q(x,-4,z,9,1.46,10,'5d884c',3)
   tree(x,z,1.05,oak,-3.2)
   tree(x-2,z+5,.96,pink,-3.2)
   tree(x+1.6,z+2.6,1.54,pink,-3.13)
 if j==4:
  q(-23,level,d-11,34,1.32,72,'abafae',0)
  for i in range(7):
   x=-8-i*2.31;y=2.32+.155*(3-abs(i-3))
   q(x,y,d-21,2.38,.22,51,'d4d4da',2)
   q(x,y+.1,d-21,.24,.21,51,'667986',2)
  for z in range(-47,8,4):
   for x in (-8.43,-21.4):
    q(x,-1.04,d+z,.34,6.33,.34,'9ca5ad',2)
    b((x,.81,d+z),(x,2.38,d+z+2),.13,'e0e2e8',2)
    b((x,.81,d+z),(x,2.38,d+z-2),.13,'e0e2e8',2)
   q(-13.8,1.97,d+z,13.97,.24,.22,'475d70')
   q(-7.86,2.18,d+z,.164,.15,3.82,'b1e3f7',6)
   q(-10.1,-1.23,d+z,.15,3.45,3.9,'4790ae',1)
 if j==5:
  q(-22,-4,d-8,23,1.55,78,'778185')
  for z in (-18,-6,7):
   x=-15.1;y=d+z
   c='ca3e25'
   for a in (-1,1):
    b((x+a*3,-3.70,y),(x+a*1.8,5.11,y),.59,c)
    b((x+a*1.95,4.52,y),(x+a*.21,7.68,y),.22,c)
   q(x,4.13,y,8,.64,.85,c)
   q(x,7.68,y,.64,.43,.69,c)
   b((x-7.82,4.13,y),(x,7.68,y),.091,'5f493d')
   b((x+8.25,4.13,y),(x,7.68,y),.091,'5f493d')
   q(x,4.2,y,16.42,.46,.65,c)
   q(x+3,3.67,y,1.45,1.79,1.65,'ffe688')
   q(x+3,3.95,y,1.49,.61,1.7,'375365')
  for z in range(-42,15,7):
   for x in (-28,-25,-22):
    q(x,-2,d+z,2.42,2.5,6,r.choice(['245ca3','cc3c24','e99323','218682']),7)
 if j in (6,7,8,9,10):
  # stepped landscape on each bank, visible from the top of the crane
  for x in (-24,-35,-46,24,38):
   for z in range(-44,21,9):
    y=r.uniform(-3.4,-1.6)
    q(x,y-3.12,d+z,12,6,10,'819c4b' if j!=8 else 'ddeafa',3)
    if j in (6,8):
     a=r.uniform(5,11) if j==8 else r.uniform(3,8)
     for u in range(7):
      w=(8.2-u*.93) if j==6 else 11-u*1.41
      q(x+u*.27,y+a*u/7,d+z,w,a/5,w*1.12,('d5eaf4' if u>2 else '72899c') if j==8 else ('6a913a' if u>3 else '62795b'),3)
    elif j in (7,10):home(x,d+z,7.23,5,y,roof if j==7 else 'ad4632')
    else:tree(x,d+z,1.2,oak,y)
  if j==6:
   for h in range(9):
    x,z=-r.uniform(8,14),d-r.uniform(-4,24)
    for m in range(6):
     q(x+.05*m,-3.7+m*.81,z,.67*(6-m),.94,.67*(6-m),'508642' if m>3 else '718263',3)
   for t in range(115):
    x=-r.uniform(7,20);z=d+r.uniform(-24,10)
    q(x,-4.04,z,1.16,.12,1.06,'769549',5)
    if t%3==0:q(x,-3.86,z,.47,.34,.47,'fb9187')
  if j==7:
   for z in range(-20,16,7):
    q(-9.68,-3.90,d+z,8.37,.814,7.21,'ccc5bb')
    home(-10.53,d+z,5.91,4.12,-3.54)
   for x in (9.18,16.5):
    q(x,-3.94,d-7,3.2,.58,17,'9a6037')
    q(x,-3.51,d-7,2.93,.31,15,'dbc2a1')
  if j==8:
   q(0,-3.28,d-13,102,1.15,95,'e4f6ff',3)
   for a in (-1,1):
    for z in range(-28,12,4):
     tree(a*r.uniform(7,14),d+z,r.uniform(.78,1.45),pine,-2.7,True)
  if j==9:
   for z in [-19.3,-13,-6.7,-.4,6]:
    x=-11.24
    q(x,-4.13,d+z,9,1.3,6.38,'759c61',3)
    if z==-6.7:pagoda(x,d+z,5.94,-3.28)
    else:tree(x,d+z,1.73,oak,-3.43)
  if j==10:
   for z in range(-23,12,6):
    x=-10.4
    q(x,-4.26,d+z,9.66,2.58,6.26,'9d915d')
    home(x,d+z,6.21,4.21,-3.05,'bc4732','ead8ac')
    tree(-6.76,d+z-2,.64,oak,-3.)
 if j==11:
  for z in range(-66,13,13):
   x=-16.8
   high(x,d+z,11,6.64,'abc1cb')
   for l in range(4):
    b((x-5.5+l*2.78,6.62,d+z),(x-2.83+l*2.78,7.78,d+z),.32,'7591a0',11,11.68)
   for l in range(3):
    q(-10.7,1.9,d+z-3+l*3,1.22,3.8,2.51,'4c6d89',7)
    q(-10.,3.78,d+z-3+l*3,.14,.13,2.27,gold,6)
  for i in range(3):
   zz=d-36-i*9
   for k in range(11):q(-24,k*2.2,zz,2.4-k*.08,2.25,2.4-k*.08,'b24a39' if k%2 else 'c3c1b5')
 if j==13:
  # Arch and diagonal trusses of the Hexi stadium
  for x in (-21.,-29.):
   seg=[]
   for n in range(25):
    a=pi*n/24;z=d-35+26*cos(a);y=.05+14.82*sin(a)
    P=(x-y*.22,y,z);seg.append(P)
    if n>0:b(seg[-2],P,1.49,'d21d2a',0,1.68)
    if n%2==0 and y>4:b(P,(x,4.55,z),.145,'c7c3c5',2)
  for i in range(7):
   q(-27.+i*.7,1+i*.56,d-35,10,.55,43+i*1.355,'a8bbca',2)
  q(-24,4.93,d-35,15,.64,49,'d4d4d2',2)
  for i in range(15):
   z=d-12-i*3
   b((-21.32,.1,z),(-17.32,4.72,z-2.5),.26,'cfc6cc',2)
   b((-21.32,.1,z),(-17.32,4.72,z+2.5),.26,'cfc6cc',2)
  for z in range(-72,-6,7):tree(10,d+z,1.2,pink)
 if j==14:
  for t in range(17):
   x,z=-r.uniform(37,72),d-r.uniform(38,96)
   h=r.uniform(5,18)
   for m in range(6):
    q(x,h*m/6,z,13.2-m*1.85,h*.28,14-m*1.85,adjust(r.choice(oak),.75),3)
  for i in range(-70,3,9):
   home(-24,d+i,7.4,4.78,-.05,'974928','eac07d')
   tree(-12.8,d+i-4,1.13,oak,-.05)
   tree(-13.4,d+i,1.28,oak,-.05)
   tree(-4.3,d+i,.26,pink,-.05)
  for side in [-1,1]:
   for i in range(-54,7,6):
    x,z=side*r.uniform(7.00,9.02),d+i;h=r.uniform(4,6)
    q(x,h*.5,z,.53,h,.49,'835834',7)
    for a in range(7):
     ang=a*.91
     for u in range(4):
      q(x+u*cos(ang)*.86,h+.76-.19*abs(1-u)**2,z+u*sin(ang)*.86,1.15,.59,1.14,adjust(r.choice(oak),1.04),5)
 if j==15:
  # A folded elliptical light ring above Optics Valley
  for k in range(3):
   prev=None
   for a in np.linspace(0,2*pi,86):
    p=(-24+6*cos(a)*(1.-k*.5),6.3+3.8*sin(2*a)+k*1.75,d-29+14*cos(a))
    if prev:
     b(prev,p,1.56,'a39797',2,.55)
     b((prev[0]+.7,prev[1]+.25,prev[2]),(p[0]+.7,p[1]+.25,p[2]),.175,['65ddff','ff7f7e','ffd487'][k],6)
    prev=p
  q(-24,1.24,d-29,6,2.7,27,'6762a3',12)
  for z in range(-60,12,8):
   tree(9,d+z,1.19,pink)
   q(-4.38,2.95,d+z,.16,5.93,.16,'405568',2)
   q(-4.38,5.7,d+z,.26,.74,.26,'f9ca93',6)
   tree(-7.83,d+z,.72,pink)
 return s
