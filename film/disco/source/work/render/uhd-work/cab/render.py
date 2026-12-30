# SPDX-License-Identifier: AGPL-3.0-only
"""4K through-cab shot from current gallery meshes, original camera and optics.
Run from MTR-China-Trains checkout. No source video or image plate is read.
"""
import hashlib,os,sys,time,csv,ctypes as ct,functools,random
import subprocess as sp
from pathlib import Path
import skia as sk
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fastpng
import retime
here=Path(__file__).resolve().parent
root=Path.cwd()
platform=root/'Promo/Prism/Focus/source/platform'
prism=root/'Promo/Prism/source'
camfile=root/'Promo/Shift/source/cabsee.py'
def section(path,a,b):
    t=path.read_text()
    return t[t.index(a):t.index(b,t.index(a))]
def execute(code,file,ns):
    exec(compile(code,str(file),'exec'),ns)
def optics():
    src=(prism/'glass.cpp').read_text()
    for a,b in [('W=1920,H=1080','W=3840,H=2160'),('1918.99f','3838.99f'),('1078.99f','2158.99f'),('float beacon=960+(1380-y)*axe;', 'float beacon=1920+(2760-y)*axe;'),('fno<23?beacon-x:-3000', 'fno<23?.5f*(beacon-x):-3000'),('int(y/step)][int(x/step)','int(.5f*y/step)][int(.5f*x/step)'),('dx=(x-drop.x)/drop.s,dy=(y-drop.y)/drop.s','dx=(.5f*x-drop.x)/drop.s,dy=(.5f*y-drop.y)/drop.s'),('x-32*dx,y-28*dy','x-64*dx,y-56*dy')]:
        assert a in src,a
        src=src.replace(a,b)
    src=src.replace('int fno,int type','float fno,int type')
    assert 'float fno,int type' in src
    cpp=here/'glass.cpp'
    dst=here/'glass.so'
    if not dst.exists() or not cpp.exists() or cpp.read_text()!=src:
        cpp.write_text(src)
        sp.run(['g++','-march=native','-O3','-fPIC','-shared','-std=c++17','-ffast-math','-fopenmp',cpp,'-o',dst],check=True)
    stub=ct.CDLL(str(dst))
    ptr=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
    stub.drops.argtypes=[ptr,ptr,ct.c_float,ct.c_int,ct.c_float,ct.c_int]
    stub.drops.restype=None
    return stub

def camera():
    t=camfile.read_text().split('def main():')[0]
    def rep(a,b):
        nonlocal t
        assert t.count(a)==1,a
        t=t.replace(a,b)
    rep('keys[i//24]','keys[int(i//24)]')
    row, = [line for line in t.splitlines() if line.startswith("folder=Path(os.environ.get('SHIFT_TMP'")]
    rep(row,"folder=here")
    rep("fine=src.parents[2]/'Fine'","fine=here/'stock'")
    rep("fine/'Metro/gallery/light.js'","here/'light.js'")
    rep('W,H=1920,1080','W,H=3840,2160')
    rep("ctx.gc_mode='auto'", """ctx.gc_mode='auto'
print('Renderer',ctx.info['GL_RENDERER'],flush=True)
assert 'Intel' in ctx.info['GL_RENDERER']""")
    # Split-diopter crops out the overhead screen support from the desk pass.
    # Discard clipped pieces crossing the split plane, not just centroids.
    rep("(y<2.08)&(y>1.38)","(y<2.005)&(y>1.38)&(tr[:,:,1].max(1)<=2.005)")
    # Precision export separates emissive LED geometry and forward-route signage.
    rep("mat=1 if g in", "mat=5 if g=='led' else 1 if g in")
    rep("uniform sampler2D image;\nuniform int isDesk;","uniform sampler2D image,signage;\nuniform int isDesk;")
    rep(" vec4 t=texture(image,tc,-.45);",""" if(mat==5){
  vec4 led=texture(signage,tc,-.62);
  if(led.a<.20)discard;
  color=vec4(led.rgb*1.19,1.);
  return;
 }
 vec4 t=texture(image,tc,-.45);""")
    rep("return tex,result","""led=Image.open(io.BytesIO(base64.b64decode(model['signs'][0].split(',')[1]))).convert('RGBA')
 board=ctx.texture(led.size,4,led.tobytes())
 board.build_mipmaps();board.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
 board.repeat_x=board.repeat_y=False;board.anisotropy=16.
 return tex,result,board""")
    rep("tex,vao=obj;tex.release()","tex,vao,board=obj;tex.release();board.release()")
    rep("tex,vao=obj;tex.use(0)","tex,vao,board=obj;tex.use(0);board.use(1)")
    rep(".9838028),image=0)",".9838028),image=0,signage=1)")
    # In Precision lights share a stage with closed/open lamps and have a
    # condition bit mask (Fine/All/tools/web_stock.py).
    rep("geo[:,2]+=item['z'];", """if item['turn']:geo[:,[0,2,3,5]]*=-1.
  geo[:,2]+=item['z'];""")
    rep("if g in ('taillight','cabopen'):continue","""cond=p.get('condition',0)
   state=(2 if item['turn'] else 1)|16
   if cond and not cond&state:continue
   if cond==1 and not desk and item.get('car',0)==0:g='headlight'""")
    rep("lamps[key]=tuple(ar[(ar[:,0]>.4)&(ar[:,1]<2.)&(ar[:,2]>-1.),:3].mean(0))","""bulbs=ar[(ar[:,0]>.4)&(ar[:,1]<2.)&(ar[:,2]>-1.),:3]
    if len(bulbs):lamps[key]=tuple(bulbs.mean(0))""")
    rep('tex.repeat_x=tex.repeat_y=False','tex.repeat_x=tex.repeat_y=False;tex.anisotropy=16.')
    rep('fb,base,depth=rt(depth=True)',"""resolve,base,depth=rt(depth=True)
samples=int(os.environ.get('CAB_MSAA','4'))
fb=ctx.framebuffer(ctx.renderbuffer(sz,4,dtype='f2',samples=samples),ctx.depth_renderbuffer(sz,samples=samples)) if samples else resolve
print('Cab MSAA',samples,flush=True)""")
    rep(' return post(params)',' if samples:ctx.copy_framebuffer(resolve,fb)\n return post(params)')
    rep('delta=(5./W,0)','delta=(10./W,0)')
    rep('delta=(0,4./H)','delta=(0,8./H)')
    # Camera optics model uses the original 1920-wide units; rendering and
    # shading occur at the full 3840x2160 framebuffer grid.
    rep('return out.read(components=3)','return out.read(components=4)')
    ns={'__file__':str(camfile),'__name__':'cab_uhd','here':here}
    execute(t,camfile,ns)
    return ns
def signage():
    global nt,pix,spare,stub,surf,cv,PAPER
    nt=1;PAPER='#F5F9FD'
    pix=np.empty((2160,3840,4),'u1');spare=np.empty_like(pix)
    info=sk.ImageInfo.Make(3840,2160,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType)
    surf=sk.Surface.MakeRasterDirect(info,pix)
    cv=surf.getCanvas();cv.scale(2,2)
    stub=optics()
    cut=root/'Promo/Velocity/source/cut.py'
    travel=root/'Promo/Shift/source/travel.py'
    execute(section(cut,"F='#F8FAFF'","def mark("),cut,globals())
    execute(section(travel,'def glow2(','sample=sk.SamplingOptions'),travel,globals())
    execute(section(prism/'prism.py','def blizzard(n):','# Full-width montage'),prism/'prism.py',globals())
    hall=platform/'hall.py'
    cab=platform/'cab.py'
    rows=list(csv.reader((platform/'routes.tsv').open(),delimiter='\t'))
    globals()['stops']=[r[1] for r in rows]
    execute(section(hall,'colour=','def material('),hall,globals())
    s=section(cab,'tone=','if __name__')
    s=s.replace('j=q//24','j=int(q//24)')
    s=s.replace(' assert decoder.stdout.readinto(pix)==pix.nbytes','')
    s=s.replace('sk.Surface(610,375);c=plate.getCanvas()', 'sk.Surface(1220,750);c=plate.getCanvas();c.scale(2.,2.)')
    s=s.replace('cv.drawImage(panels[j],0.,0.,sampler,','cv.drawImageRect(panels[j],sk.Rect.MakeWH(610,375),sampler,')
    execute(s,cab,globals())

def provenance(keys):
    output=['asset\tsha256']
    for k in ['bj1',*keys]:
        parent=here/'stock'/('Urban' if k=='bs1' else 'Metro')/'gallery/3d'
        f=parent/(k+'.js')
        import json
        txt=f.read_text()
        model=json.loads(txt[txt.index('{'):txt.rindex('}')+1])
        for src in [f,parent/(model['atlas']+'.js')]:
            output.append(str(src.relative_to(here))+'\t'+hashlib.sha256(src.read_bytes()).hexdigest())
    (here/'models.tsv').write_text('\n'.join(output)+'\n')

def main():
    st=time.monotonic()
    cam=camera();signage()
    keys=cam['keys'];provenance(keys)
    with (root/'film/edit/170.tsv').open() as fd:
        rows=list(csv.DictReader(fd,delimiter='\t'))
    assert [r['key'] for r in rows[74:82]]==keys
    assert rows[74]['start_frame']=='1872'
    shots=[(local,t-1872) for old in range(1872,2064,24) for local,t in retime.samples(old,old+24)]
    start=int(os.environ.get('START_FRAME','0'));end=int(os.environ.get('END_FRAME',str(len(shots))))
    indices=range(start,end) if len(sys.argv)==1 else map(int,sys.argv[1:])
    for index in indices:
        local,i=shots[index]
        key=keys[int(i//24)]
        loc=here/'frames'/key
        loc.mkdir(parents=True,exist_ok=True)
        target=loc/f'{local:03d}.png'
        if target.exists() and os.environ.get('FORCE')!='1':continue
        pixels=cam['draw'](i)
        rgba=np.frombuffer(pixels,'u1').reshape(2160,3840,4)[::-1]
        pix[...,0]=rgba[...,2];pix[...,1]=rgba[...,1];pix[...,2]=rgba[...,0];pix[...,3]=255
        if i>=180:blizzard(i+1752)
        action(i)
        t=target.with_suffix('.temp')
        fastpng.save(t,pix[...,2::-1]);t.replace(target)
        print(i,key,round(time.monotonic()-st,2),flush=True)
if __name__=='__main__':main()
