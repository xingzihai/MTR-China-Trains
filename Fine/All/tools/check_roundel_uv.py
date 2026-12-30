"""Audit all AABBs of triangles and point samples for each Metro atlas.
Usage: python3 swatch_check.py ChinaTrains-Precision-MTR4-1.21.4.zip [x y count pitch]
"""
# SPDX-License-Identifier: AGPL-3.0-only
import argparse, collections, zipfile, json, re
from PIL import Image
import numpy as np

def resource(s):
 return 'assets/'+s.replace(':','/',1)

def referenced(z):
 atlas=collections.defaultdict(set)
 data=json.loads(z.read('assets/mtr/mtr_custom_resources.json'))
 for v in data['vehicles']:
  for key in ('models','bogie1Models','bogie2Models'):
   for part in v[key]:
    tex=part['textureResource']
    if not re.fullmatch(r'mtr:cnmetro/citymap\d+\.png',tex):continue
    name=part['modelResource']
    assert name.endswith('.obj') and part.get('flipTextureV'),(tex,part)
    atlas[tex].add(name)
 # No sidecar material or BBModel secretly maps into these palettes.
 for name in z.namelist():
  if name.endswith(('.json','.mtl','.bbmodel','.js')) and name!='assets/mtr/mtr_custom_resources.json':
   assert not re.search(rb'citymap\d+\.png',z.read(name)),name
 assert len(atlas)==11
 return atlas

def bounds(raw,wh):
 vt=np.fromstring(b' '.join(re.findall(rb'^vt ([^\n]+)',raw,re.M)),sep=' ').reshape(-1,2)
 faces=b' '.join(re.findall(rb'^f ([^\n]+)',raw,re.M))
 assert not re.search(rb'[^\d /]',faces)
 f=np.fromstring(faces.replace(b'/',b' '),dtype=np.int32,sep=' ').reshape(-1,3,3)[:,:,1]-1
 assert len(f)==raw.count(b'\nf ') and f.min()>=0 and f.max()<len(vt)
 vt[:,1]=1-vt[:,1]
 assert vt.min()>-1e-6 and vt.max()<1.000001, (vt.min(),vt.max())
 xy=vt[f]*wh
 return xy.min(axis=1),xy.max(axis=1)

def inspect(z,src,top=192,margin=4,allow=None):
 masks=np.zeros((top,4096),bool)
 width=4096
 for tex,models in sorted(src.items()):
  wh=Image.open(z.open(resource(tex))).size
  assert wh[0]==width
  count=singles=accepted=0
  mask=np.zeros_like(masks)
  for model in sorted(models):
   lo,hi=bounds(z.read(resource(model)),wh)
   count+=len(lo)
   singles+=np.sum(np.all(lo==hi,axis=1))
   if allow:
    left,toprow,n,pitch=allow
    x=(lo[:,0]-left-pitch/2)/pitch
    good=((abs(x-np.rint(x))<0.001/pitch)&(np.rint(x)>=0)&(np.rint(x)<n)
          &(abs(lo[:,1]-toprow-pitch/2)<0.001)&np.all(hi==lo,axis=1))
    if good.any():
     assert '_head' in model or '_tail' in model,model
     accepted+=good.sum()
     lo,hi=lo[~good],hi[~good]
   hit=lo[:,1]<top+margin
   boxes=np.unique(np.column_stack((np.floor(lo[hit])-margin,np.floor(hi[hit])+margin+1)).astype(int),axis=0)
   for x,y,r,b in boxes:
    mask[max(y,0):min(b,top),max(x,0):min(r,width)]=True
  masks|=mask
  print(tex,wh,len(models),'models,',count,'faces,',singles,'point samples,',accepted,'accepted',flush=True)
 return masks

def ranges(mask):
 regions=np.flatnonzero(np.diff(np.pad(mask.astype(np.int8),(1,1)))).reshape(-1,2)
 return ' '.join(f'{l}-{r}' for l,r in regions if r-l>64)

if __name__=="__main__":
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('pack')
 parser.add_argument('slot',type=int,nargs='*')
 parser.add_argument('--allow-painted',action='store_true',
    help='Accept only exact centre point samples belonging to cab meshes within the reserved palette.')
 a=parser.parse_args()
 assert len(a.slot) in (0,4) and (not a.allow_painted or a.slot)
 with zipfile.ZipFile(a.pack) as z:
  src=referenced(z)
  mask=inspect(z,src,allow=a.slot if a.allow_painted else None)
 for y in range(0,192,16):print(y,ranges(~mask[y:y+16].any(axis=0)))
 if a.slot:
  x,y,n,side=a.slot
  rect=mask[y:y+side,x:x+side*n]
  assert rect.shape==(side,side*n) and not rect.any()
  print('No collision',x,y,n,side)
