"""Compare the encoded frames with each train's reference render from race.py."""
import csv,sys,os,json,ast,subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image
src=Path(__file__).resolve().parent
cache=Path(os.getenv('SHIFT_TMP','/tmp/shift'))/'race'
tree=next(x.value for x in ast.parse((src/'race.py').read_text()).body if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name) and x.targets[0].id=='fleet')
shots={key.value:val.func.value.value.split() for key,val in zip(tree.keys,tree.values)}
with (src.parents[1]/'Velocity/车型与速度来源.tsv').open(encoding='utf-8-sig') as f:
 rows=list(csv.reader(f,delimiter='\t'))[1:]
def check(ver):
 i,t0,t1=(2,15.6,20.4) if ver=='short' else (1,54.8,62.8)
 cells=sorted((r for r in rows if r[i] and t0<=float(r[i])<t1),key=lambda r:float(r[i]))
 assert [r[-1] for r in cells]==shots[ver]
 assert [int(r[5]) for r in cells]==([250]*4+[310]*4+[350]*4 if i==2 else [250]*7+[310]*5+[350]*8)
 srcfile=str(cache/(ver+'.mp4'))
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',srcfile]))['streams']
 assert len(meta)==1
 m=meta[0]
 assert m['codec_name']=='h264' and m['width']==1920 and m['height']==1080
 assert m['r_frame_rate']=='60/1' and int(m['nb_frames'])==24*len(cells)
 assert m['pix_fmt']=='yuv420p' and m['color_space']=='bt709'
 assert abs(float(m['duration'])-(t1-t0))<1e-5
 raw=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',srcfile,'-filter_threads','1','-vf','scale=256:144:flags=area:in_color_matrix=bt709,format=rgb24','-f','rawvideo','-'])
 data=np.frombuffer(raw,'u1').reshape(-1,144,256,3)
 assert len(data)==len(cells)*24
 delta=np.abs(np.diff(data.astype('i2'),axis=0)).mean((1,2,3))
 assert min(delta)>.03
 refs=[]
 for j,c in enumerate(cells):
  idx=j*24+10
  ref=Image.open(cache/f'{ver}-{idx:03d}.jpg').resize((256,144),Image.Resampling.BOX)
  refs.append(np.abs(np.asarray(ref,dtype='i2')-data[idx]).mean())
 assert max(refs)<6.,refs
 print(ver,'frames',len(data),'checked trains',len(cells),'MAE max',round(max(refs),3),'min consecutive motion',round(min(delta),3),'h264 1080p60 BT.709')
if __name__=='__main__':
 for version in sys.argv[1:] or ['short','all']:check(version)
