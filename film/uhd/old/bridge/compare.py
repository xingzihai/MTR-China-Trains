from PIL import Image,ImageDraw
from pathlib import Path
import av,numpy as np
wd=Path(__file__).parent
from zipfile import ZipFile
from io import BytesIO
d=Path.cwd().parent/'Promo/Prism/SpeedRank'
with ZipFile(next(d.glob('*复剪*.zip'))) as z:
 out=Image.new('RGB',(960,270*9))
 for j,k in enumerate('tyloc ss4g sh11 tyexp bj19 df11 df11g crh6a crh1a'.split()):
  pic=wd/'frames'/k/'011.png'
  if not pic.exists():continue
  with av.open(BytesIO(z.read('plates/'+k+'.mp4'))) as a:
   st=a.streams.video[0];st.thread_count=2
   fr=next(f for i,f in enumerate(a.decode(st)) if i==11)
   raw=fr.reformat(format='rgb24',src_colorspace='ITU709').to_image()
  new=Image.open(pic).resize(raw.size,Image.Resampling.LANCZOS)
  print(k,'mean abs difference',round(np.abs(np.array(new,dtype='f')-np.array(raw)).mean(),1),'brightness,old/new',(round(np.array(raw).mean(),1),round(np.array(new).mean(),1)))
  for i,y in enumerate((raw,new)):
   out.paste(y.resize((480,270),Image.Resampling.LANCZOS),(480*i,j*270))
 out.save(wd/'comparison.jpg',quality=95, subsampling=0)
