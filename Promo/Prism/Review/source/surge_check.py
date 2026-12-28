"""Decode the actual 288-frame race segment and verify timing, HUD reference and car labels."""
from pathlib import Path
import av,numpy as np,os,csv
from PIL import Image
from qa import reference_rgb
root=Path(__file__).resolve().parents[2]
out=Path(os.environ.get('SURGE_TMP','/tmp/prism-firstwatch/surge'))
with (root/'逐拍表.tsv').open(encoding='utf-8-sig') as f:
 rows=sorted([r for r in list(csv.reader(f,delimiter='\t'))[1:] if r[2] and 15.6<=float(r[2])<20.4],key=lambda r:float(r[2]))
assert [r[-1] for r in rows]=='crh2a cr300bf crh5a cr300af crh380a crh380d crh3c crh380b cr400afz cr400bfc cr400bf cr400af'.split()
assert [int(r[5]) for r in rows]==[250]*4+[310]*4+[350]*4
with av.open(str(out/'race.mp4')) as file,np.load(out/'race.npz') as refs:
 v=file.streams.video[0]
 assert (v.width,v.height,v.average_rate,v.frames,v.colorspace,v.name,v.pix_fmt)==(1920,1080,60,288,1,'h264','yuv420p')
 assert not file.streams.audio
 v.thread_count=2
 samples=[0,9,23,33,57,81,99,120,130,153,177,191,192,201,216,225,240,259,264,270,276,279,281,287]
 board=Image.new('RGB',(4*400,6*225))
 errors=[];changes=[];prev=None
 for n,fr in enumerate(file.decode(video=0)):
  assert fr.pts*fr.time_base*60==n
  if str(n+936) in refs:
   err=np.abs(reference_rgb(fr).astype('i2')-refs[str(n+936)]).mean()
   errors.append(err)
  y=np.frombuffer(fr.planes[0],dtype='u1',count=fr.planes[0].line_size*1080).reshape(1080,-1)[::16,:1920:16].astype('i2')
  if prev is not None:changes.append(abs(y-prev).mean())
  prev=y
  if n in samples:
   i=samples.index(n)
   im=fr.reformat(width=400,height=225,format='rgb24').to_image()
   board.paste(im,(i%4*400,i//4*225))
 print(n+1,len(errors),max(errors),min(changes))
 assert n+1==288 and len(errors)==36 and max(errors)<8 and min(changes)>.3
 board.save(out/'review.jpg',quality=94)
