from PIL import Image
import numpy as np
from pathlib import Path
import subprocess as sp,sys
d=Path(__file__).parent
keys=sys.argv[1:] or sorted(f.stem[:-3] for f in d.glob('*-11.png'))
o=Image.new('RGB',(1280,len(keys)*360))
for n,key in enumerate(keys):
 p=d/'../plates'/(key+'.mp4')
 a=Image.frombytes('RGB',(960,540),sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(p),'-filter_threads','1','-vf','select=eq(n\\,11),scale=960:540:flags=lanczos','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-threads','1','-']))
 b=Image.open(d/(key+'-11.png'))
 aa,bb=np.asarray(a,dtype='f'),np.asarray(b,dtype='f')
 print(key,np.mean(np.abs(aa-bb)),np.mean(aa),np.mean(bb),np.corrcoef(aa.ravel(),bb.ravel())[0,1])
 for k,c in enumerate((a,b)):o.paste(c.resize((640,360),Image.Resampling.LANCZOS),(k*640,n*360))
o.save(d/'compare.jpg',quality=93)
