"""Render the offline rolling-stock guide from the actual packaged models.

Run python3 -B tools/gallery.py after build.py. Use --only for a list of
family keys, --sheet /tmp/roster.jpg for a small optional contact sheet.
"""
import argparse
import json
import os
from math import cos, sin, radians
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import preview

ROOT=preview.ROOT
GALLERY=ROOT/"gallery"

# side, depth, camera height, angle along the track, tilt, horizontal lens.
# The origin of the consist is the leading coupling.
LENSES={
    "stream":(10.85,24.0,3.08,15.85,2.37,23.9),
    "sweep": (12.25,21.2,3.72,20.55,3.27,26.8),
    "swift": (10.5,22.9,2.48,16.9,1.27,25.4),
    "short": (11.0,19.8,3.29,19.7,2.64,29.8),
    "urban": (12.7,18.1,3.51,23.5,3.23,31.6),
    "power": (11.1,15.75,2.99,22.5,2.34,37),
    "plant": (12.1,15.4,3.75,25.6,4,37.2),
    "diesel":(11.3,15.9,3.13,23.25,2.84,36.4),
    "coach": (15.9,11.0,3.05,40,2.87,38),
    "local": (15.2,10.7,3.88,39.1,5.32,39.1),
    "load":  (14.8,8.9,4.18,44.4,6.02,42),
    "coal":  (14.4,7.8,6.15,45.6,12.86,44.8),
    "tank":  (15.1,8.4,3.05,45,3.66,41),
}

# Light direction, horizon colour, zenith colour, direct light colour
LIGHTS={
    "azure": ((.72,.91,.39), (213,236,250),(80,155,225),(.62,.56,.48)),
    "honey": ((.74,.69,.41), (250,240,211),(104,173,211),(.64,.52,.40)),
    "snow":  ((.75,.82,.49), (228,239,253),(93,157,224),(.60,.57,.51)),
    "dusk":  ((.69,.48,.58), (253,218,189),(106,140,217),(.64,.48,.37)),
    "day":   ((.78,.84,.54), (222,242,245),(74,162,226),(.616,.545,.47)),
}

# The variants change only the setting of the preview.
SETTINGS={
    "tw700t":   ("sweep",  1,"country","honey"),
    "temu1000": ("short", -1,"river",  "day"),
    "temu2000": ("short",  1,"autumn", "azure"),
    "emu3000":  ("urban", -1,"city",   "honey"),
    "emu800":   ("urban",  1,"country","azure"),
    "emu900":   ("urban", -1,"river",  "day"),
    "cr400af":   ("stream",  1,"city",   "azure"),
    "cr400bf":   ("sweep",  -1,"river",  "honey"),
    "cr400afz":  ("swift",   1,"autumn", "day"),
    "cr400bfc":  ("sweep",  -1,"winter", "snow"),
    "cr400afa":  ("sweep",  -1,"river",  "day"),
    "cr400afb":  ("swift",   1,"winter", "snow"),
    "cr400bfa":  ("stream",  1,"country","azure"),
    "cr400bfb":  ("swift",  -1,"city",   "dusk"),
    "cr300af":   ("stream", -1,"river",  "day"),
    "cr300bf":   ("sweep",   1,"city",   "azure"),
    "cr200j":    ("plant",  -1,"country","honey"),
    "crh1a":     ("urban",   1,"country","day"),
    "crh2a":     ("stream",  1,"city",   "azure"),
    "crh2e":     ("swift",  -1,"river",  "dusk"),
    "crh2eng":   ("sweep",   1,"city",   "dusk"),
    "crh2g":     ("short",  -1,"winter", "snow"),
    "crh3c":     ("urban",   1,"river",  "day"),
    "crh5a":     ("short",   1,"winter", "honey"),
    "crh6a":     ("urban",  -1,"city",   "azure"),
    "crh380a":   ("sweep",   1,"river",  "azure"),
    "crh380b":   ("short",  -1,"city",   "day"),
    "crh380cl":  ("swift",   1,"autumn", "honey"),
    "crh380d":   ("short",  -1,"country","azure"),
    "hxd3d":     ("power",  -1,"country","honey"),
    "hxd3c":     ("plant",   1,"country","day"),
    "hxd1d":     ("plant",   1,"autumn", "azure"),
    "hxd1":      ("power",  -1,"country","day"),
    "hxd2":      ("plant",   1,"autumn", "honey"),
    "hxd1c":     ("plant",  -1,"country","azure"),
    "hxd3":      ("power",   1,"winter", "snow"),
    "df8b":      ("diesel", -1,"autumn", "honey"),
    "ss4g":      ("power",   1,"river",  "day"),
    "df4b":      ("diesel",  1,"autumn", "day"),
    "df4d":      ("power",  -1,"country","day"),
    "df11g":     ("plant",   1,"country","honey"),
    "df11":      ("diesel", -1,"autumn", "day"),
    "ss8":       ("power",  -1,"country","honey"),
    "ss9g":      ("plant",   1,"river",  "azure"),
    "25g":       ("coach",   1,"country","honey"),
    "25t":       ("local",  -1,"country","day"),
    "25k":       ("coach",   1,"autumn", "day"),
    "25b":       ("local",  -1,"autumn", "honey"),
    "qz25t":     ("coach",   1,"plateau","azure"),
    "c70":       ("coal",   -1,"country","day"),
    "p70":       ("load",    1,"country","honey"),
    "nx70":      ("load",   -1,"country","day"),
    "x70":       ("tank",    1,"autumn", "day"),
    "gq70":      ("tank",   -1,"country","honey"),
}


def landscape(scene,setting):
    """Build a scene in the same voxel scale as the rolling stock."""
    elevated=setting in ["river","city"]
    preview.tracks(scene,elevated)
    base=len(scene.cubes)
    preview.landscape(scene,elevated)
    if setting in ["city","country"]:
        return
    rng=random.Random(329)
    # Convert landscape materials, leaving track and all train surfaces intact.
    ground=scene.cubes[base]
    if setting=="autumn":
        tones=[(155,109,40),(168,143,53),(162,87,44),(142,157,58),(102,126,61)]
        for j,c in enumerate(scene.cubes[base:],base):
            if c[-1]==4:
                scene.cubes[j]=(*c[:6],*tones[int(c[0]+c[2]//6)%len(tones)],4)
        scene.cubes[base]=(*ground[:6],171,155,73,3)
        return
    # Retain the distant hills and clouds. Rebuild foreground tree lines.
    scene.cubes[base+1:]=[c for c in scene.cubes[base+1:] if c[3]==23 or c[-1]==6]
    if setting=="river":
        scene.cubes[base]=(*ground[:6],71,146,178,1)
        for x in (-17,15):
            scene.box(x,-4.25,-25,5,.85,180,(121,163,81),3)
        for _ in range(175):
            scene.box(rng.uniform(-14,13),-3.99,rng.uniform(-120,10),rng.uniform(.38,1.6),
                      .02,.25,rng.choice([(109,171,191),(72,149,177),(137,189,201)]),1)
        for i in range(-130,41,3):
            h=rng.randrange(2,6)
            scene.box(-20,h/2-4,i,6,h,3,(112,150,77),3)
            scene.box(-21,h-3.5,i,5,1,3,(74,113,72),4)
        return
    if setting=="plateau":
        scene.cubes[base]=(*ground[:6],193,165,111,3)
        for i in range(-120,120,2):
            # Snow-dusted ridges.
            h=round(5+5*sin(i/9)+cos(i/4)+rng.uniform(-1,2))
            if h<1:
                continue
            scene.box(-49,h/2-1,i,10,h+1,2,(131,141,149),3)
            if h>6:
                scene.box(-49,h-.6,i,10.1,1.5,2.01,(228,235,237))
        for i in range(180):
            h=rng.uniform(.1,.75)
            scene.box(rng.uniform(-35,-6),-.27+h/2,rng.uniform(-85,10),.9,h,.7,(141,125,76),3)
        return
    scene.cubes[base]=(*ground[:6],207,224,237,3)
    for x in [-28,-15]:
        for z in range(-120,23,4):
            px=x+rng.randint(-2,2)
            h=rng.randint(3,8)
            scene.box(px,h*.48-.25,z,.68,h*.96,.68,(86,79,66))
            for n in range(4):
                w=3.4-n*.82
                y=h-3.4+n*.91
                scene.box(px,y,z,w,1.3,w,(48,94,85),4)
                scene.box(px,y+.71,z,w+.04,.23,w+.04,(223,232,239))
    for x in (-2.13,2.13):
        scene.box(x,-.08,-40,1.07,.13,102,(204,221,239),3)


def frame(vehicles,card,renderer,width,samples):
    key=card['key']
    only_stock=card['category'] in ('普速客车','货车')
    if only_stock:
        eligible={car['id'] for car in card['cars']}
        ids=[car['id'] for car in card['formation'] if car['id'] in eligible]
        if not ids:
            ids=[card['cars'][0]['id']]
        while len(ids)<3:
            ids.append(ids[-1])
    else:
        ids=[car['id'] for car in card['formation']]
    consist=[v.removeprefix('cn_') for v in ids[:4]]
    preset,direction,setting,sky=SETTINGS.get(key,('coach' if only_stock else 'power',1,'country','day'))
    x,z,y,angle,tilt,lens=LENSES[preset]
    eye=(x*direction,y,z)
    angle,tilt=radians(angle),radians(tilt)
    target=np.array(eye)+[-direction*sin(angle)*cos(tilt),-sin(tilt),-cos(angle)*cos(tilt)]
    scene=preview.Scenery(direction)
    landscape(scene,setting)
    (sx,sy,sz),*rest=LIGHTS[sky]
    light=((sx*direction,sy,sz),*rest)
    cars,atlas=preview.train(vehicles,consist,card)
    preview.obj.cache_clear()
    try:
        return preview.draw(renderer,width,round(width/2.56),samples,eye,target,lens,light,cars,atlas,scene)
    finally:
        atlas.close()


def sheet(cards,path):
    w,h,cols=380,149,4
    im=Image.new('RGB',((w+4)*cols,(h+24)*((len(cards)+cols-1)//cols)),'#e8ebee')
    draw=ImageDraw.Draw(im)
    font=ImageFont.truetype('DejaVuSans-Bold.ttf',15)
    for i,card in enumerate(cards):
        x,y=i%cols*(w+4),i//cols*(h+24)
        with Image.open(ROOT/card['image']) as source:
            im.paste(source.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+3,y+h+2),card['key'],font=font,fill='#273946')
    im.save(path,quality=92)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',nargs='+')
    parser.add_argument('--width',type=int,default=1228)
    parser.add_argument('--samples',type=int,default=8)
    parser.add_argument('--renderer',type=Path)
    parser.add_argument('--sheet',type=Path)
    parser.add_argument('--sheet-only',action='store_true')
    args=parser.parse_args()
    os.environ.setdefault('OMP_NUM_THREADS','2')
    raw=(GALLERY/'catalog.js').read_text(encoding='utf-8')
    cards=json.loads(raw.split('=',1)[1].strip().rstrip(';'))
    data=json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text('utf-8'))
    vehicles={v['id']:v for v in data['vehicles']}
    if not args.sheet_only:
        with TemporaryDirectory() as tmp:
            renderer=args.renderer or Path(tmp)/"renderer"
            if not args.renderer:
                subprocess.run(["g++","-O3","-march=native","-ffast-math","-fopenmp","-std=c++17",
                            Path(__file__).with_name("preview_render.cpp"),"-o",renderer],check=True)
            for i,card in enumerate(cards,1):
                if args.only and card['key'] not in args.only:
                    continue
                pic=frame(vehicles,card,renderer,args.width,args.samples)
                pic.save(ROOT/card['image'],quality=95,subsampling=0,optimize=True)
                print(f"{i:02d}/{len(cards)} {card['key']}",flush=True)
    if args.sheet:
        sheet(cards,args.sheet)


if __name__=='__main__':
    main()
