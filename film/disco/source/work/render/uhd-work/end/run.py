#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Render the complete table sequence. Execute from MTR-China-Trains root."""
from pathlib import Path
import os,sys,time
import numpy as np
from PIL import Image
home=Path(__file__).resolve().parent
sys.path[:0]=[str(home),str(home/'type')]
from mini import install
from endtype import apply
import fastpng
import retime
original=(Path.cwd()/'Promo/Prism/source/table.py').resolve()
os.environ.pop('MTR_PREVIEW_PACK',None)
os.environ['PRISM_TMP']=str(home)
os.environ.setdefault('TABLE_MSAA','4')
s=original.read_text().split('def render():')[0]
s=s.replace('W,H=1920,1080','W,H=3840,2160')
s=s.replace("ctx.gc_mode='auto'","ctx.gc_mode='auto'\nprint(ctx.info['GL_RENDERER'],flush=True)\nassert 'Intel' in ctx.info['GL_RENDERER']")
s=s.replace('f,roll=pose[-2:]','f,roll=pose[-2:]').replace('f+=43*kick','f=2*(f+43*kick)')
s=s.replace('.465/1920.,.465/1080.', '.465/3840.,.465/2160.')
s=s.replace('4./W','8./W').replace('4./H','8./H').replace('15./W','30./W').replace('15./H','30./H')
s=s.replace('img.build_mipmaps(0,4)','img.build_mipmaps();img.anisotropy=8.')
s=install(s)
s=s.replace("p.train(v,[q['id'] for q in spec['formation']])","p.train(v,[q['id'] for q in spec['formation']],card=spec)")
# Reject only the miniature cars entirely outside the image.
s=s.replace('   micro=sets[sid]', '''   local=vec+np.array([0.,2.2,0.])-eye
   depth=-np.dot(Z,local)
   if depth<-10. or abs(np.dot(X,local))>10.+(depth+10.)*W/(2*f) or abs(np.dot(Y,local))>10.+(depth+10.)*H/(2*f):continue
   micro=sets[sid]''')
assert 'deskVisible==0' in s and '3840,2160' in s
ns={'__name__':'table420','__file__':str(original)}
exec(compile(s,str(original),'exec'),ns)
draw=ns['draw']
def frame(i):
 if i==0:im=draw(i,True)
 elif i<17:
  orig=np.frombuffer(draw(i,True),dtype='u1').astype('u2')
  exact=np.frombuffer(draw(i),dtype='u1').astype('u2')
  m=round(ns['smooth'](i/17.)*255)
  im=((orig*(255-m)+exact*m)//255).astype('u1')
 else:im=draw(i)
 rgb=np.frombuffer(im,dtype='u1').reshape(2160,3840,3)[::-1].copy()
 if i>=212:rgb=apply(rgb,i)
 return rgb
if __name__=='__main__':
 first=time.monotonic()
 out=home/os.getenv('TABLE_DIR','frames');out.mkdir(exist_ok=True)
 selected=set(map(int,sys.argv[1:]))
 for idx,clock in retime.samples(4272,4656):
  if selected and idx not in selected:continue
  i=clock-4272
  dst=out/f'{idx:03d}.png'
  if dst.is_file():continue
  rgb=frame(i)
  temp=dst.with_suffix('.tmp')
  fastpng.save(temp,rgb)
  temp.replace(dst)
  print(idx,i,round(time.monotonic()-first,3),flush=True)
