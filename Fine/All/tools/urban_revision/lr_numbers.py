# SPDX-License-Identifier: AGPL-3.0-only
"""After urban_emblems, restore the Light Rail front and side number treatment.

https://www.mtr.com.hk/archive/corporate/en/press_release/PR-23-057-C.pdf#page=4
https://www.mtr.com.hk/archive/corporate/en/press_release/PR-20-075-C.pdf#page=4
"""
from hashlib import sha256
from PIL import Image
from io import BytesIO

CAB={
 'lr1_single':(8059,34246,'d7ad34d88269e4fcb6115ed047c81b27fae72a7037dede8b1fcc7d729de61d2d'),
 'lr5_single':(11643,41722,'86595857b2f6f84ce35807fb845065be182fa3a586722dc77db107b90ad34c0e')
}

def _stripe(rows):
    # Match the section folds in light.py, staying behind lamp pods and grille.
    fold=((0,0),(.453,.005),(.903,.024),(1.077,.035),(1.17,.099),(1.305,.216),(1.384,.307),(1.42,.397))
    def profile(x):
        rise=max(0,x-.47)*.39
        return 1.193+rise,1.228+rise*1.1
    def back(y):
        return .345+(min(1.55,y)-1.22)*.004/.33+max(0,y-1.55)*.013/.205
    def setback(x):
        for (a,d),(b,e) in zip(fold,fold[1:]):
            if x<=b:return d+(e-d)*(x-a)/(b-a)
    coords=[];faces=[]
    v,vt,vn=(sum(t.startswith(p+b' ') for t in rows) for p in (b'v',b'vt',b'vn'))
    for s in (-1,1):
        for n,x in enumerate(sorted([x for x,d in fold]+[.47])):
            for y in profile(x):
                z=10.1-back(y)-setback(x)+.007
                coords.append(f'v {s*x:.7f} {y:.7f} {z:.7f}'.encode())
            if n:
                i=v+len(coords)-3
                for a,b,c in ((i,i+2,i+3),(i,i+3,i+1)):
                    if s<0:b,c=c,b
                    faces.append(('f '+' '.join(f'{j}/{vt+1}/{vn+1}' for j in (a,b,c))).encode())
    for p,add in ((b'vn ',[b'vn 0 0 1']),(b'vt ',[f'vt {520/4096:.8f} {1-8/2496:.8f}'.encode()]),(b'v ',coords)):
        i=max(j for j,line in enumerate(rows) if line.startswith(p))+1
        rows[i:i]=add
    return faces

def _numbers(data):
    # The high-resolution decal is specific to 1066 and reused on both flanks.
    page=Image.open(BytesIO(data)).convert('RGBA')
    if page.size!=(4096,2496):raise ValueError('Wrong LRV atlas')
    r=page.crop((728,2370,1041,2483)).getchannel('R')
    mask=r.point(lambda x:max(0,min(255,round((243-x)*255/225))))
    patch=Image.new('RGBA',(453,113),(226,103,54,255))
    patch.paste((255,255,255,255),(70,0,383,113),mask)
    page.paste(patch,(589,2370))
    out=BytesIO();page.save(out,'PNG',compress_level=3)
    return out.getvalue()

def apply(vs,read,write):
    result={}
    for key,(start,total,stamp) in CAB.items():
        path=f'assets/mtr/cnurban/{key}.obj'
        rows=read(path).splitlines()
        f=[j for j,line in enumerate(rows) if line.startswith(b'f ')]
        if len(f)!=total or sha256(b'\n'.join(rows[f[start]:f[start+1]+1])).hexdigest()!=stamp:
            raise ValueError('Expected the urban_emblems output for '+key)
        extra=_stripe(rows) if key=='lr1_single' else []
        f=[j for j,line in enumerate(rows) if line.startswith(b'f ')]
        rows[f[start]:f[start+1]+1]=extra
        result[key]=(total,total-2+len(extra))
        write(path,b'\n'.join(rows)+b'\n')
    p='assets/mtr/cnurban/fleet5.png'
    write(p,_numbers(read(p)))
    return result
