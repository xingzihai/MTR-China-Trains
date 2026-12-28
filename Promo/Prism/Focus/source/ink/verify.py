"""Decode both completed segments and test the outgoing train order and timestamps."""
from pathlib import Path
import av,os,sys,numpy as np,csv
from PIL import Image
out=Path(os.getenv('FOCUS_INK','/tmp/pfocus/ink'))
p=Path(__file__).resolve().parents[3]/'逐拍表.tsv'
sheet=list(csv.reader(p.open(encoding='utf-8-sig'),delimiter='\t'))[1:]
order={'short':'25g hxd1c sz11 hxd3c cd18 25k df4d hxd3d gz18 cr200j','all':'gz18 qz25t hxd3d 25t cr200j ss9g ss8'}
for name in (sys.argv[1:] or ('all','short')):
 keys=order[name].split()
 assert keys==([a[-1] for a in sorted([x for x in sheet if x[2]],key=lambda x:float(x[2]))][20:30] if name=='short' else [a[-1] for a in sheet[122:129]])
 with av.open(str(out/(name+'.mp4'))) as f:
  v=f.streams.video[0];v.thread_count=1
  assert (v.frames,v.width,v.height,v.average_rate,v.colorspace)==(len(keys)*24,1920,1080,60,1)
  assert v.time_base*60000==1 and len(f.streams.audio)==0
  prev=None;smallest=255;errors=[];n=0;j=0
  board=Image.new('RGB',(3*480,270*((len(keys)+2+2)//3)),(10,14,29))
  refs=np.load(out/(name+'.npz'))
  for frame in f.decode(video=0):
   assert frame.pts*60*frame.time_base==n
   z=frame.planes[0]
   y=np.frombuffer(z,dtype='u1',count=z.line_size*1080).reshape(1080,-1)[::16,:1920:16].astype('i2')
   if prev is not None:smallest=min(smallest,float(np.abs(y-prev).mean()))
   prev=y
   if n%24 in [0,10,23]:
    a=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[::12,::12].astype('i2')
    errors.append(float(np.abs(a-refs[str(n)]).mean()))
   if n%24==10 or name=='short' and n in [86,92] or name=='all' and n in [143,167]:
    pic=frame.reformat(width=480,height=270,format='rgb24',src_colorspace='ITU709').to_image()
    board.paste(pic,(480*(j%3),270*(j//3))); j+=1
   n+=1
  print(name,n,'frames,',len(errors),'samples, max MAE',max(errors),'min frame delta',smallest,flush=True)
  assert n==24*len(keys) and max(errors)<8 and smallest>.15
  board.save(out/(name+'-check.jpeg'),quality=94,subsampling=0)
