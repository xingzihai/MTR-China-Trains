# SPDX-License-Identifier: AGPL-3.0-only
"""From the MTR-China-Trains checkout run python3 /.../dash4k.py all.
FRAMES can restrict output to a set of comma-separated new indices within this scene.
Re-use the original setup, Earth-relative rail movement and scene geometry.
Optical effect positions stay in the film's familiar 1920x1080 reference space.
"""
from pathlib import Path
import os,sys
os.environ.update(OMP_NUM_THREADS='4',OMP_THREAD_LIMIT='4',OPENBLAS_NUM_THREADS='1',OMP_WAIT_POLICY='PASSIVE')
outdir=Path(os.getenv("DASH4K_OUT",Path(__file__).resolve().parent.parent))
os.environ["MATCH_SHOTS"]=str(outdir)
(outdir/'frames').mkdir(parents=True,exist_ok=True)
rigpath=Path('film/edit/camera/rig.py').resolve()
code=rigpath.read_text()
# Discard the first four-beat retiming and its special foreground cue.
code=code[:code.index("sub(\" ns['run']")] + code[code.index('sub(" stamp(ver,'):]
def rep(a,b):
 global code
 assert a in code,a
 code=code.replace(a,b)
rep('pix=np.zeros((1080,1920,4)','pix=np.zeros((2160,3840,4)')
rep("opt={**globals()", '''surge=surge.replace("str(src/'surge.cpp')","str(P/'surge.cpp')")
opt={"strong":lambda q,size=8:(1.-min(max(q/size,0.),1.))**2,**globals()''')
rep("str(src/'source/comic.cpp')","str(Path(build)/'comic.cpp')")
rep(" subprocess.run(['g++'",""" # Keep the choreography and virtual canvas in half-scale coordinates.
 source=(src/'source/comic.cpp').read_text()
 source=source.replace("W=1920,H=1080","W=3840,H=2160")
 source=source.replace(' for(int v=0;v<H;v++){',' #pragma omp parallel for num_threads(4) schedule(static)\\n for(int py=0;py<H;py++){float v=(py+.5f)*.5f-.5f;')
 source=source.replace('for(int u=0;u<W;u++){','for(int px=0;px<W;px++){float u=(px+.5f)*.5f-.5f;')
 source=source.replace('*(v*W+u)','*(py*W+px)').replace('x=clamp(x,','x=clamp(2*x+.5f,').replace('y=clamp(y,','y=clamp(2*y+.5f,')
 source=source.replace('light(g+4,x,y,','light(g+4,x*.5f-.25f,y*.5f-.25f,').replace('light(g+10,x,y,','light(g+10,x*.5f-.25f,y*.5f-.25f,')
 source=source.replace('lum(s-6','lum(s-12').replace('lum(s+6','lum(s+12')
 source=source.replace('m[3]','m[6]').replace('m[-3]','m[-6]').replace('m[W*3]','m[W*6]').replace('m[-W*3]','m[-W*6]')
 source=source.replace('clamp(a,5,W-6)','clamp(a,7,W-8)').replace('clamp(b,5,H-6)','clamp(b,7,H-8)')
 source=source.replace('min(u,W-1-u),min(v,H-v-1)','min(u,1919.f-u),min(v,1079.f-v)').replace('u*4519+v*9575','px*4519+py*9575')
 source=source.replace('float side,int i,float top','float side,float i,float top').replace('float* g,int i,int full','float* g,float i,int full')
 source=source.replace('int k=i-base,n=i-end','float k=i-base,n=i-end').replace('(i%24)','fmodf(i,24.f)')
 (Path(build)/'comic.cpp').write_text(source)
 glass=(src/'source/glass.cpp').read_text().split('extern "C" void optics')[0]
 glass=glass.replace("W=1920,H=1080","W=3840,H=2160").replace('1918.99f','3838.99f').replace('1078.99f','2158.99f')
 (Path(build)/'glass.cpp').write_text(glass)
 surge=(src/'Review/source/surge.cpp').read_text()
 surge=surge.replace('for(int y=0;y<H;++y){','for(int Y=0;Y<H;++Y){ float y=(Y+.5f)*.5f-.5f;')
 surge=surge.replace('for(int x=0;x<W;x++) {','for(int X=0;X<W;X++) { float x=(X+.5f)*.5f-.5f;')
 surge=surge.replace('sample(src,a,b)','sample(src,2*a+.5f,2*b+.5f)').replace('int(a-i*l+.5f)','int(2*(a-i*l)+1.f)').replace('int(b-i*m+.5f)','int(2*(b-i*m)+1.f)').replace('put(out+(y*W+x)','put(out+(Y*W+X)')
 (Path(build)/'surge.cpp').write_text(surge)
 subprocess.run(['g++'""")
trailer=code[code.index('globals_for_shot='):]
exec(code[:code.index('globals_for_shot=')],globals())
sub('1080,1920,3','2160,3840,3')
sub('ct.c_int,ct.c_int]', 'ct.c_float,ct.c_int]')
sub('pars=data(round(ii))','pars=data(ii)')
sub("ns['run'](sys.argv[1],1920,0,sys.argv[2] if len(sys.argv)>2 else 'movie')","ns['run'](sys.argv[1],3840,4,os.environ.get('FRAMES','all'))")
sub(" exec(compile(s,str(base),'exec'),ns)",''' change("i//24","int(i//24)")
 s=s.split(' def jpeg(frame,i):')[0]+"""
 from filmclock import chase
 requested=None if mode=='all' else set(map(int,mode.split(',')))
 for number,(output_index,i,key) in enumerate(chase(fleet[ver],'dash')):
  if requested is not None and number not in requested:continue
  name=out/'frames'/key/f'{output_index:03d}.png'
  name.parent.mkdir(exist_ok=True,parents=True)
  if name.exists():continue
  frame,k=render(i)
  assert k==key,(i,k,key)
  im=Image.frombuffer('RGBA',(w,h),frame,'raw','BGRA',0,1).convert('RGB')
  import fastpr;fastpr.image(name.with_suffix('.tmp'),im)
  name.with_suffix('.tmp').replace(name)
  print(number,k,i,round(time.monotonic()-t0,2),flush=True)
 """
 change("context.gc_mode='auto'", """context.gc_mode='auto'
print(context.info['GL_RENDERER'],flush=True)
assert 'intel' in context.info['GL_RENDERER'].lower()""")
 change("tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR","tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR;tex.anisotropy=16.")
 change("dep=c.depth_texture((2560,2560))","dep=c.depth_texture((4096,4096))")
 change(" fbo=c.framebuffer([plate,mask],c.depth_renderbuffer((w,h)))",""" ms=[c.renderbuffer((w,h),j,samples=samples) for j in (4,1)]
 fbo=c.framebuffer(ms,c.depth_renderbuffer((w,h),samples=samples))
 resolve=[(c.framebuffer([t]),c.framebuffer([srcbuf])) for t,srcbuf in zip((plate,mask),ms)]""")
 change("  plate.repeat_x=plate.repeat_y=False;plate.use(3)","  for to,frm in resolve:c.copy_framebuffer(to,frm)"+chr(10)+"  plate.repeat_x=plate.repeat_y=False;plate.use(3)")
 exec(compile(s,str(base),'exec'),ns)''')
exec(trailer,globals())
