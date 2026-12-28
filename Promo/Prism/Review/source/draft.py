"""PRISM. Eight-bit blocks resolve into the same measured drafting grid.
A strip of architectural elevations runs beside each metro drawing."""
from prism import *
src=Path(__file__).resolve().parent
home=Path(os.environ.get('TRIAL_TMP','/tmp/prism-firstwatch'))
out=home/'draft';out.mkdir(parents=True,exist_ok=True)
if not (out/'draft.so').exists() or (src/'draft.cpp').stat().st_mtime>(out/'draft.so').stat().st_mtime:sp.check_call(['g++','-O3','-std=c++17','-shared','-fPIC','-fopenmp','-ffast-math','-I',str(src.parents[1]/'source'),str(src/'draft.cpp'),'-o',str(out/'draft.so')])
so=ct.CDLL(str(out/'draft.so'))
for proc in [so.digital,so.reveal]:
 proc.argtypes=[imptr,imptr,ct.c_float];proc.restype=None
def skyline(k,i):
 if k not in ('sh11','csm','cq1','fs2','km1','sx1','jh1'):return
 # Engraved linework is kept to the side margin.
 wide=k in ('fs2','km1','sx1','jh1')
 a=.74+.25*sin(pi*i/24)
 cv.save()
 cv.translate(-5+1.29*i,116)
 cv.scale(.90,.90)
 backdrop=gradient(0,0,409,0,[('#041023',.88),('#071523',.53),('#04101C',0)])
 cv.drawRect(sk.Rect.MakeXYWH(-50,35,507,611),backdrop)
 def l(x,y,u,v,t=3,c=ICE,o=.85):stroke(x,y,u,v,c,t,a*o)
 def chain(p,t=3,c=ICE,o=.9):
  for (x,y),(u,v) in zip(p,p[1:]):l(x,y,u,v,t,c,o)
 def circle(x,y,r,c=ICE,w=3):
  cv.drawCircle(x,y,r,sk.Paint(AntiAlias=True,Style=sk.Paint.kStroke_Style,Color=ccol(c,.88*a),StrokeWidth=w))
 def rect(x,y,w,h):
  chain([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)])
 def bell(x,y,u,v):
  l(x,y,u,v,5,PAPER);l(x+2,y+3,u+2,v+3,2,ICE)
 def tower(x,y,w,h):
  rect(x,y,w,h)
  for j in range(8,int(h),10):l(x+1,y+j,x+w-1,y+j,1.5,ICE,.61)
 def eave(x,y,w,h):
  def z(q,r):return x+w*q,y-h*r
  chain([z(-1,.34),z(-.84,.125),z(-.46,.55),z(-.29,.92),z(-.38,1.),z(0,1.),z(.38,1.),z(.29,.92),z(.46,.55),z(.84,.125),z(1,.34)],4,PAPER)
  chain([z(-1,.34),z(-.85,-.07),z(0,-.12),z(.85,-.07),z(1,.34)],3)
  for j in range(-6,7):l(*z(j/9,.12),*z(j/23,.81),1.8)
 def pav(x,y,w,h,n):
  for m in range(n):
   eave(x,y-h*m,w-m*w*.14,h*.59)
   for col in [-.69,-.59,-.26,.26,.59,.69]:
    dx=col*w*(1-.14*m);l(x+dx,y-h*m+7,x+dx,y-h*m+h*.78,3.4)
   l(x-w*.79,y-h*m+h*.78,x+w*.79,y-h*m+h*.78)
 def water():
  for j in range(6):
   for x in [8+19*(j%3),144+27*(j%2),274]:
    l(x,498+j*12,x+96,498+j*12,1.6,ICE,.75-j*.08)
 sun=APR
 circle(97,206,49,sun,4)
 for y in range(179,241,8):
  w=sqrt(49**2-(y-206)**2);l(97-w,y,97+w,y,2,sun,.85)
 if k=='sh11':
  tower(39,351,59,130);tower(264,324,37,157)
  chain([(228,481),(232,231),(278,202),(262,481)],4,PAPER)
  chain([(239,239),(268,220),(266,263),(238,265),(239,239)],2.5)
  x=160
  l(x,82,x,198,4,PAPER);l(x-5,154,x+5,154,4)
  for j in [-1,1]:
   l(x,151,x+j*13,366,3)
   bell(x+j*9,393,x+j*53,481)
  for y,r in [(191,11),(264,24),(386,39)]:
   box(x-r,y-r,r*2,r*2,'#123051',.68)
   circle(x,y,r);circle(x,y,r*.74,PAPER,2.6)
   l(x-r-8,y,x+r+8,y,3.4)
  water()
 elif k=='cq1':
  for j in range(7):tower(j*49,322+9*j,40,126-9*j)
  for x in [111,244]:
   bell(x,238,x,492);l(x+16,238,x+16,491)
   for j in range(1,8):
    l(x,238+j*7,x-j*19.6,400,1.9);l(x,238+j*7,x+j*19.6,400,1.9)
  l(-4,398,365,398,7,PAPER);l(-4,410,365,410,3)
  water()
 elif k=='sx1':
  for j in range(9):
   x=3+j*44;y=367+25*cos(j*3)
   rect(x,y,44,48);chain([(x-7,y),(x+22,y-19),(x+51,y)],4,PAPER)
  for x,y in [(61,355),(287,338)]:eave(x,y,55,40)
  for j in (0,13,32):
   pts=[(x,488-sqrt(max(0,(128+j)**2-(x-180)**2))*.49) for x in range(21,341,2)]
   chain(pts,3.6)
  l(22,485,66,485);l(294,485,335,485);water()
 elif k=='km1':
  pav(185,314,107,95,1)
  for x in [68,302]:pav(x,353,62,78,1)
  for x in [38,112,255,327]:bell(x,349,x,492)
  rect(136,326,95,40);l(18,489,345,489)
 elif k=='fs2':
  pav(184,366,173,107,1)
  for x in [78,133,192,241,300]:
   chain([(x-9,304),(x-14,293),(x,271),(x-5,290),(x+11,299)],3)
  l(34,453,331,453,5);l(27,465,346,465);l(19,478,352,478)
 elif k=='jh1':
  pav(175,344,161,90,3);rect(45,415,263,63);l(5,480,341,480,6);water()
 else:
  pav(178,370,157,113,2);rect(127,386,103,30)
  for j in range(3):l(53-j*14,462+12*j,310+j*14,462+12*j,4)
  for x,y,z in [(100,188,5),(206,247,9),(253,200,6),(61,283,9),(304,302,7)]:
   chain([(x-z,y),(x+z,y-z),(x,y+z),(x-z,y)],2,PAPER)
 l(13,496,342,496,3,ICE);l(327,96,327,486,1,ICE,.53)
 for j in range(100,485,16):l(327,j,335+9*int(j%64==4),j,1.6,ICE,.75)
 cv.restore()
def run(v,kind):
 arc=kind=='pixel'
 count=96 if arc or v=='short' else 192
 start=(384 if v=='short' else 696) if arc else (480 if v=='short' else 2328)
 path=home/'district'/(v+'.mp4') if arc else P/'segments'/('short-016.mp4' if v=='short' else 'all-093.mp4')
 a=sp.Popen('ffmpeg -v error -nostdin -threads 1 -i'.split()+[str(path)]+ '-map 0:v -filter_threads 1 -pix_fmt bgra -f rawvideo -'.split(),stdout=sp.PIPE)
 b=sp.Popen('ffmpeg -v error -nostdin -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 60 -i - -an -c:v libx264 -preset veryfast -crf 13 -threads 2 -filter_threads 1 -vf scale=out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -g 96 -video_track_timescale 60000'.split()+[str(out/f'{v}-{kind}.mp4')],stdin=sp.PIPE)
 for i in range(count):
  assert a.stdout.readinto(pix)==pix.nbytes
  n=start+i
  k=detail(v,n)[0]
  if arc:
   if v=='short' and i>=83:
    spare[:]=pix
    so.digital(pix,spare,smooth((i-83)/12))
   stamp(v,'arcade',n,start,start+count,True)
  else:
   if v=='short' and i<7:
    spare[:]=pix
    so.reveal(pix,spare,smooth((i+1)/7))
   skyline(k,i%24)
   j=i%48
   phase=smooth((j-11)/9)*(1-smooth((j-28)/9))
   if .06<phase<.96:
    x=phase*2640-340
    for t in range(4):
     z=x-110-23*t
     if -100<z<1990:
      stroke(z+58,155,z-42,774,ICE if t else '#FF8751',3 if t else 6,.65-t*.12)
      for h in range(200,757,37):stroke(z+(507-h)*.154,h,z+(507-h)*.154-11,h,ICE,2.3,.76-t*.13)
  if i%24==22 or (i in [2,5,12,87,89,92,95]):
   save(out/f'{v}-{kind}{i:03d}.jpg',640)
  b.stdin.write(memoryview(pix))
 b.stdin.close();assert a.wait()==b.wait()==0
 print(v,kind,count,flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:run(*arg.split('-'))
