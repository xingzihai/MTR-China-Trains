"""Insert a continuous four-bar cue in the two existing 150 BPM masters.

Only previously printed project stems are read. Set LEGATO_TMP to the previous
master directory and ISLAND_SOUND to the new wave directory.
"""
from pathlib import Path
import os, sys
import numpy as np
from scipy import signal, ndimage
import soundfile as sf

ROOT=Path(os.environ.get('LEGATO_TMP','/tmp/patlas/legato'))
DEST=Path(os.environ.get('ISLAND_SOUND','/tmp/isle/sound'))
FS=48000

def at(sec):return round(sec*FS)
def gain(db):return 10.**(db/20)
def clip(name,start,duration):
    path=ROOT/(name+'.wav')
    a,sr=sf.read(path,start=at(start),frames=at(duration),dtype='float32')
    assert sr==FS and a.shape==(at(duration),2)
    return a
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def env(t,pts):
    times,levels=np.asarray(pts).T
    i=np.clip(np.searchsorted(times,t)-1,0,len(times)-2)
    f=smooth((t-times[i])/(times[i+1]-times[i]))
    return ((1-f)*levels[i]+f*levels[i+1]).astype('f')[:,None]
def limit(z):
    peak=ndimage.maximum_filter1d(np.max(np.abs(z),axis=1),size=at(.039))
    attenuation=np.minimum(1.,gain(-2.2)/np.maximum(1e-7,peak))
    return z*ndimage.uniform_filter1d(attenuation,size=at(.028))[:,None]
def meter(z):
    hf=signal.sosfilt(signal.butter(2,[1500,14320],output='sos',btype='bandpass',fs=FS).astype('f'),z.mean(1))
    return np.mean(hf.reshape(-1,48)**2,axis=1)
def check_hits(z,marks):
    strength=meter(z)
    return [int(np.argmax(strength[a-30:a+31])-30) for a in marks]
H=.16
def interlude(edit):
    # The climbing phrase is carried unbroken through all 16 beats.
    t=np.arange(-at(H),at(6.4),dtype='f')/FS
    z=clip('all-bed',4.8-H,6.4+H)
    z*=gain(env(t,[(0,-1.53),(1.59,-1.12),(2.96,-.68),(3.7,-.22),(4.52,-.37),(4.9,-.21),(5.8,.08),(6.11,-1.18),(6.4,-1.82)]))
    # Clearer and wider on the high-speed railway than in the metro tunnel.
    low=signal.sosfiltfilt(signal.butter(2,1720,fs=FS,output='sos').astype('f'),z,axis=0)
    z+=(low-z)*env(t,[(0,.06),(.86,.017),(1.95,.29),(2.46,.24),(3.16,0)])
    side=(z[:,0]-z[:,1])*.5
    z+=np.stack([side,-side],axis=1)*env(t,[(0,-.18),(1.55,0),(2.22,-.24),(3.17,-.04),(5.22,.12),(6.4,.12)])
    effects=np.zeros_like(z)
    # Tram bell / rubber-tyred viaduct / rail joints / pressure and acceleration.
    # Cut before the attack, so no wheel or train transition loses its downbeat.
    for i,(start,level) in enumerate(((1.60,-3.4),(16.40,-4.85),(42.,-3.8),(58.40,-4.1))):
        a=i*1.6
        pre=H if i==0 else .12
        b=a+1.6
        fx=clip('all-fx',start-pre,1.6+pre)
        ftime=t[at(a+H-pre):at(H+b)]
        if i:
            rise=smooth((ftime-a+pre)/(pre-.021))
            fx*=np.sqrt(rise)[:,None]
        if i!=3:
            fall=smooth((ftime-b+.12)/.099)
            fx*=np.sqrt(1-fall)[:,None]
        effects[at(a+H-pre):at(H+b)]+=fx*gain(level)
    y=z+effects
    # If an existing snare crest dominates a contact in a 60 ms neighbourhood,
    # lift only the existing foley transient in both channels.
    ticks=[round((H+i*.4)*1000) for i in range(16)]
    for n in range(4):
        err=check_hits(y,ticks)
        if max(map(abs,err))<=5:break
        for j,delta in enumerate(err):
            if abs(delta)<=5:continue
            a=at(H+.4*j);b=a+at(.03)
            p=smooth(np.linspace(1.28,0,b-a,dtype='f'))
            y[a:b]+=effects[a:b]*(.33*p)[:,None]
    return y
def published_master(edit,lang,oldlen):
    # The previous film applied this same 13.6 s correction to both short
    # prints after source mastering and immediately before the final encode.
    master=clip(edit+'-'+lang,0,oldlen)
    if edit=='short':
        pos=at(13.6)
        fx=clip('short-fx',13.6-.009,.027)
        wt=.37*np.exp(-.5*((np.arange(-432,864)-110)/199.)**2)
        buf=master[pos-432:pos+864]
        buf+=fx*wt[:,None]
        buf[:]=np.floor(buf*8388608)/8388608
    return master
def make(edit):
    enter,oldlen,count=(54.8,71.2,170) if edit=='all' else (15.6,28.8,64)
    x=interlude(edit)
    N=at(H)
    # Overlap the new cue with the existing lead-in on both sides. The leading
    # rail transients stay at full level and all earlier/later samples match.
    ring=clip(edit+'-music',enter-H,H)
    shape=smooth(np.arange(N,dtype='f')/at(H-.018))[:,None]
    x[:N]=ring*np.sqrt(1-shape)+x[:N]*np.sqrt(shape)
    # Hold the musical tail through the interval before the existing chase hit.
    # A shorter second crossfade avoids exposing the previous lead-in twice.
    u=smooth((np.arange(N,dtype="f")-at(H-.099))/at(.095))[:,None]
    x[-N:]=ring*np.sqrt(u)+x[-N:]*np.sqrt(1-u)
    x=limit(x)
    for lang in ('music','voice'):
        base=edit+'-'+lang
        master=published_master(edit,lang,oldlen)
        y=np.concatenate((master[:at(enter-H)],x,master[at(enter):]))
        assert y.shape==(at(oldlen+6.4),2)
        dst=DEST/(base+'.wav')
        sf.write(dst,y,FS,subtype='PCM_24')
        z,sr=sf.read(dst,dtype='float32')
        assert sr==FS and np.all(np.isfinite(z))
        assert np.array_equal(master[:at(enter-H)],z[:at(enter-H)])
        assert np.array_equal(master[at(enter):],z[at(enter+6.4):])
        marks=[1600+400*i for i in range(count)]
        deltas=check_hits(z,marks)
        print(base,'s %.1f'%(len(z)/FS), 'max ms',max(map(abs,deltas)),'insert',deltas[round((enter-1.6)/.4)-1:round((enter-1.6)/.4)+17], 'sample peak %.2f'%(20*np.log10(abs(z).max())),flush=True)
        del master,y,z
if __name__=='__main__':
    DEST.mkdir(exist_ok=True,parents=True)
    assert ROOT.resolve()!=DEST.resolve()
    for edit in sys.argv[1:] or ['all','short']:make(edit)
