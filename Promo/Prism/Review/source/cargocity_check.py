"""Confirm identity and timing of the six city cues, and export actual sample frames."""
import av,os,sys,csv
from PIL import Image
from pathlib import Path
from cargocity import home,beats
p=Path(__file__).resolve().parents[2]/'逐拍表.tsv'
with p.open(encoding='utf-8-sig') as fp:rows=list(csv.reader(fp,delimiter='\t'))[1:]
assert [rows[n+101][-1] for n in beats]=='sz11 hz19 dg2 wzs1 gz3 cd18'.split()
assert all(abs(float(rows[n+101][1])-(42+.4*n))<.00001 for n in beats)
f=home/'cargocity.mp4'
with av.open(str(f)) as fl:
 v=fl.streams.video[0]
 assert v.width==1920 and v.height==1080 and v.frames==504
 assert not fl.streams.audio and v.pix_fmt=='yuv420p' and v.colorspace==1
 assert v.average_rate==60 and v.time_base*60000==1 and v.name=='h264'
 assert sorted(a.pts*a.time_base*60 for a in fl.demux(v)if a.pts is not None)==list(range(504))
 print('504 H264 1080p60 BT.709 timestamps pass. City cues at',[(rows[n+101][1],rows[n+101][-1])for n in beats],flush=True)
if 'quick' in sys.argv:sys.exit(0)
result=Image.new('RGB',(3*448,252*6))
with av.open(str(f))as file:
 v=file.streams.video[0]
 v.thread_count=1
 for n,fr in enumerate(file.decode(video=0)):
  assert fr.pts*fr.time_base*60==n
  i=n//24
  j=n%24
  if i not in beats or j not in (0,12,23):continue
  result.paste(Image.fromarray(fr.reformat(width=448,height=252,format='rgb24').to_ndarray()),((0,12,23).index(j)*448,beats.index(i)*252))
 assert n==503
result.save(home/'review.jpg',quality=94,subsampling=0)
