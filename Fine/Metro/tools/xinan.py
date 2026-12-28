"""First-generation trains of Kunming, Guiyang and Nanning.
Cab panels are lofted over horizontal body sections. Escutcheons, trim and
windscreen glass conform to the curved skin in front of the driver's door.
"""
from math import sin,cos,pi,tau
from coaches import side,rounded
from aperture import planes,split

WHITE='eff1ee'
RED='ce2539'
JADE='169357'
LIME='8ac443'
MOSS='68b92c'
SILVER='bac5c9'
BLACK='141d24'
INK='0e1419'
STEEL='606c76'
WINDOW='284458'

MODELS={
 'km1':dict(city='昆明',line='1',model='KML1',train='B',doors=4,head=20.354,mid=19.52,nose=2.53,
    bands=[(1.391,'e2e6e8'),(1.676,RED),(1.751,WHITE),(1.795,RED),(3.09,'e2e6e8')],door='bands',
    accent=RED,seat='91c5d3',number='0129',start='北部汽车站',dest='大学城南',
    via=['火车北站','东风广场','环城南路','昆明火车站','斗南','春融街'],
    consist='HMMMMT',sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-700-T.html',
        'https://www.china-emu.cn/UrbanRails/Line/530102/','https://zh.wikipedia.org/wiki/昆明地铁首期工程车辆'],
    note='首期工程红白涂装，采用第三轨供电。示例为 1、2 号线贯通交路。'),
 'gy1':dict(city='贵阳',line='1',model='PM094',train='B',doors=4,head=20.9,mid=19.52,nose=2.86,
    bands=[(1.191,WHITE),(1.571,JADE),(1.626,WHITE),(1.759,LIME),(2.898,WHITE),(3.09,WHITE)],door='bands',
    accent=JADE,seat='81bf5b',number='01007',start='窦官',dest='小孟工业园',
    via=['林城西路','贵阳北站','喷水池','贵阳火车站','望城坡','长江路'],
    consist='HPMMPT',sources=['https://china-emu.cn/Trains/UrbanRails/Model/M-182-T.html',
        'https://www.china-emu.cn/UrbanRails/Line/520101/','https://www.sohu.com/a/152804417_162522'],
    note='浦镇「小媚眼」，双绿色带连接上挑的水滴形前灯。'),
 'nn1':dict(city='南宁',line='1',model='NN01',train='B',doors=4,head=19.94,mid=19.52,nose=2.48,
    bands=[(1.452,WHITE),(1.731,MOSS),(3.09,WHITE)],door='bands',
    accent='4baf37',seat='a9cf5c',number='0108',start='石埠',dest='火车东站',
    via=['西乡塘客运站','广西大学','火车站','朝阳广场','南湖','会展中心'],
    consist='HPMMPT',sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-902-T.html',
        'https://www.china-emu.cn/UrbanRails/Line/450101/','https://www.gxnews.com.cn/staticpages/20150919/newgx55fc9942-13599770.shtml'],
    note='绿城白底腰带涂装，灯罩弧线取意壮族绣球瓣。')
}

# Edge of the roof pressing; setbacks of the front fairings at the waist,
# base of the screen, rail of the destination display and the brow.
ARCH=[(.91,1.42),(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
SECTIONS={
 'km1':[(.91,.383),(1.065,.322),(1.21,.303),(1.67,.282),(1.94,.298),(2.97,.421),(3.23,.454),(3.32,.480),(3.51,.58),(3.616,.81)],
 'gy1':[(.91,.469),(1.046,.348),(1.333,.259),(1.585,.225),(1.772,.239),(1.956,.294),(2.724,.520),(3.166,.679),(3.380,.798),(3.539,.969),(3.616,1.204)],
 'nn1':[(.91,.352),(1.112,.279),(1.368,.249),(1.630,.270),(1.821,.303),(2.735,.466),(3.094,.553),(3.336,.642),(3.495,.756),(3.616,.985)]
}



def desk(key):
    return dict(km1=1.23,gy1=1.36,nn1=1.20)[key],0.


# All six rolling-stock types in xinan, jinhua and famous use the same
# laminated construction but their screen contours and curvatures differ.
def fair(seq):
    """Extra stations with shape-preserving cubic tangents."""
    def tangent(i,j):
        def slope(k):
            a,b=seq[k:k+2]
            return (b[j]-a[j])/(b[0]-a[0])
        if i<=0:return slope(0)
        if i>=len(seq)-1:return slope(i-1)
        a,b=slope(i-1),slope(i)
        return 2*a*b/(a+b) if a*b>0 else 0
    out=[]
    for i,(a,b) in enumerate(zip(seq,seq[1:])):
        out.append(a)
        dt=b[0]-a[0]
        out.append(((a[0]+b[0])*.5,)+tuple(
            .5*(a[j]+b[j])+dt*.125*(tangent(i,j)-tangent(i+1,j))
            for j in range(1,len(a))))
    return out+[seq[-1]]


def symmetrical(rows):
    return [(y,-w,w) for y,w in rows]


def quarter(z,y,w,h,r):
    a,b=z-w/2,z+w/2
    t=y+h/2
    v=y-h/2
    return [(v,a+r,b-r),(v+r*.293,a+.293*r,b-.293*r),
            (v+r,a,b),(t-r,a,b),(t-r*.293,a+.293*r,b-.293*r),(t,a+r,b-r)]


class Glazing:
    """Clip real openings in the local development (x,y) or (arc length,y).
    The front moulding, mask and interior returns all share that boundary.
    Positive depth points towards the glass exterior.
    """
    def __init__(self,m,surface,rows,normal=(0,0,1),depth=.032,inside=-.049,n=12):
        self.m=m
        self.pos=surface
        self.normal=normal
        self.inner=tuple(-x for x in normal)
        self.inside=inside
        self.holes=[]
        for aperture in rows:
            ring=[(b,y) for y,a,b in aperture]+[(a,y) for y,a,b in aperture[::-1]]
            walls=planes(ring)
            self.holes.append((min(x for x,y in ring),max(x for x,y in ring),
                               aperture[0][0],aperture[-1][0],walls))
            self._laminate(aperture,n,depth)

    def _laminate(self,rows,n,d):
        m=self.m
        p=self.pos
        lo,hi=rows[0][0],rows[-1][0]
        center=((rows[len(rows)//2][1]+rows[len(rows)//2][2])*.5,(lo+hi)*.5)
        # Edge lengths stay small round the sloping shoulders. The upper
        # strip has a deeper blue tint than the clear driver's sightline.
        def row(h,a,b):
            return [(a+(b-a)*i/n,h) for i in range(n+1)]
        def lip(a,b):
            def inset(point,r):
                x,y=point
                return (x+(center[0]-x)*r,y+(center[1]-y)*r)
            for k,l,i,j,c,g in [
                (d+.006,d+.006,-.036,.015,'17222b','body'),
                (d+.007,d+.008,-.021,-.011,'637482','body'),
                (d+.006,self.inside,.015,.015,'101821','interior'),
                (self.inside,self.inside-.006,.015,-.052,'394753','interior')]:
                pts=[p(*inset(a,i),k),p(*inset(b,i),k),p(*inset(b,j),l),p(*inset(a,j),l)]
                normal=self.normal if g=='body' else self.inner
                if i==j:
                    # Point into the aperture, even on part-cylindrical side panes.
                    u=p(*center,0)
                    normal=tuple(q-r for q,r in zip(u,pts[0]))
                m.face(pts,c,g,normal)
        for r in [rows[0],rows[-1]]:
            a=row(*r)
            for u,v in zip(a,a[1:]):lip(u,v)
        for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
            lip((l,y),(L,Y))
            lip((r,y),(R,Y))
            count=max(1,round((Y-y)/.22))
            last=row(y,l,r)
            for j in range(1,count+1):
                q=j/count
                h=y+(Y-y)*q
                nxt=row(h,l+(L-l)*q,r+(R-r)*q)
                sun=h>hi-.09
                for i in range(n):
                    sc=(last[i],last[i+1],nxt[i+1],nxt[i])
                    m.face([p(*v,d) for v in sc],'1c354d78' if sun else '25445659','glass',self.normal)
                    m.face([p(*v,d-.006) for v in sc],'6892b738' if sun else '86abc924','glass',self.inner)
                last=nxt

    def plate(self,poly,c,d=0,liner=None):
        if len(poly)<3:return
        x,y=zip(*poly)
        low,high,bottom,top=min(x),max(x),min(y),max(y)
        parts=[poly]
        for x0,x1,y0,y1,walls in self.holes:
            if x1<=low or x0>=high or y1<=bottom or y0>=top:continue
            parts=[v for p in parts for v in split(p,walls)[0] if len(v)>=3]
        for pts in parts:
            self.m.face([self.pos(x,y,d) for x,y in pts],c,'body',self.normal)
            if liner:
                self.m.face([self.pos(x,y,self.inside) for x,y in pts],liner,'interior',self.inner)


def side_light(m,s,root,panes):
    def skin(t,h,d):return ((1.42+d)*s,h,root+t)
    return Glazing(m,skin,panes,(s,0,0),.019,-.064,3)


def overhead(m,root,depth,tone):
    """Ceiling service area and vent louvers behind the front blind."""
    I='interior'
    z=root+depth
    m.box(-1.302,3.149,root,1.302,3.177,z,'c1c8ca',I)
    # Taper the corners under the front cap.
    for s in (-1,1):
        m.box(s*.371,3.104,z-.175,s*.962,3.15,z-.022,'475664',I)
        for k in range(4):
            m.box(s*.403,3.099,z-.15+.03*k,s*.923,3.106,z-.134+.03*k,'182a38',I)
        m.box(s*1.182,3.113,root+.112,s*1.315,3.151,z-.085,'475462',I)
        m.box(s*1.204,3.108,root+.162,s*1.287,3.115,z-.133,'f1f5f1','light')
    m.box(-.295,3.096,z-.179,.295,3.153,z-.018,'485666',I)
    m.box(-.25,3.091,z-.151,.25,3.097,z-.05,'1e303e',I)
    m.box(-.226,3.087,z-.128,-.183,3.093,z-.078,tone,I)
    for x in [-.137,-.052,.033,.118,.203]:
        m.disc((x,3.088,z-.102),(0,-1,0),.029,'bbc4cd',I,9)


def footwell(m,root,z,half,top):
    """Close off the passenger-facing edge of the raised windscreen deck."""
    I='interior'
    m.box(-half,1.002,z,half,top,z+.031,'3a4853',I)
    m.box(-half,top-.036,z-.008,half,top,z,'282828@leather',I)
    for s in (-1,1):
        m.box(s*half,.987,root,s*1.351,.996,z+.021,'394652',I)
        m.box(s*half,.996,z-.013,s*1.346,top,z,'657581',I)
        m.box(s*.874,1.131,z-.012,s*1.134,top-.098,z,'566471',I)
        for i in range(4):
            m.box(s*.897,1.291+.042*i,z-.017,s*1.11,1.312+.042*i,z-.012,'1e2a33',I)
        m.box(s*.908,1.188,z-.035,s*1.093,1.218,z-.013,'a7acb0@metal',I)


def optics(m,pos,x,y,r,d,tail=False):
    """Machined bezel, stepped reflector, lens and small convex highlight."""
    from mesh import sub,cross,unit,add,mul
    a=pos(x,y,d)
    n=unit(cross(sub(pos(x+.002,y,d),a),sub(pos(x,y+.002,d),a)))
    p=lambda dist:add(a,mul(n,dist))
    nseg=14 if tail else 18
    rings=[]
    for k,h,col in [(1.14,-.021,'151e28'),(1.12,.002,'222e38'),(1.02,.008,'b9c6cf'),(.928,.008,'516171'),(.798,.003,'861424' if tail else '738493')]:
        ring=m._ring(p(h),n,r*k,nseg)
        if rings:
            for i in range(nseg):
                m.face([rings[i-1],rings[i],ring[i],ring[i-1]],col)
        rings=ring
    m.disc(p(.0035),n,r*.802,'74172b' if tail else 'cbd5db',n=14)
    m.disc(p(.005),n,r*.74,'ff293c' if tail else 'fff6db','taillight' if tail else 'headlight',13)
    if not tail:
        off=add(p(.006),mul(sub(rings[2],p(.003)),.39))
        m.disc(off,n,r*.228,'ffffff','headlight',9)



WINDSCREENS={
 'km1':[(1.888,.772),(1.896,1.016),(1.929,1.102),(1.988,1.126),(2.802,1.113),(2.873,1.093),
        (2.921,1.048),(2.963,.944),(2.976,.867)],
 'gy1':[(1.735,.244),(1.773,.601),(1.848,.921),(1.94,1.089),(2.064,1.152),(2.68,1.18),
        (2.846,1.142),(2.916,1.066),(2.938,.97)],
 'nn1':[(1.847,.518),(1.88,.833),(1.983,1.029),(2.146,1.139),(2.529,1.17),
        (2.828,1.14),(2.918,1.097),(2.966,1.032)]
}
def interp(seq,t):
    for (a,x),(b,y) in zip(seq,seq[1:]):
        if t<=b: return x+(y-x)*(t-a)/(b-a)
    return seq[-1][1]


def front(m,key,root,end):
    u=MODELS[key]
    km=key=='km1'
    gy=key=='gy1'
    face=RED if km else WHITE
    depth,bow={'km1':(.32,.074),'gy1':(.361,.173),'nn1':(.419,.105)}[key]
    inset=fair(SECTIONS[key])
    def point(x,y,extra=0):
        w=interp(ARCH,y)
        t=abs(x)/max(.0001,w)
        retreat=bow*t*t + depth*(.28*t**6+.72*t**18)
        return (x,y,end-interp(inset,y)-retreat+extra)
    wind=Glazing(m,point,[symmetrical(WINDSCREENS[key])],n=14)
    def patch(xy,c,extra=.009,g='body'):
        if g=='body' and max(y for _,y in xy)>1.715:wind.plate(xy,c,extra)
        else:m.face([point(x,y,extra) for x,y in xy],c,g,(0,0,1))
    def span(rows,c,off=.01,n=12,g='body'):
        # Each station is (x, lower Y, upper Y).
        for (x,y,Y),(X,h,H) in zip(rows,rows[1:]):
            for i in range(n):
                a,b=i/n,(i+1)/n
                def p(t,v,w): return (x+(X-x)*t,v+(w-v)*t)
                patch([p(a,y,h),p(b,y,h),p(b,Y,H),p(a,Y,H)],c,off,g)
    def glass(rows,c,off):
        # Symmetric windshield panel, following the rake of the nose.
        stations=[0,.186,.366,.525,.68,.782,.865,.931,.976,1]
        for (y,w),(Y,W) in zip(rows,rows[1:]):
            cuts=[y]+[q for q in heights if y<q<Y]+[Y]
            def on(t,h):
                r=(h-y)/(Y-y)
                return (t*(w+r*(W-w)),h)
            for l,h in zip(cuts,cuts[1:]):
                for a,b in zip(stations,stations[1:]):
                    for s in (-1,1):
                        patch([on(s*a,l),on(s*b,l),on(s*b,h),on(s*a,h)],c,off+.007)
    def sidepoly(s,pts,c,x=1.426,g='body'):
        sidewalls.plate(pts,c,x-1.42)
    def paint(s,rows,c,x=1.426):
        for (z,y,Y),(Z,b,t) in zip(rows,rows[1:]):
            sidepoly(s,[(z,y),(z,Y),(Z,t),(Z,b)],c,x)
    def side_seam(s,z0,y0,Y0,y,Y,c):
        # Finish the stripe along the exact interpolated nose surface.
        for i in range(3):
            def station(t):
                h=y+t*(Y-y)
                return ((s*1.426,y0+t*(Y0-y0),root+z0),
                        (s*1.426,h,point(s*1.42,h,.015)[2]),point(s*1.42,h,.015))
            a,b,d=station(i/3)
            A,B,D=station((i+1)/3)
            m.face([a,b,B,A],c,normal=(s,0,0))
            m.face([b,d,D,B],c,normal=(0,0,1))
    def wire(x,y,X,Y,r=.012,c=INK,z=.041):
        # Each blade follows the local rake instead of crossing the curved glazing.
        pts=[point(x+(X-x)*t,y+(Y-y)*t,z+.021) for t in (0,.333,.666,1)]
        for a,b in zip(pts,pts[1:]):m.rod(a,b,r,c,n=6)
        if r>=.014:
            a=point((x+X)*.5,(y+Y)*.5,z+.02)
            b=point((x+X)*.5,(y+Y)*.5,z+.045)
            m.rod(a,b,.023,'404d56',n=7)
            m.disc(b,(0,0,1),.009,'99acb9',n=6)
    def disk(x,y,rx,ry,c,off,g='body',n=14):
        for j in range(n):
            def xy(k): return (x+rx*cos(tau*k/n),y+ry*sin(tau*k/n))
            patch([(x,y),xy(j),xy(j+1)],c,off,g)
    def label(x,y,w,h,text,fg,bg,g='body',font='bold',z=.036):
        m.label([point(x+dx*w/2,y+dy*h/2,z) for dx,dy in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                text,fg,bg,g,font=font)

    # Form the shell. Each broad side panel is continued back to the
    # transition line at the rear of the driving cab.
    heights=sorted(set([y for y,w in ARCH]+[y for y,z in inset]+[h for h,c in u['bands']]))
    for s in (-1,1):
        width={'km1':1.69,'gy1':1.821,'nn1':1.56}[key]
        lip=.133 if km else .243
        light=[(1.956,1.056,width-.123),(2.019,1.007,width-.065),
               (2.789,1.007,width-lip-.077),(2.873,1.089,width-lip-.15)]
        sidewalls=side_light(m,s,root,[quarter(.483,2.38,.484,.841,.054),light])
        def section(y):
            w=interp(ARCH,y)
            return [point(s*w*t,y) for t in [0,.18,.34,.5,.60,.69,.76,.82,.87,.91,.94,.96,.98,.991,1]]
        for lo,hi in zip(heights,heights[1:]):
            a,b=section(lo),section(hi)
            for i in range(len(a)-1):
                pts=[a[i],a[i+1],b[i+1],b[i]]
                if hi<=3.09 and lo>=1.046 and i<10:
                    wind.plate([p[:2] for p in pts],face,liner='364856' if hi>1.76 else '6b7881')
                else:m.face(pts,face,normal=(s*.2,.3,1))
            if hi<=3.09 and lo>=1.046:
                m.face([(a[10][0],lo,a[10][2]-.049),(s*1.356,lo,a[-1][2]),
                        (s*1.356,hi,b[-1][2]),(b[10][0],hi,b[10][2]-.049)],
                        '364856','interior',(-s,0,-1))
            strip=next((c for y,c in u['bands'] if hi<=y),'dce1e4')
            p1=(s*interp(ARCH,lo),lo,root)
            p2=(s*interp(ARCH,hi),hi,root)
            # transition to the cab nose after the access door
            i1=(p1[0],lo,root+.89)
            i2=(p2[0],hi,root+.89)
            if hi<=3.09:
                liner='394b59' if hi>1.76 else '798995'
                sidewalls.plate([(0,lo),(.89,lo),(.89,hi),(0,hi)],strip,liner=liner)
                sidewalls.plate([(.89,lo),(a[-1][2]-root,lo),(b[-1][2]-root,hi),(.89,hi)],face,liner=liner)
            else:
                m.face([p1,i1,i2,p2],strip,normal=(s,1,0))
                m.face([i1,a[-1],b[-1],i2],face,normal=(s,1,0))
        sidepoly(s,rounded(.48,2.012,.788,2.05,.037),'586269',1.423)
        sidepoly(s,rounded(.48,2.012,.754,2.016,.029),u['bands'][0][1],1.425)
        for i,(cap,c) in enumerate(u['bands']):
            low=u['bands'][i-1][0] if i else 1.004
            paint(s,[(.107,low,min(cap,3.015)),(.853,low,min(cap,3.015))],c,1.427)
        # Fixed cab-door light and the forward sloped side glass.
        for j,c in enumerate([BLACK,STEEL,WINDOW]):
            sidepoly(s,rounded(.483,2.38,.593-.034*j,.997-.049*j,.072),c,1.43+.003*j)
        for j,col in enumerate([BLACK,'536978',WINDOW]):
            t=j*.021
            sidepoly(s,[(.946+t,1.901+t),(width-.065-t,1.901+t),(width-t,1.979),
                        (width-(.133 if km else .243)-t,2.86-t),(width-(.192 if km else .301)-t,2.948-t),
                        (1.029+t,2.948-t),(.946+t,2.864-t)],col,1.423+j*.004)
        # The fixed edges of the window reflect the overhead light.
        # Metal release handle and rubber sill at the entrance.
        m.box(s*1.31,1.68,root+.173,s*1.36,1.721,root+.364,'a7acb0@metal','interior')
        m.box(s*1.29,1.856,root+.146,s*1.358,1.898,root+.803,'242f39','interior')
        m.box(s*1.316,1.209,root+.789,s*1.355,1.758,root+.809,'798995','interior')
        sidepoly(s,rounded(.265,1.728,.162,.12,.024),STEEL,1.435)
        m.box(s*1.434,1.71,root+.203,s*1.456,1.746,root+.327,SILVER)
        m.box(s*1.377,.92,root+.063,s*1.484,.971,root+.894,STEEL)
        for t in (.108,.851):
            for y in (1.238,2.758):
                m.box(s*1.432,y,root+t-.015,s*1.455,y+.105,root+t+.015,SILVER)
        # Driver's access ladder and side camera.
        m.box(1.231*s,.61,root+.17,1.402*s,.652,root+.801,STEEL)
        for z in (.192,.768):
            m.box(1.317*s,.62,root+z,1.358*s,.921,root+z+.04,'434b52')
        m.box(1.409*s,2.926,root+.204,1.488*s,3.023,root+.361,'546371')
        m.rod((1.456*s,2.97,root+.153),(1.456*s,2.97,root+.209),.037,'73828b',n=9)
        m.disc((1.456*s,2.97,root+.15),(0,0,-1),.015,'537387',n=10)
        m.disc((s*1.456,2.97,root+.152),(0,0,-1),.033,INK,n=8)
        if km:
            paint(s,[(.889,1.695,3.081),(1.159,1.74,3.081),(1.57,1.858,3.067)],'e2e6e8',1.421)
            paint(s,[(.889,.921,1.392),(1.168,.921,1.252),(1.681,.921,1.006)],'e2e6e8',1.421)
        elif gy:
            paint(s,[(.889,1.191,1.571),(1.27,1.103,1.571),(1.744,1.075,1.668)],JADE)
            side_seam(s,1.744,1.075,1.668,1.071,1.797,JADE)
            paint(s,[(.889,1.626,1.759),(1.238,1.604,1.681),(1.66,1.68,1.704),(1.96,1.811,1.811)],LIME)
        else:
            paint(s,[(.889,1.452,1.731),(1.285,1.418,1.701),(1.52,1.416,1.747)],MOSS)
            side_seam(s,1.52,1.416,1.747,1.492,1.835,MOSS)
        # closed underside and side apron
        sec=section(.91)
        m.face(sec+[(1.42*s,.91,root),(0,.91,root)],'58636a',normal=(0,-1,0))
        m.box(1.271*s,.694,root,1.37*s,.919,end-.683,'424a50')

    # The three types use different brow, sill and pillar contours.
    if km:
        glass([(1.796,.725),(1.805,1.057),(1.858,1.165),(1.966,1.232),(2.884,1.198),
               (3.111,1.13),(3.244,1.033),(3.291,.852),(3.305,.05)],INK,.012)
        glass([(1.874,.8),(1.892,1.066),(1.963,1.145),(2.822,1.136),(2.928,1.067),(2.987,.902)],WINDOW,.022)
        glass([(2.747,1.111),(2.886,1.081),(2.954,.947)],'203342',.027)
    elif gy:
        glass([(1.582,.202),(1.616,.63),(1.702,.977),(1.849,1.182),(2.05,1.278),
               (2.71,1.293),(3.061,1.243),(3.238,1.125),(3.333,.900),(3.359,0)],BLACK,.012)
        glass([(1.716,.272),(1.756,.649),(1.83,.965),(1.927,1.116),(2.05,1.176),
               (2.692,1.203),(2.877,1.155),(2.949,.981)],WINDOW,.021)
        glass([(2.798,1.151),(2.876,1.132),(2.946,.955)],'213445',.026)
    else:
        glass([(1.735,.510),(1.763,.854),(1.877,1.127),(2.047,1.249),(2.475,1.295),
               (2.941,1.222),(3.219,1.117),(3.306,1.012),(3.329,.876)],INK,.013)
        glass([(1.824,.504),(1.864,.876),(1.966,1.051),(2.131,1.163),(2.535,1.194),
               (2.842,1.157),(2.986,1.076)],'304d5a',.021)
        glass([(2.798,1.133),(2.842,1.126),(2.985,1.044)],WINDOW,.026)
    footwell(m,root,root+desk(key)[0]+.219,1.176,1.605)
    overhead(m,root,desk(key)[0]+.26,u['accent'])
    for s in (-1,1):
        # Top return from the sunblind back to the flat ceiling behind it.
        for i in range(7):
            a,b=(s*i*.19,s*(i+1)*.19)
            p0,p1=point(a,3.09,-.049),point(b,3.09,-.049)
            z=root+desk(key)[0]+.26
            m.face([(a,3.149,z),(b,3.149,z),p1,p0],'3d505e','interior',(0,-1,0))
        # The foredeck closes the lower dashboard cavity.
        for i in range(6):
            a,b=(s*i*.196,s*(i+1)*.196)
            z=root+desk(key)[0]+.219
            m.face([(a,1.605,z),(b,1.605,z),point(b,1.642,-.047),point(a,1.642,-.047)],
                   '282828@leather','interior',(0,1,0))
    # Dimming visor, LED destination, route indicator and fleet number.
    label(.113,3.121,.211*len(u['dest']),.186,u['dest'],'ffb247',INK,'light',z=.052)
    label(-.621,3.121,.16,.186,'1','ffb247',INK,'light','din',.047)
    label(.766,2.101,.386,.113,u['number'],'ecefe9',WINDOW,font='din',z=.049)
    if km:
        wire(-.635,1.975,.316,2.321)
        wire(-.52,1.961,.34,2.286)
        wire(.347,1.997,.28,2.784,.018,z=.063)
        disk(-.629,1.972,.047,.043,STEEL,.06,n=8)
    elif not gy:
        for x in (-.307,.618):
            wire(x,1.935,x-.278,2.246)
            wire(x+.056,1.943,x-.209,2.264,.009)
            wire(x-.441,2.01,x-.047,2.648,.015,z=.056)
            disk(x,1.937,.037,.044,STEEL,.058,n=8)
    else:
        for s in (-1,1):
            wire(.217*s,1.849,.631*s,2.287)
            wire(.288*s,1.859,.666*s,2.252,.009)
            wire(.457*s,1.977,.828*s,2.636,.014,z=.055)
            disk(.234*s,1.855,.042,.043,STEEL,.06,n=8)

    # Directional lamp clusters on curved carriers, alternating with red
    # markers. The two green trains differ by the shapes of their eye masks.
    for s in (-1,1):
        if km:
            eye=[(.664,1.437,1.484),(.727,1.274,1.616),(.874,1.234,1.646),
                 (1.113,1.306,1.715),(1.236,1.524,1.742),(1.257,1.748,1.748)]
            centers=[(.84,1.438,.132),(1.066,1.517,.084)]
            tail=(1.118,1.632)
        elif gy:
            eye=[(.489,1.365,1.365),(.621,1.239,1.436),(.815,1.188,1.501),
                 (1.064,1.244,1.615),(1.224,1.437,1.738),(1.36,1.869,1.883)]
            centers=[(.781,1.348,.107),(1.006,1.422,.119)]
            tail=(1.161,1.553)
        else:
            eye=[(.51,1.279,1.279),(.614,1.209,1.427),(.741,1.158,1.515),
                 (.875,1.145,1.557),(1.006,1.189,1.633),(1.111,1.283,1.714),
                 (1.199,1.481,1.799),(1.253,1.703,1.869),(1.267,1.934,1.934)]
            centers=[(.794,1.338,.108),(1.024,1.464,.132)]
            tail=(1.149,1.641)
        span([(s*x,a,b) for x,a,b in eye],BLACK,.016,5)
        span([(s*(.91+.914*(x-.91)),.5*(a+b)-.377*(b-a),.5*(a+b)+.377*(b-a))
              for x,a,b in eye],STEEL if not gy else '424f55',.024,5)
        if gy:
            span([(s*x,b-.022,b+.008) for x,a,b in eye],INK,.031,5)
        if not km:
            # Sweeping side bands continue round the corner of the GRP cap.
            ribbon=([(0,1.064,1.083),(.582,1.043,1.105),(.935,1.012,1.154),
                     (1.11,1.031,1.211),(1.254,1.068,1.402),(1.42,1.071,1.797)] if gy else
                    [(0,1.063,1.133),(.562,1.068,1.122),(.937,1.094,1.13),
                     (1.14,1.169,1.227),(1.252,1.33,1.578),(1.42,1.492,1.835)])
            ribbon=[(x*s,y,Y) for x,y,Y in ribbon]
            for j in range(3):
                span([(x,y+j*(Y-y)/3,y+(j+1)*(Y-y)/3) for x,y,Y in ribbon],
                     JADE if gy else MOSS,.015,7)
        for x,y,r in centers:optics(m,point,x*s,y,r,.056)
        optics(m,point,tail[0]*s,tail[1],.057,.053,True)
        # Chin skirt, towing socket flanks and a stepped elastomer bumper.
        base=.479 if km else .526 if gy else .451
        sections=[(.372,.41),(.822,.42),(1.126,.51),(1.304,.687),(1.375,.916)]
        for (x,z),(X,Z) in zip(sections,sections[1:]):
            a=(s*x,base,end-z+.18*(base-.91))
            b=(s*X,base,end-Z+.18*(base-.91))
            for y,Y,c in [(base,.671,'363f46'),(.671,.744,STEEL),(.744,.917,'485661' if km else 'c2cbd0')]:
                def skirt(t,q,h): return (s*t,h,end-q+.18*(h-.91))
                m.face([skirt(x,z,y),skirt(X,Z,y),skirt(X,Z,Y),skirt(x,z,Y)],c,normal=(s*.2,0,1))
            m.face([a,b,(s*X,base,end-1.185),(s*x,base,end-1.185)],BLACK,normal=(0,-1,0))
        m.box(s*.382,.535,end-1.234,s*.764,.901,end-.616,'424c54')
        m.box(s*1.305,base, end-1.313,s*1.376,.895,end-.92,'333f49')
        m.box(s*.417,.753,end-.43,s*.733,.806,end-.415,'303a41')
        for k in range(6):
            xx=.462+k*.049
            m.box(s*xx,.743,end-.421,s*(xx+.015),.811,end-.406,'909ba3')
    if km:
        # Turquoise K on the centre white strip.
        disk(0,1.434,.264,.242,WHITE,.024,n=22)
        patch([(-.163,1.276),(-.094,1.276),(-.094,1.595),(-.163,1.546)],'098679',.033)
        patch([(-.116,1.426),(-.071,1.377),(.153,1.584),(.045,1.584)],'07897b',.034)
        patch([(-.069,1.493),(-.103,1.401),(.099,1.28),(.164,1.335)],'0c7279',.036)
    elif gy:
        # Split green ring and the cross-bar of Guiyang's G.
        for j in range(2,20):
            def ring(k,r): return (r*cos(k*pi/10),1.355+r*sin(k*pi/10))
            patch([ring(j,.164),ring(j,.104),ring(j+1,.104),ring(j+1,.164)],JADE,.036)
        patch([(-.035,1.314),(.164,1.314),(.164,1.368),(.002,1.368)],JADE,.037)
    else:
        for s in (-1,1):
            patch([(-.152*s,1.314),(-.104*s,1.314),(-.104*s,1.596),(-.152*s,1.544)],'15905c',.034)
            patch([(-.123*s,1.57),(-.105*s,1.477),(.125*s,1.317),(.114*s,1.404)],'23a976' if s<0 else '2981b0',.037+s*.001)
    # Exposed automatic coupler. +Z is the limit of the knuckle.
    m.box(-.371,.458,end-1.154,.371,.908,end-.595,INK)
    m.rod((0,.69,end-.674),(0,.69,end-.176),.107,STEEL,n=8)
    m.box(-.21,.57,end-.228,.21,.792,end-.071,'48535b')
    m.box(-.224,.563,end-.106,.224,.802,end-.075,SILVER)
    m.box(-.208,.58,end-.071,.208,.783,end-.051,'252c33')
    for s in (-1,1):
        m.rod((s*.115,.692,end-.061),(s*.115,.692,end-.003),.059,STEEL,n=8)
        m.disc((s*.115,.692,end-.002),(0,0,1),.043,INK,n=8)
        m.rod((s*.21,.533,end-.55),(s*.187,.463,end-.178),.027,'606870',n=6)
    m.box(-.236,.793,end-.211,.236,.851,end-.083,'535c61')
