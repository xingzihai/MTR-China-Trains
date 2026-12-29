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
from math import sin,cos
import gallery
VIEWS=[
    ('cr400af','红神龙  ·  列控显示', .00,.091,.16,.445,103),
    ('hxd3d','客运电力机车  ·  制动表', .021,.083,.143,.487,95),
    ('cr400bf','金凤凰  ·  综合仪表', .00,.124,.163,.445,104),
    ('crh2a','蓝白子弹头  ·  主控手柄', .00,.138,.142,.468,103),
    ('crh380a','长车鼻  ·  曲面风挡', .00,.14,.146,.461,103),
    ('cr200j','动力车  ·  电力仪表', .00,.095,.155,.446,102),
    ('ss8','韶山电力机车  ·  双表盘', .022,.058,.109,.509,94),
    ('df4b','东风内燃机车  ·  木饰边', .021,.074,.111,.52,95),
]


def vista(sc,card,rng):
    key=card['key']
    _,_,setting,sky=gallery.SETTINGS[key]
    if key=='crh2a': setting='winter';sky='snow'
    if key=='crh380a':setting='country'
    if key=='hxd3d':setting='autumn'
    elevated=setting in ('river','city')
    winter=setting=='winter'
    gallery.landscape(sc,setting)
    b=sc.box
    ground=-4 if elevated else -.267
    # Overhead line and extra track for the main-line sections.
    if key=='df4b':
        sc.cubes=[c for c in sc.cubes if c[1]<.27 or abs(c[0])>3.]
        sc.beams.clear()
    if key in ('cr400af','cr400bf','hxd3d','cr200j','ss8'):
        x=4.59 if not elevated else 5.96
        b(x,-.27,-91,5.81,.34,205,(157,153,152),2)
        for d in (-1,1):
            b(x+d*.75,.126,-91,.091,.12,205,(137,145,149),1)
        for i in range(-120,10):
            b(x,-.017,i*.625,2.562,.143,.275,(165,164,166),3)
        b(x,5.386,-91,.026,.036,205,(22,35,46))
        for z in range(-2,-117,-39):
            b(x+2.64,3.207,z,.211,7.11,.228,(132,148,160))
            b(x+2.64,1.17,z,.342,.48,.312,(238,193,76))
            sc.beam((x+2.64,6.498,z),(x-.39,6.03,z),.083,(91,103,111))
            sc.beam((x+2.64,5.218,z),(x+.275,6.053,z),.077,(90,101,114))
            sc.beam((x+1.88,5.49,z),(x-.39,5.396,z),.048,(77,85,90))
        if elevated:
            b(x,-1.113,-91,5.06,1.34,205,(169,173,176),3)
            b(x+2.87,.028,-91,.12,.49,205,(182,190,180))
    if elevated:
        if key=='cr400af':
            # Urban approaches, maintenance walkways, distant tower blocks.
            for i in range(-110,10,9):
                x=rng.randrange(15,29); h=rng.randrange(9,25)
                b(x,ground+h/2,i,8,h,7,(183,193,198))
                for floor in range(1,h,2):
                    b(x,ground+floor,i,8.12,1.1,7.11,(86,129,152))
            for k in (-1,1):
                x=9.04 if k==1 else -3.1
                for z in range(-62,11,3):
                    b(x,1.15,z,.117,2.36,.098,(136,151,163))
                    b(x,1.07,z-1.5,.029,2.12,2.91,(160,192,205))
                    for y in (.61,1.19,1.76):
                        b(x-k*.052,y,z-1.5,.03,.053,2.94,(225,229,225))
        else:
            # A bridge truss passing above the graded trackway.
            for z in (-9,-24,-39):
                for x in (-4.72,9.84):
                    b(x,ground+7.18,z,.663,14.36,1.21,(192,202,204))
                    for j in range(4):
                        for d in [-1,1]:
                            sc.beam((x,10.-j*.735,z),(x,.134,z+d*(12-j*1.87)),.073,(238,231,220))
                b(2.56,9.99,z,15.196,.779,1.07,(193,203,200))
    else:
        tones=[(96,151,61),(57,116,68),(122,165,53),(95,149,79)]
        if winter:tones=[(37,87,72),(60,113,95),(61,93,72)]
        if setting=='autumn':tones=[(230,151,48),(171,78,53),(176,148,72),(198,135,35)]
        for x in (38,75):
            for z in range(-146,12,4):
                h=round(4+2*sin(z/7)+1.94*cos(z/16)+.067*x)
                b(x,ground+h/2,z,24,h,4,(94,126,118))
                if winter:b(x,ground+h+.134,z,24,.28,4,(232,246,252))
        for i in range(68):
            x=rng.randrange(10,32);z=rng.randrange(-116,5)
            h=rng.randrange(4,10)
            b(x,ground+h*.45,z,.668,h*.9,.67,(83,72,46))
            color=rng.choice(tones)
            for j in range(3):
                w=3-j*.68
                b(x,ground+h+j-2,z,w,1.46,w,color,4)
                if winter:b(x,ground+h+j-1.243,z,w+.034,.154,w+.034,(227,238,245),3)
        for z in range(-85,8,4):
            b(-4.65,.556,z,.123,1.52,.192,(180,178,165))
            b(-4.65,.601,z-2,.073,1.343,3.86,(143,149,136))
            b(-4.65,1.314,z-2,.194,.165,4.2,(207,201,190))
    # Lineside signal for conventional locomotives, km boards for EMUs.
    x,z=-2.16,-9.21
    train=key.startswith('cr')
    h=1.415 if train else 2.849
    b(x,h/2,z,.126,h,.136,(201,201,196))
    if train:
        b(x,1.7,z,.676,.834,.057,(238,240,236))
        b(x,1.715,z+.043,.156,.589,.035,(27,43,51))
        b(x,1.435,z+.043,.472,.079,.036,(27,43,51))
    else:
        b(x,2.612,z,.573,1.446,.238,(28,33,38))
        for j,c in enumerate(((63,51,46),(77,69,52),(57,314,153))):
            b(x,2.178+j*.449,z+.143,.228,.228,.067,c,6 if j==2 else 0)
            b(x,2.357+j*.449,z+.274,.455,.076,.341,(30,37,38))
    _,horizon,zenith,fill=gallery.LIGHTS[sky]
    return ((-.67,.86,-.56),horizon,zenith,tuple(t*1.047 for t in fill))


def adorn(cars,atlas,card):
    return cars,atlas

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
    light=vista(sc,card,random.Random('rail:'+key))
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
    sheet=Image.new('RGB',(width,base+footer),'#edf2f6')
    pen=ImageDraw.Draw(sheet)
    ink,muted,deep,accent='#142a44','#455c74','#073367','#f2bc37'
    pen.rectangle((0,0,width,u(128)),deep)
    pen.text((margin,u(60)),'中国铁路',anchor='lm',fill='white',font=font(54))
    pen.text((u(289),u(60)),'/  驾驶室',anchor='lm',fill=accent,font=font(49))
    pen.text((width-margin,u(62)),'MTR 4   ·   模型离线渲染',anchor='rm',fill='#dbeafb',font=font(33))
    # Track schematic with a flying junction, matching the interior plate.
    for path,col,dots in [
        ([(716,45),(1050,45),(1090,85),(1572,85)],'#87bddf',[(781,45),(977,45),(1200,85),(1452,85)]),
        ([(827,86),(1020,86),(1063,43),(1506,43)],'#efbd69',[(903,86),(1153,43),(1320,43),(1468,43)])]:
        pen.line([(u(x),u(y)) for x,y in path],width=u(6),fill=col,joint='curve')
        for x,y in dots:
            pen.ellipse((u(x-10),u(y-10),u(x+10),u(y+10)),outline=col,fill=deep,width=u(5))

    for i,view in enumerate(VIEWS):
        key,desc,*_=view
        card=cards[key]
        print(card['name'],flush=True)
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
        pen.text((x+u(54),mid),card['name'],font=font(37),anchor='lm',fill=ink)
        pen.text((x+w-u(26),mid),desc,font=font(32),anchor='rm',fill=muted)
    # The three keys on the modeled cab plates are the MTR defaults.
    pen.rectangle((0,base,width,base+footer),deep)
    y=base+footer//2
    pen.text((margin,y-u(2)),'驾驶按键',font=font(34),anchor='lm',fill=accent)
    for x,arrow,action in [(260,'↑','加一级'),(534,'↓','减一级'),(808,'←','停稳后开关门')]:
        x=u(x)
        pen.rounded_rectangle((x,y-u(32),x+u(68),y+u(32)),radius=u(9),fill='#e1ebf2')
        pen.text((x+u(34),y-u(3)),arrow,font=font(38),anchor='mm',fill=deep)
        pen.text((x+u(89),y-u(2)),action,font=font(32),anchor='lm',fill='white')
    pen.text((width-margin,y-u(2)),'仪表为装饰，实际车速请看 MTR 驾驶界面',font=font(32),
             anchor='rm',fill='#dbeafb')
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
