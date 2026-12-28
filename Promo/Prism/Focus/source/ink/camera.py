"""Focus · rail, camera, vehicle and exposure passes. Stage source is external.
No scene atlas is used. render_scene(key,phase,speed,seconds,sunset) supplies a
camera-sized RGB scene at unit zoom; the deferred camera holds the original lenses.
"""
import sys,os,subprocess as sp,time,ctypes as ct
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
prism=here.parents[2]/'source'
promo=here.parents[3]
review=here.parents[2]/'Review'/'source'
sys.path.insert(0,str(prism))
from prism import travel,detail,pix,stamp
import ink as K
out=Path(os.getenv('FOCUS_INK','/tmp/pfocus/ink'))
out.mkdir(exist_ok=True,parents=True)
arr=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
def compile_so(name,source):
 f=out/f'{name}.cpp';so=out/f'{name}.so'
 if not so.exists() or not f.exists() or f.read_text()!=source:
  f.write_text(source)
  sp.run(['g++','-I',here,'-O3','-ffast-math','-march=native','-shared','-fPIC','-std=c++17',f,'-o',so],check=True)
 return ct.CDLL(str(so))
def make():
 C=(prism/'ink.cpp').read_text()
 C=C.replace('float run,float enter,float pop)','float run,float enter,float pop,int place,float sunfade)')
 C=C.replace('float lift=', 'if(t<0)zoom=1.016f+.083f*smooth(1+t/.315f);\n float lift=')
 C=C[:C.index('  auto mf=mount+')] + C[C.index('  float thread=sin'):]
 C=C[:C.index('    float ratio=')]+"""
    const auto a=mount+3*k;
    shade=mix(mix(read(a),read(a+3),dx),mix(read(a+3*W),read(a+3*W+3),dx),dy);
    if(y<430&&birds[idx]&&place!=4)shade=mix(shade,ink,birds[idx]/300.f);
"""+C[C.index('    float h=1.6f+py*c.barD;'):]
 C=C.replace('    shade=mix(shade,v,alpha);',"""    int rx=clamp(int(1732-2.15f*g[1]-phase*30+.14f*(fx-720)),0,W-1);
    int ry=clamp(int(140+fy*.49f),0,H-1);
    const C sky=read(mount+3*(ry*W+rx));
    float refl=sat(g[2]/236.f);
    v=mix(v,sky,refl*(.089f+.112f*gloss((fy-373.f)/128.f)));
    v=v+C{74,35,18}*(sunfade*gloss((fy-411.f)/371.f));
    shade=mix(shade,v,alpha);""")
 C=C.replace("shade=shade+C{1,1,1}*(n*11.f)","shade=shade+C{1,1,1}*(n*6.f)")
 R=(review/'wash.py').read_text()
 C+='\nextern "C" void roll'+R.split('extern "C" void roll',1)[1].split('"""',1)[0]
 return compile_so('paint',C)
def make_window():
 # Retain the original ray intersections with the rails and trackside lights.
 # Remove the 8192px wrapping panorama and the fractional horizon rescaling.
 p=promo/'Shift/source/buildlens.py'
 ns={'__file__':str(p),'__name__':'window'}
 exec(compile(p.read_text().split("(D/'lens.cpp').write_text")[0],str(p),'exec'),ns)
 s=ns['s'].replace('auto scn=sky+row*8192*3;', 'auto scn=sky+j*W*3;')
 s=s[:s.index('    int ix=(i+worldOffset)')]+"""
    base=rgb(scn+3*i)*V{.92f,.98f,1.04f};
"""+s[s.index('    float ht=1.6f+pY*v.extra;'):]
 s=s.replace('    color=color*(1-cover)+car;',"""    int rx=clamp(int(1613-2.*b+.19f*(i-720)),0,W-1);
    int ry=clamp(int(156+j*.45f),0,H-1);
    const V env=rgb(sky+3*(ry*W+rx));
    car=car+env*(.18f*cover*refl);
    color=color*(1-cover)+car;""")
 w=compile_so('window',s)
 w.frame.argtypes=travel.lens.frame.argtypes
 w.frame.restype=None
 return w
lib=make()
lib.paint.argtypes=[arr]*8+[ct.c_float]*8+[ct.c_int,ct.c_float]
lib.develop.argtypes=[arr]*3
lib.petals.argtypes=[arr,ct.c_float,ct.c_float]
lib.roll.argtypes=[arr]*4+[ct.c_float]
lib.roll.restype=lib.paint.restype=lib.petals.restype=lib.develop.restype=None
glass=make_window()
paper=np.load(K.tmp/'paper.npy')
W,H=1920,1080
brush=K.byte(128+K.cloud(W,H,13,25,6)*61+K.noise(W,H,5,1020)*22)
keys=['25g','hxd1c','sz11','hxd3c','cd18','25k','25t','df4d','gz18','cr200j','qz25t','hxd3d','ss9g','ss8']
img=np.empty((H,W,3),'u1');car=np.empty((H,W,4),'u1')
oldkey=''
def inkframe(ver,i,render_scene):
 global raw,oldkey
 cars=K.story[ver];cnt=24*len(cars)
 k=cars[i//24] if i>=0 else 'hxd3c'
 if k!=oldkey:
  raw=np.memmap(K.cache/(k+'.buf'),dtype='u1',mode='r',shape=(2,H,W,4))
  lib.develop(car,raw,paper);oldkey=k
 phase=i%24/24
 dist=sum(K.speed[a]/9 for a in cars[:i//24])+K.speed[k]/9*phase if i>=0 else 120*i/216
 speed=K.speed.get(k,120)
 pg=max(0,i/(cnt-1));sf=float(np.clip(1-(cnt-i-1)/19,0.,1.));sf=sf*sf*(3-2*sf)
 env_key=k if i>=0 else 'cd18'
 bg=render_scene(env_key,phase if i>=0 else i/24,speed/3.6,i/60,sf)
 assert bg.shape==(H,W,3)
 lib.paint(img,car,raw,paper,bg,K.cranes(i/60),paper,brush,dist,speed/3.6,i/60,phase,pg,pg,0.,max(0.,1-phase*3)**2,keys.index(env_key),sf)
 lib.petals(img,i/60,dist)
 pix[:,:,2::-1]=img;pix[:,:,3]=255
 j=672 if ver=='short' else 3024
 stamp(ver,'ink' if i>=0 else 'window',i+j,j if i>=0 else 576,j+cnt if i>=0 else 672,True)
 return np.ascontiguousarray(pix[:,:,2::-1])
def woodgrain():
 # Add the local, real walnut material while inside the original cut-out mask.
 import inspect,skia as sk
 surface=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(promo.parent/'Fine/assets/textures/wood_diff.jpg')))
 assert surface
 injected=""" for side in (-1,1):
  tile=sk.Rect.MakeXYWH(960+1160*(side-1)*.5+74*cos(pi*q),-50,1170,1180)
  cv.drawImageRect(walnut,tile,sample,sk.Paint(Alphaf=.53,BlendMode=sk.BlendMode.kSoftLight))
 for xx in (x-134,x+w+134):
"""
 s=inspect.getsource(travel.window)
 s=s.replace(' for xx in (x-134,x+w+134):\n',injected)
 env=dict(vars(travel),walnut=surface)
 exec(compile(s,'walnut','exec'),env)
 return env['window']
window_pass=woodgrain()
def window(n,render_scene):
 k,d,p,phase=detail('short',576+n)
 assert keys[n//24]==k
 a=travel.catalog[k];speed=a['speed']
 bg=render_scene(k,phase,speed/3.6,n/60,0.)
 assert bg.shape==(H,W,3)
 pulse=(1.-min(phase/.46,1))**2
 glass.frame(pix,travel.car(k),bg,travel.bytype[a['kind']],d,speed,pulse,p/len(travel.sheets['short']),(576+n)/60,0,1,0.,max(0,min(1,(speed-100)/300)),0,n/96)
 u=n/96
 travel.optic(1.015+.199*travel.sin(u*travel.pi)**4)
 window_pass(u,(576+n)/60)
 if pulse>.04:travel.shade(0,0,W,240,'#ABF9FF',.077*pulse,0)
 travel.wipe((n-97)/29,.97)
 stamp('short','window',576+n,576,672,True)
 shot=np.ascontiguousarray(pix[:,:,2::-1])
 if n>=78:lib.roll(shot,inkframe('short',n-96,render_scene),paper,brush,(n-78)/17)
 return shot
def generate(ver,n,render_scene):
 short=ver=='short'
 return window(n,render_scene) if short and n<96 else inkframe(ver,n-96 if short else n,render_scene)
