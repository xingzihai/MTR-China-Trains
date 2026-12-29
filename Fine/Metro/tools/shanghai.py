"""Shanghai A stock. 01A03 Adtranz rebuild, 02A05 Zhuzhou 'Green Lantern'."""
from coaches import side, rounded

RED='e21e32'
WHITE='f0f0ec'
SILVER='c5cbce'
LIME='b2da14'
INK='131b22'
TYRE='242c32'
STEEL='929ea8'
CHARCOAL='3a4047'
MIRROR='a7b6ba'
DARK='444e56'
MODELS={
    'sh1':dict(city='上海',line='1',model='01A03',train='A',doors=5,
        head=25.81,mid=22.8,nose=2.78,bands=[(1.466,WHITE),(1.677,RED),(3.09,WHITE)],
        door='bands',accent='da192f',seat='50779d',number='01018',dest='莘庄',start='富锦路',
        via=['共康路','上海火车站','人民广场','徐家汇','上海南站','莲花路'],
        consist='HPMPMPMT',note='老八 · 白底红腰带、分体风挡和矩形灯箱',
        sources=['https://china-emu.cn/Trains/UrbanRails/Model/M-208-T.html',
                 'https://www.china-emu.cn/UrbanRails/Line/310001/',
                 'https://commons.wikimedia.org/wiki/File:01018_entering_Wenshui_Road_(20251027201430).jpg']),
    'sh2':dict(city='上海',line='2',model='02A05',train='A',doors=5,
        head=25.81,mid=22.8,nose=3.12,bands=[(1.478,SILVER),(1.668,LIME),(3.09,SILVER)],
        door='bands',accent='83b428',seat='83ac49',number='02092',dest='蟠祥路',start='浦东1号2号航站楼',
        via=['广兰路','龙阳路','陆家嘴','人民广场','静安寺','虹桥火车站'],
        consist='HPMPMMPT',note='绿灯侠 · 炭灰弧面和黄绿色灯眉',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-203-T.html',
                 'https://www.china-emu.cn/UrbanRails/Line/310002/',
                 'https://sghexport.shobserver.com/html/baijiahao/2024/02/25/1261979.html',
                 'https://crrcgc.cc/crrcgc/2018-07/23/article_0CCA8E4BD69C4C21A80B664531A07030.html'])
}

# Shared Shanghai cab details. Side and front apertures are clipped through
# layered liveries; seals and metal reveals then overlap each open edge.
from contextlib import contextmanager
from math import cos, sin, pi
from aperture import split, planes

I='interior'
def desk(key):
    return (1.22 if key=='sh1' else 1.36, -.53)

def _corners(x,y,w,h,r):
    pts=[]
    for j,(i,k) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for t in range(5):
            a=pi*(j*.5+t/8)
            pts.append((x+i*(w*.5-r)+r*cos(a),y+k*(h*.5-r)+r*sin(a)))
    return pts

@contextmanager
def _cutouts(m,root,sidewin,frontwin=None):
    masks=[]
    # Local cut outline leaves sufficient overlap beneath even the curved
    # corners of the rubber lip. Both front windows are mirrored.
    for is_side,win in [(True,sidewin),(False,frontwin)]:
        if win is None:continue
        u,v,w,h,_=win
        for s in (-1,1):
            x=u+root if is_side else u*s
            l,r=x-w*.5-.003,x+w*.5+.003
            b,t=v-h*.5-.003,v+h*.5+.003
            edges=planes([(l,b),(r,b),(r,t),(l,t)])
            masks.append((s,is_side,l,r,b,t,edges))
    call=m.face
    def emit(points,c,g='body',normal=None,uv=None):
        pts=list(points)
        if g not in ('body',I) or len(pts)<3:return call(pts,c,g,normal,uv)
        xx,yy,zz=zip(*pts)
        hits=[]
        for s,side,l,r,b,t,edges in masks:
            if max(yy)<=b or min(yy)>=t: continue
            if side and min(x*s for x in xx)<1.245: continue
            if not side and max(zz)<root+1.51: continue
            vals=zz if side else xx
            if max(vals)<=l or min(vals)>=r:continue
            hits.append((side,edges))
        if not hits:return call(pts,c,g,normal,uv)
        def flip(p,side):return (p[2],p[1],p[0])+p[3:] if side else p
        for i in range(1,len(pts)-1):
            parts=[[tuple(pts[j])+(tuple(uv[j]) if uv else ()) for j in (0,i,i+1)]]
            for side,edges in hits:
                result=[]
                for part in parts:
                    outside,_=split([flip(p,side) for p in part],edges)
                    result.extend([flip(p,side) for p in poly] for poly in outside if len(poly)>=3)
                parts=result
            for poly in parts:
                call([p[:3] for p in poly],c,g,normal,[p[3:] for p in poly] if uv else None)
    m.face=emit
    try:yield
    finally:
        if getattr(call,'__self__',None) is m:del m.face
        else:m.face=call

def _gasket(m,point,normal,win,flank=False):
    u,v,w,h,r=win
    reverse=tuple(-v for v in normal)
    def rim(grow,d):
        return [point(x,y,d) for x,y in _corners(u,v,w+2*grow,h+2*grow,r+grow*.58)]
    outer=.039 if flank else .046
    rings=[(.044,outer-.009,None),(.036,outer+.003,'1b242c'),
           (.025,outer+.005,'70818a'),(.013,outer+.005,'182329'),
           (.003,outer-.004,'414955'),(.0,outer-.026,'131f27'),
           (.0,-.084,'343c44'),(.015,-.1,'222d35'),(.043,-.107,'485562')]
    prior=None
    for k,(size,d,c) in enumerate(rings):
        ring=rim(size,d)
        if prior:
            for i in range(len(ring)):
                strip=[prior[i-1],prior[i],ring[i],ring[i-1]]
                n=normal if k<6 else reverse
                if k in (5,6):
                    # Radial wall faces point into the aperture.
                    a=point(u,v,.013)
                    n=tuple(a[j]-ring[i][j] for j in range(3))
                m.face(strip,c,'body' if k<=5 else I,n)
        prior=ring
    # Individual vertical strips preserve windscreen curvature. Horizontal
    # strips meet the rounded corners exactly, including on the side doors.
    xs=[u-w/2+r+(w-2*r)*j/9 for j in range(10)]
    for j in range(1,5):
        xs.append(u-w/2+r-r*sin(j*pi/8))
        xs.append(u+w/2-r+r*sin(j*pi/8))
    xs.sort()
    for d,c,n in ((.016,'28495c58',normal),(.009,'83a6b621',reverse)):
        previous=None
        for x in xs:
            off=max(0,abs(x-u)-w/2+r)
            lo=v-h/2+r-(max(0,r*r-off*off))**.5
            hi=2*v-lo
            col=[point(x,lo+(hi-lo)*j/4,d) for j in range(5)]
            if previous:
                for i in range(4):
                    m.face([previous[i],col[i],col[i+1],previous[i+1]],c,'glass',n)
            previous=col

def _side_glass(m,root,window):
    z,y,w,h,r=window
    for s in (-1,1):
        p=lambda u,v,d: (s*(1.42+d),v,root+u)
        _gasket(m,p,(s,0,0),window,True)
        m.box(*p(z-w*.5-.031,y-h*.5-.043,-.102),*p(z+w*.5+.031,y-h*.5-.012,-.135),'687987',I)
        for sign in (-1,1):
            x=z+sign*(w*.5+.023)
            for Y in (y-h*.365,y+h*.365):
                m.disc(p(x,Y,-.109),(-s,0,0),.008,'97aab7',I,n=7)
        # Sliding upper strip and finger latch.
        m.box(*p(z-w*.5,y+h*.29,-.021),*p(z+w*.5,y+h*.29+.019,-.008),'415260',I)
        m.box(*p(z+.03,y+h*.29,-.057),*p(z+.118,y+h*.29+.028,-.006),'889ca9',I)

def _fitout(m,root,face,reach):
    # Dipped steps round the column, demister shelf, grille vents, door
    # release levers and cabin ceiling. Keep room for the driver's desk.
    for s in (-1,1):
        edge=[.0,.357,.616,.89,1.137,1.298]
        for x,X in zip(edge,edge[1:]):
            a,b=face(s*x,1,-.012),face(s*X,1,-.012)
            m.face([(s*x,1,root+reach+.108),(s*X,1,root+reach+.108),b,a],
                   '4a5661@rubber',I,(0,1,0))
        for x,X in zip(edge[1:-1],edge[2:]):
            d=root+(reach+.286 if s<0 else reach-.185)
            p=face(x*s,1.698,-.078)
            q=face(X*s,1.698,-.078)
            r=(X*s,1.671,min(d,q[2]-.023))
            t=(x*s,1.671,min(d,p[2]-.023))
            m.face([p,q,r,t],'282828@leather',I,(0,1,0))
            m.face([r,t,(t[0],1,t[2]),(r[0],1,r[2])],'52606b',I,(0,0,-1))
        for j in range(7):
            x=.561+j*.064
            m.box(x*s,3.083,root+.216,(x+.038)*s,3.096,root+.51,'303e46',I)
        m.box(.472*s,3.096,root+.101,1.056*s,3.143,root+.607,'61727f',I)
        m.box(.072*s,3.093,root+.14,.301*s,3.14,root+.383,'808e96',I)
        m.box(.103*s,3.089,root+.163,.273*s,3.1,root+.359,'ffefd2','light')
    for y,Y in ((1.04,1.32),(1.32,1.67),(1.67,2.16),(2.16,2.63),(2.63,3.094)):
        m.face([face(x,h,-.104) for x,h in [(-.315,y),(.315,y),(.315,Y),(-.315,Y)]],'a9b3bc',I,(0,0,-1))
    def panel(y,w,h,c,d):
        m.face([face(x,t,-d) for x,t in _corners(0,y,w,h,.019)],c,I,(0,0,-1))
    panel(2.444,.503,.298,'374354',.125)
    panel(2.444,.475,.273,'cfdadf',.129)
    panel(2.491,.425,.038,'bb2f3e',.133)
    m.label([face(x,y,-.136) for x,y in [(.203,2.448),(.203,2.366),(-.203,2.366),(-.203,2.448)]],
            '紧急疏散门','8f2c34','cfdadf',I)
    panel(2.131,.38,.243,'566275',.132)
    for x in (-.126,.126):
        m.rod(face(x,2.088,-.132),face(x,2.088,-.193),.021,'bac5ca',I,n=8)
    m.rod(face(.128,2.088,-.195),face(-.128,2.088,-.195),.021,'bf3842',I,n=8)

# roof section at the joint, in (height, half-width)
ROOF=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
      (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
NEW=[(.39,.505),(1.01,.448),(1.304,.45),(1.91,.492),
     (3.09,.754),(3.175,.779),(3.322,.849),(3.454,.956),
     (3.54,1.088),(3.582,1.231),(3.608,1.329),(3.616,1.398)]
OLD=[(.662,.509),(1.32,.49),(3.322,.788),(3.454,.831),
     (3.54,.879),(3.582,.926),(3.608,1.019),(3.616,1.09)]


def at(pts,v):
    # Monotone cubic interpolation resolves the crown without overshooting
    # the body width or introducing a ridge at the waist.
    if pts is OLD and 1.32<=v<=3.322:
        return .49+.298*(v-1.32)/2.002
    if v<=pts[0][0]:return pts[0][1]
    for j,((a,h),(b,H)) in enumerate(zip(pts,pts[1:])):
        if v>b:continue
        def slope(i):
            return (pts[i+1][1]-pts[i][1])/(pts[i+1][0]-pts[i][0])
        def vel(i):
            if i==0:return slope(0)
            if i==len(pts)-1:return slope(i-1)
            p,q=slope(i-1),slope(i)
            return 0 if p*q<=0 else 2*p*q/(p+q)
        t=(v-a)/(b-a)
        return h+(H-h)*t*t*(3-2*t)+(b-a)*t*(1-t)*((1-t)*vel(j)-t*vel(j+1))
    return pts[-1][1]


def projection(end,new):
    # Old fleet has a flat front and short bevelled corners. Later cabs have
    # a compound wraparound face and much more pronounced sweep at the waist.
    def face(x,y,relief=0):
        v=abs(x)
        bow=(.082*v*v+.172*v**6/1.42**6) if new else 0
        radius=.195 if new else .127
        bevel=max(0,(v-1.42+radius)/radius)
        return x,y,end-at(NEW if new else OLD,y)-bow-radius*bevel*bevel+relief
    return face


def slab(m,f,x,y,w,h,d,color,g='body',r=.025):
    m.face([f(u,v,d) for u,v in _corners(x,y,w,h,min(r,w*.49,h*.49))],color,g,(0,0,1))


def lettering(m,f,x,y,w,h,d,text,ink,ground,lit=False,font='din'):
    pts=[f(x+i*w/2,y+j*h/2,d) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]]
    m.label(pts,text,ink,ground,'light' if lit else 'body',font=font)


def patch(m,f,points,d,c,g='body'):
    m.face([f(x,y,d) for x,y in points],c,g,(0,0,1))


def emblem(m,f,y,new):
    # Machined roundel with the opposed peaks of the old Shanghai monogram.
    x0=0
    for r,c,z in [(.154,INK,.024),(.147,'e8e9e7',.027),(.138,'da2533',.031)]:
        m.disc(f(x0,y,z),(0,.16,1),r,c,n=26)
    for s in (-1,1):
        xy=[(-.13,.011),(-.094,.011),(-.062,.043),(-.031,.011),(.031,.011),
            (.062,.043),(.094,.011),(.13,.011)]
        top=[(-.13,.042),(-.093,.052),(-.062,.091),(-.02,.052),(.02,.052),
             (.062,.091),(.093,.052),(.13,.042)]
        for i in range(1,len(xy)):
            m.face([(x,y+s*t,f(0,y,.036)[2]-.16*s*t)
                    for x,t in (top[i-1],xy[i-1],xy[i],top[i])],
                   'fbfbf3' if not new else 'e6e3d8',normal=(0,0,1))


def cowl(m,key,root,f):
    new=key=='sh2'
    spec=MODELS[key]
    shade=SILVER if new else WHITE
    bottom=.416 if new else .685
    # Match the two independent windscreen shapes and their roof intersections.
    ys=sorted(set([bottom,.757,.886,.91,1.01,1.172,1.304,1.32,1.466,1.478,1.668,
                   1.677,1.91,2.775]+[h for h,w in ROOF]))
    ys=sorted(set(ys+[1.56,1.805,2.136,2.462,2.948,3.24,3.386,3.504,3.561,3.598,3.612]))
    cols=[0,.185,.369,.438,.517,.615,.70,.81,.94,1.05,1.135,1.19,1.226,1.265,1.291,1.313,
          1.328,1.349,1.37,1.386,1.401,1.411,1.42]
    for s in [-1,1]:
        for y,Y in zip(ys,ys[1:]):
            w=at(ROOF,y) if y>=3.09 else 1.42
            W=at(ROOF,Y) if Y>=3.09 else 1.42
            center=(y+Y)*.5
            col=next((c for h,c in spec['bands'] if center<=h),shade)
            if Y<.91: col='afb6b7' if new else '394147'
            for x,X in zip(cols,cols[1:]):
                if w<=x: break
                if new and X<=.70 and Y<=.757: continue
                a,b,c,d=min(x,w),min(X,w),min(X,W),min(x,W)
                color=shade if new else col
                if new and X<=1.19 and (y>=1.56 or (X<=1.05 and y>=1.466) or (X<=.639 and y>=1.32)):
                    color=CHARCOAL
                if not new and Y<=.757: color='272d31'
                m.face([f(s*a,y),f(s*b,y),f(s*c,Y),f(s*d,Y)],color,
                       normal=(s*.15,.2,1))
                if 1.01<=y<3.175:
                    inside='313e48' if Y>=1.91 else '9eadb9'
                    m.face([f(s*a,y,-.068),f(s*b,y,-.068),f(s*c,Y,-.068),f(s*d,Y,-.068)],
                           inside,I,(-s*.15,-.2,-1))
            p=f(w*s,y)
            q=f(W*s,Y)
            # Return along side to the root, with a swept rear cut on chin skirts.
            rear=lambda v: root+max(0,min(1,(.91-v)/.23))*(1.72 if new else 1.18)
            m.face([p,q,(W*s,Y,rear(Y)),(w*s,y,rear(y))],col,normal=(s,1,0))
            if 1.01<=y<3.175:
                m.face([(p[0]-.069*s,y,p[2]-.025),(q[0]-.069*s,Y,q[2]-.025),(s*(W-.069),Y,root),(s*(w-.069),y,root)],
                       '70808d' if y<1.91 else '4e5c6a',I,(-s,0,0))
            if y<.91:
                m.face([(w*s,y,rear(y)),(W*s,Y,rear(Y)),(0,Y,rear(Y)),(0,y,rear(y))],
                       DARK,normal=(0,-1,-1))
        for x,X in zip(cols,cols[1:]):
            if new and X<=.70: continue
            m.face([f(s*x,bottom),f(s*X,bottom),(s*X,bottom,root+1.8),
                    (s*x,bottom,root+1.8)],DARK,normal=(0,-1,0))
        if new:
            m.face([f(.70*s,.416),f(.7*s,.757),(.70*s,.757,root+1.5),
                    (.70*s,.416,root+1.5)],TYRE,normal=(-s,0,0))


def crew_side(m,key,s,root):
    new=key=='sh2'
    z=root+(.963 if new else 1.071)
    width=.929 if new else .847
    color=SILVER if new else WHITE
    def shape(z,y,w,h,x,c,r=.045):
        m.face([(s*x,b,a) for a,b in rounded(z,y,w,h,r)],c,normal=(s,0,0))
    if new:
        # Light-metal strip below the external driver's door.
        m.box(1.421*s,.885,root+.081,1.444*s,.961,root+1.659,'838e93')
        m.face([(s*1.422,y,z+d) for d,y in [(-.673,1.75),(.796,1.75),
                (.742,2.911),(.675,3.014),(-.673,3.014)]],DARK,normal=(s,0,0))
    shape(z,2.022,width+.04,2.043,1.426,TYRE,.109)
    shape(z,2.022,width,2.005,1.428,color,.095)
    shape(z,1.573,width,.19 if new else .211,1.431,LIME if new else RED,.002)
    shape(z,2.405,width-.139,1.092,1.432,INK,.094)
    shape(z,2.405,width-.186,1.034,1.436,STEEL,.092)

    # Pull bars, latch, hinge heads and a two-step boarding stirrup.
    for d in [-1,1]:
        r=z+d*(width*.5+.071)
        for y in [1.386,1.928]:
            m.rod((1.418*s,y,r),(1.475*s,y,r),.019,TYRE,n=6)
        m.rod((1.475*s,1.386,r),(1.475*s,1.928,r),.016,STEEL,n=6)
        m.box(1.27*s,.576,z+.273*d,1.39*s,.933,z+.273*d+.029,DARK)
        for y in (1.158,1.816,2.736):
            m.box(s*1.437,y,r-.01,s*1.455,y+.068,r+.01,STEEL)
    m.box(1.253*s,.558,z-.287,1.417*s,.589,z+.308,STEEL)
    m.box(1.252*s,.87,z-.33,1.44*s,.913,z+.334,DARK)
    m.box(1.429*s,1.734,z-.335,1.455*s,1.774,z-.214,INK)
    if not new:
        m.label(side(s,root+.27,1.938,.437,.142,1.427),'99061',INK,WHITE,font='din')


def coupling(m,key,end):
    new=key=='sh2'
    y=.597 if new else .548
    m.box(-.69,.423,end-.989,.69,.791,end-.849,'14181e')
    m.rod((0,y,end-.91),(0,y,end-.09),.129,'43484e',n=10)
    m.box(-.391,y-.133,end-.296,.391,y+.172,end-.079,DARK)
    m.box(-.281,y-.128,end-.168,.258,y+.134,end-.055,'777f80')
    m.rod((-.102,y,end-.158),(-.102,y,end-.008),.064,MIRROR)
    m.disc((.117,y,end-.051),(0,0,1),.101,INK)
    m.disc((.127,y,end-.048),(0,0,1),.063,'414749')
    m.box(-.349,y+.133,end-.284,.365,y+.179,end-.046,STEEL)
    for s in [-1,1]:
        m.box(.31*s,y-.092,end-.091,.392*s,y+.144,end-.061,STEEL)
        m.box(.341*s,y-.009,end-.06,.369*s,y+.044,end-.057,'eab947')
        curve=[(s*x,h,end-z) for x,h,z in [(.442,.701,.56),(.535,.463,.506),
              (.46,.321,.345),(.322,.282,.282),(.254,.337,.201),(.261,.55,.206)]]
        from detail.running import hose
        hose(m,curve,.024,TYRE)
        m.rod(curve[0],(s*.442,.732,end-.562),.034,'a7acb0@metal',n=8)
        for x in (.235,.312):
            m.disc((s*x,y+.155,end-.042),(0,0,1),.013,INK,n=6)
        if not new:
            m.box(.684*s,.69,end-.806,1.31*s,.833,end-.49,DARK)
            for j in (0,1):
                m.box(.699*s,.725+j*.062,end-.499,1.295*s,.738+j*.062,end-.482,STEEL)

def wiper(m,f,s,x,y):
    # Twin pivot shafts and a segmented blade sit just clear of the
    # compound curve. The parked blade clears the offset driver's eye.
    X=s*(x+.185)
    for i in range(2):
        u=s*(x+.058*i)
        m.rod(f(u,y,.041),f(u,y,.071),.026,TYRE,n=9)
        m.disc(f(u,y,.072),(0,.168,1),.018,'97a8b2',n=6)
        m.rod(f(u,y,.07),f(X+s*(i-.5)*.052,y+.61,.066),.011,INK,n=6)
    m.rod(f(X-.064,y+.61,.066),f(X+.064,y+.61,.066),.015,TYRE,n=6)
    for j in range(4):
        def p(k,d):return f(X+s*(.015+.013*k),y+.154+k*.20,d)
        m.rod(p(j,.051),p(j+1,.051),.012,INK,n=6)
        m.rod(p(j,.066),p(j+1,.066),.007,'4d5d66',n=5)
    m.disc(f(X,y+.612,.083),(0,.173,1),.011,'c8d1d0',n=6)


def classic(m,f):
    # Flat centre escape leaf, its silver fascia, paired top running lights
    # and separate lamp boxes are the main visual cues of the 1990s fleet.
    for s in (-1,1):
        for lo,hi in [(.768,1.32),(1.32,3.29)]:
            patch(m,f,[(s*x,y) for x,y in [(.322,lo),(.343,lo),(.343,hi),(.322,hi)]],.009,INK)
        slab(m,f,.821*s,2.50,.943,1.563,.009,TYRE,r=.08)
        slab(m,f,.821*s,2.50,.916,1.536,.015,'667175',r=.071)
        slab(m,f,.821*s,2.50,.893,1.512,.018,INK,r=.062)
        for i,col in enumerate(['ffda89','fa4b33']):
            pos=(.87+.178*i)*s
            m.disc(f(pos,3.121,.026),(0,.149,1),.08,'78858b')
            m.disc(f(pos,3.121,.028),(0,.149,1),.071,'2e363e')
            m.disc(f(pos,3.121,.032),(0,.149,1),.053,'d29547' if i==0 else '92282b')
            m.disc(f(pos,3.121,.035),(0,.149,1),.05,col,'headlight' if not i else 'taillight')
        if s<0:
            lettering(m,f,-.866,2.912,.604,.148,.029,'莘 庄','192128','f8f1d4',True,'bold')
        else:
            lettering(m,f,.866,2.912,.566,.163,.029,'0118','f7de8c',INK,True)
        # Recessed rectangular headlamp and red circular tail marker.
        for off,w,h,d,c in [(.868,.796,.348,.011,INK),(.868,.76,.312,.021,DARK),
                           (.868,.735,.29,.029,TYRE),(.965,.468,.237,.036,'baa986'),
                           (.965,.403,.212,.041,STEEL),(.965,.344,.17,.052,'fff0bb')]:
            slab(m,f,s*off,1.201,w,h,d,c,r=.048)
        slab(m,f,s*.965,1.201,.327,.16,.059,'fff8dd','headlight',r=.044)
        for j in range(9):
            x=.825+j*.035
            m.face([f(s*(x+d),y,.063) for d,y in [(0,1.136),(.009,1.136),(.009,1.267),(0,1.267)]],
                   'eed59a','headlight',(0,0,1))
        for layer,col in enumerate(['823336','bf273c','fc2d31']):
            m.disc(f(.627*s,1.201,.04+layer*.006),(0,0,1),.118-.012*layer,col,
                    'taillight' if layer==2 else 'body',n=16)
        for x in [.51,1.225]:
            for h in [1.096,1.318]:
                m.disc(f(s*x,h,.044),(0,0,1),.013,'cedbe1',n=6)
    slab(m,f,0,2.502,.657,1.592,.011,'687477',r=.037)
    slab(m,f,0,2.504,.618,1.571,.017,'566168',r=.022)
    emblem(m,f,1.986,False)
    lettering(m,f,0,1.21,.569,.139,.004,'01018',TYRE,WHITE)


def pane(m,f,s,p):
    # Curved windscreens follow roof rake, including narrow grey rubber reveals.
    def area(u,v,z):
        x=.345+.779*u
        bot=1.806+.073*u
        top=3.216-.092*u
        return f(s*x,bot+(top-bot)*v,z)
    def grid(l,r,b,t,col,d,cut=.037):
        ux=[l,l+cut,l+.19*(r-l),l+.45*(r-l),l+.68*(r-l),r-.103*(r-l),r-cut,r]
        for j,(u,U) in enumerate(zip(ux,ux[1:])):
            low,high=b,t
            drop1=cut*.71 if j==0 else 0
            drop2=cut*.71 if j==len(ux)-2 else 0
            for y,Y in zip([low,.34,.71],[.34,.71,high]):
                m.face([area(u,y+drop1*(y==b),d),area(U,y+drop2*(y==b),d),
                        area(U,Y-drop2*(Y==t),d),area(u,Y-drop1*(Y==t),d)],col,
                       normal=(.13*s,.2,1))
    grid(0,1,0,1,INK,.021)
    grid(.028,.982,.024,.982,CHARCOAL,.026)
    if s<0:
        m.disc(area(.31,.877,.039),(s*.119,.27,1),.055,'697981')
        m.disc(area(.31,.877,.042),(s*.119,.27,1),.041,'cfbb85','headlight')
    else:
        banner=[area(.097,.94,.049),area(.097,.819,.049),
                area(.90,.819,.049),area(.90,.94,.049)]
        m.label(banner,p['dest'],'ffb64c','281d20','light',font='bold')


def glider(m,f,s):
    # A lime moustache sweeps out from the bottom edge of the dark fascia.
    # Front glass grows into two chevron shaped sealed lighting units.
    rows=[(0,1.229,1.299),(.43,1.241,1.311),(.639,1.265,1.335),
          (.712,1.251,1.347),(.808,1.178,1.37),(.88,1.176,1.391),
          (.979,1.205,1.429),(1.069,1.25,1.464),(1.121,1.289,1.495),
          (1.168,1.336,1.512),(1.206,1.374,1.488),(1.225,1.415,1.46)]
    for (x,a,b),(X,A,B) in zip(rows,rows[1:]):
        for dy,h,col,z in [(-.011,.013,'617029',.012),(0,0,LIME,.017)]:
            patch(m,f,[(s*x,a+dy),(s*X,A+dy),(s*X,B+h),(s*x,b+h)],z,col)
    rows=[(.755,1.315,1.324),(.812,1.239,1.336),(.877,1.219,1.355),
          (.982,1.257,1.399),(1.069,1.294,1.432),(1.124,1.333,1.461),
          (1.166,1.396,1.462),(1.179,1.419,1.434)]
    for (x,a,b),(X,A,B) in zip(rows,rows[1:]):
        patch(m,f,[(s*x,a),(s*X,A),(s*X,B),(s*x,b)],.023,INK)
        patch(m,f,[(s*x,a+.01),(s*X,A+.01),(s*X,B-.007),(s*x,b-.007)],.026,STEEL)
    for j,(x,y) in enumerate([(.856,1.285),(.986,1.333),(1.108,1.395)]):
        n=(.265*s,-.007,1)
        m.disc(f(s*x,y,.037),n,.057,'9aa6aa',n=15)
        m.disc(f(s*x,y,.04),n,.052,DARK,n=14)
        m.disc(f(s*x,y,.046),n,.043,'8b292e' if j==0 else 'd9dfd3',n=12)
        m.disc(f(s*x,y,.051),n,.037,'ed2738' if j==0 else 'fff8cd',
                'taillight' if j==0 else 'headlight',n=12)


def modern(m,f,p):
    # Silvery elliptic cab skin with a continuous dark wrap over the windscreen.
    for s in (-1,1):
        cols=[(0,1.286),(.436,1.295),(.639,1.317),(.822,1.353),(.964,1.401),
              (1.071,1.457),(1.132,1.484),(1.174,1.492),(1.19,1.561)]
        for (x,y),(X,Y) in zip(cols,cols[1:]):
            levels=[(y,Y),(1.91,1.91),(3.09,3.09)]
            for (a,b),(A,B) in zip(levels,levels[1:]):
                patch(m,f,[(s*x,a),(s*X,b),(s*X,B),(s*x,A)],.007,CHARCOAL)
        pane(m,f,s,p)
        glider(m,f,s)
        for a,b in [(.769,1.304),(1.304,1.91),(1.91,3.09),(3.09,3.188)]:
            patch(m,f,[(s*x,y) for x,y in [(.311,a),(.326,a),(.326,b),(.311,b)]],.022,INK)
        patch(m,f,[(s*x,y) for x,y in [(.326,3.188),(.311,3.188),(.283,3.23),(.291,3.244)]],
              .022,INK)
        patch(m,f,[(s*x,y) for x,y in [(0,3.239),(.283,3.23),(.291,3.244),(0,3.253)]],.023,INK)
        for x,X in zip([0,.44,.94,1.16,1.29],[.44,.94,1.16,1.29,1.37]):
            patch(m,f,[(s*x,.935),(s*X,.935),(s*X,.952),(s*x,.952)],.014,TYRE)
        # External skirt louvers.
        slab(m,f,1.017*s,.798,.316,.24,.019,TYRE,r=.02)
        for j in range(4):
            y=.712+j*.054
            patch(m,f,[(s*1.154,y),(s*.909,y),(s*.909,y+.023),(s*1.154,y+.023)],.054,'69737b')
            m.face([f(s*x,Y,d) for x,Y,d in [(1.156,y+.023,.054),(.909,y+.023,.054),
                                             (.909,y+.04,.021),(1.156,y+.04,.021)]],
                   STEEL,normal=(0,1,0))
    emblem(m,f,1.687,True)
    lettering(m,f,0,1.418,.565,.137,.016,p['number'],'f3f5ef',CHARCOAL)


def front(m,key,root,end):
    new=key=='sh2'
    face=projection(end,new)
    window=(.963,2.405,.699,.986,.071) if new else (1.071,2.405,.614,.986,.073)
    wind=(.739,2.371,.694,.923,.071) if new else (.821,2.241,.85,.918,.054)
    with _cutouts(m,root,window,wind):
        cowl(m,key,root,face)
        for s in (-1,1):crew_side(m,key,s,root)
        if new:modern(m,face,MODELS[key])
        else:classic(m,face)
    for s in (-1,1):
        _gasket(m,lambda x,y,d:face(x*s,y,d),(0,0,1),wind)
        wiper(m,face,s,.683 if new else .721,1.754 if new else 1.679)
    _side_glass(m,root,window)
    _fitout(m,root,face,desk(key)[0])
    m.box(-1.328,3.116,root,1.328,3.166,root+1.367,'b2c1c8',I)
    coupling(m,key,end)
