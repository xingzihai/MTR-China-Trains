"""Re-render matched historic camera. Run from the MTR project root."""
from pathlib import Path
from math import atan,atan2,tan,cos,sin,degrees
import os,sys
import numpy as np
here=Path(__file__).resolve().parent
root=Path.cwd()
harbor=root/'Promo/Prism/Island/source/harbor'
sys.path.insert(0,str(harbor))
os.environ['ISLE_HARBOR']=str(here)
import port,quays
def pose(idx,q):
    # Physical 2500-pixel lens used by Velocity and Focus/Silver.
    eye=np.array([8.9,1.6,11.7])
    yaw=atan2(eye[0],eye[2])-atan2(335.,2500.)
    target=eye+np.array([-sin(yaw),0.,-cos(yaw)])*15
    return eye,target,degrees(2*atan(960/2500)),0.
quays.pose=pose
ns=dict(__file__=str(port.prism/'mirror.py'),__name__='assembly',here=harbor,w=here,fine=port.fine,fleet=port.fleet,speeds=port.speeds,quays=quays,CDLL=port.CDLL)
exec(compile(port.source(),ns['__file__'],'exec'),ns)
camera=ns['camera']
def silver_camera(eye,target,angle,roll):
    vp,D,X,Y=camera(eye,target,angle,roll)
    vp[1,:]-=(114/1080)*vp[3,:] # match the horizon of the two adjoining shots
    return vp,D+(114/1080)*Y,X,Y
ns['camera']=silver_camera
ns['allocate'](1920)
def matte():
    # Use the actual projected car mesh so printed ink and glazing stay separate from the harbor.
    eye,target,angle,roll=pose(0,0)
    vp,D,X,Y=silver_camera(eye,target,angle,roll)
    ctx=ns['ctx'];gl=ns['gl'];T=ns['T'];msaa=ns['msaa'];fbo=ns['fbo']
    stock=ns['stock']('khlrt')
    solid,glass,tex=stock
    T['eye'].value=tuple(eye)
    T['vp'].write(vp.T.astype('f').tobytes())
    T['ref']=0.;T['night']=.01;T['dist']=0.
    msaa.use();msaa.clear()
    ctx.enable_only(gl.DEPTH_TEST)
    tex.use(0);solid.render();glass.render()
    if msaa is not fbo:ctx.copy_framebuffer(fbo,msaa)
    alpha=np.frombuffer(ns['raw'].read(),'u1').reshape(1080,1920,4)[:,:,3]
    np.clip(alpha[::-1]*1.392,0,255).astype('u1').tofile(here/'train.mask')
matte()
if '--mask' in sys.argv:sys.exit(0)
for q in range(24):
    frame=ns['render'](q)
    # The native train shader emits alpha 1.0 on body surfaces only.
    with (here/f'frame-{q:02}.rgba').open('wb') as out:
        raw=np.frombuffer(frame,'u1').reshape(1080,1920,3)
        alpha=np.frombuffer(ns['raw'].read(),'u1').reshape(1080,1920,4)[:,:,3]
        np.dstack([raw,alpha])[::-1].tofile(out)
    print('rendered',q,flush=True)
