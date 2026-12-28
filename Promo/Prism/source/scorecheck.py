"""Measure the 48 kHz masters and check the beat map against the transient peaks."""
from pathlib import Path
import os, re, subprocess
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np
from scipy import signal
import soundfile as sf

tmp=Path(os.getenv('PRISM_TMP','/tmp/prism'))
print('WAV master / 48 kHz 24-bit stereo · EBU R128 · onset times in ms')
for version,count,frames in [('short',48,1728),('all',154,4272)]:
    clean=None
    for label in ['beat','mambo']:
        path=tmp/(version+'-'+label+'.wav')
        w,sr=sf.read(path,dtype='float32')
        assert sr==48000 and w.shape==(frames*800,2)
        assert sf.info(path).subtype=='PCM_24'
        assert abs(w).max()<.9
        if label=='beat':
            clean=w[72000:].copy()
        else:
            assert np.array_equal(clean,w[72000:])
        # 1 ms energy windows of the percussive band within +/-30 ms of each swap.
        sos=signal.butter(2,[1500,14320],fs=sr,btype='band',output='sos')
        y=signal.sosfilt(sos,w.mean(axis=1))
        energy=np.mean(y.reshape(-1,48)**2,axis=1)
        delta=[np.argmax(energy[i-30:i+31])-30 for i in range(1600,1600+count*400,400)]
        outliers=[(round(1.6+i*.4,2),int(v)) for i,v in enumerate(delta) if abs(v)>6]
        if outliers:print(outliers)
        report=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-threads','1','-i',str(path),
           '-filter_threads','1','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True,text=True)
        summary=report.stderr.split('Summary:')[-1]
        lufs=re.search(r'I:\s*([-.\d]+) LUFS',summary)[1]
        dbtp=re.search(r'Peak:\s*([-.\d]+) dBFS',summary)[1]
        print(f'{path.name:16s} {len(w):7d} samples | {lufs} LUFS | {dbtp} dBTP | {count:3d} beats | min/med/max {min(delta)}/{np.median(delta):.1f}/{max(delta)} ms',flush=True)
        assert float(dbtp) < -1 and max(map(abs,delta)) < 16
print('The VO and music-only versions match sample-for-sample from 1.500 s onward.')
