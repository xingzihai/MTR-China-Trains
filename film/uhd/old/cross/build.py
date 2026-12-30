"""Run from the source root. A single frame is the default. Supply --render for all 192."""
import csv,sys,os,time
from pathlib import Path
from PIL import Image
path=Path('Promo/Prism/Focus/source/cross/cross.py').resolve()
sys.path.insert(0,str(path.parent))
out=Path(__file__).resolve().parent
os.environ['CROSS_TMP']=str(out)
src=path.read_text().split('\nimport prism')[0]
def change(old,new):
 global src
 assert src.count(old)==1,old
 src=src.replace(old,new)
change('W,H=1920,1080','W,H=3840,2160')
change('samples=0','''print(ctx.info['GL_RENDERER'],flush=True)
assert 'Intel' in ctx.info['GL_RENDERER']
samples=4''')
change('proj=np.array([[2*f/W','f*=2.\n proj=np.array([[2*f/W')
change('t,a=preview.train(veh,[q[\'id\'] for q in c[\'formation\'][:3]])',"""preview.ROOT=preview.ASSETS.parents[1]
 t,a=preview.train(veh,[q['id'] for q in c['formation'][:3]],c)""")
change('tex.build_mipmaps(0,3)','tex.build_mipmaps(0,6);tex.anisotropy=8')
ns={'__file__':str(path)}
exec(compile(src,str(path),'exec'),ns)
seq=ns['keys']['all']
data=list(csv.DictReader(Path('film/edit/170.tsv').open(),delimiter='\t'))
assert seq==[r['key'] for r in data if int(r['beat']) in (40,42,43,44,45,46,47,48)]
tic=time.monotonic()
for i in (range(len(seq)*24) if '--render' in sys.argv else [int(k) for k in sys.argv[1:]] or [84]):
 key=seq[i//24]
 dest=out/'frames'/key/f'{i%24:03d}.png' if '--render' in sys.argv else out/(key+'-preview.png')
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.is_file() and '--render' in sys.argv:continue
 rgb=ns['draw'](seq,i)
 im=Image.frombytes('RGB',(3840,2160),rgb,'raw','RGB',0,-1)
 tmp=dest.with_suffix('.part')
 im.save(tmp,'PNG',compress_level=1)
 tmp.replace(dest)
 if i%24 in [0,12,23]:print(key,i,round(time.monotonic()-tic,2),flush=True)
