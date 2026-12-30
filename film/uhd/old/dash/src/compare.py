import sys,subprocess,os
from pathlib import Path
from PIL import Image
from io import BytesIO
d=Path(__file__).resolve().parents[1]
src=Path.cwd().parent/'Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4'
frames=[(int(s.split()[0]),s.split()[1]) for s in (d/'trial.txt').read_text().splitlines() if s and s[0].isdigit()]
vs=Image.new('RGB',(1024,288*len(frames)))
for j,(i,k) in enumerate(frames):
 cmd=['ffmpeg','-loglevel','error','-threads','1','-ss',str((3672+i)/60),'-i',str(src),'-an','-frames:v','1','-filter_threads','1','-vf','scale=512:288:flags=lanczos','-f','rawvideo','-threads','1','-pix_fmt','rgb24','-']
 ref=Image.frombytes('RGB',(512,288),subprocess.check_output(cmd))
 im=Image.open(d/'frames'/k/f'{i%24:03d}.png').resize((512,288),Image.Resampling.LANCZOS)
 vs.paste(ref,(0,j*288))
 vs.paste(im,(512,j*288))
vs.save(d/'compare.jpg',quality=95,subsampling=0)
