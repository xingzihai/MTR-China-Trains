"""Decode the final 10-bit HEVC with Intel VA-API. Only the QC copy is scaled."""
import json,subprocess as sp,sys,time,hashlib,os
from pathlib import Path
import numpy as np
from layout import starts,work,model
from package import filename
from rate import packets
os.chdir(work)
out=Path('bands')
def decode(movie,dest):
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-y','-hwaccel','vaapi','-hwaccel_output_format',
      'vaapi','-hwaccel_device','/dev/dri/renderD128','-threads','2','-i',movie,'-map','0:v:0','-an',
      '-filter_threads','1','-vf','scale_vaapi=w=256:h=144:format=p010,hwdownload,format=p010le',
      '-fps_mode','passthrough','-pix_fmt','p010le','-f','rawvideo',dest]
 sp.run(cmd,check=True)
def rateinfo(movie):
 lens=np.array(packets(movie),dtype='d')*8.e-6
 sec=np.convolve(lens,np.ones(60),mode='valid')
 return dict(frames=len(lens),average_mbps=float(lens.mean()*60),max_1s_mbps=float(sec.max()),peak_frame=int(sec.argmax()))
def compare(raw,begin,end):
 assert raw.stat().st_size==(end-begin)*216*256*2
 b=np.memmap(raw,mode='r',dtype='<u2',shape=(end-begin,216,256))
 same=[];scores=[];prev=None
 for j in range(len(b)):
  y=(b[j,:144]>>6).astype('i2')
  delta=0. if prev is None else float(np.abs(y-prev).mean())
  if j and delta==0 and np.array_equal(b[j-1],b[j]):same.append(j+begin)
  scores.append((j+begin,int(y.min()),float(y.mean()),int(y.max()),delta))
  prev=y
 return scores,same
def validate(movie,raw,lo,hi):
 start=time.monotonic()
 decode(movie,raw)
 scores,same=compare(raw,lo,hi)
 info=rateinfo(movie)
 assert info['frames']==hi-lo
 print(movie,hi-lo,'frames, peak 1s %.2f Mbps at %d'%(info['max_1s_mbps'],lo+info['peak_frame']),
       'identical',len(same),'%.2fs'%(time.monotonic()-start),flush=True)
 return dict(model=model,start=lo,end=hi,rate=info,identical=same,scores=scores)
def partial(i):
 target=Path('checks');target.mkdir(exist_ok=True)
 movie=out/f'{i:02d}.hevc';status=target/f'{i:02d}.json'
 if not movie.exists() or not movie.with_suffix('.json').exists():return
 if status.exists() and status.stat().st_mtime>movie.stat().st_mtime:return
 lo,hi=starts[i:i+2]
 report=validate(movie,target/f'{i:02d}.yuv',lo,hi)
 status.write_text(json.dumps(report))
def full():
 assert filename.is_file()
 report=validate(filename,Path('decoded.yuv'),0,4656)
 with Path('scores.tsv').open('w') as stream:
  print('frame','min_y10','mean_y10','max_y10','delta_y10',sep='\t',file=stream)
  for i,a,b,c,d in report.pop('scores'):print(i,a,'%.5f'%b,c,'%.5f'%d,sep='\t',file=stream)
 audio=sp.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',filename,
                        '-map','0:a:0','-c:a','pcm_s24le','-f','s24le','-'])
 sha=hashlib.sha256(audio).hexdigest()
 assert len(audio)==3724800*2*3 and sha=='e0f105a04540e683980e4de0325d339a04a1c9672163661a0486c60f919671fc'
 report.update(pcm_sha256=sha,pcm_samples_per_channel=len(audio)//6)
 h=hashlib.sha256()
 with filename.open('rb') as f:
  while block:=f.read(8388608):h.update(block)
 report['sha256']=h.hexdigest()
 data=json.dumps(report,indent=2)
 print(data)
 Path('qa-final.json').write_text(data)
 assert report['rate']['max_1s_mbps']<130
 assert not report['identical'],'Adjacent identical frames in the scaled readback; review them before delivery'
if __name__=='__main__':
 if 'full' in sys.argv:full()
 else:
  for i in range(22):partial(i)
