"""Render the two corresponding PCM masters and measure the actual outputs."""
import sys,os
from pathlib import Path
import numpy as np,soundfile as sf
from scipy import signal as sg,ndimage as ndi
from legato import work,fs,at,db,loud,smooth,line
def report(y,tag):
 x=sg.sosfilt(sg.butter(2,[1500,14320],fs=fs,btype='bandpass',output='sos').astype('f'),y.mean(axis=1))
 val=np.mean(x.reshape(-1,48)**2,axis=1)
 hit=62800 if len(y)>2e6 else 20400
 marks=np.arange(1600,hit+1,400)
 err=np.array([np.argmax(val[a-30:a+31])-30 for a in marks])
 print(tag,len(marks),'cut onsets in ms (min, median, max)',min(err),np.median(err),max(err),[(a,d) for a,d in zip(marks,err) if abs(d)>6],flush=True)
 for stop in [hit,hit+4000]:
  m=stop*48;n=4800
  print('%.1f s contrast'%(stop/1000),'%.2f dB'%(10*np.log10(np.mean(y[m:m+n]**2)/np.mean(y[m-n:m]**2))),flush=True)
 return err
def rebalance(y,f,err):
 # Rebalance the existing transient where a natural cymbal masks it.
 for i,d in enumerate(err):
  if abs(d)<=6:continue
  a=at(1.6+.4*i);b=a+at(.025)
  z=f[a:b]
  curve=np.zeros(len(z),'f')
  n=at(.006)
  curve[:n]=1
  curve[n:]=smooth(np.linspace(1,0,len(z)-n,dtype='f'))
  y[a:b]+=z*(.33*curve)[:,None]
def limiter(q):
 # Stereo linked gain. The moving average has less support than the
 # look-ahead window, so it can never exceed the intended peak ceiling.
 pk=np.maximum(np.abs(q[:,0]),np.abs(q[:,1]))
 peak=ndi.maximum_filter1d(pk,size=at(.035),mode='nearest')
 red=np.minimum(1.,db(-2.2)/np.maximum(peak,1e-8))
 g=ndi.uniform_filter1d(red,size=at(.027),mode='nearest')
 g[:at(.002)]*=smooth(np.linspace(0,1,at(.002),dtype='f'))
 g[-at(.035):]*=smooth(np.linspace(1,0,at(.035),dtype='f'))
 return q*g[:,None]
def vocal(y):
 n=at(1.26)
 y[:n]*=np.interp(np.arange(n)/fs,[0,.21,.34,.91,1.23],[1,.82,.49,.53,1])[:,None]
 y[at(.27):at(.27)+len(line)]+=(line*.81)[:,None]
 for ch,lag in enumerate([.117,.15]):
  k=at(.27+lag);y[k:k+len(line),ch]+=line*.084
def master(name):
 y,sr=sf.read(work/(name+'-premix.wav'),dtype='f')
 f,_=sf.read(work/(name+'-fx.wav'),dtype='f')
 assert sr==fs and len(y)==at(71.2 if name=='all' else 28.8)
 e=report(y,'premix')
 for _ in range(4):
  if max(abs(e))<=6:break
  rebalance(y,f,e);e=report(y,'contact')
 del f
 # Use a single mastering gain for the two versions. The only variation
 # should be in the opening. The calibrated fader stays fixed after 1.26.
 g=-.5
 for lang in ['music','voice']:
  if lang=='voice':vocal(y)
  path=work/(name+'-'+lang+'.wav')
  for i in range(3):
   z=limiter(y*db(g))
   sf.write(path,z,fs,subtype='PCM_24')
   l,p=loud(path)
   print(path.name,'gain %.2f, LUFS %.1f, dBTP %.1f'%(g,l,p),flush=True)
   if abs(l+14.7)<.091 or lang=='voice':break
   g+=-14.7-l
  assert abs(l+14.7)<=.25 and p<=-1.4
  read,sr=sf.read(path,dtype='f')
  assert np.all(np.isfinite(read)) and sr==48000 and read.shape==y.shape
  e=report(read,path.name)
  assert max(abs(e))<16
if __name__=='__main__':master(sys.argv[1])
