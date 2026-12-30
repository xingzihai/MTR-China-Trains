from endtype import *
import time
from pathlib import Path
ref=Path(__file__).resolve().parents[2]/'ref'
rgb=np.full((2160,3840,3),95,dtype='u1')
for n in (211,212,219,227,257,383):
    start=time.process_time()
    rendered=apply(rgb,n)
    print(n,rendered.flags.c_contiguous,rendered.shape,rendered.mean(),time.process_time()-start)
    if n<213:assert np.array_equal(rgb,rendered)
    if n==257:
        im=Image.fromarray(rendered)
        im.resize((960,540),Image.Resampling.LANCZOS).save('sample.jpg',quality=94)
        print(Image.open(ref/f'{n+4272}.jpg').size)
