"""Six metro shots. Reuse the PRISM mirror rig and the Focus geometry shader.
Both the visible train and its mirrored underside use actual source pack meshes.
"""
from pathlib import Path
import os,sys,time,gc,subprocess as sp
from ctypes import CDLL
import numpy as np
from PIL import Image
base=Path(__file__).resolve().parent
home=base.parents[2]
work=Path('/tmp/isle/city')
work.mkdir(parents=True,exist_ok=True)
lake=home/'Focus/source/lake'
sys.path.insert(0,str(lake))
from scenery import build_city
classic=home/'source/mirror.py'
dry='dry' in sys.argv
keys='tp301 tp381 khred tcgreen tyloc tyexp'.split()
stand='bj1 sh11 gz5 bj19 su1 cd18'.split()
runkeys=stand if dry else keys
def train_folder():
 import json
 root=home.parents[1]
 for source in (root/'Fine/Metro', root/'Strait/Fine/Metro'):
  candidate=source/'gallery/catalog.js'
  if not (candidate.is_file() and (source/'pack/assets/mtr/mtr_custom_resources.json').is_file()):continue
  cards=json.loads(candidate.read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
  if set(runkeys)<={v['key'] for v in cards}:return source
 raise FileNotFoundError('Build the Metro package, with all six sets, prior to filming.')
train_root=train_folder()
speed=[80,80,80,75,100,100]
s=classic.read_text()
def mod(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
def section(a,b,c):
 global s
 i=s.index(a);j=s.index(b,i)
 s=s[:i]+c+s[j:]
mod("LP_NUM_THREADS='2'","LP_NUM_THREADS=os.environ.get('LP_NUM_THREADS','1')")
mod("folder=Path(os.environ.get('PRISM_TMP','/tmp/prism'))/'mirror'",'folder=work')
mod('1.00061','1.00014')
mod("p=root/'Fine'/section","p=train_root")
section("models={**load","def unit(", """models=load('Metro')
fleet={'city':runkeys}
velo=speed
""")
mod('@lru_cache(maxsize=2)\ndef stock', '@lru_cache(maxsize=1)\ndef stock')
mod("s=models['ss8'][0].Scenery(1)","s=models[runkeys[0]][0].Scenery(1)")
mod('def bridge(mag):','def bridge(mag,idx):')
mod('bar(.0,-.22','''orange=[0xEB7060,0x37BDAB,0xFC8630,0xCEE57C,0x339DFF,0xAB56EF][idx]
 blue=[0xFFC960,0x87C1FE,0xDA436D,0x50DEC4,0x5D4FC6,0x5CEAFA][idx]
 bar(.0,-.22''')
section(' bar(0,5.38',' return geometry(s.triangles(),False)', '''
 # Open sightlines, trackside service rail and train-height signal lanterns.
 for z in range(-120,102,7):
  box(-2.36,.31,z,.097,.64,.09,frame)
  box(-2.36,.64,z,.13,.11,.125,blue,1)
  if z%3==0:
   box(-2.42,.92,z,.185,1.84,.18,dusk)
   box(-2.42,1.88,z,.33,.56,.35,wall)
   box(-2.25,1.99,z,.05,.21,.19,orange,1)
   box(-2.25,1.769,z,.05,.105,.19,white,1)
 bar(-2.36,.61,.064,.06,metal)
 bar(-2.36,.37,.05,.05,wall)
 bar(-2.21,.03,.055,.04,blue,1)
 if idx in (2,3,5):
  bar(-4.7,.13,5.42,.44,frame)
  bar(-2.26,.354,.18,.016,orange,1)
  bar(-2.17,.411,.044,.022,white,1)
  for z in range(-113,126,4):
   box(-3.,.36,z,.47,.012,1.81,0xBB9052,1)
   box(-5.36,.34,z,.08,.05,.9,white,1)
''')
mod("uniform sampler2D sky;", "uniform vec3 zenith,glow;")
section(' float u=atan(v.x,-v.z);',' rgba=vec4(c,down?', '''
 float t=smoothstep(.0,.336,v.y);
 vec3 c=mix(glow,zenith,pow(t,.41));
 float s=length(v-sun);
 vec3 star=mix(vec3(.61,.26,.059),vec3(.045,.15,.39),night);
 c+=star*.3/(1.+54.*s*s);
 if(night<.55){
   float ds=max(abs(v.y-sun.y),abs(dot(v.xz,vec2(sun.z,-sun.x))));
   c+=vec3(.87,.55,.28)*(1.-smoothstep(.032,.033,ds));
 }
''')
section("sky=bindimage(root/'Promo/Velocity/source/sky.png',2)",'rng=np.random','')
mod('(S,dict(sky=2)),','')
mod('if(a.a>.68&&a.a<.88)d=vec2(dx*4.,dx*(.35+q.y));','if(a.a>.68&&a.a<.88)d=vec2(dx*1.2,dx*.45);')
mod('col=col*.48+', 'if(a.a<.94)col=col*.48+')
mod('vec3 c=mix(a*light*.89,refl*.89,weight);','''vec3 c=mix(a*light*.926,refl*.843,weight);
 if(abs(night-.86)<.002) {
    float walk=.5+.5*sin((dist+p.z)*.46);
    vec3 spill=mix(vec3(.01,.04,.14),vec3(.22,.053,.018),walk);
    c+=spill*(.08+.22*max(0.,p.y-1.)+.29*weight);
 }
 ''')
mod('col+=glow*(.205+beat*.064)','col+=glow*(.136+beat*.046)')
mod('col=mix(vec3(dot(col,vec3(.25,.67,.08))),col,1.16);','col=mix(vec3(dot(col,vec3(.25,.67,.08))),col,1.043);')
mod('col+=vec3(.009,.02,.053);','col+=vec3(.014,.023,.039);')
mod(" night=ver=='night';f=fleet[ver]"," night=True;f=fleet[ver]")
mod(" g=bridge(k=='fhm');solid,glass,tex=stock(k)",''' idx=i//24
 if idx!=last:
  release()
  globals()['last']=idx
  globals()['city']=city_mesh(idx)
 g=bridge(False,idx);solid,glass,tex=stock(k)
 S['zenith'].value=city[1]; S['glow'].value=city[2]''')
section(' sun=unit(np.array',' sc=vp@', ''' sun=city[3]
''')
mod("pr['night']=float(night)","pr['night']=[.34,.71,.86,.61,.85,.81][idx]")
mod('  g.render()','''  g.render()
  C['vp'].write(cam.T.astype('f').tobytes())
  C['eye'].value=tuple(e)
  C['dist']=d
  C['ref']=float(r)
  C['flight'].value=tuple(city[4]*((i%24+1.)/60.))
  city[0].render()''')
section('def movement(t,night):','ctx=gl.', '''def movement(t,night=True):
 # Matched framing. A travelling jib sweeps out of the river view,
 # under the canopy, back towards the airport headlights.
 p=[
 [10.6,1.18,12.3,0,1.75,-5.67,52.2,-2.1],
 [11.1,1.52,11.9,0,1.84,-5.45,51.7,-1.4],
 [11.95,1.62,10.67,0,1.93,-5.05,51.2,.3],
 [12.8,1.36,9.8,0,1.50,-4.7,53.2,1.7],
 [13.84,1.26,9.15,0,1.68,-4.63,53.1,2.2],
 [12.32,1.59,10.4,0,1.85,-4.6,51.4,1.1],
 [9.51,1.94,11.81,0,2.06,-4.77,48.9,-2.3]]
 q=PchipInterpolator(np.linspace(0,1,7),p)(t)
 q[6]*=1.-.025*sin(pi*(143*t%24)/23)
 return q
''')
section('def main():','if __name__', '''
sceneV=(lake/'build.vert').read_text().replace('uniform vec3 eye;','uniform vec3 eye,flight;')
sceneV=sceneV.replace('gl_Position=vp*vec4(p,1.);','if(albedo.a>=10.)p+=flight; gl_Position=vp*vec4(p,1.);').replace('paint=albedo;', 'paint=vec4(albedo.rgb,mod(albedo.a,10.));')
C=ctx.program(vertex_shader=sceneV,fragment_shader=(lake/'build.frag').read_text())
last=-1;city=None
def release():
 if city: city[0].release()
 stock.cache_clear();bridge.cache_clear()
 gc.collect(); ctx.gc()
 CDLL(None).malloc_trim(0)
def city_mesh(idx):
 n=idx*24+11
 pose=movement(n/143,True)
 eye=pose[:3]
 vp,D,X,Y=camera(eye,pose[3:6],pose[6],pose[7])
 def anchor(x,range_,angle):
  h=D+X*(x/960-1.)
  axis=unit(h-Y*h[1]/Y[1])
  right=np.cross(axis,[0.,1.,0.])
  s=sin(radians(angle));c=cos(radians(angle))
  R=np.column_stack([right*c+axis*s,[0,1,0],axis*c-right*s])
  pt=eye+axis*range_
  pt[2]+=sum(velo[:idx])*.4/3.6+velo[idx]*11/216.-57.
  pt[1]=sea
  return R,pt
 geom,z,g=build_city(idx,anchor)
 ar=ctx.vertex_array(C,[(ctx.buffer(geom),'3f 3f 4f','point','local','albedo')])
 h=D-.22*X+.59*Y
 return ar,z,g,unit(h),anchor(363,181,-15)[0]@np.array([19.,-.77,0.])
''')
# On covered platforms use dark polished pavement under the viaduct.
mod("t+=vec2(.0035,.014)*w*f;","if(abs(night-.86)<.002||abs(night-.61)<.002||abs(night-.81)<.002)w*=.013; t+=vec2(.0035,.014)*w*f;")
mod("col+=vec3(.034,.06,.126);", """col+=vec3(.034,.06,.126);
   if(abs(night-.86)<.002||abs(night-.61)<.002||abs(night-.81)<.002){
    vec2 tile=fract((p+vec2(0,dist))*.69);
    float gap=min(abs(tile.x-.5),abs(tile.y-.5));
    float span=clamp(fwidth(p.y*.69)*.6,.011,.18);
    float tile_mask=1.-(.011/span)*(1.-smoothstep(0.,span,gap))*.76;
    col=col*vec3(.71,.69,.62)*tile_mask+vec3(.043,.055,.089);
   }""")
s=s.split("if __name__")[0]
space=globals().copy()
space.update(__file__=str(classic),__name__='mirror')
exec(compile(s,str(classic),'exec'),space)
def run():
 start=time.monotonic()
 full='all' in sys.argv
 assert not (full and dry)
 sample=[int(k)for k in sys.argv[1:]if k.isdigit()]or list(range(11,144,24))
 w=1920 if full else int(os.environ.get('REVIEW_W','1280'))
 h=w*9//16
 space['allocate'](w)
 if full:
  cmd='ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -g 96 -keyint_min 12 -preset veryfast -crf 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  wr=sp.Popen(cmd+[work/'take.mp4'],stdin=sp.PIPE)
 gold={}
 for i in (range(144) if full else sample):
  data=space['render']('city',i)
  if not full or i%24 in (0,11,23):
   frame=Image.frombytes('RGB',(w,h),data).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   gold[str(i)]=np.array(frame)[::9,::9].copy()
   prefix='dry' if dry else 'f'
   frame.save(work/f'{prefix}{i:03d}.jpg',quality=96,subsampling=0)
   print(i,runkeys[i//24],round(time.monotonic()-start,2),flush=True)
  if full:wr.stdin.write(data)
 if full:
  wr.stdin.close();assert wr.wait()==0
  np.savez(work/'all.npz',**gold)
  (work/'take.mp4').replace(work/'scene.mp4')
if __name__=='__main__':run()
