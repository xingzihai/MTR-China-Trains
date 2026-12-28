"""Create the overview and plain-text formation index from the same data as the gallery."""
from pathlib import Path
import json
from math import ceil
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
NUM='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
SELECTION=[
    ('cr400afz','智能复兴号','CR400AF-Z'),
    ('cr400bfc','瑞雪迎春','CR400BF-C'),
    ('crh380a','和谐号高速动车组','CRH380A'),
    ('crh2e','和谐号卧铺动车组','CRH2E'),
    ('cr300bf','复兴号动力分散动车组','CR300BF'),
    ('cr200j','复兴号动力集中动车组','CR200J'),
    ('df4b','东风内燃机车与棚车','DF4B + P70'),
    ('hxd3d','和谐电力机车与绿皮客车','HXD3D + 25G')
]

def han(size):
    return ImageFont.truetype(FONT,size,index=2)

def plate(cards):
    width=2048
    w,h,gap,margin,top,caption=978,382,24,34,138,82
    rows=len(SELECTION)//2
    canvas=Image.new('RGB',(width,top+rows*(h+caption+gap)+margin-gap),'#edf2f6')
    d=ImageDraw.Draw(canvas)
    d.rectangle((0,0,width,103),'#073367')
    d.rectangle((0,103,width,108),'#f2bc37')
    d.text((margin,49),'中国铁路  /  精细版车型选览',font=han(46),anchor='lm',fill='white')
    d.text((width-margin,49),f'MTR 4    ·    全包 {len(cards)} 款    ·    模型离线渲染',font=han(30),anchor='rm',fill='#dbeafb')
    for i,(key,label,ref) in enumerate(SELECTION):
        c=cards[key]
        x=margin+(i%2)*(w+gap)
        y=top+(i//2)*(h+caption+gap)
        with Image.open(ROOT/c['image']) as frame:
            canvas.paste(frame.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        d.rectangle((x,y+h,x+w-1,y+h+caption-1),'white')
        cy=y+h+caption//2
        d.rectangle((x+25,cy-18,x+33,cy+18),'#'+c['color'])
        d.text((x+53,cy-3),label,font=han(34),anchor='lm',fill='#142a44')
        d.text((x+w-26,cy),ref,font=ImageFont.truetype(NUM,33),anchor='rm',fill='#455c74')
    canvas.save(ROOT/'preview.png')

def index(cards):
    header=['# 中国铁路精细版 · 编组表','',
         '[安装说明](README.md)　·　[按图查车](列车图鉴.html)　·　[新旧对比](新旧对比.html)　·　[客室预览](interior.png)　·　[驾驶室](cab.png)','',
         '在 MTR 车辆选择器中按表内名称，从第一辆开始依次添加。重复出现的车辆需要多次添加。下方为游戏示例，站台与停车轨道预留约 3 格后再向上取整至 5 格的倍数。','']
    header += ['示例编组首车可点击「进驾驶室」进入浏览器练习。机车与 CR200J 动力车可经司机室侧门进入，每节设两个乘员名额。货车车厢不载客。','']
    for cat in dict.fromkeys(c['category'] for c in cards.values()):
        header += ['## '+cat,'','| 车型和预览 | 辆数 | 全长（格） | 建议留长（格） | 添加顺序 |','|:---|---:|---:|---:|:---|']
        for c in cards.values():
            if c['category']!=cat: continue
            cars=c['formation']
            total=round(sum(v['length'] for v in cars),3)
            labels=[]
            for v in cars:
                label=v['name']
                if cat in ('和谐号','复兴号','台湾高铁','台铁'):
                    label=label.split(' · ',1)[-1]
                if labels and labels[-1][0]==label:
                    labels[-1][1]+=1
                else: labels.append([label,1])
            seq=' → '.join(s+(f' × {n}' if n>1 else '') for s,n in labels)
            header += [f"| [{c['name']}]({c['image']})<br>[三维看车](三维看车.html#{c['key']}) · [进驾驶室](三维看车.html?cab=1#{c['key']}) | {len(cars)} | {total:g} | {ceil((total+3)/5)*5} | {seq} |"]
        header.append('')
    header+=['## 车辆 ID 对照','','| 车型 | 选择器名称 | ID | 车长（格） |','|:---|:---|:---|---:|']
    for c in cards.values():
        for v in c['cars']:
            header.append(f"| {c['name']} | {v['name']} | `{v['id']}` | {v['length']:g} |")
    (ROOT/'编组表.md').write_text('\n'.join(header)+'\n',encoding='utf8')

if __name__=='__main__':
    cards={v['key']:v for v in json.loads((ROOT/'gallery'/'catalog.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))}
    index(cards)
    plate(cards)
