"""Carry the Canton Tower watercolour from the 48 to the longer 154 cut."""
import os,sys
from pathlib import Path
f=Path(__file__).resolve().with_name('wash.py')
s=f.read_text().split('def render():')[0]
s=s.replace("story['short']","story['all']").replace("t-1.6f","t").replace('i/143','i/167').replace("t-2.01f","t-2.41f").replace("t>1.20f&&t<1.6f","t>.80f&&t<1.2f").replace("t-1.20f","t-.80f")
s=s.replace("stamp('short','ink',576+n,672,816,True)","stamp('all','ink',3024+i,3024,3192,True)").replace("'paint.so'","'paintall.so'").replace("'paint.cpp'","'paintall.cpp'")
d={'__file__':str(f),'__name__':'inkpan'}
exec(compile(s,str(f),'exec'),d)
import subprocess as sp
out=d['out']
c='ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
p=sp.Popen(c+[str(out/'mountains.mp4')],stdin=sp.PIPE)
from PIL import Image
for n in range(168):
 q=d['frame'](96+n,None)
 if n%24==8 or n==167:
  Image.fromarray(q).resize((688,387)).save(out/f'mount{n}.jpg',quality=94)
  print(n,flush=True)
 p.stdin.write(memoryview(q))
p.stdin.close();assert p.wait()==0
