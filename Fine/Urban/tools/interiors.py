"""Build the urban pack interior contact sheet, using only the packaged OBJ and atlas."""
from pathlib import Path
import argparse
import json
import os
import random
import subprocess
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont

import preview
import scenes

ROOT=preview.ROOT
# Car-relative camera position, target and horizontal field of view in degrees.
VIEWS=[
    ('hkt','single','上层木椅 · 展示层',(.03,4.525,3.28),(-.113,4.146,-.062),95),
    ('dlold','single','木条长椅与黄铜吊环',(.053,2.322,4.826),(-.192,1.982,-.142),90),
    ('gzh','head','红木棉 · 乘降区',(.027,2.313,1.772),(-.219,2.029,-1.117),92),
    ('cdt','head','蓉城电车 · 铰接通道',(.021,2.326,.615),(-.08,2.046,-2.52),95),
    ('cq3','mid','纵向客室与扶手',(.063,2.285,5.13),(-.12,2.04,.75),91),
    ('whsky','head','透明观景地板',(-.08,2.503,2.50),(.052,1.408,-1.229),91),
    ('csm','mid','机场线 · 横排软座',(.024,2.36,5.37),(.515,1.993,2.228),90),
    ('smt','mid_vip','贵宾车厢',(.08,2.38,6.682),(-.278,1.915,2.796),89)
]

def render(vehicles,card,renderer,w,h,samples,view):
    import railstyles
    key,car,_,eye,target,fov=view
    ident='curban_'+key+'_'+car
    order=[e['id'] for e in card['formation']]
    idx=order.index(ident)
    cars,atlas=preview.train(vehicles,order,card)
    origin=sum(vehicles[k]['length'] for k in order[:idx])+vehicles[ident]['length']/2
    cars[:,2:15:5]+=origin
    sc=preview.Scenery(1)
    rng=random.Random(key)
    scenes.setup(card,rng,sc)
    # The exterior camera normally occupies this side. Set a second urban
    # frontage outside the cabin windows, keeping the track clear.
    for j in range(12):
        x=14+rng.randint(1,11)
        rise=rng.uniform(5,16)
        z=(j-5)*8
        sc.box(x,rise/2-4,z,5,rise+6,6.8,rng.choice([(198,206,208),(222,214,209),(236,227,215)]))
        for y in range(-3,round(rise)-1,2):
            sc.box(x-2.49,y,z,.087,1.07,5.9,(93,137,157))
        for step in range(-2,3):
            sc.box(x-2.536,rise/2-4,z+step,.07,rise+5,.146,(213,212,210))
    cars,combined=railstyles.render_track(card['kind'],cars,atlas)
    atlas.close()
    preview.obj.cache_clear()
    light=((.86,.72,.34),(216,234,246),(76,157,213),(.49,.46,.43))
    try:
        return preview.draw(renderer,w,h,samples,eye,target,fov,light,cars,combined,sc)
    finally:
        combined.close()

def font(size):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2)


def plate(vehicles,cards,renderer,width,samples,write_photos=True):
    def unit(x): return round(x*width/2304)
    margin,gap,top,caption=map(unit,(38,28,164,96))
    w=(width-2*margin-gap)//2
    h=round(w*.538)
    rows=len(VIEWS)//2
    deep,ink,muted,pale='#292141','#2f2448','#615875','#ffcb9e'
    im=Image.new('RGB',(width,top+rows*(h+caption)+(rows-1)*gap+margin),'#f6f5f8')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,width,unit(128)),deep)
    d.text((margin,unit(60)),'城市轨道',font=font(unit(54)),anchor='lm',fill='white')
    d.text((unit(289),unit(60)),'/  车厢内饰',font=font(unit(49)),anchor='lm',fill=pale)
    d.text((width-margin,unit(62)),'MTR 4   ·   模型离线渲染',font=font(unit(33)),anchor='rm',fill='#e3ddef')
    # Two branches and their transfer stations echo the catalogue's map.
    for path,color,nodes in [
        ([(730,78),(1040,78),(1074,44),(1554,44)],'#f1a36e',[(814,78),(970,78),(1174,44),(1366,44),(1528,44)]),
        ([(909,-8),(974,57),(1157,57),(1199,99),(1422,99)],'#9e8fc4',[(946,29),(1088,57),(1301,99)])]:
        d.line([(unit(x),unit(y)) for x,y in path],width=unit(6),fill=color,joint='curve')
        for x,y in nodes:
            d.ellipse((unit(x-10),unit(y-10),unit(x+10),unit(y+10)),fill=deep,outline=color,width=unit(5))
    for i,view in enumerate(VIEWS):
        key,_,desc,*_=view
        card=cards[key]
        print(key,card['label'],flush=True)
        frame=render(vehicles,card,renderer,w,h,samples,view)
        if write_photos:
            frame.save(ROOT/'gallery'/('inside_'+key+'.jpg'),quality=96,subsampling=0)
        x=margin+i%2*(w+gap)
        y=top+i//2*(h+caption+gap)
        im.paste(frame,(x,y))
        d.rectangle((x,y+h,x+w-1,y+h+caption-1),'white')
        mid=y+h+caption//2
        color='#'+card['color'].lstrip('#')
        d.rounded_rectangle((x+unit(22),mid-unit(23),x+unit(33),mid+unit(23)),radius=unit(4),fill=color)
        d.text((x+unit(54),mid-unit(3)),card['label'],font=font(unit(37)),fill=ink,anchor='lm')
        d.text((x+w-unit(24),mid-unit(3)),desc,font=font(unit(33)),fill=muted,anchor='rm')
    return im


def load():
    cfg=json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text(encoding='utf8'))
    catalog=(ROOT/'gallery'/'catalog.js').read_text(encoding='utf8')
    return ({v['id']:v for v in cfg['vehicles']},
            {c['key']:c for c in json.loads(catalog.split('=',1)[1].rstrip(';\n '))})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--width',type=int,default=2304)
    parser.add_argument('--samples',type=int,default=32)
    parser.add_argument('--output',type=Path,default=ROOT/'interior.png')
    parser.add_argument('--renderer',type=Path)
    parser.add_argument('--no-photos',action='store_true')
    args=parser.parse_args()
    os.environ.setdefault('OMP_NUM_THREADS','2')
    vehicles,cards=load()
    with TemporaryDirectory() as tmp:
        renderer=args.renderer or Path(tmp)/'renderer'
        if not args.renderer:
            subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-std=c++17',
                            Path(__file__).with_name('preview_render.cpp'),'-o',renderer],check=True)
        plate(vehicles,cards,renderer,args.width,args.samples,not args.no_photos).save(args.output)

if __name__=='__main__':
    main()
