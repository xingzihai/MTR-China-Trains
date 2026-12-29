"""Hardware compute path and low-thread fallback for the offline gallery.

The input is identical to the C++ reference path. In GPU mode that program
only builds the BVH. Batches are deliberately small to let the desktop
compositor use an integrated GPU between dispatches.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import time
import numpy as np
from PIL import Image


def _vector(v):
    return v/np.linalg.norm(v)


class RayTracer:
    def __init__(self):
        import moderngl
        self.ctx=moderngl.create_standalone_context(require=430,backend='egl')
        info=self.ctx.info
        driver=info['GL_RENDERER']
        if any(k in driver.lower() for k in ('swiftshader','llvmpipe','softpipe','software')):
            self.ctx.release()
            raise RuntimeError('Hardware OpenGL was requested but got '+driver)
        self.shader=self.ctx.compute_shader(Path(__file__).with_name('lighting.comp').read_text('utf8'))
        self.limit=info['GL_MAX_SHADER_STORAGE_BLOCK_SIZE']
        print('OpenGL compute:',driver, file=sys.stderr,flush=True)

    def render(self,renderer,params,atlas,tris):
        import moderngl
        w,h,spp,count,tw,th,*cam=struct.unpack('=6i19f',params)
        vertices=memoryview(np.ascontiguousarray(tris,dtype='=f4')).cast('B')
        if len(vertices)!=count*76 or atlas.mode!='RGBA' or atlas.size!=(tw,th):
            raise ValueError('Triangle or texture format mismatch')
        if min(spp,count,w,h)<1:raise ValueError('Empty render')
        raw=subprocess.run([renderer,'--bvh'],input=params+vertices,stdout=subprocess.PIPE,check=True).stdout
        magic,n,t=struct.unpack_from('=3I',raw)
        pos=12+32*n
        if magic!=0x3156424d or t!=count or pos+80*t!=len(raw):
            raise RuntimeError('Recompile preview.cpp with --bvh support')
        if max(32*n,80*t)>self.limit:
            raise RuntimeError('BVH exceeds the shader storage block limit')
        ctx=self.ctx
        compute=self.shader
        eye=np.array(cam[:3])
        look=_vector(np.array(cam[3:6])-eye)
        side=_vector(np.cross(look,[0,1,0]))
        rise=np.cross(side,look)
        compute['lens'].value=2*math.tan(math.radians(cam[6])*.5)/w
        compute['size'].value=w,h
        for name,v in (('eye',eye),('forward',look),('rightward',side),('upward',rise),
                       ('sun',_vector(np.array(cam[7:10]))),('horizon',cam[10:13]),
                       ('zenith',cam[13:16]),('direct',cam[16:19])):
            compute[name].value=tuple(v)
        objects=[]
        try:
            for index,data in enumerate((memoryview(raw)[12:pos],memoryview(raw)[pos:])):
                buf=ctx.buffer(data)
                objects.append(buf)
                buf.bind_to_storage_buffer(index)
            sheet=ctx.texture((tw,th),4,atlas.tobytes(),alignment=1)
            objects.append(sheet)
            sheet.repeat_x=sheet.repeat_y=False
            sheet.filter=moderngl.LINEAR,moderngl.LINEAR
            sheet.use(0)
            compute['sheet'].value=0
            frame=ctx.texture((w,h),4,dtype='f4')
            objects.append(frame)
            frame.bind_to_image(0,read=True,write=True)
            # Bound each submission; reserve short, regular idle intervals
            # for display compositing when a desktop is sharing this GPU.
            quota=max(4096,min(262144,int(os.environ.get('MTR_RAY_BATCH','65536'))))
            pause=max(0.,min(2.,float(os.environ.get('MTR_GPU_REST','0.15'))))
            for k in range(0,spp,2):
                batch=min(2,spp-k)
                compute['start'].value=k
                compute['steps'].value=batch
                rows=max(8,quota//(batch*w*8)*8)
                for y in range(0,h,rows):
                    compute['row'].value=y
                    before=time.monotonic()
                    compute.run((w+7)//8,(min(rows,h-y)+7)//8)
                    ctx.memory_barrier()
                    ctx.finish()
                    if pause:time.sleep(min(.05,(time.monotonic()-before)*pause))
            vals=np.frombuffer(frame.read(),dtype='f4').reshape(h,w,4)
            linear=vals[:,:,:3]
            if not np.isfinite(linear).all() or np.min(linear)<0:raise RuntimeError('Nonfinite radiance')
            accepted=vals[:,:,3:]
            lost=int(np.sum(spp-accepted,dtype='f8'))
            if accepted.min()<=0 or lost>w*h*spp*.0001 or accepted.max()>spp:
                raise RuntimeError(f'Invalid radiance coverage: {lost} of {w*h*spp} samples')
            if lost:print('Rejected non-finite ray samples:',lost,file=sys.stderr)
            return Image.fromarray((np.sqrt(linear/accepted)+.5).clip(0,255).astype('uint8'))
        finally:
            for item in reversed(objects):item.release()


@lru_cache(maxsize=1)
def device():
    backend=os.environ.get('MTR_GALLERY_RENDERER','auto')
    if backend not in ('cpu','gpu','auto'):
        raise ValueError('MTR_GALLERY_RENDERER must be cpu, gpu or auto')
    if backend!='cpu':
        try:return RayTracer()
        except Exception as err:
            if backend=='gpu':raise
            print('Hardware compute unavailable, using the CPU fallback:',err,file=sys.stderr)
    return None


def photograph(renderer,params,atlas,tris):
    driver=device()
    if driver is not None:return driver.render(renderer,params,atlas,tris)
    w,h=struct.unpack_from('=2i',params)
    data=params+atlas.tobytes()+tris.tobytes()
    result=subprocess.run([renderer],input=data,stdout=subprocess.PIPE,check=True,
                          env={**os.environ,'OMP_NUM_THREADS':os.getenv('OMP_NUM_THREADS','2')})
    return Image.frombytes('RGB',(w,h),result.stdout)
