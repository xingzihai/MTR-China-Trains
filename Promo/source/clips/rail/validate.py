"""Decode each video, report color/format and check unique frames and framing."""
from pathlib import Path
import os,sys,subprocess as sp,json,hashlib
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from PIL import Image
for path in map(Path,sys.argv[1:]):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    [s]=meta['streams']
    assert s['codec_name']=='h264' and s['width']==1920 and s['height']==1080
    assert s['nb_frames']=='96' and float(s['duration'])==4. and s['avg_frame_rate']=='24/1'
    clip=sp.check_output(['ffmpeg','-threads','1','-v','error','-i',str(path),'-filter_threads','1','-vf','scale=448:252','-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'])
    frames=np.frombuffer(clip,np.uint8).reshape(96,252,448,3)
    border=np.concatenate([frames[:,0],frames[:,-1],frames[:,:,0],frames[:,:,-1]],1)
    assert border.mean((1,2)).min()>12.
    errors=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean((1,2,3))
    assert min(errors)>0
    print(path,s['pix_fmt'],s['color_space'],s['nb_frames'],s['duration'],s['avg_frame_rate'],'L1 diff min/mean/max',min(errors),np.mean(errors),max(errors))
    chart=np.vstack([np.hstack(frames[k:k+24:12]) for k in range(0,96,24)])
    Image.fromarray(chart).save(path.with_suffix('.check.jpg'),quality=93)
