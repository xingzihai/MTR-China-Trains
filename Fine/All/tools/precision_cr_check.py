"""Count the two CR400 layouts in the two release archives from actual meshes."""
# SPDX-License-Identifier: AGPL-3.0-only
import json,sys
from zipfile import ZipFile
from express_seats import _hinges, _nte_count
from cr_seats import _load, LAYOUT, TARGET
from instances import mounts

def verify(pack4,pack3):
    with ZipFile(pack4) as a, ZipFile(pack3) as b:
        cars={c['id']:c for c in json.loads(a.read('assets/mtr/mtr_custom_resources.json'))['vehicles']}
        for key in ('cr400af','cr400bf'):
            plan=json.loads(b.read('assets/mtr/ct3/trains/'+key+'.json'))['cars']
            assert plan==['cn_'+key+'_'+r for r in LAYOUT]
            measured={}
            for cid in dict.fromkeys(plan):
                raw,props,poses,groups,actual=_load(cars[cid],a.read)
                n=_hinges(actual['interior']).sum()
                assert n%4==0
                pod=sum(len(t) for name,(_,t) in mounts(props,poses) if name=='repeat_interior_pod')
                m=json.loads(b.read('assets/mtr/ct3/cars/'+cid+'.json'))['shapes'][0]
                repeats=sum(len(t) for parts,*_,t in m[2] if 'repeat_interior_pod' in parts)
                assert repeats==pod==(5 if cid.endswith(('_tail','_head')) else 0)
                assert _nte_count(b,cid)==n//4,(cid,n//4,_nte_count(b,cid))
                measured[cid]=int(n//4+pod)
            arr=tuple(measured[k] for k in plan)
            assert arr==TARGET,arr
            print(key,arr,sum(arr),'including 5+5 business seats; both builds verified')
if __name__=='__main__':verify(*sys.argv[1:])
