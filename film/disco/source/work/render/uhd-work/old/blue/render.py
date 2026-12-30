# SPDX-License-Identifier: AGPL-3.0-only
"""Reshoot the 8 scanned train plates in native UHD on the 170 edit."""
from pathlib import Path
import os,sys,time,subprocess as sp,ctypes as ct
from PIL import Image
from filmclock import shot
import numpy as np
root=Path.cwd()
d=Path(__file__).resolve().parent
p=root/'Promo/Prism/source'
source=p.parent/'Atlas/source/trace'
v=root/'Promo/Velocity/source'
sh=root/'Promo/Shift/source'
os.environ.update(OMP_NUM_THREADS='4',THREADS='4',VELOCITY_TMP=str(d),SHIFT_TMP=str(d),PRISM_COVER_SKY=str(d/'sky.png'),ZOOM='2')
cover=(root/'film/cover/blue/blue.py').read_text()
# Preserve the original material-derived signs and skip the single-model label retouch.
cover=cover[:cover.index('    # Sample the illuminated')]+cover[cover.index('    (tr / "lens.cpp")'):]
cover=cover.replace('tr = d / str(S)','tr = d')
exec(cover[:cover.index('def capture():')])
def build():
 lens()
 s=(source/'glaze.cpp').read_text()
 s=s.replace('#include "draft.cpp"','#include "glass.cpp"')
 s=s.replace('X=2432, Y=1120','X=4864, Y=2240')
 s=s.replace('clamp(x+256','clamp((x+256)*2+.5f').replace('clamp(y,','clamp(y*2+.5f,')
 s=s.replace('for(int j=0;j<H;j++){','#pragma omp parallel for num_threads(4) schedule(static)\n for(int sy=0;sy<H;sy++){\n  float j=(sy+.5f)*.5f-.5f;')
 s=s.replace('for(int i=0;i<W;i++){','for(int sx=0;sx<W;sx++){\n   float i=(sx+.5f)*.5f-.5f;')
 s=s.replace('(j*W+i)*4','(sy*W+sx)*4').replace('(i+row)%64<1||j%64<1','(sx+2*row)%128<2||sy%128<2')
 s=s.replace('rand2(i+row,j)','rand2(sx+row,sy)')
 (d/'glaze.cpp').write_text(s)
 sp.run('g++ -O3 -ffast-math -fopenmp -march=native -std=c++17 -shared -fPIC'.split()+[str(d/'glaze.cpp'),'-o',str(d/'glaze.so')],check=True)
def section(path,start,end):
 s=path.read_text()
 return s[s.index(start):s.index(end,s.index(start))]
def context():
 a=(v/'cut.py').read_text().split('def mark(')[0]
 a=a.replace("assert len(catalog)==154","catalog={k:c for k,c in catalog.items() if 'note2' in c};assert len(catalog)==154")
 a=a.replace('W,H=1920,1080','W,H=3840,2160').replace("str(tmp/'frame.so')","str(tmp/'lens.so')").replace("src/'sky.png'","Path(os.environ['PRISM_COVER_SKY'])")
 ns=dict(__name__='blue',__file__=str(v/'cut.py'),P=d,D=d)
 exec(a,ns)
 b=section(sh/'timeline.py','def detail(','def csvs')
 b+=section(sh/'travel.py','lens=ct.','def gradient(')
 b+=section(sh/'travel.py','def frame(','def optic(')
 b+=section(p/'prism.py','stub=ct.','def cap(').replace('z,r,x,y,alpha,nt','z,r,2*x+.5,2*y+.5,alpha,nt')
 b+=section(p/'prism.py','def scanner(','def plan_lines(')
 b+="\nds=ct.CDLL(str(P/'glaze.so'))\n"
 b+=section(source/'etch.py','ds.engrave.argtypes=',"def run(v):").replace('ds.reveal.argtypes=[imptr,imptr,ct.c_float]','').replace('ds.reveal.restype=','').replace('travel.frame(','frame(').replace("stamp(v,'trace',t,lo,lo+count,True)",'')
 b=b.replace('1120,2432,4','2240,4864,4').replace('2432,1120,sk.Color','4864,2240,sk.Color').replace('v.translate(256,0)','v.scale(2,2);v.translate(256,0)').replace('cf.translate(-256,0)','cf.resetMatrix()').replace('Blur(6.,6.)','Blur(12.,12.)')
 # Continuous source time drives the dolly, projection, scan, glints and zoom.
 # Cast only the sheet index, integer grain/grid row and the unused mode-0
 # frame-number argument of the glass shader.
 for old,new in [('(i-96)//24','int((i-96)//24)'),('16),n*3)','16),round(n*3))'),('optic(0,n,count,','optic(0,int(n),count,')]:
  assert b.count(old)==1,old
  b=b.replace(old,new)
 exec(b,ns)
 return ns
def main():
 if not (d/'glaze.so').is_file() or '--rebuild' in sys.argv:build()
 ns=context()
 ids='fs2 km1 cq1 df4b sx1 df8b csm jh1'.split()
 ns['preview']=True
 start=time.monotonic()
 previous=None
 for index,k in enumerate(ids):
  samples=list(shot(k))
  assert samples and samples[0]==(0,0) and 0<=samples[-1][1]<24
  sample=min(samples,key=lambda x:abs(x[1]-16))[0]
  for j,local in samples:
   n=24*index+local
   assert ns['detail']('all',2328+n)[0]==k
   if '--test' in sys.argv and j!=sample:continue
   out=d/'frames'/k/f'{j:03d}.png'
   out.parent.mkdir(exist_ok=True)
   if out.is_file() and '--force' not in sys.argv:continue
   ns['preview']=previous!=k
   previous=k
   rendered=ns['render']('all',n)
   assert rendered==k
   im=Image.frombuffer('RGBA',(3840,2160),ns['pix'],'raw','BGRA',0,1).convert('RGB')
   import fastpr;fastpr.image(out.with_suffix('.temp'),im)
   out.with_suffix('.temp').replace(out)
   if j in (0,sample,len(samples)-1):print(k,j,round(n,4),'%.1fs'%(time.monotonic()-start),flush=True)
if __name__=='__main__':main()
