"""Build the complete resource pack. Run python3 tools/build.py in the project."""
import json
import zipfile
from pathlib import Path
from PIL import Image,ImageDraw
from mesh import Mesh,Atlas
from detail import display,information
from coaches import coach
from running import bogie,panto,coupler
import hxd,cockpit,stations

ROOT=Path(__file__).resolve().parents[1]
PACK=ROOT/'pack'
MTR=PACK/'assets'/'mtr'
BASE='cnrail'
OUT=ROOT/'ChinaRail-Fine-MTR4-1.21.4.zip'

def dump(file,data):
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def icon():
    # Original vector badge for the Minecraft resource-pack picker.
    im=Image.new('RGB',(256,256),'#132238')
    d=ImageDraw.Draw(im)
    d.ellipse((102,20,232,150),'#ea3a41')
    d.polygon([(0,70),(54,70),(93,79),(134,99),(203,124),(219,138),(224,150),(222,160),(0,160)],'#edf1f4')
    d.polygon([(0,83),(47,83),(83,89),(119,104),(98,105),(80,100),(0,100)],'#163043')
    d.polygon([(0,100),(80,100),(113,111),(185,129),(158,129),(0,112)],'#e12f43')
    d.polygon([(0,138),(218,151),(212,160),(0,160)],'#9daebd')
    d.polygon([(144,114),(177,121),(202,131),(196,134),(170,128)],'#132238')
    d.rectangle((0,172,255,235),'#256146')
    d.rectangle((0,178,255,182),'#ffcd51')
    d.rectangle((0,220,255,229),'#ffcd51')
    for x in range(-6,256,41):
        d.rounded_rectangle((x,189,x+28,213),3,fill='#172b3d',outline='#e0eadb',width=2)
    im.save(PACK/'pack.png')

def resource(stem,props,tex):
    return dict(modelResource=f'mtr:{BASE}/{stem}.obj',textureResource=f'mtr:{BASE}/{tex}.png',
                modelPropertiesResource=f'mtr:{BASE}/{props}.json',
                positionDefinitionsResource=f'mtr:{BASE}/locations.json',flipTextureV=True)

def properties(mesh,reverse=False,gangway=False):
    parts=[]
    for n in mesh.groups:
        if n.startswith(('ref_','pane_')):
            continue
        part=dict(names=[n],positionDefinitions=['back' if reverse else 'main'])
        if n.startswith('hit_'):
            part.update(type='DOORWAY' if n.startswith('hit_door_') else 'FLOOR')
        elif n in mesh.doors:
            part['names'].append(n.replace('door_', 'ref_', 1))
            pane=n.replace('door_', 'pane_', 1)
            assert pane in mesh.groups,(n,pane)
            part['names'].append(pane)
            x,z=mesh.doors[n]
            part.update(renderStage='INTERIOR',doorXMultiplier=x,doorZMultiplier=z,doorAnimationType='PLUG_FAST')
        elif n in ('cabforward','cabreverse','cabdepot'):
            forward=(n=='cabforward')!=reverse
            part.update(renderStage='ALWAYS_ON_LIGHT',condition='AT_DEPOT' if n=='cabdepot' else
                        'ON_ROUTE_FORWARDS' if forward else 'ON_ROUTE_BACKWARDS')
        elif n=='entrylit':
            part.update(renderStage='ALWAYS_ON_LIGHT',condition='DOORS_OPENED')
        elif n in ('cabopen','cabclosed'):
            part.update(renderStage='ALWAYS_ON_LIGHT',condition='DOORS_OPENED' if n=='cabopen' else 'DOORS_CLOSED')
        elif n in ('headlight','taillight'):
            forward=(n=='headlight') != reverse
            part.update(renderStage='ALWAYS_ON_LIGHT',condition='ON_ROUTE_FORWARDS' if forward else 'ON_ROUTE_BACKWARDS')
            if n=='taillight': parts.append(dict(part,condition='AT_DEPOT'))
        else:
            part['renderStage']={'body':'EXTERIOR','glass':'INTERIOR_TRANSLUCENT','light':'LIGHT','interior':'INTERIOR'}[n]
        parts.append(part)
    data=dict(parts=parts,modelYOffset=0)
    if gangway:
        data.update(gangwayWidth=1.246,gangwayHeight=2.12,gangwayYOffset=1,gangwayZOffset=.25)
        for kind in ['Inner','Outer']:
            for side,file in [('Side','side'),('Top','roof'),('Bottom','floor')]:
                data['gangway'+kind+side+'Resource']='mtr:cnrail/'+('exterior' if kind=='Outer' else file)+'.png'
    return data

from detail import gangway

import emu, classic, slow, df4, df11, shaoshan, zhuzhou, freightpower, wagons
from importlib import import_module

# Each entry also defines an example rake for the offline guide.
COACHES={
 '25g':('25G 绿皮客车','金腰线 · 空调客车','20513b','hxd3d','yz25g_front yz25g rz25g ca25g yw25g rw25g xl25g yz25g_tail'),
 '25k':('25K 快速客车','经典蓝白 · 红色细带','1657a2','ss8','yz25k_front yz25k rz25k ca25k yw25k rw25k xl25k yz25k_tail'),
 '25t':('25T 特快客车','黛青车窗带 · 白色车身','304962','df11g','yz25t_front yz25t rz25t ca25t yw25t rw25t xl25t yz25t_tail'),
 '25b':('25B 绿皮慢车','非空调 · 吊扇与开水炉','376349','df4d','25b_front 25b_mid 25b_mid 25b_yw 25b_tail'),
 'qz25t':('青藏 25T 高原型','密封车窗 · 供氧设备','25715b','hxd1d','qz25t_front qz25t_mid qz25t_mid qz25t_rw qz25t_tail')
}
LOCO={
 'hxd3d':('和谐 HXD3D','红色干线客运电力机车','c12936','25g'),
 'hxd1d':('和谐 HXD1D','红色客运电力机车','c8212d','25t'),
 'hxd3c':('和谐 HXD3C','蓝灰客货两用电力机车','41577b','25g'),
 'hxd1':('和谐 HXD1','双节重载电力机车','1b5d9a','c70'),
 'hxd2':('和谐 HXD2','双节重载电力机车','234f80','nx70'),
 'hxd1c':('和谐 HXD1C','蓝白六轴货运电力机车','195397','x70'),
 'hxd3':('和谐 HXD3','蓝白干线货运电力机车','245397','p70'),
 'ss4g':('韶山 SS4G','韶山 4 改 · 双节货运电力机车','2667a9','c70'),
 'ss8':('韶山 SS8','蓝白客运电力机车','315791','25k'),
 'ss9g':('韶山 SS9G','红白客运电力机车','aa2929','25t'),
 'df4b':('东风 DF4B','西瓜绿 · 货运内燃机车','1f6348','p70'),
 'df4d':('东风 DF4D','奶油红 · 提速客运内燃机车','d2492a','25b'),
 'df8b':('东风 DF8B','蓝白干线货运内燃机车','245797','gq70'),
 'df11':('东风 DF11','蓝色准高速客运内燃机车','264881','25k'),
 'df11g':('东风 DF11G','双节客运内燃机车','2455a5','25t'),
}
FREIGHT={
 'c70':('C70 通用敞车','煤炭 · 空车','34383c','hxd1','c70 c70 c70 c70_empty c70_empty c70 c70 c70'),
 'p70':('P70 通用棚车','棕红车体 · 侧滑货门','8b4131','df4b','p70 p70 p70 p70 p70 p70'),
 'nx70':('NX70 共用平车','双 20 英尺箱 · 空车','227163','hxd2','nx70 nx70 nx70_empty nx70 nx70 nx70_empty nx70'),
 'x70':('X70 集装箱专用平车','中欧班列 · 40 英尺箱','184c86','hxd3c','x70 x70 x70 x70 x70 x70 x70 x70'),
 'gq70':('GQ70 轻油罐车','圆筒罐体 · 爬梯与走台','c92b21','df4b','gq70 gq70 gq70 gq70 gq70 gq70 gq70 gq70')
}
DOUBLES=('hxd1','hxd2','df11g','ss4g')
SPLIT_PANTO=('hxd2','ss4g')
def engine(key):
    return [key,key+'_b'] if key in DOUBLES else [key]

def build(chunk=None):
    (MTR/BASE).mkdir(parents=True,exist_ok=True)
    atlas=None
    tex=None
    stations_by_key={}
    maps=ROOT/'gallery/materials'
    maps.mkdir(parents=True,exist_ok=True)
    icon()
    dump(MTR/BASE/'locations.json',dict(positionDefinitions=[
        dict(name='main',positions=[{}]),dict(name='back',positionsFlipped=[{}])]))
    vehicles={}
    cards={}
    entries={}
    led,files=display.write_displays(MTR/BASE,BASE)
    paths=set(files)
    def save():
        if atlas is not None:
            print(tex,len(atlas.colors),'colors',len(atlas.tiles),'tiles',atlas.y+atlas.row,'px')
            atlas.compact()
            atlas.image.save(MTR/BASE/(tex+'.png'),compress_level=5)
            atlas.response.save(maps/(tex+'.png'),compress_level=4)
            paths.add(tex+'.png')
    gears=set()
    def make_gear(kind):
        stem='bogie_'+kind+'_'+tex
        if stem not in gears:
            m=bogie(atlas,kind)
            m.write(MTR/BASE/(stem+'.obj'))
            dump(MTR/BASE/(stem+'.json'),properties(m))
            paths.update([stem+'.obj',stem+'.json'])
            gears.add(stem)
        return stem
    def card(k,name,category,subtitle,color,formation,note):
        assert k not in cards
        cards[k]=dict(key=k,name=name,category=category,subtitle=subtitle,color=color.upper(),
                       image=f'gallery/{k}.jpg',cars=[],formation=formation,note=note)
    def add(family,key,name,desc,m,length,pos,gear,gang1=False,gang2=False,rev=False,
            cab='trailer',kind='passenger',sound='a_train',stem=None):
        assert key not in vehicles
        stem=stem or key
        live=(m.profile.get('series')=='express' and kind=='passenger'
              and m.profile.get('role') not in ('S','U','V') and family!='crh2eng')
        if stem==key:
            m.profile['endpos']=length/2
            if live:information.display(m)
            m.write(MTR/BASE/(key+'.obj'))
            paths.add(key+'.obj')
        dump(MTR/BASE/(key+'.json'),properties(m,rev,gang1 or gang2))
        paths.add(key+'.json')
        parent=cards[family]
        gear=make_gear(gear)
        tags=['family:'+parent['name'],'iso_3166:CN','doors:'+str(len(m.doors)//2),'type:'+cab,'kind:'+kind]
        v=dict(id='cn_'+key,name=name,description=desc,color=parent['color'],transportMode='TRAIN',
               length=length,width=2,bogie1Position=round(pos[0],5),bogie2Position=round(pos[1],5),
               couplingPadding1=0,couplingPadding2=0,hasGangway1=gang1,hasGangway2=gang2,
               hasBarrier1=False,hasBarrier2=False,tags=tags,models=[resource(stem,key,tex)],
               bogie1Models=[resource(gear,gear,tex)],bogie2Models=[resource(gear,gear,tex)])
        if live:v['models'].append(led)
        display.add_terminal(MTR/BASE,key,m,rev,v,paths)
        if sound: v['bveSoundBaseResource']=sound
        if kind!='passenger': v['capacity']=2 if kind=='locomotive' else 0
        vehicles[key]=v
        entries[key]={k:v[k] for k in ('id','name','length','description')}
        parent['cars'].append(entries[key])
    for num,(key,u) in enumerate(emu.UNITS.items()):
        if chunk is not None and chunk!=num//5: continue
        if num%5==0:
            save()
            tex='speed'+str(num//5+1)
            atlas=Atlas(4096,4096)
        print('Generating',key,atlas.y,flush=True)
        family='和谐号' if key.startswith('crh') else '复兴号'
        order=[key+'_'+emu.ROLES[r][0] for r in u.pattern]
        label=u.number if key in ('crh2e','crh2eng') else u.label
        note='按顺序添加，重复的中间车需逐节选择。尾车已反向。弓位为固定展示状态。'
        if key in emu.LONG:
            note='长编组贯通至车尾。01 车为 17 席商务座，09 车为餐吧车。03、06、11、14 车带弓，升降状态固定。'
        if key=='cr200j':
            note='采用一动八拖。动力车之后接机后二等座，另一端接带驾驶室的控制车。'
        if key in ('crh2e','crh2eng'):
            note=('16 辆纵向动卧。头尾各 40 铺，中间卧车各 60 铺。09 车为餐卧合造车，设 20 铺和餐吧。' if key=='crh2eng'
                  else '16 辆动卧。两端为座车，中间卧车设四人包间和侧走廊，08 车为餐吧车。')
        card(key,family+' '+label,family,u.style,u.paint,order,note)
        for r in dict.fromkeys(u.pattern):
            atlas.profile=dict(key=key,role=r,number=u.number,accent=u.paint,style=u.style,
                               premium=emu.first_class(key,r),series='express')
            m=Mesh(atlas)
            length=emu.build(m,key,r)
            power=r=='L'
            if r in 'LHT':
                cab=stations.unit(m,key,u,length,power)
                if r in 'HL':stations_by_key[order[0]]=cab
            numbers=[f'{i+(key!="cr200j"):02d}' for i,c in enumerate(u.pattern) if c==r]
            slot='/'.join(numbers) if len(numbers)<4 else '通用'
            role=emu.ROLES[r][1]
            if r=='T' and key=='cr200j': role='控制车'
            if key=='crh2eng' and r=='C': role='餐卧合造车'
            if r=='H' and key in emu.LONG: role='商务座头车'
            name=label+(' ' +slot if not power else '')+' · '+role
            desc=' / '.join(numbers)+' 车' if not power else '编组第一节，司机室向前'
            if r in 'HT': desc+=('，一等座' if emu.first_class(key,r) else '，二等座')+('，驾驶室向前' if r=='H' else '，驾驶室向后')
            elif not power: desc+='，'+(u.style if r in 'SUV' else role)
            if key=='crh2eng' and r in 'HT': desc=desc.replace('二等座','纵向动卧 40 铺')
            if r=='H' and key in emu.LONG: desc='01 车，17 席商务座，驾驶室向前'
            positions=(-4.5,4.5) if power else emu.positions(key,r)
            g='bo_bo' if power else ('intercity' if key=='crh6a' else 'coach' if key=='cr200j' else 'emu')
            add(key,order[u.pattern.index(r)],name,desc,m,length,positions,g,r not in 'LHA',r not in 'LT',r=='T',
                'cab_1' if r in 'HL' else 'cab_2' if r=='T' else 'trailer',
                'locomotive' if power else 'passenger','iet_electric')
    if chunk is None or chunk==5:
        save()
        tex='mainline'
        # Temporary room for long, narrow coach floors. The publishing
        # layout packs both maps at full resolution into at most 4096².
        atlas=Atlas(4096,6144)
    import crew
    for key,(name,sub,col,rake) in (LOCO if chunk in (None,5) else {}).items():
        print('Generating',key,atlas.y,flush=True)
        tail=(COACHES|FREIGHT)[rake][4].split()
        double=key in DOUBLES
        note=('A、B 两节依次添加，驾驶室分别朝外。' if double else '机车独立添加，驾驶室侧门可在站台开合。')+'示例牵引'+(COACHES|FREIGHT)[rake][0]+'。'
        card(key,name,'机车',sub,col,engine(key)+tail,note)
        gear='bo_bo' if key in ('ss8','hxd1','hxd2','ss4g') else 'co_co'
        for i,part in enumerate(engine(key)):
            if i==0 or key in SPLIT_PANTO:
                atlas.profile=dict(key=key,role=part,number=key.upper(),accent=col,series='loco')
                m=Mesh(atlas)
                if key=='hxd3d':
                    length,bg=23,6.3
                    hxd.build(m)
                    mod=hxd
                    for s in (-1,1):
                        panto(m,s*6.6,4.04,s,s<0)
                        coupler(m,length,s)

                else:
                    mod=next((t for t in (df4,df11,shaoshan,zhuzhou,freightpower) if key in t.MODELS),None) or import_module(key)
                    length,bg=mod.MODELS[key]
                    if key in SPLIT_PANTO: mod.build(m,key,raised=bool(i))
                    else: mod.build(m,key)
                z,x,door,paint=mod.desk(key)
                crew.mount(m,key,z,x,door,paint,double)
                stations_by_key[part]=stations.loco(m,key,z,x,col,double)
            add(key,part,name+([' · A 节',' · B 节'][i] if double else ''),sub+(['，驾驶室向前','，驾驶室向后'][i] if double else '，双端司机室'),
                m,length,(-bg,bg),gear,rev=bool(i),cab=['cab_1','cab_2'][i] if double else 'cab_3',
                kind='locomotive',sound='iet_diesel' if key.startswith('df') else 'a_train',stem=part if key in SPLIT_PANTO else key)
    for key,(name,sub,col,loco,parts) in (COACHES if chunk in (None,5) else {}).items():
        card(key,name,'普速客车',sub,col,engine(loco)+parts.split(),
             '机后车与尾车各有一端封闭。两端贯通的中间车可以增减。示例用于展示各车种，可按线路调整。')
        for part in dict.fromkeys(parts.split()):
            atlas.profile=dict(key=key,role=part,number=key.upper(),accent=col,series='coach')
            if part.startswith('yz25g'):
                m,length=coach(atlas,part)
                bg,g1,g2=9,not part.endswith('_front'),not part.endswith('_tail')
                title='25G 绿皮硬座 · '+('机后车' if not g1 else '尾车' if not g2 else '中间车')
            else:
                mod=slow if part in slow.MODELS else classic
                m=Mesh(atlas)
                length,bg,g1,g2,title=mod.MODELS[part]
                mod.build(m,part)
            desc='机车后的第一辆，前端封闭' if not g1 else '全列最后一辆，后端封闭' if not g2 else '两端贯通，可重复使用'
            add(key,part,title,desc,m,length,(-bg,bg),'coach',g1,g2)
    for key,(name,sub,col,loco,parts) in (FREIGHT if chunk in (None,5) else {}).items():
        card(key,name,'货车',sub,col,engine(loco)+parts.split(),'固定货物外观，车厢没有客门。可增减车数或混编其他货车。')
        for part in dict.fromkeys(parts.split()):
            atlas.profile=dict(key=key,role=part,number=key.upper(),accent=col,series='freight')
            length,bg=wagons.MODELS[part]
            m=Mesh(atlas)
            wagons.build(m,part)
            load='空车' if part.endswith('empty') else {'c70':'装煤','nx70':'双箱','x70':'中欧班列'}.get(key)
            add(key,part,name+(' · '+load if load else ''),'货运展示车辆，无客门',m,length,(-bg,bg),'wagon',kind='freight',sound=None)
    # Keep all original atlases and model indices unchanged. Two new sheets
    # have space both for the cab graphics and for the All pack's credit plates.
    if chunk in (None,6):
        import twrail
        for i,(key,u) in enumerate(twrail.stock().items()):
            if i in (0,4):
                save()
                tex='speed6' if i==0 else 'speed7'
                atlas=Atlas(4096,4096)
            print('Generating',key,atlas.y,flush=True)
            order=[key+'_'+emu.ROLES[r][0] for r in u.pattern]
            card(key,twrail.title(key,u),twrail.family(key),u.style,u.paint,order,twrail.note(key,u))
            for r in dict.fromkeys(u.pattern):
                atlas.profile=dict(key=key,role=r,number=u.number,accent=u.paint,style=twrail.family(key),
                                   premium=r=='I',series='express')
                m=Mesh(atlas)
                length=twrail.build(m,key,u,r)
                if r in 'HT':
                    cab=stations.unit(m,key,u,length,False)
                    if r=='H':stations_by_key[order[0]]=cab
                numbers=[f'{i+1:02}' for i,c in enumerate(u.pattern) if c==r]
                slot='/'.join(numbers) if len(numbers)<4 else '通用'
                name=u.label+' '+slot+' · '+twrail.role(key,r)
                desc=twrail.title(key,u)+'  /  '+', '.join(numbers)+' 车'
                pos=twrail.positions(key,u,r)
                add(key,order[u.pattern.index(r)],name,desc,m,length,pos,'intercity' if key in twrail.LOCAL else 'emu',r!='H',r!='T',r=='T',
                    'cab_1' if r=='H' else 'cab_2' if r=='T' else 'trailer','passenger','iet_electric')
    for c in cards.values():
        order=c['formation']
        c['cab']=stations_by_key[order[0]]
        c.update(kind='emu' if c['category'] in ('复兴号','和谐号') else 'loco',label=c['name'],
                 model=c['subtitle'],train=c['category'],track='标准轨 · 国铁',city='中国铁路')
        if c['category'] in ('台湾高铁','台铁'):
            c.update(kind='emu',track='MTR 铁路 · '+('标准轨' if c['key']=='tw700t' else '台铁窄轨原型'),city='台湾',region='台湾',
                     stations=twrail.STOPS[c['key']].split(),line=twrail.LINES[c['key']])
        assert set(i['id'][3:] for i in c['cars'])<=set(order)
        assert not vehicles[order[0]]['hasGangway1'] and not vehicles[order[-1]]['hasGangway2']
        for a,b in zip(order,order[1:]):
            assert vehicles[a]['hasGangway2']==vehicles[b]['hasGangway1'],(a,b)
        c['formation']=[entries[k] for k in order]
    save()
    n=len(cards)
    print(n,'types',len(vehicles),'entries',len(atlas.colors),'colors',len(atlas.tiles),'tiles',atlas.y+atlas.row,'px')
    dump(PACK/'pack.mcmeta',dict(pack=dict(pack_format=46,description=f'中国铁路精细版  ·  {n} 款列车  /  高铁、台铁、客货列车\nMinecraft 1.21.4   |   MTR 4')))
    dump(MTR/'mtr_custom_resources.json',dict(vehicles=list(vehicles.values())))
    gangway.write(MTR/BASE,rail=True)
    gallery=ROOT/'gallery'
    gallery.mkdir(exist_ok=True)
    (gallery/'catalog.js').write_text('window.railCatalog = '+json.dumps(list(cards.values()),ensure_ascii=False,indent=2)+';\n',encoding='utf8')
    files=['pack.mcmeta','pack.png','assets/mtr/mtr_custom_resources.json']
    paths.update(['locations.json','side.png','roof.png','floor.png','exterior.png'])
    files+=['assets/mtr/'+BASE+'/'+f for f in sorted(paths)]
    with zipfile.ZipFile(OUT.with_suffix('.tmp'),'w') as z:
        for name in files:
            meta=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0))
            meta.external_attr=0o100644<<16
            z.writestr(meta,(PACK/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    OUT.with_suffix('.tmp').replace(OUT)
    print(OUT,OUT.stat().st_size,'bytes')
if __name__=='__main__': build()
