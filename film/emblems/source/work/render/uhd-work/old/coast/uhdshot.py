"""Six raw shots of coastal and intercity railways.
Existing physical MTR geometry and material slots are resolved from the new
pack. The default run requires those new meshes. Only --scout uses stand-ins.
"""
import os,sys,subprocess as sp,json,time,ast,random
from pathlib import Path
from math import *
import numpy as np
from PIL import Image
import moderngl as gl
folder=Path.cwd()/'Promo/Prism/Island/source/coast'
root=folder.parents[4]
old=folder.parents[2]/'Focus/source/dash'
work=Path(os.getenv('COAST_TMP','/tmp/isle/coast'));work.mkdir(parents=True,exist_ok=True)
scout='--scout' in sys.argv
try:
 fine=Path(os.environ['COAST_FINE']).absolute()
except KeyError:
 fine=root/'Fine' if scout else root/'Strait/Fine'
 if not (fine/'Rail/pack/assets/mtr/mtr_custom_resources.json').exists(): fine=root/'Fine'
sys.path.insert(0,str(fine/'Rail/tools'))
import preview
import stationset
keys='emu800 emu900 temu1000 temu2000 emu3000 tw700t'.split()
substitutes='crh6a crh1a crh5a cr300af crh2a crh380a'.split()
catalog={v['key']:v for v in json.loads((fine/'Rail/gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))}
vehicles={v['id']:v for v in json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
cars=substitutes if scout else keys
assert set(cars)<=set(catalog),set(cars)-set(catalog)
c=gl.create_standalone_context(backend='egl')
assert 'Intel' in c.info['GL_RENDERER'],c.info['GL_RENDERER']
print(c.info['GL_RENDERER'],flush=True)
c.gc_mode='auto'
# Reuse the original project's normal unpacker and camera projection. The
# previous race driver itself is never run and no external image plates load.
race=root/'Promo/Shift/source/race.py'
for part in ast.parse(race.read_text()).body:
 if isinstance(part,ast.FunctionDef) and part.name in ('proj','build','norm'):
  exec(compile(ast.Module([part],type_ignores=[]),str(race),'exec'),globals())
 if isinstance(part,ast.Assign) and isinstance(part.value,ast.Constant) and isinstance(part.value.value,str) and part.value.value.startswith('#version'):
  globals()[part.targets[0].id]=part.value.value
w,h=3840,2160
trainvert=trainvert.replace('uniform float shed;', 'uniform vec3 suncoat;').replace('(.92,.54,.74)','(.62,.68,.89)').replace('(.36,.46,.63)','(.431,.497,.645)').replace('vec3(.77,.50,.32)','suncoat').replace('*(1.-.6*shed)','').replace('(.84,.42,.29)','(.92,.58,.46)')
trainfrag=trainfrag.replace('if(t.a<.015)discard;','').replace('(.56,.47,.56)','(.68,.65,.61)').replace('11.,105.','16.,125.').replace('glass?.77','glass?.695')
T=c.program(vertex_shader=trainvert,fragment_shader=trainfrag)
T['env']=1;T['texmap']=0
env=Image.open(fine/'assets/textures/env.jpg').convert('RGB')
e=c.texture(env.size,3,env.tobytes());e.build_mipmaps();e.use(1)
S=c.program(vertex_shader=screenvert.replace('0.,1.);}', '.999999,1.);}'), fragment_shader=(folder/'sea.frag').read_text())
SVA=c.vertex_array(S,[])
G=c.program(vertex_shader=worldvert,fragment_shader=worldfrag.replace('5.8','120.8').replace('(.69,.49,.52)','(.536,.574,.64)'))
P=c.program(vertex_shader=screenvert,fragment_shader=(folder/'output.frag').read_text())
PVA=c.vertex_array(P,[]);P['raw']=3
L=c.program(vertex_shader=(old/'land.vert').read_text().replace('24.-','20.-').replace('12.)*mirror-12.','10.)*mirror-10.').replace('.41*fog','.50*fog'),
 fragment_shader=(folder/'shade.frag').read_text())
U=c.program(vertex_shader=(old/'light.vert').read_text(),fragment_shader="#version 330\nvoid main(){}")
dep=c.depth_texture((4096,4096));shadow=c.framebuffer(depth_attachment=dep);dep.repeat_x=dep.repeat_y=False
L['shadows']=5
plate=c.texture((w,h),4);plate.repeat_x=plate.repeat_y=False
resolve=c.framebuffer([plate])
fbo=c.simple_framebuffer((w,h),components=4,samples=4)
final=c.simple_framebuffer((w,h),components=4)
def stock(k):
 names=[v['id'] for v in catalog[k]['formation'][:3]]
 t,atlas=preview.train(vehicles,names)
 tex=c.texture(atlas.size,4,atlas.tobytes());tex.build_mipmaps(0,3)
 tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
 t=t[(t[:,18]!=12)|(t[:,2]>-13.)]
 t=t[~((t[:,18]==14)&(t[:,2]<-36.))]
 t=t[np.argsort(-t[:,2],kind='stable')]
 solid=build(t[t[:,18]!=13],T)
 glass=build(t[t[:,18]==13],T)
 preview.obj.cache_clear();atlas.close()
 print('material',k,names,'faces',len(t),flush=True)
 return solid,glass,tex
def track():
 s=preview.Scenery(1);b=s.box
 def bar(x,y,w,h,c,m=0): b(x,y,-56,w,h,244,c,m)
 steel=(103,118,136);dark=(30,37,62);ice=(171,229,250);gold=(245,178,73)
 bar(0,-.492,6.38,.78,(116,121,140),2)
 bar(0,-1.2,5.62,.86,(74,87,109))
 for j in (-1,1):
  x=j*.75
  bar(x,.08,.144,.129,(75,83,110),2)
  bar(x,.145,.095,.043,(191,188,188),3)
  x=2.85*j
  bar(x,-.008,.54,.26,(177,174,158))
  bar(x,.14,.091,.021,gold,1)
  bar(x*.91,.01,.13,.045,(93,92,102),2)
  bar(x*1.13,-.363,.127,.45,dark)
  bar(x*1.159,-.429,.044,.069,(249,176,82),1)
  bar(x*1.167,-.531,.063,.026,(246,109,65),1)
  if j==-1:
   bar(x,.57,.061,.077,steel)
   bar(x,.97,.096,.12,dark)
   bar(x,.81,.09,.048,ice,1)
  for z in range(-170,61,5):
   b(x*1.167,-.43,z,.06,.112,.67,ice,1)
   if j==-1:b(x,.45,z,.128,1.11,.121,steel)
 for z in np.arange(-166,65,.615):
  b(0,.001,z,2.62,.077,.295,(182,184,181),2)
  for x in (-.75,.75):b(x,.051,z,.38,.043,.21,(35,47,64),2)
 for z in range(-167,66,23):
  b(0,-2.03,z,5.53,.88,1.98,steel)
  b(0,-6.86,z,3.19,10.12,1.77,(57,67,84))
  b(-3.069,.67,z,.34,1.64,.41,steel)
  b(-3.069,1.57,z,.37,.156,.43,gold,1)
 for z in range(-172,66,38):
  x=-2.797
  b(x,.29,z,.44,.76,.58,steel)
  b(x,3.43,z,.166,7.28,.205,steel)
  b(x+.081,3.51,z,.045,6.97,.149,dark)
  b(x+.109,3.08,z,.027,3.47,.09,ice,1)
  b(x,6.93,z,.51,.24,.187,dark)
  b(x,7.13,z,.14,.14,.14,(255,103,52),1)
  s.beam((x,6.91,z),(.47,6.36,z),.068,steel)
  s.beam((x,5.04,z),(-.49,6.46,z),.078,steel)
  s.beam((-1.63,5.69,z),(.051,5.39,z),.044,dark)
  for slot in range(6):b(x+.32+.084*slot,6.89-slot*.022,z,.046,.19,.19,(215,220,212))
  def sag(j):return (0,5.91+.53*((j-4)/4)**2,z-j*38/8)
  for j in range(8):
   s.beam(sag(j),sag(j+1),.019,dark)
   _,y,d=sag(j);b(0,(5.39+y)*.5,d,.016,y-5.39,.016,dark)
 bar(0,5.39,.02,.02,(38,42,67))
 return build(s.triangles(),G,False)
bridge=track()
def camera(index,q):
 # Camera arcs gradually across all six beats. A tiny per-beat recoil
 # ties the passing contact masts to the music without hiding the nose.
 u=(q+.5)/24.;beat=index+u; t=beat/6
 speed=[130,130,130,130,130,300][index]
 p=(q-11.5)*speed/216
 pulse=(1-u)**4
 a=39.2+5.2*sin(beat*1.3)-2.7*t-2.55*pulse
 if index==5:a+=1.8*u
 angle=radians(a)
 fov=42.8+1.45*cos(beat*1.4)+1.82*pulse
 dist=15.33+1.11*sin(beat*1.77)+.61*pulse
 if index==5:dist+=.17-2.62*u
 y=2.47+.79*sin(beat*1.28+.3)+(1.17 if index==2 else 0.)
 roll=1.77*sin(beat*1.15)+.63*pulse
 eye=np.array([sin(angle)*dist,y,cos(angle)*dist+p])
 delta=atan(.225*tan(radians(fov/2)))
 pan=angle-delta
 tar=eye+np.array([-sin(pan)*dist,2.05-y,-cos(pan)*dist])
 return eye,tar,fov,roll,p,speed
def set_dress(i):
 cubes,top,haze,sun,coat=stationset.build(keys[i])
 buffer=c.buffer(cubes);n=len(cubes)
 uv=c.vertex_array(U,[(buffer,'3f 3f 16x /i','pos','sz')])
 c.enable(gl.DEPTH_TEST);shadow.use();shadow.clear(depth=1.)
 uv.render(vertices=18,instances=n);uv.release()
 vao=c.vertex_array(L,[(buffer,'3f 3f 4f /i','pos','sz','pigment')])
 eye,tar,*_=camera(i,11.5)
 z=norm((eye-tar)*np.array([1.,0.,1.]));x=np.array([z[2],0.,-z[0]])
 a=[.155,-.121,.134,-.152,.093,-.116][i]
 xf=x*cos(a)-z*sin(a);zf=z*cos(a)+x*sin(a)
 origin=eye*np.array([1.,0.,1.])+(zf-z)*[152,110,143,150,166,161][i]
 az=norm(-z+x*sun[0]+np.array([0.,sun[1],0.]))
 L['basis'].write(np.array([xf,[0,1,0],zf],'f').tobytes());L['origin'].value=tuple(origin)
 L['sky'].value=top;L['haze'].value=haze
 L['solar'].value=tuple(norm(xf*1.10+np.array([0.,1.,0.])+zf*.62))
 S['zenith'].value=top;S['horizon'].value=haze
 S['sunDir'].value=tuple(az)
 S['openSea'].value=float(i==2)
 T['suncoat'].value=coat
 print('landscape',keys[i],n,flush=True)
 return vao,n,az,buffer
def render(i,q,model,land):
 eye,tar,ang,roll,p,speed=camera(i,q)
 vp,D,X,Y=proj(eye,tar,ang,roll)
 for pr in [T,G,L]:
  pr['vp'].write(vp.T.astype('f4').tobytes());pr['eye'].value=tuple(eye)
 for name,a in zip(['D','X','Y'],[D,X,Y]):S[name].value=tuple(a)
 S['viewpoint'].value=tuple(eye)
 G['base']=p;G['gap']=0.
 G['blur']=1.2
 T['offset'].value=(0.,0.,p);T['shed']=0.;T['blur']=0.
 ve=speed/216*.27
 P['flow'].value=(X[2]/np.dot(X,X)*ve*.5,Y[2]/np.dot(Y,Y)*ve*.5,D[2]*ve)
 vao,N,az,buf=land
 pSun=vp@np.array([*az,0])
 P['sun'].value=tuple(.5+.5*pSun[:2]/max(.01,pSun[3]))
 P['flare'].value=[.37,.37,.49,.47,.22,.43][i]
 P['impact'].value=((23.-q)/23.)**4*.27
 fbo.use();fbo.clear(depth=1.)
 c.enable(gl.DEPTH_TEST)
 solid,glass,tex=model
 tex.use(0);solid.render()
 c.enable(gl.BLEND)
 c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE)
 glass.render()
 c.disable(gl.BLEND)
 bridge.render()
 dep.use(5)
 L['mirror'].value=1.;vao.render(vertices=18,instances=N)
 L['mirror'].value=-1.;vao.render(vertices=18,instances=N)
 SVA.render(vertices=3)
 c.disable(gl.DEPTH_TEST)
 plate.use(3)
 final.use();PVA.render(vertices=3)
 return final.read(components=3,alignment=1)
def run():
 sample='--samples' in sys.argv or scout
 vid=work/'scene.mp4'
 if not sample:
  cmd='ffmpeg -nostdin -loglevel error -y -f rawvideo -pixel_format rgb24 -video_size 1920x1080 -framerate 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 1 -preset veryfast -g 24 -video_track_timescale 60000 -crf 12 -movflags +faststart'.split()
  enc=sp.Popen(cmd+[str(work/'part.mp4')],stdin=sp.PIPE)
 t0=time.monotonic()
 for i,k in enumerate(cars):
  if sample and '--key' in sys.argv and keys[i] not in sys.argv:continue
  land=set_dress(i); model=stock(k)
  for q in ((0,11,23) if '--edges' in sys.argv else (11,)) if sample else range(24):
   frame=render(i,q,model,land)
   if not sample:enc.stdin.write(frame)
   if q in [0,11,23]:
    im=Image.frombytes('RGB',(w,h),frame).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    name=('scout' if scout else 'f')+f'{24*i+q:03d}.jpg'
    im.save(work/name,quality=96,subsampling=0)
    print(i,k,q,round(time.monotonic()-t0,2),flush=True)
  for item in [land[0],land[3],*model]:item.release()
  del land,model
 if not sample:
  enc.stdin.close();assert enc.wait()==0
  (work/'part.mp4').replace(vid)
if __name__=='__main__':run()
