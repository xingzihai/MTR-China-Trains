from pathlib import Path
from PIL import Image
import subprocess,numpy as np
root=Path(__file__).parent
pic=Image.new('RGB',(1280,1080))
for idx,key in enumerate(('cq2','smt','hkt')):
 d=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-i',str(root/(key+'.mp4')),'-vf','scale=320:180','-pix_fmt','rgb24','-f','rawvideo','-'])
 px=np.frombuffer(d,np.uint8).reshape((96,180,320,3))
 dif=np.abs(np.diff(px.astype(np.int16),axis=0)).mean((1,2,3))
 print(key,len(d),np.round(np.percentile(dif,[0,10,50,90,100]),2),np.argmax(dif)+1)
 assert dif.min()>0
 for n,i in enumerate((0,12,24,36,48,60,72,95)):
  pic.paste(Image.fromarray(px[i]),(320*(n%4),360*idx+180*(n//4)))
pic.save(root/'motion_qa.jpg',quality=94)
