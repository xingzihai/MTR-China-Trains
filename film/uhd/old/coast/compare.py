from PIL import Image
import numpy as np
keys='emu800 emu900 temu1000 temu2000 emu3000'.split()
o=Image.new('RGB',(1280,5*360))
for n,key in enumerate(keys):
 a=Image.open('ref/'+key+'.png')
 b=Image.open(key+'-11.png')
 aa,bb=np.asarray(a,dtype='f'),np.asarray(b,dtype='f')
 print(key,np.mean(np.abs(aa-bb)),np.mean(aa),np.mean(bb),np.corrcoef(aa.ravel(),bb.ravel())[0,1])
 for k,c in enumerate((a,b)):o.paste(c.resize((640,360),Image.Resampling.LANCZOS),(k*640,n*360))
o.save('compare.jpg',quality=93)
