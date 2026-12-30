# SPDX-License-Identifier: AGPL-3.0-only
"""Rebuild 120 / 124 with the original port, lens and edit, on a 3840x2160 canvas."""
from pathlib import Path
from types import SimpleNamespace
import csv,json,sys,ctypes as ct,subprocess as sp,time
import numpy as np
import skia as sk
import fastpng
from retime import samples
base=Path.cwd()
dst=Path(__file__).resolve().parent
source=base/'Promo'
def adapt(s,a,b):
    assert a in s,a
    return s.replace(a,b,1)

def scene():
    # Restore only the data inputs of the historic shot, not its frame cache.
    cat=json.loads((base/'Fine/Rail/gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
    catalog={c['key']:dict(c,section='Rail') for c in cat}
    full=[row[-1] for row in list(csv.reader((source/'Shift/逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]]
    ns=dict(cut=SimpleNamespace(base=base,full=full,catalog=catalog))
    filename=source/'Shift/source/freight.py'
    s=filename.read_text().split('def main():')[0]
    s=s[:s.index('import cut')]+s[s.index('fleet=cut.full'):]
    s=adapt(s,"['Rail','Metro']","['Rail']")
    s=adapt(s,'fleet[i//24]','fleet[int(i//24)]')
    s=adapt(s,"ctx.gc_mode='auto'","ctx.gc_mode='auto';print(ctx.info['GL_RENDERER'],flush=True);assert 'intel' in ctx.info['GL_RENDERER'].lower()")
    s=adapt(s,"[(2048,4096),(1024,4096)]","[(4096,4096),(2048,4096)]")
    s=adapt(s,"self.texture.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR","self.texture.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR; self.texture.anisotropy=8.")
    s=adapt(s,"data,img=pack.train(vehicles,use)","data,img=pack.train(vehicles,use,card=c);print('Precision Fine/Rail',k,use,data.shape,img.size,flush=True)")
    # These are painted steel containers. The passenger-car blue-glass heuristic
    # would misclassify the lower half of the material in between the ribs.
    s=adapt(s,'bool window=glass||(p.y>1.60&&p.y<3.48&&c.b>1.35*c.r&&c.b<.5&&c.r<.208);','bool window=glass;')
    # Render the bloom input at the original field radius. Scale the blurs, not pixels.
    s=s.replace('textureLod(lp,uv,1.)','textureLod(lp,uv,2.)').replace('textureLod(lp,uv,2.4)','textureLod(lp,uv,3.4)').replace('textureLod(lp,uv,4.)','textureLod(lp,uv,5.)').replace('build_mipmaps(0,4)','build_mipmaps(0,5)')
    exec(compile(s,str(filename),'exec'),ns)
    return ns['Studio'](3840,4)

def section(src,begin,end):
    s=(source/src).read_text()
    return s[s.index(begin):s.index(end,s.index(begin))]
# Original mode-0 prism optics execute on full-resolution samples.
def compile_optics():
    cpp=(source/'Prism/source/glass.cpp').read_text().split('extern "C" void drops')[0]
    cpp=adapt(cpp,'W=1920,H=1080','W=3840,H=2160').replace('1918.99f','3838.99f').replace('1078.99f','2158.99f')
    file=dst/'optics.cpp'
    lib=dst/'optics.so'
    if not lib.is_file() or not file.is_file() or cpp!=file.read_text():
        file.write_text(cpp)
        sp.run(['g++','-fPIC','-shared','-march=native','-std=c++17','-fopenmp','-O3','-o',lib,file],check=True)
    dll=ct.CDLL(str(lib))
    buf=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
    dll.optics.argtypes=[buf,buf]+[ct.c_int]*3+[ct.c_float]*5+[ct.c_int]
    dll.optics.restype=None
    return dll

def optic(mode,n,count,z=1,r=0,x=860,y=470,alpha=1.):
    np.copyto(spare,pix)
    stub.optics(pix,spare,mode,int(n),count,z,r,2*x+.5,2*y+.5,alpha,2)

W,H=1920,1080
pix=np.empty((2160,3840,4),np.uint8)
spare=np.empty_like(pix)
surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.Make(3840,2160,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType),pix)
cv=surf.getCanvas()
cv.scale(2.,2.)
exec(section('Velocity/source/cut.py',"F='#F8FAFF'","@functools.lru_cache(None)"))
exec(section('Shift/source/travel.py','def glow2(','sample=sk.'))
exec(section('Prism/source/prism.py','def strong(','def cap('))
exec(section('Prism/source/prism.py','def pulse(','def stamp('))
exec(section('Prism/Focus/source/freightplus/render.py','looks={','def bare_port('))

if __name__=='__main__':
    start=time.monotonic()
    stub=compile_optics()
    studio=scene()
    for key,j,old in [('nx70',10,2952),('x70',16,3048)]:
        folder=dst/'frames'/key
        folder.mkdir(parents=True,exist_ok=True)
        for local,t in samples(old,old+24):
            if '--sample' in sys.argv and local not in (0,16,31):continue
            f=t-old
            final=folder/f'{local:03d}.png'
            if final.exists() and '--force' not in sys.argv:continue
            # GL row order and RGB -> Skia BGRA.
            raw=studio.render(j*24+f)
            pix[:,:,:3]=np.frombuffer(raw,'u1').reshape(2160,3840,3)[::-1,:,::-1]
            pix[:,:,3]=255
            port(j,f)
            out=final.with_suffix('.tmp')
            fastpng.save(out,pix[:,:,2::-1])
            out.replace(final)
            print(key,f,round(time.monotonic()-start,2),flush=True)
