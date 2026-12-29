"""Render a six-view interior plate straight from the built China Rail MTR pack."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFont

from preview import ROOT, Scenery, draw, landscape, obj, resource, tracks, train

# Keys are the actual vehicle IDs without cn_. Camera coordinates are given
# relative to the centre of the selected vehicle. Show the adjacent carriage
# through an open gangway so the aisles continue as they would in a consist.
VIEWS = [
    (('cr400bf_head','cr400bf_mid'), 0, 'CR400BF', '商务座与一等座', '#b37b21',
     (.204,2.409,2.787), (-.195,1.983,-.256), 85),
    (('crh6a_fold','crh6a_mid'), 1, 'CRH6A', '城际二等座', '#176ba3',
     (.025,2.30,-4.08), (-.134,2.238,-1.04), 89),
    (('crh2e_sleep',), 0, 'CRH2E-2121', '四人软卧包间', '#335fa1',
     (.743,2.159,.96), (-1.2,2.0,.96), 84),
    (('crh2eng_sleep_up','crh2eng_sleep'), 1, 'CRH2E-2463', '纵向动卧', '#335fa1',
     (-.294,2.118,-.187), (.56,1.98,.49), 101),
    (('25b_mid','25b_tail'), 0, 'YZ25B', '非空调硬座', '#166246',
     (.052,2.31,5.21), (-.08,2.16,1.39), 85),
    (('ca25g','yw25g'), 0, 'CA25G', '普速餐车', '#166246',
     (.08,2.37,8.22), (-.225,2.003,4.82), 88)
]

def cabin(vehicles, renderer, w, h, samples, view):
    keys, index, _, _, _, eye, target, lens = view
    scene = Scenery(1)
    tracks(scene,False)
    landscape(scene,False)
    sky = ((.82,.71,.31), (219,239,251), (94,161,227), (.43,.38,.35))
    cars, atlas = train(vehicles, keys)
    lengths = [vehicles['cn_'+key]['length'] for key in keys]
    cars[:,2:15:5] += sum(lengths[:index])+lengths[index]/2
    obj.cache_clear()
    try:
        return draw(renderer,w,h,samples,eye,target,lens,sky,cars,atlas,scene)
    finally:
        atlas.close()

def render_plate(vehicles, renderer, width, samples):
    navy, ink, muted = '#073367','#142a44','#455c74'
    font_dir = Path('/usr/share/fonts')
    def s(n):
        return round(n*width/2048)
    def han(size):
        return ImageFont.truetype(str(font_dir/'opentype/noto/NotoSansCJK-Bold.ttc'),s(size),index=2)
    def latin(size):
        return ImageFont.truetype(str(font_dir/'truetype/dejavu/DejaVuSansCondensed-Bold.ttf'),s(size))
    margin, gap, top = s(34), s(24), s(138)
    w = (width-margin*2-gap)//2
    h = round(w*.578)
    caption = s(88)
    height = top + 3*(h+caption)+gap*2+margin
    result = Image.new('RGB',(width,height),'#edf2f6')
    d = ImageDraw.Draw(result)
    d.rectangle((0,0,width,s(103)),navy)
    d.rectangle((0,s(103),width,s(108)),'#f2bc37')
    d.text((margin,s(49)),'中国铁路  /  列车内饰',font=han(46),anchor='lm',fill='white')
    d.text((width-margin,s(49)),'MTR 4    ·    模型离线渲染',font=han(30),anchor='rm',fill='#dbeafb')
    for i,view in enumerate(VIEWS):
        _, _, series, name, paint, *_ = view
        print('Rendering',series,flush=True)
        x = margin + (i%2)*(w+gap)
        y = top + (i//2)*(h+caption+gap)
        frame = cabin(vehicles,renderer,w,h,samples,view)
        key=view[0][view[1]]
        frame.save(ROOT/'gallery'/('inside_'+key+'.jpg'),quality=96,subsampling=0)
        result.paste(frame,(x,y))
        d.rectangle((x,y+h,x+w-1,y+h+caption-1),'white')
        cy = y+h+caption//2
        d.rectangle((x+s(25),cy-s(19),x+s(33),cy+s(19)),paint)
        d.text((x+s(53),cy-s(3)),name,font=han(34),anchor='lm',fill=ink)
        d.text((x+w-s(26),cy),series,font=latin(33),anchor='rm',fill=muted)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--width',type=int,default=2048)
    parser.add_argument('--samples',type=int,default=32)
    parser.add_argument('--renderer',type=Path)
    parser.add_argument('--output',type=Path,default=ROOT/'interior.png')
    args = parser.parse_args()
    os.environ.setdefault('OMP_NUM_THREADS','2')
    data = json.loads(resource('mtr:mtr_custom_resources.json').read_text('utf8'))
    vehicles = {v['id']:v for v in data['vehicles']}
    with tempfile.TemporaryDirectory() as tmp:
        renderer = args.renderer or Path(tmp)/'renderer'
        if not args.renderer:
            subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-std=c++17',
                        Path(__file__).with_name('preview_render.cpp'),'-o',renderer],check=True)
        render_plate(vehicles,renderer,args.width,args.samples).save(args.output)
    print(args.output)

if __name__ == '__main__':
    main()
