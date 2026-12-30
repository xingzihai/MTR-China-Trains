# SPDX-License-Identifier: AGPL-3.0-only
"""4K native split-screen insert, rendered from the packaged CD3 vehicle models."""
from pathlib import Path
import os,sys,json,math,time,subprocess as sp,inspect
import numpy as np
from PIL import Image
t=time.monotonic()
src=Path.cwd()/'Fine/Metro/tools'
out=Path(__file__).resolve().parent
sys.path[:0]=[str(src), str(src.parents[1]/'All/tools')]
os.environ.update(MTR_GALLERY_RENDERER='gpu',MTR_RAY_BATCH='196608',MTR_GPU_REST='.03')
import preview,lighting,demo,interiors
sys.path.insert(0,str(out.parent))
from door_clock import COMMANDS
from motion import pose
CURVE_METRES=[pose(1.72,-16,t) for t in COMMANDS]
W,H=2304,2496
renderer=out/'renderer'
if not renderer.is_file():
 sp.run(['g++','-O3','-std=c++17','-fopenmp','-march=native','-ffast-math',src/'preview_render.cpp','-o',renderer],check=True)
orig=preview.draw
spp=int(os.environ.get('MTR_SPP','6'))
def draw(renderer,w,h,samples,eye,target,fov,sky,cars,atlas,scene):
 new=math.degrees(2*math.atan(math.tan(math.radians(fov)/2.)*(W/H)/(w/h)))
 print(w,h,W,H,'field',fov,new,'tris',len(cars),'time',round(time.monotonic()-t,2),flush=True)
 return orig(renderer,W,H,(2*spp if w==1100 else spp),eye,target,new,sky,cars,atlas,scene)
preview.draw=draw
def save(name,frame):
 frame.save(name.with_suffix('.tmp'),'PNG',compress_level=1)
 name.with_suffix('.tmp').replace(name)
 print('Created',name,'time',round(time.monotonic()-t,2),flush=True)
todo=set(sys.argv[1:]) or set(map(str,range(len(CURVE_METRES))))|{'inside'}
if 'inside' in todo and not (out/'inside_cd3.png').exists():
 vehicles,cards=interiors.load()
 view=next(v for v in interiors.VIEWS if v[0]=='cd3')
 frame=interiors.render(vehicles,cards['cd3'],renderer,1100,592,spp,view)
 save(out/'inside_cd3.png',frame)
if todo-{'inside'}:
 source=inspect.getsource(demo.render_door)
 source=source.replace('if preview_only and j not in (0,len(curve)-1):continue',"""name=output/f'cd3_{j:02d}.png'
        if str(j) not in todo or name.is_file():continue""")
 source=source[:source.index('        frame.save')]+'''        save(name,frame)
    atlas.close()
'''
 scope={**vars(demo),'todo':todo,'save':save}
 exec(source,scope)
 scope['render_door']('cd3',renderer,CURVE_METRES,out,False,spp)
