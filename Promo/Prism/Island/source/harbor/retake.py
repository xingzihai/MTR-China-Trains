"""Re-film only the leading two trams when a 4-car fallback was used in the scout."""
from pathlib import Path
import os,sys,subprocess as sp,numpy as np
here=Path(__file__).resolve().parent
w=Path(os.getenv('ISLE_HARBOR','/tmp/isle/harbor'))
original=w/'scene.mp4'
source=w/'four-modules.mp4'
if not source.exists():original.rename(source)
if not (w/'reference1.npz').exists():(w/'reference.npz').rename(w/'reference1.npz')
s=(here/'port.py').read_text()
s=s.replace('else range(96)', 'else range(48)').replace("'scene.mp4'", "'head.mp4'").replace("'reference.npz'", "'head.npz'")
exec(compile(s,str(here/'port.py'),'exec'),dict(__file__=str(here/'port.py'),__name__='__main__'))
cmd=['ffmpeg','-loglevel','error','-nostdin','-y','-threads','1']
keyframes=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts,flags','-of','csv=p=0',source]).decode()
copy=any(l.startswith('48000,K') for l in keyframes.splitlines())
opts=['-c:v','copy'] if copy else '-c:v libx264 -preset veryfast -threads 1 -crf 10 -g 96 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709'.split()
sp.check_call(cmd+['-ss','0.8','-i',source,'-an','-map','0:v:0',*opts,'-video_track_timescale','60000',w/'tail.mp4'])
(w/'merge.ffconcat').write_text("ffconcat version 1.0\nfile 'head.mp4'\nduration 0.8\nfile 'tail.mp4'\nduration 0.8\n")
sp.check_call(cmd+['-f','concat','-safe','0','-i',w/'merge.ffconcat','-c:v','copy','-video_track_timescale','60000',w/'merged.mp4'])
ref=dict(np.load(w/'reference1.npz'))
ref.update(dict(np.load(w/'head.npz')))
np.savez(w/'reference.npz',**ref)
(w/'merged.mp4').replace(original)
print('Imported rear shots', 'bitstream copy' if copy else 'high quality render transfer',flush=True)
