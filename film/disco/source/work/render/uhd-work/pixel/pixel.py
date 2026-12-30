# SPDX-License-Identifier: AGPL-3.0-only
"""New-build 4K pixel-art shots using the original 3D camera, block sets and art cues."""
import os,sys,types,time
from pathlib import Path
from math import *
from random import Random
import moderngl as gl
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parent
root=Path.cwd()
px=root/'Promo/Prism/Focus/source/pixel'
old=out.parent/'old'
if not (old/'ink'/'fastpng.py').is_file(): old=out.parent
sys.path[:0]=[str(px),str(old/'ink')]
import fastpng
import retime
os.environ.update(TRIAL_TMP=str(out),VELOCITY_TMP=str(out/'cache'))
dims=(3840,2160)
board=(384,216)
d=types.ModuleType('district')
df=root/'Promo/Prism/Review/source/district.py'
d.__file__=str(df)
district=df.read_text().split('nearTree=sakura(')[0]
assert '(2,1080,1920,4)' in district
district=district.replace('(2,1080,1920,4)','(2,2160,3840,4)')
district=district.replace('i//24','int(i//24)')
exec(compile(district,d.__file__,'exec'),d.__dict__)
src=(px/'arcworld.py').read_text()
src=src.replace('(1536,1536)','(4096,4096)').replace("self.target=c.simple_framebuffer((768,432),components=4)",'''assert "Intel" in c.info["GL_RENDERER"],c.info["GL_RENDERER"]
        print(c.info["GL_RENDERER"],flush=True)
        self.color=[c.texture((3840,2160),4) for _ in range(2)]
        depth=c.depth_renderbuffer((3840,2160))
        self.targets=[c.framebuffer([tex],depth) for tex in self.color]''')
src=src[:src.index('        self.target.use()')]+'''
        self.shadow.use(0)
        self.ctx.enable_only(gl.DEPTH_TEST)
        for target,vertical in zip(self.targets,(1.,-1.)):
            target.use()
            target.clear(0.,0.,0.,0.)
            self.prg['reflectY'].value=vertical
            self.vao.render(instances=self.count)
'''
arc=types.ModuleType('arcworld')
exec(compile(src,str(px/'arcworld.py'),'exec'),arc.__dict__)
stage=arc.Stage()
c=stage.ctx
# Limit one dispatch to 16 x 8 independent palette cells. A cell is the colour
# reference only. The subsequent UHD fragment pass still reads all surfaces.
guide=c.compute_shader('''#version 430
layout(local_size_x=16,local_size_y=8) in;
layout(binding=0) uniform sampler2D hi;
layout(rgba8,binding=0) writeonly uniform image2D lo;
void main() {
 ivec2 k=ivec2(gl_GlobalInvocationID.xy);
 vec4 s=vec4(0);
 for(int j=0;j<10;j++)for(int i=0;i<10;i++){
   vec4 z=texelFetch(hi,k*10+ivec2(i,j),0);
   s+=vec4(z.rgb*z.a,z.a);
 }
 imageStore(lo,k,vec4(s.rgb/max(s.a,.0001),s.a*.01));
}''')
def palette(src,target):
    src.use(0)
    target.bind_to_image(0,read=False,write=True)
    guide.run(24,27,1);c.memory_barrier()
scene0,scene1=stage.color
ref0,ref1=[c.texture(board,4) for _ in range(2)]
stage.shot('boom',12,False)
palette(scene0,ref0)
d.nearTree=Image.fromarray(np.frombuffer(ref0.read(),'u1').reshape(216,384,4)[::-1]).crop((97,0,287,200))
q=(px/'diorama.py').read_text().replace('d.keys[v][i//24]','d.keys[v][int(i//24)]')
# Isolate the original art cues as palette spill, speedline and glint lookups.
exec(q[q.index('def sky('):q.index('    body,mirror=world.shot')]+'''    return bg
''')
exec("def ripples(i,k):\n    water=Image.new('RGBA',board)\n    "+q[q.index('r=Random(937)'):q.index('    base=body[:')].replace('water=Image.fromarray(base)','')+'''    return water
''')
program=c.program(vertex_shader="""#version 430
void main(){
 vec2 v=vec2(gl_VertexID%2,gl_VertexID/2);
 gl_Position=vec4(v*4.-1.,0.,1.);
}""",fragment_shader=(out/'palette.frag').read_text())
quad=c.vertex_array(program,[])
target=c.simple_framebuffer(dims,components=4)
layer=[c.texture(board,4) for _ in range(5)]
train=[c.texture(dims,4) for _ in range(2)]
trainRef=c.texture(board,4)
def shot(i,key):
    stage.shot(key,i,False)
    palette(scene0,ref0);palette(scene1,ref1)
    skyTex=render(sky(key).convert('RGBA'),'all',i)
    waves=ripples(i,key)
    road,sprite,energy=[Image.new('RGBA',board) for _ in range(3)]
    d.road(road,i,False,False)
    d.drawTrain(sprite,key,i,False)
    d.energy(energy,i)
    for tex,image in zip(layer,[skyTex,waves,road,sprite,energy]):tex.write(image.tobytes())
    for j,t in enumerate([scene0,scene1,ref0,ref1,*layer,*train,trainRef]):t.use(j)
    zoom=round(12*(sin(pi*i/95)**2)+20*max(0.,(i-77)/18)**2)
    program['zoom'].value=(zoom,zoom//2)
    program['frameid'].value=float(i)
    target.use();c.disable(gl.DEPTH_TEST)
    quad.render(vertices=3)
    img=np.frombuffer(target.read(components=3,alignment=1),dtype=np.uint8).reshape(2160,3840,3)
    return img
t0=time.monotonic()
for index,key in enumerate(d.keys['all']):
    directory=out/'frames'/key;directory.mkdir(exist_ok=True,parents=True)
    with (out/'cache'/'frames'/(key+'.buf')).open('rb') as f:
        for tex in train:tex.write(f.read(3840*2160*4))
    palette(train[0],trainRef)
    start=744+index*24
    for j,clock in retime.samples(start,start+24):
        if '--test' in sys.argv and j!=12:continue
        filename=directory/f'{j:03}.png'
        if filename.is_file() and '--force' not in sys.argv:continue
        img=shot(clock-744,key)
        fastpng.save(filename.with_suffix('.new'),img)
        filename.with_suffix('.new').replace(filename)
        if j in (0,12,23):print(key,j,round(time.monotonic()-t0,2),flush=True)
