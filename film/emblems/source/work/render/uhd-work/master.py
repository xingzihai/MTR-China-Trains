"""UHD finishing of the 170-cut. Run from the work directory with EGL and iHD."""
import os,time,json,subprocess as sp,concurrent.futures as cf
from pathlib import Path
import numpy as np
import moderngl as gl
import av
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
from layout import (scene,path,card,chapter,qps,gops,
                    model,recipe,stamps,clip,checkpoint,digest,write)
w,h=3840,2160
pngpool=cf.ThreadPoolExecutor(2)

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
  assert im.size==(w,h),p
  if c==4:assert "A" in im.getbands() or "transparency" in im.info,p
  return im.convert('RGB' if c==3 else 'RGBA').tobytes()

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
def render(start,end,qp):
 k,i=scene(start),chapter(start)
 assert 0<=start<end<=4656 and start%24==end%24==0
 assert all((scene(n),chapter(n))==(k,i) for n in range(start,end,24))
 source={n:stamps(n) for n in range(start,end,24)}
 dst=Path('work')/f'{start:04d}-{end:04d}-q{qp}.partial.hevc'
 print('Start',k,start,end,qp,flush=True)
 t0=time.monotonic()
 with enc(dst,qp) as pipe:
  records=encode(pipe,i,start,end)
 assert pipe.returncode==0
 finish(dst,start,end,k,qp,records,t0,source)

def encode(pipe,i,start,end):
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
 pipe.stdin.close()
 for pair in buffers:
  for b in pair:b.release()
 return records

def finish(dst,start,end,k,qp,records,t0,source):
 cnt=int(sp.check_output('ffprobe -loglevel error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0'.split()+[dst]))
 assert cnt==len(records)==end-start,(cnt,len(records),start,end)
 rate=dst.stat().st_size*8*60/cnt*1e-6
 print(k,qp,cnt,'frames, %.1f Mbps, %.2f fps, %.2fs'%(rate,cnt/(time.monotonic()-t0),time.monotonic()-t0),flush=True)
 # A JSON checkpoint is committed last, after verifying every keyframe and
 # counting all frames in the segment. A failed or partial job is safe to retry.
 lengths=[];chunks=[]
 with av.open(str(dst),'r','hevc') as stream:
  for packet in stream.demux(video=0):
   if not packet.size:continue
   n=start+len(lengths)
   assert packet.is_keyframe==(n%24==0),n
   if n%24==0:chunks.append(bytearray())
   chunks[-1].extend(bytes(packet))
   lengths.append(packet.size*8.e-6)
 assert len(lengths)==end-start and len(chunks)*24==len(lengths)
 for n,raw in zip(range(start,end,24),chunks):
  assert source[n]==stamps(n),f'Changed while rendering: {n}'
  a=n-start
  data=dict(recipe=recipe,model=model,scene=k,chapter=chapter(n),qp=qp,inputs=source[n],
            records=records[a:a+24],mbits=lengths[a:a+24],bytes=len(raw),sha256=digest(raw))
  write(clip(n),raw)
  write(clip(n).with_suffix('.json'),json.dumps(data).encode())
  checkpoint(n,verify=False)
 dst.unlink()
 size=min(60,len(lengths));peak=np.convolve(lengths,np.ones(size),mode='valid').max()*60./size
 print('Peak %.1f Mbps'%peak,'by 24 frames:',[round(np.sum(lengths[j:j+24])*2.5) for j in range(0,len(lengths),24)],flush=True)

def selected(selectors):
 result=set()
 for selector in selectors or ['all']:
  if selector=='all':result.update(gops)
  elif ':' in selector:
   first,end=map(int,selector.split(':'))
   if first%24 or end%24 or not 0<=first<end<=4656:raise SystemExit('Use 24-frame boundaries in [0,4656]')
   result.update(range(first,end,24))
  else:
   keys=['nx70','x70'] if selector=='containers' else [selector]
   part=[n for n in gops if scene(n) in keys]
   if not part:raise SystemExit('Unknown scene '+selector)
   result.update(part)
 return sorted(result)

def missing(n):
 # A png may be in progress when a concurrently running scene is scanned.
 from layout import inputs
 for p in inputs(n):
  try:
   with p.open('rb') as f:
    if f.seek(0,2)<32:return p
    f.seek(-12,2)
    if f.read()!=bytes.fromhex('0000000049454e44ae426082'):return p
  except FileNotFoundError:return p
 return None

def jobs(todo,qp):
 groups=[]
 for n in todo:
  q=qps[n//24] if qp is None else qp
  if (groups and n==groups[-1][1] and q==groups[-1][2] and n-groups[-1][0]<120
      and scene(n)==scene(n-24) and chapter(n)==chapter(n-24)):
   groups[-1][1]=n+24
  else:groups.append([n,n+24,q])
 return groups

def main():
 import argparse,fcntl
 parser=argparse.ArgumentParser(description='Combine only new UHD plates. Select by scene or first:end, stop exclusive.')
 parser.add_argument('targets',nargs='*',help='all, ready (skip missing plates), scene names or ranges')
 parser.add_argument('--plan',action='store_true',help='show batches and missing inputs without using the GPU')
 parser.add_argument('--status',action='store_true',help='only report how many GOPs are complete and ready')
 parser.add_argument('--force',action='store_true',help='rebuild even valid checkpoints')
 parser.add_argument('--limit',type=int,help='at most this many GOPs')
 parser.add_argument('--qp',type=int,help='manually set CQP for selected GOPs')
 a=parser.parse_args()
 if a.qp is not None and not 1<=a.qp<=51:parser.error('QP must be 1..51')
 if a.limit is not None and a.limit<1:parser.error('limit must be positive')
 scan=a.plan or a.status
 if not scan:
  Path('work').mkdir(exist_ok=True)
  lock=open('work/.encode.lock','a')
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 ready='ready' in a.targets
 targets=selected([t for t in a.targets if t!='ready'])
 todo=[];blocked=[];done=0
 for n in targets:
  if not a.force:
   try:m=checkpoint(n,verify=not scan and not ready)
   except (OSError,ValueError,KeyError,TypeError):pass
   else:
    if a.qp is None or a.qp==m['qp']:
     done+=1
     continue
  problem=missing(n)
  if problem:blocked.append((n,str(problem)))
  else:todo.append(n)
 print(f'{model}: {len(targets)} GOPs, {done} complete, {len(todo)} ready, {len(blocked)} waiting',flush=True)
 if blocked:print('First missing inputs:',blocked[:4],flush=True)
 if a.status:return
 if a.plan:
  for s,e,q in jobs([n for n in targets if a.force or n in todo or any(n==i for i,_ in blocked)],a.qp):
   print(f'{s:04d}:{e:04d} {scene(s):10s} chapter={chapter(s):02d} qp={q:2d} {path(s)} -> {path(e-1)}')
  return
 if blocked and not ready:raise SystemExit('Missing inputs. Use ready to encode available GOPs only.')
 if not todo:return
 gpu()
 for job in jobs(todo[:a.limit],a.qp):render(*job)
if __name__=='__main__':main()
