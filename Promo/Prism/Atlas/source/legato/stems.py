"""Reprint the existing, project-authored sound effects buses, before any music or dialogue.
Run as separate processes with a fixed seed to keep memory usage low.
"""
from pathlib import Path
import os,sys
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'Review/source'))
work=Path(os.getenv('LEGATO_TMP','/tmp/patlas/legato'))
work.mkdir(parents=True,exist_ok=True)
os.environ['TRIAL_TMP']=str(work)
os.environ['PRISM_TMP']=str(work)
from theme import *
import theme
fx.rng=np.random.default_rng(423542)
if sys.argv[1]=='short':
 # Skip the previous soundtrack bus. mixdown(False) excludes dialogue.
 theme.build=lambda: np.zeros_like(track)
 theme.mixdown(False)
 sf.write(work/'short-fx.wav',fx.mix,fs,subtype='FLOAT')
else:
 # Reuse project mechanical and switch hits, doors and wind, without the
 # old switched score or old master. Splice on the ambience bus only.
 cached=work/'voyage/place.wav'
 if not cached.exists():
  import voyage_stems
 ambient,sr=sf.read(cached,dtype='float32')
 assert sr==fs and len(ambient)==at(71.2)
 # Re-run only the effects code from the longer cut.
 recipe=(srcdir/'voyage.py').read_text().split('def build_long():')[1].split(' x[:]+=fx.mix')[0]
 exec('def print_fx():\n'+recipe.replace(' colour()','')+'\nprint_fx()')
 y=fx.mix
 q,sr=sf.read(work/'short-fx.wav',dtype='float32')
 y[:at(1.6)]=q[:at(1.6)]
 y[at(61.2):]=q[at(18.8):]
 # Soften the join on the foley stem only. No fades across the score.
 for loc in [1.6,61.2]:
  n=at(.005)
  y[at(loc)-n:at(loc)]*=smooth(np.linspace(1,0,n))[:,None]
  y[at(loc):at(loc)+n]*=smooth(np.linspace(0,1,n))[:,None]
 sf.write(work/'all-fx.wav',y,fs,subtype='FLOAT')
