# SPDX-License-Identifier: AGPL-3.0-only
# Original sound primitives by xingzihai · adapted from MTR-China-Trains/Promo/source/effects.py
"""MTR China Trains | location effects. All original DSP, no sample dependencies.
Python 3, numpy, scipy, soundfile. Run from any working directory.
"""
from pathlib import Path
import csv
import numpy as np
from scipy import signal
import soundfile as sf

out=Path(__file__).resolve().parent
fs=48000
rng=np.random.default_rng(2461325)
mix=np.zeros((0,2),'f')
events=[]
def time(d):
    return np.arange(round(fs*d),dtype=float)/fs
def db(d): return 10**(d/20)
def at(x): return round(fs*x)
def smooth(v):
    v=np.clip(v,0.,1.);return v*v*(3-2*v)
def env(t,a=.03,r=.09):
    return smooth(t/a)*smooth((t[-1]-t)/r)
def bp(x,l=36,h=14500,n=2):
    return signal.sosfilt(signal.butter(n,[l,h],'bandpass',fs=fs,output='sos'),x)
def norm(x):
    return x/np.sqrt(np.mean(x*x)+1e-20)
def band(t,l,h,n=2):
    return norm(bp(rng.normal(0,1,len(t)),l,h,n))
def drift(t,r=14):
    return np.interp(t,np.linspace(0,t[-1],max(3,round(r*t[-1]))),rng.normal(0,1,max(3,round(r*t[-1]))))
def osc(t,hz):
    return np.sin((2*np.pi/fs)*np.cumsum(hz)+rng.uniform(-np.pi,np.pi)) if np.ndim(hz) else np.sin(2*np.pi*hz*t+rng.uniform(-np.pi,np.pi))
def mark(a,b,label):
    events.append((f'{a:.3f}',f'{b:.3f}',label))
def place(start,y,gain=0):
    lo=max(0,at(start));hi=min(len(mix),at(start)+len(y))
    if lo<hi: mix[lo:hi]+=y[lo-at(start):hi-at(start)]*db(gain)
# Sparse directional bounces transitioning into diffuse reflections.
def room(decay,cut,delay):
    t=time(decay*1.05)
    m=np.stack([band(t,180,cut,2) for _ in range(2)],axis=1)
    m*=np.exp(-t[:,None]*7/decay)*smooth(t[:,None]/.018)
    m/=np.sqrt((m*m).sum(axis=0))
    for tm,gain in [(0.012,.32),(.029,.34),(.064,.18),(.104,.13)]:
        for j in range(2):
            m[at((tm+rng.uniform(-.01,.01))*min(1,decay)),j]+=gain
    return np.pad(m,((at(delay),0),(0,0)))
rooms={'field':room(.95,2700,.065),'city':room(1.12,4100,.026),'cab':room(.29,4800,.009),'tunnel':room(1.93,3900,.043)}
def sound(a,x,gain,pan=0,space=None,wet=-20):
    x=x*db(gain)
    p=np.asarray(pan)*(.25*np.pi)+np.pi*.25
    y=np.stack([x*np.cos(p)*1.414,x*np.sin(p)*1.414],axis=1)
    place(a,y)
    if space:
        z=signal.oaconvolve(x[:,None],rooms[space],axes=0)
        place(a,z,wet)
# Correlated low end and two independent high bands provide width without delaying mono.
def texture(a,d,gain,style='train',a0=.45,r0=.65,pan=0,shape=None):
    t=time(d)
    layers={
      'train':[(34,125,0),(170,550,-4),(745,1520,-11),(2550,6800,-13)],
      'wind':[(44,173,-4),(200,710,-3),(750,3500,-9),(4900,10500,-16)],
      'wheel':[(68,167,-2),(270,640,-5),(1050,1890,-11),(3180,6300,-19)],
      'cabin':[(39,90,-2),(105,229,-5),(425,780,-14),(1380,2400,-22)],
      'street':[(60,160,-5),(260,485,-8),(810,1820,-9),(3100,6400,-17)],
    }
    e=env(t,a0,r0)*(1+drift(t,2.7)*.10)
    if shape is not None:e*=shape(t)
    for l,h,g in layers[style]:
        x=band(t,l,h,3)*(1+drift(t,rng.uniform(5,14))*.08)*e
        sound(a,x,gain+g,pan)
        if l>150:
            for side in [-.78,.78]:sound(a,band(t,l,h,3)*e,gain+g-9,side)
# Swept pressure transient, low moving source pushes through a wide midrange slipstream.
def sweep(a,d,gain,dir=-1,density=1):
    t=time(d);k=t/d;v=k-.52
    pressure=(1+(v*9)**2)**-1.08
    p=dir*.77*np.tanh(5*v)
    e=env(t,.35*d,.43*d)
    for low,hi,vol,expo in [(37,124,-1,1.15),(152,428,-3,.63),(480,1490,-8,.8),(1840,6600,-14,1.85)]:
        y=band(t,low,hi,3)*e*pressure**expo*(1+.07*drift(t,40))
        sound(a,y,gain+vol,p)
    x=(osc(t,136-72*k+drift(t)*1.5)+.32*osc(t,276-133*k+drift(t)*4))*e*pressure
    sound(a,x*density,gain-5,p*.43,'field',-17)
def bump(a,gain,pan=0,mode='cab',metal=.7):
    t=time(.46)
    x=1.12*band(t,90,280)*np.exp(-39*t)+band(t,390,1480)*np.exp(-85*t)
    x+=metal*band(t,2600,6700)*np.exp(-160*t)
    for f,g,r in [(117,.68,27),(242,.40,38),(416,.38,19),(927,.25,33),(1532,.15,37),(2247,.20,33),(4202,.09,43)]:
        x+=osc(t,f*rng.uniform(.96,1.04))*np.exp(-t*r)*g*(1 if f<290 else metal)
    sound(a,x*env(t,.0009,.09),gain,pan,mode,-15)
def bogies(a,d,speed,gain,mode='field',inside=False,pan=0):
    car=25.5;end=a+d;b=a
    while b<end:
        for i,distance in enumerate([0,2.51,7.55,10.06]):
            c=b+distance/speed+rng.uniform(-.005,.005)
            if c>end:break
            # The sleeper impact, rail modes and loaded carbody respond at different times.
            k=gain+[0,-2,-1,-2][i]+rng.uniform(-1.75,.8)+min(0,(end-c-.35)*23)
            side=pan+rng.uniform(-.09,.09)
            bump(c,k-1.6,side,mode,metal=.27 if inside else .88)
            t=time(.335)
            y=(osc(t,71+rng.uniform(-9,9)-32*t)*.68+band(t,38,124)*.60)*env(t,.006,.045)*np.exp(-20*t)
            sound(c+.012,y,k+2,side*.4)
            if not inside:
                sound(c+.004,band(t,950,4200)*env(t,.001,.033)*np.exp(-t*52),k-4,side)
                ringing=0
                for f,v,r in [(553,.54,16),(832,.30,19),(1342,.45,15),(2065,.23,24),(3129,.18,23)]:
                    ringing+=osc(t,f*(1-.019*t+drift(t,34)*.0009))*np.exp(-r*t)*v
                sound(c+.002,ringing*env(t,.005,.10),k-4,side,'field',-16)
                sound(c+.011,band(t,419,950)*env(t,.003,.08)*np.exp(-t*23),k-6,side)
        b+=car/speed*rng.uniform(.987,1.014)
def horn(a,d,gain,pan=.2,far=False):
    t=time(d+.34)
    # Compressed-air horn. Air valve opens a little before the diaphragms lock.
    speed=1.017-.03*smooth((t-.17)/d)-.064*np.exp(-t*43)-.047*smooth((t-d)/.079)
    x=0
    for f,vol,lag in [(363,1,.008),(437,.79,.021)]:
        f=f*speed*(1+drift(t,45)*.0015)
        pressure=smooth((t-lag)/.052)*(1-smooth((t-d-lag)/.067))
        p=np.cumsum(f)*(2*np.pi/fs)
        x+=pressure*vol*(np.sin(p)+.45*np.sin(2*p+.3)+.39*np.sin(3*p+.7)+.18*np.sin(4*p)+.075*np.sin(7*p))
    x+=band(t,670,3600)*.072*env(t,.018,.34)
    x=bp(x,170,1560 if far else 3300,2)
    sound(a,x,gain,pan,'field',-12 if far else -16)
    sound(a+.245,x,gain-15,-pan,'city',-15)
    sound(a+.42,x,gain-22,pan*.75)
def inverter(a,d,gain,f0,f1,pan=0,opening=.28,closing=.45):
    t=time(d);u=t/d
    f=f0+(f1-f0)*u+drift(t,9)*.35
    e=env(t,opening,closing)
    p=np.cumsum(f)*2*np.pi/fs
    x=np.sin(p*2)*.53+.30*np.sin(p*4)+np.sin(p)*.6+.29*np.sin(p*6)
    x+=.15*np.sin(2*np.pi*875*t+1.5*np.sin(p*2))+.085*np.sin(2*np.pi*1728*t+1.2*np.sin(p))
    x+=band(t,172,518)*.38
    sound(a,x*e*(1+.058*drift(t,12)),gain,pan,'cab',-16)
def hiss(a,d,gain,pan=.28,shape='release'):
    t=time(d)
    e=env(t,.054,.16)*(1+.095*drift(t,23))*np.exp(-t/d*(2.4 if shape=='release' else .84))
    y=band(t,2550,6600)*.59+band(t,1100,2410)*.73+band(t,315,580)*.38
    sound(a,y*e,gain,pan,'city',-17)
def doors(a,b,gain):
    mark(a,b,'双扇车门解锁、滑行、缓冲到位')
    bump(a,gain+.4,.01,'city')
    hiss(a+.022,.65,gain-3,-.16)
    d=b-a-.083;t=time(d);stroke=env(t,.195,.378)
    for side in [-1,1]:
        x=(band(t,91,183)+band(t,539,1570)*.48+band(t,2500,5800)*.18)*(1+drift(t,32)*.15)
        f=153+stroke*181+drift(t,12)*1.5+side*3.15
        y=osc(t,f)*.34+osc(t,2*f)*.16
        sound(a+.083,(x+y)*stroke,gain-9,side*(.04+.59*t/d),'city',-18)
        bump(b-.012*side,gain-.7,side*.57,'city',.34)
    bump(b+.073,gain-7,.31,'city',.24)
def brake(a,b,gain):
    t=time(b-a)
    e=env(t,.2,.18)
    rough=drift(t,13)
    y=np.maximum(0,.43+.24*rough)
    x=osc(t,1414-79*t+10*rough)*.25+osc(t,2580-117*t+15*rough)*.21
    x+=band(t,1240,1680)*.32+band(t,4990,6720)*.08
    x+=osc(t,712-42*t+4*rough)*.37
    sound(a,x*y*e,gain,.22,'city',-17)
def bell(a,gain):
    t=time(2.8)
    x=(band(t,710,3500)+band(t,4200,8300)*.47)*np.exp(-t*112)
    for f,g,r in [(685,.24,2.75),(1072,1,2.63),(1820,.48,5.79),(2716,.48,4.62),(3382,.27,5.92),(4526,.12,12),(6120,.08,18)]:
        x+=g*(osc(t,f)+.47*osc(t,f*1.0031))*np.exp(-t*r)
    sound(a,x*env(t,.0018,.22),gain,-.12,'city',-14)
