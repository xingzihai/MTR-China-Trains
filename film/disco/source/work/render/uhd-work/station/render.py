# SPDX-License-Identifier: AGPL-3.0-only
"""Render 4K station frames using the production geometry and Chengdu 3 split camera."""
from pathlib import Path
import sys,os,time,csv,ctypes as ct,functools,types
import skia as sk
import numpy as np
from PIL import Image
from math import sin
from functools import lru_cache
import fastpng
import retime
from door_clock import plate_index
import architecture
d=Path(__file__).resolve().parent
job=Path('Promo/Prism/Focus/source/platform')
prism=Path('Promo/Prism/source/prism.py').read_text()
hall=(job/'hall.py').read_text()
cut=Path('Promo/Velocity/source/cut.py').read_text()
rows=list(csv.reader((job/'routes.tsv').open(),delimiter='\t'))
keys,stops,refs,descriptions=zip(*rows)
with Path('Promo/Shift/逐拍表.tsv').open(encoding='utf-8-sig') as f:
 sheet=list(csv.reader(f,delimiter='\t'))[1:]
assert list(keys)==[r[-1] for r in sheet[61:77]]
assert list(keys[:8])==[r['key'] for r in list(csv.DictReader(Path('film/edit/170.tsv').open(),delimiter='\t'))[66:74]]
speeds=[int(r[5]) for r in sheet]
catalog={r[-1]:{'speed':int(r[5])} for r in sheet}
def detail(ver,n):
 p=int((n-96)//24)
 return sheet[p][-1],21.25+sum(speeds[:p])/9+speeds[p]*(n%24)/216,p,(n%24)/24
W,H=1920,1080
ICE='#56F6FF';PAPER='#F5F9FD';SHADE='#020813'
pix=np.empty((2160,3840,4),'u1')
info=sk.ImageInfo.Make(3840,2160,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType)
surf=sk.Surface.MakeRasterDirect(info,pix)
cv=surf.getCanvas();cv.scale(2.,2.)
exec(cut[cut.index("F='#F8FAFF'"):cut.index('def mark(')])
exec(prism[prism.index('def strong('):prism.index('def length(')])
m=hall[hall.index('colour='):hall.index('architecture_color=')]
m=m.replace('sk.Surface(1120,290)','sk.Surface(2240,580)').replace('c=s.getCanvas()','c=s.getCanvas();c.clear(0);c.scale(2,2)')
exec(m)
@lru_cache(1)
def car(key):
 p=np.memmap(d/'frames'/(key+'.buf'),mode='r',dtype='u1')
 assert p.size==3840*2160*8
 return p
architecture_color=np.empty((1760,3840,3),'u1')
imptr=np.ctypeslib.ndpointer(dtype='u1',flags='C_CONTIGUOUS')
stage=ct.CDLL(str(d/'hall.so'))
stage.frame.argtypes=[imptr,imptr,imptr,ct.c_int]+[ct.c_float]*5+[ct.c_int]*2+[ct.c_float]*2+[ct.c_int,ct.c_float,imptr]
stage.frame.restype=None
stub=ct.CDLL(str(d/'glass.so'))
stub.optics.argtypes=[imptr,imptr]+[ct.c_int]*3+[ct.c_float]*5+[ct.c_int]
stub.optics.restype=None
spare=np.empty_like(pix)
def optic(mode,n,count,z=1,r=0,x=860,y=470,alpha=1.):
 spare[:]=pix
 stub.optics(pix,spare,mode,int(n),count,z,r,x*2+.5,y*2+.5,alpha,2)
@lru_cache(2)
def plate(name):
 path=(d/name).with_suffix('.png')
 if not path.exists() and '--sample' in sys.argv:return None
 img=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(path)))
 assert img and img.height()>=2160,path
 return img
travel=types.SimpleNamespace(plate=plate,sample=sampler)
opening=prism[prism.index('def doors('):prism.index('def local_scene(')]
opening=opening.replace("'inside_cd3.jpg'","'doors/inside_cd3.jpg'")
opening=opening.replace(' a=H/im.height()*z',' if im is None:cv.restore();return\n a=H/im.height()*z')
opening=opening.replace('round(24*smooth((age-6)/39))','plate_index(q)')
assert 'plate_index(q)' in opening
exec(opening)
frame=hall[hall.index('def station(q):'):hall.index("if __name__=='__main__' and 'peek'")]
frame=frame.replace('0,1,1.,0.,j,i,architecture_color','0,2,1.,0.,j,i,architecture_color').replace(" stamp('all','portal',1560+q,1560,1752,True)",' if 48<=q<180:doors(q)')
frame=frame.replace('j=q//24','j=int(q//24)')
exec(frame)
def run():
 start=time.monotonic()
 qs=[(local,t-1680) for start in range(1680,1872,24) for local,t in retime.samples(start,start+24)]
 if '--sample' in sys.argv:qs=[(j%24,j) for j in [10,35,60,83,107,131,155,179]]
 if '--q' in sys.argv:qs=[qs[int(x)] for x in sys.argv[sys.argv.index('--q')+1].split(',')]
 elif '--first' in sys.argv:qs=[p for p in qs if p[1]<48 or p[1]>=180]
 elif '--last' in sys.argv:qs=[p for p in qs if 48<=p[1]<180]
 for local,q in qs:
  key=keys[int(q//24)]
  dest=d/'frames'/key/f'{local:03d}.png'
  if '--sample' not in sys.argv and dest.exists() and '--force' not in sys.argv:continue
  dest.parent.mkdir(exist_ok=True)
  station(q)
  if '--sample' in sys.argv or local==11:Image.fromarray(pix[:,:,2::-1]).resize((640,360),Image.Resampling.LANCZOS).save(d/f'test{round(q):03d}.png')
  if '--sample' not in sys.argv:
   fastpng.save(dest.with_suffix('.tmp'),pix[:,:,2::-1])
   dest.with_suffix('.tmp').replace(dest)
  if local%12==0 or '--sample' in sys.argv:print('station',key,q,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':run()
