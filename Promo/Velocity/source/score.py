"""Beat-aligned edits of Sound's original score. Small sound-design accents follow track speed."""
import numpy as np
from scipy import signal as sig
from pathlib import Path
import soundfile as sf
import subprocess as sp
from cut import src,root,base,tmp,short,full,catalog
sr=48000
def n(t):return round(sr*t)
def read(f):
 x,r=sf.read(f,dtype='float32')
 if r!=sr:x=sig.resample_poly(x,3,2)
 return x
def fade(a,t=.003):
 n1=n(t);a=a.copy()
 a[:n1]*=np.linspace(0,1,n1).reshape((n1,)+(1,)*(a.ndim-1))
 a[-n1:]*=np.linspace(1,0,n1).reshape((n1,)+(1,)*(a.ndim-1))
 return a
music=read(next((src/'audio').glob('music*.wav')))
assert music.shape==(n(67.2),2)
speech=fade(read(base/'Promo/source/takes/25.wav')[:n(.91)],.018)
def piece(u,v):return fade(music[n(u):n(v)],.0012)
def noise(t,low,high,rng):
 r=rng.standard_normal(t)
 a=sig.sosfilt(sig.butter(2,[low,high],'bandpass',fs=sr,output='sos'),r)
 return a/np.std(a)
def mix(ver):
 isshort=ver=='short'
 timeline=short if isshort else full
 score=np.concatenate((piece(0,1.6),piece(27.2,35.2),piece(52.8,67.2))) if isshort else music.copy()
 dur=len(score)/sr
 a=np.arange(len(score),dtype='float64')/sr
 sound=score*.72
 rng=np.random.default_rng(133)
 # Traction whine and wind speed follow the same curve used for camera travel.
 v=np.interp(a,[1.6+.4*i for i in range(len(timeline))],[catalog[k]['speed'] for k in timeline])
 gain=np.interp(a,[0,1.45,1.6,dur-2.8,dur-1.7,dur-1.45,dur],[0,0,.68,.78,.91,.22,.02])
 speed=(v/430)**.60
 traction=np.cumsum(2*np.pi*(150+540*speed)/sr)
 whirl=np.sin(traction)+np.sin(2.01*traction)*.2
 for c in range(2):
  wind=noise(len(a),155,1950,rng)*(.008+speed*.016)
  hiss=noise(len(a),1350,6800,rng)*(.002+speed*.005)
  sound[:,c]+=gain*(wind+hiss+whirl*.0075)
 # Air cuts at the start of phrases, and wheel/point impacts at key speed changes.
 for i,k in enumerate(timeline):
  if i and not (i%8==0 or catalog[k]['speed']!=catalog[timeline[i-1]]['speed']):continue
  onset=1.6+.4*i
  p=np.arange(n(.33))/sr-.12
  gain=.058 if i%8==0 else .032
  if k=='smt':gain=.087
  sl=slice(n(onset-.12),n(onset-.12)+len(p))
  for c in range(2):
   j=p+(c*2-1)*.019
   x=noise(len(p),400,5200,rng)*np.exp(-18*np.abs(j))
   sound[sl,c]+=gain*x
 # Leave space for the signature spoken cue.
 voice=sound.copy()
 voice*=np.interp(a,[0,.25,.34,1,1.25,dur],[1,.42,.26,.26,1,1])[:,None]
 voice[n(.27):n(.27)+len(speech)]+=(speech*.80)[:,None]
 for c in range(2):
  delay=n(.27+.117+.033*c)
  voice[delay:delay+len(speech),c]+=speech*.085
 for label,m in [('beat',sound),('mambo',voice)]:
  # Keep headroom for AAC transients.
  print(ver,label,10*np.log10(np.mean(m**2)),np.max(abs(m)),flush=True)
  sf.write(tmp/(ver+'-'+label+'.wav'),fade(m,.005),sr,subtype='PCM_24')
if __name__=='__main__':
 for ver in ('short','all'):mix(ver)
