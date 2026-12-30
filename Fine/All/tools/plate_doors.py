"""Check every sampled nameplate against the full travelling envelope of moving leaves."""
# SPDX-License-Identifier: AGPL-3.0-only
import csv,json,sys
from collections import defaultdict
from zipfile import ZipFile
import numpy as np
from audit import array,faces,INDEX,path
from instances import unfurl_doors
from motion import part_pose

# Only Fidelity shipped two pairs of plates at different heights per body.
LEGACY_DOUBLE={'curban_byd_head'}|{'curban_'+key+'_'+end
    for key in ('cq2','cq2n','cq3') for end in ('head','mid')}

def validate_pairs(vehicles,targets,legacy=False):
    # Match inspect_decals.main: only the first owner of a shared OBJ is
    # sampled. New seating variants may introduce additional body files.
    owners={}
    for car in vehicles:
        owners.setdefault(car['models'][0]['modelResource'],car['id'])
    expected=set(owners.values())
    if not expected or expected!=set(targets):
        raise ValueError(('Nameplate coverage mismatch',sorted(expected^set(targets))))
    for cid,panels in targets.items():
        count=len(panels)
        if count!=2 and not (legacy and count==4 and cid in LEGACY_DOUBLE):
            raise ValueError((cid,'invalid nameplate count',count))
        if any(sum(s*p[0]>0 for p in panels)!=count//2 for s in (-1,1)):
            raise ValueError((cid,'missing or unequal side nameplates'))

def run(source,report):
    targets=defaultdict(list)
    with open(report) as stream:
        for row in csv.DictReader(stream):
            if row['kind']!='plate':continue
            assert row['axis']=='0'
            targets[row['cid']].append([float(row[key]) for key in 'x y z width height'.split()])
    plates,doors,warnings=0,0,[]
    with ZipFile(source) as z:
        vehicles=json.loads(z.read(INDEX))['vehicles']
        edition=json.loads(z.read('pack.mcmeta'))['pack']['description']
        validate_pairs(vehicles,targets,'实车精修版' in edition and 'Precision' not in edition)
        for car in vehicles:
            cid=car['id']
            if cid not in targets:continue
            plates+=len(targets[cid])
            m=car['models'][0]
            props,table=[json.loads(z.read(path(m[k]))) for k in ('modelPropertiesResource','positionDefinitionsResource')]
            groups={g:p for p in props['parts'] for g in p['names'] if 'doorXMultiplier' in p}
            if not groups:continue
            head,*raw=z.read(path(m['modelResource'])).split(b'\ng ')
            xyz=array(head.split(b'\nv ',1)[1].split(b'\nvt ',1)[0],b'\nv ',3)
            parts={g.splitlines()[0].decode():xyz[faces(g)[:,:,0]] for g in raw if g.startswith((b'door_',b'seal_'))}
            for key,tris in unfurl_doors(parts,props,table).items():
                part=groups[key]
                doors+=1
                # Both displacements are monotone, so the union of all
                # positions lies inside the swept bounds of the two ends.
                a,b=[part_pose(part,u) for u in (0,1)]
                lo=tris.min(1)+[min(a[0],b[0]),0,min(a[1],b[1])]
                hi=tris.max(1)+[max(a[0],b[0]),0,max(a[1],b[1])]
                for x,y,z0,w,h in targets[cid]:
                    # Include the folded metal rim with a 0.5 mm tolerance.
                    hit=(lo[:,2]<=z0+w/2+.0025)&(hi[:,2]>=z0-w/2-.0025)
                    hit&=(lo[:,1]<=y+h/2+.0025)&(hi[:,1]>=y-h/2-.0025)
                    hit&=hi[:,0]>=x-.012 if x>0 else lo[:,0]<=x+.012
                    if np.any(hit):warnings.append((cid,key,x,y,z0,int(hit.sum())))
    print(plates,'nameplates,',doors,'door leaves,',len(warnings),'potential overlaps')
    for hit in warnings:print(*hit)
    assert plates==sum(map(len,targets.values())) and doors>0
    if warnings:raise ValueError('Moving doors overlap a nameplate envelope')
if __name__=='__main__':run(*sys.argv[1:])
