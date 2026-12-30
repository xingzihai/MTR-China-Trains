# SPDX-License-Identifier: AGPL-3.0-only
"""Orthographic front and side views for the 54 Rail and 50 Urban formations."""
import csv,io,json,sys
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
import inspect_noses as g

SIDE={'25g':'cn_yz25g_front','25t':'cn_yz25t_front','25b':'cn_25b_front',
      '25k':'cn_yz25k_front','qz25t':'cn_qz25t_front','p70':'cn_p70','x70':'cn_x70',
      'c70':'cn_c70','gq70':'cn_gq70','nx70':'cn_nx70_empty'}


def views(eye,target,width,aspect):
    a=2./width
    if eye[0]:
        arr=[[0,0,-a,a*target[2]],[0,a*aspect,0,-a*aspect*target[1]],[-.05,0,0,0],[0,0,0,1]]
    else:
        arr=[[a,0,0,0],[0,a*aspect,0,-a*aspect*target[1]],[0,0,-.05,.05*target[2]],[0,0,0,1]]
    return np.asarray(arr,dtype='f4').T.copy().tobytes()


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('pack',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('keys',nargs='*')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--side',action='store_true')
    p.add_argument('--full',action='store_true')
    a=p.parse_args()
    lib=g.inspector_module()
    lib.camera=views
    v=lib.Inspector(a.pack)
    device=v.ctx.info['GL_RENDERER']
    print(device,flush=True)
    assert 'llvmpipe' not in device.lower()
    forms=list(csv.reader(io.StringIO(v.z.read('FORMATIONS.tsv').decode('utf-8-sig')),delimiter='\t'))[1:]
    units={}
    for k,name,count,length,labels,order in forms:
        ids=order.split(',')
        if ids[0].startswith('cmetro_'):continue
        vehicle=SIDE.get(k,ids[0])
        assert vehicle in ids and vehicle in v.cars
        units[k]=vehicle
    assert len(units)==104 and sum(i.startswith('curban_') for i in units.values())==50
    a.out.mkdir(exist_ok=True,parents=True)
    f=a.out/'units.json'
    if not f.exists() or json.loads(f.read_text())!=units:
        f.write_text(json.dumps(units,indent=2)+'\n')
    keys=a.keys or list(units)
    for i,k in enumerate(keys):
        cid=units[k]
        out=a.out/(k+('-side' if a.side else '-full' if a.full else '')+'.png')
        if a.resume and out.exists():continue
        c=v.cars[cid]
        mesh=v.car(c)
        z=c['length']/2
        if k in SIDE or a.side:
            width=c['length']+.32
            cy=(mesh[:,1].min()+mesh[:,1].max())*.5
            height=max(4.6,mesh[:,1].max()-mesh[:,1].min()+.26)
            w=4096 if width>19 else 3072 if width>12 else 2048
            h=round(height*w/width)
            img=v.frame(mesh,(12,cy,0),(0,cy,0),width,w,h,1)
        elif a.full:
            height=max(4.6,float(mesh[:,1].max()-mesh[:,1].min())+.24)
            cy=float(mesh[:,1].min()+mesh[:,1].max())*.5
            px=300 if k in ('hkt','hkt2') else 262
            img=v.frame(mesh,(0,cy,z+10),(0,cy,z),1024/px,1024,round(px*height),2)
        elif k=='hkt':
            img=v.frame(mesh,(0,2.38,z+10),(0,2.38,z),3.35,1024,1488,2)
        else:
            img=v.frame(mesh,(0,1.95,z+10),(0,1.95,z),1024/262,1024,1152,2)
        tmp=out.with_suffix('.tmp')
        img.save(tmp,'PNG',compress_level=1)
        tmp.replace(out)
        print(i+1,k,cid,img.size,len(mesh)//3,flush=True)


if __name__=='__main__':main()
