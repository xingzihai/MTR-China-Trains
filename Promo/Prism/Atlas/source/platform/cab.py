"""Approaching eight stations from inside the passenger service cab."""
from hall import *
# Etched glass station walls made from selected surface textures.
mat=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(job/'stations.png')))
tone="CEB99A 86C7F4 97CAF2 FBC18B 8EEACD F29F7F 86E7B1 FFBC6A".split()
def fixture(j):
 idx=j+8
 plate=sk.Surface(770,707);c=plate.getCanvas()
 def tile(x,y,w,h,col,a=1):flat(c,x,y,w,h,col,a)
 tile(0,0,770,707,'0A1C2A')
 crop=[(695,12,274,77),(94,10,274,88),(810,553,230,30),(39,639,188,72),(109,1019,217,126),(109,665,146,83),(65,950,230,89),(845,966,190,74)][j]
 # indirect bounce, independent ironwork and signed service arch
 m=colour[idx];g=tone[j]
 c.drawImageRect(mat,sk.Rect.MakeXYWH(*crop),sk.Rect.MakeWH(770,707),sampler,pen('FFFFFF',.75))
 tile(5,4,763,701,'041628',.41)
 if j in (0,2,5,6):
  for x in range(0,780,[73,1,19,1,1,97,32,1][j]):
   tile(x,4,6,700,'00141A',.8);tile(x+6,4,2,700,g,.62)
 if j in (1,3,4,7):
  for y in range(0,700,65):
   tile(0,y,770,4,'152438',.89)
   tile(0,y+5,770,1,'D2F3FF',.45)
   for x in range(122*(y//65%2),770,244):tile(x,y+5,3,61,'05223B',.52)
 for x in [0,711]:
  tile(x,1,59,705,'0C1520')
  tile(x+2,1,7,705,g,.51);tile(x+32,1,10,705,'F5FFFF',.86)
  tile(x+43,1,12,705,g,.41)
 tile(0,97,770,25,'05132A')
 tile(0,100,770,4,'FFEBD9',.56)
 tile(0,660,770,47,'091525')
 tile(0,661,770,6,'C5EDFA',.89)
 tile(0,675,770,7,g,.58)
 tile(0,595,770,28,m,.95)
 tile(83,164,613,381,'061125',.59)
 tile(73,154,610,375,'3D464D')
 tile(76,160,605,362,'F0EDDC')
 tile(83,167,591,348,'152132')
 tile(83,167,591,100,m)
 textline(c,'S1' if j==0 else '1',164,247,88,'FFFFFF')
 textline(c,'地铁' if j!=0 else '磁浮',505,244,62,'FFFFFF')
 textline(c,stops[idx],379,412,132 if len(stops[idx])<4 else 127,'F9FFFF')
 textline(c,stext[idx],379,482,49,'DAE3F3')
 for n in range(50):tile(85,270+n,589,1,'99DAFF',.167*(1-n/50))
 return plate.makeImageSnapshot()
panels=[fixture(j)for j in range(8)]
clip=sk.Path();clip.moveTo(96,177)
for x,y in ((164,117),(655,109),(666,573),(112,697),(49,624)):clip.lineTo(x,y)
clip.close()
def action(q):
 assert decoder.stdout.readinto(pix)==pix.nbytes
 j=q//24;i=q%24
 sign=panels[j]
 c='#'+tone[j]
 v=i/17.
 air=1+.33*v+.15*v**5
 right=587-95*v-678*v**6
 if right>0:
  x=right-383*air; y=333-173*air
  cv.save()
  cv.clipPath(clip,True)
  cv.translate(x,y)
  cv.skew(0,.063)
  cv.drawImageRect(sign,sk.Rect.MakeXYWH(0,0,383*air,360*air),sampler,pen('FFFFFF',.93))
  cv.restore()
  glow2(right-28,357,93,365,c,.19)
  glow2(right-139,161,185,10,c,.19)
 # Interior light and exterior perimeter wash on the cab trim follow the sign.
 a=1-smooth((i-9)/11)
 glow2(148,610,495,230,c,.12*a)
 glow2(1754,337,226,453,c,(.034+.115*a))
 glow2(704,734,535,61,c,.087*a)
 box(409,799,194,64,'#071324',.93)
 box(410,858,189,4,c,.83)
 txt('迎面列车',507,845,36,PAPER,.98,0,0,.5,0,True)
if __name__=='__main__':
 decoder=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(P/'segments/all-069.mp4'),'-filter_threads','1','-pix_fmt','bgra','-f','rawvideo','-'],stdout=sp.PIPE)
 archive('windscreen',action,192)
 assert decoder.wait()==0
