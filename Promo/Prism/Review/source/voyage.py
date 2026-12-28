"""VOYAGE / 154 consists at 150 BPM. Cut the two commissioned project scores,
keeping the introductory line and the 430 km/h payoff of the new short."""
import sys, os
sys.path.insert(0,os.path.dirname(os.__file__))
import platform
from theme import *
from mix import audio as kinetic
import csv
folder=work/'voyage'
folder.mkdir(exist_ok=True,parents=True)
cached=folder/'place.wav'
if not cached.exists():
 sp.run([sys.executable,'-B',str(srcdir/'voyage_stems.py')],check=True)
ambient,sr=sf.read(cached,dtype='float32')
voice='music' not in sys.argv
short,sr2=sf.read(work/('theme.wav' if voice else 'theme-music.wav'),dtype='float32')
assert sr==sr2==fs and ambient.shape==(at(71.2),2) and short.shape==(at(28.8),2)
x=np.zeros_like(ambient)
def patch(start,end,src,vol=0.,source=track):
 a=at(start);n=at(end)-a
 q=x[a:a+n]
 q[:]=source[at(src):at(src)+n]*db(vol)
 q[:at(.001)]*=np.linspace(0.,1.,at(.001))[:,None]
 q[-at(.007):]*=np.linspace(1.,0.,at(.007))[:,None]
def fade(a,b,start,end,y=x):
 q=spot(y,a,b);q*=db(np.linspace(start,end,len(q),dtype='f'))[:,None]
def veil(a,b,hz,amt=.85,opening=False):
 q=spot(x,a,b)
 low=sg.sosfiltfilt(sg.butter(3,hz,fs=fs,output='sos'),q,axis=0)
 wet=np.linspace(amt,.01,len(q)) if opening else amt
 q+=(low-q)*(wet*env(time(b-a),.036,.035))[:,None]
def colour():
 # Full eight-beat hook. Put an answering pickup after the street.
 patch(1.6,11.2,1.6,-.95)
 film(x,3.6)
 veil(6.76,7.89,1300,.56,True)
 seam(x,7.6,8.4,.1,2,.72)
 patch(11.2,11.6,.8,-.6)
 patch(11.6,13.2,8.,-.6)
 pixel(x,11.6)
 patch(13.2,16.4,11.2,-.85)
 seam(x,15.6,16.34,.05,3,.63)
 # Separate monorail, depot and cab into three phrases.
 patch(16.4,19.6,27.2,-1.,kinetic)
 veil(17.24,18.,550,.9)
 patch(19.6,26.,14.4,-.98)
 veil(20.75,21.2,840,.78)
 veil(22.8,24.4,770,.82,True)
 seam(x,23.6,24.21,.10,3,.83)
 patch(26.,26.8,20.8,-2.)
 fade(26.18,26.8,0,-25)
 # The doors open into empty space. The suspended chord persists into the cab.
 patch(27.6,29.2,11.2,-2.3)
 patch(29.2,35.6,32.,-.89,kinetic)
 veil(29.2,32.37,644,.79)
 fade(29.2,32.4,-3.,0.)
 # Half-time bridge with sustained upper strings. One kick every two edits.
 patch(35.6,38.8,20.8,-4.3)
 for i in range(4):
  q=spot(x,35.6+i*.8,36.4+i*.8)
  q+=filt(spot(track,1.6+i*.8,2.4+i*.8),35,186,3)*(.77*env(time(.8),.003,.26)*np.exp(-time(.8)*4.2))[:,None]
 patch(38.8,42.,8.,-1.35)
 veil(38.8,42.,420,.97,True)
 seam(x,39.2,40.,.1,2,.8)
 seam(x,41.2,41.92,.05,4,.84)
 # Containers, a darkened inter-carriage cut and the wood window.
 patch(42.,50.,43.2,-.3,kinetic)
 veil(44.76,45.98,833,.73)
 seam(x,44.8,45.8,.1,3,.72)
 fade(48.8,50.,-1,-5)
 patch(50.,50.4,10.8,-4.)
 # Ink and red sun breathe before an extended snare burst.
 patch(50.4,53.6,11.2,-2.4)
 patch(53.6,54.4,13.6,-1.9)
 patch(54.4,54.8,14.,-1.35)
 veil(53.6,54.78,1290,.67,True)
 seam(x,54.2,54.65,.1,3,.68)
 seam(x,54.1,54.735,.05,2,.78)
 # An extra 3.2s before the short's ending. Change register under the comic cut.
 patch(54.8,58.,1.6,.25)
 patch(58.,61.2,14.4,.38)
 veil(57.2,57.6,1040,.83)
 seam(x,57.6,58.72,.1,2,.65)
 for a,b,v in [(5.,5.2,-10),(8.29,8.4,-9),(11.36,11.6,-14),(15.05,15.2,-7),(16.29,16.4,-17),(17.88,18.,-16),(19.34,19.6,-26),(21.13,21.2,-13),(24.22,24.4,-14),(25.86,26.,-15),(29.04,29.2,-16),(32.08,32.4,-21),(35.38,35.6,-18),(38.6,38.8,-17),(41.78,42.,-24),(45.78,46.,-22),(48.66,48.8,-12),(50.18,50.4,-21),(53.02,53.2,-16),(54.617,54.8,-30),(57.48,57.6,-12),(58.71,58.8,-13),(59.42,59.6,-21),(59.79,60.,-26),(60.32,60.4,-9),(61.082,61.2,-18)]:
  melt(x,a,b,v,(b-a)*.43,.003)
 for a,b,g in [(1.6,11.2,.21),(16.4,26,.18),(29.2,35.6,.23),(42.,48.8,.13),(54.8,61.2,.23)]:
  q=spot(x,a,b)
  q+=filt(q,37,161,2)*g
def build_long():
 colour()
 fx.rng=np.random.default_rng(2885)
 fx.mix=ambient
 fx.mix*=.86
 for a,b,amp in [(26.8,27.6,2.),(29.2,32.4,1.),(32.4,35.6,-1.6),(35.6,38.8,-1.5),(50.4,53.2,-2.)]:
  trim(fx.mix,a,b,amp,.06,.075)
 for c,w,v,p in [(5.2,.18,-25,1),(16.37,.22,-25,-1),(19.565,.25,-24,1),(24.39,.18,-26,-1),(26.76,.16,-25,1),(27.57,.13,-28,1),(32.35,.27,-26,-1),(35.56,.3,-28,-1),(41.95,.24,-24,-1),(54.75,.25,-23,1),(57.56,.17,-23,-1),(59.55,.21,-24,-1),(60.4,.17,-30,1)]:
  swoosh(c,w,v,p)
 for c,v in [(1.6,-15),(5.2,-16),(8.4,-17),(11.6,-17),(16.4,-14),(18.,-14),(19.6,-13.5),(21.2,-16),(24.4,-16),(29.2,-17),(32.4,-14),(35.6,-19),(38.8,-17),(42.,-13.5),(46.,-14.5),(53.2,-16.5),(54.8,-12.2),(57.6,-14.1),(58.8,-14),(59.6,-11.8),(60.,-12.5)]:
  weight(c,v)
 for i in range(149):
  a=round(1.6+i*.4,1)
  gain=-21.1 if i%4 else -18.0
  if 26.8<=a<29.2 or 35.6<=a<38.8 or 50.4<=a<53.2:gain=-22.6
  if a in (1.6,16.4,19.6,32.4,42.,54.8,59.6,60.,60.4):gain=-16
  cutter(a,gain,(-1)**i*.16)
  u=time(.025)
  impact=band(u,2400,11200,2)*np.exp(-np.abs(u-.00165)*380)
  sound(a,impact*env(u,.00062,.006),gain+1.,0)
 x[:]+=fx.mix
 # Copy the exact VO plus opening effects, then join on an attack.
 spot(x,0.,1.6)[:]=spot(short,0.,1.6)
 fade(1.591,1.6,0.,-46.)
 # 18.8 in the short maps to 61.2. Station, maglev, workshop remain intact.
 fade(61.185,61.2,0.,-44.)
 spot(x,61.2,71.2)[:]=spot(short,18.8,28.8)
 return x
def qc(m):
 rows=list(csv.reader((srcdir.parents[1]/'逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
 times=[round(float(r[1])*1000) for r in rows]
 assert times==list(range(1600,63200,400))
 e=sg.sosfilt(sg.butter(2,[1500,14320],fs=fs,btype='bandpass',output='sos'),m.mean(axis=1))
 z=np.mean(e.reshape(-1,48)**2,axis=1)
 d=np.array([np.argmax(z[a-30:a+31])-30 for a in times])
 print(len(times),'transient offsets ms',min(d),np.median(d),max(d),[(a,i) for a,i in zip(times,d) if abs(i)>5],flush=True)
 assert np.max(abs(d))<16
 for a,b in [(26.8,27.6),(29.2,32.4),(32.4,35.6),(35.6,38.8),(38.8,42),(42.,48.8),(50.4,53.2),(54.8,57.6),(62.7,62.8),(62.8,62.9)]:
  print('%.1f–%.1f mono RMS %.2f dBFS'%(a,b,10*np.log10(np.mean(spot(m,a,b).mean(axis=1)**2))),flush=True)
if __name__=='__main__':
 y=build_long()
 assert y.shape==(at(71.2),2)
 gain=-.3
 for j in range(3):
  z=master(y*db(gain))
  file=folder/('voyage.wav' if voice else 'voyage-music.wav')
  sf.write(file,z,fs,subtype='PCM_24')
  l,pk=loud(file)
  print('71.2s 48kHz stereo PCM24 | %d samples | gain %.1f dB | %.1f LUFS | %.1f dBTP'%(len(z),gain,l,pk),flush=True)
  if abs(l+14.7)<.09:break
  gain+=-14.7-l
 qc(z)
 assert pk<=-1.0 and abs(l+14.7)<.25
