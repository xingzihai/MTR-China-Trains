"""Build the separate, city-selectable MTR 4 China Urban Rail pack."""
import argparse
import json
import re
import zipfile
from collections import defaultdict
from importlib import import_module
from pathlib import Path
from PIL import Image,ImageDraw
from mesh import Mesh,Atlas
from urbogies import bogie
import railstyles
import metro
from detail import display

ROOT=Path(__file__).resolve().parents[1]
ZIP='ChinaUrban-Fine-MTR4-1.21.4.zip'
NS='mtr:cnurban/'
FOLDER=Path('assets')/'mtr'/'cnurban'
CATEGORIES=dict(tram='现代有轨电车',heritage='经典有轨电车',saddle='跨座式单轨',sky='悬挂式单轨',maglev='中低速磁浮',fast='高速磁浮')
EXTRA=('khlrt','dhlrt','tpbr','tpyel')
CATEGORIES['medium']='中运量捷运'
SOURCES='southtram hktram easttram straddle sky shmag lowmag northtram vintage dongtram westtram sutram midtram wuhu light island newtram twtram twmedium'.split()
FEATURED='gzh cq2 whsky smt hkt cdt cq3 csm bjx dlold wu1 bs1 sjt szlh'.split()
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def routes(only=None):
    result={}
    for mname in SOURCES:
        if only and not Path(__file__).with_name(mname+'.py').is_file():continue
        mod=import_module(mname)
        for k,params in mod.MODELS.items():
            if only and k not in only:continue
            assert k not in result
            u=params.copy()
            pattern=u['consist']
            assert u['kind'] in CATEGORIES and u['bands'][-1][0]==3.09
            assert re.fullmatch('[HC][PM]*[DT]|[SR]',pattern),(k,pattern)
            u['number']=str(u['number'])
            u['line']=str(u['line'])
            u.setdefault('lengths',[u['head'] if c not in 'PM' else u['mid'] for c in pattern])
            u.setdefault('doorsList',[u.get('headDoors',u['doors']) if c not in 'PM' else u['doors'] for c in pattern])
            assert len(u['lengths'])==len(pattern)==len(u['doorsList'])
            assert u['doorsList'][0] and u['doorsList'][-1]
            assert u['sources'] and all(url.startswith('http') for url in u['sources'])
            if k in ('lr1','lr5'):u['mapCode']='610' if k=='lr1' else '751'
            if k in ('whsky','cdsky'):u['panorama']=True
            if k=='whsky':
                u['sources']=list(dict.fromkeys(list(u['sources'])+['https://www.wehdz.gov.cn/2022/ztzl_75799/gggzh/kgjj/']))
            if k=='cq3':
                u['sources']=list(dict.fromkeys(list(u['sources'])+['https://jtj.cq.gov.cn/sy_240/bmdt/202410/t20241021_13722428.html']))
            result[k]=(u,mod)
    if only: assert not set(only)-set(result),set(only)-set(result)
    def order(k):
        u=result[k][0]
        if k in EXTRA:return (len(FEATURED)+1,EXTRA.index(k))
        return (FEATURED.index(k) if k in FEATURED else len(FEATURED),u.get('demo',False),list(CATEGORIES).index(u['kind']),u['city'])
    return {k:result[k] for k in sorted(result,key=order)}

def name(u):
    return u['city']+' '+u['line']

def icon(pack):
    im=Image.new('RGB',(768,768),'#251e3e')
    d=ImageDraw.Draw(im)
    def pt(a):return tuple(t*3 for t in a)
    for x,col in [(0,'#ec8565'),(56,'#e7af58'),(112,'#66e4cb')]:
        d.polygon([pt(p) for p in [(x-32,256),(x+4,256),(x+104,120),(x+68,120)]],fill=col)
    d.line([pt(p) for p in [(52,54),(122,15),(181,48),(144,64)]],'#ffd092',12)
    d.line([pt(p) for p in [(66,14),(178,14)]],'#ffd092',15)
    d.rounded_rectangle(pt((40,47,219,217)),radius=112,fill='#271e3c')
    d.rounded_rectangle(pt((47,51,211,202)),radius=97,fill='#f7f5e8')
    d.rounded_rectangle(pt((54,59,204,187)),radius=83,fill='#d84d48')
    d.rounded_rectangle(pt((58,61,200,159)),radius=69,fill='#292240')
    d.polygon([pt(p) for p in [(70,87),(188,87),(178,143),(80,143)]],fill='#6b92ad')
    d.polygon([pt(p) for p in [(94,87),(132,87),(97,143),(80,143),(77,129)]],fill='#acc7cf')
    d.rounded_rectangle(pt((101,69,157,80)),radius=9,fill='#ffce80')
    for x in (70,158):d.rounded_rectangle(pt((x,162,x+29,172)),radius=12,fill='#fff5cd')
    im.resize((256,256),Image.Resampling.LANCZOS).save(pack/'pack.png')
    
def props(m,rev=False,train=False):
    out=[]
    for g in m.groups:
        if g.startswith(('ref_','pane_')):continue
        part=dict(names=[g],positionDefinitions=['back' if rev else 'main'])
        if g.startswith('hit_'):
            part.update(type='FLOOR' if g.startswith('hit_floor_') else 'DOORWAY')
        elif g in m.doors:
            x,z=m.doors[g]
            part['names'].append(g.replace('door_','ref_',1))
            part['names'].append(g.replace('door_','pane_',1))
            part.update(doorXMultiplier=x,doorZMultiplier=z,doorAnimationType='PLUG_FAST',renderStage='INTERIOR')
        elif g in ('cabforward','cabreverse','cabdepot'):
            forward=(g=='cabforward')!=rev
            part.update(renderStage='ALWAYS_ON_LIGHT',condition='AT_DEPOT' if g=='cabdepot' else
                        'ON_ROUTE_FORWARDS' if forward else 'ON_ROUTE_BACKWARDS')
        elif g=='entrylit':
            part.update(renderStage='ALWAYS_ON_LIGHT',condition='DOORS_OPENED')
        elif g in ('cabopen','cabclosed'):
            part.update(renderStage='ALWAYS_ON_LIGHT',condition='DOORS_OPENED' if g=='cabopen' else 'DOORS_CLOSED')
        elif g in ('headlight','taillight'):
            forward=(g=='headlight')!=rev
            part.update(renderStage='ALWAYS_ON_LIGHT',condition='ON_ROUTE_FORWARDS' if forward else 'ON_ROUTE_BACKWARDS')
            if g=='taillight':out.append(dict(part,condition='AT_DEPOT'))
        else:part['renderStage']={'body':'EXTERIOR','interior':'INTERIOR','glass':'INTERIOR_TRANSLUCENT','light':'LIGHT'}[g]
        out.append(part)
    config=dict(parts=out,modelYOffset=0)
    if train:
        config.update(gangwayWidth=1.246,gangwayHeight=2.12,gangwayYOffset=1,gangwayZOffset=.25)
        for layer in ['Inner','Outer']:
            for surface,texture in [('Side','lining'),('Top','ceiling'),('Bottom','tread')]:
                config['gangway'+layer+surface+'Resource']=NS+('bellows' if layer=='Outer' else texture)+'.png'
    return config

def resource(model,properties,atlas):
    return dict(modelResource=NS+model+'.obj',textureResource=NS+atlas+'.png',
                modelPropertiesResource=NS+properties+'.json',positionDefinitionsResource=NS+'poses.json',flipTextureV=True)

from detail import gangway

def build(root,only=None):
    pack=root/'pack'
    base=pack/FOLDER
    base.mkdir(parents=True,exist_ok=True)
    all_routes=routes(only)
    data={}
    cards=[]
    dump(base/'poses.json',dict(positionDefinitions=[dict(name='main',positions=[{}]),dict(name='back',positionsFlipped=[{}])]))
    led,files=display.write_displays(base,base.name)
    icon(pack)
    gangway.write(base)
    names=set(files+['poses.json','bellows.png','lining.png','ceiling.png','tread.png'])
    rails,railfiles=railstyles.write(base)
    names.update(railfiles)
    def model(m,stem):
        m.write(base/(stem+'.obj'))
        names.add(stem+'.obj')
    def config(m,key,rev=False,train=False):
        dump(base/(key+'.json'),props(m,rev,train))
        names.add(key+'.json')
    def save_atlas():
        print(tex,len(atlas.colors),'colours',len(atlas.tiles),'labels',atlas.y+atlas.row,'px')
        atlas.compact()
        atlas.image.save(base/(tex+'.png'),compress_level=6)
        names.add(tex+'.png')
        maps=root/'gallery'/'materials'
        maps.mkdir(parents=True,exist_ok=True)
        atlas.response.save(maps/(tex+'.png'),compress_level=4)
    sheet=0
    for i,(key,(u,mod)) in enumerate(all_routes.items()):
        # Keep the original 46 consists on their existing texture pages.
        if (i%7==0 and key not in EXTRA) or not i or (key in EXTRA and previous not in EXTRA):
            if i:save_atlas()
            atlas=Atlas(4096,4096)
            sheet+=1
            tex='fleet'+str(sheet)
            gears=set()
        previous=key
        label=name(u)
        print('Building',key,atlas.y+atlas.row,flush=True)
        pattern=u['consist']
        kind=u['kind']
        overhead=any(x in pattern for x in 'CPDR')
        track='tram' if kind=='heritage' else kind
        category='medium' if key in ('tpbr','tpyel') else kind
        linked = key!='tpbr'
        card={n:u[n] for n in ('city','line','model','number','start','via','dest','sources')}
        card.update(key=key,label=label,region=CATEGORIES[category],kind=category,train=CATEGORIES[category],
                    image=f'gallery/{key}.jpg',panto=overhead,track=railstyles.STYLES[track][0],trackKey=track,
                    color=u['accent'].upper(),headDoors=u['doorsList'][0],doors=max(u['doorsList']),
                    doorCounts=u['doorsList'],note=u.get('note',''),demo=u.get('demo',False) or key in ('teda','byd'),cars=[],formation=[])
        if key in EXTRA:card['area']='台湾'
        desk,x=mod.desk(key)
        z=u['lengths'][0]/2-u['nose']+desk
        card['cab']={'eye':[x,2.59,round(z-.68,5)],'desk':round(z,5),
                     'controls':metro.cockpit.controls(key,u,z,x)}
        cards.append(card)
        roles=[]
        for n,(role,L,nd) in enumerate(zip(pattern,u['lengths'],u['doorsList'])):
            st=u.get('seat','row' if kind in ('fast','maglev') else 'long')
            if kind=='fast':st='business' if n==len(pattern)//2 else 'row'
            roles.append((role,float(L),int(nd),st))
        built={}
        entries={}
        for ident in dict.fromkeys(roles):
            role,L,nd,st=ident
            cab=role not in 'PM'
            single=role in 'SR'
            rev=role in 'TD'
            pan=role in 'PCDR'
            rolekey={'H':'head','C':'head','P':'pan','M':'mid','T':'tail','D':'tail','S':'single','R':'single'}[role]
            basekey=key+'_'+rolekey
            suffix='_vip' if st=='business' else '_link' if nd==0 else ''
            stem=basekey+suffix
            if stem in data:stem+='_'+str(roles.index(ident)+1)
            assert stem not in data
            car=dict(u,L=L,nd=nd,role=role,cab=cab,single=single,pan=pan,style=st)
            signature=(cab,pan,st,L,nd)
            gearclass=metro.gearclass(key,car)
            gear='bogie_'+gearclass.lower()+'_'+tex
            if gear not in gears:
                bg=bogie(atlas,gearclass)
                model(bg,gear)
                config(bg,gear)
                gears.add(gear)
            gearmodel=resource(gear,gear,tex)
            if signature not in built:
                m=metro.make(atlas,key,car,mod)
                model(m,stem)
                built[signature]=(m,stem)
            m,modelname=built[signature]
            config(m,stem,rev,linked and not single)
            assert len(m.doors)==4*nd,(stem,nd,len(m.doors))
            assert max(abs(v[2]) for v in m.v)<=L/2+.006,(key,L,max(abs(v[2]) for v in m.v))
            p,q=metro.bogie_offsets(key,car)
            if rev:p,q=-q,-p
            numbers='/'.join(f'{n:02d}' for n,r in enumerate(roles,1) if r==ident)
            desc='单车' if single else '尾车' if rev else '头车' if cab else '带弓中间车' if pan else '中间车'
            if st=='business':desc='贵宾'+desc
            if nd==0:desc+='（无门）'
            carname=label+' '+numbers+' · '+desc
            info=u['model']+'，'+('每侧 '+str(nd)+' 对客门' if nd else '本节无门，请从相邻车厢上下车')
            if pan and not key.startswith('hkt'):info+='，带受电弓'
            if cab and not single:info+='，车头朝后' if rev else '，车头朝前'
            tag='cab_2' if rev else 'cab_1' if cab else 'trailer'
            v=dict(id='curban_'+stem,name=carname,description=info,color=u['accent'].upper(),
                transportMode='TRAIN',length=L,width=2,bogie1Position=p,bogie2Position=q,
                couplingPadding1=0,couplingPadding2=0,hasGangway1=linked and (not cab or rev),hasGangway2=linked and not (rev or single),
                hasBarrier1=False,hasBarrier2=False,
                tags=['family:'+label+' '+u['model'],'iso_3166:'+('HK' if u['city']=='香港' else 'CN'),'type:'+tag,'doors:'+str(nd),'kind:'+category],
                models=[resource(modelname,stem,tex),led],bogie1Models=[gearmodel],bogie2Models=[gearmodel])
            display.add_terminal(base,stem,m,rev,v,names)
            v['bveSoundBaseResource']='a_train' if kind in ('saddle','sky','fast','maglev') else 'eidan_9000'
            data[stem]=v
            e={field:v[field] for field in ('id','name','length','description')}
            entries[ident]=e
            card['cars'].append(e)
        card['formation']=[entries[r] for r in roles]
    save_atlas()
    routes_count=len(cards)
    n=len({c['city'] for c in cards})
    print('Cities',n,'routes',routes_count,'vehicles',len(data))
    dump(pack/'pack.mcmeta',dict(pack=dict(pack_format=46,description=f'城市轨道 精细版  ·  {n} 城市 / {routes_count} 款列车\nMinecraft 1.21.4   |   MTR 4')))
    dump(base.parent/'mtr_custom_resources.json',dict(vehicles=list(data.values()),rails=rails))
    (root/'gallery').mkdir(exist_ok=True)
    (root/'gallery'/'catalog.js').write_text('window.urbanCatalog = '+json.dumps(cards,ensure_ascii=False,indent=2)+';\n',encoding='utf8')
    files=['pack.mcmeta','pack.png','assets/mtr/mtr_custom_resources.json']+[(FOLDER/name).as_posix() for name in sorted(names)]
    zipname=root/ZIP
    with zipfile.ZipFile(zipname.with_suffix('.tmp'),'w') as z:
        for f in files:
            meta=zipfile.ZipInfo(f,date_time=(2026,1,1,0,0,0))
            meta.external_attr=0o100644<<16
            z.writestr(meta,(pack/f).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    zipname.with_suffix('.tmp').replace(zipname)
    print(zipname,zipname.stat().st_size,'bytes')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT)
    parser.add_argument('--only',nargs='+')
    args=parser.parse_args()
    if args.only and args.out.resolve()==ROOT:parser.error('Please choose a distinct --out folder when testing a selection.')
    build(args.out,args.only)
