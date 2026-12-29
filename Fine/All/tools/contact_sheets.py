"""Make one exterior index per series after gallery.py --steps exteriors."""
# SPDX-License-Identifier: AGPL-3.0-only
from argparse import ArgumentParser
from functools import lru_cache
import json
from math import ceil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[3]
SERIES={
    'Rail':('国铁与高铁',54,'#ce3935'),
    'Metro':('地铁与市域列车',66,'#007971'),
    'Urban':('有轨电车、单轨与磁浮',50,'#4456a8'),
}


@lru_cache(maxsize=32)
def font(size,bold=True):
    style='Bold' if bold else 'Regular'
    return ImageFont.truetype('NotoSansCJK-'+style+'.ttc',size,index=2)


def sheet(folder,series,out):
    title,count,accent=SERIES[series]
    raw=(folder/'gallery/catalog.js').read_text('utf8')
    cards=json.loads(raw.split('=',1)[1].strip().rstrip(';'))
    if count!=len(cards):raise ValueError('Incomplete gallery '+series)
    width,height=540,211 if series=='Rail' else 240
    gap,margin,top,caption=16,40,134,86
    step=height+caption+gap
    cols,rows=3,ceil(count/3)
    paper=Image.new('RGB',(2*margin+cols*width+(cols-1)*gap,top+rows*step+55),'#edf1f5')
    d=ImageDraw.Draw(paper)
    ink='#142739'
    right=paper.width-margin
    d.rectangle((0,0,paper.width,top-24),ink)
    d.rectangle((margin,31,margin+7,77),accent)
    d.text((margin+29,50),title,font=font(43),anchor='lm',fill='white')
    d.text((right,53),f'MTR  CHINA TRAINS     /     v1.2.0        ·        {count} 款编组',
           font=font(26),anchor='rm',fill='#d7e8f0')
    for i,card in enumerate(cards):
        x=margin+(i%cols)*(width+gap)
        y=top+(i//cols)*step
        with Image.open(folder/card['image']) as im:
            if abs(im.width/im.height-width/height)>.01:raise ValueError(card['image'])
            paper.paste(im.resize((width,height),Image.Resampling.LANCZOS),(x,y))
        y+=height
        d.rectangle((x,y,x+width-1,y+caption-1),'white')
        d.rectangle((x+17,y+17,x+23,y+caption-17),'#'+card['color'].lstrip('#'))
        label=card['label']
        size=27
        while font(size).getlength(label)>width-110:size-=1
        d.text((x+38,y+23),label,font=font(size),anchor='lm',fill=ink)
        d.text((x+width-20,y+25),f'{i+1:02d}',font=font(21),anchor='rm',fill=accent)
        subtitle=card['model']+'   ·   '+str(len(card['formation']))+' 辆'
        d.text((x+38,y+60),subtitle,font=font(20,False),anchor='lm',fill='#43576c')
        d.text((x+width-20,y+60),card['key'],font=font(18),anchor='rm',fill='#526373')
    y=paper.height-35
    d.text((margin,y),'powered by xingzihai',font=font(21),anchor='lm',fill=ink)
    d.text((right,y),'github.com/xingzihai/MTR-China-Trains',font=font(21),anchor='rm',fill=ink)
    if count%cols:
        x=margin+(cols-1)*(width+gap)
        y=top+(rows-1)*step
        d.rectangle((x,y,x+width-1,y+height+caption-1),ink)
        d.text((x+29,y+108),'中国列车追加包',font=font(38),anchor='lm',fill='white')
        d.text((x+31,y+174),'170 款编组    /    626 个车辆条目',font=font(26),anchor='lm',fill='#c9dce6')
        d.text((x+31,y+249),'图中为离线模型渲染',font=font(20,False),anchor='lm',fill='#a7c2dd')
    output=out/('fleet-'+series.lower()+'.jpg')
    paper.save(output,quality=92,subsampling=0,optimize=True)
    print(series,count,output,flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT/'Fine')
    parser.add_argument('--out',type=Path,default=ROOT/'docs')
    parser.add_argument('--series',nargs='+',choices=SERIES,default=SERIES)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for series in args.series:sheet(args.root/series,series,args.out)
