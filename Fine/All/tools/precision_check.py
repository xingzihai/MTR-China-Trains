"""Compare the assembled 4 and 3 editions, including every installed atlas."""
# SPDX-License-Identifier: AGPL-3.0-only
import csv, sys, io
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
import json
import numpy as np
from PIL import Image, ImageChops
from precision import sha,INDEX,FINE,path,BASE,EXPECTED,catalogue
from makers_precision import MAKERS

def material_changes(baseline,pack,cars):
    # Sample the changed texels at actual in-use UVs, after the seating pass.
    by=defaultdict(lambda:defaultdict(list))
    for cid,v in cars.items():
        m=v['models'][0]
        by[path(m['textureResource'])][path(m['modelResource'])].append(cid)
    seen={}
    assert len(by)==27
    for t,chart in by.items():
        a=Image.open(io.BytesIO(baseline.read(t))).convert('RGBA')
        b=Image.open(io.BytesIO(pack.read(t))).convert('RGBA')
        assert a.size==b.size
        delta=np.asarray(ImageChops.difference(a.getchannel('R'),b.getchannel('R')))
        del a,b
        for obj,ids in chart.items():
            raw=pack.read(obj)
            header,groups=raw.split(b'\ng ',1)
            uv=np.fromstring(header.split(b'\nvt ',1)[1].split(b'\nvn ',1)[0].replace(b'\nvt ',b' '),sep=' ').reshape(-1,2)
            x=np.clip((uv[:,0]*delta.shape[1]).astype(int),0,delta.shape[1]-1)
            y=np.clip(((1-uv[:,1])*delta.shape[0]).astype(int),0,delta.shape[0]-1)
            changed=np.flatnonzero(delta[y,x]>0)+1
            # Referenced, visible UVs only, never unused vt records or hit volumes.
            used=[]
            for g in groups.split(b'\ng '):
                if g.startswith((b'hit_',b'ref_')):continue
                faces=g.split(b'\nf ',1)[1].replace(b'\nf ',b' ').replace(b'/',b' ')
                used.append(np.fromstring(faces,sep=' ',dtype='i4').reshape(-1,3)[:,1])
            num=len(np.intersect1d(changed,np.concatenate(used)))
            if not num:raise ValueError(ids)
            for i in ids:seen[i]=num
    print('Changed texture coverage',len(seen),'minimum referenced UVs',min(seen.values()),flush=True)
    return seen

def check(old,file4,file3,output):
    assert sha(old)==BASE
    assert all(sha(f)==f.with_suffix('.zip.sha256').read_text().split()[0] for f in (file4,file3))
    baseline,a,b=map(ZipFile,(old,file4,file3))
    assert len(a.namelist())==len(set(a.namelist())) and a.testzip() is None
    index=json.loads(a.read(INDEX))
    passengers={v['id']:v for v in index['vehicles']}
    assert set(passengers)=={v['id'] for v in json.loads(baseline.read(INDEX))['vehicles']}|EXPECTED
    assert a.read('FORMATIONS.tsv')==file4.with_suffix('.tsv').read_bytes()
    for k in ('NOTICE.txt','CREDITS.md','pack.png','LICENSES/CC-BY-NC-SA-4.0.txt','LICENSES/CC0-1.0.txt'):
        assert a.read(k)==b.read(k)==baseline.read(k)
    for k in set(i['models'][0]['textureResource'] for i in passengers.values()):
        assert a.read(path(k))==b.read('assets/mtr/ct3/'+k.split(':')[1])
    sets=catalogue(index['vehicles'])
    trains=json.loads(b.read(INDEX))['custom_trains']
    load=lambda key:json.loads(b.read('assets/mtr/ct3/'+key+'.json'))
    details={i:load('cars/'+i) for i in passengers}
    assert len(trains)==len(sets)==170
    makers={r['key']:r['manufacturer'] for r in csv.DictReader(
        (FINE.parent/'docs/identity.tsv').open(encoding='utf8'),delimiter='\t')}
    makers.update(MAKERS)
    hits=material_changes(baseline,a,passengers)
    metrics=Counter()
    with output.open('w',encoding='utf-8-sig') as stream:
        table=csv.writer(stream,delimiter='\t',lineterminator='\n')
        table.writerow(['编组','代号','车系','节数','MTR 4 长度（格）','MTR 3 建议停车轨（格）','MTR 3 车长偏差（%）',
                        '贯通接口','带动态屏车辆','带数字速度表车辆','门动画','MTR 4 声音配置','MTR 3 声音配置',
                        '材质改动覆盖车辆','制造资料参考','车辆 ID 顺序'])
        for key,(group,label,seq) in sets.items():
            plan=load('trains/'+key)
            assert seq==plan['cars']
            vs=[passengers[c] for c in seq]
            assert [v['length'] for v in vs]==plan['lengths']
            lengths=sum(plan['lengths'])
            pitch=plan['pitch']*len(seq)
            fitted=max(pitch-.95,min(pitch+.95,max(.96*lengths,min(1.04*lengths,pitch))))
            assert abs(fitted/lengths-1)<.05
            joints=0
            for c in seq:
                v=passengers[c]
                assert details[c]['gangways']==[v['hasGangway1'],v['hasGangway2']]
                assert all('ct_' in v['bveSoundBaseResource'] for v in vs)
            for left,right in zip(seq,seq[1:]):
                if details[left]['gangways'][1] and details[right]['gangways'][0]:joints+=1
            metrics['open']+=joints
            metrics['closed']+=len(seq)-1-joints
            metrics['withGangway']+=int(joints>0)
            metrics['withMaker']+=bool(makers[key])
            metrics['positions']+=len(seq)
            table.writerow([label,key,dict(Rail='铁路',Metro='地铁',Urban='其他城轨')[group],len(seq),round(lengths,3),
                 pitch+1,round(100*(fitted/lengths-1),3),joints,sum(details[i]['screen'] for i in seq),
                 sum(details[i]['dial'] for i in seq),', '.join(sorted({details[i]['motion'] for i in seq})),
                 ', '.join(sorted({v['bveSoundBaseResource'] for v in vs})),trains['ct3_'+key]['bve_sound_base_id'],
                 sum(bool(hits[i]) for i in seq),makers[key] or '未确定具体总装厂',','.join(seq)])
    print(dict(metrics),flush=True)
    print('MTR 4 configurations',len(set(v['bveSoundBaseResource'] for v in passengers.values())),
          'NTE',len(set(t['bve_sound_base_id'] for t in trains.values())))
    print('NTE',sum(bool(c['dial']) for c in details.values()),'cab cars with digital dials')
    print('MTR 4',len(passengers),'vehicles, NTE',len(trains),'matching consists')

if __name__=='__main__':check(*map(Path,sys.argv[1:]))
