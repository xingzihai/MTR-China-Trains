"""Decode the 60 Hz master on Iris Xe; measure 43 tracking shots without crossing a cut."""
from pathlib import Path
import sys,os,subprocess as sp
import numpy as np
from layout import rows,gops,endof,total
from retime import frame as mapped
ed=Path(os.environ['MTR_ROOT'])/'MTR-China-Trains/film/edit'
sys.path.insert(0,str(ed/'motion'))
from track import flow

def tracked():
 return {mapped(int(r['start_frame'])):r for r in rows if r['key'] in [r['plate'],'nx70','x70']}

def run(movie):
 tracks=tracked()
 assert len(tracks)==43 and set(tracks)<=set(gops)
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-hwaccel','vaapi','-hwaccel_output_format','vaapi','-hwaccel_device','/dev/dri/renderD128','-threads','2','-i',movie,'-map','0:v:0','-an','-filter_threads','1','-vf','scale_vaapi=w=640:h=360:format=p010,hwdownload,format=p010le,extractplanes=y','-fps_mode','passthrough','-pix_fmt','gray10le','-f','rawvideo','-']
 print('beat','key','start_s','median_px_640','p10','p90','positive','pairs','start_frame','frame_count',sep='\t')
 failed=[];frames=0
 with sp.Popen(cmd,stdout=sp.PIPE) as ff:
  for start in gops:
   assert frames==start
   count=endof(start)-start;frames+=count
   size=count*360*640*2
   data=ff.stdout.read(size)
   assert len(data)==size,(start,len(data),size)
   r=tracks.get(start)
   if r is None:continue
   z=np.frombuffer(data,dtype='<u2').reshape(count,360,640)
   p=np.clip(z.astype(np.float32)*.4-23.,0,255).astype('u1')
   x=np.array([flow(a,b) for a,b in zip(p,p[1:])])
   stats=np.nanpercentile(x,[50,10,90])
   print(r['beat'],r['key'],f'{start/60:.6f}',*(f'{q:.4f}' for q in stats),sum(x>0),sum(np.isfinite(x)),start,count,sep='\t',flush=True)
   if not stats[0]>.0:failed.append(r['key'])
  assert frames==total and ff.stdout.read()==b'' and ff.wait()==0
 assert not failed,failed
if __name__=='__main__':run(sys.argv[1])
