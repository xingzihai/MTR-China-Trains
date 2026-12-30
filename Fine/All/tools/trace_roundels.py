"""Identify the old emblems by replaying original noses, never by carving a box.
Run against the published v1.3.0 file to refresh the checked-in face selectors.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import collections, hashlib, json, sys, re
from zipfile import ZipFile
from itertools import groupby
FINE=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(FINE/'Metro/tools'),str(FINE)]
from mesh import Mesh, Atlas
import build,metro

def source_faces(k,u,mod,role,rules):
    criteria=[]
    for spec in rules.split(','):
        name,low,high=re.fullmatch(r'(.*?):(\d+)-(\d+)',spec).groups()
        criteria.append(('/'+name,int(low),int(high)))
    found=[]
    def selected():
        frame=sys._getframe(1)
        while frame:
            for path,low,high in criteria:
                if frame.f_code.co_filename.endswith(path) and low<=frame.f_lineno<=high:
                    return frame.f_lineno
            frame=frame.f_back
    class Record(list):
        def append(self, item):
            line=selected()
            if line:found.append((line,item))
        def extend(self, items):
            line=selected()
            if line:found.extend((line,item) for item in items)
    L,_,z,_,_=metro.geometry(k,u,role)
    atlas=Atlas(4096,1200)
    atlas.profile=dict(key=k,role=role,number=u['number'],accent=u['accent'],series='metro',
                       style=build.style(k,1),city=u['city'],line=u['line'])
    atlas.sample=lambda *a:(0,0)
    atlas.lettering=lambda *a:[(0,0)]*4
    mesh=Mesh(atlas)
    mesh.groups=collections.defaultdict(Record)
    mod.front(mesh,k,z,L/2)
    scale=(1.464 if u['mid']>21 or u['train'].startswith('A') else 1.397)/metro.W
    verts=[None]+[(round(x*scale,7),y,z) for x,y,z in mesh.v]
    for line,t in found:
        dz=dict(cc1=-.0228,tp301=-.052,tp381=-.021).get(k,0.)
        if k=="nt1" and line==290:dz=-.0089
        if k in ('tyexp','tyloc'):dz=-.016-(.002 if line==189 else 0)-(.0001 if role in 'HC' else 0)
        yield tuple(sorted((x,y,round(z+dz,7)) for x,y,z in (verts[q[0]] for q in t)))

def match(key,raw,selected):
    verts=[None]
    rows=[]
    pts={p for t in selected for p in t}
    for line in raw.splitlines():
        if line.startswith(b'v '):verts.append(tuple(float(x) for x in line.split()[1:]))
        if line.startswith(b'g '):group=line[2:]
        if line.startswith(b'f '):
            row=tuple(sorted(verts[int(v.partition(b'/')[0])] for v in line.split()[1:]))
            if pts.intersection(row):
                rows.append((line,row,group))
    # Subdivision creates a vertex on each selected rounded edge. Locate
    # those triangles from two old endpoints and a new nearby midpoint.
    matched={row for _,row,_ in rows if row in selected}
    missing=set(selected)-matched
    extra=set()
    if missing:
        edges={frozenset((p,q)) for t in missing for p in t for q in t if p!=q}
        for _,tri,_ in rows:
            common=pts.intersection(tri)
            if len(common)==2 and common in edges:
                new=next(iter(set(tri)-common))
                if any(sum((a-b)**2 for a,b in zip(p,new))<.01 for p in common):extra.add(new)
    newpts=pts|extra
    chosen=[line for line,row,group in rows if row in matched or (extra.intersection(row) and set(row)<=newpts)]
    assert len(set(chosen))==len(chosen)
    out=dict(n=len(chosen),sha=hashlib.sha256(b'\n'.join(chosen)).hexdigest())
    out['box']=[[min(a),max(a)] for a in zip(*pts)]
    setchosen=set(chosen)
    indices={line:i for i,line in enumerate(t for t in raw.splitlines() if t.startswith(b'f ')) if line in setchosen}
    assert len(indices)==len(chosen)
    out['faces']=[]
    for _,grp in groupby(enumerate(sorted(indices.values())),lambda r:r[1]-r[0]):
        group=list(grp)
        out['faces'].append([group[0][1],group[-1][1]+1])
    print(key,len(selected),len(matched),len(chosen),len(extra),str(out['faces'])[:111],flush=True)
    return out
def d1_paint(rec,raw):
    # lingnan.py:454-455. The lower coupe cover stays white. Only the
    # upper two pieces of the white scarf above it obscure the blue visor.
    assert rec['faces']==[[10560,10676],[12842,12958]]
    rec['faces']=[[8655,8857],rec['faces'][0],[10912,11114],rec['faces'][1]]
    lines=[l for l in raw.splitlines() if l.startswith(b'f ')]
    selected=[l for lo,hi in rec['faces'] for l in lines[lo:hi]]
    rec['n']=len(selected)
    rec['sha']=hashlib.sha256(b'\n'.join(selected)).hexdigest()
    verts=[None]+[tuple(map(float,l.split()[1:])) for l in raw.splitlines() if l.startswith(b'v ')]
    pts=[verts[int(q.split(b'/')[0])] for line in selected for q in line.split()[1:]]
    rec['box']=[[min(a),max(a)] for a in zip(*pts)]

def trace(pack,dest):
    rules=dict(r.split('\t') for r in (FINE/'detail/nose_sources.tsv').read_text().splitlines())
    result={}
    with ZipFile(pack) as z:
        for k,(u,mod) in build.routes(rules).items():
            if rules[k]=='-':continue
            stems=[s for s in z.namelist() if s.startswith('assets/mtr/cnmetro/'+k+'_') and s.endswith('.obj') and ('_head' in s or '_tail' in s)]
            for stem in stems:
                role=u['consist'][-1 if '_tail' in stem else 0]
                faces=list(source_faces(k,u,mod,role,rules[k]))
                name=Path(stem).stem
                result[name]=match(name,z.read(stem),faces)
                if name=="gz18_head":d1_paint(result[name],z.read(stem))
    dest.write_text(json.dumps(dict(sorted(result.items())),indent=1)+'\n')
if __name__=='__main__':trace(sys.argv[1],Path(sys.argv[2]))
