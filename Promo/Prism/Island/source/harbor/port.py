"""Harbour / four original urban light rail shots.
The render is clean. The parent film adds the title and shot annotation.
Usage: python3 port.py test [old] [0 11 23 ...] | python3 port.py
"""
from pathlib import Path
import os,sys,json,subprocess as sp,time,gc
from ctypes import CDLL
os.environ.update(LP_NUM_THREADS='2',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
import numpy as np
from PIL import Image
import quays
here=Path(__file__).resolve().parent
prism=here.parents[2]/'source'
root=prism.parents[2]
w=Path(os.getenv('ISLE_HARBOR','/tmp/isle/harbor'));w.mkdir(exist_ok=True,parents=True)
test='test' in sys.argv
old='old' in sys.argv
assert not old or test
fine=root/'Fine' if old or not (root/'Strait/Fine').is_dir() else root/'Strait/Fine'
fleet='gzh sytr nh bjy'.split() if old else 'khlrt dhlrt tpbr tpyel'.split()
speeds=[50,70,80,80]
def source():
 s=(prism/'mirror.py').read_text()
 def change(a,b):
  nonlocal s
  assert a in s,a
  s=s.replace(a,b)
 def replace(a,b,c):
  nonlocal s
  i=s.index(a);j=s.index(b,i);s=s[:i]+c+s[j:]
 change("folder=Path(os.environ.get('PRISM_TMP','/tmp/prism'))/'mirror'",'folder=w')
 change(" p=root/'Fine'/section"," p=fine/section")
 replace('models={','def unit(v):',"models=load('Urban')\n")
 change("1.00061,-.19","1.00016,-.19")
 change('@lru_cache(maxsize=2)','@lru_cache(maxsize=1)')
 change("obj['formation'][:3]","obj['formation'][:5]")
 change("s=models['ss8'][0].Scenery(1)","s=models[fleet[0]][0].Scenery(1)")
 change("def bridge(mag):","def bridge(idx):")
 replace(" bar(.0,-.22"," return geometry(s.triangles(),False)",''' # Boardwalk with independent light-streak faces, rubber or steel rail.
 orange=[0xf69252,0xe862bc,0x92dfe9,0xffae2b][idx]
 blue=[0x00efa4,0x29b8ff,0x2187ff,0x6266ee][idx]
 bar(0,-.400,4.33,.303,0x33334e)
 bar(0,-.046,4.17,.41,0x695d66 if idx==0 else wall)
 bar(0,.152,3.89,.176,0x807a7c if idx<2 else 0x414969,3)
 for x in (-1,1):
  bar(x*1.991,.205,.201,.196,0x7f7a7d)
  bar(x*2.108,.142,.066,.156,frame)
  bar(x*2.121,.112,.06,.044,white,1)
  bar(x*2.104,.012,.066,.083,orange,1)
  bar(x*2.102,-.118,.055,.087,0x5a5062)
  bar(x*2.149,-.28,.051,.051,blue,2)
  bar(x*2.120,-.436,.048,.022,blue,1)
  for z in range(-94,95,3):
   box(x*2.124,-.215,z,.10,.58,.169,0x343656)
   box(x*2.168,-.086,z,.019,.091,.41,white,1)
   box(x*2.12,.205,z,.079,.052,.36,orange,1)
   if z%9==5:
    box(x*1.987,.368,z,.155,.253,.211,wall)
    box(x*1.986,.5,z,.168,.066,.199,white,1)
  if idx==2:
   bar(x*.769,.248,.29,.032,0x909899)
   bar(x*1.18,.322,.122,.322,0x4e5274)
  else:
   bar(x*.748,.135,.258,.217,0x343553)
   bar(x*.748,.248,.135,.033,metal)
   bar(x*.661,.239,.027,.029,dusk)
  if idx in (2,3):bar(x*1.5,.343,.155,.087,0x726668)
 for z in range(-120,63,2):
  box(0,.242,z,3.72,.006,.045,0x212534,3)
  if idx>=2:
   for x in (-1.37,1.37):
    box(x,.252,z,.21,.029,.29,0x1d2d42,3)
  else:
   for x in (-.747,.747):
    box(x,.239,z,.314,.018,1.984,0x1e283a,3)
 if idx==1:
  bar(0,5.38,.025,.025,wall)
  for z in range(-85,54,23):
   box(-2.78,3,z,.203,6.83,.193,wall)
   box(-1.41,5.98,z,3.55,.141,.137,wall)
   beam((-2.71,4.7,z),(-.65,6.07,z),.08,wall,0)
   box(0,5.67,z,.06,.584,.044,wall)
   box(-2.78,6.4,z,.22,.056,.241,white,1)
''')
 replace('Fs="""','V2=Vs',"Fs="+repr((here/'sky.frag').read_text())+"\n")
 change("(S,dict(sky=2)),","")
 replace("sky=bindimage(root/'Promo/Velocity/source/sky.png',2)","rng=np.random","")
 change('c*=.72-.32*step(.51,z)-.37*(1.-smoothstep(.92,1.9,abs(p.x)))*smoothstep(-1.,1.,-p.z);','c*=(.92-.11*step(.51,z))*(1.-.76*(1.-smoothstep(1.04,1.89,abs(p.x)))*smoothstep(-.39,1.,-p.z));')
 change('float fog=1.-exp(-.0082','if(abs(p.x)<1.62 && p.y>.24 && p.y<.35)c*=1.-.53*smoothstep(-.32,.73,-p.z);float fog=1.-exp(-.0082')
 change('*(.08*b+(.041+weight)*m)','*(.06*b+(.039+weight)*m)')
 change('l*.92+','l*.60+')
 change('col=col*.48+','if(a.a<.94)col=col*.48+')
 change('col+=glow*(.205+beat*.064)','col+=glow*(.145+beat*.041)')
 change('col,1.16','col,1.068')
 change('vec3(.009,.02,.053)','vec3(.013,.021,.029)')
 change('vec3(.86,.43,.11)','vec3(.71,.39,.11)')
 replace('def render(ver,i):',' sc=vp@', '''def render(i):
 global city,last
 idx=i//24
 q=i%24
 k=fleet[idx]
 if idx!=last:
  if city:city[0].release()
  stock.cache_clear();bridge.cache_clear()
  gc.collect();ctx.gc();CDLL(None).malloc_trim(0)
  city=quays.scene(idx,ctx,C)
  last=idx
  print(k,city[1],"solids",flush=True)
 night=[.01,.19,.57,.81][idx]
 t=i/96.
 d=speeds[idx]*(q-11.5)/216
 g=bridge(idx);solid,glass,tex=stock(k)
 eye,tar,angle,roll=quays.pose(idx,q)
 vp,D,X,Y=camera(eye,tar,angle,roll)
 sun=city[2]
 S['stage']=idx
 ''')
 change("  g.render()","""  g.render()
  C['vp'].write(cam.T.astype('f').tobytes())
  C['ref'].value=float(r)
  C['dist'].value=d
  C['stage'].value=idx
  city[0].render(vertices=36,instances=city[1])""")
 replace('def main():','if __name__', '''C=ctx.program(vertex_shader=(here/'blocks.vert').read_text(),fragment_shader=(here/'blocks.frag').read_text())
city=None
last=-1
''')
 change("  sc=vp@", " sc=vp@")
 change(" vv={v['id']",''' if os.getenv('HARBOR_SELECT'):
  p=Path(os.environ['HARBOR_SELECT'])
  lib.ROOT=p;lib.ASSETS=p/'pack/assets'
 vv={v['id']''')
 return s.split('if __name__')[0]
def main():
 ns=dict(__file__=str(prism/'mirror.py'),__name__='assembly',here=here,w=w,fine=fine,fleet=fleet,speeds=speeds,quays=quays,CDLL=CDLL)
 exec(compile(source(),str(prism/'mirror.py'),'exec'),ns)
 width=1280 if test else 1920
 if test:os.environ.setdefault("MIRROR_AA","0")
 ns['allocate'](width)
 start=time.monotonic()
 if not test:
  cmd='ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709,format=yuv420p -c:v libx264 -threads 1 -g 96 -keyint_min 12 -preset veryfast -crf 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  pe=sp.Popen(cmd+[w/'work.mp4'],stdin=sp.PIPE)
 refs={}
 times=[int(v)for v in sys.argv if v.isdigit()] or range(11,96,24)
 for i in (times if test else range(96)):
  data=ns['render'](i)
  if not test:pe.stdin.write(data)
  if test or i%24 in [0,11,23]:
   im=Image.frombytes('RGB',(width,width*9//16),data).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   im.save(w/f'{"draft" if old else "sample" if test else "f"}{i:03d}.jpg',quality=96,subsampling=0)
   refs[str(i)]=np.array(im)[::8,::8]
   print(i,round(time.monotonic()-start,2),flush=True)
 if not test:
  pe.stdin.close();assert pe.wait()==0
  np.savez(w/'reference.npz',**refs)
  (w/'work.mp4').replace(w/'scene.mp4')
if __name__=='__main__':main()
