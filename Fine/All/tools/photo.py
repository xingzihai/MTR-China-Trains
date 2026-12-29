"""Feed the scene renderer with native geometry from the release ZIP.

Setting MTR_PREVIEW_PACK selects the assembled, author-signed archive.
Without it the same renderer can inspect the unpacked series during modelling.
The in-memory LED demo strip and the backdrop never enter the game.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from contextlib import nullcontext
from functools import lru_cache
from io import BytesIO
import json
import os
from zipfile import ZipFile
import numpy as np
from PIL import Image
from web_stock import Edition, signs
from motion import pose

# Same 25 native PLUG_FAST samples used by the web viewer. The MTR check
# tests the full curve against the installed Java implementation.
CURVE_METRES=np.array([pose(1.72,-16,i/24) for i in range(25)])


def block(a,stage,normal_codes):
    out=np.empty((len(a)//3,19),dtype='f4')
    points=out[:,:15].reshape(-1,3,5)
    points[:,:,:3]=a[:,:3].reshape(-1,3,3)
    points[:,:,3:]=a[:,6:8].reshape(-1,3,2)
    out[:,15:18]=normal_codes(a[:,3:6]).reshape(-1,3)
    out[:,18]=stage
    return out


@lru_cache(maxsize=3)
def cards(root):
    catalog=(root/'gallery/catalog.js').read_text('utf8')
    return json.loads(catalog.split('=',1)[1].rstrip(';\n '))


def illuminated(sheet,card,lead,edition):
    """Pack the display fields in two rows below the unmodified atlas."""
    bitmap=signs.board(card,lead,edition.read)
    w,h=sheet.size
    assert w==4096 and bitmap.size==(512,96*signs.SLOTS)
    texture=Image.new('RGBA',(w,h+192),(14,23,29,255))
    texture.paste(sheet)
    for i in range(signs.SLOTS):
        tile=bitmap.crop((0,i*96,512,(i+1)*96))
        texture.alpha_composite(tile,(512*(i%8),h+96*(i//8)))
    return texture


def train(root,raw,names,normal_codes,card=None,door_groups=None,opened=False):
    ids=[k if k in raw else 'cn_'+k for k in names]
    if card is None:
        card=next((c for c in cards(root) if any(v['id']==ids[0] for v in c['cars'])),None)
    archive=os.getenv('MTR_PREVIEW_PACK')
    with (ZipFile(archive) if archive else nullcontext()) as source:
        edition=Edition(root,source)
        if source:
            index=json.loads(edition.read('mtr:mtr_custom_resources.json'))
            vehicles={v['id']:v for v in index['vehicles']}
        else:vehicles=raw
        textures={vehicles[name]['models'][0]['textureResource'] for name in ids}
        assert len(textures)==1
        key=textures.pop()
        with Image.open(BytesIO(edition.read(key))) as im:
            tex=im.convert('RGBA')
        w,h=tex.size
        if card and any(len(vehicles[n]['models'])>1 for n in ids):
            tex=illuminated(tex,card,vehicles[ids[0]],edition)
        pieces=[]
        front=0.
        index=0
        rows=0
        seen={}
        for name in ids:
            v=vehicles[name]
            assert v['length']==raw[name]['length']
            z=front-v['length']/2
            for attr,shift in (('models',0),('bogie1Models',v['bogie1Position']),
                               ('bogie2Models',v['bogie2Position'])):
                model=v[attr][0]
                assert key==model['textureResource']
                prop=model['modelPropertiesResource']
                if prop not in seen:
                    groups=edition.readmesh(model['modelResource'],prop,model['positionDefinitionsResource'])
                    rules=json.loads(edition.read(prop))['parts']
                    states=(None,'ON_ROUTE_FORWARDS','DOORS_OPENED' if opened else 'DOORS_CLOSED')
                    active={g:r for r in rules if r.get('condition') in states for g in r['names']}
                    chunks=[]
                    for g,a in groups.items():
                        if g.startswith(('ref_','hit_')) or g not in active:continue
                        p=active[g]
                        stage=(13 if g=='glass' or g.startswith('pane_') else
                               11 if p.get('renderStage') in ('ALWAYS_ON_LIGHT','LIGHT') else
                               12 if g=='interior' else 14 if attr!='models' else 10)
                        if (active['body'] if 'doorAnimationType' in p else p)['positionDefinitions']==['back']:
                            a=a.copy()
                            a[:,[0,2,3,5]]*=-1
                        mesh=block(a,stage,normal_codes)
                        mesh[:,4:15:5]=1-(1-mesh[:,4:15:5])*h/tex.height
                        chunks.append((g,mesh))
                    seen[prop]=chunks
                for group,mesh in seen[prop]:
                    copy=mesh.copy()
                    copy[:,2:15:5]+=z-shift
                    marker=group.replace('pane_','door_')
                    if door_groups is not None and marker in door_groups:
                        door_groups[marker].extend(range(rows,rows+len(copy)))
                    pieces.append(copy)
                    rows+=len(copy)
            if tex.height!=h:
                a=signs.geometry(v,edition.read)
                if len(a):
                    a[:,2]+=z
                    y=(1.-a[:,7])*signs.SLOTS
                    i=np.floor(y)
                    a[:,6]=(a[:,6]+i%8)*.125
                    a[:,7]=1.-(h+96*(i//8+y-i))/tex.height
                    led=block(a,11,normal_codes)
                    pieces.append(led)
                    rows+=len(led)
            front-=v['length']
        edition.readmesh.cache_clear()
        return np.concatenate(pieces),tex
