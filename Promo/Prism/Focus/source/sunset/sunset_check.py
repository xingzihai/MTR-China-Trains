"""Check every frame of the new renders against their expected time and three samples per consist."""
import sys,os,csv
from pathlib import Path
import numpy as np, av
from PIL import Image
base=Path(__file__).resolve().parents[3]
dest=Path(os.getenv('FOCUS_SUNSET_TMP','/tmp/pfocus/sunset'))
with (base/'逐拍表.tsv').open(encoding='utf-8-sig') as f:
 rows=list(csv.reader(f,delimiter='\t'))[1:]
def check(ver):
 expected=['df11','df11g','crh6a','crh1a'] if ver=='all' else ['ss8','df11','ss9g','crh6a','crh1a']
 start,idx=(53.2,1) if ver=='all' else (13.6,2)
 seq=sorted([r for r in rows if r[idx] and round(start*60)<=round(float(r[idx])*60)<round(start*60)+24*len(expected)],key=lambda r:float(r[idx]))
 assert [r[-1] for r in seq]==expected
 ref=np.load(dest/(ver+'.npz')); prev=None; moves=[]; water=[]; errors=[]
 n=len(seq)*24
 with av.open(str(dest/(ver+'.mp4'))) as f:
  s=f.streams.video[0];s.thread_count=1
  assert (s.frames,s.width,s.height,s.average_rate,s.colorspace,s.time_base*60000,s.codec_context.format.name,len(f.streams))==(n,1920,1080,60,1,1,'yuv420p',1)
  board=Image.new('RGB',(1440,len(seq)*270))
  for i,fr in enumerate(f.decode(video=0)):
   assert fr.pts*fr.time_base*60==i
   p=fr.planes[0]
   y=np.frombuffer(p,np.uint8,count=p.line_size*1080).reshape(1080,-1)[::9,:1920:9].astype('i2')
   assert 12<y.mean()<238 and y.std()>8
   if prev is not None:
    d=np.abs(y-prev);moves.append(d.mean());water.append(d[85:104,52:151].mean())
   prev=y
   if i%24 not in (0,11,23):continue
   rgb=fr.to_ndarray(format='rgb24',src_colorspace='ITU709')
   errors.append(np.abs(rgb[::9,::9].astype('i2')-ref[str(i)]).mean())
   c=(0,11,23).index(i%24)
   board.paste(Image.fromarray(rgb).resize((480,270),Image.Resampling.LANCZOS),(480*c,270*(i//24)))
  print(ver,expected,n,max(errors),min(moves),min(water),flush=True)
  assert i+1==n and len(errors)==len(seq)*3 and max(errors)<6 and min(moves)>.15 and min(water)>.15
  board.save(dest/(ver+'-approved.jpg'),quality=95,subsampling=0)
for v in (sys.argv[1:] or ['all','short']):check(v)
