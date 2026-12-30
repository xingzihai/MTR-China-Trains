"""Geometric inspection of UV panels on assembled vehicles (metres, closed + open)."""
# SPDX-License-Identifier: AGPL-3.0-only
import json,sys,struct,math,csv
from pathlib import Path
from zipfile import ZipFile
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from instances import parse,expanded,path
from motion import part_pose
from identity import INDEX,FINE,layout

def start(source,location,original=None):
    global z,db,cars
    z=ZipFile(source)
    db=json.loads(Path(location).read_text())
    if original:
        with ZipFile(original) as old:layout(old,db)
    cars={c['id']:c for c in json.loads(z.read(INDEX))['vehicles']}
    # Match original UV positions as well as new plates on the extension strip.
    for t,d in db.items():
        with z.open(t) as f:w,h=struct.unpack('>II',f.read(24)[16:24])
        d['dims']=[w,h]

def load(m,pivot=0):
    read=lambda k:z.read(path(m[k]))
    props,table=[json.loads(read(k)) for k in ('modelPropertiesResource','positionDefinitionsResource')]
    parts={g:p for p in props['parts'] for g in p['names']}
    a=expanded({k:v.reshape(-1,3,8) for k,v in parse(read('modelResource'))},props,table)
    for g,v in a.items():
        if g not in parts or g=='glass' or g.startswith('pane_'):continue
        v[:,:,2]-=pivot
        yield g,v,parts[g]

def sample(tris,lo,hi,s,axis,origin,dims,points):
    # Orthographic depth at each of the actual ink positions, excluding its own plane.
    axes=[2-axis,1]
    low=origin[axes]-dims*.51
    high=origin[axes]+dims*.51
    cand=(lo[:,axes[0]]<high[0])&(hi[:,axes[0]]>low[0])&(lo[:,1]<high[1])&(hi[:,1]>low[1])
    cand &= (hi[:,axis]>origin[axis]-.055) if s==1 else (lo[:,axis]<origin[axis]+.055)
    ids=np.where(cand)[0]
    t=tris[ids,:,:3].astype(float)
    a,b,c=t[:,:,axes].transpose(1,0,2)
    def cross(u,v):return u[...,0]*v[...,1]-u[...,1]*v[...,0]
    det=cross(b-a,c-a)
    good=abs(det)>1e-10
    t,a,b,c,det,ids=(k[good] for k in (t,a,b,c,det,ids))
    query=points[:,None,axes]-a
    u=cross(query,c-a)/det
    v=cross(b-a,query)/det
    depth=s*((1-u-v)*t[:,0,axis]+u*t[:,1,axis]+v*t[:,2,axis]-points[:,None,axis])
    inside=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
    block=(inside&(depth>.00015)).any(1)
    back=np.where(inside&(depth<-.00015),-depth,99.).min(axis=1)
    return block.sum(),(back>.014).sum(),round(float(np.median(back))*1000,3), round(float(depth[inside].max(initial=0))*1000,3)

def one(cid):
    car=cars[cid]
    m=car['models'][0]
    t=path(m['textureResource'])
    d=db[t];W,H=d['dims']
    boxes={tuple(b):('print',k,title or sym) for b,k,title,sym,*_ in d['print']}
    boxes.update({tuple(b):('plate',k,k) for b,k,r in d['plates'] if b})
    boxes.update({tuple(b):('plate',k,k) for k,b in d['new'].items()})
    boxes.update({tuple(b):('name',k,k) for k,b in d['ink'].items()})
    if 'hd' in d:
        boxes={tuple(d['hd'].get(b,b)):v for b,v in boxes.items()}
    body=[];leaves=[[],[]]
    for g,arr,part in load(m):
        if g=='body':base=arr
        if 'doorXMultiplier' in part:
            for j in range(2):
                dx,dz=part_pose(part,j)
                leaves[j].append(arr[:,:,:3]+np.array([dx,0,dz],'f'))
        else:body.append(arr[:,:,:3])
    for i in (1,2):
        typ='bogie'+str(i)
        for g,arr,_ in load(car[typ+'Models'][0],car[typ+'Position']):body.append(arr[:,:,:3])
    sets=[]
    for j in range(2):
        tris=np.concatenate(body+leaves[j])
        sets.append((tris,tris.min(1),tris.max(1)))
    uv=base[:,:,6:]*[W,-H]+[0,H]
    span=np.ptp(uv,axis=1)
    mask=(span[:,0]>36)&(span[:,1]>28)
    groups=defaultdict(list)
    for i in np.where(mask)[0]:
        b=tuple(np.rint([*uv[i].min(0),*uv[i].max(0)]).astype(int))
        if b not in boxes:continue
        tri=base[i,:,:3]
        # Projected center in the horizontal/vertical plane. Bent logos
        # need not have the exact same min/max depth in each triangle.
        if np.ptp(tri[:,0])<np.ptp(tri[:,2])*.12:
            token=(b,np.sign(tri[:,0].mean()),round(float(tri[:,2].min()),3),round(float(tri[:,2].max()),3))
        else:token=(b,tuple(np.round(tri.min(0),4)),tuple(np.round(tri.max(0),4)))
        groups[token].append(i)
    result=[]
    for token,indices in groups.items():
        b=token[0]
        if len(indices)!=2:continue
        q=uv[indices].reshape(-1,2)
        pts=base[indices,:,:3].reshape(-1,3)
        mn,mx=q.min(0),q.max(0)
        corners=[pts[np.argmin(np.linalg.norm(q-p,axis=1))].astype(float) for p in (mn,(mx[0],mn[1]),mx,(mn[0],mx[1]))]
        tl,tr,br,bl=corners
        u,v=tr-tl,tl-bl
        anchor=np.mean(corners,axis=0)
        axis=0 if abs(u[0])<abs(u[2]) else 2
        sign=np.sign(anchor[axis])
        upright=sign*np.cross(u,v)[axis]>0 and v[1]>0
        kind,key,title=boxes[b]
        dims=np.array([np.linalg.norm(u),np.linalg.norm(v)])
        # The normal-depth coordinate of a swept nose is not affine over
        # the entire quad. Sample the same two triangles as the renderer.
        grid=[]
        for a in (.07,.2,.35,.5,.65,.8,.93):
            for y in (.11,.30,.50,.70,.89):
                point=mn+(mx-mn)*[a,y]
                for tri in indices:
                    uv0=uv[tri]
                    u1,v1=np.linalg.solve((uv0[1:]-uv0[0]).T,point-uv0[0])
                    if min(u1,v1,1-u1-v1)>=-1e-6:
                        grid.append(np.array([1-u1-v1,u1,v1])@base[tri,:,:3])
                        break
        grid=np.array(grid)
        assert len(grid)==35
        args=sign,axis,anchor,dims,grid
        closed,missing,depth,high=sample(*sets[0],*args)
        opened=sample(*sets[1],*args)[0]
        result.append([cid,kind,key,title,axis,*anchor.round(5),*dims.round(4),int(upright),closed,opened,missing,depth,high])
    return result

def main(source,out,loc=None,original=None):
    if loc is None:
        loc=FINE/"detail/identity_tiles.json"
        if original is None:original=FINE.parent/"ChinaTrains-All-MTR4-1.21.4.zip"
    start(source,loc,original)
    by={}
    for c in cars.values():by.setdefault(c['models'][0]['modelResource'],c['id'])
    with ProcessPoolExecutor(3,initializer=start,initargs=(source,loc,original)) as pool,open(out,'w') as f:
        w=csv.writer(f);w.writerow('cid kind key label axis x y z width height upright closed open unsupported gap_mm blocker_mm'.split())
        for rows in pool.map(one,by.values()):w.writerows(rows)

if __name__=='__main__':main(*sys.argv[1:])
