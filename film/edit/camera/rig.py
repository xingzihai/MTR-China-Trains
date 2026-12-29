"""Rephotograph the four-beat lead-in to CR300AF with the Focus dolly, second train and real left-bank geometry. Run at project root."""
import os,sys,subprocess,tempfile
from pathlib import Path
root=Path.cwd()
src=root/'Promo/Prism'
focus=src/'Focus/source/dash'
if not (focus/'sprint.py').is_file():
 raise SystemExit('Please run from the MTR-China-Trains repository root.')
rail=root/'Fine/Rail'
if not all((rail/p).is_file() for p in ('pack/assets/mtr/mtr_custom_resources.json','gallery/catalog.js')):
 raise SystemExit('First build the Rail models: (cd Fine/Rail && python3 -B tools/build.py)')
sys.path[:0]=[str(x) for x in [focus,focus.parent,src/'source',src.parent/'Velocity/source',src.parent/'Shift/source',src/'Review/source',src/'Atlas/source',src/'Island/source/coast',src/'Island/source']]
import numpy as np
import stationset,world
dest=Path(os.environ.get('MATCH_SHOTS',Path(__file__).resolve().parent/'rushes'))
dest.mkdir(exist_ok=True,parents=True)
file=focus/'sprint.py'
if sys.argv[1:] != ['all']:
 raise SystemExit('Usage: python3 film/edit/camera/rig.py all')
ver='all'
normal=world.build
def landscape(key):
 if key!='tw700t':return normal(key)
 cubes,top,hz,_,_=stationset.build(key)
 cubes[:,1]-=2
 cubes[:,0]+=11
 return cubes,top,hz
world.build=landscape
def phase(i):
 # Preserve position, velocity and the unmodified camera path from CR300AF onward.
 t=i/96.
 return i-24*t*t*(3-2*t) if i<96 else i-24
def install(ns):
 old=ns['breakdown']
 ns['fleet'][ver].insert(3,'tw700t')
 def rig(v,i):
  act,t,base,gap,eye,tar,fov,roll=old(v,phase(i))
  # Keep longitudinal motion in metres/time while only retiming the dolly.
  _,_,B,G,*_=old(v,72)
  remain=max(0,96-max(72,i))
  z=B+(i-96)*250/216-remain*50/216
  sep=G+(i-96)*60/216+remain*50/216
  shift=np.array([0.,0.,z-base])
  return act,t,z,sep,eye+shift,tar+shift,fov,roll
 ns['breakdown']=rig
 # Original and extended camera must agree exactly at the splice.
 for a,b in zip(rig(ver,96),old(ver,72)):assert np.allclose(a,b,atol=1e-9,rtol=0)
 with (dest/(ver+'-rig.tsv')).open('w') as out:
  out.write('i\tkey\tz\tgap\tx\ty\tdepth\ttx\tty\ttdepth\tfov\troll\n')
  for i in range(97):
   _,_,z,g,e,t,a,r=rig(ver,i)
   out.write('%d\t%s\t'%(i,ns['fleet'][ver][i//24])+'\t'.join('%.8f'%x for x in (z,g,*e[:2],e[2]-z,*t[:2],t[2]-z,a,r))+'\n')
code=file.read_text()
def sub(a,b):
 global code
 assert a in code,a
 code=code.replace(a,b)
sub('from surge import pix,spare,dll,data,stamp,save,P',"""# Load only the optical stage, independently of legacy vehicle catalogs.
from math import *
import ctypes as ct
import subprocess as sp
import numpy as np
from scipy.interpolate import PchipInterpolator
P=Path(os.environ["PRISM_TMP"])
pix=np.zeros((1080,1920,4),'u1');pix[:,:,3]=255
spare=pix.copy()
imptr=np.ctypeslib.ndpointer(dtype='uint8',flags='C_CONTIGUOUS')
optic=src.parent/'Review/source/surge.py'
surge=optic.read_text().split('from prism import *',1)[1].split('def main():')[0].replace('src=Path(__file__).resolve().parent','src=optic.parent')
opt={**globals(),"smooth":lambda v: 0. if v<=0 else 1. if v>=1 else v*v*(3-2*v),"optic":optic};exec(surge,opt);data=opt["data"];dll=opt["dll"]
""")
# Redirect Focus's original output directory to this shot.
target_var=next(line.split(';',1)[0] for line in code.splitlines() if line.startswith('target='))
sub(target_var,'target=dest')
sub(" ns['run'](sys.argv[1]", " install(ns)\n ns['run'](sys.argv[1]")
sub("change('range(len(fleet[ver])*24)',\"range(len(fleet[ver])*24)\")", """change('range(len(fleet[ver])*24)', 'range(96)')
 change('speed=([250,310,350,350][st])/216',"speed=(300 if k=='tw700t' else 250)/216")
 change("'13','-g','96'", "'10','-g','24'")""")
sub("mask,guide,n,int(full)","mask,guide,round(phase(n)),int(full)")
sub('ii=np.interp(n,','ii=np.interp(phase(n),')
sub('pars=data(round(ii))',"""pars=data(ii)
  # Time the foreground mast to the cut into CRH2E so the train nose is clear by mid-beat.
  pars[7:10]=data(23+(n-47.5)*.72)[7:10] if abs(n-47.5)<6 else 0.""")
sub('else:pars=data(n)','else:pars=data(phase(n))')
sub(" stamp(ver,'race',start+n,start,3768 if full else 1224,True)","")
globals_for_shot={'__file__':str(file),'__name__':'__main__','dest':dest,'install':install,'phase':phase}
# Both native stages are built from this checkout, never from existing .so files.
with tempfile.TemporaryDirectory(prefix='rig-',dir=dest.resolve()) as build:
 os.environ['PRISM_TMP']=os.environ['SURGE_TMP']=build
 comic=Path(build)/'comic'
 comic.mkdir()
 subprocess.run(['g++','-O3','-ffast-math','-march=native','-fopenmp','-std=c++17',
                 '-shared','-fPIC',str(src/'source/comic.cpp'),'-o',str(comic/'comic.so')],check=True)
 exec(compile(code,str(file),'exec'),globals_for_shot)
