# SPDX-License-Identifier: AGPL-3.0-only
"""Rebuild the nine historical Silver shots using the UHD negative."""
import os,subprocess as sp
from pathlib import Path
d=Path(__file__).resolve().parent
prism=Path("Promo/Prism")
src=prism/"Focus/source/silver"
def compile_cpp(x,name,flag):
    (d/(name+'.cpp')).write_text(x)
    sp.run('g++ -O3 -march=native -ffast-math -std=c++17 -fopenmp'.split()+['-I',src]+flag+[d/(name+'.cpp'),'-o',d/(name+('.so' if flag else ''))],check=True)
# 4608x1640 instead of 2304x820, with the four-sample soft shadow and ambient occlusion pass.
vox=(src/'voxel.cpp').read_text()
for a,b in [
 ('W=2304,H=820,K=2','W=4608,H=1640,K=2'),
 ('K*(X+F*p.x/p.z),K*(Y+F*','2*K*(X+F*p.x/p.z),2*K*(Y+F*'),
 ('u/float(K)','u/float(2*K)'), ('v/float(K)','v/float(2*K)'),
 ('sat(v/Y/K)','sat(v/Y/K*.5f)'), ('(u/K-sunU)','(u/(2*K)-sunU)'),
 ('x-192,y','x*.5f-192,y*.5f'),('u>12&&u<W*K-13&&v>12&&v<H*K-13','u>24&&u<W*K-26&&v>24&&v<H*K-26'),
 ('4,-4,4*W*K,-4*W*K,11,-11,11*W*K,-11*W*K','8,-8,8*W*K,-8*W*K,22,-22,22*W*K,-22*W*K')]:
    assert a in vox,a
    vox=vox.replace(a,b)
compile_cpp(vox,'vox',[])
base=(Path('film/cover/blue/blue.py')).read_text()
base=base[:base.index("    # Sample the illuminated")]+base[base.index('    (tr / "lens.cpp")'):]
base=base[:base.index('def capture():')].replace('tr = d / str(S)','tr = d').replace('ZOOM", "3"','ZOOM", "2"').replace('THREADS="2"','THREADS="1"')
exec(base+'\nlens()')
film=(prism/'source/glass.cpp').read_text()
film=film[:film.index('}else if(mode==2||mode==3){')]+film[film.index('}else{\n    c=sample(src,p,q);'):]
film=film[:film.index('extern "C" void drops')]
film=film.replace('W=1920,H=1080','W=3840,H=2160').replace('1918.99f','3838.99f').replace('1078.99f','2158.99f')
film=film.replace(' u=clamp(u,',' u=clamp(2*u+.5f,').replace('v=clamp(v,','v=clamp(2*v+.5f,')
film=film.replace('*W,dust2','*1920,dust2').replace('rand2(frame/12,16)*W','rand2(frame/12,16)*1920')
film=film.replace('rand2(x,y+frame*H)','rand2(X,Y+frame*H)').replace('int i=(y*W+x)*4','int i=(Y*W+X)*4')
layer=(src/'silver.cpp').read_text()
for a,b in [('blockprint(C c,int x,int y','blockprint(C c,float x,float y'),
 ('C ink=v<62?navy:v<106?mid:v<165?buff:ivory;', 'C ink=mix(mix(mix(navy,mid,smooth((v-52.f)/20.f)),buff,smooth((v-85.f)/42.f)),ivory,smooth((v-149.f)/32.f));'),
 ('int i=int(x);float u=x-i;','x=clamp(x*2.f+.5f,0.f,4606.99f); int i=int(x);float u=x-i;'),
 ('y*2304+i','y*4608+i'),('int y=0;y<803;y++','int y=0;y<803;y++'),
 ('4*(x+W*y)','4*(X+W*Y)'),('vx=clamp((int)(bx+x*cc)','vx=clamp((int)(2*(bx+x*cc)+1.f)'),
 ('vy=clamp((int)(by-x*ss)','vy=clamp((int)(2*(by-x*ss)+1.f)'),
 ('(vx-959.5f)','(vx*.5f-959.75f)'),('596.5f-vy','596.75f-vy*.5f'),
 ('int ty=int(clamp(y+', 'int ty=int(1+2*clamp(y+'),
 ('2304*820*4','4608*1640*4'),('rand2(x,y+H*','rand2(X,Y+H*'),
 ('vx>2&&vy>2&&vx<W-3&&vy<H-3','vx>4&&vy>4&&vx<W-5&&vy<H-5'),
 ('col(p-8','col(p-16'),('col(p+8','col(p+16')]:
    assert a in layer,a
    layer=layer.replace(a,b)
# Sample optical motion at the shot's fractional frame clock. Keep grain,
# dust and the suspended train selector on their original discrete indices.
def retime(s, changes):
 for old,new in changes:
  assert old in s, old
  s=s.replace(old,new)
 return s
film=retime(film,[
 ('int mode,int frame,int frames','int mode,float frame,int frames'),
 ('frame/24%2','int(frame)/24%2'),('Y+frame*H','Y+int(frame)*H')])
layer=retime(layer,[
 ('int q,int pad','float q,int pad'),('int k=q-24;', 'float k=q-24;'),
 ('q%48','fmodf(q,48.f)'),('q%24','fmodf(q,24.f)'),('k%24','fmodf(k,24.f)'),
 ('q/24==','cell=='),('H*(q/2)','H*(int(q)/2)')])
def adjust(x):
 return x.replace('for(int y=0;y<803;y++){','for(int Y=0;Y<1606;Y++){float y=Y*.5f-.25f;').replace('for(int y=0;y<H;y++){','for(int Y=0;Y<H;Y++){float y=Y*.5f-.25f;').replace('for(int x=0;x<W;x++){','for(int X=0;X<W;X++){float x=X*.5f-.25f;').replace('min(x,W-1-x)','min(x,1919.f-x)')
(d/'glass.cpp').write_text(adjust(film))
compile_cpp(adjust(layer).replace(' for(int Y=0;Y<1606;Y++)', ' #pragma omp parallel for num_threads(4) schedule(static)\n for(int Y=0;Y<1606;Y++)'),'silver',['-shared','-fPIC'])
