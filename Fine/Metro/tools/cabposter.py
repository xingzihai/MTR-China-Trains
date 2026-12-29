"""Driver's-eye contact sheet. Renders the pack itself and a built-up right-of-way."""
import argparse
import os
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image,ImageDraw,ImageFont

import json
import preview

ROOT=preview.ROOT
# dx,dy,dz use the camera coordinate system looking toward -Z.
# Framing adjustments keep both the horizon and controller tips in view.
import scenes
VIEWS=[
    ('bj1','SFM04  ·  双针压力表', .00, .00,.118,.503,97),
    ('sh14','14A01  ·  应急操纵', -.021,.025,.115,.521,92),
    ('gz18','D1  ·  市域快线仪表', .00,.066,.144,.484,99),
    ('hkm','M-Train  ·  繁体铭牌', .00,.031,.101,.536,93),
    ('wh2','WHL2  ·  制动表盘', .00,.015,.134,.498,96),
    ('cd3','盼达号  ·  综合显示', .00,.008,.119,.517,97),
    ('sz11','机场线  ·  偏置驾驶台', -.034,.045,.131,.527,92),
    ('cq10','DKZ108  ·  三屏仪表', .00,-.014,.132,.491,96),
]


def vista(sc,card,rng):
    key=card['key']
    b=sc.box
    _,_,setting,sky=scenes.SETTINGS[key]
    if key=='hkm': setting='stop';sky='warm'
    platform=setting in ('hall','stop')
    open_air=setting!='hall'
    elevated=setting in ('city','district','bay','river','hill','stop','canal')
    sc.side=-1 if key in ('bj1','hkm') else 1
    scenes.track(sc,elevated,card['panto'],platform)
    sc.side=1
    if open_air:
        ground=-6.9 if elevated else -.267
        if key=='sh14': setting='district'
        scenes.outside(sc,rng,setting,ground)
        sc.side=-1
        if elevated: scenes.towers(sc,rng,ground,False,key not in ('cq10','gz18'))
        else: scenes.grove(sc,rng,setting,ground)
        sc.side=1
    if platform:
        sc.side=-1
        scenes.platform(sc,card,setting,-4.46)
        sc.side=1
        if setting=='hall':
            # The exterior gallery shows a cutaway station. Complete the
            # tunnel wall opposite the platform for this inside-looking-out view.
            b(-3.24,2.49,-36,.16,5.98,99,(60,79,88))
            for j in range(4):
                b(-3.128,1.05+.168*j,-36,.043,.044,99,(41,48,54))
            for d in range(-72,10,4):
                b(-3.087,2.3,d,.153,6.,.14,(91,106,115))
                b(-2.984,3.91,d+1.9,.068,.14,3.04,(275,265,219),6)
            b(-3.108,2.59,-36,.07,.215,99,tuple(bytes.fromhex(card['color'])))
        else:
            for i in range(-83,12,5):
                b(-2.851,.911,i,.109,1.74,.13,(113,129,141))
            for y in (.64,1.15,1.68):b(-2.851,y,-33,.064,.063,98,(134,149,149))
    else:
        # Below the parapet a glimpse of a parallel city avenue.
        if key in ('sh14','cq10','sz11'):
            b(9,ground+.06,-67,9.05,.18,174,(95,114,126))
            for z in range(-62,-3,6):
                b(8.91,ground+.16,z,.15,.027,3.,(243,238,214))
            if key=='cq10':
                for d in (-28,-55):
                    for x in (-4.6,4.6):
                        b(x,ground+6.9,d,.62,13.8,.95,(188,110,74))
                        sc.beam((x,ground+13.53,d),(x,ground+7.34,d+14.),.067,(238,181,132))
                        sc.beam((x,ground+13.53,d),(x,ground+7.34,d-14.),.067,(238,181,132))
                    b(0,ground+13.5,d,9.7,.46,.83,(188,110,74))
        if key=='gz18':
            scenes.skyline(sc,key,-11.84,-31.,9.98)
    # A close approach marker and signal, with the driver on the near side.
    post=-1 if platform else (-1 if key not in ('gz18','wh2','cd3') else 1)
    x=post*1.875
    z=-5.42 if platform else -8.22
    b(x,.91,z,.114,1.87,.094,(155,165,173))
    b(x,1.85,z,.47,1.023,.222,(23,34,41))
    b(x,2.101,z+.12,.213,.212,.041,(53,328,163),6)
    b(x,1.672,z+.12,.2,.2,.035,(73,56,58))
    b(x,2.261,z+.16,.363,.036,.225,(39,51,56))
    b(x,1.14,z+.069,.386,.26,.027,(242,214,107))
    for k in range(2):
        b(x-.078+.16*k,1.14,z+.084,.053,.169,.019,(29,52,68))
    _,horizon,zenith,fill=scenes.LIGHT[sky]
    return ((-.83,.82,-.36),horizon,zenith,tuple(t*1.065 for t in fill))


def adorn(cars,atlas,card):
    if card['key'] not in ('bj1','hkm'):return cars,atlas
    return scenes.sign(cars,atlas,card,(4.46,3.778,-4.516))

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
    light=vista(sc,card,random.Random('metro:'+key))
    cars,combined=adorn(cars,atlas,card)
    preview.obj.cache_clear()
    try:
        return preview.draw(renderer,width,round(width*2/3),samples,eye,target,fov,light,cars,combined,sc)
    finally:
        combined.close()


def plate(vehicles,cards,renderer,width,samples,photos=True,cache=None):
    def u(v): return round(v*width/2304)
    def font(n): return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',u(n),index=2)
    margin,gap,top,caption,footer=map(u,(38,28,164,94,126))
    w=(width-2*margin-gap)//2
    h=round(w*2/3)
    rows=len(VIEWS)//2
    base=top+rows*(h+caption)+(rows-1)*gap+margin
    sheet=Image.new('RGB',(width,base+footer),'#f3f6f6')
    pen=ImageDraw.Draw(sheet)
    ink,muted,deep,accent='#112b38','#506875','#073447','#81edd1'
    pen.rectangle((0,0,width,u(128)),deep)
    pen.text((margin,u(60)),'中国地铁',anchor='lm',fill='white',font=font(54))
    pen.text((u(289),u(60)),'/  驾驶室',anchor='lm',fill=accent,font=font(49))
    pen.text((width-margin,u(62)),'MTR 4   ·   模型离线渲染',anchor='rm',fill='#c4dfe3',font=font(33))
    # Track schematic with a flying junction, matching the interior plate.
    for path,col,dots in [
        ([(716,45),(1050,45),(1090,85),(1572,85)],'#41ac9c',[(781,45),(977,45),(1200,85),(1452,85)]),
        ([(827,86),(1020,86),(1063,43),(1506,43)],'#90bdc8',[(903,86),(1153,43),(1320,43),(1468,43)])]:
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
        pen.rounded_rectangle((x,y-u(32),x+u(68),y+u(32)),radius=u(9),fill='#dbece8')
        pen.text((x+u(34),y-u(3)),arrow,font=font(38),anchor='mm',fill=deep)
        pen.text((x+u(89),y-u(2)),action,font=font(32),anchor='lm',fill='white')
    pen.text((width-margin,y-u(2)),'仪表为装饰，实际车速请看 MTR 驾驶界面',font=font(32),
             anchor='rm',fill='#c4dfe3')
    return sheet


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--width',type=int,default=2096)
    cli.add_argument('--samples',type=int,default=11)
    cli.add_argument('--renderer',type=Path)
    cli.add_argument('--output',type=Path,default=ROOT/'cab.png')
    cli.add_argument('--cache',type=Path,help='Optional directory of full-resolution PNG frames for layout work')
    cli.add_argument('--no-photos',action='store_true')
    args=cli.parse_args()
    if args.cache: args.cache.mkdir(parents=True,exist_ok=True)
    os.environ.setdefault('OMP_NUM_THREADS','2')
    stock=json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text('utf8'))['vehicles']
    vehicles={c['id']:c for c in stock}
    catalog=json.loads((ROOT/'gallery/catalog.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
    cards={c['key']:c for c in catalog}
    with TemporaryDirectory() as tmp:
        renderer=args.renderer or Path(tmp)/'renderer'
        if not args.renderer:
            subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-std=c++17',
                            Path(__file__).with_name('preview_render.cpp'),'-o',renderer],check=True)
        plate(vehicles,cards,renderer,args.width,args.samples,not args.no_photos,args.cache).save(args.output)


if __name__=='__main__':
    main()
