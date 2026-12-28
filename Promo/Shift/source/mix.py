"""SHIFT • 48 kHz stereo stems and masters.
No outside audio. Existing Sound instrumental, optional line from take 25,
and original train effects. Run from any CWD with numpy, scipy, soundfile.
"""
from pathlib import Path
import os,sys
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np
from scipy import signal as sg,ndimage
import soundfile as sf
promo=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(promo/'source'))
import effects as fx
from effects import (db,at,fs,time,drift,osc,band,env,sound,bell,
     bump,horn,hiss,inverter,texture,sweep,bogies,smooth)
tmp=Path(os.getenv('SHIFT_TMP','/tmp/shift'))
tmp.mkdir(parents=True,exist_ok=True)
audio,rate=sf.read(next((promo/'Velocity/source/audio').glob('music*.wav')),dtype='float32')
assert rate==fs and audio.shape==(at(67.2),2)
take,r=sf.read(promo/'source/takes/25.wav',dtype='float32')
line=sg.resample_poly(take,fs,r)[:at(.91)]
line*=env(time(.91),.018,.018)

def bpmcut(a,b):
    y=audio[at(a):at(b)].copy()
    y*=env(time(b-a),.0012,.0012)[:,None]
    return y

def score(short):
    if short:
        return np.vstack([bpmcut(a,b) for a,b in [(0,1.6),(27.2,35.2),(52.8,67.2)]])
    x=audio.copy()
    # Bring in the texture of later sections during the two long drum breaks.
    # Preserve the kick and low end which define the cut points.
    for a,b,src,g in [(4.8,11.2,27.2,.83),(17.6,25.6,40.,.9)]:
        sl=slice(at(a),at(b))
        hpf=sg.butter(3,237,'highpass',fs=fs,output='sos')
        edge=sg.sosfiltfilt(hpf,bpmcut(src,src+b-a)-x[sl],axis=0)
        x[sl]+=edge*(env(time(b-a),.35,.56)*g)[:,None]
    return x

def passby(center,speed,level=-22,left=True,tail=.39,room='field'):
    """Actual source vs observer line-of-sight, with rendered Doppler and azimuth."""
    u=speed/3.6
    a=.60
    t=time(a+tail)
    z=(t-a)*u
    dist=(6.8**2+z*z)**.5
    sight=z/dist
    doppler=343/(343+u*sight)
    close=6.8/dist
    width=env(t,.38,.21)
    pan=sight*(-.95 if left else .95)
    # Carbody and compressed air, with a sharp front edge and gentler release.
    e=width*close**.74
    hum=osc(t,(148+drift(t)*1.8)*doppler)*.72+osc(t,279*doppler)*.31
    sound(center-a,(.89*band(t,44,140,3)+hum)*e,level,pan*.47,room,-16)
    sound(center-a,(.70*band(t,202,614,3)+.29*band(t,640,2200))*e,level,pan)
    for l,h,k in [(1170,4610,.38),(3100,9640,.26)]:
        w=band(t,l,h)*e*k
        sound(center-a,w*close,level,pan)
    rumble=(band(t,160,450)*.79+band(t,1500,5490)*.41)*width
    sound(center-a,rumble*smooth((t-a+.035)/.12)*close**.61,level-3,-pan*.37)

def rush(center,length,level,side=-1):
    sweep(center-.52*length,length,level,side,.4)

def slam(a,level=0):
    """Short pressure drop and the release of tension in steel."""
    t=time(1.3)
    low=osc(t,43+103*np.exp(-42*t))+.57*band(t,44,104)
    sound(a,low*np.exp(-t*5.1)*env(t,.003,.09),level-18,.035)
    bump(a,level-21,.08,'field')
    bump(a+.034,level-28,-.41,'field',.36)

def carriage():
    # First three beats tease the magnetic train that returns to close the film.
    inverter(.005,1.32,-34,127,306,-.05,.095,.16)
    passby(1.24,430,-22,tail=.32,room='tunnel')
    slam(1.60,-4.4)
    texture(1.61,2.2,-35,'street',.05,.5)
    bell(2.005,-24)
    bell(2.212,-26)
    bogies(2.41,.96,15,-30,'city',pan=.27)
    inverter(3.23,1.6,-34,107,225,.15)
    rush(4.02,.57,-30,1)

def arc(start,key):
    texture(start-.11,key-start+.44,-31,'train',.24,.32,pan=.09)
    bump(start,-23,-.27,'tunnel')
    t=time(1.19)
    lift=t/t[-1]
    p=np.interp(t,[0,.58,.77,.91,1.19],[-.23,-.41,-.86,-.18,-.14])
    ring=osc(t,140+690*lift**2)+.44*osc(t,285+1390*lift**2)
    low=band(t,47,193)*(1-lift)
    air=band(t,1700,5600)*lift
    sound(key-.91,(1.6*low+air+.70*ring)*env(t,.4,.27),-29,p,'tunnel',-15)
    rush(key-.063,.56,-24,1)
    hiss(key,.61,-25,.45)
    slam(key,-2)
    texture(key,1.22,-34,'wind',.06,.56)

def rain(a,b):
    # Narrow metallic hits breaking up the broadband wash.
    t=time(b-a)
    for side in (-.8,.8):
        bed=band(t,2600,8200)*.8+band(t,800,1900)*.88
        drops=np.zeros(len(t))
        rng=fx.rng
        r=time(.037)
        for onset in rng.uniform(.02,t[-1]-.05,144):
            f=rng.uniform(1470,6710)
            rip=np.sin(np.pi*2*f*r*(1+r*4))*np.exp(-r*298)
            drops[at(onset):at(onset)+len(r)]+=rip*rng.uniform(1,7)
        sound(a,(bed+drops)*env(t,.19,.57),-38,side)

def street():
    texture(4.72,6.85,-34,'street',.78,.81)
    rush(5.22,.83,-28,1)
    bogies(5.63,2.25,19.4,-28,'city',pan=-.27)
    rush(8.42,1.39,-26,-1)
    texture(8.48,3.41,-34,'wind',.84,.42)
    inverter(9.77,1.78,-35,270,129,-.23)
    hiss(11.14,.72,-29,-.2)
    slam(11.60,-4.1)
    texture(11.52,4.71,-34,'train',.34,.95)
    bogies(11.94,1.26,19.4,-29,'cab',True,.33)
    passby(13.22,131,-26,False,.88)
    rush(14.81,.94,-27,-1)
    inverter(15.24,1.39,-32,146,262,.38)


def urban():
    # Broadening of the wheel bed mirrors the reveal of parallel tracks.
    rush(19.62,1.42,-27)
    texture(19.53,6.66,-36,'train',.87,.31)
    for a,pan,start in [(20.13,.03,134),(20.73,-.71,176),(21.16,.76,197)]:
        inverter(a,3.38,-36,start,start*1.47,pan,.52,1.)
        bogies(a+.14,1.81,22.2,-33,'city',pan=pan)
    slam(21.2,-3.6)
    rush(22.77,.79,-29,1)
    passby(24.42,162,-26,False,.62)
    # Tunnel -> the acoustics of a cab -> the sound of rain on glass.
    bump(25.985,-21,-.1,'tunnel',.5)
    texture(25.80,3.44,-29,'wheel',.14,.18)
    for i in range(6):
        rush(26.18+i*.45,.48,-30+i*.36,1)
    inverter(26.15,3.08,-30,172,251,.26,.34,.12)
    hiss(29.16,.49,-30,-.31)
    texture(29.13,3.37,-29,'cabin',.18,.23)
    bogies(29.21,2.7,22.2,-28,'cab',True,.17)
    bump(29.22,-27,-.3,'cab')
    bump(29.27,-29,.1,'cab')
    passby(31.19,160,-26,False,.73,'cab')
    rain(32.29,35.8)
    rush(32.45,1.03,-28,-1)
    texture(32.32,3.83,-34,'wind')
    rush(34.78,.64,-30,1)
    passby(35.93,191,-25,True,.74)
    texture(36.00,6.10,-35,'train')
    inverter(36.48,2.12,-34,129,246,-.28)
    rush(37.58,.78,-27,1)
    rush(39.21,.56,-29)
    horn(40.07,.21,-31,-.45,True)
    bogies(40.43,1.62,28,-29,'field',pan=.17)

def yard():
    # The wheels pass a joint and the container interrupts the side light.
    rush(41.96,1.06,-26,-1)
    slam(42.0,-3.6)
    texture(41.97,6.89,-32,'wheel',.41,.48)
    bogies(42.19,1.52,33.3,-27,'city',pan=.37)
    rush(43.56,.64,-27,1)
    hiss(43.75,.65,-26,.44)
    bump(44.01,-24,.34,'city')
    bump(44.106,-24,-.37,'city')
    texture(44.35,1.59,-34,'cabin',.39,.24)
    bogies(44.62,1.17,33.3,-30,'cab',True,-.21)
    rush(45.98,.71,-25,1)
    slam(46.,-2.8)
    bump(46.079,-25,.54,'city')
    bump(46.38,-25,.22,'field')
    rush(47.29,.57,-29,-1)
    hiss(48.38,.59,-28,.46)
    rush(48.80,1.04,-27,1)

def mainline(a,b):
    texture(a-.09,b-a+.4,-36,'wheel',.34,.41)
    bogies(a+.14,1.81,42,-30,'field',pan=.23)
    horn(a+1.34,.32,-30,-.42,True)
    rush(a+1.6,.86,-27,1)
    inverter(b-2.16,2.19,-33,155,312,.09)
    rush(b-1.19,.86,-27,-1)

def race(a,b,c,end,finish):
    # Two trains travel on opposite sides of camera. Ride the pan to the pass.
    t=time(end-a)
    speed=np.interp(t,[0,b-a,c-a,end-a],[250,310,350,350])/350
    rail=osc(t,191*speed+drift(t)*.96)+.54*osc(t,389*speed+drift(t)*1.8)
    air=band(t,300,831)*.64+band(t,1500,6100)*.41+band(t,40,150)*.82
    p=np.interp(t,[0,b-a,c-a,c-a+.42,end-a-.3,end-a],[-.18,.45,.61,.29,-.67,0])
    sound(a,(rail*.45+air)*env(t,.34,.36)*speed,-32,p)
    rush(a,1.29,-26,-1)
    inverter(b-1.11,2.3,-32,185,265,-.66,.88,.93)
    texture(b-1.34,c-b+1.58,-31,'wind',.94,.5,pan=-.67)
    rush(b+.08,.93,-26,-1)
    rush(c-.12,.78,-27,1)
    rush(c+.4,1.11,-24,-1)
    # Suddenly a fixed observer at the platform sees the nose flash by.
    inverter(end-.62,.51,-29,326,469,-.13,.38,.065)
    passby(end-.13,350,-17,True,.48)
    slam(end,-1.3)
    hiss(end+.08,.62,-27,.26)
    # Light trails and then a deep aerial perspective into the depot.
    texture(end,finish-end,-31,'wind',.11,finish-end-.65)
    inverter(end+.01,1.54,-30,274,104,-.24,.17,.9)
    rush(end+.91,1.7,-26,1)
    horn(finish-1.91,.32,-35,.37,True)

def timeline(short):
    carriage()
    if short:
        arc(4.8,5.6)
        texture(6.25,3.41,-32,'wheel')
        inverter(6.36,1.76,-32,139,233,.44)
        rush(7.58,.72,-27,1)
        rush(8.83,.71,-28,-1)
        rush(9.58,.51,-25,1)
        texture(9.58,1.61,-31,'cabin',.09,.19)
        bogies(9.60,1.32,33.3,-28,'cab',True,.23)
        passby(10.14,220,-27,True,.64,'cab')
        hiss(10.52,.53,-31,.44)
        rush(11.16,.51,-26,1)
        mainline(11.2,15.6)
        race(15.6,17.2,18.8,20.4,24.)
    else:
        street()
        arc(16.4,18.)
        urban()
        yard()
        mainline(48.8,54.8)
        race(54.8,57.6,59.6,62.8,67.2)

def automate(x,short):
    duration=len(x)/fs
    key=5.6 if short else 18.
    end=20.4 if short else 62.8
    def effect(a,b,volume,lo=0,width=1.,up=.10,down=.13):
        sl=slice(at(a),at(b))
        u=x[sl].copy()
        env2=env(time(b-a),up,down)[:,None]
        if lo:
            low=sg.sosfiltfilt(sg.butter(2,lo,fs=fs,output='sos'),u,axis=0)
            u=.08*u+.92*low
        if width!=1.:
            u=u*width+u.mean(axis=1)[:,None]*(1.-width)
        x[sl]+=env2*(u*db(volume)-x[sl])
    effect(1.12,1.600,-42,up=.31,down=.01)
    effect(key-.677,key,-5,455,.36,.39,.046)
    if short:
        effect(9.53,11.2,-3.5,868,.42,.15,.14)
    else:
        effect(11.14,12.85,-2,1450,.6,.27,.41)
        effect(20.63,21.20,-3,1231,.4,.31,.056)
        effect(25.9,26.46,-2,up=.19,down=.30)
        # Keep the attack of each beat as the little contacts inside the cab.
        start=at(29.2)
        stop=at(32.4)
        dry=x[start:stop].copy()
        effect(29.12,32.41,-4,802,.38,.18,.27)
        rel=np.mod(time(3.2)+.004,.4)-.004
        click=smooth((rel+.004)/.004)*smooth((.036-rel)/.030)
        x[start:stop]+=.46*click[:,None]*(dry-x[start:stop])
        effect(35.65,36.05,-3,up=.18,down=.12)
        effect(44.75,46.03,-3,982,.6,.57,.07)
        effect(48.5,48.80,-4,up=.19,down=.07)
    effect(end-.40,end-.236,-4,up=.092,down=.063)
    effect(end-.264,end,-100,up=.031,down=.009)
    return x*.758


def master(x):
    # Linked lookahead for the two channels, no clip or phase-independent panning.
    pk=np.max(np.abs(x),axis=1)
    bound=ndimage.maximum_filter1d(pk,size=at(.042),mode='nearest')
    red=np.minimum(1.,db(-1.9)/np.maximum(1e-8,bound))
    g=ndimage.uniform_filter1d(red,size=at(.032),mode='nearest')
    return x*(g*env(time(len(x)/fs),.002,.011))[:,None]

def render(short):
    name='short' if short else 'all'
    x=automate(score(short),short)
    fx.rng=np.random.default_rng(423542)
    fx.mix=np.zeros_like(x)
    timeline(short)
    fx.mix[:]=sg.sosfilt(sg.butter(2,[32,16000],fs=fs,btype='bandpass',output='sos'),fx.mix,axis=0)
    fx.mix[at(1.32):at(1.6)]*=np.interp(time(.28),[0,.12,.28],[1,0,0])[:,None]
    print(name, 'FX peak',np.max(abs(fx.mix)),flush=True)
    if os.getenv('MIX_STEMS'):sf.write(tmp/(name+'-effects.wav'),fx.mix,fs,subtype='FLOAT')
    beat=x+fx.mix
    talk=beat.copy()
    u=time(1.23)
    vol=np.interp(u,[0,.24,.34,1.,1.20],[1,.40,.23,.24,1])
    talk[:len(u)]*=vol[:,None]
    talk[at(.27):at(.27)+len(line)]+=(line*.80)[:,None]
    for ch,lag in enumerate([.117,.150]):
        i=at(.27+lag)
        talk[i:i+len(line),ch]+=line*.085
    for version,m in [('beat',beat),('mambo',talk)]:
        m=master(m)
        print(name,version,len(m),np.max(np.abs(m)),10*np.log10(np.mean(m**2)),flush=True)
        sf.write(tmp/(name+'-'+version+'.wav'),m,fs,subtype='PCM_24')
if __name__=='__main__':
    render(True)
    render(False)
