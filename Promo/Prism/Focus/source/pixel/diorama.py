"""Render the voxel interlude as a 384×216 integer 5× projection to 1080p."""
import os,sys
from pathlib import Path
os.environ['TRIAL_TMP']='/tmp/pfocus/pixel'
import district as d
import numpy as np
from PIL import Image
import subprocess as sp
from prism import pix, spare, stamp, smooth,save
import draft
from arcworld import Stage
from random import Random
from math import *
stage=Path(os.environ['TRIAL_TMP'])
world=Stage()
# A close voxel canopy wipes across the extreme foreground at entry and exit.
d.nearTree=Image.fromarray(world.shot('boom',12,False)[0]).crop((97,0,287,200))

def sky(k):
    hue={'bjy':(234,118,140),'sjt':(241,118,125),'gzh':(200,82,173),'szlh':(153,126,201),
        'cd3':(223,118,159),'sh2':(207,99,169),'wu2':(225,117,143),'gz5':(230,106,139)}[k]
    c=d.stepgradient(d.y,[(0,'191955'),(16,'303387'),(40,'7552bc'),(67,hue),(97,'ffad69'),(120,'ffea9a'),(216,'5b3485')],3)
    x={'bjy':103,'sjt':78,'gzh':83,'szlh':312,'gz5':315,'wu2':162,'sh2':78,'cd3':303}[k]
    dist=np.maximum(abs(d.x-x),abs(d.y-54))
    c+=1/(1+(dist[:,:,None]/48)**3)*d.rgb('85391d')
    c=np.where(((dist<15)&((d.Y%5!=0)|(d.Y<62)))[:,:,None],d.stepgradient(d.y,[(35,'fffddd'),(61,'fffcbc'),(87,'ffc473')],2),c)
    return Image.fromarray(d.byte(c))
def render(scene,v,i):
    short=v=='short'
    k=d.keys[v][i//24]
    bg=scene.copy()
    pen=d.g(bg)
    r=Random(225)
    for j in range(39):
        px=(r.randrange(384)+i//18)%384;py=r.randrange(45)
        d.dot(pen,px,py,r.choice(['86acf6','ffffdf','a681e4']))
        ph=(i+j*16)%71
        if ph<8:d.glint(pen,px,py,2-abs(ph-4)//3,'ffe5c2','db77c9')
    for j in range(2):
        xx=316-3*i+j*69;yy=-8+j*21+round(.64*i)
        d.line(pen,xx,yy,xx+61,yy-13,'a692fe')
        d.line(pen,xx,yy,xx+26,yy-6,'ffc79e')
        d.line(pen,xx,yy,xx+10,yy-2,'fffacb')
        d.glint(pen,xx,yy,2,'fffeef','ffc99f')
    body,mirror=world.shot(k,i,short)
    base=np.asarray(bg).copy()
    y=d.Y[121:,:]-121;x=d.X[121:,:]
    # Use the reflected pass on the river, sampling diagonal ripples in discrete texels.
    sy=(121+y+np.sin(y*2+i*.21)*1.72).astype('i').clip(121,215)
    sx=(x+np.sin(y*.45+x*.142+i*.157)*3.5).astype('i').clip(0,383)
    reflected=mirror[sy,sx,:]
    wet=(reflected[:,:,:3]*(reflected[:,:,3:4]/255.)+base[(121-y).clip(0,120),sx,:]*(1.-reflected[:,:,3:4]/255.))*(.77-y[:,:,None]*.005)
    wet=wet*d.rgb('ebc7fb')/255+d.rgb('060846')
    base[121:]=d.byte(wet)
    r=Random(937)
    water=Image.fromarray(base)
    a=d.g(water)
    for j in range(99):
        xx=(r.randrange(412)+i*r.random()*.57)%404-12;yy=r.randrange(123,176)
        z1=r.choice(['ef879b','ffb37a','f68c8f','ffb68f'])
        z2=r.choice(['703d9e','7a4793','9568c4','6f84ba','f26098'])
        col=z1 if abs(xx-69)<32 and j%3 else z2
        d.line(a,xx,yy,xx+r.randrange(3,11),yy,col)
    base=body[:,:,:3]*(body[:,:,3:]/255.)+np.asarray(water)*(1.-body[:,:,3:]/255.)
    # A controlled palette ramp, retaining pixel edges at five display pixels apiece.
    base=(base.astype('f')-34.)*1.04+31.
    avg=base.mean(2,keepdims=True)
    base=avg+1.19*(base-avg)
    frame=Image.fromarray(d.byte(np.round(base/7)*7))
    d.road(frame,i,k=='wu2',short)
    d.drawTrain(frame,k,i,short)
    d.energy(frame,i)
    zoom=round(12*(sin(pi*i/95)**2)+20*max(0.,(i-77)/18)**2)
    if zoom:frame=frame.crop((zoom,zoom//2,384-zoom,216-zoom//2)).resize((384,216),Image.Resampling.NEAREST)
    return frame
for v in ('all','short'):
 prev='test' in sys.argv
 sheet=Image.new('RGB',(768,432))
 scene={k:sky(k) for k in d.keys[v]}
 if not prev:
  pipe=sp.Popen('ffmpeg -v error -nostdin -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 60 -i - -an -c:v libx264 -preset veryfast -crf 13 -threads 1 -filter_threads 1 -vf scale=out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -g 96 -video_track_timescale 60000'.split()+[str(stage/(v+'.mp4'))],stdin=sp.PIPE)
 for i in ([12,36,60,84] if prev else range(96)):
  frame=render(scene[d.keys[v][i//24]],v,i)
  if i%24==12:sheet.paste(frame,(384*((i//24)%2),216*(i//48)))
  if prev:continue
  m=np.asarray(frame)
  pix.reshape(216,5,384,5,4)[:,:,:,:,2::-1]=m[:,None,:,None,:];pix[:,:,3]=255
  start=384 if v=='short' else 696
  if v=='short' and i>=83:
   spare[:]=pix
   draft.so.digital(pix,spare,smooth((i-83)/12))
  stamp(v,'arcade',start+i,start,start+96,True)
  if i%24==12:save(stage/f'{v}-{i:02}.jpg',672)
  pipe.stdin.write(memoryview(pix))
 sheet.save(stage/(v+'.png'));print(v,'checked',flush=True)
 if not prev:
  pipe.stdin.close();assert pipe.wait()==0
