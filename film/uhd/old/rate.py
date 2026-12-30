import subprocess as sp
from pathlib import Path
import numpy as np
def packets(path):
 return list(map(int,sp.check_output(['ffprobe','-v','error','-show_packets','-select_streams','v:0','-show_entries','packet=size','-of','csv=p=0',path]).splitlines()))
def scan(path):
 lens=np.asarray(packets(path),dtype='f8')*8e-6
 rate=np.convolve(lens,np.ones(60),mode='valid')
 print(path, 'avg %.1fMbps peak1s %.1f @%d peakIDR %.1f Mbits' % (60*lens.mean(),rate.max(),rate.argmax(),lens.max()))
 return lens
if __name__=='__main__':
 for fn in sorted(Path('bands').glob('*.json')): scan(fn.with_suffix('.hevc'))
