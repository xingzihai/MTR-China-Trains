# SPDX-License-Identifier: AGPL-3.0-only
"""Rebuild the re-timed silver print on the UHD grid using the source models.
Run from MTR-China-Trains with scipy, numpy, Pillow, ModernGL and g++.
"""
import os,sys,subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from acut import samples
import numpy as np
clock=list(samples("khlrt"))
assert clock and all(0<=q<24 and j==n for n,(j,q) in enumerate(clock))
os.environ.update(OMP_NUM_THREADS='4',OMP_THREAD_LIMIT='4',OPENBLAS_NUM_THREADS='1',OMP_WAIT_POLICY='PASSIVE',MIRROR_AA='4')
dest=Path(os.getenv('SILVER4K_OUT',Path(__file__).resolve().parent.parent))
shots=dest/'frames'/'khlrt'
shots.mkdir(parents=True,exist_ok=True)
prism=Path('Promo/Prism').resolve()
src=Path('film/edit/motion/silver').resolve()
def source(out):
    # Physical camera, train geometry and mask at twice the original resolution.
    render=(src/'harbor_camera.py').read_text()
    render=render.replace("ns['allocate'](1920)", """device=ns['ctx'].info['GL_RENDERER']
print(device,flush=True)
assert 'intel' in device.lower()
ns['allocate'](3840)""").replace("reshape(1080,1920,","reshape(2160,3840,")
    render=render.replace("port.source(),ns", """port.source().replace('tx.build_mipmaps(0,3)','tx.build_mipmaps(0,3);tx.anisotropy=8.'),ns""")
    # A smooth print shoulder avoids quantizing the new laminated glass into red shards.
    render=render.replace("tx.anisotropy=8.'),ns", "tx.anisotropy=8.').replace('rgba=vec4(c,glass?.72:1.-ref);','if(glass && p.z > -2.) c=mix(c, vec3(.49,.51,.58),.25); rgba=vec4(c,glass?.72:1.-ref);'),ns")
    # Keep the projected distance and optics continuous. Only the vehicle
    # selector, grain and dust follow a discrete clock.
    render=render.split('for q in range(24):')[0]
    render=render.replace("port.source().replace(", "port.source().replace('idx=i//24','idx=int(i//24)').replace(")
    # The grain samples on the physical layer are independent in UHD pixels.
    # Keep scratches, film gates and dots in 1080p units to match neighboring shots.
    silver=(prism/'Focus/source/silver/silver.cpp').read_text().split('inline C panel')[0]
    silver=silver.replace('blockprint(C c,int x,int y','blockprint(C c,float x,float y')
    silver=silver.replace('C ink=v<62?navy:v<106?mid:v<165?buff:ivory;', 'C ink=mix(mix(mix(navy,mid,smooth((v-52.f)/20.f)),buff,smooth((v-85.f)/42.f)),ivory,smooth((v-149.f)/32.f));')
    (out/'silver.cpp').write_text(silver)
    film=(prism/'source/glass.cpp').read_text().split('}else if(mode==2||mode==3){')[0]+'}\n   put(out+i,c);\n }}}\n'
    film=film.replace('W=1920,H=1080','W=3840,H=2160').replace('1918.99f','3838.99f').replace('1078.99f','2158.99f')
    film=film.replace(' u=clamp(u,',' u=clamp(2*u+.5f,').replace('v=clamp(v,','v=clamp(2*v+.5f,')
    film=film.replace('*W,dust2','*1920,dust2').replace('rand2(frame/12,16)*W','rand2(frame/12,16)*1920')
    film=film.replace('rand2(x,y+frame*H)','rand2(X,Y+frame*H)').replace('int i=(y*W+x)*4','int i=(Y*W+X)*4')
    film=film.replace('int mode,int frame,int frames','int mode,float frame,int frames')
    film=film.replace('frame/24%2','int(frame)/24%2').replace('Y+frame*H','Y+int(frame)*H')
    layer=(src/'silver_tram.cpp').read_text()
    # Stream newly rendered frames straight to the print pass. Avoid intermediate
    # frame-sized files, which can add over 1 GiB to a single insert.
    times=','.join(str(float(q))+'f' for _,q in clock)
    begin=layer.index(' for(int i=0;i<24;++i){')
    finish=layer.index('  for(int j=0;j<W*H;++j)swap')
    layer=layer[:begin]+' for(float i : {'+times+'}){\n  assert(fread(src.data(),1,src.size(),stdin)==src.size());\n'+layer[finish:]
    layer=layer.replace('int k=72+i;', 'float k=72+i;').replace('H*(k/2)','H*(int(k)/2)')
    layer=layer.replace('stdout)==out.size());', 'stdout)==out.size());fflush(stdout);')

    layer=layer.replace('int j=x+y*W','int j=X+Y*W').replace('rand2(x,y+H*','rand2(X,Y+H*')
    layer=layer.replace('int(vx),2,W-3','int(2*vx+.5f),4,W-5').replace('int(vy),2,H-3','int(2*vy+.5f),4,H-5')
    layer=layer.replace('ptr-8','ptr-16').replace('ptr+8','ptr+16')
    def grid(t):
        return (t.replace(';++x)', ';x++)').replace(';++y)', ';y++)').replace('for(int x=0;x<W;x++){','for(int X=0;X<W;X++){ float x=(X+.5f)*.5f-.5f;')
                 .replace('for(int y=0;y<H;y++){','for(int Y=0;Y<H;Y++){ float y=(Y+.5f)*.5f-.5f;')
                 .replace('min(x,W-1-x)','min(x,1919.f-x)'))
    (out/'glass.cpp').write_text(grid(film))
    (out/'silver_tram.cpp').write_text(grid(layer))
    sp.run(['g++','-std=c++17','-O3','-ffast-math','-fopenmp','-march=native','silver_tram.cpp','-o','print'],check=True,cwd=out)
    return render
with TemporaryDirectory(dir=dest) as work:
    out=Path(work)
    render=source(out)
    compile(render,"harbor_camera.py","exec")
    if '--test-build' in sys.argv:sys.exit(0)
    ns={'__file__':str(out/'harbor_camera.py'),'__name__':'__main__'}
    exec(compile(render,ns['__file__'],'exec'),ns)
    gpu=ns['ns']
    with sp.Popen(['./print'],cwd=out,stdin=sp.PIPE,stdout=sp.PIPE) as child:
        for i,q in clock:
            rgb=np.frombuffer(gpu['render'](q),'u1').reshape(2160,3840,3)
            alpha=np.frombuffer(gpu['raw'].read(),'u1').reshape(2160,3840,4)[:,:,3]
            child.stdin.write(np.dstack([rgb,alpha])[::-1].copy())
            child.stdin.flush()
            raw=child.stdout.read(3840*2160*4)
            assert len(raw)==3840*2160*4
            im=Image.frombytes('RGBA',(3840,2160),raw,'raw','BGRA',0,1).convert('RGB')
            name=shots/f'{i:03d}.png'
            import fastpr;fastpr.image(name.with_suffix('.tmp'),im)
            name.with_suffix('.tmp').replace(name)
            print('Printed',i,flush=True)
        child.stdin.close()
        assert child.wait()==0
