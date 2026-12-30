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
 for i,(a,b,c) in enumerate(((1,1,1),(1,1,2),(w,h,4),(w,h,3))):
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
from layout import sets,scene,path,card
def load(start,end):
 # Native negative only. There is deliberately no fallback for a missing frame.
 last=None
 q=[pngpool.submit(image,path(i)) for i in range(start,min(start+4,end))]
 for n in range(start,end):
  p=card(n);layer=None
  if p and p!=last:layer=image(p,4)
  last=p
  rgb=q.pop(0).result()
  if n+4<end:q.append(pngpool.submit(image,path(n+4)))
  yield n,2 if p else 0,layer,rgb
def threads(iterable):
 with cf.ThreadPoolExecutor(1) as pool:
  pending=pool.submit(next,iterable,None)
  while (data:=pending.result()) is not None:
   pending=pool.submit(next,iterable,None)
   yield data
def enc(fn,qp):
 return sp.Popen(('ffmpeg -y -nostdin -loglevel warning -vaapi_device /dev/dri/renderD128 -f rawvideo -pix_fmt p010le -s 3840x2160 -r 60 -i pipe:0 -an -filter_threads 1 -vf hwupload -c:v hevc_vaapi -async_depth 4 -profile:v main10 -level 5.1 -tier high -rc_mode CQP -qp %s -g 24 -bf 0 -aud 0 -color_primaries bt2020 -color_trc smpte2084 -colorspace bt2020nc -color_range tv -bsf:v hevc_metadata=chroma_sample_loc_type=1:tick_rate=60/1:num_ticks_poc_diff_one=1 -f hevc'%qp).split()+[str(fn)],stdin=sp.PIPE)
def render(k,qp=None,first=None,stop=None):
 start,end,i,base_qp=sets[k]
 if qp==None:qp=base_qp
 if first!=None:
  assert start<=first<stop<=end and first%24==stop%24==0
  start,end=first,stop
 dst=Path('work')/f'{start:04d}-{end:04d}-q{qp}.hevc'
 info=dst.with_suffix('.json')
 for n in range(start,end):
  assert path(n).is_file(),path(n)
  if card(n):assert card(n).is_file(),card(n)
 print('Start',k,start,end,qp,flush=True)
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
   nonlocal prev
   raw=buf.read()
   if prev:assert prev.result()==len(raw)
   prev=pool.submit(pipe.stdin.write,raw)
  for n,hud,overlay,rgb in threads(load(start,end)):
   if overlay is not None:tex[2].write(overlay)
   tex[3].write(rgb)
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
 print(k,qp,cnt,'frames, %.1f Mbps, %.2f fps, %.2fs'%(rate,cnt/(time.monotonic()-t0),time.monotonic()-t0),flush=True)
 info.write_text(json.dumps(dict(start=start,end=end,qp=qp,records=records)))
 # Split once at validated closed GOPs for editing and byte-level QC.
 with av.open(str(dst),'r','hevc') as stream:
  lengths=[];file=None
  for packet in stream.demux(video=0):
   if not packet.size:continue
   n=start+len(lengths)
   assert packet.is_keyframe==(n%24==0)
   if n%24==0:file=Path(f'work/{n:04d}.hevc').open('wb')
   file.write(bytes(packet));lengths.append(packet.size*8.e-6)
   if n%24==23:
    file.close()
    Path(f'work/{n-23:04d}.json').write_text(json.dumps(dict(scene=k,qp=qp,records=records[n-start-23:n-start+1],mbits=lengths[-24:])))
 assert len(lengths)==end-start
 size=min(60,len(lengths));peak=np.convolve(lengths,np.ones(size),mode='valid').max()*60./size
 print('Peak %.1f Mbps'%peak,'by 24 frames:',[round(np.sum(lengths[j:j+24])*2.5) for j in range(0,len(lengths),24)],flush=True)
if __name__=='__main__':
 gpu()
 for item in sys.argv[1:]:
  k,*args=item.split(',')
  render(k,*map(int,args))
