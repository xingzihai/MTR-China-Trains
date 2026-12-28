"""Turn window scenery to a painted scroll; carry its sun across the cut to the bridge."""
import sys,os
from pathlib import Path
here_=Path(__file__).resolve().parent
pm=here_.parents[2]
for a_ in ('Velocity','Shift','Prism'):sys.path.insert(0,str(pm/a_/'source'))
from prism import *
import ink as K
from wash_places import paint_city
srcdir=pm/'Prism/source'
out=Path(os.environ.get('TRIAL_TMP','/tmp/prism-firstwatch'))/'wash'
out.mkdir(parents=True,exist_ok=True)
source=(srcdir/'ink.cpp').read_text()
def swap(a,b):
 global source
 assert a in source,a
 source=source.replace(a,b,1)
swap('float run,float enter,float pop)','float run,float enter,float pop,const U* city,int place)')
swap('float lift=', '''float sunset=smooth((t-2.01f)/.37f);
 if(t<0)zoom=1.016f+.083f*smooth(1+t/.315f);
 if(t>1.20f&&t<1.6f) zoom-=.019f*smooth((t-1.20f)/.17f);
 float lift=''')
swap('float drift0=', '''sx+=(place==2?104.f:0.f)-sunset*77;
 sy+=196*sunset;
 rr-=sunset*43;
 float drift0=''')
swap('   if(alpha>.001f){','''   if(alpha<.999f&&place){
    const float xx=fx+((place==1?t:t-1.6f)*-144+42);
    int a=int(xx),b=iy;
    float fade=1;
    if(fy>=582){
      b=int(582-(fy-582)*.677);
      a+=int(thread*7+wave*2);fade=.47f*sat(1-(fy-582)/232.f);
    }
    if(a>=0&&a<719&&b>=0&&b<627){
      const U*q=city+(b*720+a)*4;
      float wavelet=xx-floorf(xx);
      float m=q[3]+(int(q[7])-q[3])*wavelet;
      C stone=mix(read(q),read(q+4),wavelet);
      shade=mix(shade,stone,fade*m*.00385f);
    }
   }
   if(sunset>.001f&&alpha<.999f){
    float q=gloss((fy-sy)/279.f),v=sat(lum(shade)/236);
    C hue=mix(C{67,17,58},C{254,83,62},q);
    float sunbeam=gloss((fx-sx)*.0052f);
    float rim=smooth((rr-sqrtf(sq(fx-sx)+sq(fy-sy)))*.8f);
    C horizon=hue*(v*.89f)+C{14,19,48} + C{152,69,14}*(sunbeam*q);
    horizon=mix(horizon,ivory,rim);
    if(fy>587)horizon=horizon*.57f;
    shade=mix(shade,horizon,sunset*.88f);
   }
   if(alpha>.001f){''')
swap('shade=mix(shade,v,alpha);','''v=v+C{84,38,21}*(sunset*gloss((fy-426)/349.f));
    shade=mix(shade,v,alpha);''')
source+="""
extern "C" void roll(U*first,const U*second,const U*paper,const U*bristle,float t){
 for(int y=0;y<H;y++){
  float lines=sinf(y*.118f)*39.f+31*sinf(y*.23f)+23*sinf(y*1.19f);
  for(int x=0;x<W;x++){
   int i=y*W+x;
   float p=paper[i]-127;
   float b=bristle[i]-127;
   float sway=(y-546.f)*.43f+.00047f*sq(y-636.f);
   float d=(t*3080-587-x+sway+lines+b*1.86f+p*.41f);
   C c=read(first+3*i),secondc=read(second+3*i);
   float reveal=smooth((d+62)/121.f);
   C a=mix(c,secondc,reveal);
   float core=gloss((d+80.f)/42.f),red=gloss((d-18.f)/18.f);
   float halo=smooth((d+258.f)/210.f)*smooth((180.f-d)/184.f);
   float l=1-smooth((y-765.f)/105.f);
   a=mix(a,mix(ink,cinn,red),l*sat(halo*.94f+core*.6f+b*.002f));
   a=mix(a,ivory,.65f*gloss(d/6.f)*l);
   write(first+3*i,a);
  }
 }
}
"""
if not (out/'paint.so').exists() or (out/'paint.cpp').read_text()!=source:
 (out/'paint.cpp').write_text(source)
 sp.run(['g++','-O3','-fPIC','-ffast-math','-march=native','-shared','-std=c++17',out/'paint.cpp','-o',out/'paint.so'],check=True)
lib=ct.CDLL(str(out/'paint.so'));arr=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
lib.paint.argtypes=[arr]*8+[ct.c_float]*8+[arr,ct.c_int]
lib.develop.argtypes=[arr]*3;lib.petals.argtypes=[arr,ct.c_float,ct.c_float]
lib.roll.argtypes=[arr]*4+[ct.c_float]
lib.roll.restype=lib.develop.restype=lib.paint.restype=lib.petals.restype=None
paper=np.load(K.tmp/'paper.npy');hills=np.load(K.tmp/'hills.npy')
brush=K.byte(128+K.cloud(W,H,13,25,6)*61+K.noise(W,H,5,1020)*22)
boat=K.skiff()
city={k:np.asarray(paint_city(k))for k in ['cd18','gz18']}
baseimg=np.empty((H,W,3),'u1');carp=np.empty((H,W,4),'u1')
marks=[0.]
for key in K.story['short']:marks.append(marks[-1]+K.speed[key]/9.)
oldkey=''
def frame(n,orig):
 global raw,oldkey
 i=n-96
 key=K.story['short'][i//24] if i>=0 else 'hxd3c'
 if key!=oldkey:
  raw=np.memmap(K.cache/f'{key}.buf',dtype='u1',mode='r',shape=(2,H,W,4))
  lib.develop(carp,raw,paper);oldkey=key
 speed=K.speed.get(key,120);phase=(i%24)/24
 dist=marks[i//24]+speed/9*phase if i>=0 else i/24*speed/9
 place={'cd18':1,'gz18':2}.get(key,0)
 lib.paint(baseimg,carp,raw,paper,hills,K.cranes(i/60),boat,brush,dist,speed/3.6,i/60,phase,i/143,dist/marks[-1],0.,max(0.,1-phase*3)**2,city.get(key,paper),place)
 lib.petals(baseimg,i/60,dist)
 pix[:,:,2::-1]=baseimg;pix[:,:,3]=255
 if i<0:
  stamp('short','window',576+n,576,672,True)
  lib.roll(orig,np.ascontiguousarray(pix[:,:,2::-1]),paper,brush,(i+18)/17)
  return orig
 stamp('short','ink',576+n,672,816,True)
 return np.ascontiguousarray(pix[:,:,2::-1])
def render():
 check=len(sys.argv)>1
 test=[int(x) for x in sys.argv[1:]]
 if not check:
  flags='-an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -g 96 -keyint_min 12 -force_key_frames 1.6 -sc_threshold 0 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  cmd='ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i -'.split()+flags+[str(out/'wash.mp4')]
  p=sp.Popen(cmd,stdin=sp.PIPE)
 decoder=sp.Popen('ffmpeg -loglevel error -nostdin -threads 1 -i'.split()+[str(P/'segments/short-020.mp4')]+ '-filter_threads 1 -pix_fmt rgb24 -f rawvideo -'.split(),stdout=sp.PIPE)
 old=np.empty((H,W,3),'u1');refs={}
 for n in range(240):
  if n<96:assert decoder.stdout.readinto(old)==old.nbytes
  if check and n not in test:continue
  if 48<=n<72:shot=np.fromfile(out/'sz'/f'{n-48:02}.buf',dtype='u1').reshape(old.shape)
  elif n<78:shot=old
  else:shot=frame(n,old)
  if check or n%12==0 or n in [81,84,87,90,93,95,100,238,239]:
   Image.fromarray(shot).resize((800,450)).save(out/f'q{n:03}.jpg',quality=95)
   print(n,time.monotonic()-t0,flush=True)
  if not check:
   p.stdin.write(memoryview(shot))
   if n%24 in (0,11,23):refs[str(n+576)]=shot[::9,::9].copy()
 assert decoder.wait()==0
 if not check:
  p.stdin.close();assert p.wait()==0
  np.savez(out/'wash.npz',**refs)
if __name__=='__main__':t0=time.monotonic();render()
