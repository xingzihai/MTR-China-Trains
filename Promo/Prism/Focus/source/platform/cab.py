"""One train per cut. The approaching train and tachometer are from cabsee.py.
Every name board, rail, vent, pedestal and return is projected in three dimensions.
Reuses no city painting or image-based interior material."""
from hall import *
tone="CEB99A 86C7F4 97CAF2 FBC18B 8EEACD F29F7F 86E7B1 FFBC6A".split()
def sign(j):
 idx=j+8
 plate=sk.Surface(610,375);c=plate.getCanvas()
 m=colour[idx]
 flat(c,0,0,610,375,'3D464D')
 flat(c,3,6,605,362,'F0EDDC')
 flat(c,10,13,591,348,'152132')
 flat(c,10,13,591,100,m)
 textline(c,'S1' if j==0 else '1',91,93,88,'FFFFFF')
 textline(c,'地铁' if j!=0 else '磁浮',432,90,62,'FFFFFF')
 textline(c,stops[idx],306,258,132 if len(stops[idx])<4 else 127,'F9FFFF')
 textline(c,stext[idx],306,328,49,'DAE3F3')
 for n in range(50):flat(c,12,116+n,589,1,'99DAFF',.167*(1-n/50))
 for x in [7,602]:
  for y in [8,365]:c.drawCircle(x,y,3,pen('111627'))
 return plate.makeImageSnapshot()
panels=[sign(j) for j in range(8)]
clip=sk.Path();clip.moveTo(99,171)
for x,y in ((170,111),(655,94),(666,631),(112,697),(49,624)):clip.lineTo(x,y)
clip.close()
def tint(col,scale):
 return ''.join('%02x'%min(255,max(0,int(v*scale))) for v in bytes.fromhex(col))
def fixture(j):
 # Cross-sections in local millimetres. +Z toward the camera. Indirect fill
 # shadows under lips and pilasters use the veneer colour at each station.
 m=colour[j+8];g=tone[j];r=random.Random(5400+j)
 cladding='75584A 396583 635D4B 792B25 27596B 755336 699989 956E4D'.split()[j]
 data=[]
 def post(x,y,z,w,h,d,c):
  X=x+w;Y=y+h;Z=z+d
  def face(points,k):data.append((points,pen(tint(c,k))))
  # The train views left returns and the nearest horizontal facet.
  face(((x,y,z),(x,y,Z),(x,Y,Z),(x,Y,z)),.54)
  if y>353:face(((x,y,z),(x,y,Z),(X,y,Z),(X,y,z)),1.28)
  elif Y<353:face(((x,Y,z),(x,Y,Z),(X,Y,Z),(X,Y,z)),.39)
  face(((x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)),1.)
 post(0,-500,-104,770,1710,85,'101E2E')
 if j in (0,2,5,6):
  stride=[75,0,35,0,0,94,38,0][j]
  for n,x in enumerate(range(697,43,-stride)):
   w=stride-5;z=4+[28,12,3,10,22,28][n%6]
   post(x-stride,-510,-22,w,1760,z,tint(cladding,.83+.32*r.random()))
   post(x-stride,-520,z-22,5,1760,6,tint(g,.64))
  for y in [-126,-80,54,619,734,787]:
   post(32,y,12,688,22,24,'29354A')
   post(32,y,36,688,4,5,g)
 else:
  for n,y in enumerate(range(-220,1030,94)):
   for x in range(523,26,-242):
    c=tint(cladding,.75+.49*r.random())
    post(x,y,-22,237,88,27,c)
    post(x,y,5,237,4,4,tint(g,.88))
    if j==1:
     post(x,y+12+6*(n%3),5,237,8,12,g)
   if j==7:post(29,y+26,16,665,8,16,'2D2E3D')
  if j==3:
   for x in range(677,40,-85):post(x,-420,20,8,1490,12,'A67142')
   for y in range(-165,940,86):post(30,y,16,656,8,13,'DBA356')
  if j==4:
   for x in range(710,12,-135):post(x,-260,8,14,1550,19,'142233')
 # Bearing straps / recessed borosilicate diffusers / steel face sheets.
 for x in [689,0]:
  post(x,-400,12,72,1510,39,'141F2C')
  post(x+9,-400,51,51,1510,14,'576A77')
  post(x+22,-400,65,17,1510,6,'B5C4C8')
  post(x+24,-215,71,12,1090,3,'E9F6F9')
  post(x+4,-390,51,8,1510,8,g)
  for y in (-79,88,575,778):
   post(x-4,y,71,74,13,3,'1B2531')
   post(x-4,y+13,71,74,6,3,g)
 for y,h,c in ((98,39,'162737'),(102,4,g),(545,39,'111E2B'),(560,3,g),(592,30,m),(629,10,'87979E'),(683,21,'0A1426'),(712,9,g)):
  post(65,y,25,621,h,30,c)
 post(77,185,14,607,358,56,'071221')
 post(73,154,60,610,375,27,'3D465F')
 return data
walls=[fixture(j)for j in range(8)]
def action(q):
 assert decoder.stdout.readinto(pix)==pix.nbytes
 j=q//24;i=q%24
 c='#'+tone[j]
 v=i/17.
 air=1+.33*v+.15*v**5
 right=587-95*v-678*v**6
 if right>0:
  # The same perspective transform drives relief geometry and the sign face.
  fac=383*air/770
  cx=right-184*air;cy=363.
  a=(.000143+.000041*v)
  b=-.000268
  def project(x,y,z):
   u=x-385;v=y-353
   scale=fac/(1+a*u+b*z)
   return cx+(u+.25*z)*scale,cy+(v+.063*u+.047*z)*scale
  cv.save();cv.clipPath(clip,True)
  for verts,p in walls[j]:
   path=sk.Path()
   (x0,y0),(x1,y1),(x2,y2),(x3,y3)=[project(*vtx) for vtx in verts]
   path.moveTo(x0,y0);path.lineTo(x1,y1);path.lineTo(x2,y2);path.lineTo(x3,y3)
   path.close()
   cv.drawPath(path,p)
  z=87.;den=1-312*a+b*z
  cv.concat(sk.Matrix.MakeAll(fac+a*cx,0,cx*den+fac*(-312+.25*z),.063*fac+a*cy,fac,cy*den+fac*(-199-.063*312+.047*z),a,0,den))
  cv.drawImage(panels[j],0.,0.,sampler,pen('FFFFFF',.99))
  cv.restore()
  glow2(right-28,357,93,365,c,.19)
  glow2(right-139,161,185,10,c,.19)
 a=1-smooth((i-9)/11)
 glow2(148,610,495,230,c,.12*a)
 glow2(1754,337,226,453,c,(.034+.115*a))
 glow2(704,734,535,61,c,.087*a)
 box(409,799,194,64,'#071324',.93)
 box(410,858,189,4,c,.83)
 txt('迎面列车',507,845,36,PAPER,.98,0,0,.5,0,True)
if __name__=='__main__':
 decoder=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(P/'segments/all-069.mp4'),'-filter_threads','1','-pix_fmt','bgra','-f','rawvideo','-'],stdout=sp.PIPE)
 if 'peek' in sys.argv:
  for n in range(192):
   if n%24==10:
    action(n);save(dst/f'cab{n}.jpg',800)
   else:assert decoder.stdout.readinto(pix)==pix.nbytes
 else:archive('windscreen',action,192)
 assert decoder.wait()==0
