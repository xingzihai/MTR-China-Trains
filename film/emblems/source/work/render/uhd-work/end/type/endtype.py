# SPDX-License-Identifier: AGPL-3.0-only
"""Prism end card, rendered as vectors at twice the original working scale.
The scene input is full-resolution RGB, with the top scanline first.
"""
import functools
import numpy as np
import skia as sk
from PIL import Image
W,H=1920,1080

F='#F8FAFF';black='#02060F';coral='#FF5534';yellow='#E7FF4C';aqua='#66FCFF'
clamp=lambda t:max(0,min(1,t))
def smooth(t):t=clamp(t);return t*t*(3-2*t)
def ccol(c,a=1):return (round(255*clamp(a))<<24)|int(c[1:],16)
def paint(c,a=1):return sk.Paint(AntiAlias=True,Color=ccol(c,a))
def box(x,y,w,h,c,a=1):cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),paint(c,a))
def quad(x,y,w,h,slant,col,alpha=1):
 p=sk.Path();p.moveTo(x+slant,y);p.lineTo(x+w+slant,y);p.lineTo(x+w,y+h);p.lineTo(x,y+h);p.close();cv.drawPath(p,paint(col,alpha))
def shade(x,y,w,h,cc,a,b):
 p=sk.Paint(Shader=sk.GradientShader.MakeLinear([(x,y),(x,y+h)],[ccol(cc,a),ccol(cc,b)]))
 cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),p)
@functools.lru_cache(None)
def tf(index):
 return sk.Typeface.MakeFromFile(['/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-BoldOblique.ttf'][index],2 if not index else 0)
@functools.lru_cache(255)
def font(size,typ,slope):return sk.Font(tf(typ),size,1,slope)
def txt(word,x,y,size,cc=F,a=1,typ=0,slope=0,align=0,mw=0,shadow=False):
 ft=font(size,typ,slope)
 width=ft.measureText(word)
 if mw and width>mw:
  ft=font(int(size*mw/width),typ,slope);width=ft.measureText(word)
 x=x-width*align
 if shadow:cv.drawString(word,x+2,y+6,ft,paint(black,a*.7))
 cv.drawString(word,x,y,ft,paint(cc,a))
 return width

def gradient(x,y,x2,y2,colors,positions=None,blend=sk.BlendMode.kSrcOver):
 return sk.Paint(Shader=sk.GradientShader.MakeLinear([(x,y),(x2,y2)],[ccol(c,a) for c,a in colors],positions),BlendMode=blend)

ICE='#56F6FF';APR='#FF6637';PAPER='#F5F9FD';SHADE='#020813';LIME='#E2FF74'

def tag(x,y,h,a=1):
 for j in range(3):
  quad(x+h*(j-1)*.45,y,h*.31,h,h*.50,[APR,PAPER,ICE][j],a)

def wordmark(x,y,h,a=1,swoop=0):
 # The cut in both glyphs follows a strip of reflected light along the body.
 cv.save();cv.translate(x,y);cv.scale(h/200,h/200)
 for lo,hi,shift in ((-198,-65,5),(-65,-50,-6),(-50,34,-1)):
  cv.save()
  cv.clipRect(sk.Rect.MakeLTRB(-200,lo,560,hi))
  cv.translate(shift*swoop,0)
  cv.scale(1.16,1)
  for xx,cc in ((-6,APR),(6,ICE),(0,PAPER)):
   txt('轨变',xx,0,200,cc,a*(1 if not xx else .81),0,-.207)
  cv.restore()
 cv.restore()

def finale(q,n):
 a=smooth(q/15)
 cv.drawRect(sk.Rect.MakeWH(W,H),gradient(0,0,1388,0,[(SHADE,.87*a),(SHADE,.72*a),(SHADE,.39*a),(SHADE,0)],[0,.39,.685,1]))
 shade(0,0,W,152,SHADE,.37*a,0)
 shade(0,804,W,276,SHADE,0,.51*a)
 cv.save();cv.translate(96-124*(1-a),0)
 tag(18,193,38,a)
 txt('MTR',96,233,54,PAPER,a,3)
 txt('中国列车追加包',254,229,45,PAPER,a,0,-.09)
 wordmark(3,506,219,a,1+11*(1-a))
 quad(554,344,7,169,33,APR,a)
 txt('万象',631,471,102,PAPER,a,0,-.17)
 txt('170 款编组',6,672,61,PAPER,a,0,-.11)
 quad(347,624,6,47,11,ICE,a)
 txt('开源免费',396,672,60,PAPER,a,0,-.108)
 txt('github.com/xingzihai/MTR-China-Trains',9,756,42,ICE,a,2,0,0,976,True)
 txt('powered by xingzihai',6,914,30,PAPER,a,1,-.09)
 txt('追加包模型离线渲染',6,961,25,PAPER,a*.86,0)
 cv.restore()
 if q>n-14:box(0,0,W,H,SHADE,.9*smooth((q-n+14)/14))

from pathlib import Path
import os,ctypes as ct,subprocess as sp,tempfile

@functools.lru_cache(maxsize=1)
def _native():
    src=Path(__file__).resolve().with_name('blend.cpp')
    if not src.exists():return None
    try:
        with tempfile.TemporaryDirectory(dir=src.parent) as td:
            so=Path(td)/'endtype.so'
            sp.run(['g++','-std=c++17','-O3','-fPIC','-mssse3','-shared',str(src),'-o',str(so)],check=True)
            blend=ct.CDLL(str(so)).render24
            blend.argtypes=[ct.c_void_p]*3
            blend.restype=None
            return blend
    except (OSError,sp.CalledProcessError):
        return None

@functools.lru_cache(maxsize=1)
def _graphic(index):
    global cv
    pix=np.zeros((2160,3840,4),dtype='u1')
    info=sk.ImageInfo.Make(3840,2160,sk.ColorType.kRGBA_8888_ColorType,
                           sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,pix)
    cv=surface.getCanvas()
    cv.scale(2.,2.)
    finale(index-212,384-212)
    cv=None
    return pix

def apply(rgb,i):
    """Overlay the original 170-consist credit timing on an upright RGB24 frame."""
    if i<=212:return rgb
    if not (rgb.dtype==np.uint8 and rgb.shape==(2160,3840,3)):
        raise ValueError('Expected an upright UHD RGB24 frame')
    rgb=np.ascontiguousarray(rgb)
    # Text and light hold from frame 227 until the 13-frame final fade.
    pix=_graphic(227 if 227<=i<=370 else i)
    out=np.empty_like(rgb)
    blend=_native()
    if blend:
        blend(rgb.ctypes.data,pix.ctypes.data,out.ctypes.data)
    else:
        for y in range(0,2160,64):
            span=slice(y,y+64)
            m=pix[span]
            bg=rgb[span].astype('uint16')*(255-m[...,3:4])+128
            out[span]=m[...,:3]+((bg+(bg>>8))>>8)
    return out
