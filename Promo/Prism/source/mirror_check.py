"""Confirm shot order, colour, timestamps, reflection and every beat in MIRROR."""
import os,sys,json,csv,ast
from pathlib import Path
import av, numpy as np
from PIL import Image
src=Path(__file__).resolve().parent
out=Path(os.environ.get('PRISM_TMP','/tmp/prism'))/'mirror'
trees=ast.parse((src/'mirror.py').read_text(encoding='utf8'))
seq=next(s.value for s in trees.body if isinstance(s,ast.Assign) and getattr(s.targets[0],'id',None)=='fleet')
fleet={k.value:v.func.value.value.split() for k,v in zip(seq.keys,seq.values)}
times={'night':(1,35.6,38.8),'short':(2,13.6,15.6),'all':(1,53.2,54.8)}
with (src.parents[1]/'Shift/逐拍表.tsv').open(encoding='utf-8-sig') as f:
 rows=list(csv.reader(f,delimiter='\t'))[1:]
def check(ver):
 col,lo,hi=times[ver]
 data=sorted([r for r in rows if r[col] and lo<=float(r[col])<hi],key=lambda r:float(r[col]))
 names=[r[-1] for r in data]
 assert names==fleet[ver],(names,fleet[ver])
 assert [int(r[5]) for r in data]==([80,90,100,100,100,100,100,100] if ver=='night' else [170]*(len(names)-2)+[200,210])
 n=round((hi-lo)*60)
 samples=len(data)
 board=Image.new('RGB',(360*3,203*samples))
 E=[];moves=[];refmoves=[];prev=None
 with av.open(str(out/f'{ver}.mp4')) as video:
  st=video.streams.video[0];st.thread_count=2;st.thread_type='AUTO'
  assert len(video.streams)==1 and st.frames==n and st.average_rate==60
  assert (st.width,st.height,st.colorspace,st.format.name)==(1920,1080,1,'yuv420p')
  for i,fr in enumerate(video.decode(video=0)):
   assert fr.time_base*fr.pts*60==i
   y=np.frombuffer(fr.planes[0],np.uint8,count=fr.planes[0].line_size*1080).reshape(1080,-1)[::6,:1920:6].astype('i2')
   assert 9<y.mean()<231 and y.std()>10
   if prev is not None:
    d=np.abs(y-prev)
    moves.append(d.mean());refmoves.append(d[135:,:].mean())
   prev=y
   if i%24 not in (0,10,23):continue
   # Explicit BT.709 limited range decode. Some PyAV builds ignore the colorspace tag.
   def channel(plane):
    a=fr.planes[plane]
    return np.frombuffer(a,np.uint8,count=a.line_size*a.height).reshape(a.height,-1)[:,:a.width].astype('f')
   def chroma(plane):
    return (channel(plane)-128.).repeat(2,axis=0).repeat(2,axis=1)*(255./224.)
   L=(channel(0)-16.)*(255./219.)
   U,V=chroma(1),chroma(2)
   rgb=np.clip(np.stack([L+1.5748*V,L-.187324*U-.468124*V,L+1.8556*U],axis=2)+.5,0.,255.).astype('u1')
   im=Image.fromarray(rgb);colnum=(0,10,23).index(i%24)
   board.paste(im.resize((360,203),Image.Resampling.LANCZOS),(360*colnum,203*(i//24)))
   if i%24==10:
    original=Image.open(out/f'{ver}m{i:03d}.jpg')
    E.append(float(np.mean(np.abs(np.asarray(original,dtype='i2')[::6,::6]-rgb[::6,::6]))))
 assert i+1==n and len(E)==samples
 assert max(E)<6 and min(moves)>.12 and min(refmoves)>.12
 print(f'{ver:5} {n:3d} frames {samples} beats 1920x1080 60p BT.709, mean abs. RGB error max {max(E):.3f}/255, min interframe motion {min(moves):.3f}, reflection {min(refmoves):.3f}',flush=True)
 board.save(out/f'{ver}-approved.jpg',quality=93,subsampling=0)
for ver in (sys.argv[1:] or list(fleet)):check(ver)
