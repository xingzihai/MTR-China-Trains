"""Check the encoded architecture sequence against the eight or nine source cues."""
import os,sys
from pathlib import Path
import av,numpy as np,csv
from PIL import Image
d=Path(__file__).resolve().parent
work=Path(os.getenv('SILVER_TMP','/tmp/prism-firstwatch/silver'))
rows=list(csv.reader((d.parents[1]/'逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
for name in sys.argv[1:] or ['silver','long']:
 full=name=='long'
 n=216 if full else 192
 keys='byd hkt hkt2 dlold ccold whsky cc54 cdsky dl202'.split() if full else 'byd hkt dlold whsky cc54 cdt bj1 gzh'.split()
 col=1 if full else 2
 assert keys==[r[-1] for r in sorted([r for r in rows if r[col]],key=lambda x:float(x[col]))[:len(keys)]]
 sheet=Image.new('RGB',(3*400,len(keys)*225))
 with np.load(work/f'{name}-final.npz') as ref,av.open(str(work/f'{name}-final.mp4')) as f:
  v=f.streams.video[0];v.thread_count=1
  assert v.width==1920 and v.height==1080 and v.frames==n and v.average_rate==60 and v.colorspace==1 and v.time_base*60000==1 and not f.streams.audio
  diff=[];errors=[]
  for i,fr in enumerate(f.decode(video=0)):
   assert fr.pts*fr.time_base*60==i
   a=fr.planes[0]
   y=np.frombuffer(a,np.uint8,count=a.height*a.line_size).reshape(a.height,-1)[::14,:1920:14].astype('i2')
   if i:diff.append(abs(y-last).mean())
   last=y
   if i%24 not in (0,11,23):continue
   z=ref[str(i+96)].astype('f4')
   wy=np.dot(z,np.array([.2126,.7152,.0722]))*(219/255)+16
   l=np.frombuffer(a,np.uint8,count=a.height*a.line_size).reshape(a.height,-1)[::9,:1920:9]
   errors.append(abs(wy-l).mean())
   thumb=Image.fromarray(fr.reformat(400,225,format='rgb24').to_ndarray())
   sheet.paste(thumb,(400*[0,11,23].index(i%24),225*(i//24)))
  assert len(errors)==len(keys)*3 and i==n-1
  print(name,len(keys),i+1,'60p BT709 H264, min luma motion',round(float(min(diff)),3),'max luma error',round(float(max(errors)),3),flush=True)
  sheet.save(work/f'{name}-check.jpg',quality=94)
  assert min(diff)>.1 and max(errors)<6.
