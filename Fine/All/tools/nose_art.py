"""Compile solid-colour stencils to cut metal contours in cab coordinates.

Regenerate the portable nose_vectors.json with OpenCV and mapbox-earcut.
The normal pack builder only needs the resulting indexed vector shapes.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import cv2, mapbox_earcut
cv2.setNumThreads(1)
F=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(F))
from detail import cab_fields, cab_extra, pearl
S=768
# Each set is a separate die and finish, even where the same operator appears.
# Centre above rail reference and overall width in metres.
PLACES={
 'bj14':(1.346,.226),'gz1':(2.535,.269),'gz3':(1.739,.166),
 'gz5':(1.464,.241),'gz18':(1.616,.241),'sz1':(1.579,.237),'sz11':(1.591,.294),
 'hkm':(1.592,.250),'hkq':(1.592,.29),
 'cd1':(1.355,.432),'cd3':(1.376,.418),'cd18':(1.145,.42),'km1':(1.434,.342),
 'cq1':(1.441,.6),'cq10':(1.197,.54),'wh2':(1.367,.217),'wh6':(1.515,.218),
 'xa2':(1.439,.293),'su1':(1.557,.365),'zz1':(1.446,.245),'cs2':(1.434,.32),
 'sjz1':(1.455,.302),'ty2':(1.50,.245),'wx1':(1.074,.209),'cz1':(1.623,.225),
 'xz1':(1.56,.25),'nt1':(1.66,.40),'hf1':(1.394,.257),'fz1':(1.343,.299),
 'xm1':(1.302,.302),'nc1':(1.455,.447),'nn1':(1.457,.354),
 'gy1':(1.355,.303),'ly1':(1.395,.307),'lz1':(1.501,.327),'wl1':(1.506,.353),
 'tp381':(1.601,.342),'khred':(1.862,.284),'tyexp':(1.165,.49),
 'tyloc':(1.165,.49),'tcgreen':(1.519,.313)}
PLACE={k:(0.,*xy) for k,xy in PLACES.items()}|{
    'cc1':(0.0, 1.432, 0.469),
    'dg2':(0.0, 1.357, 1.282),
    'dl2':(0.0, 1.503, 0.646),
    'fs2':(0.0, 1.432, 1.362),
    'hh1':(0.0, 1.329, 0.239),
    'hz1':(0.0, 1.491, 0.294),
    'hz19':(0.0, 1.765, 0.205),
    'jh1':(0.0, 1.363, 0.326),
    'jn1':(0.0, 1.6, 0.287),
    'nb1':(0.0, 1.474, 0.278),
    'qd3':(0.0, 1.258, 0.278),
    'sh1':(0.0, 1.986, 0.315),
    'sh11':(0.0, 1.708, 0.357),
    'sh14':(0.0, 1.392, 0.254),
    'sh2':(0.0, 1.687, 0.297),
    'sx1':(0.0, 1.752, 0.227),
    'sy1':(0.0, 1.545, 0.235),
    'wzs1':(0.0, 1.187, 0.247),
}
def shape(color,ratio=1,form='round'):
    h=round(S/ratio)
    im=Image.new('RGBA',(S,h))
    pen=ImageDraw.Draw(im)
    r=(0,0,S-1,h-1)
    if form=='round':pen.ellipse(r,'#'+color)
    else:pen.rounded_rectangle(r,radius=round(h*float(form)),fill='#'+color)
    return im
def crop(im):
    im=im.convert('RGBA')
    return im.crop(im.getchannel('A').point(lambda p:255*(p>=95)).getbbox())
def numbered(text):
    im=Image.new('RGBA',(1180,480))
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',350)
    ImageDraw.Draw(im).text((5,0),text,font=font,fill='#252d39')
    return crop(im)
def recolor(im, query, c):
    arr=np.array(im)
    arr[query,:3]=list(bytes.fromhex(c))
    return Image.fromarray(arr)
def stencils(k,refs):
    if k in ('heb1','tp301'):return
    im=Image.open(refs[k]).convert('RGBA')
    if k in cab_extra.PLACE:
        yield from cab_extra.draw(k)
        yield (*cab_extra.PLACE[k],crop(im),1)
        return
    if k in cab_fields.PLACE:
        yield from cab_fields.draw(k)
        if k in ('tyexp','tyloc'):
            yield (*cab_fields.TYTOP,crop(Image.open(refs['tytop'])),0)
        yield (*cab_fields.PLACE[k],crop(im),1)
        return
    x,y,w=PLACE[k]
    if k in ('dg2','fs2'):
        yield x,y,w,crop(pearl.draw(k)),0
        x,y,w=(0.,1.382,.49) if k=='fs2' else (0.,1.303,.386)
    if k=='cs2':yield -.683,1.04,.337,numbered('0201'),0
    if k=='km1':yield x,y,.663,shape('17232d',1.6,.08),0
    if k=='cd3':yield x,y,.615,shape('182534',2.28,.16),0
    if k=='xz1':yield x,y,.425,shape('19222d',1.23,.23),0
    if k=='wx1':yield x,y,w*.973,shape('f7f6f4'),0
    if k=='ly1':yield x,y,w*.62,shape('eff5f6'),0
    if k=='nc1':im=recolor(im,np.asarray(im)[:,:,1]<125,'c51931')
    if k=='xm1':im=recolor(im,np.asarray(im)[:,:,1]>130,'e2e5e7')
    yield x,y,w,crop(im),1

def outlines(image):
    # Suppress JPEG ringing and antialiased edge colours. Keep fine lettering,
    # use a single underprint for neighbouring inks instead of colour fringes.
    im=crop(image)
    im.thumbnail((1000,1000),Image.Resampling.LANCZOS)
    pixels=np.asarray(im)
    area=pixels[:,:,3]>127
    inks=[]
    for count,rgba in sorted(im.getcolors(2**21),reverse=True):
        if count<max(15,area.sum()*.0009):break
        if rgba[3]<230:continue
        c=np.asarray(rgba[:3],dtype=np.int32)
        if all(np.linalg.norm(c-other)>33 for other in inks):inks.append(c)
        if len(inks)>=6:break
    if not inks:raise ValueError('No solid inks')
    labels=np.argmin(np.stack([np.sum((pixels[:,:,:3]-c)**2,axis=2) for c in inks]),axis=0)
    for n,col in enumerate(inks):
        bitmap=(area & (labels>=n)).astype('uint8')
        contours,tree=cv2.findContours(bitmap,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
        if tree is None:continue
        for i,node in enumerate(tree[0]):
            if node[3]!=-1 or cv2.contourArea(contours[i])<18:continue
            loops=[]
            j=i
            while j>=0:
                contour=cv2.approxPolyDP(contours[j],max(.96,im.width*.00155),True).reshape(-1,2)
                if len(contour)>2 and cv2.contourArea(contour)>7:loops.append(contour)
                j=tree[0][j][2] if j==i else tree[0][j][0]
            if not loops:continue
            xy=np.concatenate(loops).astype(np.float64)
            ends=np.cumsum(list(map(len,loops)),dtype='uint32')
            triangles=mapbox_earcut.triangulate_float64(xy,ends).reshape(-1,3)
            if not len(triangles):continue
            xy=(xy-[im.width*.5,im.height*.5])*[1./im.width,-1./im.width]
            yield bytes(col.astype('uint8')).hex(),xy,triangles,n
def vectorize(k,refs):
    shapes=[]
    for x,y,w,img,level in stencils(k,refs):
        for rgb,xy,faces,n in outlines(img):
            p=np.rint((xy*w+[x,y])*1e6).astype('int32')
            shapes.append([rgb,level*5+n,p.tolist(),faces.tolist()])
    return shapes
def main():
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sources',type=Path,default=F/'detail/nose_art/refs.json',help='JSON keyed by vehicle, pointing to approved stencils')
    ap.add_argument('--out',type=Path,default=F/'detail/nose_vectors.json')
    args=ap.parse_args()
    refs={k:args.sources.parent/v for k,v in json.loads(args.sources.read_text()).items()}
    keys=sorted({k.split('_')[0] for k in json.loads((F/'detail/nose_targets.json').read_text())})
    result={}
    for k in keys:
        s=vectorize(k,refs)
        print(k,len(s),sum(len(a[-1]) for a in s),flush=True)
        result[k]=s
    args.out.write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':main()
