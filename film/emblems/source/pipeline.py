import os,sys,time,shutil,subprocess as sp,concurrent.futures as cf,re
from pathlib import Path
import moderngl as gl
gpu=gl.create_standalone_context(backend="egl",require=430)
print('Graphics:',gpu.info['GL_RENDERER'],'affinity',os.sched_getaffinity(0),'MSAA',gpu.max_samples)
assert 'Intel' in gpu.info['GL_RENDERER'] and len(os.sched_getaffinity(0))>=4 and gpu.max_samples>=4
gpu.release()
root=Path.cwd()
u=Path(os.environ['UHD'])
assert root==Path(__file__).resolve().parent/'work' and u==root/'render/uhd-work'
sys.path.insert(0,str(u))
from package import filename
os.chdir(root)
assert filename==root/'render/Promo/Prism/UHD/Emblems-4K/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4'
assert os.environ['MTR_MODEL']=='v1.4.0 Emblems'
def log(*a):
 print(time.strftime('%T'),*a,flush=True)
def progress():
 total=len(list(u.glob('work/????.json')))
 png=sum(1 for p in u.glob('**/frames/**/???.png'))
 space=shutil.disk_usage(u).free/2**30
 log(f'{total}/194 GOPs, {png} scene PNGs, {space:.1f} GiB available')
def scene(s):
 if s=='cards' and (root/'cards.ok').exists():return True
 log('starting',s)
 result=sp.run(['bash','queue.sh',s],cwd=root,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
 if result.returncode:
  log('failed',s,result.stdout[-450:])
  return False
 if s=='cards':(root/'cards.ok').touch()
 log('done',s)
 return True
def encode():
 with (root/'encode.log').open('a') as f:
  sp.run(['python3','-u','master.py','ready'],cwd=u,stdout=f,stderr=sp.STDOUT,check=True)
 with (root/'partial-rates.log').open('w') as f:
  sp.run(['python3','windows.py','--partial'],cwd=u,stdout=f,stderr=sp.STDOUT,check=True)
def rates():
 for n in range(7):
  r=sp.run(['python3','windows.py'],cwd=u,capture_output=True,text=True)
  if r.returncode==0:
   log(r.stdout.splitlines()[-1]);return
  corrections=re.findall(r'consider: python3 master.py --qp (\d+) (\d+:\d+)',r.stdout)
  if not corrections:raise SystemExit(r.stdout[-350:]+' '+r.stderr[-350:])
  for qp,segment in corrections:
   log('Adjusting hot window',qp,segment)
   sp.run(['python3','-u','master.py','--qp',qp,segment],cwd=u,check=True)
 raise SystemExit('Review hot windows before assembly.')
def render():
 if filename.exists():raise SystemExit('Existing delivery. Use qa or a fresh work directory.')
 # Each job owns a separate scene. The shared helper is regenerated once before any workers.
 sp.run(['python3',u/'old/coast/build.py'],cwd=root/'render/MTR-China-Trains',check=True)
 os.environ['MTR_SHARED_READY']='1'
 stages='cards intro coast freight street fly ink yard silverplus station rain pixel dash containers blue bridge race cab seasons local cross end silver'.split()
 # Avoid contending for CPU with multiple software effects at once. Three scene workers
 # plus a 10-bit hardware encoder share all available CPUs.
 with cf.ThreadPoolExecutor(max_workers=3) as pool:
  pending={s:pool.submit(scene,s) for s in stages}
  while not all(t.done() for t in pending.values()):
   if (root/'cards.ok').exists():encode()
   progress()
   cf.wait(pending.values(),timeout=18)
  retry=[s for s,t in pending.items() if not t.result()]
  for s in retry:
   if not scene(s):raise SystemExit('Check logs/'+s+'.log')
 encode();progress()
 assert len(list(u.glob('work/????.json')))==194
 rates()
 log('Packaging and verifying all frames')
 sp.run(['bash','finish.sh'],cwd=root,check=True)
def report():
 sp.run(['python3','notes.py'],cwd=root,check=True)
 sp.run(['sha256sum','-c','制作记录/SHA256SUMS.txt'],cwd=filename.parent,check=True)
 log('COMPLETE',filename)
if sys.argv[1:]==['check']:
 progress()
 sp.run(['python3','master.py','--status'],cwd=u,check=True)
elif sys.argv[1:]==['qa']:
 sp.run(['bash','finish.sh','qa'],cwd=root,check=True)
 report()
elif not sys.argv[1:]:
 render()
 report()
else:raise SystemExit('Expected check, qa or no arguments.')
