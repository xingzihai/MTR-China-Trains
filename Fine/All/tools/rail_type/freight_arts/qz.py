# SPDX-License-Identifier: AGPL-3.0-only
"""Qinghai-Tibet RW25T passenger stencils, redrawn from an oblique side view.
https://commons.wikimedia.org/wiki/File:Qinghai-Tibet_Railway_Carriage_-_14071078177.jpg

Only the two class inscriptions are used. Perspective foreshortening was
estimated from the three Chinese character cells. The small Latin and
Chinese strokes have been optically regularised. No serial or font files.
"""
from io import BytesIO

import cairosvg
from PIL import Image


def _mask(body, width, height, ink):
    w=round(width*height/100)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 100">{body}</svg>'
    data=cairosvg.svg2png(bytestring=svg.encode(),output_width=w*3,output_height=height*3)
    with Image.open(BytesIO(data)) as pic:
        a=pic.convert('RGBA').getchannel('A')
        a=a.crop(a.getbbox()).resize((w,height),Image.Resampling.LANCZOS)
    im=Image.new('RGBA',(w,height),ink)
    im.putalpha(a)
    return im


# The R has a turned-out foot, the W a narrow notch on either side.
_R='''M0 0H49Q79 0 79 28Q79 46 66 51Q77 55 77 73
       C77 91 78 95 83 100H58Q55 94 55 76Q55 60 44 60H22V100H0Z
       M22 18V43H46Q57 43 57 30Q57 18 45 18Z'''


def draw(ink='#f7ca25',height=220):
    return _mask(f'''<path fill-rule="evenodd" d="{_R}
        M92 0H115L131 69L144 0H168L184 69L196 0H220L195 100H173
        L156 32L141 100H118Z
        M232 73C232 53 264 53 264 72
        C264 82 247 88 245 93H264V100H231
        C231 85 255 79 255 71C255 63 241 63 241 73Z
        M278 58H304V65H285L283 73
        C292 68 306 72 306 85C306 105 273 106 273 88H282
        C282 96 297 96 297 85C297 76 285 76 282 81H274Z
        M313 58H349V65H336V100H326V65H313Z"/>''',349,height,ink)


def kind(ink='#f7ca25',height=220):
    cjk='''<g fill="none" stroke="#000" stroke-width="6.15" stroke-linejoin="miter">
    <path d="M22 13H56M37 2L26 33H54M42 21V62M21 52L56 42
             M67 1L57 27M62 17H82L78 29M68 24Q68 50 50 60
             M68 32Q70 48 83 60
             M144 8H110V56H145M127 8V24M110 24H140V40H110M127 40V56
             M151 1V63M151 18Q162 25 166 37
             M190 12H247M217 1L198 35H244M224 20V63M189 49H248"/>
    </g>'''
    latin=f'''<g transform="translate(1 74) scale(.253 .26)">
    <path fill-rule="evenodd" d="{_R}
    M109 0H131V61Q131 82 150 82Q169 82 169 61V0H191V64
    Q191 100 150 100Q109 100 109 64Z
    M212 100L246 0H271L306 100H282L276 80H241L235 100Z
    M247 62H270L258 24Z
    M326 100V0H347L389 65V0H409V100H387L346 36V100Z
    M429 0H451L466 68L481 0H502L517 68L532 0H554L529 100H508L491 31L476 100H454Z
    M575 50Q575 0 619 0Q663 0 663 50Q663 100 619 100Q575 100 575 50Z
    M597 50Q597 82 619 82Q641 82 641 50Q641 18 619 18Q597 18 597 50Z
    M770 36H748C745 10 707 7 707 50C707 91 745 90 748 65H770
    C767 112 685 117 685 50C685 -17 767 -12 770 36Z
    M794 0H816V39H853V0H875V100H853V58H816V100H794Z
    M901 0H975V18H923V39H971V57H923V82H977V100H901Z"/>
    </g>'''
    return _mask(cjk+latin,249,height,ink)
