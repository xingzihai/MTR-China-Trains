"""Render an individual full-HD transparent train identification card."""
from schedule import *
import os,time,functools,math
import skia as sk
import numpy as np
from PIL import Image,ImageDraw,ImageFont
typefaces=[sk.Typeface.MakeFromFile(a,2 if i==0 else 0) for i,a in enumerate((
 '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
 '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
 '/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf',
 '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-BoldOblique.ttf'))]
dark='061426';white='F6F9FF'
def color(hex,alpha=1):return int(hex,16)+round(alpha*255)*16777216
def paint(c,a=1):return sk.Paint(Color=color(c,a),AntiAlias=True)
def shape(x,y,w,h,s,c,a=1):
 p=sk.Path();p.moveTo(x+s,y);p.lineTo(x+w+s,y);p.lineTo(x+w,y+h);p.lineTo(x,y+h);p.close();cv.drawPath(p,paint(c,a))
@functools.lru_cache(200)
def font(t,h,slant):return sk.Font(typefaces[t],h,1,slant)
def text(s,x,y,height,face=0,shade=white,slant=-.105,align=0,alpha=1,shadow=False):
 f=font(face,height,slant)
 x-=align*f.measureText(s)
 if shadow:cv.drawString(s,x+1,y+4,f,paint('000818',alpha*.62))
 cv.drawString(s,x,y,f,paint(shade,alpha))
def accent(v):return '56F6FF' if v<100 else 'E2FF74' if v<200 else 'FFB447' if v<310 else 'FF673E'
def counter(n,total,A):
 # Matches the graphic used on the elevated Shanghai maglev.
 shape(60,816,253,53,12,'030D1B')
 shape(60,816,4,53,12,A)
 for i in range(4):shape(80+23*i,849,17,5,2,A if i==n%4 else white,1 if i==n%4 else .45)
 text(f'{n+1:03}',177,858,34,2,white,-.135)
 text(' / '+str(total),229,858,22,1,white,-.11,alpha=.90)
@functools.lru_cache(250)
def station(ver,key):
 r=travel[key];site=r[7] if ver=='short' and r[7] else r[4]
 v=int(ledger[key][5]);cc='7FFFF0' if v<100 else 'DAFF91' if v<200 else 'FFC36F' if v<310 else 'FF8053'
 scl=3;img=Image.new('RGBA',(434*scl,86*scl));pen=ImageDraw.Draw(img)
 def line(y,c,w):pen.line((48,3*y,168,3*y),fill='#'+c,width=w*3)
 def disk(r,col):pen.ellipse(((44-r)*3,(46-r)*3,(44+r)*3,(46+r)*3),fill='#'+col)
 line(47,'0d1424b0',6);line(46,cc,3)
 disk(11,'081626e3');disk(9,cc);disk(5,'0f1b2c')
 ft=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',min(99,int(1020/len(site))),index=2)
 pen.text((210,141),site,font=ft,anchor='lm',fill='#f7fbff',stroke_width=15,stroke_fill='#070e1cc9')
 return img.resize((434,86),Image.Resampling.LANCZOS)
def small(ver,name,n,half):
 global cv
 panel=sk.Surface(704,88);cv=panel.getCanvas()
 cv.clear(0);cv.translate(-52,-800)
 k=fleet[ver][n];v=int(ledger[k][5])
 if name!='fly' or half<6:counter(n,numbers[ver],accent(v))
 raw=panel.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kUnpremul_AlphaType)
 out=Image.fromarray(raw)
 if name not in ('platform','yard','trace','fly'):out.alpha_composite(station(ver,k),(258,0))
 return out.tobytes()
def shade(y,Y,op1,op2):
 shader=sk.GradientShader.MakeLinear([(0,y),(0,Y)],[color('020813',op1),color('020813',op2)])
 cv.drawRect(sk.Rect.MakeLTRB(0,y,1920,Y),sk.Paint(Shader=shader))
@functools.lru_cache(10)
def namecard(ver,n):
 global cv
 k=fleet[ver][n];r=ledger[k];v=int(r[5]);A=accent(v)
 scene=sk.Surface(1920,1080);cv=scene.getCanvas();cv.clear(0)
 shade(0,212,.63,0);shade(735,1080,0,.9)
 for j,c in enumerate(('FF6637',white,'56F6FF')):shape(76+11.8*j,64,8,26,13,c)
 text('MTR',145,91,36,3,white,0)
 text('中国列车',256,89,29)
 text('powered by xingzihai',1841,89,24,1,white,-.092,1,.95,True)
 counter(n,numbers[ver],A)
 label,sub=names[k]
 text(label,74,942,75,shadow=True)
 text(sub,79,997,34,0,'D9E7FA',-.055,shadow=True)
 text(str(v),1647,983,203,2,white,-.18,1,1,True)
 shape(1667,876,6,107,22,A)
 text(r[6],1840,922,30,0,white,-.085,1,.97,True)
 text('km/h',1830,984,67,2,A,-.18,1,1,True)
 shape(1344,1009,495,3,1,white,.37)
 shape(1344,1008,v*1.15,5,2,A)
 shape(1339+v*1.15,1004,9,13,3,white)
 raw=scene.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kUnpremul_AlphaType)
 img=Image.fromarray(raw)
 img.alpha_composite(station(ver,k),(310,800))
 return img.tobytes()

def card(key, count=170):
    from badges import layers
    ver = {170:'all',64:'short'}[count]
    i = fleet[ver].index(key)
    result = Image.frombytes('RGBA', (1920,1080), namecard(ver,i))
    for x,y,badge in layers(rows[ver][i],count):
        result.alpha_composite(badge,(x,y))
    return result


if __name__ == '__main__':
    import argparse
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('key', help='vehicle ID in the edit table')
    arg.add_argument('--cut', type=int, choices=(64,170), default=170)
    arg.add_argument('-o','--out', type=Path, required=True)
    args=arg.parse_args()
    if args.key not in fleet['short' if args.cut==64 else 'all']:
        arg.error('No such key in this cut')
    image=card(args.key,args.cut)
    with args.out.open('xb') as out:
        image.save(out,format='PNG')
