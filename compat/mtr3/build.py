"""MTR 3.2.2 + NTE 0.5.2. Read only the signed v1.2 vehicle pack and catalogues."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import json, re, sys, argparse, hashlib, zipfile, csv, os, math, io
from collections import Counter
from functools import lru_cache
here = Path(__file__).resolve().parent
root = here.parents[1]
sys.path.insert(0,str(root/'Fine'))
from detail import signs

prefix='assets/mtr/ct3/'
index='assets/mtr/mtr_custom_resources.json'
credit='powered by xingzihai'
repo='https://github.com/xingzihai/MTR-China-Trains'
def data(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def path(r):
    assert r.startswith('mtr:') and '..' not in r
    return 'assets/'+r.replace(':','/')
def name(r):
    return r.split(':')[1]
def display(v,read):
    vertices=signs.geometry(v,read)
    if not len(vertices):return None
    lines=['# '+credit,'g display','usemtl white.png']
    for x,y,z,i,j,k,u,a in vertices:
        lines.extend(['v %.7f %.7f %.7f'%(x,y,z),'vn %.7f %.7f %.7f'%(i,j,k),'vt %.7f %.7f'%(u,1-a)])
    for j in range(1,len(vertices)+1,3):
        lines.append('f '+' '.join(f'{k}/{k}/{k}' for k in (j,j+1,j+2)))
    return ('\n'.join(lines)+'\n').encode()

def build(source,out,keys):
    cards=[]
    for sub in ('Rail','Metro','Urban'):
        raw=(root/'Fine'/sub/'gallery/catalog.js').read_text()
        for c in json.loads(raw.split('=',1)[1].strip().rstrip(';')):
            if not keys or c['key'] in keys:cards.append((sub,c))
    if keys and keys!={c['key'] for _,c in cards}:raise ValueError('Unknown key, see the TSV')
    if not keys:assert len(cards)==170
    out.parent.mkdir(parents=True,exist_ok=True)
    partial=out.with_suffix('.partial')
    manifest=io.StringIO()
    table=csv.writer(manifest,delimiter='\t',lineterminator='\n')
    table.writerow(['代号','名称','原编组节数','每节占格','建议停车轨长度（格）','车辆顺序'])
    used=set()
    trains={}
    objects={}
    stats=Counter()
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(partial,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as dest:
        def put(k,v):
            if k in used:raise ValueError(k)
            used.add(k)
            entry=zipfile.ZipInfo(k,(2026,1,1,0,0,0))
            dest.writestr(entry,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=4)
        @lru_cache(128)
        def read(r):return z.read(path(r))
        vs={v['id']:v for v in json.loads(z.read(index))['vehicles']}
        for filename in z.namelist():
            if filename in ['pack.png','NOTICE.txt','CREDITS.md'] or filename.startswith('LICENSES/'):put(filename,z.read(filename))
        put('pack.mcmeta',data(dict(pack=dict(pack_format=15,description='中国列车 · MTR 3 + NTE · '+str(len(cards))+' 款 · 免费\n'+credit))))
        put(prefix+'train.js',(here/'train.js').read_bytes())
        for sub,c in cards:
            key=c['key']
            ids=[v['id'] for v in c['formation']]
            lengths=[vs[i]['length'] for i in ids]
            pitch=math.floor(sum(lengths)/len(ids)+.5)
            label=c.get('label') or c['name']
            code='ct3_'+key
            assert code not in trains and re.fullmatch('[a-z0-9_]+',code)
            table.writerow([key,label,len(ids),pitch,len(ids)*pitch+1,','.join(ids)])
            meta=dict(cars=ids,lengths=lengths,pitch=pitch,label=label)
            put(prefix+'trains/'+key+'.json',data(meta))
            trains[code]=dict(name='[中国] '+label,description=f'{len(ids)} 节 · 建议停车轨 {len(ids)*pitch+1} 格 · NTE · '+credit,
                color=vs[ids[0]]['color'].lstrip('#'),base_type=f'train_{pitch-1}_2',
                bogie_position=round(min(pitch*.36,abs(vs[ids[0]]['bogie1Position'])),3),
                has_gangway_connection=any(vs[i]['hasGangway1'] for i in ids),
                bve_sound_base_id='a_train',script_texts=['var ctKey = "'+key+'";'],script_files=['mtr:ct3/train.js'])
        ids=sorted({x['id'] for _,c in cards for x in c['formation']})
        if not keys:assert set(ids)==set(vs) and len(ids)==626
        for i,cid in enumerate(ids):
            car=vs[cid]
            shapes=[]
            for typ,origin in [('models',0),('bogie1Models',car['bogie1Position']),('bogie2Models',car['bogie2Position'])]:
                m,=[q for q in car[typ] if q['modelResource'].endswith('.obj')]
                tex=name(m['textureResource'])
                obj=name(m['modelResource'])
                if prefix+tex not in used:put(prefix+tex,read(m['textureResource']))
                assert m['flipTextureV']
                if obj not in objects:
                    raw=z.read(path(m['modelResource']))
                    groups=set(re.findall(rb'^g (\S+)',raw,re.M))
                    objects[obj]={n.decode() for n in groups}
                    # Texture is bound per car. Do not use the MTR4 shader suffix in NTE.
                    raw=re.sub(rb'^mtllib [^\n]*\n',b'',raw,flags=re.M)
                    raw=raw.replace(b'usemtl default.png#interior_translucent',b'usemtl default.png')
                    put(prefix+obj,raw)
                props=json.loads(read(m['modelPropertiesResource']))
                mounts=json.loads(read(m['positionDefinitionsResource']))
                pos={}
                for d in mounts['positionDefinitions']:
                    pos[d['name']]=[[s,round(s*t.get('x',0)/16,7),round(-t.get('y',0)/16,7),round(-t.get('z',0)/16-origin,7)] for s,side in [(1,'positions'),(-1,'positionsFlipped')] for t in d.get(side,[])]
                parts=[]
                for part in props['parts']:
                    if part.get('type') in ('DOORWAY','FLOOR'):continue
                    poses=sum((pos[k] for k in part['positionDefinitions']),[])
                    assert poses
                    stage={'LIGHT':'light','ALWAYS_ON_LIGHT':'light','EXTERIOR':'exterior','INTERIOR':'interior','INTERIOR_TRANSLUCENT':'interiortranslucent'}[part['renderStage']]
                    dx=part.get('doorXMultiplier',0)
                    dz=part.get('doorZMultiplier',0)
                    if dx or dz:
                        assert len(poses)==1 and dx and part['doorAnimationType']=='PLUG_FAST'
                        dx=round(dx*poses[0][0]/16,7)
                        dz=round(-dz*poses[0][0]/16,7)
                        stats['leaves']+=1
                    groups=[tag for tag in part['names'] if not tag.startswith('ref_')]
                    if not set(groups)<=objects[obj]:raise ValueError((obj,set(groups)-objects[obj]))
                    parts.append([groups,stage,part.get('condition',''),dx,dz,poses])
                    stats['placements']+=len(poses)*len(groups)
                shapes.append([obj,tex,parts])
            screen=display(car,read)
            if screen:
                stats['displayCars']+=1
                put(prefix+'pis/'+cid+'.obj',screen)
            put(prefix+'cars/'+cid+'.json',data(dict(shapes=shapes,screen=bool(screen))))
            if i%75==0:print(i,cid,flush=True)
        # NTE has an independent rail registry. Keep the five beam profiles
        # selectable with the brush, including for partial Urban bundles.
        if any(sub=='Urban' for sub,c in cards):
            rails={}
            for rail in json.loads(z.read(index))['rails']:
                mesh=rail['modelResource']
                atlas=rail['textureResource']
                put(prefix+name(mesh),read(mesh))
                if prefix+name(atlas) not in used:put(prefix+name(atlas),read(atlas))
                rails['ct3_'+rail['id']]=dict(name=rail['name'], model='mtr:ct3/'+name(mesh),
                    textureId='mtr:ct3/'+name(atlas),flipV=rail['flipTextureV'],
                    yOffset=rail['modelYOffset'],repeatInterval=rail['repeatInterval'])
            stats['rails']=len(rails)
            assert len(rails)==5
            put('assets/mtrsteamloco/rails/ct3.json',data(rails))
        put(index,data(dict(custom_trains=trains)))
        stats.update(trains=len(trains),cars=len(ids),meshes=len(objects))
        put('MTR3.txt',('Minecraft Java 1.20.1 / MTR 3.2.2-hotfix-1 / NTE 0.5.2\n'+credit+'\n'+repo+'\n'+str(dict(stats))+'\n').encode())
        put('MTR3.tsv',manifest.getvalue().encode('utf-8-sig'))
    with zipfile.ZipFile(partial) as test:assert test.testzip() is None
    os.replace(partial,out)
    out.with_suffix('.tsv').write_text(manifest.getvalue(),encoding='utf-8-sig')
    with out.open('rb') as src:digest=hashlib.file_digest(src,'sha256').hexdigest()
    out.with_suffix('.zip.sha256').write_text(digest+'  '+out.name+'\n')
    print(out,dict(stats),digest)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=root/'ChinaTrains-All-MTR4-1.21.4.zip')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--keys',nargs='+')
    a=parser.parse_args()
    out=a.out or root.parent/('ChinaTrains-'+('Select' if a.keys else 'All')+'-MTR3-NTE-1.20.1.zip')
    if a.input.resolve()==out.resolve() or out.suffix!='.zip':raise ValueError('Use a separate .zip')
    build(a.input,out,set(a.keys or []))
