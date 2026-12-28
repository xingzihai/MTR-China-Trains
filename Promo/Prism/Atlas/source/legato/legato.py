"""Continuous-bus recut. Only the two existing original Sound tracks, existing
train foley and optional prerecorded line are used. All times are in seconds."""
from pathlib import Path
import os,sys,subprocess as sp,re
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'Review/source'))
work=Path(os.getenv('LEGATO_TMP','/tmp/patlas/legato'))
work.mkdir(parents=True,exist_ok=True)
os.environ['TRIAL_TMP']=str(work)
os.environ['PRISM_TMP']=str(work)
from theme import track,fs,sf,loud,line,db,np,sg,fx,spot,at,smooth,ndi
from mix import audio as mech
def shape(y,points):
 # Interpolate in decibels with smoothed corners and bounded work buffers.
 xp=np.array([at(a) for a,v in points]);fp=np.array([v for a,v in points])
 assert np.all(np.diff(xp)>0)
 for a,b,u,v in zip(xp,xp[1:],fp,fp[1:]):
  if u==v:y[a:b]*=db(u)
  else:
   tt=np.arange(b-a,dtype='f')/(b-a)
   y[a:b]*=np.exp((u+(v-u)*smooth(tt))*(np.log(10)/20)).astype('f')[:,None]
 y[:xp[0]]*=db(fp[0]);y[xp[-1]:]*=db(fp[-1])
def layer(bus,start,end,src,offset,vol=0,attack=.04,tail=.09,band=None):
 a,b,c=at(start),at(end),at(offset)
 n=b-a
 y=src[c:c+n].copy()
 assert len(y)==n,(start,end,len(y),n)
 if band:
  y=sg.sosfiltfilt(sg.butter(2,band,fs=fs,btype='bandpass',output='sos'),y,axis=0).astype('f')
 if attack:y[:at(attack)]*=np.sin(np.linspace(0,np.pi/2,at(attack),dtype='f'))[:,None]
 if tail:y[-at(tail):]*=np.cos(np.linspace(0,np.pi/2,at(tail),dtype='f'))[:,None]
 bus[a:b]+=y*db(vol)
def colour(bus,a,b,hz,wet,rise,fall):
 q=spot(bus,a,b)
 low=sg.sosfiltfilt(sg.butter(2,hz,fs=fs,output='sos'),q,axis=0).astype('f')
 side=np.ones(len(q),dtype='f')
 side[:at(rise)]=smooth(np.arange(at(rise),dtype='f')/at(rise))
 side[-at(fall):]=smooth(np.arange(at(fall),dtype='f')[::-1]/at(fall))
 q+=(low-q)*(wet*side)[:,None]
def air(bus,a,b,amt):
 # Short room tails follow sustained harmonics through the edit, not the kick.
 x=spot(bus,a,b)
 pre=sg.sosfiltfilt(sg.butter(2,[475,6620],fs=fs,btype='bandpass',output='sos'),x,axis=0)
 s=at(.18);pre[:s]*=np.linspace(0,1,s)[:,None];pre[-s:]*=np.linspace(1,0,s)[:,None]
 for i in range(2):
  wet=sg.oaconvolve(pre[:,i],fx.rooms['tunnel'][:,i])
  space=bus[at(a):at(a)+len(wet),i]
  space+=wet[:len(space)]*db(amt)
def music(short):
 duration=28.8 if short else 71.2
 x=np.zeros((at(duration),2),'f')
 # The opening phrase is continuous through the film, bridge and pixel effects.
 layer(x,0,11.245,track,0,-.34,0,.094)
 shape(spot(x,0,11.245),[(0,4.6),(.8,1.8),(1.5,-.38),(4.6,-.32),(6.4,.32),(9.3,.2),(10.9,-.4)])
 colour(x,1.92,3.67 if not short else 3.35,2900,.40,.31,.36)
 if short:
  # Extend the sustained note ahead of the piano, leaving the original
  # entire 11.2-second musical arc from piano through the final chase intact.
  layer(x,11.133,12.76,track,20.733,-2.2,.083,.4)
  layer(x,12.2,23.85,track,11.,0,.194,.53)
  colour(x,4.65,5.69,1100,.41,.47,.23)
  colour(x,9.25,10.97,2550,.36,.43,.44)
  shape(spot(x,11.2,20),[(0,-.5),(1.45,-1.2),(3.0,-.6),(4.0,-1.18),(4.46,.52),(6.5,.44),(7.5,.6),(8.,.68)])
  air(x,10.65,12.46,-18)
 else:
  # Two longer club sections follow the other project's original drum bed.
  # First one leads into the depot. Keep the entire rise into the synth line.
  layer(x,10.79,20.43,mech,21.59,-1.2,.42,.9)
  layer(x,10.99,13.36,track,20.59,-5.4,.37,.58,(130,8000))
  layer(x,13.11,16.40,track,11.11,-1.55,.089,.1)
  shape(spot(x,11.2,19.55),[(0,.1),(1.73,-.31),(2.6,-.96),(4.,-.67),(5.18,-.04),(7.65,0),(8.25,-.9)])
  colour(x,16.91,18.1,1120,.58,.55,.32)
  layer(x,19.23,29.2,track,14.03,-.29,.35,.26)
  colour(x,23.6,26.86,1700,.35,.97,.56)
  shape(spot(x,25.64,29.2),[(0,.05),(.63,-1.9),(1.22,-10.2),(1.72,-11.6),(3.56,-5)])
  air(x,25.29,26.86,-15)
  # Keep the bass and pulse in phase across cab, rain, bridge, drafting and yard.
  layer(x,28.52,50.29,mech,31.32,-.6,.65,1.43)
  shape(spot(x,28.52,50.29),[(0,-4.1),(2.29,-2.5),(3.9,.12),(6.07,-.1),(7.23,-6.0),(8.52,-7.8),(10.26,-5.7),(12.64,-4.4),(13.46,-.34),(14.16,0),(18.78,-.33),(20.2,-5.7),(21.77,-9.2)])
  colour(x,28.72,32.48,1200,.46,.75,.63)
  colour(x,35.27,41.97,360,.87,.44,2.1)
  layer(x,35.42,42.18,track,20.62,-1.85,.18,.41)
  layer(x,35.65,36.52,track,0,-1.3,.025,.13,(280,9800))
  air(x,38.57,41.78,-18)
  # Restart the high register over the second half of the yard pull-out.
  layer(x,48.1,54.8,track,7.7,-.55,.28,.086)
  layer(x,54.61,58.018,track,1.41,.25,.178,.051)
  layer(x,57.88,66.25,track,14.28,.27,.117,.53)
  air(x,54.19,55.23,-18)
  air(x,57.26,58.42,-18)
  colour(x,48.46,50.38,2010,.4,.51,.61)
  shape(spot(x,48.4,62.4),[(0,-.3),(1.4,-.5),(2.95,-1.4),(5.7,-.95),(6.46,.41),(9.21,-.4),(10.04,.38),(11.61,.03),(13.04,.63)])
 hit=20.4 if short else 62.8
 # Keep a decaying wash on both sides of the two deliberate negative spaces.
 air(x,hit-.83,hit-.18,-17)
 air(x,hit+1.36,hit+2.96,-14)
 layer(x,hit+2.67,hit+4.17,track,22.4,-4.7,.38,.53,(170,7500))
 layer(x,hit+3.73,duration,track,23.73,.05,.258,.27)
 q=spot(x,hit-.61,duration)
 shape(q,[(0,.1),(.195,.04),(.357,-3.1),(.475,-12.8),(.58,-15.8),(.618,1.47),(1.53,.43),(2.32,.01),(3.2,-3.45),(3.97,-10.7),(4.39,-12.6),(4.557,-8.9),(4.628,.08),(6.83,-.12),(8.5,-.31)])
 # Timbral movement rather than waveform retriggering. Mellow the last
 # fractions of the rush, keeping some brightness in the passing air.
 colour(x,hit-.42,hit+.009,1680,.6,.19,.06)
 # A little more motion in the bottom octave. Process in stereo together.
 bass=sg.sosfiltfilt(sg.butter(2,[37,137],btype='bandpass',fs=fs,output='sos').astype('f'),x,axis=0,padlen=256)
 x+=.166*bass
 return x
def compose(name):
 short=name=='short'
 bed=music(short);sf.write(work/(name+'-bed.wav'),bed,fs,subtype='FLOAT')
 f,sr=sf.read(work/(name+'-fx.wav'),dtype='float32')
 assert sr==fs and f.shape==bed.shape
 hit=20.4 if short else 62.8
 # The dry rail contacts should read as wheels, never a constant full-level click.
 shape(f,[(0,-1),(.9,-1.8),(1.2,-2),(1.61,-2.2),(3.6,-3.5),(hit-5.4,-3.0),(hit-4.78,-1.42),(hit-3.61,-2.95),(hit-1.8,-1.92),(hit-.4,-2.4),(hit-.25,-1.45),(hit-.124,.32),(hit+.015,-.5),(hit+.34,-2.25),(hit+2.16,-2.81),(hit+3.55,-.82),(hit+4.18,-.6),(hit+8.4,-2.1)])
 if not short:
  shape(spot(f,25.9,29.45),[(0,0),(.8,2.7),(1.57,2.5),(3.55,0)])
 # Restore the very end of the pressure arc, which had been strongly gated.
 z=spot(f,hit-.25,hit)
 shape(z,[(0,0),(.127,1.45),(.19,3.83),(.228,5.7),(.25,0)])
 bed+=f
 sf.write(work/(name+'-premix.wav'),bed,fs,subtype='FLOAT')
if __name__=='__main__':compose(sys.argv[1])
