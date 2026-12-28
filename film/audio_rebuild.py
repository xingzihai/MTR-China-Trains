#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Rebuild the instrumental 170/64 edits from the published mix sessions.
Adapted from the Legato pre-master and Island sound edit by xingzihai.
No network, synthetic speech, FFmpeg, or workstation cache required.
"""
import argparse
import hashlib
import importlib.util
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import ndimage, signal

FS=48000
EXPECTED={
    'all': '82029e5386eb792727cb4333fddba100fa7f5bb1c0454e8ac04f7decc474b986',
    'short': '0f144fca4be21c73312c3b69c1f16165e56ea9c16d196cf23100480bd3dadc38',
}

def at(sec):return round(sec*FS)
def gain(db):return 10.**(db/20)
def clip(name,start,duration):
    path=ROOT/(name+'.wav')
    a,sr=sf.read(path,start=at(start),frames=at(duration),dtype='float32')
    if sr!=FS or a.shape!=(at(duration),2):
        raise ValueError(f'Unexpected sample format or duration in {path}')
    return a
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def env(t,pts):
    times,levels=np.asarray(pts).T
    i=np.clip(np.searchsorted(times,t)-1,0,len(times)-2)
    f=smooth((t-times[i])/(times[i+1]-times[i]))
    return ((1-f)*levels[i]+f*levels[i+1]).astype('f')[:,None]
def linked_gain(z):
    peak=ndimage.maximum_filter1d(np.max(np.abs(z),axis=1),size=at(.039))
    attenuation=np.minimum(1.,gain(-2.2)/np.maximum(1e-7,peak))
    return ndimage.uniform_filter1d(attenuation,size=at(.028))[:,None]
def meter(z):
    hf=signal.sosfilt(signal.butter(2,[1500,14320],output='sos',btype='bandpass',fs=FS).astype('f'),z.mean(1))
    return np.mean(hf.reshape(-1,48)**2,axis=1)
def check_hits(z,marks):
    strength=meter(z)
    return [int(np.argmax(strength[a-30:a+31])-30) for a in marks]
H=.16
def interlude():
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
    return y,z

def published_master(edit,oldlen):
    # The previous film applied this same 13.6 s correction to both short
    # prints after source mastering and immediately before the final encode.
    master=clip(edit+'-music',0,oldlen)
    if edit=='short':
        pos=at(13.6)
        fx=clip('short-fx',13.6-.009,.027)
        wt=.37*np.exp(-.5*((np.arange(-432,864)-110)/199.)**2)
        buf=master[pos-432:pos+864]
        buf+=fx*wt[:,None]
        buf[:]=np.floor(buf*8388608)/8388608
    return master

def mastered_bed(edit, duration):
    """Apply the original stereo-linked premix gain to the music bus."""
    # Re-create only the gain envelope, so any residual quantisation error
    # stays in the effects stem and both parts sum to the delivered master.
    mix=clip(edit+'-premix',0,duration)
    fx=clip(edit+'-fx',0,duration)
    marks=range(1600,63200 if edit=='all' else 20800,400)
    pulse=np.ones(at(.025),'f')
    pulse[at(.006):]=smooth(np.linspace(1,0,at(.019),dtype='f'))
    for _ in range(4):
        offsets=check_hits(mix,marks)
        if max(map(abs,offsets))<=6:
            break
        for i,delta in enumerate(offsets):
            if abs(delta)>6:
                a=at(1.6+.4*i)
                mix[a:a+len(pulse)]+=fx[a:a+len(pulse)]*(.33*pulse)[:,None]
    # Calibrated from the original loudness pass at -14.7 LUFS.
    trim=gain(-1.10 if edit=='all' else -.90)
    peak=ndimage.maximum_filter1d(np.max(abs(mix*trim),axis=1),
                                   size=at(.035),mode='nearest')
    red=np.minimum(1.,gain(-2.2)/np.maximum(peak,1e-8))
    g=ndimage.uniform_filter1d(red,size=at(.027),mode='nearest')
    g[:at(.002)]*=smooth(np.linspace(0,1,at(.002),dtype='f'))
    g[-at(.035):]*=smooth(np.linspace(1,0,at(.035),dtype='f'))
    return clip(edit+'-bed',0,duration)*trim*g[:,None]


def join_cue(cue,ring):
    # The leading contact is exposed before the downbeat. A shorter second
    # crossfade restores the existing lead-in to the chase.
    n=at(H)
    shape=smooth(np.arange(n,dtype='f')/at(H-.018))[:,None]
    cue[:n]=ring*np.sqrt(1-shape)+cue[:n]*np.sqrt(shape)
    u=smooth((np.arange(n,dtype='f')-at(H-.099))/at(.095))[:,None]
    cue[-n:]=ring*np.sqrt(u)+cue[-n:]*np.sqrt(1-u)
    return cue


def make(edit,parts,strict):
    enter,oldlen,count=(54.8,71.2,170) if edit=='all' else (15.6,28.8,64)
    a,b=at(enter-H),at(enter)
    cue,score=interlude()
    main=published_master(edit,oldlen)
    cue=join_cue(cue,main[a:b])
    curve=linked_gain(cue)
    mixed=np.concatenate((main[:a],cue*curve,main[b:]))
    path=DEST/(edit+'-music.wav')
    sf.write(path,mixed,FS,subtype='PCM_24')
    result,sr=sf.read(path,dtype='float32')
    if sr!=FS or result.shape!=(at(oldlen+6.4),2) or not np.isfinite(result).all():
        raise ValueError(f'Master validation failed for {edit}')
    marks=[1600+400*i for i in range(count)]
    offsets=check_hits(result,marks)
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    same=sha==EXPECTED[edit]
    print(f'{path.name}  {len(result)/FS:.1f} s, {count} cuts, '
          f'max timing offset {max(map(abs,offsets))} ms, '
          f'peak {20*np.log10(np.max(abs(result))):.2f} dBFS')
    print(f'SHA-256 {sha}  '+('matches release' if same else 'different render'))
    if strict and not same:
        raise ValueError('WAV differs from the reference. Check source stems and package versions.')
    if parts:
        bed=mastered_bed(edit,oldlen)
        music=join_cue(score,bed[a:b])
        bed=np.concatenate((bed[:a],music*curve,bed[b:]))
        residual=result-bed
        sf.write(DEST/(edit+'-score.wav'),bed,FS,subtype='FLOAT')
        sf.write(DEST/(edit+'-fx.wav'),residual,FS,subtype='FLOAT')
        error=float(np.max(np.abs(result-(bed+residual))))
        print(f'Score + effects residual vs PCM master, peak error {error:.3g}')
        if error>2e-7:
            raise ValueError('Stem sum check failed')


def print_foley(folder):
    # Render isolated sound-design examples using the project's own DSP.
    path=Path(__file__).resolve().parents[1]/'Promo/source/effects.py'
    spec=importlib.util.spec_from_file_location('foley',path)
    fx=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fx)
    folder.mkdir(parents=True,exist_ok=True)
    cues=[
        ('01-bell',4.4,lambda: fx.bell(.05,-14)),
        ('02-horn',3.0,lambda: fx.horn(.05,.55,-18)),
        ('03-doors',3.8,lambda: fx.doors(.05,1.78,-18)),
        ('04-brake',3.8,lambda: fx.brake(.05,2.1,-18)),
        ('05-air',2.6,lambda: fx.hiss(.05,.94,-18)),
        ('06-drive',4.0,lambda: fx.inverter(.05,3.1,-18,128,305)),
        ('07-lever',1.35,lambda: fx.bump(.05,-18)),
        ('08-wheel-joints',4.8,lambda: fx.bogies(.05,2.9,80/3.6,-18)),
        ('09-pass',3.6,lambda: fx.sweep(.05,1.84,-18)),
        ('10-saloon',6,lambda: fx.texture(.05,5.75,-18,'cabin')),
        ('11-street',6,lambda: fx.texture(.05,5.75,-18,'street')),
        ('12-wind',6,lambda: fx.texture(.05,5.75,-18,'wind')),
    ]
    for i,(name,duration,render) in enumerate(cues):
        fx.rng=np.random.default_rng(2461325+i)
        fx.mix=np.zeros((at(duration),2),'f')
        render()
        samples=fx.mix
        samples[-at(.05):]*=np.linspace(1,0,at(.05),dtype='f')[:,None]
        samples*=gain(-6)/np.max(abs(samples))
        sf.write(folder/(name+'.wav'),samples,FS,subtype='PCM_24')
    print(f'{len(cues)} isolated effects in {folder}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=Path(__file__).resolve().parents[1],
                   help='Unpacked audio archive containing stems/legato')
    p.add_argument('--out',type=Path,required=True,help='Directory for new masters')
    p.add_argument('--edit',choices=['all','short','both'],default='both')
    p.add_argument('--parts',action='store_true',help='Also print separate score and effect buses')
    p.add_argument('--sfx',action='store_true',help='Print 12 standalone foley examples in sfx/')
    p.add_argument('--strict',action='store_true',help='Require byte-identical reference WAV files')
    args=p.parse_args()
    ROOT=(args.input/'stems/legato').resolve()
    DEST=args.out.resolve()
    if DEST==ROOT:
        p.error('Choose a separate output directory to preserve the source stems')
    DEST.mkdir(exist_ok=True,parents=True)
    for edit in ('all','short') if args.edit=='both' else (args.edit,):
        make(edit,args.parts,args.strict)
    if args.sfx:
        print_foley(DEST/'sfx')
