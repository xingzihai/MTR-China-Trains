"""Audit actual encodes against prescaling RGB and the original beat and model table."""
from pathlib import Path
import os,sys,csv,av,numpy as np
from PIL import Image
from av.video.reformatter import Colorspace
out=Path(os.getenv("ATLAS_TMP","/tmp/patlas"))/"trace"
plan=Path(__file__).resolve().parents[3]/"逐拍表.tsv"
rows=list(csv.reader(plan.open(encoding="utf-8-sig"),delimiter="\t"))[1:]
expected={"short":['df4b','sh11','ss4g','csm'],"all":['fs2','km1','cq1','df4b','sx1','df8b','csm','jh1']}
for ver in (sys.argv[1:] or ["short","all"]):
 start=8 if ver=="short" else 38.8
 ids=expected[ver];n=len(ids)*24
 assert [r[-1]for r in sorted((r for r in rows if r[2] and 8.0<=float(r[2])<9.6),key=lambda r:float(r[2]))]==expected['short']
 assert [r[-1]for r in rows[93:101]]==expected['all']
 gold=np.load(out/f"{ver}.npz")
 board=Image.new("RGB",(480*3,270*len(ids)))
 with av.open(str(out/f"{ver}.mp4")) as f:
  s=f.streams.video[0];s.thread_count=1
  assert s.average_rate==60 and s.frames==n and s.width==1920 and s.height==1080 and s.colorspace==1
  assert s.time_base.denominator==60000 and not f.streams.audio
  last=None;minimum=99;errors=[]
  for j,frame in enumerate(f.decode(video=0)):
   assert frame.pts*frame.time_base*60==j
   p=frame.planes[0]
   y=np.frombuffer(p,dtype='u1',count=p.height*p.line_size).reshape(p.height,-1)[::16,:1920:16].astype('i2')
   assert y.std()>2 and 9<y.mean()<236
   if last is not None: minimum=min(minimum,np.abs(last-y).mean())
   last=y
   if str(j) in gold:
    a=frame.reformat(format='rgb24',src_colorspace=Colorspace.ITU709).to_ndarray()
    errors.append(np.abs(gold[str(j)].astype('i2')-a[::9,::9]).mean())
    if j%24 in (10,16,21):
      board.paste(Image.fromarray(a).resize((480,270),Image.Resampling.LANCZOS),((10,16,21).index(j%24)*480,j//24*270))
  assert j==n-1 and len(errors)==len(ids)*5 and max(errors)<9 and minimum>.1
  print(ver, "verified",n,"frames",ids,"worst mean error",round(max(errors),3),"minimum luma step",round(minimum,3),flush=True)
 board.save(out/f"{ver}-final.jpg",quality=95,subsampling=0)
