"""Driver's-eye contact sheet. Renders the pack itself and a built-up right-of-way."""
import argparse
import os
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image,ImageDraw,ImageFont

import interiors
import preview
import railstyles
import scenes
import streets
import viaduct

ROOT=preview.ROOT
# eye offset and downward slope chosen for a 3:2 image of each desk.
# Adjusted framing lets both the horizon and the foot of the desk fit.
VIEWS=[
    ('hkt','120 號  ·  黃銅手柄', .00, .00,.12,.442,96),
    ('gzh','红木棉  ·  三屏仪表', .00, .00,.12,.485,97),
    ('cq2','偏置驾驶台  ·  制动压力表', .04,-.024,.085,.474,94),
    ('whsky','光谷光子号  ·  应急操纵', .00,-.051,.15,.491,98),
    ('csm','中低速磁浮  ·  速度表', .00,.06,.15,.521,98),
    ('smt','高速磁浮  ·  曲面前窗', .195,.088,.11,.535,97),
]


def vista(sc,card,rng):
    """Complete the open side of the exterior scenes for first-person shots."""
    sun,sky,top,fill=scenes.setup(card,rng,sc)
    key=card['key']
    b=sc.box
    sc.side=-1
    if key=='hkt':
        streets.oldstreet(sc,rng,True,False,True)
        streets.skyline(sc,rng,-27)
        for i in range(7):
            b(8,.271,-20+i*.57,2.8,.02,.22,streets.GOLD)
        sc.side=1
        streets.sedan(sc,3.44,-15,(209,54,48),True)
    elif key=='gzh':
        streets.skyline(sc,rng,-20)
        for z in range(-5,-101,-7):
            streets.tree(sc,rng,-5.78,z,'spring',rng.uniform(4.63,7.4))
        b(-13.4,.041,-57,10.8,.402,153,(114,116,114),3)
        for z in range(-15,-99,-13):
            streets.sedan(sc,-10.59,z,rng.choice([(218,212,206),(173,61,41),(75,117,174)]))
    else:
        ground={'cq2':-9.8,'whsky':-4.8,'csm':-6.5,'smt':-7.2}[key]
        scenes.towers(sc,rng,ground,False,key!='whsky')
        viaduct.hills(sc,rng,ground)
        if key in ('smt','cq2'):
            b(-93,ground+.17,-65,168,.45,300,(148,164,124),3)
            b(-9,ground+.36,-65,.56,.76,300,(191,183,171),3)
            viaduct.trees(sc,rng,ground+.39,47,-19,-12)
        if key=='cq2':
            b(.86,ground+.128,-53,17,.45,135,(159,167,147),3)
            for z in range(-19,-47,-3):
                b(2.994,4.432,z,.347,.031,1.711,(239,239,181),6)
                b(-2.018,4.432,z,.347,.031,1.711,(239,239,181),6)
        if key in ('whsky','csm'):
            viaduct.trees(sc,rng,ground,36,-17,-6,'spring' if key=='whsky' else 'sun')
        if key=='whsky':
            # Brick path between the flowering cherries.
            b(.12,ground+.001,-60,1.98,.058,140,(202,170,131),3)
            for z in range(-20,-95,-11):
                b(-1.24,ground+1.26,z,.092,2.52,.092,(93,95,101))
                b(-1.24,ground+2.5,z,.46,.58,.46,(251,231,201),6)
                b(-1.24,ground+2.83,z,.58,.1,.58,(91,94,96))
    sc.side=1
    sun=(-.73,.84,-.21) if key in ('cq2','smt') else (-.37,.69,-.54)
    return (sun,sky,top,tuple(v*1.09 for v in fill))


def render(vehicles,card,renderer,width,samples,view):
    key,desc,dx,dy,dz,slope,fov=view
    lead=card['formation'][0]
    x,y,z=card['cab']['eye']
    # The lightbox lettering and skyline in scenes.py face toward +Z.
    # Rotate the actual lead vehicle to meet them, preserving UVs + normals.
    eye=(-x+dx,y+dy,lead['length']/2-z+dz)
    target=(eye[0],eye[1]-slope,eye[2]-1)
    cars,atlas=preview.train(vehicles,[lead['id']],card)
    preview.half_turn(cars)
    sc=preview.Scenery(1)
    light=vista(sc,card,random.Random('urban:'+key))
    cars,combined=railstyles.render_track(card['kind'],cars,atlas)
    atlas.close()
    preview.obj.cache_clear()
    try:
        return preview.draw(renderer,width,round(width*2/3),samples,eye,target,fov,light,cars,combined,sc)
    finally:
        combined.close()


def plate(vehicles,cards,renderer,width,samples,photos=True,cache=None):
    def u(v): return round(v*width/2304)
    def font(n): return interiors.font(u(n))
    margin,gap,top,caption,footer=map(u,(38,28,164,94,126))
    w=(width-2*margin-gap)//2
    h=round(w*2/3)
    rows=len(VIEWS)//2
    base=top+rows*(h+caption)+(rows-1)*gap+margin
    sheet=Image.new('RGB',(width,base+footer),'#f1eff5')
    pen=ImageDraw.Draw(sheet)
    ink,muted,deep,accent='#302548','#5a526f','#292141','#ffd09e'
    pen.rectangle((0,0,width,u(128)),deep)
    pen.text((margin,u(60)),'城市轨道',anchor='lm',fill='white',font=font(54))
    pen.text((u(289),u(60)),'/  驾驶室',anchor='lm',fill=accent,font=font(49))
    pen.text((width-margin,u(62)),'MTR 4   ·   模型离线渲染',anchor='rm',fill='#e3ddef',font=font(33))
    # Track schematic with a flying junction, matching the interior plate.
    for path,col,dots in [
        ([(716,45),(1050,45),(1090,85),(1572,85)],'#ab9dd2',[(781,45),(977,45),(1200,85),(1452,85)]),
        ([(827,86),(1020,86),(1063,43),(1506,43)],'#ffba83',[(903,86),(1153,43),(1320,43),(1468,43)])]:
        pen.line([(u(x),u(y)) for x,y in path],width=u(6),fill=col,joint='curve')
        for x,y in dots:
            pen.ellipse((u(x-10),u(y-10),u(x+10),u(y+10)),outline=col,fill=deep,width=u(5))

    for i,view in enumerate(VIEWS):
        key,desc,*_=view
        card=cards[key]
        print(card['label'],flush=True)
        cached=cache/(key+'.png') if cache else None
        if cached and cached.exists():
            frame=Image.open(cached).convert('RGB')
            assert frame.size==(w,h), 'Cached image width does not match the requested poster'
        else:
            frame=render(vehicles,card,renderer,w,samples,view)
            if cached: frame.save(cached)
        if photos:
            frame.save(ROOT/'gallery'/('cab_'+key+'.jpg'),quality=97,subsampling=0,optimize=True)
        x=margin+i%2*(w+gap)
        y=top+i//2*(h+caption+gap)
        sheet.paste(frame,(x,y))
        pen.rectangle((x,y+h,x+w-1,y+h+caption-1),'white')
        mid=y+h+caption//2-2
        pen.rounded_rectangle((x+u(22),mid-u(24),x+u(33),mid+u(24)),radius=u(4),
                              fill='#'+card['color'].lstrip('#'))
        pen.text((x+u(54),mid),card['label'],font=font(37),anchor='lm',fill=ink)
        pen.text((x+w-u(26),mid),desc,font=font(32),anchor='rm',fill=muted)
    # The three keys on the modeled cab plates are the MTR defaults.
    pen.rectangle((0,base,width,base+footer),deep)
    y=base+footer//2
    pen.text((margin,y-u(2)),'驾驶按键',font=font(34),anchor='lm',fill=accent)
    for x,arrow,action in [(260,'↑','加一级'),(534,'↓','减一级'),(808,'←','停稳后开关门')]:
        x=u(x)
        pen.rounded_rectangle((x,y-u(32),x+u(68),y+u(32)),radius=u(9),fill='#e9e5f2')
        pen.text((x+u(34),y-u(3)),arrow,font=font(38),anchor='mm',fill=deep)
        pen.text((x+u(89),y-u(2)),action,font=font(32),anchor='lm',fill='white')
    pen.text((width-margin,y-u(2)),'仪表为装饰，实际车速请看 MTR 驾驶界面',font=font(32),
             anchor='rm',fill='#e3ddef')
    return sheet


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--width',type=int,default=2304)
    cli.add_argument('--samples',type=int,default=22)
    cli.add_argument('--renderer',type=Path)
    cli.add_argument('--output',type=Path,default=ROOT/'cab.png')
    cli.add_argument('--cache',type=Path,help='Optional directory of full-resolution PNG frames for layout work')
    cli.add_argument('--no-photos',action='store_true')
    args=cli.parse_args()
    if args.cache: args.cache.mkdir(parents=True,exist_ok=True)
    os.environ.setdefault('OMP_NUM_THREADS','2')
    vehicles,cards=interiors.load()
    with TemporaryDirectory() as tmp:
        renderer=args.renderer or Path(tmp)/'renderer'
        if not args.renderer:
            subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-std=c++17',
                            Path(__file__).with_name('preview_render.cpp'),'-o',renderer],check=True)
        plate(vehicles,cards,renderer,args.width,args.samples,not args.no_photos,args.cache).save(args.output)


if __name__=='__main__':
    main()
