"""Printed decals and brushed plates for existing vehicle UV islands."""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from . import legacy_marks, builders, metro_marks, rail_marks, urban_marks

MAKERS = {**builders.MAKERS, **rail_marks.MAKERS,
          'power':'中车株洲电力机车', 'cr200j':'中车南京浦镇车辆'}
TRAD = {'tp301','tp381','tyexp','tyloc','tcgreen','khred','khlrt','tpbr','hkt2','hkm','hkq',
        'temu1000','emu3000','tw700t','dhlrt'}
L = Image.Resampling.LANCZOS
COLOURS = {'kh':'005296','heb':'e60012','sh':'e31925','gz':'be1120','bj':'004a9d','hk':'b6293c','sz':'00a051',
           'hz':'bb203f','nj':'d8261a','tp':'017ab1','cq':'105b92','cd':'0066a5',
           'bjmtr':'b82339','su':'0065a7','ty':'5a3980','wh':'174889',
           'rail':'243e58','tra':'0d3868','tw700t':'db5a19','smt':'00608d',
           'csm':'c4273c','lr1':'b6293c','lr5':'b6293c','tpbr':'017ab1'}

@lru_cache(None)
def font(which):
    if which in ('din','italic'):
        end='Oblique' if which=='italic' else ''
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold'+end+'.ttf',144)
    kind='Serif' if which=='serif' else 'Sans'
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto'+kind+'CJK-Bold.ttc',144,
                              index=3 if which=='tc' else 2)

def typefit(im,rect,s,ink,kind='sc',stretch=1.14):
    if not s:return
    f=font(kind)
    a,b,c,d=f.getbbox(s)
    mask=Image.new('L',(c-a+6,d-b+6))
    ImageDraw.Draw(mask).text((3-a,3-b),s,255,font=f)
    mask=mask.crop(mask.getbbox())
    x,y,r,b=map(round,rect)
    w=min(r-x,round(mask.width*(b-y)/mask.height*stretch))
    h=min(b-y,round(mask.height*w/mask.width*1.34))
    mask=mask.resize((w,h),L)
    im.paste(ink,(x+(r-x-w)//2,y+(b-y-h)//2,x+(r-x-w)//2+w,y+(b-y-h)//2+h),mask)

@lru_cache(160)
def symbol(key,color):
    for source in (metro_marks,rail_marks,urban_marks,legacy_marks):
        pic=source.mark(key,color.lstrip('#'),384)
        if pic is not None:
            return pic.crop(pic.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox())

def stamp(im,art,rect):
    x,y,r,b=map(round,rect)
    scale=min((r-x)/art.width,(b-y)/art.height)
    w,h=round(art.width*scale),round(art.height*scale)
    logo=art.resize((w,h),L)
    im.paste(logo,((x+r-w)//2,(y+b-h)//2),logo)

def print_panel(tile,key,title,icon,aspect,paint=None,size=None):
    """Paint in physical proportions, then precompensate for OBJ UV stretch."""
    grey=lambda c:.21*c[0]+.72*c[1]+.07*c[2]
    colors=sorted(tile.convert('RGB').getcolors(tile.width*tile.height),reverse=True)
    bg=tile.getpixel((2,2))[:3]
    if colors[0][1]!=bg and colors[1][1]!=bg:bg=colors[0][1]
    ink=next((c for n,c in colors if abs(grey(c)-grey(bg))>78), (22,39,54) if grey(bg)>137 else (251,251,244))
    pale=grey(bg)>150
    family=metro_marks.BY_KEY.get(icon,icon)
    if icon in ('temu1000','temu2000','emu800','emu900','emu3000'):family='tra'
    hue=COLOURS.get(family) if pale else None
    if icon=='cr':hue='173860' if pale else 'f5f6f4'
    if icon=='gy1':hue='ffffff'
    if icon=='crh':hue='133563' if pale else 'f4f7fc'
    if icon in ('lr1','lr5','hkq','hkm'):hue='b6293c'
    if icon=='cq1':hue='006738'
    if icon=='crh' and paint and grey(paint)>160:
        hue='163968'
        ink=(22,57,104)
    if icon=='gy1':ink=(252,253,247)
    if icon=='hkm':ink=(250,250,248)
    if icon=='hkq':ink=(24,48,68)
    color=hue or '%02x%02x%02x'%ink
    h=288
    w=round(h*aspect)
    im=Image.new('RGB',(w,h),tuple(paint or bg))
    colour=urban_marks.colour_mark(icon,384)
    art=symbol(icon,color) if colour is None else colour.crop(
        colour.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox())
    if not title and icon in ('cq2','cq2n','cq3'):
        stamp(im,symbol(icon,'107247' if icon=='cq2n' else '155792'),(6,4,w-6,h-4))
    elif not title:
        stamp(im,art,(8,16,w-8,h-16))
    elif icon=='wht':
        stamp(im,art,(24,32,273,258))
        typefit(im,(302,17,w-42,185),'光 谷 交 通','#fcfdfd','sc',1.32)
        typefit(im,(305,210,w-40,270),'Optics Valley Traffic Company','#f2faff','din',1.32)
    elif icon=='hkt2':
        stamp(im,art,(w*.47,7,w*.57,h-7))
        typefit(im,(10,30,w*.46,h-30),'ESTABLISHED',ink,'serif')
        typefit(im,(w*.58,30,w-10,h-30),'IN 1904',ink,'serif')
    else:
        narrow=title.isascii()
        kind='din' if narrow else 'tc' if key in TRAD else 'sc'
        border=round(h*.075)
        left=border
        if art:
            wide=icon in ('cq2','cq2n','cq3')
            width=min(w*(.49 if wide else .38),round(art.width/ art.height*(h-26)))
            if wide:
                art=symbol(icon,'107247' if icon=='cq2n' else '155792')
                ImageDraw.Draw(im).ellipse((left,10,left+width,h-10),'#ffffff')
                stamp(im,art,(left+width*.10,51,left+width*.9,h-51))
            else:
                stamp(im,art,(left,13,left+width,h-13))
            left+=width+round(h*.12)
        if title in ('中国铁路','青藏铁路','臺鐵','上海磁浮') and art:
            # Keep short operator signatures together, even on a long island.
            advance=round(h*(1.02*len(title)+.06))
            if w-left>advance:
                shift=(w-left-advance)//2
                im=im.transform(im.size,Image.Transform.AFFINE,(1,0,-shift,0,1,0),fillcolor=tuple(paint or bg))
                left+=shift
                border+=shift
        y=38 if not narrow else 34
        typefit(im,(left,y,w-border,h-y),title,ink,kind,1.18)
    return im.resize(size or tile.size,L).convert('RGBA'),bool(art)

def shoulder(k):
    color={'cr400bfc':'3971bf','cr300af':'8eb9f0','cr300bf':'93bde7'}.get(k,'d3dadf')
    ink='#f6f8fa' if k=='cr400bfc' else '#1f2c38'
    im=Image.new('RGB',(1560,240),'#'+color)
    for i,ch in enumerate('复兴号'):
        x=175+426*i
        typefit(im,(x,6,x+383,233),ch,ink,'serif',1.42)
    return im.resize((528,82),L).convert('RGBA')

def plate(key,number,old=None,size=(262,91)):
    """Brushed aluminium, etched split rule, recessed fasteners and credit rail."""
    w,h=1048,364
    y,x=np.mgrid[0:h,0:w]
    tint=192+26*np.cos(x*.008+y*.003)+10*np.sin(x*.016+y*.003)
    tint+=np.random.default_rng(82).normal(0,6,(h,1))
    im=Image.fromarray((tint[...,None]+np.array([-7,0,3])).clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,w-1,h-1),outline='#36454c',width=10)
    d.rectangle((10,10,w-11,h-11),outline='#eff2ee',width=4)
    d.rectangle((16,265,1031,347),'#233842')
    d.line((65,138,981,138),'#46575c',4)
    d.line((65,142,981,142),'#e1ecea',3)
    dark='#102731'
    name=MAKERS.get(key,'')
    for suffix in ('股份有限公司','有限责任公司','有限公司'):
        name=name.removesuffix(suffix)
    left=65
    if name.startswith('中车'):
        stamp(im,symbol('crrc','aa152a'),(74,24,176,126))
        left=199
    elif name.startswith(('北车','南车')):
        csr=name.startswith('南车')
        stamp(im,symbol('csr' if csr else 'cnr','native'),(65,31,338,126))
        left=362
    elif key=='khlrt':
        d.rounded_rectangle((63,28,271,125),12,fill='#b21c2d')
        stamp(im,symbol(key,'ffffff'),(81,42,252,111))
        left=296
    if name:
        typefit(im,(left,32,982,123),name,dark,'tc' if key in TRAD else 'sc')
    else:
        typefit(im,(65,39,983,119),'车辆型号' if key in ('25b','25g','25k','25t','qz25t','p70','nx70','gq70','x70','c70') else '车辆编号',dark)
    if old and not number:
        # Original series/serial text only. Keep exact leading zeroes and delimiters.
        src=old.crop((14,4,248,42)).convert('L').point(lambda v:max(0,min(255,(v-55)*1.42)))
        src=src.crop(src.point(lambda v:255 if v>120 else 0).getbbox())
        ww=min(863,round(src.width*88/src.height))
        im.paste(dark,((w-ww)//2,159,(w-ww)//2+ww,247),src.resize((ww,88),L))
    else:
        typefit(im,(66,156,982,247),number,dark,'din' if number.isascii() else 'sc')
    typefit(im,(58,279,990,334),'powered by xingzihai','#eaf0ec','din')
    for a in (36,1012):
        for b in (57,306):
            d.ellipse((a-17,b-17,a+17,b+17),'#162835')
            d.ellipse((a-12,b-13,a+12,b+11),'#dce7ea')
            d.line((a-8,b+4,a+8,b-6),'#445865',5)
    return im.resize(size,L).convert('RGBA')
