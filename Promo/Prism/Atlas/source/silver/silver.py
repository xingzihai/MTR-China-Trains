"""Silver city prints, following the projection and time of the original River clip."""
from prism import *
work=Path(os.getenv('SILVER_TMP','/tmp/patlas/silver'));work.mkdir(parents=True,exist_ok=True)
src=Path(__file__).resolve().parent
full='all' in sys.argv
name='all' if full else 'short'
baseplate=P/'segments'/('all-000.mp4' if full else 'short-000.mp4')
order=list(range(9)) if full else [0,1,3,5,6,9,10,11]
so=work/(name+'-rail.so')
sp.check_call(['g++','-O3','-march=native','-std=c++17','-ffast-math','-shared','-fPIC','-I',str(src.parents[2]/'source'),str(src/'silver.cpp'),'-o',str(so)])
lib=ct.CDLL(str(so));lib.expose.argtypes=[imptr,imptr,imptr,ct.c_int,ct.c_int,ct.c_int];lib.expose.restype=None
def main(sample):
 pic=['byd','hkt','dlold','whsky','cc54','cdt','bj1','gzh']
 if full:pic='byd hkt hkt2 dlold ccold whsky cc54 cdsky dl202'.split()
 assert [row[0] for row in sheets['all' if full else 'short'][:len(order)]]==pic
 board=Image.new('RGB',(438*4,246*4))
 grabs=[11,21,31,40,51,59,68,73,85,92,106,121,139,148,168,181]
 if full:grabs=[11,21,31,40,51,59,68,79,88,95,102,114,132,148,177,203]
 cmd='ffmpeg -nostdin -v error -threads 1 -i'.split()+[str(baseplate)]+'-an -filter_threads 1 -pix_fmt bgra -f rawvideo -'.split()
 flags='-an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
 inp=sp.Popen(cmd,stdout=sp.PIPE)
 if not sample:
  enc=sp.Popen('ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i -'.split()+flags+[str(work/(name+'.mp4'))],stdin=sp.PIPE)
 gold={};started=time.monotonic()
 for q in range(len(order)*24):
  assert inp.stdout.readinto(pix)==pix.nbytes
  if q%24==0:
   m=order[q//24]
   # Texture atlas panels are sampled in the decoder; retain a margin for tracking.
   h=[818,783,771,778,790,796,782,790,799,790,802,785][m]
   # Non-square fields simulate the change from the wide lens to the tighter lens.
   v=f'crop=502:248:{5+512*(m%2)}:{4+256*(m//2)},scale=2304:{h}:flags=lanczos,pad=2304:820:0:0:color=black'
   sky=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(src/'dioramas.png'),'-filter_threads','1','-vf',v,'-frames:v','1','-pix_fmt','bgr24','-f','rawvideo','-']),dtype='u1')
   assert sky.size==2304*820*3
   stock=car(pic[q//24])
  if sample and q not in grabs:continue
  lib.expose(pix,sky,stock,q,24 if full else 0,order[q//24])
  logo(79,90,.93)
  txt('powered by xingzihai',1841,89,24,PAPER,.95,1,-.092,1,0,True)
  if q in grabs:
   save(work/f'{name}{q:03d}.jpg',960)
   n=grabs.index(q)
   board.paste(Image.fromarray(pix[:,:,2::-1]).resize((438,246),Image.Resampling.LANCZOS),(438*(n%4),246*(n//4)))
   print(q,round(time.monotonic()-started,3),flush=True)
  if not sample:
   enc.stdin.write(memoryview(pix))
   if q%24 in (0,11,23):gold[str(q+96)]=pix[::9,::9,2::-1].copy()
 assert inp.wait()==0
 board.save(work/(name+'.jpg'),quality=94,subsampling=0)
 if not sample:
  enc.stdin.close();assert enc.wait()==0
  np.savez(work/(name+'.npz'),**gold)
if __name__=='__main__':main('test'in sys.argv)
