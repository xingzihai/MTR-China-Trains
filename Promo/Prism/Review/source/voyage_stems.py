"""Regenerate the project's real 154-car ambience and wheel stems without the backing track."""
import sys, os
sys.path.insert(0,os.path.dirname(os.__file__))
import platform
from theme import *
here=work/'voyage'
here.mkdir(parents=True,exist_ok=True)
vals=(71.2,3.6,11.6,38.8,50.4,53.2,54.8,57.6,59.6,62.8)
fx.rng=np.random.default_rng(423542)
fx.mix=np.zeros((at(71.2),2),'f')
timeline(False)
ornament(False,vals)
sos=sg.butter(2,[32,16300],fs=fs,btype='bandpass',output='sos')
fx.mix[:]=sg.sosfilt(sos,fx.mix,axis=0)
sf.write(here/'place.wav',fx.mix,fs,subtype='FLOAT')
print('Ambient stem ready.',flush=True)
