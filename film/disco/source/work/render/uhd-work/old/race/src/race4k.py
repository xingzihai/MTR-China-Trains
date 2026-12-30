# SPDX-License-Identifier: AGPL-3.0-only
"""From the MTR-China-Trains checkout run python3 /.../race4k.py all.
FRAMES can restrict output to a set of comma-separated new indices within this scene.
Re-use the original setup, Earth-relative rail movement and scene geometry.
Optical effect positions stay in the film's familiar 1920x1080 reference space.
"""
from pathlib import Path
import os,sys
os.environ.update(OMP_NUM_THREADS='4',OMP_THREAD_LIMIT='4',OPENBLAS_NUM_THREADS='1',OMP_WAIT_POLICY='PASSIVE')
outdir=Path(os.getenv("RACE4K_OUT",Path(__file__).resolve().parent.parent))
os.environ["MATCH_SHOTS"]=str(outdir)
(outdir/'frames').mkdir(parents=True,exist_ok=True)
rigpath=Path('film/edit/camera/rig.py').resolve()
code=rigpath.read_text()
def rep(a,b):
 global code
 assert a in code,a
 code=code.replace(a,b)
rep('pix=np.zeros((1080,1920,4)','pix=np.zeros((2160,3840,4)')
rep("opt={**globals()", '''surge=surge.replace("str(src/'surge.cpp')","str(P/'surge.cpp')")
opt={**globals()''')
rep("str(src/'source/comic.cpp')","str(Path(build)/'comic.cpp')")
rep(" subprocess.run(['g++'",""" # First 96 frames do not use the comic branch. Keep the track light
 # projection and the separate rival/lead grades from the active path.
 source=(src/'source/comic.cpp').read_text()
 source=source.replace("W=1920,H=1080","W=3840,H=2160")
 source=source.split('   float gap=u+')[0]+'''
   float x=(u+.5f)*.5f-.5f,y=(v+.5f)*.5f-.5f;
   int a=u,b=v;
 '''+source[source.index('   auto q=pic+'):source.index('   float powe=rr;')]+'''}}}'''
 source=source.replace(' for(int v=0;v<H;v++){',' #pragma omp parallel for num_threads(4) schedule(static)\\n for(int v=0;v<H;v++){')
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
sub('round(phase(n))', 'phase(n)')
sub("ns['run'](sys.argv[1],1920,0,sys.argv[2] if len(sys.argv)>2 else 'movie')","ns['run'](sys.argv[1],3840,4,os.environ.get('FRAMES','all'))")
sub(" exec(compile(s,str(base),'exec'),ns)",''' change("i//24","int(i//24)")
 s=s.split(' def jpeg(frame,i):')[0]+"""
 from filmclock import chase
 requested=None if mode=='all' else set(map(int,mode.split(',')))
 for number,(output_index,i,key) in enumerate(chase(fleet[ver],'race')):
  if requested is not None and number not in requested:continue
  name=out/'frames'/f'{output_index:03d}.png'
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
