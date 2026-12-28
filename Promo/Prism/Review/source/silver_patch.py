"""Optional intermediate reuse: retain previously approved pre-air-rail shots and patch only remaining section."""
from pathlib import Path
import os,sys,time
sys.argv=['silver.py','all']
import silver as s
from silver import work,sp,np
base=work/'long.mp4'
for _ in range(120):
 if (work/'long.npz').exists():break
 time.sleep(1)
assert (work/'long.npz').exists()
ff='ffmpeg -y -v error -nostdin '.split()
gops=sp.check_output(['ffprobe','-v','error','-show_entries','packet=pts_time,flags','-select_streams','v:0','-of','csv=p=0',str(base)]).decode().splitlines()
start=max(round(float(g.split(',')[0])*60) for g in gops if 'K'in g and round(float(g.split(',')[0])*60)<=120)
assert start%24==0
print(start,flush=True)
sp.run(ff+['-i',str(base),'-frames:v',str(start),'-an','-c:v','copy',str(work/'prefix.mp4')],check=True)
code=Path(s.__file__).read_text().split('def main(sample):')[1].split("if __name__")[0]
code='def suffix(sample):'+code.replace("cmd='ffmpeg -nostdin -v error -threads 1 -i'.split()","cmd='ffmpeg -nostdin -v error -threads 1 -ss %s -i'.replace('%s',str(start/60)).split()").replace('range(len(order)*24)','range(start,len(order)*24)').replace("name+'-final.mp4'","name+'-suffix.mp4'").replace("name+'-final.npz'","name+'-suffix.npz'").replace("name+'-final.jpg'","name+'-suffix.jpg'")
ns=vars(s).copy();ns['start']=start
exec(code,ns);ns['suffix'](False)
(work/'long.txt').write_text("file 'prefix.mp4'\nfile 'long-suffix.mp4'\n")
sp.run(ff+['-f','concat','-safe','0','-i',str(work/'long.txt'),'-c:v','copy',str(work/'long-final.mp4')],check=True)
with np.load(work/'long.npz') as fi,np.load(work/'long-suffix.npz') as se:
 g={k:fi[k] for k in fi if int(k)<start+96}
 g.update({k:se[k] for k in se})
 assert len(g)==27
 np.savez(work/'long-final.npz',**g)
