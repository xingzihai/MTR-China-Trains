"""Mix SFX, two original music cues, and an optional Mandarin voice track."""
from pathlib import Path
import os, subprocess as sp, numpy as np
from scipy import signal, ndimage
import soundfile as sf
src=Path(__file__).resolve().parent
aud=src.parent/'audio'
edit=Path(os.environ.get('FILM_TMP','/tmp/xzpromo'))/'edit'
edit.mkdir(parents=True,exist_ok=True)
F=48000
def at(t):return round(t*F)
def db(d):return 10**(d/20)
def rms(x):
 return 10*np.log10(1e-12+np.mean(x*x))
def read(f):
 x,sr=sf.read(f,dtype='float32')
 return x if sr==F else signal.resample_poly(x,3,2).astype('float32')
def curve(points,n=180):
 return np.interp(np.arange(at(n),dtype=np.float32)/F,*zip(*points)).astype('float32')
score=read(next(aud.glob('music-180s*.wav')))
bells=read(next(aud.glob('music-54s*.wav')))
fx=read(src/'effects.wav')
assert len(score)==at(180)==len(fx) and len(bells)==at(54)
# Adjust individual sections for the extra headroom during the quiet interludes.
score*=db(curve([(0,0),(7,-2),(10.8,-5.8),(12,-5.2),(31.6,-5),(32,-11),(35.7,-11),(36,-4.8),(53,-5.2),(55,-5),(56.8,.5),(70,2),(71.95,-2.2),(83.5,-2.3),(105,-3),(111.6,-3.2),(112.2,4),(122,4),(123.6,-2.3),(135,-2.4),(141,-4.0),(148,-4.2),(163,-5.2),(174.7,-5.6),(177,-6.1),(180,-10)]))[:,None]
def tint(x,d,duration,gain):
 i=at(x);n=at(duration)
 score[i:i+n]+=bells[at(d):at(d)+n]*db(curve(gain,duration))[:,None]
tint(0,0,9,[(0,2.5),(4,2.5),(6,1),(7,-6),(8.94,-65)])
tint(31.84,23.84,4.7,[(0,-65),(.12,-5),(2,-4),(3.4,-6),(4.65,-66)])
tint(176.53,47.24,3.47,[(0,-65),(.37,-12),(1.5,-2),(2.88,-4),(3.46,-65)])
voice=np.zeros(len(score),np.float32)
lines=[r.split('\t') for r in (src/'voice.tsv').read_text().splitlines()]
for i,start,end,ttsc,sub in lines:
 start=float(start)
 x=read(src/'takes'/(i+'.wav'))
 if i=='14':
  x=np.insert(x,at(2.1),np.zeros(at(.71),np.float32))
 if i in ('02','03','05','06','07','08','09','11','12','16','19','20','21','22','23','24','25','26','27','28','29','30'):
  start+=min(.46,(float(end)-start-len(x)/F)*.38)
 x=signal.sosfilt(signal.butter(2,106,fs=F,btype='highpass',output='sos'),x).astype('float32')
 # Speech makeup, soft peak control and guards against clicks on local cuts.
 x*=db(-17.2-rms(x))
 x=.80*np.tanh(x/.80)
 n=at(.012);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
 voice[at(start):at(start)+len(x)]=x
 print(i,round(start,2),round(start+len(x)/F,2),round(rms(x),2))
# Short early reflections from the passenger saloon.
vo=np.tile(voice[:,None],(1,2))
for channel in (0,1):
 for delay,amplitude in [(0.036,.065),(.069,.035),(.114,.017)]:
  n=at(delay+channel*.007)
  vo[n:,channel]+=voice[:-n]*amplitude
env=np.max(abs(voice.reshape(-1,480)),axis=1)
env=ndimage.maximum_filter1d((env>.046).astype('float32'),size=47)
env=ndimage.gaussian_filter1d(env,9)
env=np.interp(np.arange(len(voice)),np.arange(len(env))*480,env).astype('float32')
fade=curve([(0,0),(.034,1),(179.78,1),(179.98,0)])
def write(name,x):
 x*=fade[:,None]
 print(name,'sample peak rms',np.max(abs(x)),rms(x))
 sf.write(edit/(name+'-raw.wav'),x,F,subtype='FLOAT')
 sp.run(['ffmpeg','-v','error','-y','-i',str(edit/(name+'-raw.wav')),'-af','alimiter=limit=0.83:attack=5:release=75:level=false:latency=true','-ar','48000','-c:a','pcm_s24le',str(edit/(name+'.wav'))],check=True)
write('mix',vo*db(-.25)+score*db(-5.2*env)[:,None]+fx*db(-1.1-2*env)[:,None])
write('clean',score*db(2.4)+fx*db(.4))
