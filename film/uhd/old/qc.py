"""Read-back verification. Scale only after decoding the actual HEVC bitstream on Intel.
Correlation in display luma is an alert for reviewing edits; not a quality metric.
"""
import json,subprocess as sp,sys,time,hashlib
from pathlib import Path
import numpy as np
from master import starts,out,rows,root,film,edit
from package import filename
from rate import packets
nframes=4656
def decode(movie,dest,depth=10):
 fmt='nv12' if depth==8 else 'p010le'
 sc='nv12' if depth==8 else 'p010'
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-y','-hwaccel','vaapi','-hwaccel_output_format','vaapi','-hwaccel_device','/dev/dri/renderD128','-threads','2','-i',movie,'-map','0:v:0','-an','-filter_threads','1','-vf',f'scale_vaapi=w=256:h=144:format={sc},hwdownload,format={fmt}','-fps_mode','passthrough','-pix_fmt',fmt,'-f','rawvideo',dest]
 sp.run(cmd,check=True)
def rateinfo(movie):
 lens=np.array(packets(movie),dtype='d')*8.e-6
 sec=np.convolve(lens,np.ones(60),mode='valid')
 return dict(frames=len(lens),average_mbps=float(lens.mean()*60),max_1s_mbps=float(sec.max()),peak_frame=int(sec.argmax()))
def compare(raw,begin,end):
 if not Path('ref.yuv').exists():decode(film,Path('ref.yuv'),8)
 a=np.memmap('ref.yuv',mode='r',dtype=np.uint8,shape=(4656,216,256))
 assert raw.stat().st_size==(end-begin)*216*256*2
 b=np.memmap(raw,mode='r',dtype='<u2',shape=(end-begin,216,256))
 codes=np.clip((np.arange(1024)-64.)/876.,0,1)**(32./2523.)
 light=1e4*(np.maximum(codes-.8359375,0.)/(18.8515625-18.6875*codes))**(16384./2610.)
 lut=np.minimum(1.,(light/203.)**(1./2.32)).astype(np.float32)
 scores=[]
 for first in range(begin,end,24):
  x=a[first:first+24,:144].astype('f')
  y=lut[b[first-begin:first-begin+24,:144]>>6]
  def corr(p,q):
   p=p-p.mean((1,2),keepdims=True)
   q=q-q.mean((1,2),keepdims=True)
   return ((p*q).mean((1,2))/(np.sqrt((p*p).mean((1,2))*(q*q).mean((1,2)))+1.e-10))
  main=corr(x[:,26:107],y[:,26:107]);full=corr(x,y)
  for j in range(24):scores.append((first+j,float(main[j]),float(full[j])))
 same=[q+begin for q in range(1,len(b)) if np.array_equal(b[q-1],b[q])]
 return scores,same
def validate(movie,raw,lo,hi):
 start=time.time()
 decode(movie,raw)
 scores,same=compare(raw,lo,hi)
 info=rateinfo(movie)
 assert info['frames']==hi-lo
 print(movie,hi-lo,'f, peak 1s %.1f Mbps at %d'%(info['max_1s_mbps'],lo+info['peak_frame']),'identical',len(same),'median %.3f'%np.median(np.array(scores)[:,2]),'min',sorted(scores,key=lambda r:r[2])[:1],'%.2fs'%(time.time()-start),flush=True)
 return dict(start=lo,end=hi,rate=info,identical=same,alignment=scores)
def partial(i):
 target=Path('checks');target.mkdir(exist_ok=True)
 movie=out/f'{i:02d}.hevc';status=target/f'{i:02d}.json'
 if status.exists() and status.stat().st_mtime>movie.stat().st_mtime:return
 if not movie.with_suffix('.json').exists():return
 lo,hi=starts[i:i+2]
 report=validate(movie,target/f'{i:02d}.yuv',lo,hi)
 status.write_text(json.dumps(report))
def full():
 assert filename.is_file()
 report=validate(filename,Path('decoded.yuv'),0,4656)
 with (Path('scores.tsv')).open('w') as stream:
  print('frame','scene_corr','full_corr',sep='\t',file=stream)
  for i,c,s in report.pop('alignment'):print(i,'%.5f'%c,'%.5f'%s,sep='\t',file=stream)
 raw=Path('decoded.yuv')
 audio=sp.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',filename,'-map','0:a:0','-c:a','pcm_s24le','-f','s24le','-'])
 sha=hashlib.sha256(audio).hexdigest()
 assert len(audio)==3724800*2*3 and sha=='e0f105a04540e683980e4de0325d339a04a1c9672163661a0486c60f919671fc'
 report.update(pcm_sha256=sha,pcm_samples_per_channel=len(audio)//6)
 h=hashlib.sha256()
 with filename.open('rb') as f:
  while block:=f.read(8388608):h.update(block)
 report['sha256']=h.hexdigest()
 print(json.dumps(report,indent=2))
 Path('qa-final.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':
 if 'full' in sys.argv:full()
 else:
  for i in range(22):partial(i)
