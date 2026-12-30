# SPDX-License-Identifier: AGPL-3.0-only
"""Photo-traced Changchun badge geometry, and typeset route/vehicle labels.
Run manually to regenerate both strips. Requires Pillow, Noto CJK and DejaVu."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
S=4
def reset(w,x):
 global strip,start,p
 strip=Image.new('RGB',(w*S,96*S),'#1e3635')
 start=x
 p=ImageDraw.Draw(strip)
def save(k):
 strip.resize((strip.width//S,96), Image.Resampling.LANCZOS).save(Path(__file__).parent/f'fleet{k}.png')
def box(x,y,X,Y):return ((x-start)*S,y*S,(X-start)*S,Y*S)
def label(text,b,color,font='sc'):
 x,y,X,Y=box(*b)
 if font=='din':
  ff=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf',230)
 else:ff=ImageFont.truetype('/usr/share/fonts/opentype/noto/'+('NotoSerifCJK-Regular.ttc' if font=='serif' else 'NotoSansCJK-Bold.ttc'),230,index=2)
 l,t,r,b=ff.getbbox(text)
 mask=Image.new('L',(r-l,b-t));ImageDraw.Draw(mask).text((-l,-t),text,fill=255,font=ff)
 strip.paste(color,(x,y,X,Y),mask.resize((X-x,Y-y),Image.Resampling.LANCZOS))
def triangle(x,y,r,ink,bar):
 # Side photograph CC55.webp: gently concave lower edge, separate grey bar.
 def pt(u,v):return ((x-start+u*r)*S,(y+v*r)*S)
 p.polygon([pt(0,-.78),pt(.69,.48),pt(.35,.42),pt(0,.4),pt(-.35,.42),pt(-.69,.48)],ink)
 p.rectangle([pt(-.69,.57),pt(.69,.68)],bar)
reset(512,1792)
p.rectangle(box(1792,0,1880,95),'#f2f2eb')
p.ellipse(box(1796,8,1876,88),'#edf4fa',outline='#74a7cb',width=3*S)
triangle(1836,48,38,'#ad1922','#646668')
p.rectangle(box(1884,0,1966,95),'#eeefed')
triangle(1925,48,40,'#a81221','#585759')
p.rectangle(box(1970,0,2165,95),'#de8032')
label('QT003',(1993,26,2142,70),'#321d19','din')
p.rectangle(box(2169,0,2303,95),'#eeefed')
label('长春公共',(2176,6,2296,40),'#262927','serif')
label('交通集团',(2176,54,2296,88),'#262927','serif')
save(5)
reset(640,1024)
p.rectangle(box(1024,0,1116,95),'#f9dfac')
p.ellipse(box(1029,7,1111,89),'#f9dfac',outline='#693e21',width=4*S)
triangle(1070,48,35,'#842313','#482a18')
p.rectangle(box(1122,0,1330,95),'#152224')
label('G54',(1163,17,1288,79),'#ff744b','din')
p.rectangle(box(1335,0,1658,95),'#174033')
label('54路有轨电车',(1349,9,1642,38),'#ea945e')
label('文旅专列',(1349,44,1642,86),'#f8efda')
save(6)
