"""Perceptual codec QC. Bring a masked rail contact forward without interrupting the sustain."""
from deliver_atlas import *
from codec import offsets
from legato.continuity import dips
import numpy as np,soundfile as sf
def read_audio(path,n):
 post=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',path,'-vn','-f','f32le','-'])
 return np.frombuffer(post,'f4').reshape(-1,2)[:n]
def fix(v,voice):
 src=track(v,voice); film=title(v,voice)
 y,fs=sf.read(src,dtype='f')
 raw=read_audio(film,len(y)); flags=offsets(raw)
 print(film.name,'masked before',flags,flush=True)
 if not flags:return
 tmp=cache/(film.stem+'-focus.wav')
 aac=tmp.with_suffix('.m4a')
 fx,_=sf.read(cache/'legato'/(v+'-fx.wav'),dtype='f')
 for t,err,margin in flags:
  pos=t*48
  wt=.37*np.exp(-.5*((np.arange(-432,864)-110)/199.)**2)
  y[pos-432:pos+864]+=fx[pos-432:pos+864]*wt[:,None]
 assert abs(y).max()<.96
 sf.write(tmp,y,fs,subtype='PCM_24')
 sp.run(['ffmpeg','-y','-nostdin','-v','error','-i',tmp,'-c:a','aac','-b:a','320k',aac],check=True)
 ret=read_audio(aac,len(y))
 left=offsets(ret)
 print('masked after',left,flush=True)
 if left:raise RuntimeError('Check the contact rebalancing')
 sf.write(tmp,ret,fs,subtype='FLOAT')
 dips(tmp,62.4 if v=='all' else 20.)
 new=home/('.align-'+film.name)
 sp.run(['ffmpeg','-nostdin','-y','-v','error','-i',film,'-i',aac,'-map','0:v:0','-map','1:a:0','-map_chapters','0','-c','copy','-movflags','+faststart','-video_track_timescale','60000',new],check=True)
 audit(new,len(y)//800)
 assert offsets(read_audio(new,len(y)))==[]
 new.replace(film)
if __name__=='__main__':
 for v in (sys.argv[1:] or ['short','all']):
  for voice in [False,True]:fix(v,voice)
