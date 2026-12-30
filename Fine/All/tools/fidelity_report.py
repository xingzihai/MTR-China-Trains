"""Build a reader-facing formation report using the two installed pack manifests."""
# SPDX-License-Identifier: AGPL-3.0-only
from collections import defaultdict
import csv,json,sys
from pathlib import Path
from zipfile import ZipFile
from identity import INDEX

def read(p,delim=','):
    with p.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f,delimiter=delim)

def run(four,three,verification,out):
    meta={r['key']:r for r in read(four.with_suffix('.tsv'),'\t')}
    old,new=(defaultdict(list) for _ in range(2))
    for data,fn in ((old,'oldfinal.csv'),(new,'final.csv')):
        for row in read(verification/fn):data[row['cid']].append(row)
    assert old.keys()==new.keys() and len(new)==517
    canonical,alias={},{}
    with ZipFile(four) as pack:
        for v in json.loads(pack.read(INDEX))['vehicles']:
            alias[v['id']]=canonical.setdefault(v['models'][0]['modelResource'],v['id'])
    seen=set()
    with out.open('w',encoding='utf-8-sig',newline='') as dst:
        w=csv.writer(dst,delimiter='\t',lineterminator='\n')
        w.writerow(['编组','代号','本车型制造方或联合方','编组节数','编组内去重车体数','标识采样面数','其中铭牌数',
                    '上版关门遮挡面数','本版关门遮挡面数','本版开门铭牌遮挡数','本版开门其他标识遮挡面数','镜像面数'])
        for train in read(three.with_suffix('.tsv'),'\t'):
            k=train['代号']
            assert k not in seen
            seen.add(k)
            ids={alias[i] for i in train['车辆顺序'].split(',')}
            assert ids<=new.keys()
            a,b=([r for i in ids for r in data[i]] for data in (old,new))
            assert len(a)==len(b)
            w.writerow([train['名称'],k,meta[k]['manufacturer'] or '待核实具体车号或批次',train['原编组节数'],len(ids),
                        len(b),sum(r['kind']=='plate' for r in b),
                        sum(int(r['closed'])>0 for r in a),sum(int(r['closed'])>0 for r in b),
                        sum(int(r['open'])>0 and r['kind']=='plate' for r in b),
                        sum(int(r['open'])>0 and r['kind']!='plate' for r in b),sum(r['upright']!='1' for r in b)])
    assert seen==meta.keys() and len(seen)==170
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
