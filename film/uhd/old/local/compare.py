# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
from PIL import Image
import numpy as np, av
d=Path(__file__).resolve().parent
full=Image.new('RGB',(1152,1296))
for ix,key in enumerate('dhlrt tcgreen tpbr tp301'.split()):
 path=d/'frames'/key/'011.png'
 if not path.exists(): continue
 with av.open(str(d.parent/'plates'/(key+'.mp4'))) as inp:
  st=inp.streams.video[0]
  st.thread_count=2
  fr=next(f for i,f in enumerate(inp.decode(st)) if i==11)
  ref=fr.reformat(format='rgb24',src_colorspace='ITU709').to_image()
 copy=Image.open(path).resize(ref.size,Image.Resampling.LANCZOS)
 for j,im in enumerate((ref,copy)):
  full.paste(im.resize((576,324),Image.Resampling.LANCZOS),(576*j,324*ix))
 a,b=[np.asarray(y,dtype='f') for y in (ref,copy)]
 print(key,'MAD',np.abs(a-b).mean(),'r',np.corrcoef(a.ravel(),b.ravel())[0,1],a.mean(),b.mean())
full.save(d/'compare.jpg',quality=95,subsampling=0)
