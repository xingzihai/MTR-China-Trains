"""UHD ink over dynamic diorama. Run from the project root after generating the mesh buffers."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
from types import ModuleType
from acut import samples
import sys,os,time
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parent
src=Path("Promo/Prism/Focus/source/ink").resolve()
cover=Path('film/cover/ink/ink4k.py')
for mod in ('camera','K','world'):sys.modules[mod]=ModuleType(mod)
import camera,K,world
def run(mod,path,code):
    mod.__file__=str(path)
    exec(compile(code,str(path),'exec'),mod.__dict__)
def swap(code,old,new):
    assert old in code,old
    return code.replace(old,new)
# Bring across double-resolution camera, birds, rotating petals, optical edge weights
# and original paper RNG stream. There is no cover layout or logo in this pass.
tmpl=cover.read_text().split('sys.argv = ')[0].replace('(here / "ink.cpp").write_text(cpp)','')
var={'__file__':str(out/'ink4k.py')}
exec(compile(tmpl,str(cover),'exec'),var)
os.environ.update(PRISM_TMP=str(out.parent),VELOCITY_TMP=str(out/'cache'),FOCUS_INK=str(out))
K.DoubleDraw=var['DoubleDraw']
run(K,out/'ink.py',var['png'])
if not (out/'paper.npy').exists(): np.save(out/'paper.npy',K.sky())
K.r.seed(713);K.rng=np.random.default_rng(713)
# Scope the cover's conservation of the HXD3D lettering to this locomotive.
cpp=swap(var['cpp'],'U *fiber){','U *fiber,int emblem){')
cpp=swap(cpp,'if((x>1254','if(emblem && ((x>1254')
cpp=swap(cpp,'&& y<1166)){','&& y<1166))){')
camera.cpp=cpp
body=(src/'camera.py').read_text()
body=body[:body.index('def woodgrain')]
body=body.replace('from prism import travel,detail,pix,stamp\nimport ink as K','import K')
body=body.replace("C=(prism/'ink.cpp').read_text()","C=cpp")
body=body[:body.index(' R=(review/')] + " return compile_so('paint',C)\n"+body[body.index('lib=make()'):]
body=body.replace("'-O3',","'-O3','-fopenmp',")
body=body.replace('if(y<430&&birds[idx]', 'if(y<860&&birds[idx]')
body=body.replace('int(1732-2.15f*g[1]-phase*30+.14f*(fx-720))','int(2*(1732-2.15f*g[1]-phase*30+.14f*(fx-720)))')
body=body.replace('int(140+fy*.49f)','int(2*(140+fy*.49f))')
body=body.replace('lib.develop.argtypes=[arr]*3','lib.develop.argtypes=[arr]*3+[ct.c_int]')
body=body.replace('lib.develop(car,raw,paper)','lib.develop(car,raw,paper,k=="hxd3d")')
body=body.replace('lib.roll.argtypes=[arr]*4+[ct.c_float]','').replace('lib.roll.restype=','').replace('glass=make_window()','')
body=body.replace('W,H=1920,1080','W,H=3840,2160')
body=body[:body.index(' pix[:,:,2::-1]=img')]+' return img\n'
# The source clock is now fractional. Only index operations are discrete.
body=swap(body,'cars[i//24]','cars[int(i//24)]')
body=swap(body,'cars[:i//24]','cars[:int(i//24)]')
body=swap(body,'pg=max(0,i/(cnt-1))','pg=min(1.,max(0.,i/(cnt-1)))')
run(camera,src/'camera.py',body)
# The camera uses original 1080p film coordinates throughout. Each cuboid is newly
# rasterized into 2x dimensions at four samples per UHD pixel, including AO.
sand=(src/'sandbox.cpp').read_text()
sand=swap(sand,'W=2304,H=752','W=4608,H=1504')
sand=swap(sand,'(p.x+192)*S,(hy-p.y-p.z*pitch)*S','(p.x+192)*S*2,(hy-p.y-p.z*pitch)*S*2')
sand=swap(sand,'float edge=min(min(q,1.f-q)','us*=.5f;vs*=.5f;float edge=min(min(q,1.f-q)')
sand=swap(sand,'x>=5&&y>=5&&x<W-5&&y<H-5','x>=8&&y>=8&&x<W-8&&y<H-8')
sand=swap(sand,'{2,-2,2*WW,-2*WW}','{4,-4,4*WW,-4*WW}')
# Hold positions of clouds and sunset. Keep paper stipple sharp.
pre,tail=sand.split('extern "C" void sky')
sky,tail=tail.split('extern "C" void render')
sky=swap(sky,'for(int y=0;y<H;y++){','for(int yy=0;yy<H;yy++){float y=yy*.5f-.25f;')
sky=swap(sky,'for(int x=0;x<W;x++){','for(int xx2=0;xx2<W;xx2++){float x=xx2*.5f-.25f;')
sky=swap(sky,'randp(y*93493+x)','randp(yy*93493+xx2)')
sky=swap(sky,'dst+(y*W+x)*3','dst+(yy*W+xx2)*3')
tail=swap(tail,'float p=192+d*v[k];','float p=2*(192+d*v[k]);')
tail=swap(tail,'constexpr int width=1920;','constexpr int width=3840;\n #pragma omp parallel for num_threads(4) schedule(static)')
tail=swap(tail,'for(int y=0;y<1080;y++){','for(int yy=0;yy<2160;yy++){float y=yy*.5f-.25f;')
tail=swap(tail,'int iy=int(y-1.81f*wy);','float iy=y-1.81f*wy;')
tail=swap(tail,'clamp(iy,0,H-1)','clamp(int(2*iy+.5f),0,H-1)')
tail=swap(tail,'min(y,H-1)','min(yy,H-1)')
tail=swap(tail,'for(int x=0;x<width;x++){','for(int xx=0;xx<width;xx++){int x=xx/2;')
tail=swap(tail,'int sx=x;','int sx=xx;')
tail=swap(tail,'if(y>=618)sx+=int(side+wr*4.2f*(randp(x/54+y*71)-.5f));','if(y>=618)sx+=int(2*(side+wr*4.2f*(randp(x/54+int(y)*71)-.5f)));')
tail=swap(tail,'sx=clamp(sx,-45,1959);','sx=clamp(sx,-90,3918);')
tail=swap(tail,'(sx-cx)','(.5f*sx-cx)')
tail=swap(tail,'(sx-sunx)','(.5f*sx-sunx)')
tail=swap(tail,'if(y<H)b=lay(b,fore,x+dx','if(yy<H)b=lay(b,fore,xx+dx')
tail=swap(tail,'dst+3*(y*width+x)','dst+3*(yy*width+xx)')
camera.sand=pre+'extern "C" void sky'+sky+'extern "C" void render'+tail
data=(src/'world.py').read_text()
data=swap(data,"(here/'sandbox.cpp').read_text()","__import__('camera').sand")
data=swap(data,'W,H=2304,752','W,H=4608,1504')
data=swap(data,'(1080,1920,3)','(2160,3840,3)')
data=swap(data,'lru_cache(2)','lru_cache(1)')
run(world,src/'world.py',data)
t=time.monotonic()
for cell,k in enumerate(K.story['all']):
    clock=samples(k)
    for n,local in clock:
        if '--all' not in sys.argv and n!=len(clock)//2 and not (k=='ss8' and n==len(clock)-1):continue
        p=out/'frames'/k/f'{n:03d}.png'
        if p.exists():continue
        p.parent.mkdir(exist_ok=True,parents=True)
        assert 0 <= local < 24
        a=camera.inkframe('all',cell*24+local,world.render_scene)
        tmp=p.with_suffix('.part')
        import fastpng;fastpng.save(tmp,a)
        tmp.replace(p)
        if n%4==3 or n+1==len(clock):print(k,n+1,'/',len(clock),round(time.monotonic()-t,2),flush=True)
