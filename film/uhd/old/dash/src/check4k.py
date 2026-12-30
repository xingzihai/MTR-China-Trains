"""Check dimensions, RGB channels, PNG integrity and sampled alignment to the 170 edit."""
from pathlib import Path
import csv,subprocess as sp,sys,time,os
from PIL import Image
import numpy as np
os.nice(7)
dest=Path(os.environ.get('DASH4K_OUT',Path(__file__).resolve().parent.parent))
ref=Path.cwd().parent/'Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4'
rows=list(csv.DictReader(Path('film/edit/170.tsv').open(),delimiter='\t'))
vis=Image.new('RGB',(960,17*180))
for i,row in enumerate(rows[152:169]):
    frames=dest/'frames'/row['key']
    count=0
    if '--wait' in sys.argv:
        until=time.monotonic()+270
        while not (frames/'023.png').exists() and time.monotonic()<until:
            time.sleep(3)
    tests=(1,12,21)
    if not (frames/'023.png').exists():sys.exit('Missing '+row['key'])
    args=['ffmpeg','-loglevel','error','-threads','1','-ss',str(int(row['start_frame'])/60),'-i',str(ref),'-filter_threads','1','-frames:v','24','-vf','scale=320:180:flags=area','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    orig=np.frombuffer(sp.check_output(args),np.uint8).reshape(24,180,320,3)
    for n in range(24):
        p=frames/f'{n:03d}.png'
        with Image.open(p) as im:
            assert im.size==(3840,2160) and im.mode=='RGB'
            im.verify()
            count+=1
        if n not in tests:continue
        with Image.open(p) as im:
            small=im.resize((320,180),Image.Resampling.BOX)
            vis.paste(small,(320*tests.index(n),i*180))
            crop=np.asarray(small)[33:120]
            target=orig[n,33:120]
            corr=np.corrcoef(crop.ravel(),target.ravel())[0,1]
            mae=np.abs(crop.astype(float)-target.astype(float)).mean()
            print(row['beat'],row['key'],n,'corr',round(corr,4),'mae',round(mae,3),'delta',round(crop.mean()-target.mean(),3),flush=True)
    assert count==24
    vis.save(dest/'sample.jpg',quality=94,subsampling=0)
print('PASS',17*24)
