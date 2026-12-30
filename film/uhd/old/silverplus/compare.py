from pathlib import Path
from PIL import Image
import numpy as np
import subprocess as sp
d=Path(__file__).resolve().parent
v=Path('Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4')
keys='byd hkt hkt2 dlold ccold whsky cc54 cdsky dl202'.split()
images=[]
for i,key in enumerate(keys):
 n=i+1+(i>=4)
 p=d/'frames'/key/'012.png'
 if not p.exists():continue
 time=(96+24*(n-1)+12)/60
 orig=Image.frombytes('RGB',(720,405),sp.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-ss',str(time),'-i',v,'-frames:v','1','-vf','scale=720:405:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','-']))
 new=Image.open(p).convert('RGBA')
 card=Image.open(d.parent/'cards'/'words'/f'full{n:03d}.png')
 new.alpha_composite(card)
 new=new.convert('RGB').resize((720,405),Image.Resampling.LANCZOS)
 a,b=[np.asarray(im)[72:296].astype(float).ravel() for im in [orig,new]]
 print(key,n,np.corrcoef(a,b)[0,1],np.mean(a-b))
 row=Image.new('RGB',(1440,405));row.paste(orig);row.paste(new,(720,0));images.append(row)
board=Image.new('RGB',(1440,405*len(images)))
for i,im in enumerate(images):board.paste(im,(0,i*405))
board.save(d/'compare.jpg',quality=94)
