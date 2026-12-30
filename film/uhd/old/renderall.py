from master import *
import master
settings={15:18,12:19,17:17,21:18,5:19,9:20,11:19,13:19,14:19,4:18,18:24,19:18,2:19,1:21}
ready=lambda d,n: d is not None and (d/('%03d.png'%n)).is_file() and (d/('%03d.png'%n)).stat().st_size>1000
def missing(i):
 bad=[]
 for r in rows:
  if r['reel']!=f'band{i:02d}' or r['key'] in ('nx70','x70'):continue
  if r['key'] in os.getenv('UPSCALE','').split(','):continue
  if not all(ready(location(r),k+int(r['plate_in'] or 0)) for k in range(24)):bad.append(r['key'])
 return bad
if __name__=='__main__':
 gpu()
 os.environ['REMAKE']='yes'
 todo=[int(k) for k in sys.argv[1:]] or list(settings)
 since=time.time()
 while todo:
  ix=next((k for k in todo if not missing(k)),None)
  if ix is None:
   print('Waiting for',[(k,missing(k)) for k in todo],time.strftime('%H:%M:%S'),flush=True)
   if time.time()-since>1200:raise SystemExit(3)
   time.sleep(20);continue
  todo.remove(ix)
  print('Begin',ix,time.strftime('%H:%M:%S'),flush=True)
  render(ix,settings[ix])
  since=time.time()
