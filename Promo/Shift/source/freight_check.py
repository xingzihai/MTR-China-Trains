"""Decode and inspect the 17 freight beats. Saves a contact sheet next to the uncaptioned clip."""
import os
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import av

keys='c70 hxd3 25b hxd3c sz11 hz19 dg2 hxd2 hxd1 25g nx70 gq70 wzs1 p70 hxd1c gz3 x70'.split()
root=Path(os.getenv('SHIFT_TMP','/tmp/shift'))/'freight'
sheet=Image.new('RGB',(480*3,296*6),'#070B16')
d=ImageDraw.Draw(sheet)
prev=None
deltas=[]
with av.open(str(root/'all.mp4')) as file:
    assert len(file.streams)==1
    video=file.streams.video[0]
    video.thread_count=1
    assert video.average_rate==60 and video.frames==408 and video.width==1920 and video.height==1080
    assert video.pix_fmt=='yuv420p'
    for i,frame in enumerate(file.decode(video)):
        assert frame.pts*frame.time_base*60==i
        raw=frame.to_ndarray(format='yuv420p')[:1080:8,::8].astype(np.int16)
        if prev is not None:deltas.append(np.abs(raw-prev).mean())
        assert raw.std()>8
        prev=raw
        if i%24==11 or i==239:
            cell=17 if i==239 else i//24
            x,y=cell%3*480,cell//3*296
            sheet.paste(frame.to_image().resize((480,270),Image.Resampling.LANCZOS),(x,y))
            name='WIPE' if i==239 else keys[cell]
            d.text((x+12,y+274),f'{i:03} / {i/60+42:.03f}s    {name}', fill='white',font_size=14)
    assert i==407
sheet.save(root/'check.jpg',quality=96)
print('408 frames, 1920x1080 @ 60p / 6.800s, no audio. Adjacent mean luma difference at 12.5% sample',np.round(np.percentile(deltas,[0,50,100]),3))
assert min(deltas)>.25
