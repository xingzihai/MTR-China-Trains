"""Industry chapters, retaining unmodified GOPs to avoid re-rendering the other plates."""
from pathlib import Path
import os,sys,subprocess as sp,time
src=Path(__file__).resolve().parent
base=src.parent/'freight'
out=Path(os.getenv('FREIGHTPLUS_OUT','/tmp/patlas/freightplus'))
prev=Path(os.getenv('FREIGHT_OUT','/tmp/patlas/freight'))
os.environ['FREIGHT_OUT']=str(out)
out.mkdir(exist_ok=True,parents=True)
source=(base/'render.py').read_text().split('# Port lighting')[0]
source=source.replace("city={'sz11':0,'hz19':1,'dg2':2,'wzs1':3,'gz3':4,'cd18':5,'25b':6,'25g':7,'25k':8,'df4d':9,'hxd1d':10}", "city={'c70':0,'hxd3':1,'hxd3c':2,'hxd2':3,'hxd1':4,'gq70':5,'p70':6,'hxd1c':7}")
source=source.replace("'-filter_threads','1','-pix_fmt'","'-filter_threads','1','-vf','scale=1024:1228:flags=lanczos','-pix_fmt'").replace('1536,1024','1228,1024')
source=source.replace('1.015,1.09,1.033,1.097,1.014,1.0,1.14,1.103','1.10,1.03,1.14,1.044,1.15,1.17,1.056,1.119').replace('1.096,1.02,1.138,1.015,1.105,1.,1.025,1.019','1.015,1.20,1.021,1.20,1.035,1.02,1.198,1.03')
source=source.replace('u,(u-.5)*1.38*(-1 if i%2 else 1),ax=846,ay=480)', '''u,(-1 if i%2 else 1)*(u-.43)*(2.1 if i in (3,6) else .77),ax=(790,1280,363,1060,540,377,1310,511)[i],ay=(261,740,315,271,737,302,670,522)[i])''')
source=source.replace('# Mirror a hard cut', '''# Coal dust, foundry embers and glancing firelight.
  if i==7:
   glow2(159+145*u,538,697,436,'#FF5E17',.41)
   glow2(1580+115*u,734,790,455,'#FF7119',.19)
   rnd=random.Random(281)
   for a in range(128):
    x=(rnd.random()*2436+u*rnd.uniform(131,588))%2560-432
    y=rnd.uniform(165,993)-u*rnd.uniform(100,244)
    if x>545 and y<703 and a%5:continue
    stroke(x,y,x+rnd.uniform(3,15),y-rnd.uniform(1,5),'#FFA339',rnd.uniform(.5,1.9),rnd.uniform(.4,.89))
  if i in (0,4):
   glow2(93+150*u,459,611,355,'#FFAD45',.22)
  if i==1:glow2(1332-483*u,210,745,265,'#FFE396',.22)
  # Mirror a hard cut''')
source=source.replace("if i in (0,3,4,7):","if i in (0,3,7):")
source=source.replace("if i in (2,3,4,6):","if i in (2,4,6):")
env={'__file__':str(src/'build.py'),'__name__':'renderer'}
exec(compile(source,str(src/'build.py'),'exec'),env)
import av
pix=env['pix']
def mux():
 orig=av.open(str(prev/'all.mp4'))
 new=av.open(str(out/'replace.mp4'))
 v=orig.streams.video[0]
 nv=new.streams.video[0]
 print('source time bases',v.time_base,nv.time_base)
 assert v.time_base==nv.time_base
 target=av.open(str(out/'all.mp4'),'w')
 vo=target.add_stream(template=v)
 vo.time_base=v.time_base
 old=(p for p in orig.demux(v) if p.pts is not None)
 patch=(p for p in new.demux(nv) if p.pts is not None)
 mappings=[(0,48,1),(48,72,0),(72,96,1),(96,168,0),(168,288,1),(288,312,0),(312,360,1),(360,504,0)]
 r=0
 for a,b,change in mappings:
  for n in range(a,b):
   p=next(old)
   assert a*1000<=p.pts<b*1000 and (a!=n or p.is_keyframe),(a,b,n,p.pts,p.is_keyframe)
   if change:
    p=next(patch)
    p.pts+=(a-r)*1000;p.dts+=(a-r)*1000
   assert a*1000<=p.pts<b*1000 and (a!=n or p.is_keyframe),(a,b,n,p.pts,p.is_keyframe)
   assert p.dts==(n-2)*1000,(p.dts,n)
   p.stream=vo;target.mux(p)
  if change:r+=b-a
 target.close();new.close();orig.close()
 print('replaced',r,flush=True)
def render():
 test='test' in sys.argv
 start=time.time()
 flags='-an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000 -force_key_frames 0.8,1.2,3.2'.split()
 if not test:op=sp.Popen('ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i -'.split()+flags+[str(out/'replace.mp4')],stdin=sp.PIPE)
 for j,k in enumerate(env['trains']):
  if k not in env['city']:
   if not test:
    (out/('p%02d.jpg'%j)).write_bytes((prev/('p%02d.jpg'%j)).read_bytes())
    if j==9:
     with av.open(str(prev/'all.mp4')) as fp:
      vv=fp.streams.video[0];vv.thread_count=1
      fp.seek(216000,stream=vv)
      cnt=0
      for frame in fp.decode(video=0):
       if frame.pts<216000:continue
       if frame.pts>=264000:break
       arr=frame.reformat(format='bgra',src_colorspace='ITU709',dst_colorspace='ITU709').to_ndarray()
       op.stdin.write(memoryview(arr));cnt+=1
      assert cnt==48,cnt
   continue
  for f in ([12] if test else range(24)):
   n=2520+j*24+f
   env['portrait'](n,k,j,f)
   env['stamp']('all','freight',n,2520,2928,True)
   if f==12:
    env['save'](out/('p%02d.jpg'%j),824)
    print(k,n,round(time.time()-start,1),flush=True)
   if not test:op.stdin.write(memoryview(pix))
 if not test:
  op.stdin.close()
  assert op.wait()==0
  mux()
if __name__=='__main__':
 if 'mux' in sys.argv:mux()
 else:render()
