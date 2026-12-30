# SPDX-License-Identifier: AGPL-3.0-only
"""Native Shanghai TR08 plate. Run from a checkout of MTR-China-Trains Precision."""
import os,sys,time,hashlib,json
from pathlib import Path
from math import sin,pi
import skia as sk
import numpy as np
home=Path(__file__).resolve().parent
sys.path[:0]=[str(home),str(home.parent/'end')]
os.environ['SHIFT_TMP']=str(home)
os.environ.pop('MTR_PREVIEW_PACK',None)
from mini import install
import fastpng
from retime import samples
project=(Path.cwd()/'Promo').resolve()
source=project/'Shift/source/atlas.py'
script=project/'Prism/Review/source/fly.py'
pr=script.read_text()
exec(pr[pr.index("s=source.read_text()"):pr.index("ns={'__file__'")])
s=install(s)
swap("p.train(v,[q['id'] for q in spec['formation']])","p.train(v,[q['id'] for q in spec['formation']],card=spec)")
swap("ctx.gc_mode='auto'", """ctx.gc_mode='auto'
print('GPU',ctx.info['GL_RENDERER'],flush=True)
assert 'Intel' in ctx.info['GL_RENDERER']""")
swap('W,H=1920,1080','W,H=3840,2160')
swap(' eye=np.array([-.0,13.94-.16*chase,z])',' f*=2\n eye=np.array([-.0,13.94-.16*chase,z])')
swap('.465/1920.,.465/1080.', '.465/3840.,.465/2160.')
swap('fb=ctx.simple_framebuffer((W,H),components=4,samples=0)','fb=ctx.simple_framebuffer((W,H),components=4,samples=4)')
swap("img.build_mipmaps(0,4)","img.build_mipmaps();img.anisotropy=8.")
s=s.replace('4./W','8./W').replace('4./H','8./H').replace('15./W','30./W').replace('15./H','30./H')
# Cull only background vehicles entirely outside the frustum.
swap('   micro=sets[sid]','''   local=vec+np.array([0.,2.2,0.])-eye
   depth=-np.dot(Z,local)
   if depth<-10. or abs(np.dot(X,local))>10.+(depth+10.)*W/(2*f) or abs(np.dot(Y,local))>10.+(depth+10.)*H/(2*f):continue
   micro=sets[sid]''')
ns={'__file__':str(source),'__name__':'fly_scene'}
exec(compile(s,str(source),'exec'),ns)
draw=ns['draw']
W,H=3840,2160
def clamp(x):return max(0.,min(1.,x))
def ccol(c,a=1):return (round(255*clamp(a))<<24)|int(c[1:],16)
def strong(q,size=8):return (1-clamp(q/size))**2
def smooth(x):u=clamp(x);return u*u*(3-2*u)
def shade(x,y,w,h,cc,a,b):
 p=sk.Paint(Shader=sk.GradientShader.MakeLinear([(x,y),(x,y+h)],[ccol(cc,a),ccol(cc,b)]))
 cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),p)
travel=(project/'Shift/source/travel.py').read_text()
exec(travel[travel.index('def glow2('):travel.index('sample=sk.SamplingOptions(')])
def frame(q):
 global cv
 offset=2.8*sin(max(0.,min(1.,(q-46)/71.))*pi*2)
 def sample(delta=0):
  return np.frombuffer(draw(q+offset+delta,'all'),dtype='u1').reshape(H,W,3)[::-1]
 if 1<=q<=54:
  if 10<=q<=14 or 27<=q<=32:steps=(-.245,-.164,-.082,.082,.164,.245)
  else:
   w=.134 if q<10 else .202
   steps=(-w,w)
  acc=sample().astype('u2')*2
  for step in steps:acc+=sample(step)
  count=len(steps)+2
  acc+=count//2;acc//=count
  rgb=acc.astype('u1')
 else:rgb=sample().copy()
 if q>=72 or q<12:
  pixels=np.empty((H,W,4),'u1')
  pixels[:,:,:3]=rgb[:,:,::-1];pixels[:,:,3]=255
  cv=sk.Canvas(pixels,colorType=sk.ColorType.kBGRA_8888_ColorType)
  cv.scale(2.,2.)
  if q<=9:glow2(1760-222*q,550,685,540,'#77D8FF',.35*strong(q,10))
  if q<12:
   power=1-smooth((q-6)/6)
   glow2(1588-226*power,895,310,83,'#FF6637',.49*power)
   fade=(1-clamp(q/(24*.44)))**3
   if fade>.001:glow2(1343+430*1.15,1010,147,26,'#FF673E',.44*fade)
  if q>=72:shade(0,0,1920,142,'#020813',.82,0)
  rgb=pixels[:,:,2::-1].copy()
 return rgb
def provenance():
 root=Path.cwd()
 pack=ns['p'].ROOT
 records=[]
 def log(path):
  records.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+str(path.relative_to(root)))
 log(source);log(script);log(pack/'gallery/catalog.js');log(pack/'pack/assets/mtr/mtr_custom_resources.json')
 for key in ['smt','lj','byd','nh','wu1','tpbr']:
  for id in {a['id'] for a in ns['candidates'][key]['formation']}:
   for prop in ['models','bogie1Models','bogie2Models']:
    for model in ns['v'][id][prop]:
     for attr in ['modelResource','modelPropertiesResource','positionDefinitionsResource','textureResource']:
      if attr not in model:continue
      path=ns['p'].resource(model[attr])
      if path.is_file():log(path)
 (home/'inputs.sha256').write_text('\n'.join(sorted(set(records)))+'\n')
 print('Primary model',[car['id'] for car in ns['spec']['formation']],flush=True)
if __name__=='__main__':
 provenance()
 t0=time.monotonic()
 folder=home/'frames/smt'
 folder.mkdir(exist_ok=True,parents=True)
 selection=set(map(int,sys.argv[1:]))
 for local,t in samples(4152,4272):
  if selection and local not in selection:continue
  q=t-4152
  dst=folder/f'{local:03d}.png'
  if dst.exists():continue
  a=frame(q)
  tmp=dst.with_suffix('.part')
  fastpng.save(tmp,a)
  tmp.replace(dst)
  print(q,round(time.monotonic()-t0,2),flush=True)
