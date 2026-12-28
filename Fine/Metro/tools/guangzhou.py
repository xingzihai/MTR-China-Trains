"""Guangzhou: the rebuilt Siemens/Adtranz A1 and the airport line Zhuzhou B2."""
from math import pi, cos, sin
from coaches import side, rounded
from contextlib import contextmanager
from aperture import split, planes

YELLOW,RED='ffe26b','d42135'
PEARL,ALU,ORANGE='eceeea','b8c3ce','f44b2c'
INK,RIM,BLACK='19232e','374655','0e151e'
STEEL,LEAD='99a4ab','525d6d'
GLAZE='243d50'
MODELS={
    'gz1':dict(city='广州',line='1',model='A1',train='A',doors=5,head=24.39,mid=22.8,nose=2.45,
        bands=[(1.441,YELLOW),(1.663,RED),(3.09,YELLOW)],door='bands',accent='f4c029',
        seat='9daab2',number='1A21',dest='西塱',start='广州东站',
        via=['体育西路','东山口','公园前','陈家祠','黄沙','坑口'],consist='CMMMMD',
        sources=['https://china-emu.cn/Trains/UrbanRails/Model/M-174-T.html',
                 'https://zh.wikipedia.org/wiki/廣州地鐵一號線列車',
                 'https://commons.wikimedia.org/wiki/File:Refurbished_1x21-22_at_Xilang.jpg'],
        note='翻新版“黄面包”，红腰线、前端疏散门与两端受电弓。'),
    'gz3':dict(city='广州',line='3',model='B2',train='B',doors=4,head=19.98,mid=19.98,nose=2.88,
        bands=[(1.407,ORANGE),(1.523,ALU),(3.09,PEARL)],door='bands',accent='ee8132',
        seat='abb4ba',number='03A043',dest='机场北',start='海傍',
        via=['番禺广场','客村','体育西路','广州东站','嘉禾望岗','机场南'],consist='HPMMPT',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-468-T.html',
                 'https://zh.wikipedia.org/wiki/广州地铁三号线北延段／增购列车',
                 'https://www.china-emu.cn/UrbanRails/Line/440103/'],
        note='三号线北延段用车，橙银腰线和机翼造型前脸。')
}

def desk(key):
    # On the A1 the opaque evacuation door is in the middle of the front.
    return (1.195,-.529) if key=='gz1' else (1.397,0.)


def _curve(rows,y):
    """Monotone section spline. The joins to the passenger shell are unchanged."""
    def slope(i):
        return (rows[i+1][1]-rows[i][1])/(rows[i+1][0]-rows[i][0])
    def tangent(i):
        if i==0: return slope(0)
        if i==len(rows)-1:return slope(i-1)
        p,q=slope(i-1),slope(i)
        return 2*p*q/(p+q) if p*q>0 else 0
    for i,((a,x),(b,X)) in enumerate(zip(rows,rows[1:])):
        if y<=b:
            t=max(0,(y-a)/(b-a))
            return x+(X-x)*t*t*(3-2*t)+(b-a)*t*(1-t)*((1-t)*tangent(i)-t*tangent(i+1))
    return rows[-1][1]


@contextmanager
def _cut_cab(m,root,front,sides):
    """Clip all shell, livery and lining layers in their own projection planes."""
    def cuts(windows):
        for a,b,c,d in windows:
            yield a,b,c,d,planes([(a,c),(b,c),(b,d),(a,d)])
    windows=[list(cuts(front)),list(cuts(sides))]
    emit=m.face
    def face(pts,c,g='body',normal=None,uv=None):
        pts=list(pts)
        if uv is not None or g not in ('body','interior') or max(y for x,y,z in pts)<1.7 or min(y for x,y,z in pts)>3.1:
            return emit(pts,c,g,normal,uv)
        lateral=all(abs(x)>1.31 for x,y,z in pts)
        if lateral:
            projected=[(z-root,y,x) for x,y,z in pts]
        else:projected=pts
        bounds=[r for r in windows[lateral] if max(p[0] for p in projected)>r[0]+1e-7
                and min(p[0] for p in projected)<r[1]-1e-7
                and max(p[1] for p in projected)>r[2]+1e-7
                and min(p[1] for p in projected)<r[3]-1e-7]
        if not bounds:return emit(pts,c,g,normal,uv)
        for i in range(1,len(pts)-1):
            parts=[[projected[0],projected[i],projected[i+1]]]
            for *_,edges in bounds:
                parts=[part for piece in parts for part in split(piece,edges)[0] if len(part)>=3]
            for part in parts:
                if lateral:part=[(x,y,z+root) for z,y,x in part]
                emit(part,c,g,normal)
    m.face=face
    try:yield
    finally:
        if getattr(emit,'__self__',None) is m:del m.face
        else:m.face=emit


def _skin(m,pts,col,normal,root):
    """Back the shell with a continuous inner wall following the corner rake."""
    m.face(pts,col,normal=normal)
    if max(y for x,y,z in pts)<.99:return
    wall=[]
    for x,y,z in pts:
        d=min(1,max(0,(z-root)*2))
        wall.append((x-.077*max(0,abs(x)-1.1)/.32*(1 if x>0 else -1),y-.18*max(0,y-3.09),z-.052*d))
    y=sum(p[1] for p in wall)/len(wall)
    lateral=all(abs(x)>1.29 for x,y,z in wall)
    tone='c0c5c7' if y>3.065 else ('8896a2' if lateral else '374351') if y>1.74 else '454e5a'
    m.face(wall,tone,'interior',tuple(-x for x in normal))


def _glazing(m,pt,rect,side=0,depth=.041,n=3,r=.064,tint='233e5657'):
    """Continuous raised EPDM bead with a rounded reveal and laminated panes."""
    a,b,low,high=rect
    axis=(side,0,0) if side else (0,0,1)
    back=tuple(-v for v in axis)
    def grid(t,R,d):
        u,v=a+t,b-t
        bot,top=low+t,high-t
        seq=[]
        for upper in (False,True):
            for j in (range(3,-1,-1) if upper else range(4)):
                q=j*pi/6
                cut=R*(1-sin(q))
                y=top-R*(1-cos(q)) if upper else bot+R*(1-cos(q))
                seq.append([pt(u+cut+(v-u-2*cut)*i/n,y,d) for i in range(n+1)])
        return seq
    def rim(rows):
        return rows[0]+[row[-1] for row in rows[1:-1]]+rows[-1][::-1]+[row[0] for row in rows[-2:0:-1]]
    # A slightly proud external moulding, the inner reveal and a cabin-side lip.
    reveal=-.094 if side else -.068
    layers=[(-.012,.025,depth-.004),(.001,.041,depth+.002),(.013,r,depth+.003),
            (.029,r,depth-.013),(.029,r,reveal+.011),(.017,r,reveal),(-.012,.038,reveal+.006)]
    last=None
    for j,(t,radius,d) in enumerate(layers):
        edge=rim(grid(t,radius,d))
        if last:
            tone=('151c24','53616f','121920','222c38','697681','29333e')[j-1]
            for i in range(len(edge)):
                p=last[i]
                if j==4:
                    ax=(0,(low+high)/2-p[1],pt((a+b)/2,2.5,0)[2]-p[2]) if side else ((a+b)/2-p[0],(low+high)/2-p[1],0)
                else:ax=axis if j<4 else back
                m.face([last[i-1],p,edge[i],edge[i-1]],tone,'interior' if j>=4 else 'body',ax)
        last=edge
    for d,c,norm in [(depth-.017,tint,axis),(depth-.023,'91b6c622',back)]:
        rows=grid(.029,r,d)
        for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
            for i in range(n):
                m.face([lo[i],lo[i+1],hi[i+1],hi[i]],'1728399e' if j==6 and norm==axis else c,'glass',norm)


def _lining(m,root,end,sill,doors,offset,express):
    """Side door returns, grab rails, door pockets, sunshade and demister."""
    I='interior'
    for s in (-1,1):
        x=1.327*s
        left,right=doors
        for z in (root+left,root+right):
            m.box(x,1.01,z-.013,x+.017*s,3.08,z+.013,'2c3745',I)
        for y in (1.023,1.716,3.078):
            m.box(x, y, root+left, x+.016*s,y+.018,root+right,'42515e',I)
        z=root+left+.093
        m.rod((s*1.238,1.352,z),(s*1.238,2.472,z),.016,'a7acb0@metal',I,8)
        for h in (1.352,2.472):
            m.rod((s*1.232,h,z),(s*1.332,h,z),.022,'596774',I,7)
        m.box(s*1.314,1.108,root+left+.17,s*1.332,1.447,root+right-.083,'586775',I)
        for j in range(4):
            y=1.17+.051*j
            m.box(s*1.311,y,root+left+.21,s*1.316,y+.017,root+right-.125,'22303a',I)
        m.box(s*.684,3.139,root+.04,s*.972,3.177,root+offset,'46515b',I)
        for j in range(4):
            x=s*(.714+.064*j)
            m.box(x,3.136,root+.113,x+s*.037,3.142,root+offset-.061,'27313a',I)
    m.box(-1.317,3.178,root,1.317,3.215,root+offset+.015,'c6cdcf',I)
    m.box(-.74,3.138,root+.142,.74,3.175,root+.232,'546574',I)
    m.box(-.64,3.132,root+.16,.64,3.139,root+.216,'e9f2ef','light')
    m.rod((-1.056,sill,root+offset),(1.056,sill,root+offset),.037,'2b3947',I,10)
    for s in (-1,1):
        m.box(s*1.015,sill-.036,root+offset-.047,s*1.087,sill+.057,root+offset+.047,'506071',I)
        m.box(s*.034,sill-.045,root+offset-.021,s*1.006,sill-.02,root+offset+.019,'374759',I)
    # A raised lower plinth closes the reveal between the desk and the nose.
    seat_end=end-.653
    m.box(-1.295,.952,root+.172,1.295,.998,seat_end,'181e22@rubber',I)
    m.box(-1.171,.997,seat_end-.025,1.171,1.058,seat_end+.044,'4d5a65',I)
    for side in (-1,1):
        # Recessed demister in the tapered return, below the window sill.
        m.box(side*1.267,1.401,root+offset-.35,side*1.35,1.733,root+offset+.057,'4b5664',I)
        m.box(side*1.256,1.503,root+offset-.276,side*1.292,1.689,root+offset-.021,'26313c',I)
        for j in range(5):
            h=1.518+.033*j
            m.box(side*1.245,h,root+offset-.263,side*1.265,h+.009,root+offset-.029,'7c8a92',I)
    if not express:
        # Interior emergency lever with release guard and stainless handle.
        mid=end-.615
        # Shallow service casing below the escape-door window. The B2's
        # full-width windscreen omits it entirely.
        reach=.184 if end-root>3.0 else .125
        m.box(-.34,1.064,mid-.023,.34,1.785,mid+reach,'414f5c',I)
        m.box(-.331,1.085,mid-.042,.331,1.775,mid-.017,'3e4a58',I)
        m.box(-.257,1.148,mid-.137,.257,1.57,mid-.031,'3e4e5c',I)
        for s in (-1,1):
            m.box(s*.319,1.075,mid-.051,s*.338,1.797,mid+.022,'283543',I)
            m.rod((s*.294,1.432,mid-.065),(s*.294,1.758,mid-.065),.018,'a7acb0@metal',I,7)
            for y in (1.433,1.759):
                m.rod((s*.294,y,mid-.076),(s*.294,y,mid+.038),.017,'48545f',I,6)
        # Door-release plate with a yellow luminous handle surround.
        m.box(-.225,1.194,mid-.155,.225,1.367,mid-.142,'e9ac43',I)
        m.box(-.206,1.207,mid-.157,.206,1.351,mid-.148,'3e474e',I)
        m.box(-.227,1.18,mid-.151,.227,1.547,mid-.136,'91a0ad',I)
        m.rod((-.159,1.287,mid-.182),(.159,1.287,mid-.182),.022,'b53327',I)
        for s in (-1,1):
            m.rod((s*.167,1.287,mid-.189),(s*.167,1.287,mid-.131),.032,'45545f',I)


# All ornaments on the windscreen and the light buckets follow the cab rake.
def _patch(m,f,points,depth,paint,group='body'):
    m.face([f(x,y,depth) for x,y in points],paint,group,(0,0,1))

def _label(m,f,x,y,w,h,text,fg,bg,g='body',font='bold',d=.032):
    m.label([f(x+w*u/2,y+h*v/2,d) for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]],
            text,fg,bg,g,font)

def _lens(m,f,x,y,r,kind,d=.029):
    if kind=='white':
        color,core,group='ecf5fb','fffeed','headlight'
    elif kind=='red':
        color,core,group='93202b','ff233c','taillight'
    else:
        color,core,group='73808c','d9e2ea','body'
    def circle(t,z,c,g='body'):
        _patch(m,f,[(x+t*r*cos(i*pi/11),y+t*r*sin(i*pi/11)) for i in range(22)],d+z,c,g)
    # Conical machined rim and six separate projector chips.
    outer=[f(x+r*cos(j*pi/10),y+r*sin(j*pi/10),d-.003) for j in range(20)]
    inner=[f(x+.92*r*cos(j*pi/10),y+.92*r*sin(j*pi/10),d+.003) for j in range(20)]
    for j in range(20):
        m.face([outer[j-1],outer[j],inner[j],inner[j-1]],'78848c' if j<10 else 'b7c2c8',normal=(0,0,1))
    circle(.898,0,BLACK)
    circle(.917,.002,STEEL)
    circle(.797,.004,color)
    circle(.638,.006,core,group)
    circle(.43,.009,'ff8676' if kind=='red' else 'ffffff',group)
    for j in range(6):
        u=x+r*.724*cos(pi*j/3)
        v=y+r*.724*sin(pi*j/3)
        _patch(m,f,rounded(u,v,r*.161,r*.128,.001),d+.011,core,group)

def _mark(m,f,y,size,depth):
    # Twin flared strokes of the Guangzhou Metro 'yang' symbol.
    strips=[(-.5,.041,.174),(.04,.041,.174),(.149,.065,.20),(.347,.124,.282),(.50,.201,.39)]
    for s in (-1,1):
        for (a,b,c),(A,B,C) in zip(strips,strips[1:]):
            _patch(m,f,[(s*x*size,y+h*size) for x,h in [(b,a),(c,a),(C,A),(B,A)]],depth,RED)

def _wiper(m,f,x,y,u,v,length,offset,depth):
    pivot=f(x,y,depth)
    m.rod(f(x,y,.012),pivot,.042,INK,n=8)
    m.disc(f(x,y,depth+.001),(0,.08,1),.023,STEEL,n=8)
    m.disc(f(x,y,depth+.003),(0,.08,1),.015,RIM,n=6)
    m.rod(f(u,v,depth+.003),f(u,v,depth+.019),.026,'4c5863',n=9)
    m.disc(f(u,v,depth+.021),(0,.08,1),.014,'8c959c',n=6)
    for j in (-1,1):
        m.rod(f(u+offset,v+.268*length*j,depth+.017),f(u+offset,v+.346*length*j,depth+.014),
              .009,'69777e',n=6)
    for i in [-.021,.021]:
        m.rod(f(x+i,y,depth+.002),f(u+i,v,depth+.009),.011,BLACK,n=5)
    m.rod(f(u,v,depth+.01),f(u+offset,v,depth+.016),.023,RIM,n=6)
    m.rod(f(u+offset,v-length/2,depth+.013),f(u+offset,v+length/2,depth+.013),
          .012,BLACK,n=6)
    m.rod(f(u+offset-.009,v-length*.287,depth+.018),f(u+offset-.009,v+length*.287,depth+.018),
          .007,LEAD,n=4)

def _coupling(m,end,modern):
    # The lower cradle, Scharfenberg throat and shutter sit outside the pilot.
    h=.713
    m.rod((0,h,end-.91),(0,h,end-.238),.085,INK,n=9)
    for s in (-1,1):
        m.rod((.16*s,h-.077,end-.705),(.09*s,h-.026,end-.17),.026,STEEL,n=5)
        m.box(.097*s,h-.126,end-.327,.194*s,h+.121,end-.182,BLACK)
    for d in (.381,.323,.246):
        m.rod((0,h,end-d),(0,h,end-d+.025),.139,RIM,n=10)
    m.box(-.236,h-.139,end-.195,.236,h+.158,end-.098,LEAD)
    m.box(-.23,h-.13,end-.097,.23,h+.154,end-.092,STEEL)
    for x in (-.115,.115):
        m.rod((x,h,end-.095),(x,h,end-.062),.109,LEAD,n=10)
        if x>0:
            m.disc((x,h,end-.058),(0,0,1),.094,BLACK,n=10)
        else:
            m.rod((x,h,end-.066),(x,h,end-.009),.072,RIM,n=8)
            m.disc((x,h,end-.007),(0,0,1),.057,LEAD,n=8)
    m.box(-.11,h-.163,end-.133,.11,h-.128,end-.096,INK)
    m.box(-.172,h+.157,end-.282,.172,h+.187,end-.114,RIM)
    for x in (-.208,.208):
        for y in (h-.103,h+.12):
            m.disc((x,y,end-.087),(0,0,1),.009,PEARL,n=6)
    for s in (-1,1):
        m.rod((s*.312,.75,end-.745),(s*.308,.477,end-.598),.031,BLACK,n=5)
        m.rod((s*.308,.477,end-.598),(s*.184,.593,end-.245),.031,INK,n=5)
        m.box(s*.218,.442,end-1.31,s*1.17,.829,end-1.017,INK)
        m.box(s*.628,.366,end-1.128,s*1.191,.454,end-.924,RIM)
        m.box(s*.632,.363,end-.936,s*1.182,.405,end-.906,LEAD)
        if modern:
            m.rod((s*.828,.467,end-.803),(s*.827,.395,end-.661),.105,RIM,n=9)
            m.disc((s*.827,.394,end-.66),(0,-.5,1),.082,BLACK,n=9)
            for x in (.46,.63):
                m.box(s*x,.55,end-.927,s*(x+.037),.957,end-.541,LEAD)

def _pilot(m,root,end,modern):
    # Fairing around the coupler. B2 uses ribbed crash boxes, A1 a swept black skirt.
    m.box(-1.218,.845,end-1.63,1.218,.958,end-.554,INK)
    for s in (-1,1):
        m.box(s*1.259,.692,root,s*1.414,.919,end-.76,RIM)
        m.box(s*1.258,.677,root,s*1.424,.712,end-.76,INK)
        m.box(s*.36,.862,end-.8,s*1.206,.904,end-.431,BLACK)
        m.box(s*1.19,.711,end-1.14,s*1.307,.93,end-.585,RIM)
        if modern:
            m.box(s*.815,.498,end-.831,s*1.165,.926,end-.433,RIM)
            for j in range(5):
                y=.54+j*.075
                m.box(s*.81,y,end-.471,s*1.17,y+.04,end-.399,LEAD)
                m.box(s*.816,y+.039,end-.437,s*1.165,y+.049,end-.4,STEEL)
            m.rod((s*1.09,.448,end-1.58),(s*1.223,.731,end-.739),.041,STEEL,n=6)
        else:
            rings=[]
            for y,inner,w,d in [(.37,.523,1.066,.87),(.439,.536,1.156,.715),
                                  (.627,.566,1.247,.541),(.732,.591,1.312,.48),(.918,.595,1.34,.443)]:
                rings.append([(s*x,y,end-z) for x,z in [(inner,1.341),(inner,d),
                    (w-.11,d),(w-.025,d+.066),(w,d+.153),(w,1.34)]])
            for bottom,top in zip(rings,rings[1:]):
                for i,n in enumerate([(-s,0,0),(0,-.21,1),(s,-.21,1),(s,0,1),(s,0,0)]):
                    m.face([bottom[i],bottom[i+1],top[i+1],top[i]],'303746',normal=n)
            m.face(rings[0],INK,normal=(0,-1,0))
            for j in range(2):
                m.box(s*.52,.77+j*.06,end-.454,s*1.269,.796+j*.06,end-.41,LEAD)
        for y,w in [(.754,.688),(.542,.561)]:
            m.box(s*1.245,y,root+.22,s*1.458,y+.039,root+.22+w,LEAD)
            m.box(s*1.437,y+.038,root+.22,s*1.468,y+.054,root+.22+w,STEEL)
        for z in (root+.293,root+.699):
            m.box(s*1.32,.541,z,s*1.369,.895,z+.038,RIM)
    _coupling(m,end,modern)

def _door(m,s,root,modern):
    z=root+.557
    def panel(l,t,w,h,r,x,c):
        m.face([(s*x,Y,Z) for Z,Y in rounded(l,t,w,h,r)],c,normal=(s,0,0))
    width=.726
    for j in (-1,1):
        p=z+j*width*.5
        m.box(s*1.42,.964,p-.011,s*1.433,3.062,p+.011,INK)
        m.box(s*1.424,.957,p-.024,s*1.433,.974,p+.019,STEEL)
    for y in (.963,3.055):
        m.box(s*1.421,y-.01,z-.363,s*1.433,y+.009,z+.363,LEAD)
    panel(z,2.342,.581,1.076,.084,1.438,RIM)
    panel(z,2.342,.551,1.047,.07,1.442,BLACK)

    m.box(s*1.445,2.794,z-.193,s*1.452,2.813,z+.192,LEAD)
    for j in (-1,1):
        if j==1 and modern: continue
        p=z+j*.306
        m.rod((s*1.464,1.298,p),(s*1.464,2.157,p),.016,STEEL,n=6)
        for y in (1.295,1.923,2.151):
            m.rod((s*1.429,y,p),(s*1.466,y,p),.019,BLACK,n=5)
    panel(z-.193,1.745,.093,.064,.009,1.439,INK)
    m.box(s*1.44,1.73,z-.218,s*1.467,1.752,z-.086,STEEL)
    m.box(s*1.421,3.09,z-.42,s*1.46,3.124,z+.411,LEAD)

def _build(m,key,root,end):
    modern=key=='gz3'
    paint=PEARL if modern else YELLOW
    mid=end-(.403 if modern else .391)
    e=1.163 if modern else 1.244
    def f(x,y,d=0):
        z=mid-.074*(y-.91)
        if modern: z-=.047*(y-.91)+.054*x*x
        return (x,y,z+d)
    def top(y):
        return e if y<=3.175 else max(.323,e-(y-3.175)**2*4.5)
    levels=[(.905,1.42)]+[(y,1.42) for y,c in MODELS[key]['bands']]+[
        (3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),
        (3.582,.87),(3.608,.51),(3.616,0.)]
    roof=levels[3:]
    levels=levels[:3]+[(y,_curve(roof,y)) for y in sorted([a for a,b in roof]+[3.241,3.389,3.5,3.564,3.601,3.613])]
    def row(y,r):
        a=min(r,top(y))
        bend=r-a
        z=f(a,y)[2]
        c=[(a,y,z)]
        for i in range(1,11):
            t=i*pi/20
            c.append((a+bend*sin(t),y,z-bend*(1-cos(t))))
        c.append((r,y,root))
        return c
    for s in (-1,1):
        for i,((y,w),(Y,W)) in enumerate(zip(levels,levels[1:])):
            q=row(y,w)
            r=row(Y,W)
            col=MODELS[key]['bands'][i][1] if i<3 else paint
            for j in range(11):
                pts=[(s*a,b,c) for a,b,c in [q[j],q[j+1],r[j+1],r[j]]]
                _skin(m,pts,ORANGE if i==1 and modern and j<10 else col,(s,.16 if i>2 else 0,1 if j<10 else 0),root)
            for j in range(16 if modern else 1):
                n=16 if modern else 1
                _skin(m,[f(s*x*t/n,h) for x,h,t in ((q[0][0],y,j),(q[0][0],y,j+1),
                      (r[0][0],Y,j+1),(r[0][0],Y,j))],ORANGE if modern and i==1 else col,(0,0,1),root)
        _door(m,s,root,modern)
    _pilot(m,root,end,modern)
    if modern:
        _airport(m,root,end,f)
    else:
        _classic(m,root,end,f)
    return f

def _classic(m,root,end,f):
    # On the A1, the two small windscreens flank an opaque emergency exit.
    for s in (-1,1):
        def panel(x,y,w,h,r,depth,color):
            _patch(m,f,rounded(x*s,y,w,h,r),depth,color)
        for j,(d,c) in enumerate([(.009,INK),(.013,BLACK),(.016,RIM)]):
            panel(.812,2.527,.812-.023*j,1.635-.027*j,.068,d,c)
        panel(.811,2.53,.744,1.539,.056,.019,INK)
        panel(.819,2.882,.71,.29,.018,.022,BLACK)
        for j in range(2):
            x=s*(1.043-.148*j)
            _lens(m,f,x,3.15,.061,'white' if j else 'red',.027)
        # Gasket, recessed lamp box, three individual round reflectors.
        for i,color in enumerate((INK,LEAD,BLACK,RIM)):
            panel(.819,1.263,.792-i*.024,.298-i*.021,.063-.011*i,.012+.003*i,color)
        for j in range(3):
            _lens(m,f,s*(.589+.222*j),1.262,.099,'red' if j==2 else 'white',.024)
        _patch(m,f,[(s*x,y) for x,y in [(.357,.908),(.372,.908),(.372,3.308),(.357,3.308)]],
               .019,LEAD)
        m.rod(f(s*.357,.959,.028),f(s*.357,3.291,.028),.009,'b59942',n=4)
        _patch(m,f,rounded(s*.555,1.593,.091,.049,.013),.012,INK)
        for j in (-1,1):
            m.disc(f(s*.555+.024*j,1.593,.015),(0,.07,1),.012,STEEL,n=6)
        m.box(s*.46,.788,end-.475,s*1.237,.919,end-.386,INK)
        for y in (.818,.867):
            m.box(s*.496,y,end-.391,s*1.208,y+.015,end-.375,LEAD)
    _patch(m,f,[(-.353,.922),(.353,.922),(.353,3.293),(-.353,3.293)],.024,YELLOW)
    _patch(m,f,rounded(0,.934,.784,.032,.008),.029,'9e873e')
    m.rod(f(-.321,.921,.035),f(.321,.921,.035),.023,RIM,n=6)
    _mark(m,f,2.535,.31,.03)
    _label(m,f,-.812,2.875,.58,.166,'2122','e5f0a3',BLACK,'light','din')
    _label(m,f,.817,2.929,.324,.127,MODELS['gz1']['dest'],'e6edae',BLACK,'light')
    _label(m,f,.821,2.796,.268,.056,'XILANG','e6edae',BLACK,'light','din')


def _airport(m,root,end,f):
    # Curved wraparound glass with a swept-up silver cheek and reversed gull wing.
    for s in (-1,1):
        def rows(x):
            v=x*x
            return [(1.405,ORANGE),(1.431+.043*v,ORANGE),(1.55+.142*v,PEARL),
                    (1.649+.118*v,INK),(1.82+.073*v,BLACK),
                    (1.877+.051*v,INK),(2.41,'203442'),(2.928,'2a4254'),
                    (3.062,'203442'),(3.102,BLACK),(3.286-.068*v,'263443')]
        for i in range(16):
            x,X=i*1.163/16,(i+1)*1.163/16
            a,b=rows(x),rows(X)
            for j in range(2,len(a)):
                col=a[j][1]
                if i==15 and 5<=j<=8: col=INK
                _patch(m,f,[(s*x,a[j-1][0]),(s*X,b[j-1][0]),(s*X,b[j][0]),
                            (s*x,a[j][0])],.007,col)
        # Laminate wraps all the way around the front corner to the side door.
        def corner(t,y):
            R=1.417 if y>3.09 else 1.42
            return (s*(1.163+(R-1.163+.009)*sin(t)),y,
                    f(1.163,y)[2]-(R-1.163)*(1-cos(t))+.009*cos(t))
        bands=[(1.489,ORANGE),(1.742,PEARL),(3.194,INK)]
        for i in range(10):
            a=i*pi/20
            b=(i+1)*pi/20
            for (y,_),(Y,c) in zip(bands,bands[1:]):
                m.face([corner(a,y),corner(b,y),corner(b,Y),corner(a,Y)],c,normal=(s,0,1))
        def slab(pts,c,x=1.431):
            m.face([(x*s,y,root+z) for z,y in pts],c,normal=(s,0,0))
        # Continue the silver waistband with a small understated flare.
        slab([(.926,1.407),(2.079,1.407),(2.035,1.491),(.924,1.523)],ORANGE,1.425)
        slab([(.926,1.523),(2.035,1.491),(2.02,1.746),(.926,1.865)],PEARL,1.426)
        arc=[(1.845,1.742),(1.615,1.751),(1.372,1.867),(1.231,2.005),
             (1.08,2.276),(1.012,2.502),(1.023,2.753),(1.144,3.068),(1.296,3.192)]
        for i,(u,v) in enumerate(zip(arc,arc[1:])):
            def zfront(y):
                return 2.147-.121*(y-.91)
            for d,D,x,c in ((-.07,-.049,1.429,ORANGE),(-.049,.061,1.431,ALU)):
                slab([(u[0]+d,u[1]),(v[0]+d,v[1]),(v[0]+D,v[1]),(u[0]+D,u[1])],c,x)
            slab([(u[0]+.061,u[1]),(v[0]+.061,v[1]),(zfront(v[1]),v[1]),
                  (zfront(u[1]),u[1])],INK,1.433)
        # Cab-side quarter window.
        slab([(1.301,2.012),(1.54,1.904),(1.789,1.898),(1.703,3.009),
              (1.352,3.017),(1.262,2.89),(1.238,2.185)],BLACK,1.437)

        slab([(1.455,1.982),(1.466,1.979),(1.45,2.981),(1.439,2.981)],RIM,1.445)
        # Swept teardrop lamps on machined surrounds.
        for j,c in enumerate((RED,INK,ALU,RIM,BLACK)):
            coords=[]
            for a,b,r,init in ((.796,1.119,.1,pi*.62),(.999,1.284,.158,-.38*pi)):
                for k in range(9):
                    t=init+k*pi/8
                    coords.append((s*(a+(r+.033-.011*j)*cos(t)),b+(r+.033-.011*j)*sin(t)))
            _patch(m,f,coords,.026+j*.0025,c)
        for x,y,r,light in ((.785,1.128,.049,'red'),(.885,1.204,.058,'white'),(1.014,1.286,.103,'white')):
            _lens(m,f,s*x,y,r,light,.042)
        _lens(m,f,s*.969,3.146,.058,'red',.02)
    _mark(m,f,1.739,.201,.017)
    # The amber sign is a fixed game destination.
    _label(m,f,.59,2.919,.664,.162,'机场北','f9c366','1b2933','light',d=.028)
    _label(m,f,.59,2.79,.62,.056,'AIRPORT NORTH','fcc872','1b2933','light','din',.028)


def front(m,key,root,end):
    airport=key=='gz3'
    if airport:
        screens=[(-1.08,1.08,1.973,2.998)]
    else:
        screens=[(-1.196,-.382,1.774,2.722),(.382,1.196,1.774,2.722)]
    sides=[(.282,.832,1.827,2.863)]
    if airport:sides.append((1.272,1.724,1.962,2.971))
    with _cut_cab(m,root,screens,sides):
        f=_build(m,key,root,end)
    for screen in screens:
        _glazing(m,f,screen,depth=.031,n=14 if airport else 3,r=.106 if airport else .066)
    for s in (-1,1):
        def lateral(t,y,d):return (s*(1.42+d),y,root+t)
        for sidepane in sides:
            _glazing(m,lateral,sidepane,side=s,depth=.030,n=1,r=.059)
        if airport:
            m.box(s*1.402,1.995,root+1.575,s*1.447,2.942,root+1.593,INK)
        m.box(s*1.391,2.575,root+.309,s*1.447,2.597,root+.805,'232f39')
        m.box(s*1.417,2.594,root+.313,s*1.445,2.599,root+.802,'a1b0ba')
    if airport:
        # Recessed, capped destination panel, readable only from outside.
        # The opaque backing also keeps its light out of the driver's eyes.
        for i in range(7):
            l=.227+i*.104
            h=l+.104
            p1,p2=f(l,2.752,-.078),f(h,2.752,-.078)
            p3,p4=f(h,3.052,-.078),f(l,3.052,-.078)
            m.face([p1,p2,p3,p4],'2f3a45','interior',(0,0,-1))
            m.face([p1,p2,f(h,2.752,.008),f(l,2.752,.008)],'1a232d','interior',(0,-1,0))
            for y in (2.798,2.822,2.847):
                m.face([f(l+.007,y,-.08),f(h-.007,y,-.08),f(h-.007,y+.009,-.08),f(l+.007,y+.009,-.08)],
                        '171e25','interior',(0,0,-1))
        for x,s in ((.227,-1),(.955,1)):
            m.face([f(x,y,d) for y,d in [(2.752,.008),(3.05,.008),(3.05,-.078),(2.752,-.078)]],
                   '1a2129','interior',(s,0,0))
        _wiper(m,f,.045,3.184,-.632,2.488,.905,-.038,.063)
        _lining(m,root,end,3.049,(.194,.920),1.896,True)
    else:
        _wiper(m,f,-.672,1.619,-1.018,2.228,.864,-.027,.061)
        _lining(m,root,end,2.819,(.194,.920),1.615,False)
        # Hinges on the emergency egress door.
        for y in (1.182,2.035,2.982):
            m.rod(f(.346,y-.058,.045),f(.346,y+.058,.045),.012,'a7acb0@metal',n=8)
