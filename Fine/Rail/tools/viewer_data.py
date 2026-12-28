"""Pack offline straight-line WebGL scenes directly from the MTR OBJ files.

No HTTP server needed. Mesh buffers are flat gzip-compressed interleaved
little-endian float32: position.xyz, normal.xyz, texture.uv (OpenGL UV).
One mesh per distinct OBJ. A train instance turns by 180 degrees around Y
when turn=1, then translates along Z. Door offsets are mesh-local.
"""
import argparse
import base64
from collections import defaultdict
from functools import lru_cache
import gzip
from io import BytesIO
import json
from math import sin, pi, ceil, copysign
from pathlib import Path
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'gallery'/'3d'
# PLUG_FAST sampled over [0, .5], verified against check_mtr.sh --curve.
CURVE=[[round((.05+1.72*min(1,i*10/24))/1.77,8),round(sin(i*pi/48),8)] for i in range(25)]

def asset(id):
    return ROOT/'pack'/'assets'/id.replace(':','/')

def encoded(data):
    return base64.b64encode(data).decode('ascii')

@lru_cache(maxsize=32)
def readmesh(resource):
    """Read exactly the OBJ dialect emitted by mesh.Mesh.write."""
    text=asset(resource).read_text('ascii')
    header,*groups=text.split('\ng ')
    v,uv,n=header.split('\nvt ',1)[0],header.split('\nvt ',1)[1].split('\nvn ',1)[0],header.split('\nvn ',1)[1]
    positions=np.fromstring(v.split('\nv ',1)[1].replace('\nv ',' '),sep=' ',dtype='<f4').reshape(-1,3)
    normals=np.fromstring(n.replace('\nvn ',' '),sep=' ',dtype='<f4').reshape(-1,3)
    uv=np.fromstring(uv.replace('\nvt ',' '),sep=' ',dtype='<f4').reshape(-1,2)
    result={}
    for group in groups:
        name=group.split('\n',1)[0]
        if name.startswith(('hit_','ref_')):continue
        raw=group.split('\nf ',1)[1].replace('\nf ',' ').replace('/',' ')
        f=np.fromstring(raw,sep=' ',dtype='i4').reshape(-1,3)-1
        result[name]=np.column_stack((positions[f[:,0]],normals[f[:,2]],uv[f[:,1]]))
    return result

@lru_cache(maxsize=7)
def atlas(resource):
    with Image.open(asset(resource)) as im:return im.convert('RGBA')

class Tiles:
    """Upload one texture per atlas and generate the track separately."""
    written=set()
    def __init__(self):
        self.views={}
    def add(self,res,data):
        self.views.setdefault(res,[]).append(data[:,6:8])
    def image(self):
        resources=list(self.views)
        name=Path(resources[0]).stem
        assert len(resources)==1
        w=max(atlas(r).width for r in resources)
        h=sum(atlas(r).height for r in resources)
        offset=0
        for r in resources:
            im=atlas(r)
            for uv in self.views[r]:
                uv[:,0]*=im.width/w
                uv[:,1]=1-((1-uv[:,1])*im.height+offset)/h
                assert uv.min()>=-.0001 and uv.max()<=1.0001
            offset+=im.height
        if name not in self.written:
            maps={}
            for channel in ('albedo','response'):
                out=Image.new('RGBA',(w,h)) if channel=='albedo' else Image.new('RGB',(w,h),(128,128,64))
                if channel=='albedo':
                    y=0
                    for r in resources:
                        out.paste(atlas(r),(0,y))
                        y+=atlas(r).height
                else:
                    with Image.open(ROOT/'gallery/materials'/(name+'.png')) as img:
                        out.paste(img,(0,0))
                png=BytesIO()
                out.save(png,format='PNG',compress_level=5)
                maps[channel]='data:image/png;base64,'+encoded(png.getvalue())
            (OUT/(name+'.js')).write_text('window.loadFinish('+json.dumps(name)+','+json.dumps(maps)+');\n',encoding='ascii')
            self.written.add(name)
        return name

def groupdata(model,props,tiles):
    grouped=defaultdict(list)
    for g,data in readmesh(model['modelResource']).items():
        stage,dx,dz=g,0,0
        if g.startswith(('door_','pane_')):
            stage=g.split('_')[0]
            p=next(p for p in props if g in p['names'])
            assert p['doorAnimationType']=='PLUG_FAST' and 1.6<=abs(p['doorXMultiplier'])<=1.8
            dx=round(p['doorXMultiplier']*1.02906977/16,7)
            dz=round(-p['doorZMultiplier']/16,7)
        assert stage in ('body','cabopen','cabclosed','pane','interior','light','door','glass','headlight','taillight')
        grouped[(stage,dx,dz)].append(data)
    parts=[]
    blocks=[]
    start=0
    for (stage,dx,dz),meshes in grouped.items():
        count=sum(len(m) for m in meshes)
        parts.append(dict(stage=stage,start=start,count=count,dx=dx,dz=dz))
        start+=count
        blocks.extend(meshes)
    data=np.concatenate(blocks).astype('<f4',copy=False)
    assert len(data)==start and not start%3
    assert np.isfinite(data).all() and np.max(np.abs(np.linalg.norm(data[:,3:6],axis=1)-1))<.002
    tiles.add(model['textureResource'],data)
    return dict(parts=parts,geo=data)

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

def stock(card,vehicles,rails):
    meshes={}
    items=[]
    instances=[]
    tiles=Tiles()
    def mesh(model,props):
        tag=model['modelResource']
        if tag not in meshes:
            meshes[tag]=len(items)
            items.append(groupdata(model,props,tiles))
        return meshes[tag]
    length=0
    for i,ref in enumerate(card['formation']):
        car=vehicles[ref['id']]
        z=-length-car['length']/2
        for group,shift in [('models',0),('bogie1Models',car['bogie1Position']),('bogie2Models',car['bogie2Position'])]:
            model=car[group][0]
            props=json.loads(asset(model['modelPropertiesResource']).read_text('utf8'))['parts']
            turn=int(props[0]['positionDefinitions']==['back'])
            instances.append(dict(mesh=mesh(model,props),turn=turn,z=round(z-shift,6),car=i,rail=False))
        length+=car['length']
    step=.625
    railmesh=len(items)
    items.append(track_segment())
    for j in range(-ceil((length+3)/step),ceil(3/step)+1):
        instances.append(dict(mesh=railmesh,turn=0,z=j*step,car=-1,rail=True))
    texture=tiles.image()
    for item in items:
        item['geo']=encoded(gzip.compress(item['geo'].tobytes(),compresslevel=4,mtime=0))
    return dict(key=card['key'],atlas=texture,items=items,instances=instances,curve=CURVE)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',nargs='+')
    args=parser.parse_args()
    cfg=json.loads(asset('mtr:mtr_custom_resources.json').read_text('utf8'))
    vehicles={v['id']:v for v in cfg['vehicles']}
    rails={v['id']:v for v in cfg.get('rails',[])}
    cards=json.loads((ROOT/'gallery/catalog.js').read_text('utf8').split('=',1)[1].rstrip(';\n '))
    if args.only:
        assert set(args.only).issubset({c['key'] for c in cards})
        cards=[c for c in cards if c['key'] in args.only]
    OUT.mkdir(exist_ok=True,parents=True)
    for c in cards:
        data=stock(c,vehicles,rails)
        path=OUT/(c['key']+'.js')
        path.write_text('window.showStock('+json.dumps(data,separators=(',',':'))+');\n',encoding='ascii')
        print(c['key'],path.stat().st_size,flush=True)

if __name__=='__main__':main()
