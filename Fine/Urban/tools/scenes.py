"""Draw a line guide from the pack's actual OBJ meshes and atlas.
Run after build.py. Optional --only gzh whsky, --sheet /tmp/urban-all.jpg.
All environments and signs are procedural scenery for the previews.
"""
import argparse
import json
import os
import random
import subprocess
from math import atan, cos, radians, sin, tan
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import preview

ROOT=preview.ROOT
TYPEFACE='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def towers(sc,rng,ground,water,high):
    b=sc.box
    for row in (1,0):
        x0=(-47 if water else -30)-row*29
        for z0 in range(-150,7,11):
            x=x0+rng.randint(-5,5)
            z=z0+rng.randint(-2,2)
            w=rng.randint(6,10)
            levels=rng.randint(6,15 if row else 10)
            if not high: levels=round(levels*.65)
            rise=rng.choice((1.7,1.9,2.0))
            h=levels*rise
            stone=rng.choice([(165,179,191),(226,212,197),(184,192,200),(187,204,215),(153,166,182)])
            glass=rng.choice([(90,127,158),(100,143,169),(74,112,147),(112,144,167)])
            b(x,ground+h/2,z,w,h,w,stone)
            b(x,ground+h+.46,z,w*.52,.92,w*.66,(136,156,168))
            for floor in range(levels):
                y=ground+.79+floor*rise
                b(x,y,z,w+.073,rise*.61,w+.073,glass)
                if row==0 and rng.random()<.15:
                    b(x+w*.5+.047,y,z-w*.28,.023,.66,w*.18,(245,216,141),6)
            step=rng.choice((2,2,3))
            for a in range(1,w,step):
                b(x+w/2+.043,ground+h/2,z-w/2+a,.16,h-.31,.21,stone)
                b(x-w/2+a,ground+h/2,z+w/2+.043,.21,h-.31,.16,stone)
            if rng.random()<.39:
                b(x,ground+h+2.2,z,.082,3.8,.082,(124,138,148))
                b(x,ground+h+4.1,z,.28,.24,.29,(250,89,67),6)


def skyline(sc,key,x,z,top):
    # Small stylised landmarks for selected cards. The silhouettes are built
    # from blocks, in the same perspective and atmosphere as the bridge.
    b=sc.box
    white=(219,225,227)
    pearl=(170,57,86)
    if key in ('sh1','sh11'):
        b(x,-5,z,4,4.2,3.7,(178,189,167),3)
        for off in (-.25,.25):
            b(x+off,(top-6)/2,z,.31,top+2,.32,white)
        for dy,r in [(2.23,.69),(5.1,1.013)]:
            y=top-dy
            for j in range(-4,5):
                w=2*r*(1-(j/4.7)**2)**.5
                b(x,y+j*.22*r,z,.96*w,.221*r,.64*w,pearl if j>=0 else (169,48,81))
                b(x,y+j*.22*r,z,.64*w,.221*r,.96*w,pearl if j>=0 else (163,42,80))
            for j in (-1,0,1):
                b(x,y+j*.088*r,z,1.965*r,.089*r,1.35*r,(86,111,140) if j==0 else white)
                b(x,y+j*.088*r,z,1.35*r,.089*r,1.965*r,(86,111,140) if j==0 else white)
        for j in range(5):
            b(x,top-j*.375,z,.08+j*.033,.38,.08+j*.033,pearl if j%2==0 else white)
        b(x,top-1.26,z,.519,.427,.517,white)
        b(x,top-1.24,z,.537,.169,.542,(126,138,166))
        for i in (-1,1):
            sc.beam((x+i*1.636,-3,z),(x+i*.52,top-5.49,z),.31,white)
    elif key=='gz18':
        b(x,-5,z,5,4.2,3.97,(166,169,146),3)
        for j in range(25):
            y=top-1.57-j*.32
            w=1.06+.0078*(j-8)**2
            b(x,y,z,w,.328,w,(148,168,184))
            b(x,y,z,w+.036,.065,w+.036,(201,207,209))
        for j in range(8):
            l=j/7-.5
            sc.beam((x+l*1.59,top-1.47,z+.81),(x-l*3.4,-3,z+1.74),.045,white)
            sc.beam((x+.81,top-1.47,z+l*1.59),(x+1.74,-3,z-l*3.4),.045,white)
        b(x,top-.78,z,.169,1.59,.169,white)
        b(x,top,z,.147,.226,.147,pearl)


# Focal lengths chosen per landscape. The buildings and camera are mirrored
# together when the opposite side of the car is shown.
SIDE={'whsky','cq2n','wu1','csm','red','hkt','lr1','gm','dl202','qd','sytr','teda','gzhp','wht','ts','sjt','bjx','szu1','ccd','ws','ccold','njhx','sy','byd'}
def setup(card,rng,sc):
    import streets,viaduct
    if card.get('area')=='台湾':
        import twscenes
        (x,y,z),horizon,zenith,tint=twscenes.scene(sc,card,rng)
        return ((x*sc.side,y,z),horizon,zenith,tint)
    if card['kind'] in ('tram','heritage'):
        return streets.street(sc,card,rng)
    (x,y,z),horizon,zenith,tint=viaduct.elevated(sc,card,rng)
    return ((x*sc.side,y,z),horizon,zenith,tint)

def camera(card,side,rng):
    import viaduct
    k=card['key']
    if k in viaduct.VIEWS:
        x,y,z,fov,center=viaduct.VIEWS[k]
        eye=np.asarray((x*side,y,z))
        yaw=atan(x/z)-atan((1-2*center)*tan(radians(fov)/2))
        h=2.5 if card['kind']=='sky' else 1.96
        tilt=atan((y-h)/np.hypot(x,z))-.004
        target=eye+np.asarray((-side*sin(yaw)*cos(tilt),-sin(tilt),-cos(yaw)*cos(tilt)))
        return eye,target,fov
    # Position the entire short train in its street while leaving room for a landmark.
    if k in ('hkt','hkt2'): x,y,z,h,d,fov=10.35,2.9,10.35,2.92,3.65,58
    elif k in ('dlold','ccold','cc54'): x,y,z,h,d,fov=9,1.85,10.8,1.96,4.42,54
    elif k in ('gzh','lj'):x,y,z,h,d,fov=10,2.47,13,2,6.4,54
    else: x,y,z,h,d,fov=rng.choice([(10,2.1,13,2,6.4,49),(9.75,1.65,13.4,1.946,6.36,48),(9.76,3.22,11.8,2.07,6.32,49),(10,2.14,12,2.05,6.7,47)])
    return np.asarray((x*side,y,z)),np.asarray((0,h,-d)),fov

def frame(vehicles,card,renderer,width=1170,samples=8,preset=None):
    import railstyles
    rng=random.Random('urban:'+card['key'])
    side=-1 if card['key'] in SIDE else 1
    sc=preview.Scenery(side)
    lighting=setup(card,rng,sc)
    eye,target,fov=camera(card,side,rng)
    cars,atlas=preview.train(vehicles,[car['id'] for car in card['formation']],card)
    cars,merged=railstyles.render_track(card['kind'],cars,atlas)
    atlas.close()
    preview.obj.cache_clear()
    try:
        return preview.draw(renderer,width,round(width/2.25),samples,eye,target,fov,lighting,cars,merged,sc)
    finally:
        merged.close()

def sheet(cards,path):
    w,h,cols,margin,caption=360,160,4,6,32
    rows=(len(cards)+cols-1)//cols
    out=Image.new('RGB',((w+margin)*cols+margin,(h+caption+margin)*rows+margin),'#e5ecf0')
    pen=ImageDraw.Draw(out)
    font=ImageFont.truetype(TYPEFACE,15,index=2)
    for i,c in enumerate(cards):
        x,y=margin+i%cols*(w+margin),margin+i//cols*(h+caption+margin)
        with Image.open(ROOT/c['image']) as image:
            out.paste(image.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        pen.rectangle((x,y+h,x+w-1,y+h+caption-1),'white')
        pen.rectangle((x,y+h,x+6,y+h+caption-1),'#'+c['color'].lstrip('#'))
        pen.text((x+16,y+h+caption*.46),c['label']+'  '+c['model'],fill='#112c43',anchor='lm',font=font)
        pen.text((x+w-8,y+h+caption*.46),c['key'],fill='#596f80',anchor='rm',font=font)
    out.save(path,quality=93)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--width',type=int,default=1170)
    cli.add_argument('--samples',type=int,default=8)
    cli.add_argument('--only',nargs='+')
    cli.add_argument('--sheet',type=Path)
    cli.add_argument('--sheet-only',action='store_true')
    cli.add_argument('--renderer',type=Path,help='Optional existing preview_render executable')
    args=cli.parse_args()
    os.environ.setdefault('OMP_NUM_THREADS','2')
    cards=json.loads((ROOT/'gallery/catalog.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
    if args.only:
        missing=set(args.only)-{c['key'] for c in cards}
        if missing: cli.error('Unknown keys: '+', '.join(sorted(missing)))
    if not args.sheet_only:
        data=json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text('utf8'))
        vehicles={v['id']:v for v in data['vehicles']}
        with TemporaryDirectory() as tmp:
            renderer=args.renderer or Path(tmp)/'renderer'
            if not args.renderer:
                subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-std=c++17',
                                Path(__file__).with_name('preview_render.cpp'),'-o',renderer],check=True)
            for i,c in enumerate(cards,1):
                if args.only and c['key'] not in args.only: continue
                shot=frame(vehicles,c,renderer,args.width,args.samples)
                shot.save(ROOT/c['image'],quality=95,subsampling=0,optimize=True)
                print(f"{i}/{len(cards)}  {c['key']}",flush=True)
    if args.sheet:
        sheet(cards,args.sheet)


if __name__=='__main__':
    main()
