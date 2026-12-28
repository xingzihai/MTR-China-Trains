"""Compare 16 midpoint shots with saved render frames and check the beat sheet."""
from pathlib import Path
import os,subprocess as sp,numpy as np
from PIL import Image
from street_finish import check
tmp=Path(os.getenv('SHIFT_TMP','/tmp/shift'))/'street'
src=Path(__file__).parent
file=tmp/'all.mp4'
check(file)
rows=(src.parents[1]/'Velocity/车型与速度来源.tsv').read_text().splitlines()[10:26]
expected='bjx lr1 cdt nh szu2 teda ws jx lj szu1 qd whc bj1 njhx gm wht'.split()
assert [i.split('\t')[-1] for i in rows]==expected
for i,row in enumerate(rows):
 fields=row.split('\t')
 assert float(fields[1])==round(5.2+i*.4,1) and int(fields[5])==70
sheet=Image.new('RGB',(1536,864))
av=[];delta=[];errors=[]
with sp.Popen(['ffmpeg','-v','error','-threads','1','-i',file,'-filter_threads','1','-vf','scale=384:216:in_color_matrix=bt709:flags=area,format=rgb24','-f','rawvideo','-threads','1','-'],stdout=sp.PIPE) as p:
 for frame in range(384):
  im=Image.frombytes('RGB',(384,216),p.stdout.read(384*216*3))
  g=np.array(im.convert('L'),dtype='i2')
  av.append(g.mean())
  if frame:delta.append(abs(g-last).mean())
  last=g
  if frame%24==12:
   j=frame//24
   sheet.paste(im,(j%4*384,j//4*216))
   orig=Image.open(tmp/f'f{frame:03}.jpg').resize((384,216),Image.Resampling.BOX).convert('L')
   errors.append(abs(np.array(orig,'i2')-g).mean())
 assert not p.stdout.read(1)
 assert p.wait()==0
sheet.save(tmp/'review.jpg',quality=95)
msg=f'Street 16 of 16 keys match {expected}\n384 frames. Luma {min(av):.2f} to {max(av):.2f}. Minimum frame difference {min(delta):.3f}. Max midpoint error after halation and encoding {max(errors):.2f} / 255.'
print(msg)
(tmp/'review.txt').write_text(msg+'\n')
assert min(av)>30 and max(av)<205 and min(delta)>.3 and max(errors)<10
