"""Reconfigure intercity saloons in the assembled pack, retaining baked UVs.

Recheck a completed pair with
  python3 Fine/All/tools/express_seats.py <pack4.zip> [<pack3.zip>]

Diagrams and seating references (no external artwork is embedded):
https://www.thsrc.com.tw/ArticleContent/52ffe06e-3e38-4352-8170-93a768905dbd
https://www.thsrc.com.tw/ArticleContent/b249199d-badc-44bd-90af-9a90cff556a3
https://www.railway.gov.tw/tra-tip-web/tip/file/54864648-80c1-4b8b-af29-b0030ee9a6fa#page=3
https://www.railway.gov.tw/tra-tip-web/tip/file/d2a8e89f-1ab8-4355-9f5f-bf04c0a4f9af#page=38
https://terence0105.pixnet.net/blog/posts/4045144422
https://china-emu.cn/Trains/Model/Detail-99130-999-S.html

Geometric capacity is the number of physical chairs. Accessibility furniture
is static. Signs are printed with the digits on the original rack atlas and
rack-E from cab_text. Repeated non-cab cars share one numbering orientation.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from copy import deepcopy
import json
import sys
from zipfile import ZipFile
import numpy as np

_ROLES = {
    'tw700t': 'head mid short express_panto family first access mid panto mid short tail',
    'emu3000': 'head mid access_panto mid mid first family_panto mid mid panto mid tail',
    'temu1000': 'head mid panto mid mid panto mid tail',
    'temu2000': 'head mid panto mid mid panto mid tail',
}
FORMATIONS = {k:['cn_'+k+'_'+r for r in s.split()] for k,s in _ROLES.items()}
COUNTS = {
    'tw700t': [63,96,85,96,80,66,61,96,85,96,85,68],
    'emu3000': [40,52,38,52,52,30,26,52,52,52,52,40],
    'temu1000': [36,52,48,52,52,48,52,36],
    'temu2000': [34,52,48,52,52,48,52,34],
}
_CLONES = {
    'tw700t': {'short':'panto', 'family':'panto', 'access':'panto', 'express_panto':'mid'},
    'emu3000': {'access_panto':'panto', 'family_panto':'panto'},
}
_LABELS = dict(head='头车',tail='尾车',mid='标准车',panto='受电弓车',short='标准车',
               express_panto='受电弓车',access='无障碍车',family='标准车',
               access_panto='无障碍受电弓车',family_panto='多功能受电弓车')


def _hinges(a):
    """Two vertical rectangles per armrest post (four triangles per seat)."""
    p=a[:,:,:3]
    x,y,z=np.ptp(p,axis=1).T
    return ((abs(x-.032)<.0001)&(abs(y-.244)<.0001)&(z<.0001)&
            (abs(p[:,:,1].min(1)-1.381)<.0001))


def _rows(a,tail):
    z=np.sort(a[_hinges(a),0,2])
    cs=np.split(z,np.where(np.diff(z)>.1)[0]+1)
    return np.array([(float(c.min())+float(c.max()))*.5 for c in cs])+(-.124 if tail else .124)


def _marks(a,rows):
    x=abs(a[:,:,0])
    y,z=a[:,:,1],a[:,:,2]
    # Include steel feet, pivots, armrest posts, trays, convectors and their
    # grilles. Restrict every vertex to a seat bay so the WC / cab survives.
    seat=(((x>.26)&(x<1.31)&(y>=1.0019)&(y<=2.3)) |
          ((x>=1.2879)&(x<1.338)&(y>=1.0259)&(y<=1.2041))).all(1)
    rack=((abs(x-.836)<.0001)&(abs(y-2.898)<.0321)).all(1)
    i=np.argmin(abs(z.mean(1)[:,None]-rows),axis=1)
    ok=abs(z-rows[i,None]).max(1)<.402
    return seat&ok,rack&ok,i


def _key(a):
    return np.rint(a[:,:,:3]*1e4).astype('i4').reshape(len(a),9).copy().view('V36')[:,0]


def _decode(src):
    from instances import parse,expanded
    raw,props,table=src
    g={n:b.reshape(-1,3,8) for n,b in parse(raw)}
    return g,expanded(g,props,table)


def _collectors(src):
    # The two 700T collector cars differ. 04 has a full saloon with no WC,
    # 09 has a shorter saloon and the end service unit. Transfer the collector
    # only, including the feet, insulators and feeder, never the roof skin.
    m=_decode(src['mid'])[1]['body']
    b=_decode(src['panto'])[1]['body']
    c=b[(b[:,:,1].min(1)>3.4)&~np.isin(_key(b),_key(m))]
    assert len(c)==8341 and np.min(c[:,:,2])>2, 'unrecognised 700T roof'
    return c


def _glyphs(a,rack,i):
    result={}
    for s,letters in ((1,'ABC'),(-1,'DE')):
        for k in range(10):
            strip=a[rack&(i==k)&(a[:,0,0]*s>0)]
            strip=strip[np.argsort(strip[:,:,2].mean(1)*s,kind='stable')]
            for c,g in zip(f'{k+1:02}'+letters,strip.reshape(-1,2,3,8),strict=True):
                result[c]=g
    return result


def _type(glyphs,s,z,text,scale=1):
    for i,c in enumerate(text):
        if c==' ':continue
        q=glyphs[c].copy()
        if s*q[0,0,0]<0:
            q[:,:,[0,2,3,5]]*=-1
        mid=(float(q[:,:,2].min())+float(q[:,:,2].max()))*.5
        q[:,:,2]=(q[:,:,2]-mid)*scale+z+s*.045*scale*(i-(len(text)-1)*.5)
        yield q


def _box(x,y,z,X,Y,Z,paint):
    # Reuse in-atlas solid metal, fabric and rubber swatches on speed6.png.
    u,v={'steel':(1640,7),'trim':(1173,7),'fabric':(2249,8),'amber':(1752,7),
         'case':(1974,7),'sand':(641,1208)}[paint]
    low=np.minimum((x,y,z),(X,Y,Z))
    high=np.maximum((x,y,z),(X,Y,Z))
    pts=[]
    for axis in range(3):
        for sign in (-1,1):
            face=[]
            for a,b in [(0,0),(1,0),(1,1),(0,1)]:
                p=low.copy()
                if sign>0:p[axis]=high[axis]
                if a:p[(axis+1)%3]=high[(axis+1)%3]
                if b:p[(axis+2)%3]=high[(axis+2)%3]
                n=np.zeros(3)
                n[axis]=sign
                face.append([*p,*n,(u+.5)/4096,1-(v+.5)/2336])
            if sign<0:face.reverse()
            pts.extend([[face[0],face[i],face[i+1]] for i in (1,2)])
    return np.array(pts,dtype='f4')


def _single(two,side,first):
    """Use the sculpted aisle seat. Shorten both transverse supports while
    retaining both mount castings and the convector at the wall."""
    width=.501 if first else .445
    cut=1.307-width
    delta=width-.075
    q=two.copy()
    x=abs(q[:,:,0]); y=q[:,:,1]
    # Footrests project further aft than the base. Keep just the aisle
    # pedal, never the second pedal directly under the same cushion.
    base=(abs(q[:,:,2]).max(1)<.245)|(x.min(1)>1.287)
    frame=(y.min(1)<1.35)&(y.max(1)<1.39)&base
    # The neighbouring armrest wraps slightly over the centre of the bench.
    arm=(y.min(1)>=1.5939)&(y.max(1)<=1.6781)&(x.min(1)>cut-.011)
    keep=frame|((x.max(1)<cut)&~arm)
    q=q[keep]
    oldsign=np.sign(q[0,0,0])
    q[:,:,0]+=oldsign*delta*(abs(q[:,:,0])<cut)
    if oldsign!=side:
        q[:,:,[0,3]]*=-1
        q=q[:,::-1]
    assert _hinges(q).sum()==4
    # The outboard arm and lap-belt catch stay attached to the frame.
    return np.concatenate([q,
        _box(side*1.236,1.371,-.175,side*1.27,1.621,-.075,'case'),
        _box(side*1.223,1.597,-.194,side*1.28,1.675,.187,'trim'),
        _box(side*1.205,1.493,-.105,side*1.231,1.522,-.046,'amber')])


def _rack(side,z):
    """Baggage storage in lieu of selected bench rows, no floor changes."""
    for dz in (-.35,.35):
        for x in (.57,1.265):
            yield _box(side*(x-.018),1.002,z+dz-.018,side*(x+.018),2.25,z+dz+.018,'steel')
    for y in (1.035,1.653,2.239):
        yield _box(side*.54,y,z-.38,side*1.299,y+.031,z+.38,'case')
        yield _box(side*.537,y+.031,z-.38,side*.58,y+.069,z+.38,'trim')
    for y,colour in ((1.07,'fabric'),(1.688,'amber')):
        yield _box(side*.74,y,z-.21,side*1.175,y+.441,z+.211,colour)
        for dz in (-.133,.133):
            yield _box(side*.733,y,z+dz-.019,side*1.181,y+.447,z+dz+.019,'trim')
        yield _box(side*.955,y+.437,z-.08,side*.99,y+.501,z+.08,'case')


def _layout(key,role,rows):
    """Yield (side, z, number of places, strip, add storage)."""
    mid=(rows[-1]+rows[0])/2
    tail=role=='tail'
    if key=='tw700t':
        # Inclusive row numbers from the operator's 12 diagrams.
        a,b,pitch={
            'head':(1,13,1.015),'tail':(1,14,.966),
            'mid':(1,20,.99),'express_panto':(1,20,.99),
            'short':(2,18,1.015),'panto':(2,18,1.015),
            'family':(2,17,1.02),'first':(1,17,1.24),
            'access':(1,14,1.03),
        }[role]
        for number in range(a,b+1):
            z=mid+(1 if tail else -1)*pitch*(number-(a+b)/2)
            if role=='access':
                z=8.92-(number-1)*1.02-max(0,number-12)*1.09
            ca='AC' if role=='first' else 'ABC'
            de='DE'
            if number==1 and role in ('head','mid','express_panto'):de=''
            if number==b and role in ('tail','mid','express_panto'):de=''
            if role=='first' and number==1:ca=''
            if role=='access':
                if number==12:ca=''
                if number>=13:ca,de='A','E'
            for side,letters in ((1,ca),(-1,de)):
                yield -side if tail else side,z,len(letters),str(number)+letters,not letters
    else:
        capacity=COUNTS[key][FORMATIONS[key].index('cn_'+key+'_'+role)]
        first=role=='first'
        total=10 if first else (capacity+3)//4
        pitch=min(1.41 if first else 1.145,(rows[-1]-rows[0]+.16)/(total-1))
        if role=='family_panto':mid+=1.85
        # A full-width row uses 1/3 and 2/4. The premium single row has no
        # seats numbered 2, 6, ... , 38. Its single side carries 4, 8, ... 40.
        flip=key=='emu3000' and role=='panto'
        for j in range(total):
            z=mid+(1 if tail else -1)*pitch*(j-(total-1)/2)
            for s in (1,-1):
                odd=(s==1)!=flip
                nums=[j*4+1,j*4+3] if odd else [j*4+2,j*4+4]
                if first and not odd:nums=nums[1:]
                if not first and j==total-1 and capacity%4:
                    nums=[j*4+1 if odd else j*4+2]
                yield s,z,len(nums),' '.join('%02d'%n for n in nums),False


def _write_mesh(raw,remove,cut,extra):
    """Keep the source OBJ groups for glazing, moving leaves and hit areas
    byte for byte. Append indexed seat templates with original normals/UVs."""
    header,*original=raw.split(b'\ng ')
    points,rest=header.split(b'\nvt ',1)
    tex,normals=rest.split(b'\nvn ',1)
    sizes=[points.count(b'\nv '),tex.count(b'\nvt ')+1,normals.count(b'\nvn ')+1]
    joined=np.concatenate(list(extra.values())).reshape(-1,8)
    tags=[]
    ids=[]
    for c,base,fmt in zip((slice(0,3),slice(6,8),slice(3,6)),sizes,
            (b'%.8f %.8f %.8f',b'%.10f %.10f',b'%.9f %.9f %.9f')):
        vals,idx=np.unique(joined[:,c],axis=0,return_inverse=True)
        tags.append([fmt%tuple(v) for v in vals])
        ids.append(idx.ravel()+base+1)
    vertices=np.stack(ids,1).reshape(-1,9)
    f={}
    for g,a in extra.items():
        f[g]=b'\nf '.join(b'%d/%d/%d %d/%d/%d %d/%d/%d'%tuple(t) for t in vertices[:len(a)])
        vertices=vertices[len(a):]
    out=[points+b'\nv '+b'\nv '.join(tags[0])+b'\nvt '+tex+b'\nvt '+
         b'\nvt '.join(tags[1])+b'\nvn '+normals+b'\nvn '+b'\nvn '.join(tags[2])]
    for part in original:
        name=part.split(b'\n',1)[0].decode()
        if name in remove:continue
        if name in cut:
            prefix,*faces=part.split(b'\nf ')
            part=prefix+b'\nf '+b'\nf '.join(face for face,drop in zip(faces,cut[name],strict=True) if not drop)
        if name in f:part=part.rstrip()+b'\nf '+f.pop(name)
        out.append(part.rstrip())
    for n,b in f.items():
        out.append(n.encode()+b'\nusemtl default.png\nf '+b)
    return b'\ng '.join(out)+b'\n'


def _refit(src,key,role,collector,glyphs):
    from instances import as_bytes
    raw,props,table=deepcopy(src)
    geom,expanded=_decode((raw,props,table))
    saloon=expanded['interior']
    rows=_rows(saloon,role=='tail')
    seats,labels,which=_marks(saloon,rows)
    if not glyphs:glyphs.update(_glyphs(saloon,labels,which))
    cut={}
    drop=set()
    short=key=='tw700t' and role in ('short','family','access')
    if short:roofkeys=_key(collector)
    for name,data in geom.items():
        if name=='interior' or name.startswith('repeat_interior_'):
            seat,rack,_=_marks(data,rows)
            sel=seat|rack
        elif short and (name=='body' or name.startswith('repeat_body_')):
            sel=np.isin(_key(data),roofkeys)
        else:
            continue
        if name.startswith('repeat_'):
            if sel.any():
                assert sel.all(),(key,role,name,'partial seat/roof template')
                drop.add(name)
        else:
            cut[name]=sel
    props['parts']=[p for p in props['parts'] if not drop.intersection(p['names'])]
    parent=next(p for p in props['parts'] if 'interior' in p['names'])
    used={name for p in props['parts'] for name in p['positionDefinitions']}
    table['positionDefinitions']=[r for r in table['positionDefinitions'] if r['name'] in used]
    flipped=parent['positionDefinitions']==['back']
    # Copy both complete moulded banks including their footrests / hinges.
    banks={}
    for s in (-1,1):
        bank=saloon[seats&(which==2)&(saloon[:,0,0]*s>0)]
        bank[:,:,2]-=rows[2]
        if key=='tw700t' and role=='tail':
            bank[:,:,[0,3]]*=-1
            bank=bank[:,::-1]
            s=-s
        banks[s]=bank
    fixed=[]
    if role=='family_panto':
        # Keep a free multi-use bay opposite the luggage shelves.
        fixed.extend(_rack(-1,-4.45))
        fixed.extend(_rack(-1,-3.61))
        for z in (-4.83,-3.64,-2.45):
            fixed.append(_box(1.209,1.737,z-.022,1.332,1.795,z+.022,'steel'))
        fixed.append(_box(1.185,1.742,-4.87,1.222,1.786,-2.41,'amber'))
    mounts={}
    for s,z,count,text,rack in _layout(key,role,rows):
        if rack:
            fixed.extend(_rack(s,z))
            continue
        fixed.extend(_type(glyphs,s,z,text,1 if key=='tw700t' else .91))
        mounts.setdefault((s,count),[]).append(z)
    extra={}
    for idx,((s,count),locations) in enumerate(mounts.items()):
        bank=banks[s]
        if count==1:bank=_single(banks[-1],s,key!='tw700t')
        assert _hinges(bank).sum()==count*4
        bank=bank.copy()
        bank[:,:,2]+=locations[0]
        if len(locations)==1:
            fixed.append(bank)
            continue
        tag='saloon'+str(idx)
        name='repeat_interior_'+str(700+idx)
        extra[name]=bank
        poses=[{'z':round((z-locations[0])*(16 if flipped else -16),6)} for z in locations]
        table['positionDefinitions'].append({'name':tag,'positionsFlipped' if flipped else 'positions':poses})
        props['parts'].append(dict(parent,names=[name],positionDefinitions=[tag]))
    extra['interior']=np.concatenate(fixed)
    if role=='express_panto':extra['body']=collector
    return _write_mesh(raw,drop,cut,extra),as_bytes(props),as_bytes(table)


_ASSETS=('modelResource','modelPropertiesResource','positionDefinitionsResource')


def _fetch(car,read):
    from instances import path
    a,b,c=[read(path(car['models'][0][f])) for f in _ASSETS]
    return a,json.loads(b),json.loads(c)


def _measure(src):
    _,expanded=_decode(src)
    a=expanded['interior']
    hinges=a[_hinges(a)]
    assert len(hinges)%4==0
    return len(hinges)//4,round(float(expanded['body'][:,:,1].max()),2)


def apply(vehicles,read,write):
    from instances import path
    cars={v['id']:v for v in vehicles}
    glyphs={}
    for key,ids in FORMATIONS.items():
        prefix='cn_'+key+'_'
        source={k[len(prefix):]:_fetch(v,read) for k,v in cars.items() if k.startswith(prefix)}
        collector=_collectors(source) if key=='tw700t' else None
        clones=_CLONES.get(key,{})
        for name,origin in clones.items():
            cid=prefix+name
            assert cid not in cars
            car=deepcopy(cars[prefix+origin])
            car['id']=cid
            m=car['models'][0]
            for field in _ASSETS:
                m[field]=m[field].replace(key+'_'+origin,key+'_'+name)
            vehicles.append(car)
            cars[cid]=car
        for cid in dict.fromkeys(ids):
            role=cid[len(prefix):]
            car=cars[cid]
            places=COUNTS[key][ids.index(cid)]
            numbers=[f'{i+1:02d}' for i,n in enumerate(ids) if n==cid]
            kind=_LABELS.get(role,'商务车厢' if key=='tw700t' else '腾云座舱')
            model=car['name'].split(' ')[0]
            car['name']=f"{model} {'/'.join(numbers)} · {kind}"
            first,*rest=car['description'].splitlines()
            car['description']='\n'.join([first.split('  /')[0]+'  /  '+', '.join(numbers)+
                                         f' 车 · {places} 席',*rest])
            raw,p,t=_refit(source[clones.get(role,role)],key,role,collector,glyphs)
            count,height=_measure((raw,json.loads(p),json.loads(t)))
            assert count==places and (height>5)==role.endswith('panto'), (cid,count,height)
            for field,blob in zip(_ASSETS,(raw,p,t)):
                write(path(car['models'][0][field]),blob)


def _nte_count(z,cid):
    from instances import parse
    prefix='assets/mtr/ct3/'
    obj,_,parts=json.loads(z.read(prefix+'cars/'+cid+'.json'))['shapes'][0]
    groups={n:b.reshape(-1,3,8) for n,b in parse(z.read(prefix+obj))}
    faces=sum(int(_hinges(groups[n]).sum())*len(poses)
              for names,stage,_,_,_,poses in parts if stage=='interior'
              for n in names if n=='interior' or n.startswith('repeat_interior_'))
    assert faces%4==0
    return faces//4


def verify(pack4,pack3=None):
    with ZipFile(pack4) as z:
        cars={c['id']:c for c in json.loads(z.read('assets/mtr/mtr_custom_resources.json'))['vehicles']}
        for key,ids in FORMATIONS.items():
            metrics={cid:_measure(_fetch(cars[cid],z.read)) for cid in dict.fromkeys(ids)}
            actual=[metrics[c][0] for c in ids]
            assert actual==COUNTS[key],(key,actual)
            bows=[i+1 for i,c in enumerate(ids) if metrics[c][1]>5]
            assert bows==[i+1 for i,c in enumerate(ids) if c.endswith('panto')]
            print(key,actual,sum(actual),'panto',bows)
            if pack3:
                with ZipFile(pack3) as legacy:
                    nte=json.loads(legacy.read('assets/mtr/ct3/trains/'+key+'.json'))
                    assert ids==nte['cars']
                    count={c:_nte_count(legacy,c) for c in dict.fromkeys(ids)}
                    assert [count[c] for c in ids]==actual
                    print('NTE',key,'verified',sum(actual))


if __name__=='__main__':
    verify(*sys.argv[1:])
