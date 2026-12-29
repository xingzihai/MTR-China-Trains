"""Printed strip maps above city-train doors.

These retain the real-world sample stops carried by each model. Only the
separate MTR displays receive live stop and route data from a Minecraft map.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import re
from PIL import Image, ImageDraw

from .parts import label,font,rgb,shade,side,L,I

# Route identity in the local lettering, without service or consist notes.
CODES={
    'tp301':'R','tp381':'G','khred':'R','tyexp':'A','tyloc':'A','tcgreen':'G',
    'whsky':'光谷','smt':'SMT','hkt':'港島','hkt2':'電車','cdt':'蓉2',
    'csm':'磁浮','bjx':'西郊','lj':'雪山','byd':'云轨','fhm':'磁浮','gm':'高明',
    'cdsky':'空铁','red':'红轨','njhx':'河西','njql':'麒麟'
}

# Separate the interchange/terminal qualifier, keeping an entire code or
# parenthesis together even when it is longer than the first line.
WRAP={
    '台北101/世貿':('台北101','/世貿'),
    '上環（西港城）':('上環','（西港城）'),
    '浦东1号2号航站楼':('浦东1号2号','航站楼'),
    '天府机场1号2号航站楼':('天府机场','1号2号航站楼'),
    '火车东站（东广场）':('火车东站','（东广场）'),
    '江北机场T2航站楼':('江北机场','T2航站楼'),
    '江北机场T3航站楼':('江北机场','T3航站楼'),
    '苏州新区火车站':('苏州新区','火车站'),
    '中山东路安乐路':('中山东路','安乐路'),
    '光谷步行街省中医院':('光谷步行街','省中医院'),
    '纺工路南溪西路':('纺工路','南溪西路')
}


def number(key,u):
    if key in CODES:return CODES[key]
    if u.get('mapCode'):return str(u['mapCode'])
    line=str(u['line']).split('·')[0]
    match=re.search(r'([A-Z]?[0-9]+)(?:号线|路|线)$',line)
    return match[1] if match else line


def _lines(name,step):
    if name in WRAP:return WRAP[name]
    if len(name)<=3:return (name,)
    if len(name)<=4 and font(25).getlength(name)<=step-5:return (name,)
    for end in ('第一航廈','第二航廈','產業園區','海洋大學','漁人碼頭','行政中心','城市花园',
                '批发市场','会展中心','体育中心','生態公園','生态公园','生态园','森林公園',
                '文化广场','国际机场','國際機場','工业大学','药科大学','火车南站','中心东门',
                '北广场','南广场','火车站','火車站','航站楼','汽车站','客运站','大桥南','電車廠',
                '工业园','商务区','度假区','展覽館','小巨蛋','健康谷','紀念堂','医学院','商学院',
                '图书馆','科技园','数码城','轻纺城','大剧院','中心北','机场北','十一路','桃園站',
                '臺中站','总站','车站','东站','南站','西门','新区','三中','大街','中心','大桥',
                '广场','廣場','車站','公園','公园'):
        if name.endswith(end) and len(name)-len(end)>=2:return (name[:-len(end)],end)
    cut=len(name)//2 if name.startswith('城铁') else (len(name)+1)//2
    return name[:cut],name[cut:]


def artwork(key,u):
    vintage=u.get('kind')=='heritage'
    dark='#202931' if not vintage else '#402c20'
    ground='#f3f6f4' if not vintage else '#faedd0'
    c=u['accent']
    line=int(sum(l*v for l,v in zip((.2126,.7152,.0722),rgb(c))))
    # Keep yellow lines yellow, with dark numerals and a legible track edge.
    rail='#'+c
    edge='#'+shade(c,.62 if line>150 else .76)
    ink=dark if line>149 else '#ffffff'
    code=number(key,u)
    loop=key in ('bj2','khlrt')
    stops=[u['start'],*u['via'],u['start'] if loop else u['dest']]
    w,h=1104,136
    board=Image.new('RGB',(w,h),ground)
    d=ImageDraw.Draw(board)
    d.rectangle((0,0,w-1,h-1),outline='#b7bab4',width=2)
    d.rounded_rectangle((10,9,119,126),14,fill=rail,outline=edge,width=2)
    label(d,65,49,code,51 if code.isascii() else 40,ink,96)
    d.line((25,84,103,84),fill=ink,width=2)
    label(d,65,102,'LOOP' if loop else 'LINE',21,ink,85)
    step=(w-143)/len(stops)
    centers=[round(131+(j+.5)*step) for j in range(len(stops))]
    start,last=centers[0],centers[-1]
    d.line((start,34,last,34),fill=edge,width=15)
    d.line((start,34,last,34),fill=rail,width=11)
    if loop:
        # Both ends are the same station on circular services.
        for a,b in ((start-33,start),(last,last+33)):
            d.line((a,34,b,34),fill=rail,width=9)
            for x in (a+5,a+13,a+21):d.line((x,28,x,39),ground,width=3)
    for i,(x,station) in enumerate(zip(centers,stops)):
        terminal=i==0 or i+1==len(stops)
        r=18 if terminal else 12
        if terminal:
            d.rounded_rectangle((x-r,34-r,x+r,34+r),7,fill=edge)
            d.rounded_rectangle((x-r+5,39-r,x+r-5,29+r),4,fill=ground)
            d.ellipse((x-6,28,x+6,40),fill=rail)
        else:
            d.ellipse((x-r,34-r,x+r,34+r),fill=ground,outline=edge,width=5)
        rows=_lines(station,step)
        for j,name in enumerate(rows):
            y=86 if len(rows)==1 else (70,104)[j]
            label(d,x,y,name,32 if len(rows)==1 else 29,dark,step-7)
    return board.convert('RGBA')


def mount(m,key,u,s,z,width):
    cache=('strip_map',key)
    if cache not in m.atlas.tiles:m.atlas.tile(cache,artwork(key,u))
    old=u.get('kind')=='heritage'
    # Inside the cast housing. The two door condition lights sit beside it.
    m.face(side(-s,z,3.047,width+.014,.163,s*1.258),None,I if old else L,uv=m.atlas.tiles[cache])
    for sy in (-1,1):
        y=3.047+.086*sy
        m.box(s*1.256,y-.004,z-width/2-.018,s*1.269,y+.004,z+width/2+.018,
              'a28a60' if old else 'a2b3bd' if sy>0 else '76828a',I)
        x=z+sy*(width*.5+.017)
        m.box(s*1.256,2.962,x-.009,s*1.269,3.132,x+.009,'806945' if old else '6a7983',I)
        for level in (3.115,2.979):
            m.disc((s*1.255,level,x),(-s,0,0),.0048,'3c454d',I,6)
