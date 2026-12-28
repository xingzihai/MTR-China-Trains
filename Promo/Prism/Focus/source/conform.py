"""Render labels once per finished reel, refreshing any corrected scene cuts."""
from post import *
def conform():
 seen=set()
 until=time.monotonic()+2400
 while time.monotonic()<until:
  left=[]
  for v in ('short','all'):
   for name,i,n in starts(v):
    src=source(v,name)
    if not src.exists() or (time.time()-src.stat().st_mtime<2):
     left.append((v,name));continue
    token=src,src.stat().st_mtime_ns
    if token in seen:continue
    if not render(v,name,i,n):left.append((v,name))
    else:seen.add(token)
  if not left:return
  time.sleep(9)
 raise SystemExit(left)
if __name__=='__main__':conform()
