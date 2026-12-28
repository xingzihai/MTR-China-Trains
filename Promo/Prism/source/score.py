"""PRISM • Recuts the local Sound instrumental on the 150 BPM grid.
Imports the original Shift train effects to keep the passby and the VO lock.
No network, outside samples or new speech. Run before the final picture mux.
"""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
import numpy as np
import soundfile as sf
from scipy import signal as sg
src=Path(__file__).resolve().parent
promo=src.parents[1]
tmp=Path(os.getenv("PRISM_TMP","/tmp/prism"))
tmp.mkdir(exist_ok=True,parents=True)
os.environ["SHIFT_TMP"]=str(tmp)
sys.path.insert(0,str(promo/'Shift/source'))
from mix import (score, bpmcut, automate, master, fx, at, time, db, env,
                 fs, timeline, line, sweep, horn, bump, sound, band, osc, drift,
                 texture, smooth, slam, inverter)

def filt(x,lo,hi,order=2):
    return sg.sosfiltfilt(sg.butter(order,[lo,hi],'band',fs=fs,output='sos'),x,axis=0)

def spot(x,start,stop):
    return x[at(start):at(stop)]

def splice(x,a,b,y,rise=.007,fall=.009):
    block=spot(x,a,b)
    t=time(b-a)
    block[:]+=env(t,rise,fall)[:,None]*(y-block)

def trim(x,a,b,g=0,rise=.032,fall=.014):
    splice(x,a,b,spot(x,a,b)*db(g),rise,fall)

def seam(x,a,b,w=.1,n=2,amount=.62):
    # A retrigger, either 1/2, 1/4 or 1/8 of a beat. It never shifts picture time.
    motif=filt(spot(x,a,a+w),116,12000)
    for i in range(n):
        idx=b+(i-n)*w
        p=i/max(1,n-1)
        y=motif.copy()
        y[:,i%2]*=.58
        y*=env(time(w),.002,.02)[:,None]
        splice(x,idx,idx+w,(1-amount)*spot(x,idx,idx+w)+(1.+.28*p)*amount*y,.003,.003)

def foreground(x,start,end,sources,level):
    q=filt(bpmcut(*sources),222,14300)
    sl=spot(x,start,end)
    sl+=q*level*env(time(end-start),.052,.04)[:,None]

def film(x,opening):
    a,b=2.,opening
    q=spot(x,a,b)
    m=filt(q.mean(axis=1),340,3700,3)
    m=np.tanh(2.1*m)
    wav=np.arange(len(m))+.4*np.sin(37*time(b-a))
    y=np.interp(wav,np.arange(len(m)),m)
    y=y[:,None]*.89+filt(q,32,290)*[.44,.44]+q*.093
    splice(x,a,b,y,.061,.011)
    trim(x,b-.14,b,-15,.088,.008)

def pixel(x,a):
    b=a+1.6
    q=spot(x,a,b).copy()
    high=filt(q,284,4600)
    # Six-bit stepped upper layer; full bandwidth dry transient underneath.
    crunch=np.round(high[::8]*48).repeat(8,axis=0)/48
    crunch=filt(crunch,155,8560)
    q=.34*q+filt(q,30,222)*.65+crunch*1.23
    splice(x,a,b,q,.024,.031)
    seam(x,a+.8,b-.139,.05,3,.82)
    trim(x,b-.124,b,-15,.038,.005)

def halftime(x,a,b):
    # One slowly evolving instrumental shadow across the painting. The strong
    # attacks remain on the two-beat pulse and dry taps land on the other beats.
    d=b-a
    glass=filt(bpmcut(53.2,53.2+d*.5),391,10960,3)
    glass=sg.resample_poly(glass,2,1,axis=0)
    for i in range(2):
        trail=sg.oaconvolve(glass[:,i],fx.rooms['tunnel'][:,i])
        glass[:,i]+=.22*trail[:len(glass)]
    q=spot(x,a,b).copy()
    t=time(d)
    e=np.mod(t+.004,.8)-.004
    pulse=np.exp(-np.maximum(e,0)*3.5)
    lift=smooth((t-d+.39)/.36)
    y=q*(.045+pulse*.64+lift*.29)[:,None]
    y+=glass*env(t,.095,.19)[:,None]*.34
    splice(x,a,b,y,.012,.047)
    trim(x,a-.185,a,-22,.067,.008)
    trim(x,b-.166,b,-21,.099,.013)

def closing(x,end,duration):
    # Cut to tabletop scale, air and relay sounds. Keep hard silence for
    # a fraction of a beat before the lever and bring back one last bar.
    cut=end+2.8
    lever=end+4.
    stamp=lever+1.6
    z=np.zeros((at(duration),2),np.float32)
    z[:at(cut)]=x[:at(cut)]
    trim(z,end+1.91,cut+.01,-4,.45,.042)
    q=spot(z,end+2.,cut)
    q*=smooth((len(q)-np.arange(len(q)))/at(.24))[:,None]
    t=time(lever-cut)
    echo=filt(bpmcut(64.4,65.6),340,6700)
    spot(z,cut,lever)[:]=echo*(env(t,.07,.27)*np.exp(-t*2.4)*.29)[:,None]
    spot(z,lever,stamp)[:]=bpmcut(64.,65.6)*.84
    trim(z,stamp-.135,stamp,-11,.087,.005)
    spot(z,stamp,stamp+1.6)[:]+=bpmcut(65.6,67.2)*.74
    # The end logo lingers longer than the printed ending on the source WAV.
    tail=filt(bpmcut(64.9,65.6),307,5280)
    for i in range(2):
        ir=fx.rooms['tunnel'][:,i]
        wet=sg.oaconvolve(tail[:,i],ir)
        n=min(len(wet),len(z)-at(stamp-.32))
        z[at(stamp-.32):at(stamp-.32)+n,i]+=wet[:n]*.27
    return z

def picture(short):
    values=(28.8,3.2,6.4,8.,11.2,13.6,15.6,17.2,18.8,20.4) if short else (71.2,3.6,11.6,38.8,50.4,53.2,54.8,57.6,59.6,62.8)
    duration,old,pix,dwg,ink,span,race,comic,burst,end=values
    x=automate(score(short),short)
    if not short:
        foreground(x,3.6,4.8,(32.4,33.6),.56)
        foreground(x,11.2,14.4,(35.2,38.4),.74)
        foreground(x,15.6,17.6,(37.2,39.2),.64)
        seam(x,7.6,8.4,.1,3,.86)
        trim(x,11.37,11.6,-16,.137,.007)
        seam(x,15.6,16.4,.05,4,.91)
        trim(x,19.25,19.6,-20,.19,.007)
        seam(x,21.6,22.8,.2,3,.53)
        trim(x,24.05,24.4,-10,.28,.008)
        trim(x,26.72,27.94,-4,.06,.23)
        trim(x,29.02,29.2,-18,.093,.007)
        trim(x,32.09,32.4,-20,.14,.015)
        trim(x,35.35,35.6,-12,.153,.019)
        seam(x,38,38.8,.1,3,.75)
        trim(x,41.8,42,-18,.09,.009)
        seam(x,44.8,45.80,.1,3,.72)
        trim(x,45.83,46,-16,.072,.007)
        trim(x,48.8,50.4,-2.9,.13,.068)
    else:
        seam(x,4.,4.8,.1,3,.68)
    film(x,old)
    pixel(x,pix)
    # Scan, paint, reflection, panels and the final pass.
    seam(x,dwg+.4,dwg+1.2,.1,2,.69)
    halftime(x,ink,span)
    seam(x,span+.4,race-.20,.1,3,.64)
    seam(x,span+.8,race-.084,.05,2,.77)
    trim(x,race-.103,race,-19,.038,.007)
    trim(x,comic-.14,comic,-12,.081,.005)
    twin=17.6 if short else 58.8
    seam(x,comic,twin-.1,.1,2,.8)
    trim(x,twin-.093,twin,-13,.022,.01)
    trim(x,burst-.144,burst,-14,.086,.005)
    trim(x,burst+.155,burst+.4,-27,.095,.005)
    # No edits to the original station silence or arriving maglev beat.
    if short:
        # The short cut skips a different number of source beats. Resolve
        # both edits with the same 430 hit and keep the logo catch unique.
        spot(x,end,end+2.8)[:]=bpmcut(62.8,65.6)*.758
    x=closing(x,end,duration)
    return values,x

def pressure(a,gain,pan):
    t=time(.43)
    low=osc(t,57+124*np.exp(-t*36))
    knock=band(t,85,193,2)
    snap=band(t,672,3308,2)
    body=.84*low*np.exp(-t*8)+.48*knock*np.exp(-t*24)+.49*snap*np.exp(-t*103)
    sound(a,body*env(t,.001,.09),gain,pan,'field',-17)

def cutter(a,gain,pan):
    t=time(.086)
    x=(.51*band(t,1817,7032)+.26*band(t,359,1081))*np.exp(-t*197)
    x+=.77*band(t,150,386)*np.exp(-t*70)
    sound(a,x*env(t,.00042,.01),gain,pan,'cab',-21)

def brush(a,d,level,side):
    # A moving cluster of soft high-frequency bristles.
    t=time(d)
    pan=np.tanh((t/d-.47)*6)*side
    x=band(t,1780,6400)*.6+band(t,481,1560)*.58+band(t,85,205)*.6
    e=env(t,d*.23,d*.72)*(1.+.25*drift(t,124))
    sound(a,x*e,level,pan,'field',-16)

def reel(end):
    t=time(end-2.)
    sound(2.,(.56*band(t,1033,8043)+.62*band(t,122,526))*env(t,.008,.045),-38,.17)
    for i in range(round((end-2.)*18)):
        cutter(2.+i/18,-32+(i%4==0)*6,(1 if i%2==0 else -1)*.24)
    cutter(end-.109,-23,.42)
    pressure(end,-19,.1)

def scanner(a,duration):
    for i,s in enumerate([0,duration-.43]):
        t=time(.43)
        f=185+1933*(t/.43)**2
        if i:f=f[::-1]
        p=np.tanh((t/.43-.5)*4.)*(-1 if i else 1)
        x=osc(t,f)+.34*osc(t,2*f)+.44*band(t,1110,4480)
        sound(a+s,x*env(t,.074,.093),-29,p,'tunnel',-17)
    for i in range(round(duration/.4)):
        cutter(a+i*.4,-25,-.16 if i%2 else .16)
        if i%4==3:
            cutter(a+i*.4+.1,-31,-.49)
            cutter(a+i*.4+.2,-25,.49)

def arcade(a):
    for i,(o,h) in enumerate([(0,1190),(.2,594),(.6,904),(.8,1357),(1.2,711),(1.3,1512)]):
        # Short bit-shifted zap effects. Timing follows the extra panel cuts.
        t=time(.088)
        u=np.floor(t*126)/126
        z=np.sign(osc(t,h*(1.-u*7.3)))+.28*band(t,3600,7000)
        sound(a+o,z*env(t,.003,.036),-31,(-1)**i*.54)
    slam(a,-3)
def ornament(short,values):
    duration,old,pix,dwg,ink,span,race,comic,burst,end=values
    # Cold open, three changes of material below the spoken cue.
    for t,p,g in [(.4,-.67,-23),(.8,.67,-22),(1.2,0,-17)]:
        cutter(t,g,p)
        cutter(t+.034,g-5,p*.8)
    pressure(1.2,-19,0)
    reel(old)
    arcade(pix)
    scanner(dwg,1.6 if short else 3.2)
    if not short:
        pressure(8.4,-21,.29)
        pressure(19.6,-18,-.11)
        for i in range(4):
            cutter(20.4+i*.2,-24,(-1)**i*.52)
        pressure(24.4,-22,.18)
        fx.doors(26.8,27.6,-23)
        # Rubber blade squeak just before the rain, crossing to the exterior.
        t=time(.48)
        pitch=240+134*np.sin(np.pi*t/.48)+12*drift(t,52)
        x=.73*osc(t,pitch)+.26*osc(t,2*pitch)+band(t,410,1970)*.61
        sound(32.16,x*env(t,.115,.13),-28,-.74+1.48*t/.48,'cab',-20)
        brush(32.25,.44,-29,1)
        cutter(32.4,-19,.13)
        pressure(35.6,-19,.05)
        brush(35.51,.69,-30,-1)
        for t in [45.50,45.60,45.70]:cutter(t,-22,-.12)
    # The brush strokes and wood/steel contacts make slow time legible.
    for i in range(round((span-ink)/.4)):
        a=ink+i*.4
        side=(-1.)**i
        cutter(a,-18 if i%2 else -25,side*.23)
        if i%2==0:
            brush(a+.008,.52,-27 if i==0 else -30,side*.9)
    fx.bell(ink,-29)
    fx.horn(ink+.62,.44,-31,-.43,True)
    sweep(span-.7,1.,-26,1,.3)
    pressure(span,-18,.07)
    for i,dt in enumerate([-.7,-.5,-.4,-.3,-.2,-.15]):
        cutter(race+dt,-26+i*.93,(-1)**i*.42)
    slam(race,-3.3)
    pressure(comic,-19,-.25)
    # Panel slap in the stereo field, then both sides line up simultaneously.
    twin=17.6 if short else 58.8
    for i,t in enumerate([comic+.2,twin-.1,twin,twin+.2,burst,burst+.1]):
        cutter(t,-21,(-1)**i*.76)
    pressure(twin,-19,.29)
    cutter(twin,-20,-.6)
    brush(burst-.24,.36,-26,.84)
    pressure(burst,-18,.2)
    sweep(burst+.13,.52,-21,-1,.37)
    slam(burst+.4,-.9)
    # Shift from enormous-scale rails to a tiny desktop circuit.
    lever=end+4
    reveal=end+2.8
    stamp=end+5.6
    sweep(end+1.67,1.36,-29,-1,.24)
    texture(end+2.55,1.52,-37,'cabin',.33,.22)
    bump(reveal,-23,-.24,'cab',.42)
    for i in range(4):
        cutter(reveal+i*.2,-29-i,.15+.11*i)
    # Acoustically, a small lever has a pivot catch and a larger stop.
    cutter(lever-.17,-24,.44)
    bump(lever-.07,-20,.33,'cab',.26)
    # A dry wooden ratchet moves downstage before the metal contacts close.
    t=time(.094)
    pivot=(.7*osc(t,954)+.49*osc(t,545)+.27*osc(t,1638)+.26*band(t,970,2890))*np.exp(-t*71)
    sound(lever-.108,pivot*env(t,.0011,.019),-22,.4,'cab',-18)
    sound(lever-.061,pivot*env(t,.0011,.019),-20,.32,'cab',-18)
    bump(lever,-16,.2,'cab',.46)
    cutter(lever+.003,-17,.23)
    cutter(lever+.052,-24,.37)
    pressure(lever+.011,-18,0.)
    inverter(lever+.014,1.51,-28,114,534,.31,.18,.19)
    for i in range(8):
        cutter(lever+.2*i,-28+3*(i%2==0),-.71+.195*i)
    brush(lever+.17,1.06,-30,-.83)
    sweep(stamp-.51,.84,-27,-.8,.14)
    slam(stamp,-2.1)
    texture(stamp,duration-stamp,-37,'wind',.14,1.5)
    horn(stamp+.13,.35,-28,-.38,True)
    fx.bell(stamp+.013,-31)

def output(short):
    name='short' if short else 'all'
    vals,x=picture(short)
    fx.rng=np.random.default_rng(423542)
    fx.mix=np.zeros_like(x)
    # Reuse the project’s own synthesized train stems.
    timeline(short)
    fx.mix[at(1.32):at(1.6)]*=np.interp(time(.28),[0,.12,.28],[1,0,0])[:,None]
    end=vals[-1]
    fx.mix[at(end+1.61):]*=np.interp(time(6.79),[0,.43,.58],[1,.5,.18])[:,None]
    ornament(short,vals)
    fx.mix[:]=sg.sosfilt(sg.butter(2,[32,16000],fs=fs,btype='bandpass',output='sos'),fx.mix,axis=0)
    bed=(x+fx.mix)*db(1.05)
    talk=bed.copy()
    vol=np.interp(time(1.23),[0,.24,.34,1.,1.2],[1,.64,.32,.32,1])
    talk[:len(vol)]*=vol[:,None]
    talk[at(.27):at(.27)+len(line)]+=(line*.81)[:,None]
    for ch,lag in enumerate([.117,.15]):
        q=at(.27+lag)
        talk[q:q+len(line),ch]+=line*.09
    for label,y in [('beat',bed),('mambo',talk)]:
        z=master(y)
        print(name,label,z.shape,np.max(np.abs(z)),10*np.log10(np.mean(z**2)),flush=True)
        sf.write(tmp/f'{name}-{label}.wav',z,fs,subtype='PCM_24')

if __name__=='__main__':
    for version in (sys.argv[1:] or ['short','all']):output(version=='short')
