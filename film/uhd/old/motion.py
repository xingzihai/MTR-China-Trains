"""Play the output on Iris Xe. Track the original 43 travel shots with the original optical-flow mask."""
from pathlib import Path
import sys,os,subprocess as sp,csv
import numpy as np
ed=Path(os.environ['MTR_ROOT'])/'MTR-China-Trains/film/edit'
sys.path.insert(0,str(ed/'motion'))
from track import flow
def run(movie):
 with (ed/'170.tsv').open() as f:
  rows={int(r['start_frame']):r for r in csv.DictReader(f,delimiter='\t') if r['key'] in [r['plate'],'nx70','x70']}
 assert len(rows)==43
 ff=sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-hwaccel','vaapi','-hwaccel_output_format','vaapi','-hwaccel_device','/dev/dri/renderD128','-threads','2','-i',movie,'-map','0:v:0','-an','-filter_threads','1','-vf','scale_vaapi=w=640:h=360:format=p010,hwdownload,format=p010le,extractplanes=y','-fps_mode','passthrough','-pix_fmt','gray10le','-f','rawvideo','-'],stdout=sp.PIPE)
 print('beat','key','start_s','median_px_640','p10','p90','positive','pairs',sep='\t')
 failed=[]
 for frame in range(0,4656,24):
  data=ff.stdout.read(24*360*640*2)
  assert len(data)==24*360*640*2
  r=rows.get(frame)
  if r is None:continue
  z=np.frombuffer(data,dtype='<u2').reshape(24,360,640)
  p=np.clip(z*.4-23.,0,255).astype('u1')
  x=np.array([flow(a,b) for a,b in zip(p,p[1:])])
  stats=np.nanpercentile(x,[50,10,90])
  print(r['beat'],r['key'],frame/60,*(f'{q:.2f}' for q in stats),sum(x>0),sum(np.isfinite(x)),sep='\t',flush=True)
  if not stats[0]>.0:failed.append(r['key'])
 assert ff.stdout.read()==b'' and ff.wait()==0
 assert not failed,failed
if __name__=='__main__':run(sys.argv[1])
