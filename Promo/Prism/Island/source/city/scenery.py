"""Art-directed voxel scenery. All assets are built with custom solids and lit panels."""
from shore import *
from math import *
def bank(s,left,right,z=0,park=False):
 r=s.rng
 s.box((left+right)*.5,0,z+.6,right-left,.56,1.2,0x242F46,4)
 s.box((left+right)*.5,.52,z+.6,right-left,.096,1.24,0x886F5C)
 s.rect(left,.44,right,.47,z-.02,0xE4964A,7)
 for k in range(left,right,2):
  s.box(k,.55,z+.1,.061,.79,.061,0x8B7D7C)
  s.box(k,.32,z-.03,.58,.04,.056,0x967D6B)
  if k%6==0:
   s.box(k,.6,z+.34,.09,2.28,.08,0x31202B)
   s.box(k,2.84,z+.34,.59,.06,.11,0x736558)
   for sig in (-1,1):s.box(k+.25*sig,2.77,z+.34,.15,.19,.16,0xFFD598,7)
  if park and r.random()<.84:tree(s,k,.61,z+.9,r.uniform(.44,1.21))
 for y in (.89,1.3):s.box((left+right)*.5,y,z+.1,right-left,.041,.052,0x73645E)
def tree(s,x,y,z,k=1.):
 r=s.rng
 s.box(x,y,z,k*.35,k*2.8,k*.37,0x4A322B,4)
 tint=r.choice([0x0D4943,0x173A3D,0x1C4C44,0x09514D,0x34553D,0x234A57])
 for j in range(3):
  p=j*.79;w=k*(3.6-.75*j)
  s.box(x,y+(1.52+p)*k,z,w,k*.91,w*.81,color(tint,0x42643A,p*.32),5)
 for n in range(7):
  xx=x+k*r.uniform(-1.26,1.2);zz=z+k*r.uniform(-1.47,1.41)
  s.box(xx,y+k*r.uniform(1.56,3.39),zz,k*.99,k*.84,k*1.05,color(tint,0x486349,r.uniform(0,.55)),5)
def forest(s,high,bias):
 r=s.rng
 for j in range(3):
  s.layer(685,320-j*67,4-j*3)
  for a in range(-240,261,3):
   h=high*(.57+.17*sin(a*.049+j*2.11)+.11*sin(.15*a-.31*j)+.046*sin(.39*a)+.043*r.random())*(1.-.31*j)+bias
   z=-4.+3*sin(a*.076)+r.uniform(-2.4,2.4)
   s.box(a,0,z,3.29,h,10,[0x293664,0x223A57,0x1F444E][j],5)
   if j==2 and r.random()<.79:tree(s,a,h,z-1,r.uniform(.43,.8))
def clouds(s,early):
 r=s.rng
 s.layer(965,396,0)
 for j in range(16):
  x=r.uniform(-207,200);y=r.randint(37,99)
  for k in range(7):
   c=color(0xB86F78 if early else 0x5C4166,0x4E1D4D if early else 0x131B3E,k*.129)
   s.box(x+k*1.6,y+k*1.06,k*.93,r.uniform(31,64)*(1-k*.108),1.37,6,c,7)
def tamsui(s):
 r=s.rng
 forest(s,44,.24)
 # Scarlet walls, the stone arcade and red tile veranda recalling Tamsui's riverside fort.
 s.layer(256,86,14)
 s.box(0,.03,1,56,1.3,13,0x34484A,4)
 s.box(0,1.3,1,57,.18,13,0x807162)
 for x in range(-28,29,2):
  if -7<x<7:continue
  tree(s,x,1.45,r.uniform(-6.11,-2.91),r.uniform(.83,2.52))
 s.box(-.45,1.48,-.84,15,1.15,8,0xA87250,4)
 s.box(-.45,2.62,-.84,15.37,.22,8.13,0xFFE2AB)
 s.box(-.8,2.84,-.86,13.61,8.74,7.1,0x9D3934,4)
 for i in (0,1):
  y=2.87+4.2*i
  s.box(-.8,y,-.78,14,.33,7.65,0x5D312F,4)
  s.box(-.8,y+.21,-.78,14.28,.11,7.95,0xF8BA7C)
  for j in range(5):
   x=-6.14+2.67*j
   s.box(x,y+.68,-4.45,1.16,2.44,.3,0x351F2B)
   s.box(x,y+.8,-4.635,.84,2.07,.18,r.choice([0xDFC083,0xA56349,0xF69F47,0x3A3041]),7)
   for dy in (1.34,1.96,2.45):s.box(x,y+dy,-4.739,.9,.071,.076,0x674844)
   s.box(x,y+.79,-4.749,.076,2.14,.076,0x532D30)
   for side in (-1,1):
    s.box(x+side*1.189,y+.36,-5.46,.38,3.75,.52,0xB04432,4)
    for n in range(5):
     s.box(x+side*(1.01-.194*n),y+2.95+sqrt(n)*.33,-5.47,.22,1.22-.31*sqrt(n),.51,0xA0342D,4)
     s.box(x+side*(1.01-.194*n),y+2.91+sqrt(n)*.33,-5.5,.23,.088,.57,0xDE8A55)
   if i:
    for k in range(-3,4):s.box(x+k*.266,y+.35,-5.67,.078,.78,.059,0x592325)
    s.box(x,y+1.13,-5.67,2.3,.072,.068,0x4D2820)
 for j in range(5):
  s.box(-.8,11.26+.38*j,-1.41,14.86-j*1.13,.43,9.49-j*1.27,0x693634,4)
  s.box(-.8,11.35+.38*j,-1.41,14.88-j*1.13,.053,9.51-j*1.27,0xE36F43)
 for x in (-6.24,-2.08,2.23):
  s.box(x,11.78,-1.5,.92,2.4,.96,0xAC4536,4)
  s.box(x,14.09,-1.5,1.07,.22,1.1,0x6F3638)
 # Rectangular keeps and alternating merlons.
 s.box(7.19,1.7,.73,5.8,12.58,8.44,0x8C302B,4)
 s.box(7.19,13.79,.73,6.11,.42,8.66,0xBE5139)
 for j in range(6):s.box(4.68+j,14.16,-3.23,.52,.64,.61,0xA92F2B)
 for x in (5.67,7.19,8.71):
  for y in (4.15,8.24,11.51):
   s.box(x,y,-3.56,.67,1.62,.24,0x40181C)
   s.box(x,y+.13,-3.712,.37,1.31,.08,0xD28B54,7)
 for x in range(-7,9):
  for j in range(4):s.box(x,2.76-j*.38,-5.99-j*.248,.994,.38,.53,0xA27D62,4)
 for j in range(17):
  x=r.uniform(-9,9)
  if abs(x)>3.5:tree(s,x,1.27,-6.42,r.uniform(.48,.92))
 s.layer(444,53,-5)
 bank(s,-35,35,0,False)
def formosa(s):
 # Inlaid rear wall and a celadon arcade beyond the concourse.
 s.layer(700,83,1)
 s.box(0,.01,0,150,37,1,0x141731)
 for i in range(-40,41):
  x=i*1.74
  s.box(x,0.,-.6,1.71,27,.54,0x282839,5)
  for n in range(9):
   s.box(x,n*2.2+.1,-.95,1.69,2.16,.14,0x443449 if (i+n)%3==1 else 0x342D48,5)
   if n==1 or n==4:s.box(x,n*2.2+.22,-1.05,1.63,.19,.34,0xC09849,7)
 # Mosaic canopy in a tilted ring grid carried on two red pillars.
 s.layer(267,72,6)
 r=s.rng
 colors=[0x006D92,0x1B8CE4,0x69E6E0,0xD4642A,0xEF5931,0xDFA830,0xFFE590,0xDF4840,0xD33562,0xEF834C,0xDDB64B,0x403C98,0x2A327F,0x008CD4]
 w=.389
 for j in range(-26,27):
  z=j*w
  for i in range(-31,32):
   x=i*w;u=x/12.43;v=z/10.48
   d=hypot(u,v)
   if d>1.002:continue
   angle=atan2(v,u)
   y=9.12+4.11*d*d-1.36*cos(2.4*angle)*d*(1-d)+.11*sin(7*angle+d*6)-z*.16
   n=(3.2+angle*2.13+d*5+.79*sin(d*11-angle*3)+.22*sin(x*8))%len(colors)
   c=color(colors[int(n)],colors[(int(n)+1)%len(colors)],n%1)
   if r.random()>.919:c=0xFFF0C1
   if d>.968:c=0xDDA35A
   s.box(x,y,z,.374,.55,.375,c,7)
 # Iridescent arc arrises visible edge-on along the canopy.
 for j in range(-38,39):
  x=j*.31
  u=x/11.97
  z=-9.93*sqrt(1-u*u)
  for dy,c in ((0,0x6C342B),(.17,0xCF7C60),(.39,0xF1B565)):
   s.box(x,13.1+dy-.16*z,z,.35,.16,.4,c,7)
 for x in (-4.71,4.71):
  s.box(x,0,0,1.46,9.56,1.55,0xC12923)
  for j in range(-4,5):s.box(x+j*.165,.08,-.787,.157,9.46,.147,0xF13F24 if j%2 else 0xB8121F,7)
  for k in range(9):
   s.box(x,6.81+k*.38,-.04,1.6+.44*k,.48,1.83+.56*k,0xB7201A if k%3 else 0xEE5027)
   s.box(x,.01+k*.073,-.03,2.94-.15*k,.091,2.77-.13*k,0x7C392E)
 for j in range(12):
  x=-24+4*j
  for k in range(4):
   s.box(x,0.,4.2,2.74-k*.38,.69+k*.28,.57,0x32344D,5)
  s.box(x,1.41,4.11,.26,12.11,.46,0x7C6353)
  for h in (1.79,3.04,5.05):s.box(x,h,3.92,1.03,.16,.65,0xF8C267,7)
 # Ribbed light bars on either side of the illuminated disk.
 for k in range(15):
  x=14.23+3.26*k
  s.box(x,16.7,0,2.5,.23,29,0x283243)
  s.box(x,16.51,0,.13,.21,27,0xFFDF9A,7)
  s.box(x,16.49,-12.48,2.93,.16,.24,0xBB513E,7)
  if k%5==0:
   s.box(x,0,-8.2,.69,16.97,.64,0x59344C,4)
   s.box(x,1.02,-8.57,.14,14.6,.12,0xED5947,7)
 s.layer(642,37,-7);bank(s,-22,32)
def linkou(s):
 # Hillside apartment blocks, station concourse and covered elevated skywalk.
 r=s.rng; forest(s,56,.82)
 s.layer(437,128,-12)
 for i in range(-17,21):
  x=i*7.02;h=r.randrange(12,33)
  z=r.randrange(3,12)
  tint=r.choice([0x38567A,0x534D60,0xD9BA99,0x957764])
  s.box(x,0,z,6.54,h,7.41,0x243551,r.choice([1,2]))
  for j in range(1,h,2):
   s.box(x,j+.48,z-3.81,6.58,.16,.46,tint)
   if r.random()>.72:s.box(x-2.03,j+.14,z-4.06,1.57,.1,.11,0xFFD3A0,7)
  for x1 in (-2.71,2.71):s.box(x+x1,0,z-3.82,.22,h,.51,tint)
  s.box(x,h,z,4.97,1.2,5.75,0x45374B,5)
  s.box(x,h+1.2,z,.14,1.26,.14,0xBCC5D6)
  s.box(x,h+2.46,z,.18,.16,.18,0xFF313A,7)
 s.layer(385,67,-11)
 for j in range(-20,24):
  x=j*2.65
  s.box(x,3.94,-.4,2.65,.43,3.74,0x2A4E77)
  s.box(x,4.39,-.41,2.63,2.03,3.58,0x1A405C,2)
  s.box(x,6.48,-.42,2.65,.19,3.78,0x3D647C)
  s.box(x,4.31,-2.35,2.65,.15,.15,0x43B7DE,7)
  s.box(x,6.64,-2.25,2.66,.08,.13,0xAFCBDF,7)
  s.rod((x-1.3,4.42,-2.46),(x+1.31,6.43,-2.46),.174,0x829CA9)
  s.rod((x+1.31,4.42,-2.46),(x-1.3,6.43,-2.46),.174,0x829CA9)
  if j%4==2:
   s.box(x,0,-1,.89,4.02,2.56,0x5B6C7C)
   for k in range(4):s.box(x,3.08+k*.22,-1,1.2+k*.52,.27,2.57,0x566C7A)
 s.layer(410,48,5);bank(s,-34,40,0,True)
def build_city(idx,anchor):
 s=Stage(71+idx,anchor)
 if idx not in (0,2,4):skyline(s,idx)
 if idx!=2:clouds(s,idx==0)
 if idx==0:tamsui(s)
 elif idx==2:formosa(s)
 elif idx==4:linkou(s)
 else:
  from civic import civic
  civic(s,{1:'tp381',3:'tcgreen',5:'tyexp'}[idx])
  s.layer(610,69,-8,.78 if idx in (3,5) else 1.);bank(s,-55,88,0,idx!=1)
  if idx==1:rainbow(s)
 top=[0x582A58,0x111B3F,0x091938,0x172C58,0x0A1A36,0x11182F][idx]
 horizon=[0xFF9963,0x9B507D,0x5A3042,0x986E98,0x356199,0x6A58A2][idx]
 return s.finish(),rgb(top),rgb(horizon)

def rainbow(s):
 # Songshan's steel rib over a sinuous timber promenade, above a cobalt quay.
 s.layer(236,56,-4)
 b=s.box
 for i in range(-78,79):
  x=i*.15; u=x/6.68; z=sin(pi*u)*.79
  y=1.09+.22*cos(1.7*u)
  b(x,y,z,.164,.24,1.22,0x693C36,4)
  b(x,y+.16,z-.628,.164,.065,.112,0xFFD394,7)
  b(x,y-.12,z,.162,.22,1.09,0xCE2637)
  b(x,y-.068,z-.58,.164,.064,.099,0xAA3993 if i%6 else 0xFFDFC6,7)
  if i%4==0:b(x,y+.169,z-.55,.061,.51,.07,0xFD8686)
  b(x,y+.62,z-.57,.159,.056,.09,0xF8B464,7)
  if i%12==0 and abs(i)>46:b(x,0,z,.43,y,1.76,0x5B5577,4)
  if abs(u)>1:continue
  arch=.74+5.16*sqrt(1-u*u)
  b(x,arch,0,.217,.436,.38,0xDA263B)
  b(x,arch+.22,-.2,.183,.089,.058,0xFF8B5A,7)
  b(x,arch+.054,-.21,.171,.166,.058,0xFF3349,7)
  b(x,arch,-.22,.171,.038,.06,0x861D30)
  if i%5==0 and arch>y+.36:
   s.rod((x,y+.21,z-.4),(x,arch,0),.041,0xDDE8FC,7)
   s.rod((x-.67,y+.21,z-.44),(x,arch,0),.042,0xE480A2,7)
 for sign in (-1,1):
  b(sign*6.47,0,0,.97,1.85,2.17,0x76504D,4)
  b(sign*6.47,1.81,0,1.04,.14,2.29,0xB68072)
