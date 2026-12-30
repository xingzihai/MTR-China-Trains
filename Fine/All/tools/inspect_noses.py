#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Inspect actual metropolitan head-car meshes in one or two released ZIPs.

Use from the repository root or place alongside inspect_car.py. Requires
Pillow, numpy, moderngl, glcontext, a hardware EGL driver.
Each PNG is drawn from the packaged vehicle definition, including MTR part
positions, UVs and transparent glass. No signs or operator graphics are
drawn onto the rendered vehicles. The grid captions are outside each image.

Example:
    python3 inspect_noses.py Precision.zip before
    python3 inspect_noses.py Revised.zip after sh11 sz1 --compare before
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

from PIL import Image, ImageDraw, ImageFont
import numpy as np


def inspector_module():
    for folder in (Path(__file__).resolve().parent, Path('Fine/All/tools'),
                   Path('MTR-China-Trains/Fine/All/tools')):
        if (folder/'inspect_car.py').is_file():
            sys.path.insert(0, str(folder.resolve()))
            import inspect_car
            return inspect_car
    raise RuntimeError('Run from repository root, or put this script alongside inspect_car.py.')


W, H, SCALE = 1024, 1152, 320
# Whole face spans 3.2 m x 3.6 m, at 320 px/m. Orthographic depth keeps the
# body, tiny decals and the windscreen separated even on almost flat noses.
CY = 1.95


def ortho(eye, target, unused_fov, aspect):
    a = SCALE*2/W
    p = np.array([[a,0,0,0],[0,a*aspect,0,-CY*a*aspect],
                  [0,0,-.05,.05*target[2]],[0,0,0,1]], dtype='f4')
    return p.T.copy().tobytes()


def crop_box(x,y,width,height):
    cx,cy=W/2+x*SCALE,H/2-(y-CY)*SCALE
    return tuple(round(n) for n in (cx-width*SCALE/2, cy-height*SCALE/2,
                                    cx+width*SCALE/2, cy+height*SCALE/2))


# Centre the review area on the original badge or the blank panel. GZ1 is
# higher up on the emergency door. Keep both versions on the same camera.
HEIGHTS = {
    'sh1':1.97, 'sh2':1.70, 'gz1':2.535, 'gz3':1.739, 'cd1':1.325, 'cd18':1.15,
    'cq10':1.20,'wh2':1.37, 'cs2':1.20, 'sy1':1.20, 'qd3':1.25, 'hh1':1.33,
    'sx1':1.75, 'wzs1':1.20, 'wx1':1.08, 'fz1':1.33, 'xm1':1.30, 'gy1':1.36,
    'tp301':1.77, 'khred':1.73, 'bj14':1.35, 'cd3':1.38, 'jh1':1.36, 'heb1':1.38
}


def changes(root,compare,keys):
    """Return the visible difference bounds, in local metres, without altering the images."""
    rows=['key\tpixels_gt12\tx_min\tx_max\ty_min\ty_max']
    for k in keys:
        a,b=[np.asarray(Image.open(Path(p)/(k+'.png')).convert('RGB'),dtype='i2') for p in (root,compare)]
        y,x=np.nonzero(np.max(np.abs(a-b),2)>12)
        bounds=''
        if x.size:
            coords=((x.min()-W/2)/SCALE,(x.max()+1-W/2)/SCALE,
                    CY+(H/2-y.max()-1)/SCALE,CY+(H/2-y.min())/SCALE)
            bounds='\t'.join('%.5f'%q for q in coords)
        else:bounds='\t\t\t'
        rows.append(f'{k}\t{x.size}\t'+bounds)
    (root/'changes.tsv').write_text('\n'.join(rows)+'\n',encoding='utf-8')


def boards(root, keys, compare=None):
    if compare:changes(root,compare,keys)
    # Keep even the small script under the roundel legible in the detail grid.
    grids=[('faces',4,3,448,504,(0,0,W,H)),('nose',4,4,436,362,None)]
    if compare:
        grids += [('pair',2,5,394,326,None)]
    font=ImageFont.load_default(size=24)
    for name,cols,rows,w,h,box in grids:
        count=cols*rows
        paths=[Path(compare),root] if name=='pair' else [root]
        dx=len(paths)*(w+3)+9
        for start in range(0,len(keys),count):
            group=keys[start:start+count]
            img=Image.new('RGB',(dx*min(cols,len(group))+10,(h+48)*((len(group)+cols-1)//cols)+10),'#122230')
            g=ImageDraw.Draw(img)
            for i,k in enumerate(group):
                l,t=10+i%cols*dx,10+i//cols*(h+48)
                for j,p in enumerate(paths):
                    x=l+j*(w+3)
                    with Image.open(p/(k+'.png')) as f:
                        if f.size!=(W,H): raise ValueError('Wrong camera '+str(p/k))
                        section=box or crop_box(0,HEIGHTS.get(k,1.52),1.33,1.105)
                        tile=f.crop(section).resize((w,h),Image.Resampling.LANCZOS)
                        img.paste(tile,(x,t+36))
                    suffix='' if len(paths)==1 else (' / BEFORE',' / AFTER')[j]
                    g.text((x,t+2),k+suffix,fill='#72e4d4' if j else '#eaf2f4',font=font)
            img.save(root/f'{name}-{start//count+1:02}.jpg',quality=97,subsampling=0)


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('pack',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('keys',nargs='*')
    p.add_argument('--compare',type=Path,help='Before directory containing previously rendered PNGs')
    p.add_argument('--ss',type=int,choices=[1,2,3,4],default=2)
    p.add_argument('--boards-only',action='store_true')
    p.add_argument('--software',action='store_true',help='Permit software EGL if no GPU is available')
    args=p.parse_args()
    root=args.output
    root.mkdir(parents=True,exist_ok=True)
    if args.compare and root.resolve()==args.compare.resolve():p.error('Use a different output folder')
    if args.boards_only:
        keys=args.keys or list(json.loads((root/'heads.json').read_text()))
    else:
        lib=inspector_module()
        lib.camera=ortho
        view=lib.Inspector(args.pack)
        device=view.ctx.info['GL_RENDERER']
        print(device,flush=True)
        if not args.software and any(s in device.lower() for s in ('llvmpipe','softpipe','swrast')):
            raise RuntimeError('Software EGL fallback disabled. Check hardware access.')
        cars={c[7:-5]:v for c,v in view.cars.items() if c.startswith('cmetro_') and c.endswith('_head')}
        keys=args.keys or list(cars)
        if not keys or set(keys)-cars.keys() or len(set(keys))!=len(keys): p.error('Missing or duplicate metro head keys')
        for i,key in enumerate(keys):
            v=cars[key]
            z=v['length']/2
            mesh=view.car(v)
            pic=view.frame(mesh,(0,CY,z+10),(0,CY,z),30,W,H,args.ss)
            pic.save(root/(key+'.png'),compress_level=1)
            print(i+1,len(keys),key,len(mesh)//3,flush=True)
        (root/'heads.json').write_text(json.dumps({k:cars[k]['id'] for k in keys},indent=2)+'\n')
    boards(root,keys,args.compare)


if __name__=='__main__':main()
