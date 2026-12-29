"""Five visual tracks, using MTR RailResource on normal TRAIN paths.

X across, Y up, Z along the track. All dimensions are blocks. The train floor
is at Y=1. Models are .6 long for MTR's .5 step, as in its native 3D rail.
Longitudinal overlap keeps the outside of curves closed. The ridged, grooved
and hollow sections are geometry. Surface joints and fasteners use the atlas.
"""
from random import Random
from pathlib import Path
from PIL import Image, ImageDraw
from mesh import Mesh, Atlas

NS='mtr:cnurban/'
STYLES={
    'tram':  ('电车 · 嵌入式槽轨','AA714C'),
    'saddle':('单轨 · 跨座式轨道梁','488B73'),
    'sky':   ('空轨 · 悬挂式箱梁','1399BE'),
    'maglev':('磁浮 · 中低速 F 轨','537498'),
    'fast':  ('磁浮 · 高速长定子梁','675E97')
}

def _surface(atlas, name):
    key='surface:'+name
    if key in atlas.tiles:
        return atlas.tiles[key]
    # Local U runs along the track. V goes top to bottom on a vertical side.
    colors={
        'paver': ('aaa9a3',152,9), 'edging':('97958e',68,9),
        'cap':('c8c6be',80,6), 'cement':('babcb9',140,6),
        'pad':('898c8b',24,5), 'steel':('b2b6b8',16,3),
        'flange':('989ea0',26,2), 'stator':('565e67',26,3),
        'plate':('d3dddF',102,3), 'power':('423b35',26,1),
    }
    col,height,noise=colors[name]
    base=tuple(bytes.fromhex(col))
    rng=Random(key)
    im=Image.new('RGB',(64,height))
    px=im.load()
    for y in range(height):
        stripe=rng.randrange(-2,3)-max(0,5-min(y,height-y))*2
        for x in range(64):
            jitter=rng.randrange(-noise,noise+1)
            px[x,y]=tuple(c+stripe+jitter for c in base)
    d=ImageDraw.Draw(im)
    def bolt(x,y):
        d.ellipse((x-3,y-3,x+3,y+3),'#535d63')
        d.ellipse((x-2,y-2,x+2,y+2),'#8f999e')
        d.line((x-1,y-2,x+1,y-2),'#e1e6e8')
        d.line((x-1,y+1,x+1,y+1),'#5e6667')
    if name in ('paver','edging'):
        for y in range(5,height-5,17):
            for x in range(3,62,7):
                if rng.random()<.35:
                    d.point((x,y),'#7c7773')
        for y in ([1,76,height-2] if name=='paver' else [1,height-2]):
            d.line((0,y,63,y),'#706e69')
            d.line((0,y+1,63,y+1),'#b9b8b3')
        # Place joint details outside the longitudinal overlap region.
        d.rectangle((30,0,31,height-1),'#77756f')
        d.line((32,0,32,height-1),'#c4c2ba')
        if name=='edging':
            d.rectangle((0,height-12,63,height-10),'#e4d6a9')
    elif name=='cement':
        for y in (8,46,93,height-8):
            d.line((0,y,63,y),'#abadab')
            d.line((0,y+1,63,y+1),'#c4c7c2')
        for y in (15,height-16):
            d.ellipse((30,y-2,34,y+2),'#939693')
            d.line((31,y+2,33,y+2),'#c6c8c3')
    elif name=='plate':
        for y in (9,87):
            d.line((0,y,63,y),'#a0adb1')
            d.line((0,y+1,63,y+1),'#eff5f5')
            bolt(32,y+5)
        d.rectangle((0,72,63,86),'#148caa')
        d.rectangle((0,70,63,71),'#75c8cf')
        d.rectangle((0,81,63,86),'#136582')
    elif name=='flange':
        d.rectangle((0,1,63,4),'#ced1d2')
        d.rectangle((0,height-4,63,height-1),'#697173')
        for x in (15,43):bolt(x,13)
    elif name=='steel':
        for y,color in [(2,'#d9dede'),(7,'#c0c6c6'),(12,'#798184')]:
            d.line((0,y,63,y),color,width=2)
    elif name=='power':
        d.rectangle((0,6,63,19),'#a78359')
        d.rectangle((0,11,63,14),'#e2b580')
    elif name=='stator':
        for x in range(0,64,13):
            d.rectangle((x,0,x+4,height-1),'#2c343b')
            d.rectangle((x+5,0,x+6,height-1),'#8a9195')
        d.line((0,4,63,4),'#906b4c',width=2)
        d.line((0,21,63,21),'#906b4c',width=2)
    return atlas.tile(key,im)

def _strip(m,a,b,material,normal,side=1):
    """Extrude a visible edge of the cross section, optionally mirrored."""
    x,y=a
    X,Y=b
    points=[(side*x,y,-.30),(side*X,Y,-.30),(side*X,Y,.30),(side*x,y,.30)]
    uv=_surface(m.atlas,material[1:]) if material.startswith('@') else None
    m.face(points,material,normal=(side*normal[0],normal[1],0),uv=uv)

def _end(m,points,col,side=1):
    for d in (-1,1):
        m.face([(side*x,y,d*.30) for x,y in points],col,normal=(0,0,d))

def _half(m,s):
    def edge(a,b,col,n=(1,0)): _strip(m,a,b,col,n,s)
    def top(lo,hi,y,col): edge((lo,y),(hi,y),col,(0,1))
    def underside(lo,hi,y,col): edge((lo,y),(hi,y),col,(0,-1))
    def out(x,lo,hi,col): edge((x,hi),(x,lo),col)
    def inside(x,lo,hi,col): edge((x,hi),(x,lo),col,(-1,0))
    return edge,top,underside,out,inside

def _tram(m):
    # Grooved rails with dark elastomer beds. Running table centres at ±.752.
    _strip(m,(-.626,.25),(.626,.25),'@paver',(0,1))
    _strip(m,(-1.44,.008),(1.44,.008),'676664',(0,-1))
    _end(m,[(-1.44,.008),(1.44,.008),(1.44,.189),(-1.44,.189)],'96948d')
    for s in (-1,1):
        e,up,down,out,inside=_half(m,s)
        up(.626,.654,.25,'434341')
        up(.654,.681,.25,'86898a')
        out(.681,.189,.25,'534c45')
        up(.681,.718,.189,'282625')
        inside(.718,.189,.259,'625b55')
        e((.718,.259),(.724,.26428),'c8cdcd',(-1,1))
        up(.724,.781,.26428,'@steel')
        e((.781,.26428),(.786,.25),'949694',(1,1))
        up(.786,.815,.25,'3d3d3b')
        up(.815,1.44,.25,'@edging')
        out(1.44,.008,.25,'94928b')
        _end(m,[(.718,.25),(.786,.25),(.781,.26428),(.724,.26428),(.718,.259)],'999d9a',s)
        for a,b in [(0,.681),(.718,1.44)]:
            _end(m,[(a,.189),(b,.189),(b,.25),(a,.25)],'96948d',s)

def _saddle(m):
    # The two rubber guidance wheel bands are flush with a .84-wide web.
    _strip(m,(-.38,.25),(.38,.25),'@cap',(0,1))
    _strip(m,(-.37,-1.20),(.37,-1.20),'90938d',(0,-1))
    _end(m,[(-.38,.25),(.38,.25),(.42,.21),(.42,-1.15),(.37,-1.2),
            (-.37,-1.2),(-.42,-1.15),(-.42,.21)],'acb0ae')
    for s in (-1,1):
        e,up,down,out,inside=_half(m,s)
        e((.38,.25),(.42,.21),'d5d3ca',(1,1))
        out(.42,.18,.21,'a2a39f')
        out(.42,-.13,.18,'@pad')
        out(.42,-.81,-.13,'@cement')
        out(.42,-1.10,-.81,'@pad')
        out(.42,-1.15,-1.10,'a7aba7')
        e((.42,-1.15),(.37,-1.20),'8f928e',(1,-1))
        for y in (-.66,-.40):
            m.box(s*.418,y+.006,-.044,s*.478,y+.084,.044,'4e5559')
            up(.468,.52,y+.09,'808384')
            out(.52,y,y+.09,'@power')
            down(.468,.52,y,'343638')
            inside(.468,y,y+.09,'555a5b')
            _end(m,[(.468,y),(.52,y),(.52,y+.09),(.468,y+.09)],'574b41',s)

def _sky(m):
    # Fabricated slotted overhead girder. Y=4.10 is the internal track level.
    _strip(m,(-.84,5.24),(.84,5.24),'@cap',(0,1))
    _strip(m,(-.81,5.15),(.81,5.15),'535e62',(0,-1))
    _end(m,[(-.84,5.24),(.84,5.24),(.90,5.18),(.90,5.15),(-.90,5.15),(-.90,5.18)],'90969a')
    for s in (-1,1):
        e,up,down,out,inside=_half(m,s)
        e((.84,5.24),(.90,5.18),'eef0ed',(1,1))
        out(.9,4.07,5.18,'@plate')
        e((.90,4.07),(.83,4.0),'879aa2',(1,-1))
        down(.22,.83,4.,'@flange')
        inside(.22,4.,4.10,'4a5258')
        up(.22,.81,4.10,'@pad')
        inside(.81,4.10,5.15,'6f797f')
        _end(m,[(.81,4.10),(.9,4.10),(.9,5.15),(.81,5.15)],'778993',s)
        _end(m,[(.22,4.00),(.83,4.0),(.90,4.07),(.90,4.10),(.22,4.10)],'80888a',s)

def _maglev(m):
    # Twin F rails. Central bearing stalk and vertical legs leave the channels open.
    _strip(m,(-1.28,.10),(1.28,.10),'@cap',(0,1))
    _strip(m,(-.87,-.34),(.87,-.34),'8a8e8c',(0,-1))
    _end(m,[(-1.28,.1),(1.28,.1),(1.28,-.11),(.87,-.34),(-.87,-.34),(-1.28,-.11)],'999d9b')
    for s in (-1,1):
        e,up,down,out,inside=_half(m,s)
        out(1.28,-.11,.1,'@flange')
        e((1.28,-.11),(.87,-.34),'a4a6a2',(1,-1))
        out(.97,.1,.31,'5a6065')
        inside(.89,.1,.31,'656c6e')
        up(.77,1.09,.35,'@steel')
        inside(.77,.23,.35,'62686c')
        out(1.09,.23,.35,'@flange')
        for l,r in ((.77,.807),(1.053,1.09)):
            down(l,r,.23,'969a9b')
            _end(m,[(l,.23),(r,.23),(r,.31),(l,.31)],'5c6163',s)
        out(.807,.23,.31,'393f43')
        inside(1.053,.23,.31,'393f43')
        down(.807,1.053,.31,'3a4144')
        _end(m,[(.77,.31),(1.09,.31),(1.09,.35),(.77,.35)],'737976',s)
        _end(m,[(.89,.1),(.97,.1),(.97,.31),(.89,.31)],'4b4f51',s)

def _fast(m):
    # The guide strips are flush with the outer edge of the T at ±1.18.
    _strip(m,(-.88,.47),(.88,.47),'@cap',(0,1))
    _strip(m,(-.59,-1.42),(.59,-1.42),'909696',(0,-1))
    _end(m,[(-1.18,.19),(1.18,.19),(1.18,.47),(-1.18,.47)],'9a9d9d')
    _end(m,[(-.67,.19),(.67,.19),(.67,-1.34),(.59,-1.42),(-.59,-1.42),(-.67,-1.34)],'a9acaa')
    for s in (-1,1):
        e,up,down,out,inside=_half(m,s)
        up(.88,1.12,.47,'@steel')
        up(1.12,1.18,.47,'878f93')
        out(1.18,.32,.47,'@flange')
        out(1.18,.25,.32,'415870')
        out(1.18,.19,.25,'86959e')
        down(1.12,1.18,.19,'566066')
        down(.80,1.12,.19,'@stator')
        down(.67,.80,.19,'687071')
        out(.67,.092,.19,'505b5f')
        out(.67,-1.34,.092,'@cement')
        e((.67,-1.34),(.59,-1.42),'a2a4a1',(1,-1))

def write(base):
    """Return MTR RailResource specs and generated filenames relative to base."""
    base=Path(base)
    base.mkdir(parents=True,exist_ok=True)
    atlas=Atlas(1024,512)
    texture='rail_atlas.png'
    files=[texture]
    specs=[]
    makes=dict(tram=_tram,saddle=_saddle,sky=_sky,maglev=_maglev,fast=_fast)
    for kind,(name,color) in STYLES.items():
        m=Mesh(atlas)
        makes[kind](m)
        model='rail_'+kind+'.obj'
        m.write(base/model)
        specs.append(dict(id='curban_'+kind,name=name,color=color,modelResource=NS+model,
                          textureResource=NS+texture,flipTextureV=True,repeatInterval=.5,modelYOffset=0))
        files.append(model)
    atlas.image.save(base/texture,optimize=True)
    return specs,files

def render_track(kind,tris,atlas,start=-140,stop=16):
    """Append actual track to an offline scene. Leaves the original atlas untouched."""
    import numpy as np
    import preview
    if kind in ('heritage','medium'):
        kind='tram'
    rail=preview.obj(preview.resource(NS+'rail_'+kind+'.obj')).copy()
    with Image.open(preview.resource(NS+'rail_atlas.png')) as tex:
        width=max(atlas.width,tex.width)
        height=atlas.height+tex.height
        merged=Image.new('RGBA',(width,height))
        merged.paste(atlas,(0,0))
        merged.paste(tex,(0,atlas.height))
        cars=tris.copy()
        cars[:,3:15:5]*=atlas.width/width
        cars[:,4:15:5]=1-(1-cars[:,4:15:5])*atlas.height/height
        rail[:,3:15:5]*=tex.width/width
        rail[:,4:15:5]*=tex.height/height
    steps=np.arange(start,stop,.5,dtype=np.float32)
    # Separate shared planes by tiny roll angles, like MTR's rail renderer.
    track=np.tile(rail,(len(steps),1,1))
    roll=np.sin(steps[:,None,None]*4.22)*.00053
    x,y=track[:,:,0:15:5],track[:,:,1:15:5]
    x[:],y[:]=x-roll*y,y+roll*x
    track[:,:,2:15:5]+=steps[:,None,None]
    return np.concatenate((cars,track.reshape(-1,19))),merged
