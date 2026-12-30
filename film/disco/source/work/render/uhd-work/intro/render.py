# SPDX-License-Identifier: AGPL-3.0-only
"""Reconstruct the two 4K Shanghai Maglev tunnel cameras directly on Precision."""
import ctypes as ct,functools,json,sys,os,random,subprocess as sp,time
from pathlib import Path
from math import *
import numpy as np
from PIL import Image
import skia as sk
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fastpng
import retime
base=Path.cwd()
work=Path(__file__).resolve().parent
frames=work/'frames'
frames.mkdir(exist_ok=True)
pr=base/'Promo/Prism'
shift=base/'Promo/Shift/source'
os.environ.update(VELOCITY_TMP=str(work),SHIFT_TMP=str(work),OMP_NUM_THREADS='4',OMP_THREAD_LIMIT='4',OMP_WAIT_POLICY='PASSIVE',OPENBLAS_NUM_THREADS='1',EGL_PLATFORM='surfaceless')
def chunk(src,first,last):
    a=src.index(first)
    return src[a:src.index(last,a)]
def camera():
    src=shift/'launch.py'
    text=src.read_text().split("if __name__=='__main__':")[0]
    # Double the drawing surface and both heads' focal lengths. Draw the
    # projected flare on the same 4K framebuffer with 1080 design coordinates.
    for a,b in [
      ("preview.train(vehicles,[q['id'] for q in train['formation'][:2]])",
       "preview.train(vehicles,[q['id'] for q in train['formation'][:2]],card=train)"),
      ('W,H=1920,1080','W,H=3840,2160'),
      ('ctx.gc_mode=',"assert 'Intel' in ctx.info['GL_RENDERER'];print(ctx.info['GL_RENDERER'],flush=True)\nctx.gc_mode="),
      ('(2048,2048)','(4096,4096)'),
      ('tex.build_mipmaps(0,3);','tex.build_mipmaps(0,3);tex.anisotropy=16.;'),
      ('layout(location=1) out vec4 data;', 'vec4 data;'),
      ('samples=aa) for _ in range(2)', 'samples=aa) for _ in range(1)'),
      ('gl_FragCoord.xy-', 'gl_FragCoord.xy*.5-'),
      ('cv=surf.getCanvas()', 'cv=surf.getCanvas();cv.scale(2.,2.)'),
      (' cam=view(h,', ' F*=2\n cam=view(h,'),
      ]:
        assert a in text,a
        text=text.replace(a,b)
    namespace={'__file__':str(src),'__name__':'launch_uhd'}
    exec(compile(text,str(src),'exec'),namespace)
    print('Precision assets', namespace['fine'],'formation',[(a['id']) for a in namespace['train']['formation'][:2]],len(namespace['t']),'triangles',flush=True)
    # Reuse the original source replacement for the opening macro orbit.
    override=chunk(ignite,'start=src.index(', 'namespace=vars(camera)')
    scope={'src':chunk(text,'def shot(i):',' return frame,vp')+' return frame,vp\n'}
    common=namespace['shot']
    exec(override,scope)
    exec(scope['src'].replace(' cam=view(h,',' F*=2\n cam=view(h,'),namespace)
    return namespace['shot'],common

def optics():
    src=(pr/'source/glass.cpp').read_text().split('extern "C" void drops')[0]
    # Upgrade all data buffers and bilinear reads. Sprocket/gate design
    # coordinates and hit timing stay fixed; grain has one sample per UHD pixel.
    for a,b in [
      ('W=1920,H=1080','W=3840,H=2160'),
      ('int mode,int frame,int frames','int mode,float frame,int frames'),
      ('frame/24%2','int(frame)/24%2'),
      ('u=clamp(u,0.f,1918.99f)','u=clamp(2*u+.5f,0.f,3838.99f)'),
      ('v=clamp(v,0.f,1078.99f)','v=clamp(2*v+.5f,0.f,2158.99f)'),
      ('*W,dust2','*1920,dust2'),('rand2(frame/12,16)*W','rand2(frame/12,16)*1920'),
      ('for(int x=0;x<W;x++){','for(int X=0;X<W;X++){ float x=(X+.5f)*.5f-.5f;'),
      ('for(int y=0;y<H;y++){','for(int Y=0;Y<H;Y++){ float y=(Y+.5f)*.5f-.5f;'),
      ('rand2(x,y+frame*H)','rand2(X,Y+frame*H)'),
      ('int i=(y*W+x)*4','int i=(Y*W+X)*4'),
      ('min(x,W-1-x)','min(x,1919.f-x)'),
      ('x%48<=1||y%48<=1','X%96<4||Y%96<4')]:
        assert a in src,a
        src=src.replace(a,b)
    cpp=work/'glass.cpp'
    so=work/'glass.so'
    if not cpp.exists() or cpp.read_text()!=src or not so.exists():
        cpp.write_text(src)
        sp.run('g++ -O3 -std=c++17 -ffast-math -fopenmp -fPIC -march=native -shared'.split()+[str(cpp),'-o',str(so)],check=True)
    return ct.CDLL(str(so))

ignite=(pr/'Review/source/ignite.py').read_text()
prism=(pr/'source/prism.py').read_text()
finish_src=(shift/'finish.py').read_text()
W,H=1920,1080 # vector and camera coordinate units, not buffer dimensions
pix=np.empty((2160,3840,4),dtype='u1')
surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.Make(3840,2160,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType),pix)
cv=surf.getCanvas()
cv.scale(2.,2.)
exec(chunk((base/'Promo/Velocity/source/cut.py').read_text(),"F='#F8FAFF'",'def mark('))
exec(chunk(finish_src,"ICE='#56F6FF'",'narrow='))
exec(chunk(finish_src,'def stroke(','def logo('))
exec(chunk(finish_src,'def wordmark(','def open_title('))
exec(chunk((shift/'travel.py').read_text(),'def gradient(','def frame('))
stub=optics()
imptr=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
stub.optics.argtypes=[imptr,imptr]+[ct.c_int,ct.c_float,ct.c_int]+[ct.c_float]*5+[ct.c_int]
stub.optics.restype=None
spare=np.empty_like(pix)
nt=2
exec(chunk(prism,'def optic(','def cap('))
exec(chunk(prism,'def print_copy(','def launch('))
exec(chunk(ignite,'def rush(','def compile_intro(').replace('154 款编组','170 款编组').replace("if 'music' not in sys.argv:",'if False:'))
def draw():
    macro,common=camera()
    start=time.monotonic()
    selected=set(map(int,sys.argv[1:]))
    for idx,n in retime.samples(0,96):
        if selected and idx not in selected:continue
        path=frames/f'{idx:03d}.png'
        if path.exists():continue
        frame=(macro if n<24 else common)(n)[0]
        if n>=40:
            offset=.14 if n<72 else .235
            # Same three temporal samples as the original 60p tunnel pass.
            mix=common(n-offset)[0].astype('u2')
            mix+=common(n+offset)[0]
            mix+=frame
            frame[:]=mix//3
            del mix
        pix[:]=frame[:,:,[2,1,0,3]]
        finish(n)
        fastpng.save(path.with_suffix('.tmp'),pix[:,:,2::-1])
        path.with_suffix('.tmp').replace(path)
        print(idx,n,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':draw()
