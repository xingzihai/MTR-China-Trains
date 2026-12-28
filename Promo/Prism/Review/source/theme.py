"""One mix for both review variants. Newly scored instrumental and original production effects."""
from pathlib import Path
import os,sys, subprocess as sp,re
srcdir=Path(__file__).resolve().parent
sys.path.insert(0,str(srcdir.parents[1]/'source'))
from score import *
import scipy.ndimage as ndi
work=Path(os.getenv("TRIAL_TMP","/tmp/prism-firstwatch"))
work.mkdir(parents=True,exist_ok=True)
# The main tune and changes of register are in the new Sound recording.
track,rate=sf.read(next((srcdir/'audio').glob('music*.wav')),dtype='float32')
assert rate==fs and track.shape==(at(28.8),2)
t=time(28.8)
def curve(nodes):
 return np.interp(t,*zip(*nodes))[:,None]
def shape(x,nodes):
 x*=db(curve(nodes))
def melt(x,start,end,level,rise=.042,fall=.004):
 trim(x,start,end,level,rise,fall)
def build():
 x=track.copy()
 # Extend the pre-chorus to peak precisely on the first 250. Let the
 # sustained release sit underneath the camera crane and the miniature.
 x[at(15.6):at(23.6)]=track[at(14.4):at(22.4)]
 x[at(24.4):]=track[at(24.):at(28.4)]
 fill=spot(track,13.6,14.4)
 spot(x,14.4,15.2)[:]=fill
 spot(x,15.2,15.6)[:]=spot(track,14.,14.4)
 for a in (14.4,15.2,15.6,23.6,24.4):
  melt(x,a-.008,a+.002,-42,.007,.002)
 shape(x,[(0,5),(.21,3),(.45,1.2),(1.15,0),(1.59,-2),(1.6,-1.0),(4.79,-1.7),(4.8,-.6),(6.4,-.8),(8.,-1.3),(9.6,-1.2),(10.89,-2),(11.2,-3),(12.6,-3.8),(13.6,-1.6),(14.5,-1.9),(15.51,-1.5),(15.6,.95),(16.8,.1),(17.6,.55),(18.4,-.65),(18.8,.65),(19.2,1.26),(19.98,.04),(20.08,-5),(20.193,-75),(20.398,-78),(20.4,1.95),(21.25,.87),(22,-.3),(22.9,-2.5),(23.16,-13),(23.6,-45),(24.25,-55),(24.399,-36),(24.4,-.35),(25.87,-.75),(26.,-.45),(26.8,-1),(28.8,-2)])
 # Move the same melody through a film print, stepped arcade overtones,
 # filtered cab reflections and the papery bridge.
 film(x,3.2)
 q=spot(x,6.4,8.)
 airy=filt(q,462,5200)
 q[:]=q*.88+np.round(airy[::6]*32).repeat(6,axis=0)/32*.39
 for a,b,amt,hz in [(4.26,4.8,.55,820),(5.12,5.6,.82,560),(9.61,10.97,.58,1820),(14.38,15.57,.64,1340),(18.55,18.8,.58,810)]:
  q=spot(x,a,b).copy()
  low=sg.sosfiltfilt(sg.butter(3,hz,fs=fs,output='sos'),q,axis=0)
  splice(x,a,b,q*(1-amt)+low*amt,.07,.045)
 seam(x,14.2,15.39,.10,3,.68)
 seam(x,15.,15.49,.05,2,.81)
 for a,b,v in [(1.23,1.6,-28),(4.68,4.8,-15),(5.45,5.6,-16),(6.29,6.4,-17),(7.88,8.,-16),(9.47,9.6,-13),(11.,11.2,-20),(13.47,13.6,-16),(15.46,15.6,-32),(17.08,17.2,-12),(17.51,17.6,-13),(18.61,18.8,-25),(19.04,19.2,-20),(25.85,26,-9)]:
  melt(x,a,b,v,(b-a)*.48,.003)
 # Shape the groove below the motif. Leave the song's notes and top line clear.
 eight=(1-smooth((t-10.8)/.39))+smooth((t-13.3)/.28)
 foundation=filt(x,38,157,3)
 x+=foundation*.29*eight[:,None]
 return x

def swoosh(center,w,level,pan=1):
 u=time(w)
 z=u/w-.5
 sweep1=band(u,150,2000,2)*.74+band(u,2100,9000,2)*.23+band(u,65,221,2)*.9
 sound(center-w/2,sweep1*env(u,w*.32,w*.25)*np.exp(-np.abs(z)*5),level,pan*np.tanh(6*z),'tunnel',-18)
def weight(center,level):
 u=time(.58)
 # Sub-bass sweep, steel and short room reflection.
 y=np.sin(2*np.pi*(46*u+112*(1.-np.exp(-u*39))/39))
 y+=.352*np.sin(4*np.pi*(46*u+112*(1.-np.exp(-u*39))/39))
 y*=np.exp(-u*6.5)
 y+=.23*band(u,145,385,2)*np.exp(-u*25)
 sound(center,y*env(u,.001,.13),level,0,'field',-20)
def mixdown(voice=True):
 x=build()
 fx.rng=np.random.default_rng(423542)
 fx.mix=np.zeros_like(x)
 timeline(True)
 vals=(28.8,3.2,6.4,8.,11.2,13.6,15.6,17.2,18.8,20.4)
 end=20.4
 fx.mix[at(end+1.61):]*=np.interp(time(6.79),[0,.43,.58],[1,.5,.18])[:,None]
 ornament(True,vals)
 # The previous pass-by peaked early. Feature the new physical carriage
 # pressure at the station and the two support beams on the final elevated line.
 shape(fx.mix,[(0,-.6),(1.15,-.8),(1.28,1.2),(1.47,-12),(1.57,-18),(1.6,-1.2),(9.41,-.7),(11.2,-2.2),(13.4,-1.4),(15.6,0),(18.8,-.7),(19.32,-.6),(20.0,-1.6),(20.1,-2),(20.25,-10),(20.37,-17),(20.4,-.2),(24.4,-1.3),(28.8,-.35)])
 for c,w,v,p in [(.37,.19,-26,1),(1.345,.12,-24,-1),(4.77,.17,-27,-1),(13.56,.31,-28,-1),(15.98,.155,-24,1),(16.38,.136,-24,1),(17.11,.125,-24,1),(19.57,.122,-24,-1),(19.965,.159,-24,-1),(20.25,.215,-19,1),(20.602,.164,-22,1),(20.893,.157,-23,1),(21.2,.42,-25,1)]:
  swoosh(c,w,v,p)
 fx.horn(12.42,.35,-30,-.4,True)
 for atime,lv in [(0,-15),(1.6,-15),(4.8,-16),(5.6,-14.5),(8.,-16),(13.6,-17),(15.6,-12),(17.6,-15),(18.8,-11.8),(19.2,-12.8),(20.4,-9.6),(24.4,-14),(26.,-13.6)]:weight(atime,lv)
 fx.mix[:]=sg.sosfilt(sg.butter(2,[32,16600],fs=fs,btype='bandpass',output='sos'),fx.mix,axis=0)
 # Space for the melody on a mono speaker.
 fx.mix-=filt(fx.mix,1030,3200)*.22
 # The same 48 cut points, with different metal contact weights.
 for i in range(48):
  a=1.6+i*.4
  gain= -22 if i%4 else -18
  if 11.2<=a<13.6:gain=-22.8
  if a in (15.6,18.8,19.2,20.4):gain=-16
  cutter(a,gain,(-1)**i*.16)
  # Keep the leading edge of the wheel click anchored in the centre.
  u=time(.025)
  impact=band(u,2400,11200,2)*np.exp(-np.abs(u-.00165)*380)
  sound(a,impact*env(u,.00062,.006),gain+1.0,0)
 shape(fx.mix,[(0,0),(20.265,0),(20.335,-7),(20.386,-10),(20.399,-8),(20.4,0),(28.8,0)])
 talk=x+fx.mix
 if not voice:return talk
 vol=np.interp(time(1.23),[0,.24,.34,1.,1.2],[1,.82,.54,.56,1])
 talk[:len(vol)]*=vol[:,None]
 talk[at(.27):at(.27)+len(line)]+=(line*.81)[:,None]
 for ch,lag in enumerate([.117,.15]):
  k=at(.27+lag);talk[k:k+len(line),ch]+=line*.09
 return talk
def loud(file):
 r=sp.run(['ffmpeg','-nostats','-hide_banner','-i',str(file),'-vn','-sn','-filter_threads','1','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True)
 summ=r.stderr.rsplit('Summary:',1)[1]
 return [float(re.search(token+r'\s*([-\d.]+)',summ)[1]) for token in ('I:','Peak:')]
def meter(w):
 z=sg.sosfilt(sg.butter(2,[1500,14320],fs=fs,btype='bandpass',output='sos'),w.mean(axis=1))
 z=np.mean(z.reshape(-1,48)**2,axis=1)
 delta=np.array([np.argmax(z[a-30:a+31])-30 for a in range(1600,63200 if len(w)>2000000 else 20800,400)])
 print('Onsets in ms',delta,flush=True)
 def rms(start,end):return 10*np.log10(np.mean(spot(w,start,end)**2))
 hit=62.8 if len(w)>2000000 else 20.4
 print('100 ms RMS dBFS before / after 430',rms(hit-.1,hit),rms(hit,hit+.1),flush=True)
 return delta
if __name__=='__main__':
 voice='music' not in sys.argv
 y=mixdown(voice)
 g=1.
 for j in range(3):
  z=master(y*g)
  f=work/('theme.wav' if voice else 'theme-music.wav')
  sf.write(f,z,fs,subtype='PCM_24')
  l,pk=loud(f);print(j,l,pk,flush=True)
  if abs(l+14.7)<.09:break
  g*=db(-14.7-l)
 meter(z)
