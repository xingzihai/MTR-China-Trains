"""Rebuild the 39 sets of UHD labels, including the 132 frames with split-screen door controls."""
import csv,sys
from pathlib import Path
import cards as b
sys.path.insert(0,str(b.edit/'motion'))
from typography import basis
from PIL import Image
from PIL import ImageFont
import skia as sk
dest=Path('words');dest.mkdir(exist_ok=True)
ref=Path(__file__).resolve().parents[1]/'old'
labels=list(csv.DictReader(open(ref/'cards/words/labels.tsv'),delimiter='\t'))
shots=list(csv.DictReader(open(ref/'shots.tsv'),delimiter='\t'))
c=b.prepare()
station=c.station
c.station=lambda ver,k:Image.new('RGBA',(868,172)) if 50<=int(b.ledger[k][0])<=82 else station(ver,k)
def separate(label,sub,row,t):
 layer=sk.Surface(3840,2160)
 c.cv=cv=layer.getCanvas();cv.clear(0);cv.scale(2,2)
 c.shade(0,212,.58,0)
 cv.save();cv.clipRect(sk.Rect.MakeLTRB(0,744,1010,1080))
 c.shade(744,1080,0,.78)
 cv.restore()
 for j,colour in enumerate(('FF6637',c.white,'56F6FF')):c.shape(76+11.8*j,64,8,26,13,colour)
 c.text('MTR',145,91,36,3,c.white,0)
 c.text('中国列车',256,89,29)
 c.text('powered by xingzihai',1841,89,24,1,c.white,-.092,1,.95,True)
 def fit(s,x,y,h,w,col,slant):
  cv.save();cv.translate(x,y);cv.scale(min(1.,w/c.font(0,h,slant).measureText(s)),1.)
  c.text(s,0,0,h,0,col,slant,0,1,True);cv.restore()
 fit(label,74,936,66,608,c.white,-.105)
 fit(sub,79,995,32,606,'D9E7FA',-.055)
 c.text(row['speed_kmh'],873,985,149,2,c.white,-.18,1,1,True)
 c.text('km/h',997,982,37,3,'56F6FF',-.03,1,1,True)
 c.text(t,1002,927,27,0,c.white,-.12,1,1,True)
 return Image.fromarray(layer.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kUnpremul_AlphaType))
def save(name,im,r):
 for x,y,badge in b.badges.layers(r,170):im.alpha_composite(badge,(x,y))
 b.save(im,str(dest/(name+f"{int(r['beat']):03d}.png")))
for i,r in enumerate(b.rows['all']):
 if shots[i]['render']!='scaled':continue
 n=i+1;k=r['key']
 name=labels[i]['label'] if n<170 else '上海  磁浮示范线'
 c.names[k]=(name,r['model']);c.ledger[k][6]=basis(r['speed_type'])
 if n<69 or n>=74:save('full',c.namecard('all',i),r)
 if 69<=n<=74:save('split',separate(name,r['model'],r,c.ledger[k][6]),r)
 print(n,name,flush=True)
