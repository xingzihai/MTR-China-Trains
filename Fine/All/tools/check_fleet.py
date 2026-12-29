"""Check all 170 formations against the assembled ZIP and the three source builds."""
# SPDX-License-Identifier: AGPL-3.0-only
from importlib.util import module_from_spec, spec_from_file_location
from hashlib import file_digest
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from PIL import Image
from build import CREDIT, FINE, INDEX, OUTPUT, REPO, SERIES, SIGNATURE, check
import instances
from audit import decode
import interior_credit, mark_metro, mark_rail, mark_urban, plates


def matrices(z,ref):
    return [json.loads(z.read(instances.path(ref[k+'Resource'])))
            for k in ('modelProperties','positionDefinitions')]


def cloud(mesh,n_badges=0):
    p,t,n,groups=mesh
    result={}
    for g,f in groups.items():
        if g=='interior' and n_badges:
            tail=f[-12*n_badges:,:,0]
            check(tail.min()==len(p)-n_badges*8 and tail.max()==len(p)-1,'Bad plate vertex range')
            f=f[:-12*n_badges]
        result[g]=np.concatenate((p[f[:,:,0]],n[f[:,:,2]],t[f[:,:,1]]),axis=2)
    return result


def canonical(tris,dims):
    """A sorted multiset of oriented triangles with normals and paint.

    Compare actual data, including duplicates. Only starting corner and order
    may vary. Palette ramps may choose a different shade of the same pigment.
    Labels and other mapped artwork retain the exact UVs from the source OBJ.
    """
    out=np.empty(tris.shape,dtype='i4')
    out[:,:,:3]=np.rint(tris[:,:,:3]*1e7)
    n=tris[:,:,3:6]
    out[:,:,3:6]=np.sign(n)*np.floor(np.abs(n)*1e6+.5)
    uv=tris[:,:,6:]
    tiny=uv*np.array([dims[0],-dims[1]])+[0,dims[1]]
    mask=(tiny[:,:,1]<191.95)&(tiny[:,:,0]<dims[0]-1824)
    out[:,:,6:]=np.where(mask[:,:,None],-1-np.floor(tiny/16),np.rint(uv*1e7))
    corners=np.lexsort((out[:,:,2],out[:,:,1],out[:,:,0]),axis=1)[:,:1]
    ordered=out[np.arange(len(out))[:,None],(corners+np.arange(3))%3]
    return np.sort(ordered.reshape(len(out),24).view('V96').ravel())


def equivalence(name,original,mesh,n_badges,dims,props,table):
    before=cloud(decode(original))
    after=instances.expanded(cloud(mesh,n_badges),props,table)
    check(before.keys()==after.keys(),'Part groups changed on '+name)
    count=0
    for g,src in before.items():
        dst=after[g]
        if not np.array_equal(src,dst):
            check(np.array_equal(canonical(src,dims),canonical(dst,dims)),
                  'Placement or appearance changed on '+name+' in '+g)
        count+=len(src)
    return count


def support_triangles(mesh):
    p,_,_,groups=mesh
    return {g:p[f[:,:,0]] for g,f in groups.items()}


def support(name, faces, panel, normal):
    """Check all four corners and centre against the original backing triangles."""
    axis = np.argmax(np.abs(normal))
    depth = (panel[0, axis] - faces[:, :, axis]) * normal[axis]
    candidates = faces[((depth > .0028) & (depth < .0042)).all(axis=1)]
    axes = [i for i in range(3) if i != axis]
    # A flush safety sign can mask the entire plaque despite having valid
    # support. Reserve a 3 cm gap in front of the enamel for flat artwork.
    flat = faces[((depth < 0) & (depth > -.03)).all(axis=1) & (np.ptp(depth,axis=1) < 1e-6)]
    if len(flat):
        near = flat[:, :, axes]
        lo,hi = panel[:, axes].min(axis=0), panel[:, axes].max(axis=0)
        overlap = (near.max(axis=1)>lo).all(axis=1) & (near.min(axis=1)<hi).all(axis=1)
        check(not overlap.any(), f'Obscured plaque on {name} at {panel.mean(axis=0).tolist()}')
    def cross(u, v):
        return u[:,0]*v[:,1] - u[:,1]*v[:,0]
    tri = candidates[:, :, axes]
    a = tri[:,0]
    b, c = tri[:,1] - a, tri[:,2] - a
    area = cross(b,c)
    valid = abs(area) > 1e-9
    area = np.where(valid, area, 1.)
    for pt in [*panel, panel.mean(axis=0)]:
        r = pt[axes]-a
        u,v = cross(r,c)/area, cross(b,r)/area
        hit = valid & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1.000001)
        check(hit.any(), f'Unsupported plaque on {name} at {pt.tolist()}')


def check_mesh(mode,card,vehicle,raw,signed,texture,ink,cab,props,table):
    name=vehicle['id']
    check(signed.startswith(SIGNATURE),'Missing OBJ author: '+name)
    placements=mode.placements(vehicle,raw,card)
    mesh=decode(signed)
    n=cab+len(placements)
    equivalent=equivalence(name,raw,mesh,n,texture.size,props,table)
    if 'kind:freight' in vehicle['tags']:
        check(n==0,'Unexpected cab or saloon in unoccupied wagon '+name)
        return 0,0,equivalent
    check(len(placements)>=1 and bool(cab)==(b'\ng cabopen\n' in raw),
          'Driving station or saloon missing on '+name)
    extra=mesh[0][-8*n:].reshape(-1,8,3)
    full=instances.expanded(support_triangles(mesh),props,table)
    # Remove only the plate faces. Otherwise the plate itself could act as
    # support or as an unintended obstacle in this test.
    faces=np.concatenate([full['body'],full['interior']])
    rigid=mesh[3]['interior']
    offset=len(full['body'])+len(rigid)
    faces=np.concatenate([faces[:offset-12*n],faces[offset:]])
    for plate, (x,y,z,normal,w) in zip(extra[cab:], placements, strict=True):
        check(np.allclose(plate[:4].mean(axis=0),[x,y,z]), 'Incorrect position on '+name)
        check(abs(np.linalg.norm(plate[2] - plate[1]) - w) < 1e-5, 'Incorrect width on '+name)
        support(name, faces, plate[:4], interior_credit.NORMALS[normal])
    # Both plate designs are compiled into the car's own texture atlas. Compare
    # the exact image region selected by the appended UVs, including all text.
    seq = signed.split(b'\nvt ',1)[1].split(b'\nvn ',1)[0].replace(b'\nvt ',b' ')
    uv = np.fromstring(seq, sep=' ').reshape(-1,2)
    for i in range(cab+1):
        offset=-5*(i+1)
        pattern=ink[0] if not i else ink[1]
        u,v = uv[offset]
        x,y = round(u*texture.width)-1, round((1-v)*texture.height)-1
        image = texture.crop((x,y,x+pattern.width,y+pattern.height))
        check(image.tobytes() in ([pattern.tobytes(),ink[2].tobytes()] if i else [pattern.tobytes()]),
              'Incorrect credit artwork on '+name)
    return cab, len(placements), equivalent


def inspect(z):
    cars = {v['id']: v for v in json.loads(z.read(INDEX))['vehicles']}
    ink = interior_credit.artwork(CREDIT,REPO), plates.artwork(CREDIT,REPO), plates.artwork(CREDIT,REPO,True)
    totals = np.zeros(6, dtype=int)
    matched=0
    for group, sub, count, num_cars, num_rails in SERIES:
        root = FINE/group
        cards = json.loads((root/'gallery/catalog.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
        check(len(cards)==count, 'Missing formations in '+group)
        check(sum(len(c['cars']) for c in cards)==num_cars, 'Missing cars in '+group)
        marker = {'Rail':mark_rail, 'Metro':mark_metro, 'Urban':mark_urban}[group]
        src = spec_from_file_location('cabcheck_'+group, root/'tools/check_cabs.py')
        validator = module_from_spec(src)
        src.loader.exec_module(validator)
        checked = set()
        atlas = None
        with ZipFile(root/f'China{group}-Fine-MTR4-1.21.4.zip') as separate:
            for card in cards:
                totals[0] += 1
                # The locomotive in a hauled consist may belong to another
                # catalogue card. Audit it at this consist's own eye position.
                lead=cars[card['formation'][0]['id']]['models'][0]
                model,props=['assets/'+lead[k+'Resource'].replace(':','/')
                             for k in ('model','modelProperties')]
                cfg,mounts=matrices(z,lead)
                positions=instances.expanded(support_triangles(decode(z.read(model))),cfg,mounts)
                totals[4:] += validator.check(card,None,cfg,positions)
                for item in card['cars']:
                    name = item['id']
                    vehicle = cars[name]
                    ref = vehicle['models'][0]
                    obj, tex, cfg = ['assets/'+ref[k+'Resource'].replace(':','/') for k in ('model','texture','modelProperties')]
                    check(CREDIT in vehicle['description'] and REPO in vehicle['description'], 'Vehicle credit missing: '+name)
                    totals[1] += 1
                    cab=0
                    for part in vehicle['models'][1:]:
                        if not part['modelResource'].endswith(('/cab_terminal.bbmodel','/cab_compact.bbmodel')):continue
                        path='assets/'+part['positionDefinitionsResource'].replace(':','/')
                        pos=json.loads(z.read(path))['positionDefinitions'][0]
                        cab+=len(pos['positions'])+len(pos['positionsFlipped'])
                    check(bool(cab)==any(t.startswith('type:cab_') for t in vehicle['tags']),
                          'Cab marker mismatch: '+name)
                    if tex != atlas:
                        atlas = tex
                        with Image.open(BytesIO(z.read(tex))) as im:
                            texture = im.convert('RGBA')
                    if obj not in checked:
                        checked.add(obj)
                        nd,npanel,count=check_mesh(marker,card,vehicle,separate.read(obj),z.read(obj),
                                                    texture,ink,cab,*matrices(z,ref))
                        totals[2:4]+=(nd,npanel)
                        matched+=count
                    for field in ('bogie1Models','bogie2Models'):
                        bogie=vehicle[field][0]
                        f=instances.path(bogie['modelResource'])
                        if f in checked:continue
                        checked.add(f)
                        check(instances.path(bogie['textureResource'])==tex,'Bogie texture mismatch '+f)
                        matched+=equivalence(f,separate.read(f),decode(z.read(f)),0,texture.size,*matrices(z,bogie))
    check(tuple(totals[:2])==(170,626) and tuple(totals[4:])==(170*9,0),'Incomplete fleet check')
    print(f"Confirmed {matched:,} source triangles after native placement, including both bogies.")
    print("OK. %d consists, %d entries, %d cab plates, %d saloon plates, %d clear rays and %d peripheral exceptions." % tuple(totals))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('The cab checks require Python assertions. Do not use -O.')
    target = Path(sys.argv[1]) if sys.argv[1:] else OUTPUT
    with target.open('rb') as stream:
        print('SHA-256 ', file_digest(stream, 'sha256').hexdigest())
        stream.seek(0)
        with ZipFile(stream) as assembled:
            inspect(assembled)
