# SPDX-License-Identifier: AGPL-3.0-only
import sys
from pathlib import Path
import numpy as np, soundfile as sf,json
from scipy import signal
root=Path(sys.argv[1])
fs=48000
music,rate=sf.read(root/'music.wav',dtype='float32')
fx,_=sf.read(root/'fx.wav',dtype='float32')
mix,f=sf.read(root/'mix.wav',dtype='float32')
def db(x):return float(10*np.log10(1e-12+np.mean(x*x)))
def span(x,a,b):return x[round(a*f):round(b*f)]
def metrics(x):
 x=x.astype(float)
 l,r=x.T
 return [round(np.corrcoef(l,r)[0,1],3),round(db(x.mean(1))-db(x),3)]
def bpm(x,a,b):
 k=round(b*f*6/11);i=round(a*f*6/11)
 z=x[i:i+k*2].mean(1)
 z=signal.sosfilt(signal.butter(3,[240,3600],btype='bandpass',output='sos',fs=f),z)
 return float(np.corrcoef(z[:k],z[k:])[0,1])
result={'corr_60':bpm(music,60,4),'corr_174':bpm(music,174,8),'door_mono':metrics(span(music,43.64,45.82)),'mix_mono':metrics(mix),'delta':float(np.max(abs(mix-(music+fx)))),'events':{}}
for a,b in [(0,2.18),(2.18,10.91),(10.91,15.27),(19.64,21.82),(32.73,37.09),(40.36,41.45),(41.45,43.64),(43.64,45.82),(45.82,48),(48,52.36),(57,63),(65.45,69.82),(69.82,77.45),(81.45,85.08),(85.08,86.45),(86.45,87.63),(87.63,89.45),(89.45,91.63),(91.63,96),(96,99.27),(99.27,103.916),(104.26,104.42),(104.42,104.53),(104.53,104.633),(104.633,104.733),(104.733,104.833),(104.733,106.92),(106.92,111.8),(111.8,116.73)]:
 x=span(music,a,b)
 y=span(fx,a,b)
 z=span(mix,a,b)
 w=x.mean(1)
 lo=signal.sosfilt(signal.butter(3,140,fs=f,output='sos'),w)
 hi=signal.sosfilt(signal.butter(3,1550,fs=f,btype='high',output='sos'),w)
 result['events'][str(a)]=vals=[round(db(c),1) for c in (z,x,y,lo,hi)]
 print(a,*vals)
print({k:z for k,z in result.items() if k!='events'})
(root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
