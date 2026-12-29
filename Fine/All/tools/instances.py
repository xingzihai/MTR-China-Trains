"""Compile repeated OBJ details to native MTR 4 PositionDefinitions.

MTR parses the two bogies of every vehicle separately, even if their resource
names coincide. Sharing *within* each part reduces that cost. The independent
series packages remain a directly viewable ground truth, without instancing.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from struct import unpack
import subprocess

KEYS=('models','bogie1Models','bogie2Models')

# Explicit diffuse white is visually the MTR default. The native loader then
# shares the colour within a material instead of allocating it per vertex.
# default.png is MTR's alias for the vehicle's textureResource, also on panes.
LIBRARY=b''.join(b'newmtl '+name+b'\nKd 1 1 1\nd 1\nmap_Kd default.png\n\n'
                 for name in (b'default.png',b'default.png#interior_translucent'))


def path(resource):
    return 'assets/'+resource.replace(':','/',1)


def as_bytes(obj):
    return (json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()


def transform(pose,direction):
    s,x,y,z=pose
    # The OBJ loader applies the flip before translation. The x offset flips
    # with the part, y and z offsets are inverted (Blockbench coordinates).
    v=(s*x,-y,-direction*z)
    return s*direction,{k:round(n*.0000016,7) for k,n in zip('xyz',v) if n}


def placements(entry):
    for field,s in [('positions',1),('positionsFlipped',-1)]:
        for loc in entry.get(field,[]):
            yield s,(s*loc.get('x',0)/16,-loc.get('y',0)/16,-loc.get('z',0)/16)


def mounts(props,table):
    """Yield group -> rotations/translations back in the source OBJ frame."""
    positions={r['name']:r for r in table['positionDefinitions']}
    parts={g:p for p in props['parts'] for g in p['names']}
    for group,part in parts.items():
        if not group.startswith('repeat_'):continue
        base=group.split('_')[1]
        parent=parts[base]
        if dict(part,names=parent['names'],positionDefinitions=parent['positionDefinitions'])!=parent:
            raise ValueError('Template render or condition mismatch on '+group)
        k=-1 if parent['positionDefinitions']==['back'] else 1
        poses=[(s*k,(k*x,y,k*z)) for name in part['positionDefinitions']
               for s,(x,y,z) in placements(positions[name])]
        if ((1,(0.,0.,0.)) not in poses or len(poses)<2 or len(poses)!=len(set(poses))):
            raise ValueError('Invalid native placements for '+group)
        yield group,(base,poses)


def sliders(props,table):
    """Read a moving leaf in its parent coordinate frame, independent of the cab end."""
    positions={r['name']:r for r in table['positionDefinitions']}
    for part in props['parts']:
        if 'doorAnimationType' not in part:continue
        names=part['names']
        seals=[name for name in names if name.startswith('seal_')]
        if not seals:continue
        stem,=[name[5:] for name in names if name.startswith('door_')]
        base,=part['positionDefinitions']
        dz=0.
        if base=='slide_'+stem:
            (side,(x,y,z)),=placements(positions[base])
            if x or y:raise ValueError('Door left its lateral guide: '+stem)
            base='main' if side>0 else 'back'
            dz=side*z
        if base not in ('main','back') or len(seals)!=len(set(seals)):
            raise ValueError('Incorrectly positioned leaf: '+stem)
        yield part,base,stem,seals,dz


def original_parts(props,table):
    """Resolve leaf offsets to compare all other part properties verbatim."""
    restored={id(p):dict(p,positionDefinitions=[base],
                         names=[name for name in p['names'] if name not in seals])
              for p,base,_,seals,_ in sliders(props,table)}
    return dict(props,parts=[restored.get(id(p),p) for p in props['parts']])


def unfurl_doors(groups,props,table):
    """Restore visible door trim, glazing or platform references for inspection."""
    import numpy as np
    result={g:a for g,a in groups.items() if not g.startswith('seal_')}
    for _,_,stem,seals,dz in sliders(props,table):
        for prefix in ('door_','ref_','pane_'):
            key=prefix+stem
            if key not in groups:continue
            arr=groups[key]
            if prefix=='door_':
                arr=np.concatenate([arr]+[groups[tag] for tag in seals])
            if dz:
                arr=arr.copy()
                arr[:,:,2]+=dz
            result[key]=arr
    return result


def encode_layouts(template,properties,layouts,leaves=()):
    table=json.loads(template)
    props=json.loads(properties)
    parts={g:p for p in props['parts'] for g in p['names']}
    ids={}
    for base,name,_,poses in layouts:
        parent=parts[base]
        facing=parent['positionDefinitions']
        if facing not in (['main'],['back']):
            raise ValueError('Unexpected source placement '+str(facing))
        k=-1 if facing==['back'] else 1
        key=k,poses
        if key not in ids:
            entry=dict(name='set'+str(len(ids)))
            for pose in poses:
                s,loc=transform(pose,k)
                entry.setdefault('positionsFlipped' if s<0 else 'positions',[]).append(loc)
            table['positionDefinitions'].append(entry)
            ids[key]=entry['name']
        props['parts'].append(dict(parent,names=[name],positionDefinitions=[ids[key]]))
    for stem,dz,_,seals in leaves:
        p=parts['door_'+stem]
        if set(p['names'])!={'door_'+stem,'ref_'+stem,'pane_'+stem} or not seals:
            raise ValueError('Unexpected leaf assembly '+stem)
        if p['positionDefinitions']!=parts['body']['positionDefinitions']:
            raise ValueError('Missing door parent orientation '+stem)
        p['names'].extend(seals)
        if dz:
            k=-1 if p['positionDefinitions']==['back'] else 1
            side,loc=transform((1,0,0,dz),k)
            tag='slide_'+stem
            table['positionDefinitions'].append(
                {'name':tag,'positionsFlipped' if side<0 else 'positions':[loc]})
            p['positionDefinitions']=[tag]
    decoded={stem:(round(z*1e7),seals) for _,_,stem,seals,z in sliders(props,table)}
    if decoded!={stem:(dz,seals) for stem,dz,_,seals in leaves}:
        raise ValueError('MTR door pose round trip failed')
    # Decode with an independent, forward transform. Do not allow a sign or
    # scale mistake to silently survive serialisation, including on tail cars.
    lookup=dict(mounts(props,table))
    for base,name,_,poses in layouts:
        parent,items=lookup[name]
        if parent!=base or sorted(poses)!=sorted((s,*(round(v*1e7) for v in d)) for s,d in items):
            raise ValueError('MTR pose round trip failed on '+name)
    return as_bytes(props),as_bytes(table)


def compact(index,sources,overrides,protected,work,read):
    compiler=work/'repeat'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-ffp-contract=off',
                    str(Path(__file__).with_suffix('.cpp')),'-o',str(compiler)],check=True)
    owners=defaultdict(list)
    dims={}
    for car in index['vehicles']:
        for key in KEYS:
            m=car[key][0]
            owners[path(m['modelResource'])].append(m)
            tex=path(m['textureResource'])
            if tex not in dims:
                with sources[tex].open(tex) as png:
                    dims[tex]=unpack('>2I',png.read(24)[16:])

    def shrink(name):
        dims_here={dims[path(m['textureResource'])] for m in owners[name]}
        if len(dims_here)!=1:raise ValueError('Inconsistent textures on '+name)
        w,h=dims_here.pop()
        data=read(name)
        out=subprocess.run([str(compiler),str(w),str(h),str(protected.get(name,0))],
                           input=data,stdout=subprocess.PIPE,check=True).stdout
        meta,mesh=out.split(b'!\n',1)
        rows=[]
        leaves=[]
        for line in meta.decode('ascii').splitlines():
            base,group,count,*values=line.split()
            if base=='leaf':
                leaves.append((group,int(count),int(values[0]),values[1:]))
                continue
            poses=tuple(zip(*[iter(map(int,values))]*4, strict=True))
            rows.append((base,group,int(count),poses))
        a,b=data.count(b'\nf '),mesh.count(b'\nf ')
        saved=sum(count*(len(poses)-1) for _,_,count,poses in rows)
        if a-b!=saved+sum(n for _,_,n,_ in leaves):
            raise ValueError('Unbalanced triangle counts in '+name)
        target=work/('mesh-'+name.replace('/','_'))
        target.write_bytes(mesh.replace(b'\nv ',b'\nmtllib coats.mtl\nv ',1))
        return name,target,rows,leaves,a,b

    counts=Counter()
    edited=set()
    old_sources=set()
    used=set()
    with ThreadPoolExecutor(max_workers=3) as pool:
        for name,target,rows,leaves,a,b in pool.map(shrink,owners):
            overrides[name]=target
            n=len(owners[name])
            counts.update(meshes=1,original=a,stored=b,source=a*n,parsed=b*n,templates=len(rows),leaves=len(leaves),
                          shared_door_faces=n*sum(k for _,_,k,_ in leaves))
            for m in owners[name]:
                place=m['positionDefinitionsResource']
                if not rows and not leaves:
                    used.add(path(place))
                    continue
                old_sources.add(path(place))
                prop=path(m['modelPropertiesResource'])
                after=m['modelPropertiesResource'][:-5]+'_positions.json'
                loc=path(after)
                m['positionDefinitionsResource']=after
                if prop in edited:continue
                if loc in sources:raise ValueError('Placement file would be overwritten: '+loc)
                overrides[prop],overrides[loc]=encode_layouts(read(path(place)),read(prop),rows,leaves)
                # New assets use the overrides table. Only the keys of sources
                # are enumerated once the scratch tree has been prepared.
                sources[loc]=sources[prop]
                edited.add(prop)
    for key in old_sources-used:del sources[key]
    for name in owners:
        mtl=name.rsplit('/',1)[0]+'/coats.mtl'
        if mtl not in overrides:
            if mtl in sources:raise ValueError('Existing material file '+mtl)
            sources[mtl]=sources[name]
            overrides[mtl]=LIBRARY
    print('Native parts:',dict(counts))
    print('Reduction in source triangles read by MTR: %.1f%%' % (100*(1-counts['parsed']/counts['source'])))


def parse(raw,aisle=False):
    """Visible OBJ groups with xyz, normals and OpenGL UV, as float32."""
    import numpy as np
    header,*groups=raw.decode('ascii').split('\ng ')
    p,rest=header.split('\nvt ',1)
    t,n=rest.split('\nvn ',1)
    def arr(a,key,cols):
        return np.fromstring(a.replace('\n'+key+' ',' '),dtype='f4',sep=' ').reshape(-1,cols)
    pos=arr(p.split('\nv ',1)[1],'v',3)
    tex=arr(t,'vt',2)
    normal=arr(n,'vn',3)
    for g in groups:
        name=g.split('\n',1)[0]
        if name.startswith(('hit_','ref_')) and not (aisle and name=='hit_floor_aisle'):continue
        F=np.fromstring(g.split('\nf ',1)[1].replace('\nf ',' ').replace('/',' '),
                        dtype='i4',sep=' ').reshape(-1,3)-1
        yield name,np.column_stack((pos[F[:,0]],normal[F[:,2]],tex[F[:,1]]))


def expanded(groups,props,table):
    """Expand Nx3xK triangle arrays to their original (forward) part groups.

    Columns 0..2 represent the position. When K >= 6, 3..5 are normals.
    Leave UVs and other columns unchanged. Used only by tests and preview.
    """
    import numpy as np
    groups=unfurl_doors(groups,props,table)
    if not any(g.startswith('repeat_') for g in groups):return groups
    mapping=dict(mounts(props,table))
    result={g:[a] for g,a in groups.items() if g not in mapping}
    if any(g.startswith('repeat_') for g in result):
        raise ValueError('Template has no position definitions')
    for group,(base,deltas) in mapping.items():
        arr=groups[group]
        s=np.asarray([k for k,_ in deltas],dtype=arr.dtype)[:,None,None]
        p=np.asarray([v for _,v in deltas],dtype=arr.dtype)[:,None,None,:]
        copies=np.broadcast_to(arr,(len(s),*arr.shape)).copy()
        copies[:,:,:,0]*=s
        copies[:,:,:,2]*=s
        copies[:,:,:,:3]+=p
        if arr.shape[2]>=6:
            copies[:,:,:,3]*=s
            copies[:,:,:,5]*=s
        result[base].append(copies.reshape(-1,3,arr.shape[2]))
    return {g:np.concatenate(arrays) if len(arrays)>1 else arrays[0] for g,arrays in result.items()}
