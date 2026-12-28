"""Check master length, audio identity outside the new cue, attack and continuity."""
from pathlib import Path
import subprocess as sp
from hashlib import sha256
import re
from make import *
def loud(p):
    msg=sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-threads','1','-i',p,'-filter_threads','1','-af','ebur128=peak=true','-f','null','-'],check=True,stdout=sp.DEVNULL,stderr=sp.PIPE,text=True).stderr
    s=msg.rsplit('Summary:',1)[1]
    return [float(re.search(tag+r'\s*([-\d.]+)',s)[1]) for tag in ['I:','Peak:']]
def valleys(y,count):
    e=np.mean(y.reshape((-1,960))**2,axis=1)
    p=np.cumsum(np.r_[0.,e.astype('float64')])
    def level(t,n):return 10*np.log10(1e-14+(p[t+n]-p[t])/n)
    i=np.arange(160,round((1.6+.4*(count-2))*100))
    dips=np.minimum(level(i-15,15),level(i+5,15))-level(i,5)
    return list(i[dips>=8]/100)
def aac(p):
    enc=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',p,'-filter_threads','1','-c:a','aac','-b:a','320k','-f','adts','-'])
    pcm=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-f','aac','-i','-','-filter_threads','1','-f','f32le','-'],input=enc)
    return np.frombuffer(pcm,dtype='<f').reshape(-1,2)[1024:1024+sf.info(p).frames]
def verify(edit,lang):
    enter,oldlen,count=(54.8,71.2,170) if edit=='all' else (15.6,28.8,64)
    base=edit+'-'+lang
    path=DEST/(base+'.wav')
    info=sf.info(path)
    assert (info.subtype,info.channels,info.samplerate,info.frames)==('PCM_24',2,FS,at(oldlen+6.4))
    x=published_master(edit,lang,oldlen)
    z=sf.read(path,dtype='float32')[0]
    assert np.array_equal(z[:at(enter-H)],x[:at(enter-H)])
    assert np.array_equal(z[at(enter+6.4):],x[at(enter):])
    print(path.name,info.frames,'samples/channel',sha256(path.read_bytes()).hexdigest())
    print('  previous pre-encode PCM identical before %.2f and after %.2f s'%(enter-H,enter+6.4))
    del x
    l,tp=loud(path)
    print('  %.1f LUFS / %.1f dBTP'%(l,tp))
    assert -15.3<l<-14.0 and tp<-1.0
    for lab,tr in [('PCM',z),('AAC 320',aac(path))]:
        marks=[1600+400*i for i in range(count)]
        deltas=check_hits(tr,marks)
        err=max(map(abs,deltas))
        lo=round((enter-1.6)/.4)
        mr=deltas[lo:lo+16]
        holes=valleys(tr,count)
        print(' ',lab,'frames',count,'max err',err,'ms / inserted',max(map(abs,mr)),'ms / valleys',holes)
        assert err<12 and not holes
    print(flush=True)
for edit in sys.argv[1:] or ['all','short']:
    for lang in ['music','voice']:verify(edit,lang)
