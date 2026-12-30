# SPDX-License-Identifier: AGPL-3.0-only
"""Rephotograph the original seven-road depot crane with the Precision vehicle roster.
Run from the MTR-China-Trains checkout. No source frames are composited here.
"""
from pathlib import Path
from math import *
import os,sys,ctypes as ct,csv,functools,time,subprocess as sp,json
import skia as sk
import numpy as np
from PIL import Image
import fastpng
import retime
cache=Path(__file__).resolve().parent
path=Path('Promo/Shift/source/depot.py').resolve()
os.environ.update(SHIFT_TMP=str(cache),YARD_TMP=str(cache))
os.environ.pop('MTR_PREVIEW_PACK',None)
src=path.read_text().split('def main():')[0]
def patch(a,b):
 global src
 assert a in src,a
 src=src.replace(a,b)
patch('W,H=1920,1080','W,H=3840,2160')
patch("ctx.gc_mode='auto'", """ctx.gc_mode='auto'
print(ctx.info['GL_RENDERER'])
assert 'Intel' in ctx.info['GL_RENDERER'] and 'llvmpipe' not in ctx.info['GL_RENDERER']
SAMPLES=4""")
patch('samples=0','samples=SAMPLES')
patch(' ai=i//24',' ai=int(i//24)')
# Precision sheets differ per train and display, not per section.
patch('@lru_cache(maxsize=11)','@lru_cache(maxsize=8)')
patch(""" t,atlas=m.train(vs,[x['id'] for x in c['formation'][:2]])""",""" ids=[x['id'] for x in c['formation'][:2]]
 t,atlas=m.train(vs,ids,card=c)
 first=vs[ids[0] if ids[0] in vs else 'cn_'+ids[0]]
 models=first['models'][0]
 evidence[k]=[section,k,ids[0],models['modelResource'],models['textureResource'],str(len(t)),str(atlas.size)]
 print("Vehicle",*evidence[k])""")
patch(' if section not in atlases:', ' if atlas:')
patch('  atlases[section]=tex', '  tex.anisotropy=16.')
patch('return atlases[section],geometry', 'return tex,geometry')
# Bloom retains the old width in screen space; glints are resolved in UHD.
patch('vec3 b=textureLod(raw,uv,4.)','vec3 b=textureLod(raw,uv,5.)')
patch('vec3 l=textureLod(raw,uv,6.)','vec3 l=textureLod(raw,uv,7.)')
patch('vec3 m=textureLod(raw,uv,2.)','vec3 m=textureLod(raw,uv,3.)')
patch('hdr.build_mipmaps(0,6)','hdr.build_mipmaps(0,7)')
patch("out=ctx.simple_framebuffer((W,H),components=4)","out=ctx.framebuffer([ctx.renderbuffer((W,H),4)])")
patch(' pixel=vec4(c,1.);\n}\n""")',' pixel=vec4(c.bgr,1.);\n}\n""")')
depot={'__file__':str(path),'__name__':'yardgeometry','evidence':{}}
exec(compile(src,str(path),'exec'),depot)
W,H=1920,1080
pix=np.empty((2160,3840,4),'u1')
info=sk.ImageInfo.Make(3840,2160,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType)
surf=sk.Surface.MakeRasterDirect(info,pix)
cv=surf.getCanvas()
cv.scale(2.,2.)
imptr=np.ctypeslib.ndpointer(dtype='u1',flags='C_CONTIGUOUS')
def section(file,a,b):
 s=Path('Promo/'+file).read_text()
 return s[s.index(a):s.index(b,s.index(a))]
exec(section('Velocity/source/cut.py',"F='#F8FAFF'","def mark("))
exec(section('Shift/source/finish.py',"def stroke(","def logo("))
exec(section('Shift/source/travel.py','def gradient(','def frame('))
exec(section('Shift/source/travel.py','def wipe(','r=np.random'))
travel=sys.modules[__name__]
with open('film/edit/170.tsv') as inp:
 records=list(csv.DictReader(inp,delimiter='\t'))
def detail(ver,n):return (records[49+(n-1176)//24]['key'],)
src=Path('Promo/Prism/Focus/source/yard').resolve()
raw=(src/'yard.py').read_text()
raw=raw[raw.index('y=Path(os.getenv'):raw.index(" stamp('all'")]
raw=raw[:raw.index("so=y/")]+"""so=y/'miniature4k.so'
"""+raw[raw.index("wall=ct.CDLL"):]
raw=raw.replace('(256,2144,4)','(512,4288,4)').replace('(256,976,4)','(512,1952,4)')
raw=raw.replace('pix[offset:]=a[:-offset]','pix[offset*2:]=a[:-offset*2]')
raw=raw.replace(' j=i//24',' j=int(i//24)')
exec(compile(raw,str(src/'yard.py'),'exec'))
assert roster==depot['roster']
def shoot():
 t=time.monotonic()
 selected=set(map(int,sys.argv[1:]))
 folders=cache/'frames'
 origin=retime.frame(1272)
 for idx,clock in retime.samples(1272,1656):
  if selected and idx not in selected:continue
  i=clock-1272
  slot=int(i//24)
  key=roster[slot]
  first=1272+24*slot
  j=idx+origin-retime.frame(first)
  count=retime.frame(first+24)-retime.frame(first)
  assert 0<=j<count
  dest=folders/key/f'{j:03d}.png'
  if dest.exists():continue
  dest.parent.mkdir(exist_ok=True,parents=True)
  capture=depot['frame'](i)
  process(i,np.frombuffer(capture,np.uint8).reshape((2160,3840,4))[::-1])
  if j in (0,count//2,count-1):
   print('Shot',i,key,round(time.monotonic()-t,2),flush=True)
  tmp=dest.with_suffix('.part')
  fastpng.save(tmp,pix[:,:,2::-1])
  tmp.replace(dest)
  if j in (0,count//2,count-1):
   for name,entry in depot['evidence'].items():
    (cache/(name+'.json')).write_text(json.dumps(entry,ensure_ascii=False))
 print("Time",round(time.monotonic()-t,2))
if __name__=='__main__':shoot()
