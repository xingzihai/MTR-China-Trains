import os,time,sys,subprocess as sp,concurrent.futures as cf,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base/'work')
def log(*a):
 print(time.strftime('%T'),*a,flush=True)
def run(k):
 if Path('logs/'+k+'.ok').is_file():return True
 if shutil.disk_usage(base).free<8*1024**3:
  log('Less than 8 GiB available; resume after freeing space',k)
  return False
 log('launch',k)
 rc=sp.run(['bash',str(base/'task.sh'),k],stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
 log('success' if not rc.returncode else 'failed',k,rc.stdout[-340:])
 return rc.returncode==0
steps='intro coast station street yard freight rain silverplus dash ink blue race cab fly bridge containers seasons pixel local cross end silver'.split()
if not all(k in steps for k in sys.argv[1:]):raise SystemExit('Unknown scene')
with cf.ThreadPoolExecutor(max_workers=3) as pool:
 tasks={k:pool.submit(run,k) for k in (sys.argv[1:] or steps)}
 failures=[k for k,f in tasks.items() if not f.result()]
log('all jobs ended',failures)
sys.exit(bool(failures))
