"""ATLAS · 余晖. Six environments, mirrored projection and motion from the PRISM set."""
from pathlib import Path
import os,sys,time,subprocess as sp
import numpy as np
source=Path(__file__).resolve().parent
prism=source.parents[2]/'source'
mirror=prism/'mirror.py'
dest=Path(os.getenv('SUNSET_TMP','/tmp/patlas/sunset'))
dest.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(prism))
from prism import pix,detail,stamp,save
sky=(source/'sky.glsl').read_text()
# Compile the package renderer with six calibrated panorama projections in place of the old sky.
src=mirror.read_text().replace("LP_NUM_THREADS='2'","LP_NUM_THREADS='1'")
src=src[:src.index('Fs="""')]+ 'Fs='+repr(sky)+'\n'+src[src.index('V2=Vs'):]
src=src.replace("root/'Promo/Velocity/source/sky.png'","Path("+repr(str(source/'sunset.png'))+")")
src=src.replace('for z in range(-171,173,38):','for z in range(-171,-55,38):')
src=src.replace('bar(-20,.40,3.75,.44,wall)','box(-20,.40,-114,3.75,.44,152,wall)').replace('bar(-18,.53,.078,.13,cyan,1)','box(-18,.53,-114,.078,.13,152,cyan,1)')
src=src.replace('box(-20,.40,-114', '''box(-20,3.7,-38,.84,9.2,1.22,dusk)
 box(-19.52,3.5,-38,.081,8.,.08,orange,1)
 box(-20,.40,-114''')
src=src.replace('vec3(.009,.02,.053)','vec3(.008,.015,.034)').replace('col,1.16','col,1.078')
src=src.replace('float rule=abs', '''float streak=texture(noiseTex,uv*vec2(.21,2.10)-vec2(clock*.019,clock*.25)).g;
   col+=vec3(.42,.236,.10)*max(.0,streak-.54)/(1.+780.*pow(abs(uv.x-sun.x),2.));
   float rule=abs''')
src=src.replace('if not night:sun=unit(np.array([-1.,.16,-.24]))', '''
 if not night:
  mid=24*(i//24)+11
  p0=movement(mid/(len(f)*24-1.),False)
  _,A,B,C=camera(p0[:3],p0[3:6],p0[6],p0[7])
  q,top,hz,ax,anchor,hscale,sz,sx=profiles[k]
  face=A+B*(anchor*2.-1.)
  phi=atan2(face[0],-face[2])
  S['pan']=phi
  S['reference']=sum(speed[:i//24])*.4/3.6+speed[i//24]*11/216-57.
  S['segment']=float(q)
  S['plate'].value=(float(top),float(hz),float(ax/1254.),float(hscale))
  S['latitude']=float(hscale/1254.)
  sun=unit(np.array([sin(phi+sx),sz,-cos(phi+sx)]))
 ''')
# Texture trim in physical pixels, horizontal offset per landmark and apparent sun coordinates.
profiles={'ss8':(0,3,202,260,.14,945,.171,.089),
          'df11':(1,214,390,342,.108,775,.177,.083),
          'ss9g':(2,420,609,227,.13,956,.182,.094),
          'df11g':(3,630,812,147,.138,824,.159,.090),
          'crh6a':(4,838,991,263,.154,977,.190,.094),
          'crh1a':(5,1048,1236,264,.134,953,.166,.095)}
m={'__file__':str(mirror),'__name__':'sunmirror','profiles':profiles}
exec(compile(src,str(mirror),'exec'),m)
test='test' in sys.argv
w=960 if test else 1920
if test:os.environ['MIRROR_AA']='0'
m['allocate'](w)
for ver in (['all','short'] if len(sys.argv)==1 else [v for v in sys.argv if v in ('short','all')]):
 t=time.monotonic();n=len(m['fleet'][ver])*24
 first=816 if ver=='short' else 3192
 if not test:
  cmd='ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -g 96 -keyint_min 12 -preset veryfast -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  enc=sp.Popen(cmd+[str(dest/f'{ver}.mp4')],stdin=sp.PIPE)
  refs={}
 for j in (range(11,n,24) if test else range(n)):
  assert m['fleet'][ver][j//24]==detail(ver,j+first)[0]
  im=m['render'](ver,j)
  if test:
   from PIL import Image
   Image.frombytes('RGB',(960,540),im).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(dest/f'{ver}-test{j}.jpg',quality=95)
  else:
   pix[:,:,:3]=np.frombuffer(im,dtype=np.uint8).reshape(1080,1920,3)[::-1,:,::-1]
   pix[:,:,3]=255
   stamp(ver,'span',first+j,first,first+n,True)
   if j%24 in (0,11,23):refs[str(j)]=pix[::9,::9,2::-1].copy()
   enc.stdin.write(memoryview(pix))
  if j%24 in (0,11,23):print(ver,j,round(time.monotonic()-t,1),flush=True)
 if not test:
  enc.stdin.close()
  assert enc.wait()==0
  np.savez(dest/f'{ver}.npz',**refs)
