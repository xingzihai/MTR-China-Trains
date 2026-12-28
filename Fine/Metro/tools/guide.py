"""Make the selection poster, formation guide and release cross-checks from the catalogue."""
from collections import Counter
from itertools import groupby
from math import ceil
from pathlib import Path
import json
import zipfile
from PIL import Image, ImageDraw, ImageFont
from select_pack import ROOT, SOURCE, INDEX, catalog

COVER = 'bj1 sh1 gz1 sz11 cd3 hkq hz19 ly1'.split()
INSIDE = 'hkq cd3 sz11 bj19 gz1 sh2 hz19 sh14'.split()
DOORS = 'cd3 ly1 bj1'.split()
REGIONS = '华北 东北 华东 华中 华南 西南 西北 台湾'.split()

def font(n):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)

def poster(cards, cover=COVER):
    lookup={c['key']:c for c in cards}
    margin,gap,top,w,h,caption=38,28,164,1100,489,96
    width=margin*2+gap+2*w
    rows=len(cover)//2
    deep,ink,muted,pale='#073447','#112b38','#506875','#81edd1'
    im=Image.new('RGB',(width,top+rows*(h+caption)+(rows-1)*gap+margin),'#f3f6f6')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,width,128),deep)
    d.text((margin,60),'中国地铁',font=font(54),anchor='lm',fill='white')
    d.text((289,60),'/  精细版车型选览',font=font(49),anchor='lm',fill=pale)
    desc=f"{len(set(c['city'] for c in cards))} 座城市   ·   {len(cards)} 款编组   ·   MTR 4"
    d.text((width-margin,62),desc,font=font(33),anchor='rm',fill='#c4dfe3')
    for path,color,nodes in [
        ([(730,78),(1040,78),(1074,44),(1554,44)],'#41ac9c',[(814,78),(970,78),(1174,44),(1366,44),(1528,44)]),
        ([(909,-8),(974,57),(1157,57),(1199,99),(1422,99)],'#819fab',[(946,29),(1088,57),(1301,99)])]:
        d.line(path,width=6,fill=color,joint='curve')
        for x,y in nodes:
            d.ellipse((x-10,y-10,x+10,y+10),fill=deep,outline=color,width=5)
    for i,k in enumerate(cover):
        c=lookup[k]
        x=margin+i%2*(w+gap)
        y=top+i//2*(h+caption+gap)
        with Image.open(ROOT/c['image']) as photo:
            im.paste(photo.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        d.rectangle((x,y+h,x+w-1,y+h+caption-1),'white')
        mid=y+h+caption//2
        d.rounded_rectangle((x+22,mid-23,x+33,mid+23),radius=4,fill='#'+c['color'])
        d.text((x+54,mid-3),c['label'],font=font(39),fill=ink,anchor='lm')
        label=f"{c['model']}    /    {len(c['formation'])}{c['train']}"
        d.text((x+w-24,mid-3),label,font=font(35),fill=muted,anchor='rm')
    im.save(ROOT/'preview.png',optimize=True)

def role(car):
    return car['name'].split(' · ')[-1]

def line(c):
    seq=c['formation']
    length=round(sum(car['length'] for car in seq),3)
    doors=str(c['doors']) if c['doors']==c['headDoors'] else str(c['headDoors'])+' / '+str(c['doors'])
    if c.get('tailDoors'):doors+='（行李车 '+str(c['tailDoors'])+'）'
    parts=[]
    for name,items in groupby(map(role,seq)):
        count=len(list(items))
        parts.append(name+(' × '+str(count) if count>1 else ''))
    formation=f"{len(seq)} 辆" if c['region']=='台湾' else f"{len(seq)}{c['train']}"
    return [f"[{c['label']}]({c['image']})",c['model'],formation,doors,
            ' → '.join(parts),f'{length:g}',str(ceil(round(length+3,3)/5)*5),'`'+c['key']+'`']

def guide(cards):
    lines=['# 中国地铁精细版 · 编组表','',
        '[车型图鉴](地铁图鉴.html)　[安装与使用](README.md)　[新旧对比](新旧对比.html)　[客室图](interior.png)　[驾驶室](cab.png)','',
        '按表中顺序从头到尾添加车辆。带弓、降弓、横排座和商务车请选对应条目。乘号表示连续添加相同车辆，尾车已经朝后。','',
        '“6B”表示 6 辆 B 型车。客门为每节每侧的双扇门组数，两个数字依次表示头尾车和中间车。长度单位为格，建议停车轨道按全列长度加 3 格后向上取到 5 的倍数，弯道另留净空。点击线路可查看模型图，代号可用于自选打包。','']
    for region in REGIONS:
        lines+=['## '+region,'','| 线路 | 车型 | 编组 | 客门 | 从头到尾 | 全长 | 建议轨长 | 代号 |',
                '|---|---|---|---:|---|---:|---:|---|']
        for c in cards:
            if c['region']==region:
                lines+=['| '+' | '.join(line(c))+' |']
        lines.append('')
    lines+=['## 车辆 ID 与原型资料','',
        '条目名称含所在车位，例如 02/05 表示第 2 节和第 5 节使用同一个条目。下列 ID 与资源包逐项对应。原型链接需联网打开。','']
    for c in cards:
        lines+=['### '+c['label']+' · '+c['model'],'']
        lines+=['[三维看车](三维看车.html#'+c['key']+')　[进驾驶室](三维看车.html?cab=1#'+c['key']+')','']
        lines+=['　'.join('[资料 '+str(i)+']('+url.replace(' ','%20').replace('(','%28').replace(')','%29')+')'
                       for i,url in enumerate(dict.fromkeys(c['sources']),1)),'']
        for v in c['cars']:
            lines.append('- '+v['name'].removeprefix(c['label']+' ')+'　`'+v['id']+'`　'+str(v['length'])+' 格')
        lines.append('')
    (ROOT/'编组表.md').write_text('\n'.join(lines),encoding='utf8')

def audit(cards):
    with zipfile.ZipFile(SOURCE) as z:
        paths=z.namelist()
        assert len(set(paths))==len(paths)
        assert set(paths)=={p.relative_to(ROOT/'pack').as_posix() for p in (ROOT/'pack').rglob('*') if p.is_file()}
        for path in paths:
            assert z.read(path)==(ROOT/'pack'/path).read_bytes(),path
        config=json.loads(z.read(INDEX))
        assert json.loads(z.read('pack.mcmeta'))['pack']['pack_format']==46
    cars={v['id']:v for v in config['vehicles']}
    assert len(cars)==len(config['vehicles']) and all(v.startswith('cmetro_') for v in cars)
    assert Counter(v['id'] for c in cards for v in c['cars'])==Counter(cars.keys())
    workspace=ROOT.parents[1]
    baseline=workspace/'Metro/ChinaMetro-MTR4-1.21.4.zip'
    if baseline.is_file():
        with zipfile.ZipFile(baseline) as z:
            old={v['id']:v for v in json.loads(z.read(INDEX))['vehicles']}
        assert old.keys() <= cars.keys() and all(i.startswith(('cmetro_tp301_','cmetro_tp381_','cmetro_khred_','cmetro_tyexp_','cmetro_tyloc_','cmetro_tcgreen_')) for i in cars.keys()-old.keys()),'Metro vehicle IDs have changed'
        for identifier in old:
            vehicle=cars[identifier]
            for prop in ('length','width','transportMode','hasGangway1','hasGangway2',
                         'couplingPadding1','couplingPadding2','bogie1Position','bogie2Position'):
                assert old[identifier][prop]==vehicle[prop],(identifier,prop)
    for other in [workspace/'ChinaRail-MTR4-1.21.4.zip',ROOT.parent/'Rail/ChinaRail-Fine-MTR4-1.21.4.zip',
                  ROOT.parent/'Urban/ChinaUrban-Fine-MTR4-1.21.4.zip']:
        if not other.is_file():continue
        with zipfile.ZipFile(other) as z:
            assert all(v['id'] not in cars for v in json.loads(z.read(INDEX))['vehicles'])
            assert not set(paths).intersection(z.namelist())-{'pack.png','pack.mcmeta',INDEX}
    assert len({c['key'] for c in cards})==len({c['label'] for c in cards})==len(cards)
    md=(ROOT/'编组表.md').read_text('utf8')
    for c in cards:
        assert all(page+c['key']+')' in md for page in ['三维看车.html#','三维看车.html?cab=1#'])
        seq=c['formation']
        assert c['region'] in REGIONS and c['sources']
        assert {v['id'] for v in seq}=={v['id'] for v in c['cars']}
        for n,ref in enumerate(seq):
            v=cars[ref['id']]
            assert v['id'].startswith('cmetro_'+c['key']+'_')
            assert all(v[k]==value for k,value in ref.items())
            assert v['hasGangway1']==(n>0) and v['hasGangway2']==(n<len(seq)-1)
            assert f'{n+1:02}' in v['name'].removeprefix(c['label']+' ').split(' · ')[0].split('/')
            doors=c['headDoors'] if n in (0,len(seq)-1) else c['doors']
            if n==len(seq)-1:doors=c.get('tailDoors',doors)
            assert 'doors:'+str(doors) in v['tags']
    files=[ROOT/c['image'] for c in cards]
    files.extend(ROOT/'gallery'/f'inside_{k}.jpg' for k in INSIDE)
    files.extend(ROOT/'gallery'/'doors'/f'{k}_{i:02d}.jpg' for k in DOORS for i in range(25))
    files.extend([ROOT/'interior.png',ROOT/'preview.png'])
    if (ROOT/'cab.png').exists():files.append(ROOT/'cab.png')
    for f in files:
        with Image.open(f) as im:
            im.verify()
    print('Checked',len(cars),'unique vehicles,',len(cards),'consists,',len(paths),'ZIP entries,',len(files),'images.')

if __name__=='__main__':
    cards=catalog()
    poster(cards)
    guide(cards)
    audit(cards)
