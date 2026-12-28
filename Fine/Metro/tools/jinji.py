"""Jin–Ji cabs. The DKZ9 has an offset escape door, the 6A car a central one.
Section coordinates are transverse X, height and setback from coupling plane.
"""
from math import sin, cos, pi
from coaches import side, rounded

RED='c62138'
MILK='e6ebed'
SIL='b5bbc1'
INK='182028'
GLASS='243845'
RIM='0e151b'
IRON='34424e'
EDGE='88909a'
DARK='20272c'

MODELS={
    'tj1':dict(city='天津',line='1',model='DKZ9',train='B',doors=4,
        head=19.50,mid=19.,nose=2.755,
        bands=[(1.79,MILK),(2.935,INK),(3.09,RED)],door='bands',
        accent=RED,seat='b3c6ca',number='123',dest='刘园',start='东沽路',
        via=['国家会展中心','双林','土城','营口道','西南角','西站'],
        consist='HMMMMT',note='一期长客低车身列车，红色侧柱夹着偏置疏散门，采用第三轨供电。',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-939-T.html',
                 'https://2427junction.com/chinatianjin01.html',
                 'https://zh.wikipedia.org/wiki/天津地铁1号线列车',
                 'https://tjmetro.epis2048.net/Line1/']),
    'sjz1':dict(city='石家庄',line='1',model='唐山 A 型',train='A',doors=5,
        head=24.40,mid=22.8,nose=2.81,
        bands=[(1.718,SIL),(2.922,INK),(3.09,SIL)],door=INK,door_trim='f2642c',
        accent='ef5729',seat='559dbd',number='01008',dest='西王',start='福泽',
        via=['商务中心','石家庄东站','白佛','谈固','北国商城','新百广场'],
        consist='HPMMPT',note='银灰车体配太阳橙门缝，前灯采用“石”字折线造型。',
        sources=['https://www.crrcgc.cc/ts/2016-07/18/article_76FE2D277D78447298B72485F90304EB.html',
                 'https://m.tunnelling.cn/news_detail.aspx?Type=NewsDetail.aspx&id=15269',
                 'https://www.china-emu.cn/Trains/UrbanRails/Model/M-878-T.html',
                 'https://www.china-emu.cn/UrbanRails/Line/130101/'])
}

# y, width/2 at saloon, width/2 at shoulder, nose depth, windscreen-mask half width
TJ=[
 (.91,1.42,1.38,.365,0),(1.052,1.42,1.377,.337,0),
 (1.069,1.42,1.377,.335,1.038),(1.233,1.42,1.38,.326,1.058),
 (1.79,1.42,1.395,.325,1.074),(1.91,1.42,1.399,.334,1.078),
 (2.935,1.42,1.361,.492,1.081),(3.09,1.42,1.351,.525,1.079),
 (3.175,1.417,1.34,.551,1.074),(3.322,1.38,1.314,.612,1.063),
 (3.454,1.281,1.239,.685,1.033),(3.54,1.116,1.107,.764,.956),
 (3.582,.87,.856,.852,.811),(3.608,.51,.51,.957,.486),
 (3.616,0,0,1.102,0)]
SJ=[
 (.91,1.42,1.302,.493,0),(1.071,1.42,1.311,.422,0),
 (1.154,1.42,1.329,.382,.839),(1.434,1.42,1.38,.335,.999),
 (1.718,1.42,1.408,.324,1.136),(1.91,1.42,1.41,.337,1.159),
 (2.922,1.42,1.392,.437,1.153),(3.09,1.42,1.383,.468,1.144),
 (3.175,1.417,1.374,.495,1.14),(3.322,1.38,1.34,.567,1.107),
 (3.454,1.281,1.26,.667,1.028),(3.54,1.116,1.10,.786,.866),
 (3.582,.87,.869,.914,.656),(3.608,.51,.51,1.065,.379),
 (3.616,0,0,1.221,0)]

# Shared by the Jin–Ji and Shandong cab builders. The inner contours and cuts
# use the same measured slice lines so the glass is seated in the reveal.
from aperture import planes, split
from contextlib import contextmanager
_ALLOY='a7acb0@metal'
_SEAL='181e22@rubber'
_DASH='282828@leather'

def samples(points,n=2):
    """Monotone Hermite upsampling, retaining stations at every panel break."""
    def slope(r,t,i): return (t[i]-r[i])/(t[0]-r[0])
    for j,(r,t) in enumerate(zip(points,points[1:])):
        yield r
        span=t[0]-r[0]
        if span<.021:continue
        for k in range(1,n):
            f=k/n
            out=[r[0]+f*span]
            for i in range(1,len(r)):
                d=slope(r,t,i)
                u=slope(points[j-1],r,i) if j else d
                v=slope(t,points[j+2],i) if j+2<len(points) else d
                a=2*d*u/(d+u) if u*d>0 else 0
                b=2*d*v/(d+v) if v*d>0 else 0
                out.append(r[i]+(t[i]-r[i])*f*f*(3-2*f)+span*f*(1-f)*((1-f)*a-f*b))
            yield tuple(out)
    yield points[-1]

def oval(x,y,w,h,r):
    rows=[]
    for angle in (-90,-60,-30,0):
        a=angle*pi/180
        dx=w/2-r*(1-cos(a))
        rows.append((y-h/2+r*(1+sin(a)),x-dx,x+dx))
    return rows+[(2*y-Y,l,r) for Y,l,r in reversed(rows)]

def rim(rows):
    return [(l,y) for y,l,_ in rows]+[(r,y) for y,_,r in reversed(rows)]

@contextmanager
def openings(m,fronts,sides):
    """Cut the full stack of mask, skin, door and lining. Clip only opaque
    surfaces so the two differently tinted sheets can be inserted separately."""
    def cutters(windows):
        for rows in windows:
            q=rim(rows)
            a,b=zip(*q)
            yield (min(a),max(a),min(b),max(b),planes(q))
    winds=list(cutters(fronts))
    cab=list(cutters(sides))
    face=m.face
    def wrapped(points,c,g='body',normal=None,uv=None):
        pts=list(points)
        if g not in ('body','interior') or uv is not None:
            return face(pts,c,g,normal,uv)
        side=min(abs(p[0]) for p in pts)>1.285
        poly=[(z,y,x) for x,y,z in pts] if side else pts
        xx,yy,_=zip(*poly)
        edges=[e for a,b,h,k,e in (cab if side else winds)
               if max(xx)>a and min(xx)<b and max(yy)>h and min(yy)<k]
        if not edges:return face(pts,c,g,normal,uv)
        polys=[poly]
        for edge in edges:
            polys=[part for q in polys for part in split(q,edge)[0] if len(part)>=3]
        for q in polys:
            face([(x,y,z) for z,y,x in q] if side else q,c,g,normal)
    m.face=wrapped
    try:
        yield
    finally:
        if getattr(face,'__self__',None) is m:del m.face
        else:m.face=face

def glazed(m,rows,f,n,steps,side=False,shade='24405565'):
    """Loft the curved laminated glass, shade band and deep rubber channel."""
    h=(rows[0][0]+rows[-1][0])*.5
    center=(rows[0][1]+rows[0][2])*.5
    inv=tuple(-v for v in n)
    # Glass layers sit between the frame and a recessed interior seal.
    for offset,normal in ((.011,n),(.004,inv)):
        prev=None
        for idx,(y,l,r) in enumerate(rows):
            row=[f(l+(r-l)*j/steps,y,offset) for j in range(steps+1)]
            if prev:
                tint=shade if offset>.01 else '7596ad24'
                if idx>=len(rows)-3:tint='20406685' if offset>.01 else '526c8b33'
                for j in range(steps):
                    m.face([prev[j],prev[j+1],row[j+1],row[j]],tint,'glass',normal)
            prev=row
    p=rim(rows)
    # Subdivide long top and bottom edges along the curved face.
    for j in (2*len(rows),len(rows)):
        a,b=p[j-1],p[j%len(p)]
        p[j:j]=[(a[0]+(b[0]-a[0])*i/steps,a[1]) for i in range(1,steps)]
    def ring(w,d):
        return [f(x+(x-center)/max(abs(rows[len(rows)//2][2]-center),.12)*w,
                  y+(y-h)/(h-rows[0][0])*w,d) for x,y in p]
    previous=ring(.036,-.052)
    for width,bias,paint,grp,normal in [
        (.036,.002,IRON,'body',n),(.024,.022,'101820','body',n),
        (.019,.023,'4d606b','body',n),(-.005,.016,RIM,'body',n),
        (-.005,-.085,_SEAL,'interior',inv),(.026,-.107,'42515b','interior',inv)]:
        if side and bias<-.08:bias=-.104 if width<0 else -.116
        points=ring(width,bias)
        for j in range(len(p)):
            normalj=normal
            if width<0 and bias<0:
                a,b=p[j-1],p[j]
                x,y=center-(a[0]+b[0])*.5,h-(a[1]+b[1])*.5
                normalj=(0,y,x) if side else (x,y,0)
            m.face([previous[j-1],previous[j],points[j],points[j-1]],paint,grp,normalj)
        previous=points

def cabin_trim(m,root,z,windows,zone,accent):
    """Ceiling, cab service-door liner, grab handle and ventilation strip."""
    I='interior'
    m.box(-1.295,3.145,root,1.295,3.18,z,'c5cace',I)
    for s in (-1,1):
        x=s*1.337
        m.face([(x,y,v) for v,y in [(root,1.002),(z,1.002),(z,3.15),(root,3.15)]],
                '65717b',I,(-s,0,0))
        m.face([(s*1.332,y,v) for v,y in [(root,1.77),(z,1.77),(z,2.947),(root,2.947)]],
                '374452',I,(-s,0,0))
        m.box(s*1.275,1.764,root,s*1.338,1.794,z,_DASH,I)
        m.box(s*1.28,2.965,root,s*1.34,3.146,z,'a5adb6',I)
        m.box(s*1.061,3.066,root,s*1.307,3.148,z,'b5bec5',I)
        m.box(s*.783,3.137,root+.19,s*.88,3.15,root+.819,'fffaeb','light')
        for j in range(4):
            m.box(s*(.265+.042*j),3.138,root+.15,s*(.278+.042*j),3.151,root+.587,'405161',I)
        glass=windows[0]
        mid=(glass[0][1]+glass[0][2])*.5
        icon=mid-zone/2+.069
        m.box(s*1.285,1.29,icon-.077,s*1.307,1.621,icon+.07,'324352',I)
        for y in (1.336,1.564):
            m.rod((s*1.297,y,icon),(s*1.232,y,icon),.017,_ALLOY,I,7)
        m.rod((s*1.232,1.335,icon),(s*1.232,1.562,icon),.017,_ALLOY,I,8)
        m.box(s*1.303,1.679,mid-zone*.49,s*1.333,1.703,mid+zone*.49,accent,I)
        for p in (mid-zone/2,mid+zone/2):
            m.box(s*1.309,1.012,p-.009,s*1.333,2.977,p+.009,IRON,I)


def cab_base(m,center,end):
    """Cab front floor, flexible footrest and kick plate below the access sill."""
    m.box(-1.238,.96,center+.146,1.238,1.002,end-.954,'4a5661@rubber','interior')
    m.box(-.991,.976,end-.963,.991,1.002,end-.576,'4a5661@rubber','interior')
    for side in (-1,1):
        m.box(side*1.245,1.005,center-.055,side*1.27,1.103,end-.953,IRON,'interior')
        for i in range(2):
            m.box(side*1.017,1.002,center+.181+i*.069,side*1.181,1.006,center+.204+i*.069,
                  _SEAL,'interior')

def desk(key):
    return (1.371,-.412) if key=='tj1' else (1.426,-.53)

def shape(m,key,root,end):
    tj=key=='tj1'
    stations=list(samples(TJ if tj else SJ))
    sill=1.069 if tj else 1.154
    outer=RED if tj else SIL
    base=end-(1.431 if tj else 1.34)
    def depth(x,y):
        for r,t in zip(stations,stations[1:]):
            if y<=t[0]+1e-6:
                return r[3]+(t[3]-r[3])*(y-r[0])/(t[0]-r[0])+.092*x*x
        return stations[-1][3]
    def xy(x,y,extra=0):return x,y,end-depth(x,y)+extra
    def contour(row,s):
        y,w,u,d,k=row
        # Front seams sit on separate vertices for the dark mask and corner moulding.
        if y<sill or k==0:k=1.038 if tj else .839
        if not u:k=0.
        z=end-d-.092*k*k
        q=[xy(s*k*i/12,y) for i in range(13)]
        for dx,dz in ((.223,.046),(.40,.107),(.574,.184),(.71,.271),(.832,.38),(.914,.497),(.974,.638),(1,.8)):
            q.append((s*(k+(u-k)*dx),y,z+(base-z)*dz))
        q.extend([(s*w,y,base),(s*w,y,root)])
        return q
    for s in (-1,1):
        for j,(r,t) in enumerate(zip(stations,stations[1:])):
            a,b=contour(r,s),contour(t,s)
            col=next((c for top,c in MODELS[key]['bands'] if top>r[0]),outer)
            if r[0]>=3.322: col='939ea8'
            for i in range(len(a)-1):
                c=INK if i<12 and r[0]>=sill else outer
                if i>=21: c=col
                elif i>=17 and not tj and r[0]<1.434: c='d4d9dd'
                elif i>=17 and r[0]>=3.54: c='949fa8'
                m.face([a[i],a[i+1],b[i+1],b[i]],c,normal=(s*.6,.15,1))
        a=contour(stations[0],s)
        for p,q in zip(a,a[1:]):
            m.face([(0,.91,root),p,q],IRON,normal=(0,-1,0))
    return xy,base

def cab_sides(m,key,root,base):
    tj=key=='tj1'
    for s in (-1,1):
        def plate(z,y,w,h,r,c,bias):
            m.face([(s*(1.42+bias),Y,Z) for Z,Y in rounded(z,y,w,h,r)],c,normal=(s,0,0))
        z=base-(.65 if tj else .482)
        width=1.042 if tj else .825
        plate(z,2.005,width,1.97,.038,IRON,.004)
        plate(z,2.005,width-.034,1.936,.03,MILK if tj else SIL,.008)
        if tj: plate(z,2.36,width-.034,1.146,0,INK,.011)
        for c,inset,bias in [(RIM,0,.014),(EDGE,.054,.017),(GLASS,.079,.02)]:
            plate(z,2.365,width-.179-inset,1.004-inset,.07,c,bias)
        plate(z,2.77,width-.31,.022,.009,'537085',.023)
        for y in (1.29,1.444,2.684):
            m.box(s*1.426,y,z+width/2-.029,s*1.445,y+.073,z+width/2+.018,EDGE)
        latch=z-width/2+.111
        plate(latch,1.639,.131,.219,.018,IRON,.013)
        m.rod((s*1.461,1.643,latch-.041),(s*1.461,1.643,latch+.041),.014,'b2bec9')
        for d in (-1,1):
            m.rod((s*1.431,1.642,latch+d*.041),(s*1.461,1.642,latch+d*.041),.014,EDGE)
        m.box(s*1.225,.902,z-width/2,s*1.465,.944,z+width/2,'68737d')
        for j in range(3):
            m.box(s*(1.418+j*.017),.943,z-width/2+.023,s*(1.425+j*.017),.953,z+width/2-.023,'bbc2ca')
        if not tj:
            pos=(root+z-width/2)*.5
            left=z-width/2-root
            plate(pos,2.321,left-.028,1.207,.123,INK,.005)
            emblem(m,lambda u,v,d:(s*(1.432+d),2.342+v,pos-s*u),.29,(s,0,0))
            m.label(side(s,pos,1.52,left-.045,.092,1.426),MODELS[key]['number'],'253644',SIL,font='din')
        for c,y in [(INK,3.105),('d8dbdd',3.126)]:
            m.box(s*1.414,y,z-width/2-.029,s*1.442,y+.017,z+width/2+.029,c)

def emblem(m,f,w,n):
    # Green square and stylised yellow monogram on the central hatch.
    def patch(q,c,d):
        m.face([f(x*w,y*w,d) for x,y in q],c,normal=n)
    patch([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)],'088552',0.)
    letter='ffe33b'
    patch([(-.4,-.328),(-.263,-.301),(-.263,.213),(-.4,.179)],letter,.004)
    patch([(-.4,.18),(.272,.376),(.389,.272),(-.4,.055)],letter,.005)
    patch([(.389,.278),(.389,-.156),(.232,-.262),(.232,.284)],letter,.004)
    patch([(-.084,-.351),(.049,-.31),(.049,.105),(-.084,.065)],letter,.004)
    patch([(-.354,-.438),(.35,-.438),(.35,-.405),(-.354,-.405)],'f0e599',.005)

def skirt(m,key,root,end):
    tj=(key=='tj1')
    for s in (-1,1):
        # The skirt is cut away to house a visible automatic coupler.
        for y,w,dy,u in [(.268,.763,.565,1.058),(.565,1.058,.823,1.294),(.823,1.294,.91,1.38 if tj else 1.302)]:
            def line(H,W):
                nose=end-(.414 if tj else .493)-(.91-H)*(.13 if tj else .51)
                return [(s*.575,H,nose),(s*W*.848,H,nose-.115),(s*W*.975,H,nose-.385),
                        (s*max(W,1.04),H,end-1.236),(s*min(1.34,W+.217),H,end-1.876)]
            A,B=line(y,w),line(dy,u)
            for j in range(4):
                c=IRON if tj else ('8c959d' if j>=2 else '666f78')
                m.face([A[j],B[j],B[j+1],A[j+1]],c,normal=(s*.4,-.25,1))
            m.face([A[0],B[0],(s*.575,dy,end-1.1),(s*.575,y,end-1.1)],DARK,normal=(-s,0,0))
        m.box(s*1.256,.711,root,s*1.336,.906,end-1.566,'4c545e')
        if tj:
            m.box(s*.496,.814,end-.528,s*1.152,.908,end-.445,'222d37')
            for i in range(3):
                m.box(s*.531,.827+i*.03,end-.445,s*1.142,.84+i*.03,end-.431,'475260')
            m.box(s*.72,.545,end-.553,s*.874,.691,end-.48,DARK)
            m.rod((s*.80,.619,end-.5),(s*.80,.619,end-.457),.055,EDGE)
            m.disc((s*.8,.619,end-.455),(0,0,1),.035,'dae1d5','light')
        else:
            for i in range(3):
                y=.58+.065*i
                m.face([(s*x,h,end-z) for x,h,z in [(1.101,y,.982),(1.237,y,1.588),
                      (1.237,y+.035,1.588),(1.101,y+.035,.982)]],IRON,normal=(s,0,0))
    m.box(-.61,.264,end-1.406,.61,.907,end-1.046,RIM)
    m.box(-.59,.829,end-1.104,.59,.909,end-(.414 if tj else .506),IRON)
    if tj:
        m.box(-.746,.255,end-.847,.746,.336,end-.517,IRON)
        m.box(-.496,.794,end-.528,.496,.911,end-.384,IRON)
        m.label([(-.205,.897,end-.378),(-.205,.809,end-.378),(.205,.809,end-.378),(.205,.897,end-.378)],'1 2 3','e9ede8',IRON,font='din')
    # Rectangular knuckle housing, cone, receiver, latch and electrical jumper.
    z=end-.163
    m.rod((0,.594,end-1.11),(0,.594,z-.201),.114,IRON)
    m.box(-.29,.419,z-.187,.29,.746,z,'6a6c6b')
    m.box(-.271,.437,z,.271,.735,z+.028,_ALLOY)
    m.rod((-.118,.59,z+.028),(-.118,.59,z+.097),.117,'535657',n=12)
    m.rod((-.118,.59,z+.097),(-.118,.59,z+.14),.077,'a7a69f',n=12)
    m.disc((.134,.59,z+.031),(0,0,1),.117,DARK,n=12)
    m.disc((.134,.59,z+.035),(0,0,1),.081,'10151b',n=10)
    m.box(-.126,.37,z-.321,.122,.422,z-.035,DARK)
    for s in (-1,1):
        for j in range(3): m.disc((s*.249,.469+j*.111,z+.034),(0,0,1),.014,'494d4e',n=6)
        m.rod((s*.196,.413,z-.11),(s*.19,.329,z-.266),.022,IRON)
        m.rod((s*.19,.329,z-.266),(s*.295,.505,end-.95),.022,RIM)

def instruments(m,key,f):
    tj=key=='tj1'
    def patch(q,c,h,g='body'):
        # Triangulate the bezel around a fixed centre rather than a corner.
        # Light and glazing panels now follow the nose tumblehome.
        ctr=tuple(sum(l)/len(q) for l in zip(*q))
        for a,b in zip(q[-1:]+q[:-1],q):
            m.face([f(*ctr,h),f(*a,h),f(*b,h)],c,g,normal=(0,0,1))
    def panel(x,y,w,h,r,c,d):
        # Constant-width vertical strips keep reflections tangent to the curved screen.
        count=6 if w>.65 else 3
        last=None
        for v in (-h/2,-h/2+r,h/2-r,h/2):
            half=w/2-(r if abs(v)==h/2 else 0)
            row=[f(x+(2*j/count-1)*half,y+v,d) for j in range(count+1)]
            if last is not None and last!=row:
                for j in range(count):
                    m.face([last[j],last[j+1],row[j+1],row[j]],c,normal=(0,0,1))
            last=row
    def draw(x,y,w,h,c,bg,txt,d=.035,font='bold',g='light'):
        m.label([f(x+s*w/2,y+t*h/2,d) for s,t in [(-1,1),(-1,-1),(1,-1),(1,1)]],txt,c,bg,g,font=font)
    def segment(a,b,c,d,width):
        m.rod(f(*a,d),f(*b,d),width,c,n=6)
    def line(pts,c,d,w):
        for a,b in zip(pts,pts[1:]): segment(a,b,c,d,w)
    def lamp(x,y,r):
        p=f(x,y,.05)
        n=(.197*x,.015,1)
        m.rod(f(x,y,.019),p,r*1.22,_ALLOY,n=16)
        for bias,rad,col,g in [(.051,1.07,RIM,'body'),(.053,.95,'606876','body'),
                             (.055,.777,'fdfaea','headlight'),(.059,.398,'ffefc5','headlight')]:
            m.disc(f(x,y,bias),n,r*rad,col,g,n=16)
        # Recessed reflector, arc-shaped diffuser clips and a clear lens.
        for j in range(3):
            a=2*pi*j/3
            m.disc(f(x+r*.905*cos(a),y+r*.905*sin(a),.063),n,.005,'d1d6d3',n=6)
        m.disc(f(x,y,.066),n,r*.81,'9dc6ce38','glass',n=16)
    def arm(foot,elbow,blade_a,blade_b):
        for dx in (0,.037):
            segment((foot[0]+dx,foot[1]),(elbow[0]+dx,elbow[1]),RIM,.071,.014)
        m.rod(f(*foot,.023),f(*foot,.083),.043,DARK)
        m.disc(f(*foot,.084),(0,0,1),.02,IRON,n=7)
        segment(blade_a,blade_b,_SEAL,.085,.016)
        # Articulated blade yoke and two-stage linkage.
        def foot_at(t):return tuple(a+(b-a)*t for a,b in zip(blade_a,blade_b))
        for i in (.19,.74):
            m.rod(f(*foot_at(i),.085),f(*elbow,.123),.009,IRON,n=6)
        m.rod(f(*elbow,.081),f(*elbow,.133),.023,RIM)
        m.disc(f(*elbow,.135),(0,0,1),.011,EDGE,n=7)
        segment(elbow,(elbow[0]+.048,elbow[1]),IRON,.087,.025)
    if tj:
        # Single driver pane offset to the left, mechanical escape door at the right.
        line([(.284,1.084),(.284,1.777),(.284,1.91),(.284,3.245),(.338,3.287),(.994,3.287),
              (1.04,3.197),(1.04,1.92),(1.04,1.08),(.284,1.084)],RIM,.016,.013)
        panel(-.51,3.084,.821,.305,.049,RIM,.022)
        draw(-.502,3.085,.676,.185,'ffdc92',RIM,'1  刘园',.044)
        line([(-1.036,1.769),(-.58,1.769),(0,1.769),(.258,1.769)],RIM,.018,.009)
        arm((-.245,1.556),(-.052,2.136),(-.147,1.974),(.139,2.543))
        for s in (-1,1):
            patch([(s*x,y) for x,y in [(.484,1.138),(.588,1.348),(.947,1.503),(1.024,1.506),
                   (1.018,1.145)]],RIM,.021)
            patch([(s*x,y) for x,y in [(.526,1.159),(.624,1.326),(.973,1.471),(.985,1.166)]],'545e66',.03)
            lamp(s*.84,1.294,.097)
            lamp(s*.661,1.25,.061)
            m.disc(f(s*.927,1.395,.045),(.22*s,0,1),.045,'7f2931')
            m.disc(f(s*.927,1.395,.046),(.22*s,0,1),.039,'ff3436','taillight')
            panel(s*.916,3.248,.116,.038,.011,'333d4a',.022)
    else:
        # Three-part front. Two canted panes flank a full height egress hatch.
        for x in (-.377,.377):
            line([(x,1.194),(x,1.472),(x,1.729),(x,1.92),(x,2.918),
                  (x,3.175),(x,3.311)],RIM,.023,.017)
        for y in [1.196,1.864,3.303]:
            line([(-.379,y),(0,y),(.379,y)],RIM,.023,.012)
        panel(0,3.095,.699,.296,.023,RIM,.033)
        draw(0,3.094,.54,.18,'ffd55f',RIM,'1 西王',.055)
        panel(0,1.46,.416,.443,.032,RIM,.022)
        emblem(m,lambda x,y,d:f(x,1.455+y,.035+d),.35,(0,0,1))
        draw(0,1.748,.417,.086,'ededde',INK,'01008',.037,'din','body')
        for s in (-1,1):
            def reflect(a):return [(s*x,y) for x,y in a]
            arm((.537*s,1.827),(.762*s,2.101),(.64*s,1.969),(.954*s,2.42))
            panel(s*.848,3.182,.28,.10,.025,RIM,.034)
            for dx in (.804,.899):
                m.disc(f(s*dx,3.182,.05),(.19*s,.24,1),.028,'e6e0ca','headlight',n=8)
            # 'Shi' headlamp frame: tilted upper bar, dogleg and enclosed light pod.
            patch(reflect([(.426,1.648),(1.065,1.706),(.917,1.368),(.713,1.292),(.475,1.305)]),RIM,.023)
            patch(reflect([(.476,1.607),(1.021,1.663),(.886,1.411),(.704,1.354),(.522,1.359)]),'485564',.033)
            line(reflect([(.474,1.616),(.75,1.645),(1.015,1.668),(.904,1.395),(.663,1.352),
                          (.524,1.347),(.474,1.616)]),'91282f',.046,.018)
            line(reflect([(.457,1.623),(.719,1.651),(1.021,1.67),(.9,1.395),(.519,1.341),
                          (.47,1.605)]),'ff2934',.05,.012)
            line(reflect([(.863,1.667),(.716,1.54),(.573,1.481)]),'b6c0c4',.048,.015)
            line(reflect([(.46,1.619),(.714,1.647),(.997,1.67)]),'ff292a',.066,.018)
            patch(reflect([(.477,1.608),(.766,1.635),(.699,1.568),(.5,1.518)]),'fe2c31',.055,'taillight')
            lamp(s*.84,1.508,.077)
            lamp(s*.664,1.437,.051)

def front(m,key,root,end):
    tj=key=='tj1'
    base=end-(1.431 if tj else 1.34)
    z=base-(.65 if tj else .482)
    w=1.042 if tj else .825
    sides=[oval(z,2.365,w-.265,.915,.062)]
    if tj:
        windows=[oval(-.409,2.372,1.079,.946,.054),oval(.664,2.427,.434,.922,.045)]
    else:
        slit=[(1.95,.457,1.002),(1.964,.421,1.039),(1.989,.400,1.047),
              (2.868,.406,1.023),(2.9,.423,1.004),(2.912,.442,.98)]
        windows=[oval(0,2.365,.466,.981,.032),slit,[(y,-r,-l) for y,l,r in slit]]
    with openings(m,windows,sides):
        f,base=shape(m,key,root,end)
        cab_sides(m,key,root,base)
        cabin_trim(m,root,base,sides,w,MODELS[key]['accent'])
        # Tuck the lower corner of the Shijiazhuang liner behind the
        # narrower silver waist rather than extrapolating the glass face.
        def inside(x,y):
            inset=0 if tj else .245*max(0.,1.724-y)*max(0.,(abs(x)-.78)/.327)
            return f(x,y,-.047-inset)
        # Side returns of the cab moulding meet the windscreen mullions.
        for sign in (-1,1):
            contour=[(1.333,base),(1.293,base+.232),(1.21,base+.415),(1.056 if tj else 1.107,base+.536)]
            for a,b in zip(contour,contour[1:]):
                m.face([(sign*x,y,t) for (x,t),y in [(a,1.009),(b,1.009),(b,3.087),(a,3.087)]],
                       IRON,'interior',(-sign,0,-1))
            x=sign*contour[-1][0]
            for y,Y in [(1.009,1.724),(1.724,1.919),(1.919,3.047),(3.047,3.11)]:
                m.face([(x,y,base+.536),(x,Y,base+.536),inside(x,Y),inside(x,y)],
                       IRON,'interior',(-sign,0,-1))
            m.box(sign*.971,3.027,base-.021,sign*1.25,3.135,base+.373,IRON,'interior')
        for j in range(13):
            x0,x1=contour[-1][0]*(2*j/13-1),contour[-1][0]*(2*(j+1)/13-1)
            for y,Y,c in [(1,1.724,'45515f'),(1.724,1.919,'283442'),(1.919,3.047,'24303a'),(3.047,3.11,'647784')]:
                m.face([inside(x0,y),inside(x1,y),inside(x1,Y),inside(x0,Y)],c,'interior',(0,0,-1))
        m.box(-1.115,3.072,base-.04,1.115,3.104,end-.725,'a4acb6','interior')
    for sign in (-1,1):
        glazed(m,sides[0],lambda a,b,d:(sign*(1.426+d),b,a),(sign,0,0),1,True)
    for win in windows:
        glazed(m,win,lambda x,y,d:f(x,y,.017+d),(0,0,1),7 if win[0][2]-win[0][1]>.75 else 4)
    # Exit lever, top emergency release and engraved fasteners.
    hand=.407 if tj else .251
    for y in (1.322,1.582):
        m.rod(f(hand,y,-.041),f(hand,y,-.118),.025,_ALLOY,'interior')
    m.rod(f(hand,1.322,-.118),f(hand,1.582,-.118),.022,_ALLOY,'interior')
    for x in ((.321,.989) if tj else (-.331,.331)):
        for y in (1.342,1.726,2.867,3.222):
            m.disc(f(x,y,.033),(0,0,1),.0091,'73828b',n=8)
    # Textured sill padded up to the driver side of the screen.
    dz,dx=desk(key)
    for j in range(9):
        x=dx-.479+.958*j/9
        X=x+.958/9
        m.face([(x,1.771,root+dz+.196),(X,1.771,root+dz+.196),
                f(X,1.822,-.049),f(x,1.822,-.049)],_DASH,'interior',(0,1,0))
    cab_base(m,root+dz,end)
    m.rod((dx-.411,2.988,end-.816),(dx+.411,2.988,end-.816),.027,'35424f','interior')
    for s in (-1,1):
        m.box(dx+.404*s,2.941,end-.871,dx+.437*s,3.073,end-.765,EDGE,'interior')
    for i in range(4):
        y=1.797+i*.008
        m.rod(f(dx-.295,y,-.167+i*.022),f(dx+.295,y,-.167+i*.022),.0055,RIM,'interior',6)
    skirt(m,key,root,end)
    instruments(m,key,f)
