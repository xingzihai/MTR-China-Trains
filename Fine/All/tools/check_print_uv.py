"""Check that every moved OBJ face still samples the same complete decal."""
# SPDX-License-Identifier: AGPL-3.0-only
import sys,json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from identity import FINE,INDEX,layout,path

def compare(name,old,new,sheet):
    w,h,added=sheet['size']
    def read(obj,height):
        vt=obj.split(b'\nvt ',1)[1].split(b'\nvn ',1)[0].replace(b'\nvt ',b' ')
        xy=np.fromstring(vt,sep=' ').reshape(-1,2)
        return xy*[w,-height]+[0,height]
    src=read(old,h)
    dst=read(new,h+added)[:len(src)]
    moved=np.max(abs(src-dst),axis=1)>.04
    if not moved.any():return 0
    # A slice of a curved, multi-quad number may look like an isolated
    # logo. Moving even one corner stretches a triangle across the atlas.
    expect={}
    for (x,y,r,b),(l,t,u,v) in sheet['hd'].items():
        for a,c in (((x,y),(l,t)),((r,y),(u,t)),((r,b),(u,v)),((x,b),(l,v))):
            assert expect.setdefault(a,c)==c
    for a,c in zip(src[moved],dst[moved]):
        assert np.max(np.abs(a-a.round()))<.04 and np.max(np.abs(c-expect[tuple(a.round())]))<.04,(name,a,c)
    count=0
    for group in old.split(b'\ng ')[1:]:
        faces=group.split(b'\nf ',1)[1].replace(b'\nf ',b' ').replace(b'/',b' ')
        idx=np.fromstring(faces,sep=' ',dtype=np.int32).reshape(-1,3,3)[:,:,1]-1
        which=moved[idx]
        idx=idx[which.any(1)]
        count+=len(idx)
        for ids in idx:
            a=src[ids];b=dst[ids]
            rect=tuple(np.rint(np.r_[a.min(0),a.max(0)]).astype(int))
            actual=np.r_[b.min(0),b.max(0)]
            if rect not in sheet['hd'] or np.max(abs(actual-sheet['hd'][rect]))>.04:
                raise ValueError((name,group.splitlines()[0],rect,actual))
    return count

def run(base,out):
    sheets=json.loads((FINE/'detail/identity_tiles.json').read_text())
    with ZipFile(base) as src,ZipFile(out) as dst:
        layout(src,sheets)
        mapping={}
        for c in json.loads(src.read(INDEX))['vehicles']:
            for key in ('models','bogie1Models','bogie2Models'):
                for m in c[key]:
                    if path(m['textureResource']) in sheets:
                        mapping[path(m['modelResource'])]=path(m['textureResource'])
        total=0
        for mesh,tex in sorted(mapping.items()):
            total+=compare(mesh,src.read(mesh),dst.read(mesh),sheets[tex])
        print(len(mapping),'mesh files,',total,'moved faces, 0 partial UV transfers')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
