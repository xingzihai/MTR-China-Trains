"""Per-shot voxel sets for the twin viaduct. All objects are instanced boxes in metres.
Local +Z faces the rig at the midpoint. Positions remain fixed for the whole shot.
"""
import numpy as np, random
from pathlib import Path
from math import *
from functools import lru_cache
p=Path(__file__).resolve().parent
def rgb(col):
 if not isinstance(col,str):return col
 return tuple(v/255 for v in bytes.fromhex(col.lstrip('#')))
def fade(col,k):return tuple(v*k for v in rgb(col))
def build(key):
 r=random.Random(413+sum(map(ord,key)))
 boxes=[]
 def b(x,y,z,w,h,d,c,lit=0):boxes.append((x,y,z,w,h,d,*rgb(c),lit))
 pick=r.choice
 wide=key in ('cr400bfc','cr400bf','cr400afz','cr400afa','cr400bfa','cr400bfb','cr400afb')
 snow=key in ('crh5a','cr400bfc')
 hot=key in ('cr300bf','crh2g','cr400afz','crh380b')
 karst=key in ('cr300af','crh2a','crh380d')
 city=key in ('crh2e','crh2eng','crh380a','crh3c','cr400bf','cr400af')
 night=city and key not in ('crh380a','crh3c')
 zen,hz=('1b1f47','b56786') if night else (('574663','ffbd7a') if hot else ('254976','ffbb99') if snow else ('244471','ffbe94') if karst else ('224a84','ed9b72'))
 if key in ('crh5a','crh380b','cr400afb'):zen,hz='304785','f19686'
 if key in ('crh3c','cr400afa','crh2a','cr400bfb'):zen,hz='255898','e8d6b4'
 if key=='cr400af':zen,hz='172245','5b5991'
 # Long, square-cut cirrus banks with sunlit undersides.
 for i in range(19):
  x=r.uniform(-210,210);z=r.randint(-310,-264);y=r.uniform(14,87)
  a=pick(['fad4ab','ec9385'] if not night else ['643660','894763'])
  for j in range(5):
   b(x+4*j,y+.69*j,z+1.83*j,r.randint(14,49),.97,3,fade(a,.98-.057*j),.84)
 def tree(x,y,z,s,kind='pine',c=None):
  # The topmost tiers overhang the shaded layer below them.
  b(x,y+2.38*s,z,.59*s,4.76*s,.59*s,'483134')
  if kind=='pine':
   for i in range(4):
    w=(4.6-1.18*i)*s
    b(x,y+(2.6+i*1.74)*s,z,w,1.84*s,w,fade(c or '193a48',.82+.12*i))
    if snow:b(x,y+(3.45+i*1.74)*s,z,w*.88,.53*s,w*.88,'e3eefb')
   b(x,y+8.72*s,z,s*.61,.91*s,.61*s,'f4f8ff' if snow else '3e6954')
  else:
   h=c or pick(['467559','6d894b','575e43','5e7546','a99156'])
   b(x,y+3.2*s,z,4*s,2.1*s,3.6*s,fade(h,.72))
   for j in range(3):
    b(x+(j-1)*1.4*s,y+(4.47-.55*abs(j-1))*s,z+(.46-j%2)*s,2.35*s,2.5*s,2.1*s,fade(h,1-j*.07))
 def block(x,z,y,w,d,col):
  b(x,(y-14)/2,z,w,y+14,d,fade(col,.73));b(x,y-.09,z,w+.03,.49,d+.03,col)
 if city:
  # The waterfront faces the line at an angle. The city fits its own skyline module.
  import skyline
  def yaw(x,y,z,w,h,d,c,lit=0):
   a=.09 if key!='cr400bf' else -.04
   b(x,y,z+a*x,w,h,d,c,lit)
  skyline.build(b,key,r)
  for i in range(-45,46):
   h=r.randint(8,44)
   x=5.1*i;zz=r.randint(-282,-269)
   b(x,h/2-12,zz,5,h,9,pick(['204563','445077','2e3957']))
   for j in range(int(h/3)):
    if r.random()<.4:b(x,3*j-10,zz+4.53,3.31,.43,.12,'f2bc8c',1)
  # Quay, alternating masonry buttresses, lamp standards, recessed strip lights.
  b(0,-10,-154,422,6.3,26,'343344')
  b(0,-6.77,-154,422,.44,27,'8c8d97')
  b(0,-7.36,-140.93,422,.17,.23,'ffb065',1)
  for i in range(-35,36):
   x=i*6
   b(x,-9.39,-140.9,1.16,5.7,1.23,'646882')
   b(x,-6.63,-140.8,1.52,.44,1.5,'d9c496')
   tree(x,-6.61,-149,r.uniform(.76,1.35),'elm','294450' if night else None)
   if not i%2:
    b(x,-3.5,-142,.16,6.4,.18,'263249')
    b(x,-.4,-142,.91,.93,.87,'ffe2a1',1)
    b(x,-.91,-142,.38,.22,.2,'ff9960',1)
 if hot or karst or snow:
  # Ridges have separated stepped strata and cast faces. Two continuous ranges.
  for row,z in enumerate([-273,-166]):
   colors=(['806581','c47750'] if hot else ['7b86a5','405076'] if snow else ['587294','3b6067'])
   peaks=[(x+r.randint(-18,18),r.uniform(9,62 if not row else 42),r.randint(10,21) if karst else r.randint(18,47)) for x in range(-192,211,49)]
   for i in range(-46,47):
    x=i*4.51
    h=max(hi*exp(-((x-x0)/rad)**2) for x0,hi,rad in peaks)
    if hot:h*=.7
    if key=='crh5a':h*=.55
    if key=='cr400bfc':h*=.63
    y=round(h+r.uniform(-3,3))-6;zz=z+r.randrange(-5,4)*2.8
    col=fade(colors[row],r.uniform(.84,1.17))
    b(x,(y-15)/2,zz,4.57,y+15,35,col)
    if hot:
     for j in range(3):
      xx=x+(j-1)*1.5; hh=max(2,y+11-r.randrange(9)); front=zz+17+r.uniform(0,4)
      b(xx,hh/2-13,front,1.52,hh,8,fade(pick(['994f40','cb7649','d5935d','a44838']),r.uniform(.77,1.1)))
      for a in range(2,round(hh),3):
       b(xx,a-13,front+4.03,1.49,r.uniform(.32,.81),.16,pick(['dfaa6d','984734','ce8253']))
      b(xx,hh-12.96,front,1.57,.43,8.28,'d7a069')
    else:
     b(x,y+.09,zz,4.63,1.11,35.2,'dfecff' if snow else '587c4a')
     if row:
      for j in range(3):
       yy=y-r.uniform(1.4,7.3)
       b(x+1.4*(j-1),yy,zz+17.8,1.57,2.6,1.81,fade(col,.61+.12*j))
      if karst and r.random()<.69:tree(x,y,zz+14,.63,'elm')
  # Secondary gravel shelves and rockfall, shrubs, pine glades.
  for row,zz in enumerate([-110,-78,-51]):
   n=int((abs(zz)*.99+31)/3)
   for i in range(-n,n):
    x=i*3.15; z=zz+r.randrange(-4,5)
    y=round(sin(i*.2+row*4)*2.42+1.14*sin(i*.59)+r.random()*1.84)-3-3*row
    if key=='cr400bfc' and row==0:y=round(9+5*sin(i*.3)+4*cos(i*.1))
    y=max(-11.7,y)
    block(x,z,y,3.18,20,pick(['cdddef','e0e5f6']) if snow else pick(['bc7e53','aa673a','ca8b55']) if hot else pick(['759050','60804a','52753c']))
    if not hot:
     tree(x,y,z+r.uniform(-6,8),r.uniform(.71,1.45) if key=='crh5a' else r.uniform(.51,.91),'pine' if snow else 'elm')
    elif r.random()<.29:tree(x,y,z,.39,'elm','bc924d')
    for j in range(2):
     b(x+1.5*j,y-.85,z+10.1,1.43,1.13,1.6,pick(['6f7587','939192','68565c']))
 if key=='cr400bfc':
  # Crenellated line through snowy mountains. Four watchtowers with stepped roofs.
  for i in range(-85,86):
   x=1.5*i; z=-89+6*sin(i*.16); y=round(11.5+5*sin(i*.143)+4*cos(i*.048))
   b(x,y-9,z,1.53,18,6.4,'867268')
   for t in range(14):
    b(x,y-.67-t*.83,z+3.16,1.47,.75,.14+.14*r.random(),fade('937c68',.78+.35*r.random()))
   b(x,y-1,z+3.36,1.52,.41,.31,'594a4a')
   b(x,y+.02,z,1.57,.51,6.71,'e4e7e8')
   b(x,y+.6,z+2.93,.94,1.23,.71,'b9a998')
   b(x,y+1.26,z+2.93,.96,.22,.76,'ecf3f9')
   if i in (-40,-27,-11,11,34,50):
    b(x,y-4,z,9.7,20,9.5,'897b74')
    for j in (-1,0,1):b(x+2.47*j,y+3,z+4.81,1.36,2.5,.56,'252236')
    b(x,y+6.29,z,10.46,.94,10.1,'e7e6dc')
    for j in range(4):
     b(x,y+6.89+.66*j,z,10-1.79*j,.72,9-j*1.9,'40465b')
     b(x,y+7.28+.66*j,z,10-1.8*j,.19,9-j*1.9,'dbe6f4')
 if key in ('crh2a','cr300af','crh380d'):
  for i in range(-16,17):
   x=i*7; y=1+r.randint(0,3);z=-95+r.randrange(-8,9)
   y-=3.4 if key=='cr300af' else 2.1
   h=r.randint(2,3)*3
   b(x,(y-14)*.5,z,7.1,14+y,8.3,'716355')
   b(x,y-2.97,z,7.21,.52,7.36,'907965')
   b(x,y+h*.5-3,z,6.6,h,6.7,pick(['e7d6c0','d5d3ca','aa917b']) if key=='cr300af' else '905644')
   for j in range(4 if key=='cr300af' else 6):b(x,y+h-3+.61*j,z,7.65-j*1.36,.69,7.67-j*1.31,'333740')
   for j in range(h//3):
    b(x,y-2.44+j*3,z+3.47,7.16,.23,.84,'6f4832')
    for dx in (-2,0,2):
     b(x+dx,y-.92+j*3,z+3.36,1.5,1.64,.25,'483429')
     b(x+dx,y-.92+j*3,z+3.49,1.16,1.36,.14,pick(['424759','ffbf63','ffc55e']),.91)
     b(x+dx,y-.92+j*3,z+3.61,.13,1.45,.15,'472937')
     b(x+dx,y-.72+j*3,z+3.61,1.29,.13,.15,'472937')
    for dx in (-3.15,3.15):b(x+dx,y-1.5+j*3,z+3.44,.31,3,.44,'633128')
 if key in ('crh380cl','cr400bfb','cr400afa','cr400bfa','cr400afb'):
  # River-crossing bridge: concrete pylons, fan cables, cross beam and navigation lights.
  z=-93 if key!='cr400bfa' else -83
  for x in (-54,48):
   for side in (-4.2,4.2):
    b(x,-2,z+side,2,51,2.54,'b7afa3')
    b(x,22.55,z+side,.88,.8,.83,'ff5635',1)
    for i in range(1,7):
     for sign in (-1,1):
      for j in range(1,31):
       b(x+sign*7*i*j/30,(-3+(17+i*1.11)*(1-j/30)),z+side,.28+i*.23,.71,.17,'c9b7a5')
   b(x,16.16,z,1.7,1.55,8.93,'bdac9c')
  b(0,-3.84,z,315,2.11,11,'686c80');b(0,-3.12,z+5.56,315,.21,.27,'ffd58c',1)
  for x in range(-168,172,12):
   b(x,-9.16,z,2.39,9.7,7.3,'585e74')
   b(x,-1.14,z+4,.23,4.5,.21,'3b4564')
   b(x,1.04,z+3.96,.8,.63,.62,'fff2c1',1)
  for i in range(-35,36):
   x=i*5;h=r.randint(9,43);zz=r.randint(-242,-191)
   b(x,h/2-12,zz,6,h,11,pick(['404961','897f82','4d5b75']))
   for j in range(int(h/3)):
    b(x,3*j-10,zz+5.58,4.8,.67,.19,pick(['f6ac53','425677','536299']),1)
  if key=='cr400afa' or key=='cr400bfb':
   # Stepped cargo barges in the overhead insert
   for x,z in [(-31,-53),(36,-67),(-11,-71)]:
    b(x,-11.53,z,17,1.5,4.4,'383142')
    b(x,-10.4,z,17.4,.66,4.68,'c06335')
    b(x-6,-9.16,z,3.66,2.2,4.31,'e2c9a9')
    b(x-6,-8.2,z,3.81,.63,4.43,'343d51')
    for j in range(5):b(x+2.27*j-2,-9.38,z,2.11,1.65,3.71,pick(['24445d','cf6544','ffa849']))
 return np.array(boxes,'f4'),rgb(zen),rgb(hz)
