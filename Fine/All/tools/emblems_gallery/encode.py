# SPDX-License-Identifier: AGPL-3.0-only
"""Encode two rendered views as a shared WebP background plus two lossless overlays."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from pathlib import Path
import csv
import json
import re
import hashlib
import numpy as np
from PIL import Image, ImageChops

SIDE_ONLY = {'25g','25t','25b','25k','qz25t','p70','x70','c70','gq70','nx70'}

def encode(pair):
    key,view,old,new,output=pair
    dest=output/(key+'-'+view)
    meta=dest.with_suffix('.json')
    digest=hashlib.sha256(Path(__file__).read_bytes()+old.read_bytes()+new.read_bytes()).hexdigest()
    if meta.exists() and json.loads(meta.read_text())['hash']==digest:
        return
    a,b=(Image.open(p).convert('RGB') for p in (old,new))
    w,h=b.size
    assert a.size==b.size and w>=1024
    b.save(dest.with_suffix('.webp'),quality=91,method=3)
    delta=ImageChops.difference(a,b)
    changed=ImageChops.lighter(ImageChops.lighter(*delta.split()[:2]),delta.split()[2])
    meta_data={'hash':digest,'size':[w,h],'focus':[]}
    if changed.getextrema()[1]>12:
        # Changes and their immediate surrounds must survive chroma subsampling intact.
        # Extract an identical mask for each version, aligned on 16 px blocks.
        from PIL import ImageFilter
        src=np.asarray(changed)
        ww,hh=(w+15)//16,(h+15)//16
        blocks=np.pad(src,((0,hh*16-h),(0,ww*16-w))).reshape(hh,16,ww,16)
        mask=Image.fromarray((blocks.max((1,3))>0).astype('uint8')*255)
        mask=mask.filter(ImageFilter.MaxFilter(3)).resize((ww*16,hh*16),Image.Resampling.NEAREST).crop((0,0,w,h))
        roi=mask.getbbox()
        meta_data['box']=roi
        for tag,im in [('old',a),('new',b)]:
            part=im.crop(roi)
            part.putalpha(mask.crop(roi))
            part.save(str(dest)+'-'+tag+'.webp',lossless=True,quality=15,method=3)
        # Find groups along the horizontal axis. Centre each zoom on the strongest visible change.
        ys,xs=np.nonzero(src>12)
        cols=np.unique(xs)
        groups=[]
        for chunk in np.split(cols,np.nonzero(np.diff(cols)>100)[0]+1):
            inside=(xs>=chunk[0])&(xs<=chunk[-1])
            yy=ys[inside]
            if yy.size<5:continue
            groups.append((int(src[yy,xs[inside]].sum()),[int(chunk[0]),int(yy.min()),int(chunk[-1])+1,int(yy.max())+1]))
        meta_data['focus']=[r for _,r in sorted(groups,reverse=True)[:5]]
    meta.write_text(json.dumps(meta_data))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('fleet',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--assets',type=Path,help='Local model-only file names from a proofbook assets directory')
    p.add_argument('--renders',type=Path,help='Pair of raw model render folders, old/ and new/')
    p.add_argument('--jobs',type=int,choices=(1,2,3),default=1)
    args=p.parse_args()
    if bool(args.assets)==bool(args.renders):p.error('Choose either --assets or --renders')
    args.output.mkdir(exist_ok=True,parents=True)
    pairs=[]
    with args.fleet.open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f,delimiter='\t'))[1:]
    assert len(rows)==170
    for row in rows:
        key=row[1]
        assert re.fullmatch('[a-z0-9_]+',key),key
        for view in (['side'] if key in SIDE_ONLY else ['front','side']):
            main=view=='front' or key in SIDE_ONLY
            if args.assets:
                # Do not enumerate assets. This exact allowlist excludes all reference images.
                old=args.assets/(key+('-orig.png' if main else '-side.png'))
                new=args.assets/(key+('-new.png' if main else '-sideNew.png'))
            else:
                name=key+('.png' if main else '-side.png')
                old,new=[args.renders/t/name for t in ('old','new')]
            pairs.append((key,view,old,new,args.output))
    assert len(pairs)==330 and all(x.is_file() and not x.is_symlink() for p in pairs for x in p[2:4])
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for n,_ in enumerate(pool.map(encode,pairs),1):
            if n%10==0: print(n,'/',len(pairs),flush=True)
if __name__=='__main__':main()
