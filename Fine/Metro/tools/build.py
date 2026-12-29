"""Build the separate, city-selectable MTR 4 China Metro pack."""
import argparse
import json
import re
import zipfile
from collections import defaultdict
from importlib import import_module
from pathlib import Path
from PIL import Image,ImageDraw
from mesh import Mesh,Atlas
from running import bogie
import metro
from detail import display

ROOT=Path(__file__).resolve().parents[1]
ZIP='ChinaMetro-Fine-MTR4-1.21.4.zip'
NS='mtr:cnmetro/'
FOLDER=Path('assets')/'mtr'/'cnmetro'
REGIONS={
 '华北':'北京 天津 石家庄 太原 呼和浩特',
 '华东':'上海 南京 苏州 杭州 宁波 绍兴 温州 无锡 常州 徐州 南通 金华 济南 青岛 合肥 福州 厦门 南昌',
 '华南':'广州 深圳 佛山 东莞 香港 南宁',
 '西南':'重庆 成都 昆明 贵阳',
 '华中':'武汉 长沙 郑州 洛阳',
 '东北':'哈尔滨 长春 沈阳 大连',
 '西北':'西安 兰州 乌鲁木齐',
 '台湾':'台北 高雄 桃园 台中'
}
REGION={c:r for r,items in REGIONS.items() for c in items.split()}
ORDER='北京 上海 广州 深圳 香港 成都 重庆 杭州 武汉 南京 西安 天津 苏州 郑州 长沙 沈阳 青岛'.split()
CITIES=ORDER+[c for c in REGION if c not in ORDER]
SOURCES='beijing jinghua shanghai pudong guangzhou shenzhen hongkong chengdu chongqing hangzhou wuhan jiangsu jinji shandong dongbei ice xibei zhongyuan fujian huazhong xinan lingnan zhejiang jiangbei grassland famous jinhua twclassic tyairport taichung'.split()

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
            u['line']=str(u['line'])
            u['number']=str(u['number'])
            if k=='nj1': u.update(pitch=4.325,doorwidth=1.42)
            if k in ('cc1','sx1','hz19'): u['doorwidth']=1.40
            if k=='wzs1': u['doorwidth']=1.30
            if k=='sh14': u.update(doorwidth=1.55,auto=True)
            if k=='cd3' and u['line']=='3': u['model']='DKZ67 盼达号'
            assert u['city'] in REGION and u['bands'][-1][0]==3.09
            assert re.fullmatch('[HC][PM]*[DT]',u['consist']),(k,u['consist'])
            assert callable(mod.front)
            result[k]=(u,mod)
    if only: assert set(result)==set(only),set(only)-set(result)
    def order(k):
        u=result[k][0]
        return (CITIES.index(u['city']),int(u['line']) if u['line'].isdigit() else 100,k)
    return {k:result[k] for k in sorted(result,key=order)}

def name(u):
    line=u['line']
    if u['city']=='桃园':return '桃园 机场线'+('直达车' if u['consist']=='HMMMT' else '普通车')
    return u['city']+' '+line+('号线' if line.isdigit() else '線' if u['city']=='香港' else '线')

def style(key,n):
    if key=='tyexp':
        if n==5:return 'luggage'
        if n==2:return 'accessible'
        return 'cross'
    if key=='sz11' and n>=7:return 'business'
    if key=='gz5' and n==3:return 'depot'
    if (key=='bj19' and n in (4,5)) or key in metro.EXPRESS:return 'cross'
    return 'metro'

def icon(pack):
    im=Image.new('RGB',(256,256),'#081f34')
    d=ImageDraw.Draw(im)
    d.line((0,86,256,86),fill='#00bfae',width=17)
    d.line((0,163,256,163),fill='#e53944',width=17)
    d.polygon([(57,184),(72,184),(32,256),(11,256)],'#c6dce3')
    d.polygon([(184,184),(199,184),(245,256),(224,256)],'#c6dce3')
    d.rounded_rectangle((39,18,217,213),radius=43,fill='#e1eeee')
    d.rounded_rectangle((47,26,209,184),radius=38,fill='#10a999')
    d.rounded_rectangle((54,34,202,159),radius=32,fill='#102837')
    d.rounded_rectangle((65,70,191,135),radius=12,fill='#386780')
    d.polygon([(99,70),(133,70),(88,135),(70,135),(65,126)],'#588ba4')
    d.rounded_rectangle((98,45,158,59),radius=5,fill='#ffc653')
    for x in (63,160):
        d.rounded_rectangle((x,152,x+33,166),radius=5,fill='#fff5cd')
    d.rounded_rectangle((103,195,153,214),radius=5,fill='#32485f')
    im.save(pack/'pack.png')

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

def build(root,only=None,offset=0):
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
        maps=root/'gallery/materials'
        maps.mkdir(parents=True,exist_ok=True)
        atlas.response.save(maps/(tex+'.png'),compress_level=4)
    for i,(key,(u,mod)) in enumerate(all_routes.items()):
        if i%6==0:
            if i:save_atlas()
            atlas=Atlas(4096,4096)
            tex='citymap'+str(i//6+1+offset)
            gears=set()
        label=name(u)
        pattern=u['consist']
        overhead=any(x in pattern for x in 'CPD')
        kind='linear' if key=='gz5' else 'third' if not overhead else 'intercity' if u['mid']>21 else 'emu'
        gear='bogie_'+kind+'_'+tex
        if gear not in gears:
            bg=bogie(atlas,kind)
            model(bg,gear)
            config(bg,gear)
            gears.add(gear)
        gearmodel=resource(gear,gear,tex)
        card={n:u[n] for n in ('city','line','model','train','number','doors','start','via','dest','sources')}
        card.update(key=key,label=label,region=REGION[u['city']],image=f'gallery/{key}.jpg',panto=overhead,
                    color=u['accent'].upper(),headDoors=u.get('headDoors',u['doors']),note=u.get('note',''),cars=[],formation=[])
        if key=='tyexp':card['tailDoors']=5
        if key=='bj19':card['note']+='　04、05 车采用横排座椅。'
        card.update(kind='metro',track='标准轨 · '+('接触网' if overhead else '第三轨'),cab=metro.workstation(key,u,mod))
        cards.append(card)
        roles=[(c,style(key,n)) for n,c in enumerate(pattern,1)]
        built={}
        entries={}
        for role,st in dict.fromkeys(roles):
            cab=role in 'HTCD'
            rev=role in 'TD'
            pan=role in 'PCD'
            rolekey={'H':'head','C':'head','P':'pan','M':'mid','T':'tail','D':'tail'}[role]
            stem=key+'_'+rolekey+('_vip' if st=='business' else '_fold' if st=='depot' else '_access' if st=='accessible' else '_row' if key=='bj19' and st=='cross' else '')
            assert stem not in data
            signature=(cab,pan,st)
            if signature not in built:
                m=metro.make(atlas,key,u,mod,role,st)
                model(m,stem)
                built[signature]=(m,stem)
            m,modelname=built[signature]
            config(m,stem,rev,True)
            L,a,b,dw,zs=metro.geometry(key,u,role)
            assert len(m.doors)==4*len(zs)
            assert max(abs(v[2]) for v in m.v)<=L/2+.006,key
            p,q=metro.bogie_offsets(key,u,cab)
            if rev:p,q=-q,-p
            numbers='/'.join(f'{n:02d}' for n,r in enumerate(roles,1) if r==(role,st))
            desc='尾车' if rev else '头车' if cab else '带弓中间车' if pan else '中间车'
            if st=='luggage':desc='行李尾车'
            elif st=='accessible':desc='无障碍'+desc
            if st=='business':desc='商务'+desc
            elif st=='depot':desc='降弓中间车'
            elif st=='cross' and key=='bj19':desc='横排座'+desc
            carname=label+' '+numbers+' · '+desc
            info=u['model']+'，每侧 '+str(len(zs))+' 对客门'
            if st=='luggage':info=info.replace('客门','行李装卸门')
            if pan:info+='，带受电弓'
            elif key=='gz5' and (cab or st=='depot'):info+='，库内用弓折叠'
            if cab:info+='，车头朝后' if rev else '，车头朝前'
            if st=='business':info+='，2+2 软座'
            family=label+' '+u['model']
            tag='cab_2' if rev else 'cab_1' if cab else 'trailer'
            v=dict(id='cmetro_'+stem,name=carname,description=info,color=u['accent'].upper(),
                transportMode='TRAIN',length=L,width=2,bogie1Position=p,bogie2Position=q,
                couplingPadding1=0,couplingPadding2=0,hasGangway1=not cab or rev,hasGangway2=not rev,
                hasBarrier1=False,hasBarrier2=False,
                tags=['family:'+family,'iso_3166:'+('HK' if key in metro.HK else 'CN'),'type:'+tag,'doors:'+str(len(zs))],
                models=[resource(modelname,stem,tex),led],bogie1Models=[gearmodel],bogie2Models=[gearmodel])
            display.add_terminal(base,stem,m,rev,v,names)
            v['bveSoundBaseResource']='a_train' if u['train'].startswith('A') or key in metro.HK else 'eidan_9000'
            data[stem]=v
            e={field:v[field] for field in ('id','name','length','description')}
            entries[(role,st)]=e
            card['cars'].append(e)
        card['formation']=[entries[r] for r in roles]
    save_atlas()
    routes_count=len(cards)
    n=len({c['city'] for c in cards})
    print('Cities',n,'routes',routes_count,'vehicles',len(data))
    dump(pack/'pack.mcmeta',dict(pack=dict(pack_format=46,description=f'中国地铁精细版  ·  {n} 城市 / {routes_count} 款编组\nMinecraft 1.21.4   |   MTR 4')))
    dump(base.parent/'mtr_custom_resources.json',dict(vehicles=list(data.values())))
    (root/'gallery').mkdir(exist_ok=True)
    (root/'gallery'/'catalog.js').write_text('window.metroCatalog = '+json.dumps(cards,ensure_ascii=False,indent=2)+';\n',encoding='utf8')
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
