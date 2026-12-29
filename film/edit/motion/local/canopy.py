from pathlib import Path
import skia as sk
import numpy as np
from math import sin
def sign():
 p=Path('Promo/Prism/Focus/source/platform/hall.py')
 data=p.read_text()
 ns={'sk':sk}
 exec(data[data.index('colour='):data.index('signs=[')],ns)
 ns.update(stext=['Tamsui'],lines=['R'],stops=['淡水'],colour=['D32E48'])
 return ns['material'](0)
plate=sign()
def add(raw,q):
 s=sk.Surface(690,200)
 c=s.getCanvas()
 c.clear(0);c.translate(5*q,-3+sin(.17*q)*3)
 c.skew(0,.047)
 c.drawImageRect(plate,sk.Rect.MakeXYWH(0,0,548,149),sk.SamplingOptions(sk.FilterMode.kLinear))
 rgb=np.frombuffer(raw,dtype='u1').reshape(1080,1920,3).copy()
 tile=rgb[::-1][:200,475:1165,:]
 over=s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
 tile[:]=np.minimum(255,over[:,:,:3]+tile.astype('f')*(1-over[:,:,3:]/255))
 return rgb.tobytes()
