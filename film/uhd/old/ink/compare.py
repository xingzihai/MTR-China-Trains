from pathlib import Path
import numpy as np
from PIL import Image
import av
d=Path(__file__).resolve().parent
video=Path('../Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4')
fil=av.open(str(video));st=fil.streams.video[0];st.thread_count=2
fil.seek(round((3384/60)/st.time_base),stream=st)
keys='gz18 qz25t hxd3d 25t cr200j ss9g ss8'.split()
board=Image.new('RGB',(1024,288*8))
for f in fil.decode(st):
    j=round(f.pts*f.time_base*60)-3384
    if j>=168:break
    if j<0 or (j%24!=11 and j!=167):continue
    old=f.to_image().resize((512,288),Image.Resampling.LANCZOS)
    k=keys[j//24];p=d/'frames'/k/f'{j%24:03d}.png'
    if not p.exists():continue
    new=Image.open(p).convert('RGBA')
    card=d.parent/'cards'/f'full{138+j//24}.png'
    if card.exists():new.alpha_composite(Image.open(card))
    new=new.convert('RGB').resize((512,288),Image.Resampling.LANCZOS)
    for n,im in enumerate((old,new)):board.paste(im,(n*512,(j//24+int(j==167))*288))
    left,right=[np.asarray(im).astype('f')[53:208] for im in (old,new)]
    print(k,j,round(np.corrcoef(left.ravel(),right.ravel())[0,1],3),round(abs(left-right).mean(),2),flush=True)
board.save(d/'compare.jpg',quality=94)
