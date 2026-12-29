"""Make the selection poster, formation guide and release cross-checks from the catalogue."""
from collections import Counter
from itertools import groupby
from base64 import b64decode
from io import BytesIO
from math import ceil, isfinite
from pathlib import Path
import os
import json
import zipfile
from PIL import Image, ImageChops, ImageDraw, ImageFont
from select_pack import ROOT, SOURCE, INDEX, catalog

COVER = 'khlrt dhlrt tpbr tpyel cq2 whsky gzh hkt smt csm bjx dlold'.split()
INSIDE = 'gzh cq3 smt hkt whsky csm dlold cdt'.split()
DOORS = 'gzh cq3 smt'.split()
CATEGORIES = '现代有轨电车 经典有轨电车 跨座式单轨 悬挂式单轨 中低速磁浮 高速磁浮 中运量捷运'.split()

def font(n):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)

def poster(cards):
    lookup={c['key']:c for c in cards}
    margin,gap,top,w,h,caption=38,28,164,1100,489,96
    width=margin*2+gap+2*w
    rows=len(COVER)//2
    deep,ink,muted,pale='#292141','#2f2448','#615875','#ffcb9e'
    im=Image.new('RGB',(width,top+rows*(h+caption)+(rows-1)*gap+margin),'#f6f5f8')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,width,128),deep)
    d.text((margin,60),'城市轨道',font=font(54),anchor='lm',fill='white')
    d.text((289,60),'/  精细版车型选览',font=font(49),anchor='lm',fill=pale)
    desc=f"{len(set(c['city'] for c in cards))} 座城市   ·   {len(cards)} 款列车   ·   MTR 4"
    d.text((width-margin,62),desc,font=font(33),anchor='rm',fill='#e3ddef')
    for path,color,nodes in [
        ([(730,78),(1040,78),(1074,44),(1554,44)],'#f1a36e',[(814,78),(970,78),(1174,44),(1366,44),(1528,44)]),
        ([(909,-8),(974,57),(1157,57),(1199,99),(1422,99)],'#9e8fc4',[(946,29),(1088,57),(1301,99)])]:
        d.line(path,width=6,fill=color,joint='curve')
        for x,y in nodes:
            d.ellipse((x-10,y-10,x+10,y+10),fill=deep,outline=color,width=5)
    for i,k in enumerate(COVER):
        c=lookup[k]
        x=margin+i%2*(w+gap)
        y=top+i//2*(h+caption+gap)
        with Image.open(ROOT/c['image']) as photo:
            im.paste(photo.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        d.rectangle((x,y+h,x+w-1,y+h+caption-1),'white')
        mid=y+h+caption//2
        d.rounded_rectangle((x+22,mid-23,x+33,mid+23),radius=4,fill='#'+c['color'])
        d.text((x+54,mid-3),c['label'],font=font(39),fill=ink,anchor='lm')
        label=c['model'].replace('Transrapid SMT · TR08','Transrapid SMT').replace('叮叮車 · 第五代 120 號','叮叮車 · 120 號')
        d.text((x+w-24,mid-3),label,font=font(35),fill=muted,anchor='rm')
    im.save(ROOT/'preview.png',optimize=True)

def role(car):
    return car['name'].split(' · ')[-1]

def line(c):
    seq=c['formation']
    length=round(sum(car['length'] for car in seq),3)
    doors='·'.join(map(str,c['doorCounts']))
    parts=[]
    for car,items in groupby(seq):
        name=role(car)
        if sum(role(v)==name for v in c['cars'])>1:
            name+=' '+car['name'].removeprefix(c['label']+' ').split(' · ')[0]
        count=len(list(items))
        parts.append(name+(' × '+str(count) if count>1 else ''))
    return [f"[{c['label']}]({c['image']})",c['model']+('（试验）' if c['key'] in ('red','cdsky') else '（历史）' if c['demo'] else ''),str(len(seq)),doors,
            ' → '.join(parts),f'{length:g}',str(ceil(round(length+3,3)/5)*5),'`'+c['key']+'`']

def guide(cards):
    lines=['# 城市轨道精细版 · 编组表','',
        '[车型图鉴](城市轨道图鉴.html)　[三维看车](三维看车.html)　[安装与驾驶](README.md)　[驾驶室](cab.png)　[客室图](interior.png)　[走行部与轨道](gear.png)','',
        '精细版沿用原版城轨车辆与轨道的 ID。请在精细版、原版城轨包和城轨自选包之间任选一个启用。','',
        '按表中顺序从头到尾添加车辆。单车只添加一次。中间车有多个版本时请按车位编号和名称选取。乘号表示连续添加相同车辆，尾车已经朝后。','',
        '节数为游戏内独立添加的车体数。客门数字按前后顺序表示每节车体单侧门组数，0 表示通过相邻车辆上下车。长度单位为格，建议停车轨道按全列长度加 3 格后向上取到 5 的倍数，弯道另留净空。点击线路可查看模型图，代号可用于自选打包。','']
    for region in CATEGORIES:
        rail=next(t['track'] for t in cards if t['train']==region)
        lines+=['## '+region,'','配套轨道样式为「'+rail+'」。','','| 线路 | 车型 | 节数 | 客门 | 从头到尾 | 全长 | 建议轨长 | 代号 |',
                '|---|---|---|---:|---|---:|---:|---|']
        for c in cards:
            if c['region']==region:
                lines+=['| '+' | '.join(line(c))+' |']
        lines.append('')
    lines+=['## 车辆 ID 与原型资料','',
        '条目名称含所在车位，例如 02/05 表示第 2 节和第 5 节使用同一个条目。下列 ID 与资源包逐项对应。可在浏览器中选择「进驾驶室」离线练习，游戏内用 MTR 司机钥匙操作。原型链接需联网打开。','']
    for c in cards:
        lines+=['### '+c['label']+' · '+c['model'],'']
        lines+=[c['note'],'','配套轨道为「'+c['track']+'」。　[旋转看车](三维看车.html#'+c['key']+')　[进驾驶室](三维看车.html?cab=1#'+c['key']+')','','　'.join('[资料 '+str(i)+']('+url.replace(' ','%20').replace('(','%28').replace(')','%29')+')'
                       for i,url in enumerate(dict.fromkeys(c['sources']),1)),'']
        for v in c['cars']:
            lines.append('- '+v['name'].removeprefix(c['label']+' ')+'　`'+v['id']+'`　'+str(v['length'])+' 格')
        lines.append('')
    (ROOT/'编组表.md').write_text('\n'.join(lines),encoding='utf8')

def asset(resource):
    return ROOT/'pack'/'assets'/resource.replace(':','/')

def check_materials(texture):
    """Compare the shared web textures with the actual pack and surface maps."""
    stem=texture.stem
    js=(ROOT/'gallery'/'3d'/(stem+'.js')).read_text('ascii')
    assert js.startswith('window.loadFinish(') and js.endswith(');\n')
    key,maps=json.loads('['+js.split('(',1)[1][:-3]+']')
    assert key==stem and set(maps)=={'albedo','response'}
    with Image.open(texture.with_name('rail_atlas.png')) as rail:
        for channel,path in [('albedo',texture),('response',ROOT/'gallery'/'materials'/texture.name)]:
            prefix,data=maps[channel].split(',',1)
            assert prefix=='data:image/png;base64'
            if channel=='albedo' and os.getenv('MTR_PREVIEW_PACK'):
                with zipfile.ZipFile(os.environ['MTR_PREVIEW_PACK']) as signed:
                    path=BytesIO(signed.read(texture.relative_to(ROOT/'pack').as_posix()))
            with Image.open(path) as src, Image.open(BytesIO(b64decode(data,validate=True))) as web:
                assert src.mode==web.mode==('RGBA' if channel=='albedo' else 'RGB')
                assert (max(src.width,rail.width),src.height+rail.height)==web.size
                diff=ImageChops.difference(src,web.crop((0,0,*src.size)))
                assert not any(high for low,high in diff.getextrema()),path
                if channel=='response':
                    nx,ny,blue=src.getextrema()
                    assert all(lo<128<hi for lo,hi in (nx,ny))
                    assert blue[0]<100 and blue[1]>=153
                else:
                    assert src.getextrema()[3][0]<255
                    crop=web.crop((0,src.height,rail.width,web.height))
                    assert not any(hi for lo,hi in ImageChops.difference(rail.convert('RGBA'),crop).getextrema())

def check_vehicle(car):
    """Check that door windows move with their leaves and both cab lamp states exist."""
    model=car['models'][0]
    parts=json.loads(asset(model['modelPropertiesResource']).read_text('utf8'))['parts']
    groups={p['names'][0]:p for p in parts}
    raw=asset(model['modelResource']).read_bytes()
    cab='type:trailer' not in car['tags']
    for name,state in [('cabopen','DOORS_OPENED'),('cabclosed','DOORS_CLOSED')]:
        assert (name in groups)==cab
        if cab:
            assert groups[name]['renderStage']=='ALWAYS_ON_LIGHT' and groups[name]['condition']==state
            assert ('\ng '+name+'\n').encode() in raw
    if cab:assert groups['hit_floor_cab']['type']=='FLOOR'
    doors=[name for name in groups if name.startswith('door_')]
    assert 'doors:'+str(len(doors)//4) in car['tags'] and len(doors)%4==0
    assert raw.count(b'\ng pane_')==len(doors)
    for key in doors:
        part=groups[key]
        pane=key.replace('door_','pane_',1)
        assert set(part['names'])=={key,key.replace('door_','ref_',1),pane}
        assert part['doorAnimationType']=='PLUG_FAST' and part['doorXMultiplier'] and part['doorZMultiplier']
        assert ('\ng '+pane+'\nusemtl default.png#interior_translucent\n').encode() in raw
    return len(doors)

def check_cab(card,scene):
    eye=card['cab']['eye']
    controls=card['cab']['controls']
    assert {'door','drive','brake'}<=set(controls)
    for point in [eye,*controls.values()]:
        assert len(point)==3 and all(map(isfinite,point))
        assert abs(point[0])<1.42 and 1<point[1]<3.16 and abs(point[2])<card['formation'][0]['length']/2
    assert all(pos[2]>eye[2] for pos in controls.values())
    front=scene['items'][scene['instances'][0]['mesh']]['parts']
    assert {'light','door','pane','glass'}<={p['stage'] for p in front}
    conditions={p.get('condition') for p in front if p['stage']=='light'}
    assert {1,2,4,8,16}<=conditions,(card['key'],conditions)
    assert len(scene['signs'])==4 and scene['clearance']==.05/16
    for item in scene['items']:
        def motions(stage):
            return Counter((p['dx'],p['dz']) for p in item['parts'] if p['stage']==stage)
        assert motions('door')==motions('pane'),card['key']

def audit(cards):
    with zipfile.ZipFile(SOURCE) as z:
        paths=z.namelist()
        assert len(set(paths))==len(paths)
        # The release contains only this build's whitelist. An earlier local
        # model may have produced unused files beside the current loose files.
        assert all((ROOT/'pack'/p).is_file() for p in paths)
        for path in paths:
            assert z.read(path)==(ROOT/'pack'/path).read_bytes(),path
        config=json.loads(z.read(INDEX))
        meta=json.loads(z.read('pack.mcmeta'))['pack']
        assert meta['pack_format']==46 and '精细版' in meta['description']
    cars={v['id']:v for v in config['vehicles']}
    assert len(cars)==len(config['vehicles']) and all(v.startswith('curban_') for v in cars)
    assert Counter(v['id'] for c in cards for v in c['cars'])==Counter(cars.keys())
    rails={r['id']:r['name'] for r in config['rails']}
    assert len(rails)==len(config['rails'])==5
    workspace=ROOT.parents[1]
    old=workspace/'Urban'/'ChinaUrban-MTR4-1.21.4.zip'
    if old.is_file():
        with zipfile.ZipFile(old) as z:
            previous=json.loads(z.read(INDEX))
            assert all(cars[v['id']]['length']==v['length'] for v in previous['vehicles'])
            assert {r['id'] for r in previous['rails']}==set(rails)
    for other in [workspace/'ChinaRail-MTR4-1.21.4.zip',workspace/'Metro'/'ChinaMetro-MTR4-1.21.4.zip']:
        if not other.exists():continue
        with zipfile.ZipFile(other) as z:
            assert all(v['id'] not in cars for v in json.loads(z.read(INDEX))['vehicles'])
            assert not set(paths).intersection(z.namelist())-{'pack.png','pack.mcmeta',INDEX}
    sheets={asset(v['models'][0]['textureResource']) for v in cars.values()}
    for sheet in sorted(sheets):check_materials(sheet)
    leaves=sum(check_vehicle(v) for v in cars.values())
    assert len({c['key'] for c in cards})==len({c['label'] for c in cards})==len(cards)
    for c in cards:
        seq=c['formation']
        assert c['region'] in CATEGORIES and c['sources']
        assert {v['id'] for v in seq}=={v['id'] for v in c['cars']}
        for n,ref in enumerate(seq):
            v=cars[ref['id']]
            assert v['id'].startswith('curban_'+c['key']+'_')
            assert all(v[k]==value for k,value in ref.items())
            assert v['hasGangway1']==(n>0 and c['key']!='tpbr') and v['hasGangway2']==(n<len(seq)-1 and c['key']!='tpbr')
            assert f'{n+1:02}' in v['name'].removeprefix(c['label']+' ').split(' · ')[0].split('/')
            doors=c['doorCounts'][n]
            assert rails['curban_'+c['trackKey']]==c['track']
            assert 'doors:'+str(doors) in v['tags']
        js=(ROOT/'gallery'/'3d'/(c['key']+'.js')).read_text('ascii')
        assert js.startswith('window.showStock(') and js.endswith(');\n')
        scene=json.loads(js.split('(',1)[1][:-3])
        assert scene['key']==c['key'] and len(scene['curve'])==25
        assert {asset(cars[v['id']]['models'][0]['textureResource']).stem for v in seq}=={scene['atlas']}
        check_cab(c,scene)
        for k,item in enumerate(seq):
            count=Counter(scene['items'][i['mesh']]['parts'][0]['stage']=='led'
                          for i in scene['instances'] if i['car']==k and not i['rail'])
            assert count[False]==3 and count[True]==int(len(cars[item['id']]['models'])>1)
        assert sum(i['rail'] for i in scene['instances'])>=2*sum(car['length'] for car in seq)
    files=[ROOT/c['image'] for c in cards]
    files.extend(ROOT/'gallery'/f'inside_{k}.jpg' for k in INSIDE)
    files.extend(ROOT/'gallery'/'doors'/f'{k}_{i:02d}.jpg' for k in DOORS for i in range(25))
    files.extend([ROOT/'interior.png',ROOT/'preview.png',ROOT/'gear.png'])
    if (ROOT/'cab.png').exists():files.append(ROOT/'cab.png')
    for f in files:
        with Image.open(f) as im:
            if f in [ROOT/c['image'] for c in cards]:assert im.size==(1170,520),f
            im.verify()
    print('Checked',len(cars),'unique vehicles,',len(cards),'consists,',len(paths),'ZIP entries,',len(files),'images.')
    print('Checked',len(sheets),'paired material atlases,',leaves,'moving panes and all cab lamps.')

if __name__=='__main__':
    cards=catalog()
    poster(cards)
    guide(cards)
    audit(cards)
