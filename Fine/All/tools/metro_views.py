#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Inspect all 66 metro sides using the inspect_units.py --side camera.

python3 metro_views.py ZIP OUT [keys ...] [--resume] [--ss 2]
Run from the repository root, the MTR desktop folder, or next to inspect_car.py.
"""
from argparse import ArgumentParser
import csv
from io import StringIO
import json
import os
from pathlib import Path
import sys
import numpy as np


def inspector_module(pack):
    here = Path(__file__).resolve().parent
    roots = (here, Path.cwd(), pack.resolve().parent)
    for root in roots:
        for relative in ('', 'Fine/All/tools', 'MTR-China-Trains/Fine/All/tools'):
            folder = root/relative
            if (folder/'inspect_car.py').is_file():
                sys.path.insert(0, str(folder.resolve()))
                import inspect_car
                return inspect_car
    raise RuntimeError('Cannot find Fine/All/tools/inspect_car.py')


def views(eye, target, width, aspect):
    # Same orthographic camera, bounds and +X viewing side as inspect_units.
    a = 2./width
    return np.asarray([[0,0,-a,a*target[2]],
                       [0,a*aspect,0,-a*aspect*target[1]],
                       [-.05,0,0,0],[0,0,0,1]],dtype='f4').T.copy().tobytes()


def select(z, cars):
    heads = {cid[7:-5]:cid for cid in cars if cid.startswith('cmetro_') and cid.endswith('_head')}
    order = {key:[cid] for key,cid in heads.items()}
    if 'FORMATIONS.tsv' in z.namelist():
        rows = csv.reader(StringIO(z.read('FORMATIONS.tsv').decode('utf-8-sig')),delimiter='\t')
        next(rows)
        order = {row[0]:row[-1].split(',') for row in rows if row[-1].startswith('cmetro_')}
    if len(order)!=66 or set(order)!=set(heads):
        raise ValueError('Expected a complete 66-formation metro fleet')
    # The mark manifest lists actual OBJ users of each side label. BJ19
    # has no listed replacement transfer and falls back to its original cab.
    manifest = Path(__file__).resolve().with_name('metro_side_marks')/'manifest.json'
    marked = set()
    if manifest.is_file():
        spec = json.loads(manifest.read_text(encoding='utf-8'))
        marked = {cid for row in spec['tiles'] if row['side_faces'] for cid in row['ids']}
    selected = {}
    for key, ids in order.items():
        head = heads[key]
        if head not in ids:
            raise ValueError(f'{head} not in consist')
        selected[key] = next((cid for cid in [head,*ids] if cid in marked and cid in cars),head)
    return selected


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('pack',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('keys',nargs='*')
    parser.add_argument('--ss',type=int,choices=(1,2,3),default=1)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    os.environ.setdefault('EGL_PLATFORM','surfaceless')
    lib=inspector_module(args.pack)
    lib.camera=views
    viewer=lib.Inspector(args.pack)
    device=viewer.ctx.info['GL_RENDERER']
    print(device,flush=True)
    if any(s in device.lower() for s in ('llvmpipe','softpipe','swrast')):
        raise RuntimeError('Hardware EGL required. Software fallback disabled.')
    selected=select(viewer.z,viewer.cars)
    keys=args.keys or list(selected)
    if set(keys)-selected.keys() or len(set(keys))!=len(keys):
        parser.error('Unknown or duplicate metro key')
    args.out.mkdir(exist_ok=True,parents=True)
    for i,key in enumerate(keys,1):
        path=args.out/(key+'-side.png')
        if args.resume and path.is_file() and path.stat().st_size:
            continue
        car=viewer.cars[selected[key]]
        mesh=viewer.car(car)
        width=car['length']+.32
        cy=(mesh[:,1].min()+mesh[:,1].max())*.5
        height=max(4.6,mesh[:,1].max()-mesh[:,1].min()+.26)
        w=4096 if width>19 else 3072 if width>12 else 2048
        h=round(height*w/width)
        image=viewer.frame(mesh,(12,cy,0),(0,cy,0),width,w,h,args.ss)
        temp=path.with_suffix('.png.tmp')
        image.save(temp,'PNG',compress_level=1)
        temp.replace(path)
        print(i,len(keys),key,car['id'],image.size,len(mesh)//3,flush=True)


if __name__=='__main__':
    main()
