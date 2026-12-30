#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Re-render original vector overlays at 2160p. Pass the repository root as argument.
Requires the MTR-China-Trains project, Noto CJK and the original Latin fonts.
Add "extra" as the second argument for 124 extra full-size standard cards.
Use "mini" "full" "extra" to generate all 294 files.
Run from the desired output directory, Python 3.12, Pillow, NumPy and skia-python.
"""
import os,sys,time,csv,inspect
from pathlib import Path
from PIL import Image
R=Path(sys.argv[1]).resolve()
edit=R/'film/edit'
source=R/'Promo/Prism/Island/source'
sys.path[:0]=[str(source),str(edit)]
import badges
from schedule import rows,ledger,travel,fleet
size=(3840,2160)
# Keep the actual artwork and typography from the release scripts, replacing
# just their output raster size. Render all badge vectors at 3x HD before 2x.
def adapted(module,fn,replacements):
    text=inspect.getsource(getattr(module,fn))
    for old,new in replacements:
        assert old in text,old
        text=text.replace(old,new)
    exec(compile(text,str(module.__file__)+':2160p','exec'),module.__dict__)
adapted(badges,'layers',[('yield x,y,im.resize((w,h)','yield 2*x,2*y,im.resize((2*w,2*h)')])
badges.SCALE=6
from functools import lru_cache
@lru_cache(maxsize=1)
def prepare():
    import compose
    assert all(compose.typefaces)
    adapted(compose,'station',[('img.resize((434,86)','img.resize((868,172)')])
    adapted(compose,'namecard',[
        ('@functools.lru_cache(10)','@functools.lru_cache(1)'),
        ('sk.Surface(1920,1080);cv=scene.getCanvas();cv.clear(0)','sk.Surface(3840,2160);cv=scene.getCanvas();cv.clear(0);cv.scale(2,2)'),
        ('(310,800)','(620,1600)'),
        ('counter(n,numbers[ver],A)','pass # covered by final rank counter'),
        ('return img.tobytes()','return img')
    ])
    return compose
def save(im,name):
    tmp=Path(name+'.part')
    im.save(tmp,'PNG',compress_level=2)
    tmp.replace(name)
def go(mode):
    start=time.monotonic();k=0
    assert mode in ('mini','full','extra')
    kind='mini' if mode=='mini' else 'full'
    if kind=='full':
        compose=prepare()
    for i,row in enumerate(rows['all']):
        beat=i+1; key=fleet['all'][i]
        assert beat==int(row['beat']) and key==row['key']
        if (row['clean']=='1') != (mode=='full'):continue
        if mode=='extra' and beat==170:continue
        if kind=='full':
            assert [row[c] for c in ['label','model','speed_kmh','speed_type']]==ledger[key][3:7], (key,row,ledger[key])
            assert row['stop']==travel[key][4],(key,row,travel[key])
            img=compose.namecard('all',i)
        else:
            img=Image.new('RGBA',size)
        for x,y,layer in badges.layers(row,170):
            img.alpha_composite(layer,(x,y))
        save(img,f'{kind}{beat:03d}.png')
        k+=1
        if k%10==0: print(mode,k,beat,round(time.monotonic()-start,2),flush=True)
    print(mode,'finished',k,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':
    for mode in sys.argv[2:] or ('mini','full'):go(mode)
