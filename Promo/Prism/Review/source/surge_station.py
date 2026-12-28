"""A 60p cut for the existing station camera with a tightly timed shutter, rendered at native 1080p."""
from pathlib import Path
import os,sys
os.environ['LP_NUM_THREADS']='2'
src=Path(__file__).resolve().parents[2]/'source'
old=src.parents[1]/'Shift/source/race.py'
dest=Path(os.environ.get('SURGE_TMP','/tmp/prism-firstwatch/surge'))
dest.mkdir(exist_ok=True,parents=True)
# Compile a camera variant from the same original railway renderer, keeping geometry and train positions.
s=old.read_text()
def replace(x,y):
 global s
 assert x in s,x
 s=s.replace(x,y)
replace('out=Path(os.environ.get("SHIFT_TMP","/tmp/shift"))/\'race\'', 'out=Path('+repr(str(dest))+')')
replace('  vp,D,X,Y=proj(eye,tar,ang,roll)','''  if st==3:
   phase=(i-264)
   # Expose a shallower portion of the approach and compress the rest of the pass.
   key=[0,7,11,16,23]
   phase=float(PchipInterpolator(key,[2.0,7.6,10.4,16.,23.])(phase))
   st,t,base,gap,eye,tar,ang,roll=breakdown(ver,264+phase)
   ang*=float(PchipInterpolator(key,[.572,.677,.79,1.,.986])(phase))
  vp,D,X,Y=proj(eye,tar,ang,roll)''')
replace('(.125+1.10*np.clip((t-.36)*3.,0,1))','(.01+1.27*np.clip((t-.461)*5.21,0,1))')
replace('range(len(fleet[ver])*24)','range(264,288)')
replace("if i%24==10:jpeg(frame,i);log(i,k)","if True:jpeg(frame,i);log(i,k)")
replace("out/(ver+'.mp4')","out/'station.mp4'")
replace("'-crf','12'","'-crf','10'")
ns={'__file__':str(old),'__name__':'camera'}
exec(compile(s,str(old),'exec'),ns)
ns['run']('short',1920,0,'movie')
