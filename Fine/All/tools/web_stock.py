"""Pack offline straight-line WebGL scenes directly from the MTR OBJ files.

No HTTP server needed. Mesh buffers are flat gzip-compressed interleaved
little-endian float32: position.xyz, normal.xyz, texture.uv (OpenGL UV).
One mesh per distinct OBJ. A train instance turns by 180 degrees around Y
when turn=1, then translates along Z. Door offsets are mesh-local.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import argparse
import base64
from collections import defaultdict
from functools import lru_cache
import gzip
from io import BytesIO
import json
from math import ceil
from pathlib import Path
import sys
from zipfile import ZipFile
import numpy as np
from PIL import Image

FINE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(FINE))
from detail import signs
import instances as native
from motion import CURVE, CLEARANCE, DURATION

def encoded(data):
    return base64.b64encode(data).decode('ascii')


class Edition:
    """Prefer the complete, credited distribution. Support a loose series
    during development. Do not require an OpenGL context to export the data.
    """
    def __init__(self,root,pack=None):
        self.root=root
        self.out=root/'gallery/3d'
        self.pack=pack
        self.written={}

    def read(self,resource):
        name=native.path(resource)
        return self.pack.read(name) if self.pack else (self.root/'pack'/name).read_bytes()

    @lru_cache(maxsize=3)
    def atlas(self,resource):
        with Image.open(BytesIO(self.read(resource))) as im:
            return im.convert('RGBA')

    @lru_cache(maxsize=16)
    def readmesh(self,resource,props_resource,positions_resource):
        triangles={g:a.reshape(-1,3,8) for g,a in native.parse(self.read(resource),aisle=True)}
        if props_resource:
            props=json.loads(self.read(props_resource))
            table=json.loads(self.read(positions_resource))
            triangles=native.expanded(triangles,props,table)
        return {g:a.reshape(-1,8) for g,a in triangles.items()}

    def textures(self,views):
        resources=tuple(views)
        name=Path(resources[0]).stem
        assert len(resources)==(2 if self.root.name=='Urban' else 1)
        w=max(self.atlas(r).width for r in resources)
        h=sum(self.atlas(r).height for r in resources)
        if max(w,h)>4096:raise ValueError('Oversize WebGL atlas '+name)
        offset=0
        for r in resources:
            im=self.atlas(r)
            for uv in views[r]:
                if im.width!=w:uv[:,0]*=im.width/w
                if im.height!=h:uv[:,1]=1-((1-uv[:,1])*im.height+offset)/h
                assert uv.min()>=-.0001 and uv.max()<=1.0001
            offset+=im.height
        if name in self.written:
            assert self.written[name]==resources
            return name
        maps={}
        for channel in ('albedo','response'):
            if channel=='albedo':
                out=Image.new('RGBA',(w,h))
                y=0
                for r in resources:
                    out.paste(self.atlas(r),(0,y))
                    y+=self.atlas(r).height
            else:
                out=Image.new('RGB',(w,h),(128,128,64))
                source=self.root/'gallery/materials'/(name+'.png')
                # Identity and Precision append new shelves at the bottom.
                # Keep the original UVs; missing response texels are neutral.
                if source.is_file():
                    with Image.open(source) as img:
                        base=self.atlas(resources[0])
                        assert img.width==base.width and img.height<=base.height
                        out.paste(img,(0,0))
                else:
                    print('Using neutral response for '+name, file=sys.stderr)
            png=BytesIO()
            out.save(png,format='PNG',compress_level=5)
            maps[channel]='data:image/png;base64,'+encoded(png.getvalue())
        (self.out/(name+'.js')).write_text(
            'window.loadFinish('+json.dumps(name)+','+json.dumps(maps)+');\n',encoding='ascii')
        self.written[name]=resources
        return name


# The same head may be used backwards on another vehicle. Store conditions
# in the local model frame and resolve them relative to each instance.
STATES={None:0,'ON_ROUTE_FORWARDS':1,'ON_ROUTE_BACKWARDS':2,'AT_DEPOT':4,
        'DOORS_OPENED':8,'DOORS_CLOSED':16}


def groupdata(edition,model,props,views,turn):
    grouped=defaultdict(list)
    mask=defaultdict(int)
    rules={}
    for p in props:
        condition=STATES[p.get('condition')]
        if turn and condition in (1,2):condition=3-condition
        for g in p['names']:
            rules[g]=p
            mask[g]|=condition
    mesh=edition.readmesh(model['modelResource'],model.get('modelPropertiesResource'),
                          model.get('positionDefinitionsResource'))
    for g,data in mesh.items():
        if g=='hit_floor_aisle':continue
        dx,dz=0,0
        stage=g
        motion='PLUG_FAST'
        if g.startswith(('door_','pane_')):
            stage=g.split('_')[0]
            p=rules[g]
            motion=p['doorAnimationType']
            assert motion in DURATION and 0<abs(p['doorXMultiplier'])<=1.8
            dx=round(p['doorXMultiplier']/16,8)
            dz=round(-p['doorZMultiplier']/16,7)
        elif mask[g]:
            assert rules[g]['renderStage']=='ALWAYS_ON_LIGHT'
            stage='light'
        assert stage in ('body','pane','interior','light','door','glass'),(model,g)
        grouped[stage,dx,dz,mask[g],motion].append(data)
    parts=[]
    blocks=[]
    start=0
    for (stage,dx,dz,condition,motion),meshes in grouped.items():
        count=sum(len(m) for m in meshes)
        parts.append(dict(stage=stage,start=start,count=count,dx=dx,dz=dz,condition=condition))
        if motion!='PLUG_FAST':parts[-1]['motion']=motion
        start+=count
        blocks.extend(meshes)
    data=np.concatenate(blocks).astype('<f4',copy=False)
    assert len(data)==start and not start%3
    assert np.isfinite(data).all() and np.max(np.abs(np.linalg.norm(data[:,3:6],axis=1)-1))<.002
    views[model['textureResource']].append(data[:,6:8])
    result=dict(parts=parts,geo=data)
    if 'hit_floor_aisle' in mesh:
        p=mesh['hit_floor_aisle'][:,:3]
        lo,hi=p.min(axis=0),p.max(axis=0)
        result['aisle']=[round(float(v),5) for v in
                         ((lo[0]+hi[0])*.5,hi[1],lo[2],hi[2])]
    return result


def track_segment():
    """Viewer only. A ballasted twin-rail track using a .625-m sleeper interval."""
    vertices=[]
    def beam(x,y,w,h,depth,v,rust=0):
        corners=np.array([(x+a*w/2,y+b*h/2,c*depth/2) for a in (-1,1) for b in (-1,1) for c in (-1,1)],float)
        for i,ids in enumerate(((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))):
            N=np.zeros(3);N[i//2]=1 if i%2 else -1
            for j in (0,1,2,0,2,3):
                vertices.append([*corners[ids[j]],*N,v,rust])
    beam(0,-.085,2.57,.16,.238,.63,.035)
    for s in (-1,1):
        X=s*.754
        beam(X,.005,.398,.029,.192,.29,.005)
        beam(X,.035,.155,.03,.625,.38,.058)
        beam(X,.088,.025,.093,.625,.36,.067)
        beam(X,.154,.073,.052,.625,.69,-.017)
        for j in (-1,1):
            beam(X+j*.109,.048,.056,.04,.095,.397,.04)
            beam(X+j*.105,.081,.025,.033,.042,.56,.039)
    return dict(parts=[dict(stage='rail',start=0,count=len(vertices),dx=0,dz=0)],geo=np.array(vertices,dtype='<f4'))

def presentation(card,vehicles):
    """Scene-specific override; older catalogues and packs remain read-only."""
    old=[c['id'] for c in card['formation']]
    refs=old
    if 'cn_cr400af_access' in vehicles:
        from precision_formations import update
        refs=update(card['key'],old,vehicles)
    if refs==old and all(vehicles[c['id']]['length']==c['length'] for c in card['formation']):
        return {}
    edited=dict(formation=[
        dict(id=cid,name=vehicles[cid]['name'].split('|')[0],length=vehicles[cid]['length'])
        for cid in refs])
    key=card['key']
    if key in ('hkt','hkt2') and vehicles[refs[0]]['length']==8.89:
        # The narrow saloon keeps the steering centres, while each outer
        # handle follows its desk return. See hk_tram._saloon().
        cab=card['cab']
        scale=8.89/(8.868 if key=='hkt' else 9.108)
        def mounted(point):
            x,y,z=point
            outer=max(0.,abs(x)-.575)
            return [x-(1 if x>0 else -1)*outer*(1.-(.9905-.575)/(1.42-.575)), y, z*scale]
        edited['cab']=dict(cab,eye=mounted(cab['eye']),desk=cab['desk']*scale,
                           controls={k:mounted(v) for k,v in cab['controls'].items()})
    return edited


def stock(edition,card,vehicles,rails):
    meshes={}
    items=[]
    instances=[]
    views=defaultdict(list)

    def mesh(model):
        tag=model['modelResource']
        props=(json.loads(edition.read(model['modelPropertiesResource']))['parts']
               if 'modelPropertiesResource' in model else [])
        turn=int(bool(props) and props[0]['positionDefinitions']==['back'])
        if tag not in meshes:
            meshes[tag]=len(items)
            items.append(groupdata(edition,model,props,views,turn))
        return meshes[tag],turn

    length=0
    data=[]
    for i,ref in enumerate(card['formation']):
        car=vehicles[ref['id']]
        assert ref['length']==car['length']
        z=-length-car['length']/2
        info=dict(centre=round(z,6),bogie=round(z-car['bogie1Position'],6))
        data.append(info)
        for group,shift in [('models',0),('bogie1Models',car['bogie1Position']),
                            ('bogie2Models',car['bogie2Position'])]:
            index,turn=mesh(car[group][0])
            if group=='models' and 'aisle' in items[index]:
                x,y,a,b=items[index]['aisle']
                if turn:x,a,b=-x,-b,-a
                margin=min(.84,.19*(b-a))
                info['aisle']=[round(v,5) for v in (x,y+1.365,z+a+margin,z+b-margin)]
            instances.append(dict(mesh=index,turn=turn,z=round(z-shift,6),car=i,rail=False))
        signs.attach(car,i,z,edition.read,meshes,items,instances)
        length+=car['length']
    if 'trackKey' in card:
        rail=rails['curban_'+card['trackKey']]
        step=rail['repeatInterval']
        railmesh,_=mesh(rail)
    else:
        step=.625
        railmesh=len(items)
        items.append(track_segment())
    for j in range(-ceil((length+3)/step),ceil(3/step)+1):
        instances.append(dict(mesh=railmesh,turn=0,z=j*step,car=-1,rail=True))
    texture=edition.textures(views)
    for item in items:
        item['geo']=encoded(gzip.compress(item['geo'].tobytes(),compresslevel=4,mtime=0))
    lead=vehicles[card['formation'][0]['id']]
    return dict(key=card['key'],atlas=texture,items=items,instances=instances,
                curve=CURVE,clearance=CLEARANCE,cars=data,signs=[signs.catalogue(card,lead,edition.read,state)
                                              for state in ('forward','reverse','depot','practice')])


def export(edition,only=None):
    cfg=json.loads(edition.read('mtr:mtr_custom_resources.json'))
    vehicles={v['id']:v for v in cfg['vehicles']}
    rails={v['id']:v for v in cfg.get('rails',[])}
    catalog=edition.root/'gallery/catalog.js'
    cards=json.loads(catalog.read_text('utf8').split('=',1)[1].rstrip(';\n '))
    if only:
        assert set(only).issubset({c['key'] for c in cards})
        cards=[c for c in cards if c['key'] in only]
    edition.out.mkdir(exist_ok=True,parents=True)
    for c in cards:
        edited=presentation(c,vehicles)
        data=stock(edition,dict(c,**edited),vehicles,rails)
        if edited:data['presentation']=edited
        path=edition.out/(c['key']+'.js')
        path.write_text('window.showStock('+json.dumps(data,separators=(',',':'))+');\n',encoding='ascii')
        print(c['key'],path.stat().st_size,flush=True)
    edition.atlas.cache_clear()
    edition.readmesh.cache_clear()


def main(root):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',nargs='+')
    parser.add_argument('--pack',type=Path,help='Export the signed vehicles in this combined pack')
    args=parser.parse_args()
    if args.pack:
        with ZipFile(args.pack) as pack:
            export(Edition(root,pack),args.only)
    else:
        export(Edition(root),args.only)
