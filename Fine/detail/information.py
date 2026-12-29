"""Platform door furniture and two-sided native MTR passenger information."""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import sin,cos,pi
from PIL import Image, ImageDraw
from .parts import I, L, B, DARK, SILVER, material, label, side, end, flat, relief, tile, screws, shade


@lru_cache(None)
def _next(accent,traditional):
    im=Image.new('RGB',(128,134),'#0f1921')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((6,6,122,16),4,fill='#'+accent)
    label(d,64,58,'下一站',32,'#f0f5f7',113)
    label(d,64,98,'NEXT',23,'#96c4d5',110,False)
    return im


@lru_cache(None)
def _line_tag():
    # The neutral socket is visible at the depot. On a route the native
    # renderer paints the actual map colour in the inset above the caption.
    im=Image.new('RGB',(138,195),'#0f1921')
    d=ImageDraw.Draw(im)
    d.ellipse((4,17,134,147),fill='#212f39',outline='#536574',width=3)
    label(d,69,169,'LINE',30,'#bbd2e4',113,False)
    return im


def display(m):
    """The bbmodel supplies two 875 x 187.5 mm next-stop text surfaces.

    Keep the entire display opening clear up to Z = ±0.065625. Route
    names and text language changes come from MTR itself, not the atlas.
    """
    accent=m.profile.get('accent','387798')
    brass=m.profile.get('series')=='heritage'
    tone='916b48' if brass else '454e59'
    rim='d5b479' if brass else 'abbac5'
    m.box(-.456,2.885,-.061,.456,3.141,.061,'10191d',I)
    m.box(-.585,3.115,-.054,.585,3.15,.054,tone,I)
    m.box(-.562,2.866,-.046,.562,2.888,.046,rim,I)
    for s in (-1,1):
        m.box(s*.451,2.886,-.059,s*.62,3.12,.059,tone,I)
        m.box(s*.459,2.88,-.061,s*.602,3.116,.061,DARK,I)
        m.box(s*.575,2.883,-.052,s*.618,3.122,.052,tone,I)
        m.face(end(s,s*.062,3.,.138,.195,-s*.524),None,L,uv=tile(m,'next',_next,accent,brass))
        m.face(end(s,s*.062,3.,.138,.195,s*.5234375),None,L,uv=tile(m,'route socket',_line_tag))
        m.box(s*.615,2.919,-.042,s*.633,3.078,.042,rim,I)
        m.box(-.453,2.886,.06*s,.453,2.896,.064*s,'65727b',I)
        m.box(-.435,3.105,.059*s,.435,3.112,.064*s,'5f7478',I)
    m.box(-.232,2.862,-.02,.232,2.868,.02,'4cbac6' if not brass else 'f8cb77',L)


@lru_cache(None)
def _sill(old):
    im=material('97836a' if old else 'b2bec4','metal',296,64,.46)
    d=ImageDraw.Draw(im)
    for j in range(7,61,8):
        d.line((0,j,295,j),'#424749',3)
        d.line((0,j-2,295,j-2),'#f0f1e7',1)
    for x in (7,74,221,288):
        d.rectangle((x-5,0,x+5,63),'#afa693' if old else '#89939a')
        screws(d,[(x,14),(x,49)])
    return im


@lru_cache(None)
def _light(on,old):
    im=Image.new('RGB',(144,38),'#11181c')
    d=ImageDraw.Draw(im)
    edge='#c5a574' if old else '#7c868c'
    d.rounded_rectangle((0,1,143,36),8,outline=edge,width=2)
    d.rounded_rectangle((4,4,139,32),5,fill='#f58625' if on else '#613723')
    for x in range(10,138,8):
        for y in (11,18,25):
            d.ellipse((x-2,y-2,x+2,y+2),fill='#fffeb4' if on else '#ad7640')
    d.line((11,6,133,6),'#fff9b1' if on else '#c38655')
    return im


@lru_cache(None)
def _lock(old):
    im=material('a5885b' if old else '9fa9b0','metal',64,130,.6)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,63,129),6,outline='#27323c',width=3)
    d.rounded_rectangle((8,24,55,103),8,'#232c35',outline='#d1d7d5',width=2)
    d.rounded_rectangle((14,38,49,85),4,'#9a7846' if old else '#9ea7ae',outline='#fafaf0',width=2)
    d.ellipse((21,45,43,67),'#34414a')
    d.polygon([(32,49),(24,62),(40,62)],fill='#bac4cc')
    d.line((16,77,47,77),'#222f34',3)
    screws(d,[(12,12),(51,12),(12,117),(51,117)])
    return im


@lru_cache(None)
def _safe(old,traditional):
    im=Image.new('RGB',(196,44),'#efc341' if not old else '#efca87')
    d=ImageDraw.Draw(im)
    for x in (4,153):
        d.polygon([(x,38),(x+19,5),(x+37,38)],fill='#21272b')
        d.line((x+19,16,x+19,26),'#ffe196',4)
        d.ellipse((x+17,29,x+21,33),'#ffe196')
    label(d,98,21,'小心空隙' if traditional else '注意间隙',25,'#1f2428',108)
    return im


def door_frame(m,s,z,width,rail=False):
    old=m.profile.get('series') in ('heritage','coach')
    h=width/2
    y=1.008 if rail else 1.009
    lo=1.23 if rail else 1.175
    plate=tile(m,'sill',_sill,old)
    m.face(flat(z,s*(lo+.098),.196,width-.012,y),None,I,(0,1,0),plate[1:]+plate[:1])
    traditional=m.profile.get('key') in (
        'hkm','hkq','hkt','hkt2','lr1','lr5','emu3000','emu900','emu800','tw700t',
        'temu1000','temu2000','tp301','tp381','khred','tcgreen','tpbr','tpyel','khlrt','dhlrt','tyexp','tyloc')
    art=tile(m,'gap warning',_safe,old,traditional)
    m.face(flat(z,s*(lo-.048),.091,.414,y+.001),None,I,(0,1,0),
           art[s:]+art[:s])
    for t in (-1,1):
        # A floor guide on the fixed jamb, recessed contact and drain.
        p=z+t*(h+.017)
        m.box(s*1.307,1.012,p-.018,s*1.456,1.066,p+.018,'515c66',B)
        m.face(side(s,p,1.034,.026,.022,s*1.457),SILVER,B)
    # Single vehicle-level door-state repeater. The underlying MTR condition
    # is not side-specific. The fixed indicator must not move with the leaf.
    cy=3.132 if rail else 3.057
    m.box(s*1.394,cy-.043,z-.151,s*1.441,cy+.043,z+.151,
          '514339' if old else '26323c',B)
    m.face(side(s,z,cy,.273,.069,s*1.443),None,B,uv=tile(m,'lamp',_light,False,old))
    m.face(side(s,z,cy,.273,.069,s*1.446),None,'entrylit',uv=tile(m,'lamp',_light,True,old))
    if not rail:
        for t in (-1,1):
            m.box(s*1.255,2.94,z+t*(h+.024),s*1.309,3.138,z+t*(h+.082),'404e56',I)
            m.face(side(-s,z+t*(h+.055),3.042,.033,.137,s*1.253),'728995',I)
            m.face(side(-s,z+t*(h+.055),3.042,.033,.137,s*1.251),'ffbd47','entrylit')


def leaf(m,g,s,z,h,d,rail=False):
    old=m.profile.get('series') in ('heritage','coach')
    p=z+d*(h-.071 if not rail else .36)
    y=1.255 if not rail else 1.372
    art=tile(m,'triangular lock',_lock,old)
    m.face(side(s,p,y,.055,.104,s*1.443),None,g,uv=art)
    if rail:
        if not old:
            # Passenger call point set into the leaf next to its window.
            z0=z+.356*d
            for x,r,c in ((1.437,.052,'16232b'),(1.439,.043,'96b4b9'),(1.441,.038,'212c34'),
                          (1.444,.031,'a2edb6'),(1.447,.023,'4a6862')):
                m.disc((s*x,2.316,z0),(s,0,0),r,c,g,16)
            for t in (-1,1):
                m.face([(s*1.448,2.316+b,z0+t*a) for b,a in ((.009,.004),(-.009,.004),(0,.016))],
                       'deffe6',g,(s,0,0))
            m.face(side(-s,z0,2.31,.102,.171,s*1.357),None,g,
                   uv=tile(m,'triangular lock',_lock,False))
        m.face(side(s,p,2.887,.055,.104,s*1.442),None,g,uv=art)
        m.box(s*1.416,1.198,p-.022,s*1.442,1.299,p+.022,DARK,g)
        m.box(s*1.432,1.209,p-.014,s*1.445,1.287,p+.014,SILVER,g)
    else:
        # A rubber leading seal with two marker stripes, including the
        # inside face. Each strip belongs to its own animated group.
        for y in (1.468,2.409):
            z0=z+d*.029
            m.face(side(-s,z0,y,.018,.132,s*1.348),'c39f6a' if old else 'd59943',g)
            m.face(side(s,z0,y,.016,.132,s*1.436),'b9c1bd',g)


@lru_cache(None)
def _intercom(local):
    im=material('afbbc1','metal',114,259,.31)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,2,111,256),10,outline='#41484a',width=3)
    d.rounded_rectangle((5,5,108,253),9,outline='#e4e2db',width=2)
    d.rectangle((11,19,103,68),fill='#b9312a')
    label(d,57,32,'緊急通話' if local else '紧急通话',21,'white',85)
    label(d,57,54,'SOS',20,'#ffefd9',85)
    for i in range(22,95,6):
        for j in range(81,126,6):
            if (i-57)**2*.36+(j-105)**2<690:
                d.ellipse((i-1,j-1,i+2,j+2),'#162730')
    d.rounded_rectangle((30,140,85,211),7,'#35383a')
    d.ellipse((34,148,81,197),'#cdc8bd')
    d.ellipse((37,151,78,194),'#7b131b')
    d.ellipse((38,151,76,189),'#e4332d')
    for x in range(42,71,12):d.ellipse((x-2,228,x+3,233),'#263039')
    screws(d,[(12,12),(101,12),(12,247),(101,247)],3)
    return im


def call_button(m,s,z,h,d):
    if m.profile.get('series')=='heritage':return
    # Fixed intercom. Its back flange is on the forward edge of the lining,
    # leaving the plug/sliding aperture and the passenger path clear.
    local=m.profile.get('key') in ('tp301','tp381','tcgreen','tyexp','tyloc','khred',
                      'hkm','hkq','khlrt','dhlrt','tpbr','tpyel','tw700t','temu1000',
                      'temu2000','emu3000','emu800','emu900')
    k=z+d*(h+.097)
    def P(u,v,t):return (s*(1.326-t),2.34+v,k+s*u)
    relief(m,P,.123,.291,.012,.043,DARK,'51606b',I,
           art=tile(m,'call',_intercom,local),segments=2)
    m.disc(P(0,-.046,.045),(-s,0,0),.029,'7a2820',I,12)
    m.rod(P(0,-.046,.045),P(0,-.046,.057),.021,'d4362c',I,10)
    m.face(side(-s,k+.03,2.336,.012,.006,1.281*s),'b6ffd9',L)


@lru_cache(None)
def _index(n):
    im=material('263641','metal',98,57,.3)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,96,55),5,outline='#b4bac3',width=3)
    label(d,49,25,f'{n:02}',36,'#f4f9eb',71)
    screws(d,[(9,29),(89,29)],2)
    return im


def city_trim(m,g,s,z,w,index,d,bottom):
    """Serial on the door header, threshold reflector, foil film and seals."""
    if m.profile.get('series')=='heritage':return
    t=z+d*w*.52
    if d==s:
        m.face(side(s,t,2.865,.134,.079,s*1.441),None,g,
               uv=tile(m,'leaf id',_index,index+1))
        m.face(side(-s,t,2.862,.113,.065,s*1.349),None,g,
               uv=tile(m,'leaf id',_index,index+1))
    for i in (-1,1):
        p=t+w*.295*i
        m.face(side(s,p,1.042,.056,.018,s*1.437),'e7e3d6',g)
        m.disc((s*1.438,1.043,p),(s,0,0),.006,'3e484d',g,6)
    if bottom>1.35:
        h=min(1.53,bottom-.077)
        # Direction chevrons beside the centre rubber seal.
        for j in (0,.034):
            a=z+d*(.048+j)
            for k in (-1,1):
                m.face([(s*1.437,h+b*k,a+d*u) for b,u in ((.021,0),(.021,.011),(0,.031),(0,.02))],
                       'bec8cc',g,(s,0,0))


@lru_cache(None)
def _crew(index):
    im=material('2b3236','metal',192,74,.38)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,190,72),8,outline='#a2acb2',width=3)
    label(d,96,20,'司机室   '+index,26,'#ffefc0',139)
    label(d,96,51,'CREW ONLY',16,'#f0f0e7',126)
    screws(d,[(12,37),(180,37)],3)
    return im


def crew(m,g,s,z,d=1,w=.87):
    index='I' if d==1 else 'II'
    m.face(side(s,z,1.359,.249,.096,s*1.433),None,g,uv=tile(m,'cab id',_crew,index))
    m.face(side(-s,z,1.386,.251,.097,s*1.35),None,g,uv=tile(m,'cab id',_crew,index))
    m.box(s*1.393,3.012,z-.129,s*1.445,3.085,z+.129,'26323c',B)
    m.face(side(s,z,3.048,.223,.056,s*1.447),None,B,uv=tile(m,'lamp',_light,False,False))
    m.face(side(s,z,3.048,.223,.056,s*1.45),None,'entrylit',uv=tile(m,'lamp',_light,True,False))
    art=tile(m,'sill',_sill,True)
    m.face(flat(z,s*1.392,.145,w,1.011),None,B,(0,1,0),art[1:]+art[:1])
    for k in (-1,1):
        m.face(side(s,z+k*w*.36,1.149,.066,.059,s*1.433),None,g,
               uv=tile(m,'triangular lock',_lock,True))
