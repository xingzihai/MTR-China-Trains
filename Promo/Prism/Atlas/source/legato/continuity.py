"""Repeatable comparison of the local PCM prints, independent of video decode."""
from pathlib import Path
import os
import soundfile as sf
import numpy as np
work=Path(os.getenv('LEGATO_TMP','/tmp/patlas/legato'))
old=Path(os.getenv('TRIAL_TMP','/tmp/prism-firstwatch'))
def dips(file,cutoff):
 # Scan every 10 ms. A short level valley is a 50-ms span lower than
 # both surrounding 150-ms windows by at least 8 dB. Merge near neighbours.
 e=[]
 with sf.SoundFile(file) as f:
  assert (f.samplerate,f.channels)==(48000,2)
  for x in f.blocks(blocksize=48000,dtype='float32'):
   e.extend((x.reshape(-1,960)**2).mean(axis=1))
 p=np.cumsum(np.r_[0.,np.asarray(e,dtype='float64')])
 def segment(t,n):return 10*np.log10(1e-14+(p[t+n]-p[t])/n)
 i=np.arange(160,round(cutoff*100))
 depth=np.minimum(segment(i-15,15),segment(i+5,15))-segment(i,5)
 holes=i[depth>=8]
 groups=np.split(holes,np.where(np.diff(holes)>8)[0]+1) if len(holes) else []
 print(file.name,'%.1f–%.1f s'%(1.6,cutoff),len(groups),'short valleys',[(round(float(g[0]/100),2),round(float(depth[g-160].max()),1)) for g in groups])
if __name__=='__main__':
 for file,tail,t in [(old/'theme-music.wav','short',20.0),(old/'voyage/voyage-music.wav','all',62.4)]:
  if file.exists():dips(file,t)
  dips(work/(tail+'-music.wav'),t)
