"""Permanent way and catenary. The 3D track pose follows the stock's rail-head height."""
from solid import *
import random
from math import *
# material 0 stone, 1 lit glass, 2 weathered metal, 3 embankment, 4 water, 5 leaves,
# 6 luminous, 7 terracotta tile, 8 blade light, 9 red granite, 10 grit, 11 road, 12 windows
def permanent(s,j,d):
 q=s.box;b=s.beam; z0=floor(d/4)*4
 beam='465468';plinth='788898';light='ffd79a';dark='252b36'
 # Slab and sleepers
 q(0,-.48,z0-48,6.58,1.00,142,'515d68',0)
 q(0,.035,z0-48,3.3,.11,142,'575d5c',10)
 for z in np.arange(z0-86,z0+13,.64):
  q(0,.092,z,2.22,.094,.218,'7a7163',2)
  for x in [-.745,.745]:
   q(x,.145,z,.28,.06,.155,dark,2)
   if z>z0-30:
    for xo in (-.101,.101):q(x+xo,.173,z,.046,.06,.053,'999696',2)
 for side in (-1,1):
  if j==5: # single guide rail and two tyres on concrete strips
   q(side*.75,.178,z0-48,.46,.127,142,'606264',11)
   q(side*.045,.18,z0-48,.048,.114,142,'a4abbb',2)
  else:
   x=side*.745
   q(x,.189,z0-48,.121,.08,142,'543f34',2)
   q(x,.229,z0-48,.076,.026,142,'c5d0dc',2)
   q(x-.025,.243,z0-48,.012,.005,142,'e3e8df',2)
  if j not in (12,):
   q(2.41*side,.075,z0-48,1.57,.11,142,'8a8986',0)
   q(1.72*side,.134,z0-48,.074,.012,142,'e7dfbc',0)
   for z in range(z0-84,z0+17,4):
    q(2.755*side,.134,z,.048,.018,1.35,'e5c371',0)
  if j in (3,5,6,7,8,9,10):
   q(3.18*side,.25,z0-48,.30,.44,142,'a1a6a7',0)
   q(3.18*side,.69,z0-48,.054,.07,142,beam,2)
   q(3.18*side,.84,z0-48,.077,.06,142,'a7b4ba',2)
   for z in range(z0-88,z0+15,3):
    q(side*3.18,.65,z,.06,.496,.084,beam,2)
    q(side*3.18,.825,z,.092,.045,.165,light,6)
   for z in range(z0-84,z0+21,14):
    q(0,-3.1,z,3.4,5.82,1.8,'64707d')
    q(0,-1.1,z,5.34,.65,2.43,'909aab')
 # overhead supply, where the actual vehicle has a raised bow
 if j in (0,1,3,4,5):
  q(-.034,5.426,z0-48,.027,.032,142,'392f2a',2)
  for z in range(z0-86,z0+10,18):
   q(-2.975,2.73,z,.155,5.52,.152,beam,2)
   q(-2.975,.38,z,.32,.62,.30,plinth,0)
   q(-1.51,5.6,z,3.53,.076,.092,beam,2)
   b((-2.975,4.27,z),(-1.015,5.63,z),.055,beam,2)
   q(0,5.58,z,.204,.22,.24,dark,2)
   q(-2.975,3.28,z,.17,.24,.17,'eee6db',0)
   b((-2.98,5.73,z),(0,6.055,z),.042,beam,2)
   b((0,6.055,z),(0,5.63,z+9),.023,dark,2)
   b((0,5.63,z+9),(0,6.055,z+18),.023,dark,2)
   for i in (2,6,12,16):q(0,5.573,z+i,.017,.36,.017,dark,2)
 if j==12:
  q(1.153,.34,z0-48,.18,.124,142,'c8bc98',2)
  for z in range(z0-88,z0+18,2):
   q(1.153,.17,z,.23,.30,.18,'595451',0)
def station(s,d):
 q=s.box;b=s.beam
 # Half-height screen doors on an island platform, Anxi-red colonnade and white slats.
 zz=d-31
 q(-9.65,.55,zz,16.0,1.46,146,'b3b6b3',0)
 q(-1.705,1.28,zz,.14,.047,146,'f9c344',6)
 q(-2.25,1.31,zz,.32,.051,146,'e0bb5a',0)
 q(-8.41,5.88,zz,28,.57,146,'666666',0)
 q(-19,3.21,zz,1.32,7.32,146,'574c45',0)
 q(6.43,2.77,zz,.56,6.55,146,'7a787a',0)
 for k in range(92):
  x=-18+k*.252
  q(x,5.448,zz,.197,.228,146,'ccc7bd',2)
 for x in (-15.66,-10.91,-9.95,-6.79,-3.84,-1.73,2.17,4.95):
  q(x,5.38,zz,.426,.213,146,'48434a',2)
  q(x,5.262,zz,.305,.034,146,'fff9e1',6)
 for j in range(-14,5):
  z=d+6.60*j+1.2
  q(-9,5.505,z,27,.22,.162,'c8c6bf',2)
  for x in (-14.15,-5.15):
   q(x,3.31,z,.89,4.49,.89,'a66559',9)
   q(x,1.42,z,.945,.29,.95,'514540',2)
   q(x,5.02,z,.947,.27,.945,'c2b3a8',2)
   q(x,5.195,z,1.12,.088,1.12,'c3c0b2',2)
   q(x+.46,3.11,z,.009,.265,.89,'bd2929',6)
   for l in range(5):q(x,1.61+l*.71,z,.904,.018,.904,'84574f',2)
  q(-2.835,4.64,z,.12,.49,4.355,'2d303d',0)
  q(-2.76,4.54,z,.02,.092,4.36,'e11c33',6)
  for a in (-1.53,1.53):q(-2.835,5.17,z+a,.073,.7,.072,'717877',2)
  for a in (-1.65,1.65):
   q(-1.854,1.568,z+a,.13,.545,3.29,'444956',2)
   q(-1.854,1.86,z+a,.145,.048,3.29,'d4c6ac',2)
   q(-1.854,2.91,z+a,.14,.093,3.29,'38404d',2)
   for z1 in (-1.63,0.):q(-1.854,2.382,z+a+z1,.123,1.149,.092,'424753',2)
   q(-1.816,2.45,z+a,.045,.035,3.20,'da4544',6)
