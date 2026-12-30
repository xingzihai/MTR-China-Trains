"""Parcel full-fleet winding, UV, backing and screen checks across three workers."""
# SPDX-License-Identifier: AGPL-3.0-only
import sys,csv,json
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from zipfile import ZipFile
from audit import INDEX, path, SIGNATURE, decode, winding, blockers

def setup(src):
    global z,vehicles,by
    z=ZipFile(src)
    vehicles=json.loads(z.read(INDEX))['vehicles']
    by=defaultdict(list)
    for c in vehicles:by[path(c['models'][0]['modelResource'])].append(c)

def one(k):
    stats=Counter()
    errors=[]
    def read(r):return z.read(path(r))
    raw=z.read(k)
    assert raw.startswith(SIGNATURE)
    mesh=decode(raw)
    stats.update(winding(mesh))
    if stats['degenerate'] or stats['reversed']:errors.append((k,'triangles',stats))
    if by[k]:stats['bodies']=1
    for c in by[k]:
        kind,issues=blockers(mesh,c,read)
        stats.update(kind)
        errors.extend((c['id'],*j) for j in issues)
    return [k.split('mtr/')[-1],len(by[k]),len(mesh[0]),*[stats[key] for key in
            'triangles visible desk station route destination front_route front_destination cab_station line_colour'.split()]],stats,errors

def check(src,report):
    setup(src)
    summary=Counter()
    errors=[]
    sources=sorted(k for k in z.namelist() if k.endswith('.obj'))
    expected={path(m['modelResource']) for v in vehicles for k in ['models','bogie1Models','bogie2Models']
              for m in v[k] if m['modelResource'].endswith('.obj')}
    expected.update(path(r['modelResource']) for r in json.loads(z.read(INDEX))['rails'])
    assert set(sources)==expected,(set(sources)^expected)
    with open(report,'w') as f,ProcessPoolExecutor(3,initializer=setup,initargs=(src,)) as pool:
        w=csv.writer(f)
        w.writerow('model vehicle_entries vertices triangles drawable_triangles cab_displays next_station_displays side_route_displays side_destination_displays front_route_displays front_destination_displays cab_station_displays route_colour_displays'.split())
        for row,stats,issues in pool.map(one,sources):
            w.writerow(row)
            summary.update(stats)
            errors+=issues
    for msg in errors:print('Issue:',*msg)
    print(len(vehicles),'vehicles,',len(sources),'OBJs',dict(summary),len(errors),'issues')
    assert not errors and len(vehicles)==634 and summary['bodies']==525

if __name__=='__main__':check(*sys.argv[1:])
