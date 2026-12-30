"""UHD finishing of the 170-cut. Run from the work directory with EGL and iHD."""
import os,time,sys,csv,json,subprocess as sp,concurrent.futures as cf
from pathlib import Path
import numpy as np
import moderngl as gl
import av
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
root=Path(os.environ['MTR_ROOT'])
edit=root/'MTR-China-Trains/film/edit'
film=root/'Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4'
rows=list(csv.DictReader((edit/'170.tsv').open(),delimiter='\t'))
starts=[int(line[6:]) for line in (edit/'170.ffmetadata').read_text().splitlines() if line.startswith('START=')]+[4656]
w,h=3840,2160
pngpool=cf.ThreadPoolExecutor(2)
out=Path('bands')
out.mkdir(exist_ok=True)
def gpu():
 global ctx,cs,tex
 ctx=gl.create_standalone_context(require=430,backend='egl')
 print(ctx.info['GL_RENDERER'],os.sched_getaffinity(0),flush=True)
 assert 'Intel' in ctx.info['GL_RENDERER']
 cs=ctx.compute_shader(Path('fusion.glsl').read_text())
 tex=[]
 for i,(a,b,c) in enumerate(((1920,1080,1),(960,540,2),(w,h,4),(w,h,3))):
  t=ctx.texture((a,b),c,alignment=1)
  t.repeat_x=t.repeat_y=False;t.use(i);tex.append(t)
def image(p,c=3):
 if c==3:
  reader=av.CodecContext.create('png','r')
  reader.thread_count=1
  frame=reader.decode(av.Packet(p.read_bytes()))[0]
  if (frame.width,frame.height,frame.format.name,frame.planes[0].line_size)==(w,h,'rgb24',3*w):
   return frame.planes[0]
 with Image.open(p) as im:
  assert im.size==(w,h)
  return im.convert('RGB' if c==3 else 'RGBA').tobytes()
def location(r):
 key=r['key']
 for version in 'coast race local bridge silver rain freight street dash blue ink silverplus cross seasons'.split():
  path=Path(version)/'frames'
  if key in set(os.getenv('UPSCALE','').split(',')):return None
  if version=='race':
   if r['plate']=='race170' and path.is_dir():return path
  elif (path/key).is_dir():
   return path/key
 return None
def readmain(start,end):
 with av.open(str(film)) as con:
  st=con.streams.video[0]
  st.thread_count=2
  con.seek(round(start/(60*st.time_base)),stream=st)
  cur=start
  for f in con.decode(st):
   n=round(f.pts*f.time_base*60)
   if n<start:continue
   assert n==cur and f.format.name=='yuv420p',(cur,n,f.format)
   yield f
   cur+=1
   if cur==end:break
  assert cur==end,(cur,end)
def load(start,end):
 last=-1
 frames=readmain(start,end)
 for n in range(start,end):
  fr=next(frames)
  beat=min(170,(n-96)//24+1) if 96<=n<4224 else 0
  card=None
  if beat!=last:
   r=rows[beat-1] if beat else None
   directory=location(r) if beat else None
   if directory is not None and not (directory/('%03d.png'%(23+int(r['plate_in'] or 0)))).is_file(): raise RuntimeError(f"Incomplete {r['key']}")
   hud=2 if beat and (directory or r['clean']=='1') else (1 if beat else 0)
   if beat:card=image('cards/%s%03d.png'%('words/full' if hud==2 else 'mini',beat),4)
   if beat:print('Shot',beat,r['key'],directory or 'upscaled',flush=True)
   if hud==2 and not directory:
    if not os.getenv('PLATE_OK'): raise RuntimeError(f"Missing native plate {beat} "+r['key'])
    fhd=av.open('plates/'+r['plate']+'.mp4');fhd.streams.video[0].thread_count=1
    dec=fhd.decode(video=0)
    for _ in range(int(r['plate_in'] or 0)):next(dec)
   last=beat
  if directory:
   idx=(n-96)%24+int(r['plate_in'] or 0)
   if n==start or idx%24==0:
    count=min(24-idx%24,end-n)
    queue=[pngpool.submit(image,directory/f'{i:03d}.png') for i in range(idx,idx+min(4,count))]
    lastidx=idx+count
   rgb=queue.pop(0).result()
   if idx+4<lastidx:queue.append(pngpool.submit(image,directory/f'{idx+4:03d}.png'))
   y=uv=None
  else:
   if hud==2:fr=next(dec)
   def plane(i):
    p=fr.planes[i]
    return np.frombuffer(p,np.uint8).reshape(p.height,-1)[:,:p.width]
   y=plane(0).tobytes()
   uv=np.stack([plane(1),plane(2)],axis=2).tobytes()
   rgb=None
  yield n,hud,card,y,uv,rgb
def threads(iterable):
 with cf.ThreadPoolExecutor(1) as pool:
  pending=pool.submit(next,iterable,None)
  while (data:=pending.result()) is not None:
   pending=pool.submit(next,iterable,None)
   yield data
def enc(fn,qp):
 return sp.Popen(('ffmpeg -y -nostdin -loglevel warning -vaapi_device /dev/dri/renderD128 -f rawvideo -pix_fmt p010le -s 3840x2160 -r 60 -i pipe:0 -an -filter_threads 1 -vf hwupload -c:v hevc_vaapi -async_depth 4 -profile:v main10 -level 5.1 -tier high -rc_mode CQP -qp %s -g 24 -bf 0 -aud 0 -color_primaries bt2020 -color_trc smpte2084 -colorspace bt2020nc -color_range tv -bsf:v hevc_metadata=chroma_sample_loc_type=1:tick_rate=60/1:num_ticks_poc_diff_one=1 -f hevc'%qp).split()+[str(fn)],stdin=sp.PIPE)
def render(i,qp=18,trial=None):
 start,end=starts[i:i+2]
 base=out/('%02d'%i)
 if trial:start,end=trial;base=Path('trial%d'%start)
 dst=base.with_suffix('.hevc')
 info=base.with_suffix('.json')
 if not trial and info.exists() and dst.exists():
  if not os.getenv('REMAKE') and json.loads(info.read_text())['qp']==qp:return
  alt=Path('previous')
  alt.mkdir(exist_ok=True)
  info.replace(alt/info.name)
  dst.replace(alt/dst.name)
 pipe=enc(dst,qp)
 records=[]
 size=120*135
 buffers=[(ctx.buffer(reserve=w*h*3),ctx.buffer(reserve=size*16)) for _ in range(2)]
 t0=time.monotonic()
 with cf.ThreadPoolExecutor(1) as pool:
  prev=None
  def fetch(n):
   buf,bins=buffers[n%2]
   a=np.frombuffer(bins.read(),dtype=np.float32).reshape(-1,4)
   vals=[float(a[:,0].min()),float(a[:,1].max()),float(a[:,2].mean(dtype='d')/512.),float(a[:,3].mean(dtype='d')/512.)]
   records.append([n]+vals)
   if trial and n in (start,start+12,end-1):print(n,vals)
   nonlocal prev
   raw=buf.read()
   if prev:assert prev.result()==len(raw)
   prev=pool.submit(pipe.stdin.write,raw)
  for n,hud,card,y,uv,rgb in threads(load(start,end)):
   if card is not None:tex[2].write(card)
   if rgb is not None:tex[3].write(rgb)
   else:tex[0].write(y);tex[1].write(uv)
   cs['nativeFrame']=int(rgb is not None)
   cs['hud']=hud
   cs['credit']=min(1.,max(0.,(n-4484.)/8.))
   cs['boost']=580. if i in (0,6,9,10,11,19,20,21) else (290. if i in (15,18) else 445.)
   for j,b in enumerate(buffers[n%2]):b.bind_to_storage_buffer(j)
   cs.run(120,135,1)
   ctx.memory_barrier()
   if n>start:fetch(n-1)
   if (n+1-start)%72==0:print('band',i,'at',n+1,'/',end,'%.2f fps'%((n+1-start)/(time.monotonic()-t0)),flush=True)
  fetch(end-1)
  assert prev.result()==w*h*3
 pipe.stdin.close();assert pipe.wait()==0
 for pair in buffers:
  for b in pair:b.release()
 cnt=int(sp.check_output('ffprobe -loglevel error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0'.split()+[dst]))
 assert cnt==len(records)==end-start,(cnt,len(records),start,end)
 rate=dst.stat().st_size*8*60/cnt*1e-6
 print(base,qp,cnt,'frames, %.1f Mbps, %.2f fps, %.2fs'%(rate,cnt/(time.monotonic()-t0),time.monotonic()-t0),flush=True)
 info.write_text(json.dumps(dict(start=start,end=end,qp=qp,records=records)))
if __name__=='__main__':
 gpu()
 for k in sys.argv[1:]:
  a=list(map(int,k.split(',')))
  if len(a)==3:render(next(j for j in range(22) if starts[j]<=a[0]<starts[j+1]),a[2],a[:2])
  else:render(*a)
