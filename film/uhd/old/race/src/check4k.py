"""Verify complete UHD sequence and compare each frame with its source shot."""
from pathlib import Path
from PIL import Image
import numpy as np,subprocess as sp,sys,hashlib
path=Path(sys.argv[1]);n=int(sys.argv[2]);ref=Path(sys.argv[3])
args=['ffmpeg','-loglevel','error','-threads','1','-i',str(ref),'-filter_threads','1','-vf','scale=320:180:flags=area','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
orig=np.frombuffer(sp.check_output(args),np.uint8).reshape(n,180,320,3)
stats=[];checks=set()
for i in range(n):
    name=path/f'{i:03d}.png'
    with Image.open(name) as im:
        assert im.size==(3840,2160) and im.mode=="RGB"
        sm=np.asarray(im.resize((320,180),Image.Resampling.BOX))
    alt=orig[i]
    assert sm.std()>16 and sm.mean()>10 and sm.mean()<230
    h=hashlib.sha256(sm.tobytes()).digest()
    assert h not in checks
    checks.add(h)
    corr=np.corrcoef(sm.ravel(),alt.ravel())[0,1]
    error=np.abs(sm.astype(float)-alt.astype(float)).mean()
    stats.append((corr,error,sm.mean()-alt.mean()))
    print('%d\t%.6f\t%.4f\t%+.4f'%(i,*stats[-1]),flush=True)
for i in range(0,n,24):
    x=np.asarray(stats[i:i+24]); print(f'Beat {i//24+1} min frame correlation {min(x[:,0]):.4f}, MAE {x[:,1].mean():.3f}, brightness drift {x[:,2].mean():+.3f} of 255')
