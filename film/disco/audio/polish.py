# SPDX-License-Identifier: AGPL-3.0-only
"""Edit and mix the supplied stereo master with the existing timed train effects. 48 kHz."""
import sys,json,subprocess as sp,hashlib
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import ndimage as nd,signal
sr=48000;beat=sr*6/11;start=4296
session,ref,out=map(Path,sys.argv[1:])
assert hashlib.sha256(ref.read_bytes()).hexdigest()=='05fdfe705964b19a1f84a9906c279920142acf95e387694c0be522432e5b8565'
F=json.loads((session/'节拍帧.json').read_text());N=F[-1]*800
raw=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',ref,'-ac','2','-ar','48000','-f','f32le','-']),dtype='<f4').reshape(-1,2)
def at(b):return round(beat*b)
def sec(x):return round(sr*x)
def gain(x):return 10**(x/20)
def db(x):return float(10*np.log10(1e-14+np.mean(x*x)))
def norm(x,d):return x*gain(d-db(x))
def blank():return np.zeros((N,2),'f')
def lp(x,hz,n=2,ty='lowpass'):
 return signal.sosfiltfilt(signal.butter(n,hz,btype=ty,output='sos',fs=sr).astype('f'),x,axis=0).copy()
def hp(x,hz,n=2):return lp(x,hz,n,'highpass')
def width(x,w):m=x.mean(1,keepdims=True);return m+(x-m)*w
def pos(x,pan):return x*np.sqrt(np.array([1-pan,1+pan],dtype='f'))
def fade(x,l=0,r=0):
 for a,s in ((x,l),(x[::-1],r)):
  n=min(len(x),sec(s))
  if n:a[:n]*=np.sin(np.linspace(0,np.pi/2,n,dtype='f'))[:,None]**2
 return x
def put(y,i,x,g=0,pan=0):
 l=max(0,i);h=min(len(y),i+len(x))
 if h>l:y[l:h]+=pos(x[l-i:h-i],pan)*gain(g)
def src(a,b):return raw[start+at(a):start+at(b)].copy()
def curve(t,p):return np.interp(t,*zip(*p)).astype('f')[:,None]
def env(p):
 pts=np.array(p)
 return np.interp(np.arange(N,dtype=np.int32),np.rint(pts[:,0]*beat),pts[:,1]).astype('f')[:,None]
def amp(p):return gain(env(p))
def transient_mask(x,window):
 return np.sqrt(np.maximum(0,nd.uniform_filter1d(np.mean(x*x,axis=1),window)))
def tail(x,seconds,hpf=240,lpf=5800):
 # Return only the reverberated copy of a clip. Original stereo signal remains centered.
 rng=np.random.default_rng(43109)
 t=np.arange(sec(seconds),dtype='f')/sr
 w=np.exp(-5.7*t/seconds)*(1-np.exp(-t*87))
 ir=rng.standard_normal((len(w),2)).astype('f')*w[:,None]
 ir/=np.sqrt(np.sum(ir*ir,axis=0))
 z=lp(hp(x,hpf),lpf)
 return signal.oaconvolve(z,ir,axes=0).astype('f')
def reflected(y,a,b,g,d=1.15,pre=.018):
 x=fade(y[at(a):at(b)].copy(),.045,.035)
 put(space,at(a)+sec(pre),tail(x,d),g)
def decal(y,a,b,m,g,n):
 x=fade(lp(hp(y[at(a):at(b)],310),5100),.009,.036)
 for k in range(n):
  put(space,at(a+m*(k+1)),x[:,::-1] if k%2 else x,g-5*k,.47*(-1)**k)
def meter(x):
 msg=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','1','-f','f32le','-ar','48000','-ac','2','-i','-','-filter_threads','1','-af','ebur128=peak=true','-f','null','-'],input=x.astype('<f4').tobytes(),capture_output=True,check=True).stderr.decode().split('Summary:')[-1]
 return {k:float(msg.split(h)[1].split()[0]) for k,h in (('LUFS','I:'),('LRA','LRA:'),('dBTP','Peak:'))}
# Recut forward, retaining lead, drums and harmonic backing in the same clock and register.
bed=blank();space=blank();beats=blank()
put(bed,0,fade(src(0,80),.002,.072))
put(bed,at(84),fade(src(80,116.2),.001,.01))
def splice(target,origin,end,pre,post):
 l=at(target-pre);h=at(target+post);first=start+at(origin)-at(target)+l
 # Both boundaries share a correlated pulse. Equal-voltage S ramp prevents doubling.
 alpha=np.sin(np.linspace(0,np.pi/2,h-l,dtype='f'))[:,None]**2
 bed[l:h]*=1-alpha
 bed[l:h]+=raw[first:first+h-l]*alpha
 r=min(N,at(end));bed[h:r]=raw[first+h-l:first+r-l]
splice(120,244,156.12,.54,.03)
splice(156,320,214.02,.36,.04)
# Room return only on scene changes. The 4-beat door break is an intentional acoustic passage.
reflected(bed,2.0,3.88,-16,1.35)
reflected(bed,17,20.7,-18,1.05)
reflected(bed,35.6,40,-17,.88)
decal(bed,38.96,39.84,.375,-18,2)
reflected(bed,73.5,76.2,-16,1.25)
reflected(bed,78,80,-11.6,3.15)
decal(bed,79.18,79.91,.75,-15,4)
reflected(bed,94.8,96,-14,1.19)
reflected(bed,118.9,120,-14.5,1.8)
decal(bed,120.1,120.85,.375,-16,3)
reflected(bed,126.2,127.7,-16,1.12)
reflected(bed,153,155.94,-11.3,3.3)
reflected(bed,175.45,176.55,-17,2)
reflected(bed,190,191.6,-14,1.19)
reflected(bed,195,196,-13,1.51)
reflected(bed,210,212.1,-14,1.9)
# Separate bass, presence and top with zero-phase complementary filters.
# Spectral compression controls the whistle-like lead without slowing down or doubling it.
bed=hp(bed,28)
sub=lp(bed,143)
bottom=lp(bed,478)
high=hp(bed,1480)
top=hp(bed,4850)
presence=high-top
mids=bed-bottom-high
body=bottom-sub
del bottom,high,bed
def deharsh(x,rmsmax,ratio,release):
 e=transient_mask(x,2800)
 d=np.maximum(0,20*np.log10(e+1e-7)-rmsmax)
 z=nd.uniform_filter1d(nd.maximum_filter1d(d,release),2021)
 return x*gain(-ratio*z[:,None])
presence=deharsh(presence,-22.5,.48,1901)
top=deharsh(top,-25.8,.46,2401)
# Keep a clear fundamental and a little audible harmonic content for phone speakers.
sub=width(.91*sub+.09*np.tanh(sub*3.8)/2.45,.35)
sub*=amp([(0,-12),(1,-9),(2,-4),(3.78,-3),(4,.1),(15,.1),(20,-.45),(35,-.45),(36,.55),(40,.2),(48,.4),(59.5,.1),(60,.6),(73,.4),(75.83,-2.4),(76,-7),(80,-12),(84,-9),(86.8,-6),(87.7,-4),(87.99,.78),(96,.22),(108,.58),(119.71,-1.3),(120,-5.1),(126,-3.75),(127.72,-2),(128,.77),(142,.6),(151.7,.92),(152,.6),(155.72,-1),(156,-7),(158,-10),(162,-7),(164,-2.1),(166,-1),(167.7,-4),(167.99,1.22),(176,1.05),(182,.67),(190.45,1.04),(192,.9),(195.8,.52),(196,-.8),(203,-.6),(208,-1)])
body=width(body,1.02)*gain(.9)
mids=width(mids,1.12)*gain(.38)
# Tunnel, doors, blueprint and ink use different perspectives on the same continuous source.
mel=amp([(0,-25),(1,-23),(2.82,-12),(3.77,-6),(4,-.68),(16,-.23),(20,-.52),(33,-.32),(35.87,.1),(36,.63),(40,.1),(47,-.47),(48,-.29),(59,-.4),(60,.02),(71,-.27),(75.4,-.25),(76,-1.75),(77.2,-4.3),(80,-7.1),(84,-8.8),(86,-5.6),(87.77,-2.4),(88,.37),(95.5,.15),(96,-.78),(102,-.4),(108,.16),(116,.05),(119.6,-.73),(120,-2.4),(122,.12),(125,.39),(127.9,-.41),(128,.24),(142,.34),(149,.15),(152,.46),(155.5,.08),(156,-3.9),(157.7,-7.35),(161.7,-6.6),(164,-2.75),(166,-.82),(168,.1),(176,.12),(182,.12),(190.3,.14),(192,.32),(195.6,.13),(196,-.55),(204,-.45),(208,-1.6),(212,-2.5)])
body*=mel**.5;mids*=mel
# Raise the upper edge briefly at pixel and rain transitions, never transpose the lead.
edge=amp([(0,-26),(2,-17),(3.6,-7),(4,-1.2),(10,-.5),(17,-.34),(20,-.29),(28,-.15),(35.2,.2),(36,1.24),(39.7,.8),(40,-.24),(48,.05),(60,.18),(73,.1),(76,-2.95),(79,-6.9),(84,-9.0),(86,-2.6),(87.8,.34),(88,-.28),(95.4,.01),(96,-1.3),(107,-.48),(108,.12),(119,-.08),(119.95,-1.33),(120,-4.6),(124,-2.3),(127.9,-1.1),(128,.37),(142,.23),(148,.28),(152,-.12),(155,-.38),(156,-5),(158,-12.6),(162,-9.4),(164,-4.7),(167.7,-.47),(168,-.83),(176,-.44),(182,-.16),(189,-.1),(192,-.12),(195.7,-.38),(196,-.78),(205,-.66),(208,-1.34),(212,-2)])
presence=width(presence,1.09)*gain(-.27)*edge
top=width(top,1.1)*gain(.63)*edge**.74
# Soften upper harmonics in the busy final passage. Make the valley horn the soloist.
presence*=amp([(0,0),(79,0),(87,0),(88,-.65),(119,-.5),(120,-1.1),(128,0),(146,0),(150,-.44),(155,-.86),(156,-5),(157.65,-11),(161.5,-10.2),(163.6,-6.7),(164.9,-2.2),(168,-2.63),(175.1,-2.08),(176,-1.28),(191,-1.5),(196,-1.02),(207,-1.14),(211.3,-2.7)])
top*=amp([(0,0),(80,0),(88,-.46),(119,0),(120,-2.41),(127.5,-.4),(128,0),(154,0),(156,-2.43),(161,-6.2),(164,-2.14),(167.74,-1.43),(175.9,-1.49),(176,-.7),(207,-.69),(211.7,-2.6)])
mids*=amp([(0,0),(156,-.47),(158,-5.86),(161.23,-7.72),(163.32,-3.67),(164.86,-.42),(167,0),(168,-.58),(176,-.32),(191,0)])
# Dip on the approach to the starting signal. The sixteenth notes keep moving.
sub[at(166):at(168)]*=curve(np.linspace(166,168,at(168)-at(166)),[(166,1),(167.41,.72),(167.81,.21),(167.962,.15),(167.997,1)])
body[at(166):at(168)]*=curve(np.linspace(166,168,at(168)-at(166)),[(166,1),(167.55,.9),(167.86,.47),(167.979,.53),(167.998,1)])
# Open a short window in the melody at the two reveals. Keep low hits unducked.
def window(track,points):
 a=at(points[0][0]);b=at(points[-1][0])
 track[a:b]*=gain(curve(np.arange(a,b)/beat,points))
for part in [mids,presence,top]:
 window(part,[(79.65,0),(79.98,-1.6),(84,-5.3),(84.14,-3.1),(84.56,-1.54),(85.21,0)])
 window(part,[(119.4,0),(119.91,-1.1),(119.985,-3.46),(120.38,-3.49),(121.1,-.63),(121.4,0)])
 window(part,[(191.7,0),(191.95,-4.68),(192.36,-4.74),(192.6,-3.46),(192.92,-1.62),(193.35,0)])
# Tame the high-register pickup without dimming the ride, claps or hat attacks.
window(presence,[(163.55,0),(166,-.9),(168,-1.12),(173,-1.35),(175.93,-1.89),(176.45,-.58),(179,0)])
window(mids,[(165.25,0),(167.72,-1.69),(168,-1.1),(173.45,-.75),(176,-.56),(181,0)])
window(sub,[(167.995,0),(168.015,.93),(168.55,.72),(172,.23),(176,0)])
music=sub+body+mids+presence+top
del sub,body,mids,presence,top,edge,mel
# Source-derived drum accent track, played at own speed. Impact sounds are also cut from
# the existing train FX session. The original lead never appears on this track.
kick=fade(lp(hp(src(0,.40),38),156),.0015,.118)
attack=fade(hp(src(0,.074),180),.0007,.031)
clap=fade(hp(src(7,7.32),1690),.001,.133)
tick=fade(hp(src(7.5,7.72),7600),.001,.08)
kick=norm(kick,-11.9);clap=norm(clap,-21.7);tick=norm(tick,-31.4);attack=norm(attack,-25)
def hit(i,db=0):
 put(beats,i,kick,db);put(beats,i,attack,db+.2)
def run(a,b,step,db):
 for j,k in enumerate(np.arange(a,b,step)):
  put(beats,at(k),tick,db-(2 if j%2 else 0),(-1)**j*.35)
# Mark changes of rank, not every frame. Push-outs use the 60 Hz picture edges.
for j,k in enumerate([0,4,16,36,40,48,60,76,88,96,108,120,128,142,152,156,164,168,176,182,192,196]):
 hit(at(k),[-8,-6.1,-8,-5,-8,-6.5,-4.6,-8.2,-4.2,-6.8,-5.75,-7,-4.8,-5.6,-4,-7,-6.3,-3.9,-4,-3.6,-3.6,-6.4][j])
for k in (2,3,3.5,8,12,18,24,28,32,34,37,38,39,44,52,56,58,62,64,66,68,70,72,74,75.5,85,86,87.5,90,92,94,100,104,112,116,118,124,126,127.5,132,136,140,144,148,150,154,165,166.5,170,172,174,175.5,178,180,184,186,188,190,194,200,204):
 hit(at(k),-9 if k<60 else -7.9 if k<150 else -6.9)
for a,b,step,db0 in [(14.5,16,.5,-4),(29.5,36,.5,-2),(36,39.95,.25,-3),(49.5,59,.5,-1),(68.5,74,.5,.3),(74.5,76,.25,-2),(86,87.8,.25,-2.2),(88.5,96,.5,0),(110.5,119,.5,-1.4),(123.5,127.96,.25,-2),(130.5,141.7,.5,.14),(145.5,151.8,.5,1),(164.5,166,.5,-1),(166,167.9,.25,-.25),(168.5,175.8,.5,.3),(176,181.9,.25,-1),(182.5,189.7,.5,1.4),(189.75,191.15,.25,-1)]:
 run(a,b,step,db0)
for a,b,l in [(36,40,-5),(60,76,-4.7),(88,96,-4),(108,120,-4),(128,141,-4),(142,156,-3.4),(168,191,-1.3)]:
 for k in range(a+1,b,2):
  put(beats,at(k),clap,l)
  put(space,at(k)+sec(.014),tail(clap,.58),l-11)
# Off-beat cuts get a small syncopated low hit. Use the actual source timestamp, not a loop.
for i in [5,7,11,13,16,20,23,25,28,44,47,53,87,91,100,104,106,116,123,133,137,143,161,165,168,171,172]:
 k=F[i]*800/beat
 if abs(k-round(k))>.38:hit(F[i]*800,-10.45 if i<152 else -7.6)
# The train tracks are the 197 timed foley events from the extended picture edit.
def fxtrack(code):
 x,r=sf.read(out/'foley'/code,dtype='float32')
 assert r==sr and x.shape==(N,2)
 return x
wind=fxtrack('01-wind.wav')
rail=fxtrack('02-rail.wav')
machines=fxtrack('03-machines.wav')
cuts=fxtrack('04-cuts.wav')
# Reuse the valve tail without pitch or time changes as a breath at selected cuts.
pressure=wind[sec(104.347):sec(104.533)].copy()
pressure=norm(fade(hp(pressure,123),.09,.017),-24)
for k,d,p in [(4,-3,-.28),(36,-7,.3),(60,-5,-.22),(88,-2,.22),(120,-6,-.17),(128,-3,.4),(152,-4,-.23),(168,-2.8,.19),(176,-5.2,-.28),(182,-2.6,.25)]:
 put(cuts,at(k)-len(pressure),pressure,d,p)
# Mechanics remain centred on small speakers; distance returns go into the sides.
for t,b,g in [(44.11,.58,-12),(45.44,.44,-10),(86.448,1.12,-7.5)]:
 x=fade(machines[sec(t):sec(t+b)].copy(),.002,.071)
 put(machines,sec(t+.062),tail(x,1.09 if t<60 else 2.42),g)
# The sub underneath the door interlude is the original recorded tail, no new pitched line.
under=tail(fade(lp(src(78.62,80),560),.13,.045),3.02,90,760)
put(space,at(78.67),width(norm(under,-28.75),.68))
# Four silent melodic beats through the door sequence. Keep a muffled pulse in the room.
water=norm(fade(width(tail(fade(lp(src(78.75,80),960),.09,.091),4.4,112,1090),.58),.1,.68),-27.1)
put(space,at(78.84),water)
for k,lev in [(80,-10.6),(81,-15),(82,-10.7),(83,-10.65),(83.5,-11.7)]:
 put(beats,at(k),lp(kick,102),lev)
for k,lev in [(80.5,-10.2),(81.5,-9.1),(82.5,-8.2),(83.5,-7.4),(83.75,-6.1)]:
 put(beats,at(k),tick,lev)
# A short band-passed valve rush builds under the motor and gives the door close a tail.
valve=machines[sec(42.061):sec(42.575)].copy()
put(space,at(84)-len(valve),norm(fade(hp(valve[::-1].copy(),420),.26,.061),-35.9))
put(space,at(83.26),norm(fade(tail(fade(lp(src(79.5,80),1230),.044,.033),1.33,123,1840),.16,.3),-28.8))
# The blueprint halo is built from the existing scan. Move reflections with the luminous bar.
sweep=fade(hp(cuts[sec(65.437):sec(65.86)].copy(),520),.01,.075)
sweep=norm(sweep,-26.7)
for k,level,p in [(120,-2,-.44),(122,-3,.39),(124,-3.5,-.32),(126,-3.8,.41),(127.55,-5.53,-.23)]:
 put(space,at(k),sweep,level,p)
 put(space,at(k+.257),sweep[:,::-1],level-7.6,-p)
# Acceleration into the last duel is a rising wind layer leading to a hard cut.
rise=wind[sec(99.24):sec(101.36)].copy()
rise=norm(fade(hp(rise,138),1.88,.065),-27.4)
put(cuts,at(167.88)-len(rise),rise,-.6,.12)
put(cuts,at(175.96)-len(rise),rise,-4.3,-.21)
put(cuts,at(181.97)-len(rise),rise,-2.85,.13)
for k,g in [(88,-11),(128,-10.9),(168,-9.6),(176,-10.7),(182,-10.3),(192,-11.4)]:
 put(beats,at(k),attack,g)
 put(space,at(k),tail(attack,.64),g-2.4)

# Slight depth between the short shots, retain a dry centre at all times.
space=width(space,.92)
space*=amp([(0,-2),(36,-.8),(60,0),(74,0),(78,-.8),(80,0),(84,.3),(87,-.6),(119,0),(120,-.7),(128,-.5),(155,.3),(157,1),(164,0),(175,-.5),(188,-1.1),(194,0),(210,-2)])
music=music+gain(-.43)*beats+space
del beats,space,raw
music*=amp([(0,-1.7),(2,-1.1),(4,.48),(10,0),(18,-.35),(34,.2),(36,.44),(40,0),(49,.1),(60,.21),(64,.42),(72,.67),(75.58,0),(76,-1.42),(78,-1.81),(79.92,-2.69),(80.18,-.58),(83.99,-1.9),(84,-2.38),(85,-1.66),(87.94,.71),(88,.61),(96,0),(102,-.09),(108,.41),(116,.63),(119.75,-.1),(120,.24),(124,0),(127.88,.12),(128,.58),(136,.26),(142,.62),(149,.43),(152,.73),(155.74,-.22),(156,-1.83),(157.7,-2.6),(161,-2.15),(164,.14),(166,.45),(167.7,.03),(168,1.29),(176,1.08),(182,1.31),(190.43,1.24),(192,1.04),(195.87,.41),(196,-.31),(204,-.5),(208,-1),(211.8,-1.1),(214,-2.7)])
wind*=amp([(0,3.6),(4,3.35),(10,1.28),(28,1.3),(36,1.3),(48,1.26),(53,1.26),(60,2.35),(76,2.35),(84,2.23),(88,2.55),(96,2.47),(108,1.42),(120,.96),(128,1.48),(142,.58),(156,.55),(164,.55),(168,.49),(176,.72),(182,1.06),(191,1.16),(192,.5),(196,1.38),(208,.91)])
rail*=amp([(0,3),(20,3),(48,2.62),(60,3),(76,2.98),(88,2.7),(96,1.6),(108,2.16),(120,1.88),(128,1.65),(132,.54),(140,.9),(142,2.48),(151,1.65),(156,2.12),(164,1.65),(168,2.9),(176,2.48),(182,2.93),(191,2.62)])
machines*=amp([(0,5),(8,3.31),(33,3),(60,3.62),(74,4),(80,4.35),(84,4.08),(88,3.84),(120,4.63),(128,3.51),(140,3.41),(156,4.31),(158,5.08),(160,5.08),(164,3.73),(174,3.93),(182,4.15),(191,3.62),(192,2),(196,3.51),(212,3.51)])
cuts*=amp([(0,4.43),(4,5),(20,3.42),(36,4.56),(40,4),(60,4.43),(76,2.91),(87,4.76),(96,3.9),(110,4.12),(118,6.7),(120,6.82),(128,5.59),(135,4.4),(155,4.64),(164,4.82),(168,5.35),(180,5.04),(182,5.46),(190,5.1),(192,3.19),(196,3.46),(210,3.5)])
m=transient_mask(machines,1700)
duck=nd.uniform_filter1d(nd.maximum_filter1d(np.clip((m-.046)/.13,0,1),3461),4141)
music*=gain(-1.64*duck[:,None])
# Carry the station pass into the long nose of the maglev and make room for its glide.
window(wind,[(191.83,0),(191.996,1.41),(192.43,1.92),(192.96,.76),(193.4,0)])
machines*=amp([(0,0),(76,0),(80,.22),(85,.22),(88,.38),(155,.22),(157.76,.28),(158.5,1.37),(160.85,1.37),(163,.18),(186,.21),(191,0)])
wind*=amp([(0,0),(16,.23),(32,1.45),(60,1.15),(76,.84),(78,.27),(88,1.1),(96,1.1),(107,.09),(120,.67),(128,1.31),(156,.52),(164,.55),(168,1.08),(182,1.32),(190,1.39),(191,0)])
fx=wind+rail*gain(.57)+machines+cuts*gain(.91)
del wind,rail,machines,cuts,duck,m
# Preserve the original station breath. Hit the maglev on its *picture* frame.
center=F[173]*800
sl=slice(center-sr,center+sr)
t=np.arange(-sr,sr,dtype='f')/sr
music[sl]*=gain(curve(t,[(-1,0),(-.48,0),(-.344,-3.7),(-.263,-11.1),(-.186,-16.2),(-.102,-17.8),(-.021,-19),(-.007,-15),(.004,1.15),(.18,.29),(.44,0)]))
fx[sl]*=gain(curve(t,[(-1,0),(-.325,.33),(-.211,1.8),(-.167,.19),(-.118,-7.69),(-.038,-12.7),(-.009,-12),(.009,.98),(.173,.23),(.35,0)]))
def jump(x):return db(x[center:center+4800])-db(x[center-4800:center])
delta=15.12-jump(music+fx)
ce=gain(curve(t,[(-.133,0),(-.099,-delta),(-.014,-delta),(-.005,0)]))
music[sl]*=ce;fx[sl]*=ce
for x in (music,fx):
 fade(x,.0015,.52)
mix=music+fx
mtr=meter(mix)
print('unmastered',mtr,db(music),db(fx),jump(mix),flush=True)
overall=gain(-13.38-mtr['LUFS'])
# Stereo linked look-ahead, no clipping, no gain modulation from the other mix.
fast=nd.maximum_filter1d(np.max(abs(mix),axis=1),781)
slow=nd.uniform_filter1d(nd.maximum_filter1d(fast,1741),1241)
for k in range(3):
 u=fast*overall
 # Rounded knee and a slow hold around very isolated peaks.
 ratio=np.minimum(1.,(.565+.268*np.tanh(np.maximum(0,u-.565)/.268))/(u+1.e-8))
 ratio=nd.uniform_filter1d(ratio,525)
 d=nd.uniform_filter1d(np.minimum(1.,.818/(overall*slow+1e-6)),2401)
 a=overall*np.minimum(ratio,d*.48+.52)
 scale=a[:,None]
 final=meter(mix*scale)
 if abs(final['LUFS']+13.65)<.16:break
 overall*=gain(-13.65-final['LUFS'])
if final['dBTP']> -1.37:scale*=gain(-1.39-final['dBTP'])
music*=scale;fx*=scale
mix=music+fx
report=meter(mix)
report.update(seconds=N/sr,frames=F[-1],samples=N,lead_forward_only=True,station_pre=db(mix[center-4800:center]),station_post=db(mix[center:center+4800]),jump=jump(mix),max_gr_db=float(20*np.log10(np.min(a)/overall)))
assert np.isfinite(mix).all() and abs(mix).max()<.99 and report['dBTP']<=-1.19
for file,x,form in [('mix',mix,'PCM_24'),('music',music,'FLOAT'),('fx',fx,'FLOAT')]:
 sf.write(out/(file+'.wav'),x,sr,subtype=form)
(out/'meters.json').write_text(json.dumps(report,indent=2)+'\n')
print(report,flush=True)
