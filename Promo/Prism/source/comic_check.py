"""Verify the two chase plates and compare every beat with a reference frame."""
from pathlib import Path
import os,sys,csv,ast
import av
from av.video.reformatter import Colorspace
import numpy as np
from PIL import Image
src=Path(__file__).resolve().parent
work=Path(os.getenv('PRISM_TMP','/tmp/prism'))/'comic'
with (src.parents[1]/'Shift/逐拍表.tsv').open(encoding='utf-8-sig') as fp: rows=list(csv.reader(fp,delimiter='\t'))[1:]
# Read the driving order from the same camera source without initializing EGL.
tree=ast.parse((src.parents[1]/'Shift/source/race.py').read_text())
node=next(t.value for t in tree.body if isinstance(t,ast.Assign) and getattr(t.targets[0],'id',None)=='fleet')
fleets={k.value:v.func.value.value.split() for k,v in zip(node.keys,node.values)}
def check(ver):
 col,start,duration=(2,15.6,288) if ver=='short' else (1,54.8,480)
 roster=sorted([r for r in rows if r[col] and start<=float(r[col])<start+duration/60],key=lambda r:float(r[col]))
 assert [r[-1] for r in roster]==fleets[ver] and len(roster)*24==duration
 image=Image.new('RGB',(416*4,234*(duration//96)))
 with av.open(str(work/f'{ver}.mp4')) as f:
  st=f.streams.video[0];st.thread_count=1
  assert (st.width,st.height,st.frames,st.average_rate,st.colorspace,st.format.name,st.codec_context.name,len(f.streams.audio))==(1920,1080,duration,60,1,'yuv420p','h264',0)
  last=None
  error=[];diff=[];flashes=[];prev=0
  for i,frame in enumerate(f.decode(video=0)):
   assert frame.time_base*frame.pts*60==i
   y=np.frombuffer(frame.planes[0],np.uint8,count=frame.planes[0].line_size*1080).reshape(1080,-1)[::7,:1920:7].astype(np.int16)
   assert y.std()>8
   if last is not None:
    diff.append(np.abs(y-last).mean())
    flashes.append(abs(y.mean()-prev))
   prev=y.mean();last=y
   if i%24==10:
    im=Image.fromarray(frame.to_ndarray(format='rgb24',src_colorspace=Colorspace.ITU709)).resize((848,477),Image.Resampling.LANCZOS)
    ref=Image.open(work/f'{ver}-{i:03d}.jpg')
    mae=np.mean(np.abs(np.asarray(im,'i2')-np.asarray(ref,'i2')))
    error.append(mae)
    image.paste(im.resize((416,234),Image.Resampling.LANCZOS),(i//24%4*416,i//96*234))
 assert i+1==duration and len(error)==len(roster)
 image.save(work/f'review-{ver}.jpg',quality=95)
 print(ver,'frames',duration,'beats',len(roster),'MAE max',round(max(error),3),'min frame delta',round(min(diff),3),'largest mean luma step',round(max(flashes),2),flush=True)
 assert min(diff)>.5 and max(error)<9
for item in (sys.argv[1:] or ['short','all']):check(item)
