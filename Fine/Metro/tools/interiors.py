"""Build the metro pack interior contact sheet, using only the packaged OBJ and atlas."""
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
    ('hkq','mid','椭圆扶手与不锈钢长椅',(.026,2.275,4.496),(-.018,2.073,.96),91),
    ('cd3','head','「盼达号」熊猫吊环',(.035,2.508,1.775),(.745,2.568,-.012),53),
    ('sz11','pan_vip','商务车厢 · 2＋2 软座',(-.024,2.313,.074),(.082,2.014,-4.11),88),
    ('bj19','mid_row','横排单座 · 1＋1 布局',(.072,2.217,.31),(-.586,1.93,-2.199),86),
    ('gz1','mid','纵向长椅与爱心专座',(.229,2.023,-5.571),(-.996,1.84,-7.015),82),
    ('sh2','mid','门区与线路示意图',(-.312,2.206,.003),(1.3,2.593,.003),88),
    ('hz19','mid','机场快线三层行李架',(.236,2.102,3.636),(-1.13,1.889,5.863),78),
    ('sh14','head','全自动列车前窗',(.05,2.302,8.226),(.03,2.033,12.16),77)
]


def render(vehicles,card,renderer,w,h,samples,view):
    key,car,_,eye,target,fov=view
    ident='cmetro_'+key+'_'+car
    order=[e['id'] for e in card['formation']]
    idx=order.index(ident)
    # Put a real neighbour behind any open inter-car connection.
    begin=max(0,idx-1)
    selected=order[begin:idx+2] if key!='sh14' else [ident]
    if key!='sh14':
        if begin>0 and target[2]>eye[2]: selected[0]=order[0]
        if idx+2<len(order) and target[2]<eye[2]: selected[-1]=order[-1]
    cars,atlas=preview.train(vehicles,selected,card)
    preview.obj.cache_clear()
    origin=sum(vehicles[k]['length'] for k in selected[:idx-begin])+vehicles[ident]['length']/2
    cars[:,2:15:5]+=origin
    # The procedural viaduct extends into -Z. Rotate the whole assembly with
    # the eye, preserving all signage and train-side relationships.
    if target[2]>eye[2]:
        preview.half_turn(cars)
        def turn(q): return (-q[0],q[1],-q[2])
        eye,target=turn(eye),turn(target)
    sc=preview.Scenery(-1 if key in ('sh2','hz19') else 1)
    rng=random.Random(key)
    setting={'hkq':'bay','sh14':'district','cd3':'park','sh2':'district','gz1':'spring'}.get(key,'city')
    scenes.track(sc,True,card.get('panto',False),False)
    scenes.outside(sc,rng,setting,-6.9)
    light=((.86,.72,.34),(216,234,246),(76,157,213),(.49,.46,.43))
    try:
        return preview.draw(renderer,w,h,samples,eye,target,fov,light,cars,atlas,sc)
    finally:
        atlas.close()


def font(size):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2)


def plate(vehicles,cards,renderer,width,samples,write_photos=True):
    def unit(x): return round(x*width/2304)
    margin,gap,top,caption=map(unit,(38,28,164,96))
    w=(width-2*margin-gap)//2
    h=round(w*.538)
    rows=len(VIEWS)//2
    deep,ink,muted,pale='#073447','#112b38','#506875','#81edd1'
    im=Image.new('RGB',(width,top+rows*(h+caption)+(rows-1)*gap+margin),'#f3f6f6')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,width,unit(128)),deep)
    d.text((margin,unit(60)),'中国地铁',font=font(unit(54)),anchor='lm',fill='white')
    d.text((unit(289),unit(60)),'/  车厢内饰',font=font(unit(49)),anchor='lm',fill=pale)
    d.text((width-margin,unit(62)),'MTR 4   ·   模型离线渲染',font=font(unit(33)),anchor='rm',fill='#c4dfe3')
    # Two branches and their transfer stations echo the catalogue's map.
    for path,color,nodes in [
        ([(730,78),(1040,78),(1074,44),(1554,44)],'#41ac9c',[(814,78),(970,78),(1174,44),(1366,44),(1528,44)]),
        ([(909,-8),(974,57),(1157,57),(1199,99),(1422,99)],'#819fab',[(946,29),(1088,57),(1301,99)])]:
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
