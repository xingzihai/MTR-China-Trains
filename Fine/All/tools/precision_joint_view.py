"""Inspect the straight NTE gangway directly from a release ZIP.

Usage: PYTHONPATH=Fine/All/tools python3 precision_joint_view.py MTR3.zip output_dir
With the older archive the same three shots depict the unbridged connections.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from io import BytesIO
from zipfile import ZipFile
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image
from inspect_car import Inspector, parse, gl

PREFIX='assets/mtr/ct3/'
def load(z):
    read=lambda path:z.read(PREFIX+path)
    info=lambda path:json.loads(read(path+'.json'))
    plan=info('trains/cr400af')
    # Cars #2 and #3, as in the original measurement. Reuse the exact plan
    # even when a new formation uses car-specific resource IDs.
    logical = len(plan['cars'])*plan['pitch']
    length=sum(plan['lengths'])
    scale=max(logical-.95,min(logical+.95,max(.96*length,min(1.04*length,logical))))/length
    pair=[info('cars/'+plan['cars'][i]) for i in (1,2)]
    bridged=(PREFIX+'bellows.obj' in z.namelist() and pair[0]['gangways'][1] and pair[1]['gangways'][0])
    layers=list(dict.fromkeys(p['shapes'][0][1] for p in pair))
    if bridged:layers.append('bellows.png')
    sheets={name:Image.open(BytesIO(read(name))).convert('RGBA') for name in layers}
    atlas=Image.new('RGBA',(max(im.width for im in sheets.values()),sum(im.height for im in sheets.values())))
    rows={}
    offset=0
    for name,im in sheets.items():
        rows[name]=offset
        atlas.paste(im,(0,offset))
        offset+=im.height
    result=[]
    def add(a,kind,texture):
        w,h=sheets[texture].size
        a[:,6]*= w/atlas.width
        a[:,7]=1-(rows[texture]+(1-a[:,7])*h)/atlas.height
        result.append(np.column_stack((a,np.full(len(a),kind,dtype='f4'))))
    for car,sign,L in zip(pair,(1,-1),plan['lengths'][1:3]):
        name,tex,parts=car['shapes'][0]
        groups=dict(parse(read(name)))
        for part in parts:
            names,stage,cond,dx,dz,poses=part[:6]
            if cond and cond not in ['ON_ROUTE_FORWARDS','DOORS_CLOSED']:continue
            for group in names:
                if group not in groups and group.startswith(('hit_','ref_')):continue
                for s,x,y,offset in poses:
                    a=groups[group].reshape(-1,8).copy()
                    a[:,0]=a[:,0]*s+x+np.sign(dx)*.003125
                    a[:,1]+=y
                    a[:,2]=(a[:,2]*s+offset+sign*L/2)*scale
                    a[:,[3,5]]*=s
                    kind=3 if group=='glass' or group.startswith('pane_') else 2 if stage=='light' else 1 if stage=='interior' else 0
                    add(a,kind,tex)
    if bridged:
        xyz=[];uv=[];normal=[];faces={}
        for line in read('bellows.obj').decode('ascii').splitlines():
            tokens=line.split()
            if not tokens:continue
            op,*arg=tokens
            if op=='g':group=arg[0]
            if op in ('v','vt','vn'):{'v':xyz,'vt':uv,'vn':normal}[op].append(list(map(float,arg)))
            if op=='f' and group.startswith('tube_'):
                for vertex in arg:
                    x,t,n=[int(i)-1 for i in vertex.split('/')]
                    faces.setdefault(group,[]).append(xyz[x]+normal[n]+uv[t])
        assert len(faces)==2 and all(len(v)==24 for v in faces.values())
        for group,data in faces.items():
            a=np.asarray(data,dtype='f4')
            ha,za=pair[0].get('fit',(.657,.313))
            hb,zb=pair[1].get('fit',(.657,.313))
            if ha<=.64 or za<=.26:ha,za=.657,.313
            if hb<=.64 or zb<=.26:hb,zb=.657,.313
            a[:,0]*=(ha+a[:,2]*(ha-hb))/.657
            a[:,2]=(a[:,2]*(za+zb)+za)*scale
            add(a,int(group=='tube_inner'),'bellows.png')
    return np.concatenate(result),atlas


def main(source,out):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    with ZipFile(source) as z: mesh,atlas=load(z)
    # Inspector only needs an MTR4 index during setup. Both meshes, placements,
    # all texture pixels and the bellows come from the actual MTR3 archive.
    stub=BytesIO()
    with ZipFile(stub,'w') as f:f.writestr('assets/mtr/mtr_custom_resources.json','{"vehicles":[]}')
    v=Inspector(stub)
    v.atlas=v.ctx.texture(atlas.size,4,atlas.tobytes())
    v.atlas.filter=(gl.LINEAR,gl.LINEAR)
    for i,eye,at,fov in [(1,(0,2.36,1.44),(0,1.12,-.56),82),(2,(-.23,2.34,1.4),(.12,1.67,-.2),80),(3,(6.9,1.92,.935),(0,1.82,0),49)]:
        v.frame(mesh,eye,at,fov,1104,552,ss=2,studio=False).save(out/('joint%d.jpg'%i),quality=95)

if __name__=='__main__':main(*sys.argv[1:])
