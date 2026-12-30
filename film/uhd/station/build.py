# SPDX-License-Identifier: AGPL-3.0-only
"""Generate the UHD hall materials, rail shaders and original station lens."""
import os, subprocess as sp
from pathlib import Path
d=Path(__file__).resolve().parent
p=Path('Promo/Prism')
job=p/'Focus/source/platform'
def store(key,body):
 (d/key).write_text(body)
def replace(body,a,b):
 assert a in body,a
 return body.replace(a,b)
def build(name,body):
 store(name+'.cpp',body)
 sp.run(['g++','-std=c++17','-O3','-march=native','-fopenmp','-ffast-math','-shared','-fPIC',str(d/(name+'.cpp')),'-o',str(d/(name+'.so'))],check=True)
s=(job/'architecture.py').read_text().replace('W,H=1440,660',"""W,H=3840,1760
print(ctx.info['GL_RENDERER'],flush=True)
assert 'Intel' in ctx.info['GL_RENDERER']""").replace('2048,1024','4096,2048')
store('architecture.py',s)
s=Path('Promo/Shift/source/buildlens.py')
m={'__file__':str(s.resolve())}
exec(s.read_text().split("(D/'lens.cpp').write_text")[0],m)
store('lens.cpp',m['s'])
hall=(job/'hall.py').read_text()
ambient=eval(hall.split('ambient=')[1].splitlines()[0])
m=dict(job=job,ambient=ambient,D=d)
exec(hall[hall.index("a=(D/'lens.cpp')"):hall.index("(dst/'alight.cpp')")],m)
a=m['a']
# Use the original film coordinates for the projected rays. Texture, MSAA,
# z-buffer, normals, reflections and output each have the full UHD resolution.
for x,y in [
('W=1920,H=1080','W=3840,H=2160'),
('float u=(i-959.5f)/focus;','float u=((i+.5f)*.5f-960.f)/focus;'),
('for(int j=0;j<H;j++){','for(int jj=0;jj<H;jj++){float j=(jj+.5f)*.5f-.5f;'),
('for(int i=0;i<W;i++){\n   int idx=(j*W+i)*4;','for(int ii=0;ii<W;ii++){float i=(ii+.5f)*.5f-.5f;\n   int idx=(jj*W+ii)*4;'),
('const auto &v=cols[i]','const auto &v=cols[ii]'),
('auto b=veh+(mirror*W+i)*4;','auto b=veh+(mirror*W+ii)*4;'),
('h=j%48','h=fmodf(j,48.f)'),
('int(tx*.75f)+1440*min(659,int(ty*.75f))','2*tx+3840*min(1759,2*ty)'),
]:
 a=replace(a,x,y)
a=a[:a.index(' float tx=clamp(i*.75f-')]+''' V hall=rgb(art+3*(ii+3840*min(jj,1759)));
 '''+a[a.index('float sd=1.51f-h;'):]
build('hall',a)
glass=(p/'source/glass.cpp').read_text().split('extern "C" void drops')[0]
glass=glass[:glass.index('   if(mode==1){')]+glass[glass.index('    c=sample(src,p,q);\n    if(amount>.004f)'):]
glass=glass.replace('   put(out+i,c);','   put(out+i,c);').replace('   }\n   put(out+i,c);','   put(out+i,c);')
glass=replace(glass,'W=1920,H=1080','W=3840,H=2160').replace('1918.99f','3838.99f').replace('1078.99f','2158.99f')
build('glass',glass)
