"""Eight original nocturnal skylines. Projected behind the mesh, before rain,
wiper and foreground rail geometry. These are city motifs, not route maps."""
from prism import *
from PIL import ImageDraw, ImageFilter
where=Path(os.environ.get('RAIN_CITY_TMP','/tmp/prism-firstwatch/raincity'))
where.mkdir(exist_ok=True,parents=True)
target=['tj1','cc1','nj1','wh2','heb1','wl1','wu2','xm1']
def city(i):
 r=random.Random(84+i)
 c=308 if i not in (1,2,3,4) else 280
 hi=['#283962','#342e5b','#2a2f64','#22284b','#28214d','#242950','#292553','#153a66'][i]
 low=['#b5497a','#cf7d88','#9267ba','#ef7352','#537abc','#bb7388','#e35283','#d77689'][i]
 def rgb(c):return list(bytes.fromhex(c[1:]))
 t=np.linspace(.0,1.,690)[:,None]
 col=(np.array(rgb(hi))+(np.array(rgb(low))-rgb(hi))*t**1.6).astype('u1')
 im=Image.fromarray(np.repeat(col[:,None,:],2000,axis=1))
 d=ImageDraw.Draw(im)
 def b(x,y,w,h,k):d.rectangle((c+x,y,c+x+w,y+h),k)
 def line(points,k,w=2):d.line([(c+x,y)for x,y in points],fill=k,width=w)
 def poly(points,k):d.polygon([(c+x,y)for x,y in points],fill=k)
 def el(x,y,w,h,k):d.ellipse((c+x-w,y-h,c+x+w,y+h),fill=k)
 dark='#151d3a'; blue='#243255';glass='#275484';gold='#ffa246';white='#fff192';cyan='#47dfff';pink='#ff6498';cloud='#cfebff'
 # Cloud bands and mountains
 for q in range(310):
  x=r.uniform(-400,1800);y=r.uniform(0,470)
  b(x,y,2,1,'#929ecd')
 for layer in [0,1]:
  z=380 if i==5 else 492
  p=[(x,z+layer*62+41*sin(x*.015)+23*cos(x*.027)+r.uniform(-8,8))for x in range(-390,1900,8)]
  poly(p+[(1900,650),(-390,650)],['#645b91','#40436d'][layer])
  if i==5 and not layer:line(p,'#ffe9ed',6)
 def office(x,y,w,h,color,lit):
  b(x,y,w,h,color)
  b(x+w*.68,y,w*.32,h,dark)
  b(x,y,w,2,lit)
  for a in range(4,w-4,8):
   for z in range(7,h-5,11):
    if r.random()<.54:b(x+a,y+z,3,4,r.choice([lit,'#619bd1','#426390']))
 for j in range(41):
  x=-320+j*56+r.randrange(-12,12);h=r.randint(64,370 if x>367 else 182)
  if i==5:h//=2
  office(x,660-h,r.randrange(48,100),h,r.choice([dark,blue,'#253f65']),r.choice(['#e1957a','#65c8ee','#99bbed']))
 def roof(y,w,h,col):
  pts=[(-w,y-12),(-w*.9,y-4),(-w*.66,y-8),(-w*.32,y-h),(w*.32,y-h),(w*.66,y-8),(w*.9,y-4),(w,y-12)]
  poly(pts+[(w*.84,y+6),(-w*.84,y+6)],col)
  for j in range(-15,16):line([(j*w*.021,y-h),(j*w*.056,y+3)],gold,1)
  line(pts,white,3);b(-w*.82,y+4,w*1.64,4,gold)
 if i==0:
  # Tianjin Eye: crossed support piers and 48 luminous pods above the bridge.
  for a in range(48):
   t0=a*pi/24;xx=160*sin(t0);yy=366+160*cos(t0)
   line([(0,366),(xx,yy)],'#d786a1' if a%4 else '#ffd0b5',2)
  for j,radius in enumerate([143,154,160]):
   d.ellipse((c-radius,366-radius,c+radius,366+radius),outline=[gold,white,pink][j],width=4)
  for a in range(48):
   t0=a*pi/24;xx=168*sin(t0);yy=366+168*cos(t0)
   el(xx,yy,7,6,pink);b(xx-4,yy-2,8,5,white)
  for h in [-1,1]:
   line([(h*114,586),(0,366)],dark,15);line([(h*114,586),(0,366)],gold,8)
  el(0,366,18,18,pink);el(0,366,11,11,white)
  b(-c,576,850,14,dark);b(-c,576,850,4,gold);b(-c,588,850,3,white)
 elif i==1:
  # Changchun Geological Palace: side wings, raised central red roof, colonnade.
  for side in [-1,1]:
   x=-239 if side<0 else 97
   office(x,460,148,142,'#a34438',gold);b(x,456,148,6,white)
   for j in range(7):b(x+j*21+6,466,6,124,'#cc7746')
  b(-126,398,252,191,'#bd6539')
  for k in range(-5,6):
   b(k*22-7,416,14,164,'#632c38')
   b(k*22-9,427,3,154,white)
  for k in range(4):b(-115,418+k*29,230,4,gold)
  for k in range(5): b(-146-k*6,582+k*5,292+k*12,4,gold if k%2==0 else dark)
  roof(392,161,80,'#9a2a39')
  b(-61,308,122,7,white);b(-3,230,4,91,gold)
 elif i==2:
  # Zifeng Tower with its staggered multi-level crown.
  office(-90,280,175,357,'#305387',cyan)
  office(-42,230,121,404,glass,cloud)
  office(21,194,43,437,blue,cyan)
  for x in range(-86,80,16):b(x,288 if x<0 else 238,2,347 if x<0 else 392,'#438cca')
  for y in [290,374,465,521]:
   line([(-90,y),(19,y+25),(85,y+3)],dark,11)
   line([(-90,y-3),(19,y+22),(85,y)],cyan,3)
  b(42,131,5,69,cyan);el(44,131,4,4,pink)
  office(-205,414,103,216,blue,pink)
 else:
  from raincity_detail import landmark
  landmark(locals())
 # Rippling wet reflection, integrated bloom from the new windows.
 a=np.array(im).astype('float32')
 for y in range(603,690):
  a[y]=np.roll(a[602-(y-603)*2],r.randint(-19,19),axis=0)*.54
 b0=Image.fromarray(np.uint8(np.maximum(0,a-126)*1.9))
 a+=np.array(b0.filter(ImageFilter.GaussianBlur(5)))*.53
 a+=np.array(b0.filter(ImageFilter.GaussianBlur(17)))*.57
 a[:,:,0]*=1.20
 return np.asarray(Image.fromarray(np.uint8(np.clip(a,0,255))).resize((2000,628),Image.Resampling.BICUBIC))
def run():
 t=time.time()
 sky2=travel.sky.copy()
 travel.sky=sky2
 check='test' in sys.argv
 if not check:
  cmd='ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  p=sp.Popen(cmd+[str(where/'raincity.mp4')],stdin=sp.PIPE)
 for i,k in enumerate(target):
  key,d,_,_=detail('all',1944+i*24+12)
  assert key==k
  a=city(i)
  j=int((d+1633)*2.15+36)-40
  sky2[102:730,j:j+2000]=a
  for f in ([12] if check else range(24)):
   q=i*24+f
   local_scene('all','storm',1944+q,q,192)
   stamp('all','storm',1944+q,1944,2136,True)
   if f==12:
    save(where/(k+'.jpg'),896)
    print(i,k,round(time.time()-t,2),flush=True)
   if not check:p.stdin.write(memoryview(pix))
 if not check:p.stdin.close();assert p.wait()==0
if __name__=='__main__':run()
