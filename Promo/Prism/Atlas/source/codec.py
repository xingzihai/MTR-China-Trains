"""Audition the phase of the existing wheel contacts after perceptual encoding."""
from linebook import *
import soundfile as sf,numpy as np,subprocess as sp
from scipy import signal as sg
def offsets(x):
 z=sg.sosfilt(sg.butter(2,[1500,14320],fs=48000,btype='bandpass',output='sos').astype('f'),x.mean(axis=1))
 e=np.mean(z.reshape(-1,48)**2,axis=1)
 vals=[(t,np.argmax(e[t-30:t+31])-30,round(10*np.log10(max(e[t-30:t+31])/max(e[t:t+6])),2)) for t in range(1600,63200 if len(x)>2e6 else 20800,400)]
 return [(s,int(d),float(g)) for s,d,g in vals if abs(d)>6]
if __name__=='__main__':
 for v in ('short','all'):
  x=cache/('Atlas-'+('48' if v=='short' else '154')+'-Music-check.wav')
  if x.exists():print(x.name,offsets(sf.read(x,dtype='f')[0]),flush=True)
  wav=cache/'legato'/(v+'-music.wav')
  for bitrate in ['384k','448k','512k']:
   wrk=cache/(v+bitrate+'.m4a')
   sp.run(['ffmpeg','-y','-v','error','-i',wav,'-c:a','aac','-b:a',bitrate,wrk],check=True)
   pcm=sp.check_output(['ffmpeg','-v','error','-i',wrk,'-f','f32le','-'])
   post=np.frombuffer(pcm,'f4').reshape(-1,2)[:sf.info(wav).frames]
   bad=offsets(post)
   print(wrk.name,bad,flush=True)
   if not bad:break
