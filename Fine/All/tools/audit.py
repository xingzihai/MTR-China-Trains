"""Integrity and geometric regression checks for the released pack.

Reads only the ZIP files. No 3D viewer, Minecraft installation or GPU required.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import numpy as np
from build import check, FINE, INDEX, OUTPUT, SIGNATURE
sys.path.insert(0,str(FINE))
from detail.signs import panels
import instances
from motion import part_pose


def path(resource):
    return 'assets/'+resource.replace(':','/',1)


def array(data,marker,columns,dtype='f8'):
    raw=data.replace(marker,b' ')
    result=np.fromstring(raw,sep=' ',dtype=dtype).reshape(-1,columns)
    check(np.isfinite(result).all(),'Non-finite value')
    return result


def faces(group):
    raw=group.split(b'\nf ',1)[1].replace(b'/',b' ')
    result=array(raw,b'\nf ',3,'i4').reshape(-1,3,3)
    check(len(result)==group.count(b'\nf '),'Truncated group')
    return result-1


def motion(raw):
    head,*groups=raw.split(b'\ng ')
    points=array(head.split(b'\nv ',1)[1].split(b'\nvt ',1)[0],b'\nv ',3)
    return {g.split(b'\n',1)[0]:points[faces(g)[:,:,0]] for g in groups
            if g.startswith((b'hit_',b'ref_'))}


def compatibility(old,new):
    """Names, lengths, sounds, running gear and original door animations."""
    before,after=(json.loads(z.read(INDEX)) for z in (old,new))
    a,b=({c['id']:c for c in d['vehicles']} for d in (before,after))
    check(len(a)==626 and a.keys()==b.keys(),'Expected the v1.1.1 fleet')
    check(len(before['rails'])==5 and before['rails']==after['rails'],'Track definition changed')
    for rail in before['rails']:
        for k in ('modelResource','textureResource'):
            f=path(rail[k])
            check(old.read(f)==new.read(f),'Track content changed: '+f)
    seen=set()
    props=set()
    records=Counter()
    def parts(z,name,table):
        data=instances.original_parts(json.loads(z.read(name)),table)
        data['parts']=sorted([p for p in data['parts'] if p['names'][0] not in ('entrylit','cabdepot','cabforward','cabreverse') and
                              not p['names'][0].startswith('repeat_')],
                             key=lambda p:json.dumps(p,sort_keys=True))
        return data
    for name,car in a.items():
        revised=b[name]
        check({k:v for k,v in revised.items() if k not in instances.KEYS}==
              {k:v for k,v in car.items() if k not in instances.KEYS},'Vehicle definition changed: '+name)
        for k in instances.KEYS:
            ref=car[k][0]
            new_ref=revised[k][0]
            check(dict(new_ref,positionDefinitionsResource=ref['positionDefinitionsResource'])==ref,
                  'Body, bogie or texture assignment changed: '+name)
            check(all(item in revised[k][1:] for item in car[k][1:]),'Display removed: '+name)
            if k!='models':check(len(revised[k])==1,'Extra bogies on '+name)
            loc=path(ref['positionDefinitionsResource'])
            after_loc=path(new_ref['positionDefinitionsResource'])
            prop=path(ref['modelPropertiesResource'])
            if prop not in props:
                a_table=json.loads(old.read(loc))
                b_table=json.loads(new.read(after_loc))
                check(b_table['positionDefinitions'][:len(a_table['positionDefinitions'])]==
                      a_table['positionDefinitions'],'Placement rules changed: '+loc)
                check(parts(old,prop,a_table)==parts(new,prop,b_table),'Old part behaviour changed: '+prop)
                list(instances.mounts(json.loads(new.read(prop)),b_table))
                props.add(prop)
            f=path(ref['modelResource'])
            if f in seen:continue
            seen.add(f)
            x,y=old.read(f),new.read(f)
            check(x!=y and x.split(b'\ng ',1)[1]!=y.split(b'\ng ',1)[1],
                  'Unrevised mesh: '+f)
            m,n=motion(x),motion(y)
            origins=instances.unfurl_doors({g.decode():a for g,a in n.items()},
                                           json.loads(new.read(prop)),json.loads(new.read(after_loc)))
            n={g.encode():np.round(a,7) if g.startswith('ref_') else a for g,a in origins.items()}
            check(m.keys()==n.keys(),'Motion groups changed: '+f)
            for group,data in m.items():
                check(np.array_equal(data,n[group]),f'Changed footprint {f} {group}')
                records[group.split(b'_',1)[0].decode()]+=1
    check(len(seen)==585,'Incomplete body and bogie coverage')
    print(f'Compatibility OK. {len(a)} IDs, {len(props)} placement/part files, '
          f'{len(seen)} updated meshes, {sum(records.values())} unchanged collision and reference groups, 5 unchanged tracks.')


def decode(raw):
    header,*groups=raw.split(b'\ng ')
    in_pos,rest=header.split(b'\nvt ',1)
    in_tex,in_n=rest.split(b'\nvn ',1)
    p=array(in_pos.split(b'\nv ',1)[1],b'\nv ',3)
    uv=array(in_tex,b'\nvt ',2)
    n=array(in_n,b'\nvn ',3)
    check(len(p)==header.count(b'\nv ') and len(uv)==header.count(b'\nvt ')
          and len(n)==header.count(b'\nvn '),'Truncated OBJ')
    check(np.max(np.abs(np.linalg.norm(n,axis=1)-1))<.002,'Nonunit normal')
    check(uv.min()>=-.00001 and uv.max()<=1.00001,'UV out of range')
    check(np.max(np.abs(p))<=21.,'Bad vertex')
    result={}
    for group in groups:
        key=group.split(b'\n',1)[0].decode('ascii')
        check(key not in result,'Duplicate group '+key)
        f=faces(group)
        check(f.min()>=0 and (f.max(axis=(0,1))<[len(p),len(uv),len(n)]).all(),
              'OBJ index out of range: '+key)
        result[key]=f
    return p,uv,n,result


def winding(data):
    p,_,n,groups=data
    counts=Counter()
    for group,f in groups.items():
        t=p[f[:,:,0]]
        cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        areas=np.linalg.norm(cross,axis=1)
        dot=np.einsum('ijk,ik->ij',n[f[:,:,2]],cross)
        counts['degenerate']+=int((areas<1.e-11).sum())
        counts['reversed']+=int((dot.min(axis=1)<-areas*.001).sum())
        counts['triangles']+=len(t)
        if not group.startswith(('hit_','ref_')):counts['visible']+=len(t)
    return counts


def blockers(mesh,car,read):
    """Locate backing and obstacles through 21 points on each MTR text plane.

    Do the tests in OBJ coordinates; for 'back' the position file has
    already flipped the signature and the whole mesh is rotated by MTR.
    """
    p,_,_,groups=mesh
    model=car['models'][0]
    props=json.loads(read(model['modelPropertiesResource']))
    parts={g:d for d in props['parts'] for g in d['names']}
    rotation=np.array([-1,1,-1] if parts['body']['positionDefinitions']==['back'] else [1,1,1])
    rigid_groups={g:p[f[:,:,0]] for g,f in groups.items() if g in ('body','interior','light','glass') or g.startswith('repeat_')}
    table=json.loads(read(model['positionDefinitionsResource']))
    rigid=np.concatenate([a for group,a in instances.expanded(rigid_groups,props,table).items() if group!='glass'])
    opening=[]
    moving=instances.unfurl_doors({g:p[f[:,:,0]] for g,f in groups.items()
                                    if g.startswith(('door_','pane_','seal_'))},props,table)
    for g,shape in moving.items():
        dx,dz=part_pose(parts[g],1.)
        shift=np.array([dx,0.,dz])
        opening.append((shape,shift))
    problems=[]
    counts=Counter()
    for slot,corners,normal in panels(car,read):
        name=('route','destination','station','desk','route','destination','front_route','front_destination','cab_station','desk','cab_station','line_colour')[slot]
        counts[name]+=1
        corners*=rotation
        n=normal*rotation
        w=corners[2]-corners[1]
        h=corners[0]-corners[1]
        width,height=np.linalg.norm(w),np.linalg.norm(h)
        basis=np.vstack((w/width,h/height,n)).T
        check(np.allclose(basis.T@basis,np.eye(3)) and np.linalg.det(basis)>.99999,'Bad screen orientation')
        points=np.array([[u*width,v*height] for u in np.linspace(-.4375,.4375,7)
                         for v in (-.31,0,.31)])
        origin=corners.mean(0)
        reach=.5*(np.abs(w)+np.abs(h))
        near=origin-reach+np.minimum(n*-.044,n*.082)
        far=origin+reach+np.maximum(n*-.044,n*.082)
        def subset(tri):
            q=(tri.max(1)>=near).all(1)&(tri.min(1)<=far).all(1)
            return (tri[q]-origin)@basis
        def hits(tri):
            root=tri[:,0]
            a=tri[:,1]-root
            b=tri[:,2]-root
            area=a[:,0]*b[:,1]-a[:,1]*b[:,0]
            ok=np.abs(area)>1.e-12
            denom=np.where(ok,area,1.)
            x=points[:,None,0]-root[:,0]
            y=points[:,None,1]-root[:,1]
            u=(x*b[:,1]-y*b[:,0])/denom
            v=(y*a[:,0]-x*a[:,1])/denom
            inside=ok&(u>=-.00001)&(v>=-.00001)&(u+v<=1.00001)
            depth=root[:,2]+u*a[:,2]+v*b[:,2]
            return inside,depth
        hit,dist=hits(subset(rigid))
        backs=(hit&(dist>=-.044)&(dist<-.00001)).any(1)
        if not backs.all():
            problems.append((name,'backing',int((~backs).sum()),origin.tolist()))
        if (hit&(dist>=-.00001)&(dist<.082)).any():
            problems.append((name,'covered',int((hit&(dist>=-.00001)&(dist<.082)).any(1).sum()),origin.tolist()))
        if name in ('route','destination'):
            for tri,shift in opening:
                if (tri[:,:,1].max()<near[1] or tri[:,:,1].min()>far[1] or
                    (tri.max(axis=(0,1))+np.maximum(0,shift)<near).any() or
                    (tri.min(axis=(0,1))+np.minimum(0,shift)>far).any()):continue
                for t in (0,.25,.5,.75,1):
                    hit,dist=hits(subset(tri+shift*[min(1,4*t),0,t]))
                    if (hit&(dist>=-.004)&(dist<.082)).any():
                        problems.append((name,'door overlap',t,origin.tolist()))
                        break
    return counts,problems


def inspect(z,report=None,diagnose=False):
    data=json.loads(z.read(INDEX))
    vehicles=data['vehicles']
    by_resource={}
    def read(r):return z.read(path(r))
    for c in vehicles:
        by_resource.setdefault(path(c['models'][0]['modelResource']),[]).append(c)
    summary=Counter()
    issues=[]
    rows=[]
    sources=sorted(n for n in z.namelist() if n.endswith('.obj'))
    for name in sources:
        raw=z.read(name)
        if not diagnose:check(raw.startswith(SIGNATURE),'Missing creator signature: '+name)
        try:mesh=decode(raw)
        except Exception as ex:raise ValueError(name) from ex
        stats=winding(mesh)
        if stats['degenerate'] or stats['reversed']:
            issues.append((name,'triangles',stats['degenerate'],stats['reversed']))
        owners=by_resource.get(name,[])
        if owners:stats['bodies']=1
        for c in owners:
            kind,errors=blockers(mesh,c,read)
            stats.update(kind)
            issues.extend((c['id'],*e) for e in errors)
        summary.update(stats)
        rows.append([name.split('mtr/')[-1],len(owners),len(mesh[0]),stats['triangles'],
                     stats['visible'],stats['desk'],stats['station'],stats['route'],stats['destination'],
                     stats['front_route'],stats['front_destination'],stats['cab_station'],stats['line_colour']])
    if report:
        with Path(report).open('w',newline='',encoding='utf8') as f:
            out=csv.writer(f,lineterminator='\n')
            out.writerow(['model','vehicle_entries','vertices','triangles','drawable_triangles',
                          'cab_displays','next_station_displays','side_route_displays','side_destination_displays',
                          'front_route_displays','front_destination_displays','cab_station_displays','route_colour_displays'])
            out.writerows(rows)
    for msg in issues:print('Issue:',*msg)
    print(len(vehicles),'vehicles,',len(sources),'OBJs',dict(summary),len(issues),'issues')
    if not diagnose:
        check(not issues,'Unresolved mesh or display problems')
        if b'Precision' in z.read('pack.mcmeta'):
            check(len(vehicles)==634 and summary['bodies']==525,'Incomplete Precision fleet')
            expected={path(m['modelResource']) for v in vehicles for k in ['models','bogie1Models','bogie2Models']
                      for m in v[k] if m['modelResource'].endswith('.obj')}
            expected.update(path(r['modelResource']) for r in json.loads(z.read(INDEX))['rails'])
            check(expected==set(sources),'Unresolved or unused OBJ resources')
        else:
            check(len(vehicles)==626 and len(sources)==590 and summary['bodies']==517,'Incomplete fleet')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip',type=Path,nargs='?',default=OUTPUT)
    parser.add_argument('--previous',type=Path)
    parser.add_argument('--report',type=Path,help='Write per-mesh CSV statistics')
    parser.add_argument('--diagnose',action='store_true',help='Also accept partial/unsigned test builds and list all issues')
    args=parser.parse_args()
    with ZipFile(args.zip) as z:
        if args.previous:
            with ZipFile(args.previous) as old:
                compatibility(old,z)
        inspect(z,args.report,args.diagnose)
