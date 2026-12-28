"""Decode every frame, compare HUD + vehicle to the renderer and output two contact sheets."""
from pathlib import Path
import av, csv, numpy as np, os, subprocess as sp
srcdir=Path(__file__).resolve().parent
where=Path(os.getenv('FOCUS_MONSOON_TMP','/tmp/pfocus/monsoon'))
target=[r.split('\t')[0] for r in (srcdir/'routes.tsv').read_text().splitlines()]
with (srcdir.parents[2]/'逐拍表.tsv').open(encoding='utf-8-sig') as f:
 rows=list(csv.reader(f,delimiter='\t'))[1:]
rows=[r for r in rows if 32.4<=float(r[1])<35.6]
assert target==[v[-1]for v in rows] and {int(v[5])for v in rows}=={80}
changes=[];errs=[]
def recorder(name,res,xy):
 cmd='ffmpeg -nostdin -v error -threads 1 -y -f rawvideo -s 640x360 -r 1 -pix_fmt rgb24 -i - -filter_threads 1 -vf'.split()+[f'scale={res}:-2:flags=lanczos,tile={xy}:padding=3']+'-frames:v 1 -q:v 2 -threads 1'.split()+[str(where/name)]
 return sp.Popen(cmd,stdin=sp.PIPE)
a1=recorder('review.jpg',640,'2x4');a2=recorder('edge.jpg',384,'3x8')
with av.open(str(where/'all.mp4')) as mov:
 v=mov.streams.video[0]
 assert not mov.streams.audio and v.time_base*60000==1
 assert (v.width,v.height,v.average_rate,v.frames,v.colorspace,v.pix_fmt,v.name)==(1920,1080,60,192,1,'yuv420p','h264')
 v.thread_count=1
 for i,fr in enumerate(mov.decode(video=0)):
  assert fr.pts*v.time_base*60==i
  p=fr.planes[0]
  a=np.frombuffer(p,dtype='u1',count=p.line_size*p.height).reshape(p.height,-1)[::14,:1920:14].astype('i2')
  assert 22<a.mean()<204 and a.std()>10
  if i>0:changes.append(abs(a-last).mean())
  last=a
  if i%24 in (0,12,23):
   j=i//24
   raw=fr.reformat(width=640,height=360,format='rgb24',src_colorspace='ITU709').to_ndarray().copy(order='C')
   a2.stdin.write(memoryview(raw))
   if i%24==12:
    a1.stdin.write(memoryview(raw))
    ref=sp.check_output('ffmpeg -nostdin -v error -threads 1 -i'.split()+[str(where/(target[j]+'.jpg'))]+'-filter_threads 1 -vf scale=640:360 -pix_fmt rgb24 -f rawvideo -'.split())
    errs.append(abs(raw.astype('i2')-np.frombuffer(ref,'u1').reshape(raw.shape)).mean())
 assert i==191 and len(errs)==8 and len(changes)==191
for p in [a1,a2]:p.stdin.close();assert p.wait()==0
print('192 frames, 60p 1080, BT.709, 60000 timescale, no audio. Minimum temporal luma change %.3f, max RGB MAE %.3f.'%(min(changes),max(errs)))
assert min(changes)>.3 and max(errs)<10
