# SPDX-License-Identifier: AGPL-3.0-only
"""Adapt the 3D scene sources to UHD without modifying the project."""
import sys,os
from pathlib import Path
d=Path(__file__).parent
def next_line(s,prefix,replacement):
 old, = [line for line in s.splitlines() if line.startswith(prefix)]
 return s.replace(old,replacement)
def scale(path,new,changes):
 src=Path(path);s=src.read_text()
 for a,b in changes:
  assert a in s,a
  s=s.replace(a,b)
 if new == "mesh.py":
  s = next_line(s, "work=Path(os.getenv(", 'work=Path(os.environ["VELOCITY_TMP"])')
 if new == "uhdshot.py":
  s = next_line(s, "work=Path(os.getenv(", "work=Path(os.environ['COAST_TMP']);work.mkdir(parents=True,exist_ok=True)")
 target=d/new
 if target.exists() and target.read_text()==s:return
 tmp=target.with_name(new+f".{os.getpid()}.tmp")
 tmp.write_text(s)
 tmp.replace(target)
assert Path('Fine/Rail/pack').is_dir()
scale("Promo/Velocity/source/vehicle.py","mesh.py",[
 ("preview.train(vehicles,chosen)","preview.train(vehicles,chosen,car)"),
 ("W,H=1920,1080","W,H=3840,2160"),
 ("fine=src.parents[2]/'Fine'","fine=Path.cwd()/'Fine'"),
 ("f=2500","f=5000"),("335,f","670,f"),("114/H","228/H"),
 ("ctx.gc_mode='auto'","assert 'Intel' in ctx.info['GL_RENDERER'], ctx.info['GL_RENDERER']\nprint(ctx.info['GL_RENDERER'],flush=True)\nctx.gc_mode='auto'"),
 ("(2048,2048)","(4096,4096)"),("*.00047","*.00024"),
 ("tex.use(0)","tex.anisotropy=min(ctx.max_anisotropy,16);tex.use(0)"),
])
scale("Promo/Prism/Island/source/coast/trainshot.py","uhdshot.py",[
 ("folder=Path(__file__).resolve().parent","folder=Path.cwd()/'Promo/Prism/Island/source/coast'"),
 ("c.gc_mode='auto'","assert 'Intel' in c.info['GL_RENDERER'],c.info['GL_RENDERER']\nprint(c.info['GL_RENDERER'],flush=True)\nc.gc_mode='auto'"),
 ("w,h=1920,1080","w,h=3840,2160"),("(2560,2560)","(4096,4096)"),
 ("fbo=c.framebuffer([plate],c.depth_renderbuffer((w,h)))","resolve=c.framebuffer([plate])\nfbo=c.simple_framebuffer((w,h),components=4,samples=4)")
])
scale("film/edit/motion/coast/coast.cpp","coast.cpp",[
 ("W=1920,H=1080","W=3840,H=2160"),
 ("(j-620.f)/277.f","(j-1240.f)/554.f"),
 ("return skyat(90+int(560*(.50f+.44f*sinf(i*.003f+j*.007f-1.6f*u))),127+int(376.f*sat((j-60)*.0016f)));","return skyat(180+int(1120*(.50f+.44f*sinf(i*.003f+j*.007f-1.6f*u))),254+int(752.f*sat((j-60)*.0016f)));"),
 ("for(int i=0;i<W;i++){\n  float u=(i-959.5f)/focus;","for(int i=0;i<W;i++){\n  float u=((i+.5f)*.5f-960.f)/focus;"),
 ("for(int j=0;j<H;j++){","for(int jj=0;jj<H;jj++){\n  float j=(jj+.5f)*.5f-.5f;"),
 ("for(int i=0;i<W;i++){\n   int idx=(j*W+i)*4;","for(int ii=0;ii<W;ii++){\n   float i=(ii+.5f)*.5f-.5f;\n   int idx=(jj*W+ii)*4;"),
 ("const auto &v=cols[i]","const auto &v=cols[ii]"),
 ("base=atls.skyat(i,j)","base=atls.skyat(ii,jj)"),
 ("auto b=veh+(mirror*W+i)*4;","auto b=veh+(mirror*W+ii)*4;"),
 ("h=j%48","h=fmodf(j,48.f)")
])
s=Path("film/edit/motion/coast/match.py").read_text().split('def run():')[0].replace("import trainshot as camera","import uhdshot as camera").replace("return camera.plate.read(alignment=1)","c.copy_framebuffer(camera.resolve,camera.fbo)\n return camera.plate.read(alignment=1)").replace("(1080,1920,4)","(2160,3840,4)")
(d/"uhd.py").write_text(s+'''def run():
 t=time.monotonic()
 for i,key in enumerate(camera.keys[:5]):
  if '--only' in sys.argv and not key in sys.argv: continue
  set_=camera.set_dress(i)
  folder=out/'frames'/key
  folder.mkdir(exist_ok=True)
  mesh=np.memmap(out/'frames'/(key+'.buf'),mode='r',dtype='u1')
  assert mesh.size==3840*2160*8
  from acut import samples
  for idx,q in samples(key):
   if '--samples' in sys.argv and idx!=11:continue
   dest=folder/f'{idx:03d}.png'
   if dest.exists() and '--force' not in sys.argv:continue
   world=np.frombuffer(render_land(i,q,set_),dtype='u1')
   assert world.size==3840*2160*4
   p=(q-11.5)*130/216
   m=19.2*58-.7+p
   lib.frame(pix,mesh,world,0,m,130.,max(0,1-q/9)**2,.78,51+i*.8+q/60,0,2,0.,0.,10,(q+.5)/24.)
   im=camera.Image.frombuffer('RGBA',(3840,2160),pix,'raw','BGRA',0,1).convert('RGB')
   im.save(dest.with_suffix('.part'),'PNG',compress_level=1)
   dest.with_suffix('.part').replace(dest)
   if idx in (0,11,len(samples(key))-1):
    im.resize((960,540),camera.Image.Resampling.LANCZOS).save(out/f'{key}-{idx:02d}.png')
    print(key,q,round(time.monotonic()-t,1),flush=True)
  for item in [set_[0],set_[3]]:item.release()
if __name__=='__main__':run()
''')
