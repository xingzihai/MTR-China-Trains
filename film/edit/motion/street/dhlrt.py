"""Shoot the Tamsui tram between urban shots 11 and 12. Run at the repo root."""
import os,sys,subprocess as sp
from pathlib import Path
from math import atan,cos,sin,tan,hypot,radians
d=Path(__file__).resolve().parent
project=Path.cwd()/'Promo/Prism'
street=project/'Focus/source/street'
harbor=project/'Island/source/harbor'
os.environ.update(ISLE_HARBOR=str(d),FOCUS_STREET=str(d),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',LP_NUM_THREADS='2',MESA_SHADER_CACHE_DISABLE='true',TMPDIR=str(d))
sys.path[:0]=[str(street),str(harbor)]
import port,quays,crane
import numpy as np
from PIL import Image

# Same physical camera as both adjacent cars; ease through the cut.
def pose(idx,q):
 x,y,z,fov,center,h,roll=crane.cam(12+(q-23)/24**2)
 eye=np.array([x,y,z])
 yaw=atan(x/z)-atan((1-2*center)*tan(radians(fov)/2))
 tilt=atan((y-h)/hypot(x,z))-.004
 target=eye+np.asarray((-sin(yaw)*cos(tilt),-sin(tilt),-cos(yaw)*cos(tilt)))
 return eye,target,fov,roll

layout=(harbor/'quays.py').read_text().replace('x=left(115,.113);z=115.','x=left(152,.205);z=152.').replace('0xffb18f,0xeb8081,0xd0677d,0xb8557c','0xffd8ad,0xeecbb1,0xb09c9e,0x8e899a').replace('0x95537b,0x623f70','0x9191a3,0x61677c')
layout=layout.replace('22.5,z+side','18.6,z+side').replace('22.3-.44*j','18.4-.37*j').replace('0xffdac5,1','0xffe2c2,1').replace('0xff8783,1','0xe3ad82,1')
exec(compile(layout,str(harbor/'quays.py'),'exec'),quays.__dict__)
quays.pose=pose
s=port.source().replace('vec3(1.,.69,.54)','vec3(.97,.76,.61)').replace('vec3(.88,.24,.38)','vec3(.65,.68,.76)').replace('vec3(.22,.11,.36)','vec3(.24,.41,.59)').replace('0xe862bc','0xdea362').replace('0x29b8ff','0x6c7c8d')
# Keep the cab glass legible under moving highlights. Desaturate the old stage lighting.
s=s.replace('vec3(.23,.86,1.)','vec3(.14,.21,.29)').replace('vec3(1.,.34,.065)','vec3(.56,.34,.20)').replace('vec3(.94,.39,.098)','vec3(.61,.32,.16)').replace('0x6c7c8d','0x4d505d').replace('vec3(.94,.55,.34)','vec3(.71,.66,.62)').replace('vec3(.17,.28,.53)','vec3(.12,.17,.27)').replace('vec3(.99,.42,.28)','vec3(.61,.41,.34)').replace('vec3(.14,.41,.70)','vec3(.16,.25,.37)').replace('col,1.068','col,.987')
# A .615 m repeating slab texture moves > half a period per frame at 70 km/h.
# Use 1 m panels to prevent stroboscopic reverse movement.
s=s.replace("(p.z+dist)/.615","(p.z+dist)/1.00")
ns=dict(__file__=str(port.prism/'mirror.py'),__name__='assembly',here=port.here,w=port.w,fine=port.fine,fleet=port.fleet,speeds=port.speeds,quays=quays,CDLL=port.CDLL)
exec(compile(s,ns['__file__'],'exec'),ns)
quick='test' in sys.argv
width=960 if quick else 1920
os.environ['MIRROR_AA']='0' if quick else '4'
ns['allocate'](width)
if not quick:
 pe=sp.Popen('ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709,format=yuv420p -c:v libx264 -threads 1 -g 24 -sc_threshold 0 -preset veryfast -crf 11 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000 -movflags +faststart'.split()+[str(d/'dhlrt.mp4')],stdin=sp.PIPE)
for q in ([0,23] if quick else range(24)):
 data=ns['render'](24+q)
 if quick:
  Image.frombytes('RGB',(width,width*9//16),data).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(d/f'test{q}.png')
 else:
  pe.stdin.write(data)
 print(q,flush=True)
if not quick:
 pe.stdin.close()
 assert pe.wait()==0
