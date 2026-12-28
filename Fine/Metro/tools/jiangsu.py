"""Three Lower Yangtze cabs. Lengths and stations along the vehicle use metres."""
from math import sin,cos,tau
from coaches import side,rounded

BLUE='80b6df'
PEARL='f1f1ec'
INK='121a23'
CARBON='2b3842'
TEAL='263e50'
SILVER='aeb9bf'
FRAME='52626d'
SUN='e13238'
LIME='87cf42'
CERISE='c91e36'
FIBRE='09111b'
GLASS='233446'
STEEL='929ea7'
MODELS={
    'nj1':dict(city='南京',line='1',model='NJ01-04 · PM079',train='A',doors=5,
        head=24.40,mid=22.80,nose=3.07,doorwidth=1.42,pitch=4.325,wheelbase=15.70,
        bands=[(1.352,PEARL),(1.698,BLUE),(2.865,CARBON),(3.09,'d8e3ec')],
        door='bands',accent='1588c5',seat='71aecb',number='095096',
        dest='中国药科大学',start='八卦洲大桥南',
        via=['迈皋桥','南京站','新街口','中华门','南京南站','百家湖'],consist='HPMMPT',
        note='蓝鱼系列增购车，双幅风挡下方是两枚内嵌圆灯，车侧为天蓝色腰带。',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-358-T.html',
                 'https://www.trainnets.com/archives/26480',
                 'https://china-emu.cn/UrbanRails/Line/320101/']),
    'su1':dict(city='苏州',line='1',model='PM0K',train='B',doors=4,
        head=20.45,mid=19.52,nose=2.64,doorwidth=1.3,pitch=4.88,
        bands=[(1.337,PEARL),(1.474,LIME),(1.837,PEARL),(2.87,'25323b'),(3.034,PEARL),(3.09,LIME)],
        door='bands',accent='70b532',seat='98be55',number='0112',dest='钟南街',start='木渎',
        via=['狮子山','广济南路','乐桥','临顿路','东方之门','时代广场'],consist='HPPT',
        note='四辆编组，前窗由青绿色弧形边框包围，两组小圆灯斜向排列。',
        sources=['https://zh.wikipedia.org/wiki/苏州地铁1号线',
                 'https://china-emu.cn/UrbanRails/Line/320501/']),
    'wx1':dict(city='无锡',line='1',model='WXL1B',train='B',doors=4,
        head=20.354,mid=19.52,nose=2.72,doorwidth=1.3,pitch=4.88,
        bands=[(1.29,PEARL),(1.412,CERISE),(1.60,PEARL),(2.881,'222c35'),(3.09,CERISE)],
        door='bands',accent=CERISE,seat='b3babf',number='0112',dest='南方泉',start='堰桥',
        via=['刘潭','无锡火车站','三阳广场','南禅寺','市民中心','江南大学'],consist='HMMMMT',
        note='红色前脸沿下缘起伏，车顶延续红色涂装。列车由第三轨供电。',
        sources=['https://www.crrcgc.cc/zj/2017-01/19/article_360C2E3BB8D7491EA96E1FEA0E76069B.html',
                 'https://www.trainnets.com/archives/15794',
                 'https://www.china-emu.cn/UrbanRails/Line/320201/'])
}

# Pilot longitudinal stations. First ordinate is above game track, the
# second measured back from the coupling. Windscreens have a constant rake.
RAKE={
 'nj1':[(.91,.452),(1.09,.379),(1.284,.32),(1.49,.305),(1.69,.312),(1.96,.358),
        (2.19,.432),(3.14,.829),(3.322,.928),(3.454,1.061),(3.54,1.173),(3.582,1.29),(3.608,1.414),(3.616,1.551)],
 'su1':[(.91,.416),(1.04,.379),(1.345,.336),(1.60,.343),(2.01,.394),(2.184,.431),
        (3.128,.724),(3.322,.807),(3.454,.955),(3.54,1.076),(3.582,1.203),(3.608,1.342),(3.616,1.476)],
 'wx1':[(.91,.393),(1.18,.363),(1.54,.369),(1.926,.426),(2.062,.455),(3.094,.673),
        (3.322,.755),(3.454,.856),(3.54,.951),(3.582,1.07),(3.608,1.21),(3.616,1.34)]
}
# The wrap into the sides is tight on the Zhuzhou car, wider on both Puzhen cabs.
BOW={
 'nj1':[(0,0),(.33,.007),(.68,.032),(.95,.063),(1.107,.102),(1.24,.165),(1.338,.256),(1.396,.372),(1.42,.537)],
 'su1':[(0,0),(.33,.009),(.68,.043),(.95,.098),(1.099,.153),(1.216,.224),(1.336,.33),(1.393,.446),(1.42,.618)],
 'wx1':[(0,0),(.33,.005),(.68,.02),(.95,.045),(1.137,.086),(1.266,.142),(1.354,.224),(1.405,.329),(1.42,.47)]
}
ROOF=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]

def sample(vals,x):
    if x<=vals[0][0]: return vals[0][1]
    for (a,u),(b,v) in zip(vals,vals[1:]):
        if x<=b:return u+(v-u)*(x-a)/(b-a)
    return vals[-1][1]

def mix(a,b,k):
    return tuple(u+(v-u)*k for u,v in zip(a,b))


# Moulds use orthographic die outlines. Project the blades through every
# paint layer and through the inner moulding, then fit the double glazing.
from aperture import planes, split

SATIN='a7acb0@metal'
NEOPRENE='181e22@rubber'
VINYL='282828@leather'

def soften(rows,limit=.08):
    """Subdivide a measured profile with monotone Hermite tangents."""
    def slope(i):
        a,b=rows[i:i+2]
        return (b[1]-a[1])/(b[0]-a[0])
    def tangent(i):
        if not i:return slope(i)
        if i==len(rows)-1:return slope(i-1)
        u,v=slope(i-1),slope(i)
        return 2*u*v/(u+v) if u*v>0 else 0.
    result=[]
    for i,((x,y),(X,Y)) in enumerate(zip(rows,rows[1:])):
        result.append((x,y))
        if abs(X-x)+abs(Y-y)<limit:continue
        result.append(((x+X)*.5,(y+Y)*.5+(X-x)*(tangent(i)-tangent(i+1))*.125))
    return result+[rows[-1]]

def opposite(q):
    return q+[(-x,y) for x,y in q[::-1] if x!=0]

def bevel(x,y,w,h,r):
    return [(x+a*(w*.5-r)+r*cos((j+i/3)*tau/4),
             y+b*(h*.5-r)+r*sin((j+i/3)*tau/4))
            for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for i in range(4)]

class Glazing:
    def __init__(self,m,panes,s=0):
        self.m=m
        self.s=s
        self.panes=panes
        self.blades=[(planes(poly),max(x for x,y in poly),min(x for x,y in poly),
                       max(y for x,y in poly),min(y for x,y in poly)) for poly in panes]

    def face(self,points,c,n,lining=False):
        side=self.s
        p=[(z,y,x) for x,y,z in points] if side else points
        parts=[p]
        if min(y for _,y,_ in p)<3. and max(y for _,y,_ in p)>1.81:
            for edges,r,l,t,b in self.blades:
                nxt=[]
                for q in parts:
                    if min(x for x,_,_ in q)>=r or max(x for x,_,_ in q)<=l or min(y for _,y,_ in q)>=t or max(y for _,y,_ in q)<=b:
                        nxt.append(q)
                    elif any(max(a*x+d*y+f for x,y,_ in q)<1e-8 for a,d,f in edges):
                        nxt.append(q)
                    else:
                        if side and not lining:
                            out,_=split(q,edges)
                            nxt.extend(w for w in out if len(w)>=3)
                            continue
                        # Retain triangles before clipping on the curved fairing.
                        for j in range(1,len(q)-1):
                            out,_=split([q[0],q[j],q[j+1]],edges)
                            nxt.extend(w for w in out if len(w)>=3)
                parts=nxt
        for q in parts:
            r=[(x,y,z) for z,y,x in q] if side else q
            self.m.face(r,c,normal=n)
            if lining and max(y for _,y,_ in q)>1.0 and min(y for _,y,_ in q)<3.16:
                liningcolor='4a5965' if min(y for _,y,_ in q)>1.825 else '293844'
                self.m.face([(x*(1-.011),y,z-.009) for x,y,z in r],liningcolor,'interior',tuple(-e for e in n))

    def mount(self,shape,dist):
        side=self.s
        m=self.m
        normal=(side,0,0) if side else (0,0,1)
        back=tuple(-a for a in normal)
        for pts in self.panes:
            xc=sum(x for x,y in pts)/len(pts)
            yc=sum(y for x,y in pts)/len(pts)
            def ring(radius,d):
                return [shape(xc+(x-xc)*radius,yc+(y-yc)*radius,d) for x,y in pts]
            def connect(a,b,ink,group,n):
                for i in range(len(a)):
                    m.face([a[i-1],a[i],b[i],b[i-1]],ink,group,n)
            # Moulded reveal, satin edge, outer gasket and black frit.
            a=ring(1.038,dist+.003)
            b=ring(1.009,dist+.009)
            connect(a,b,'44525b','body',normal)
            a=ring(.985,dist+.009)
            connect(b,a,'0c151f','body',normal)
            b=ring(.966,dist)
            connect(a,b,'26323c','body',normal)
            inner=ring(.973,-.026)
            for i,(x,y) in enumerate(pts):
                N=((0,yc-y,xc-x) if side else (xc-x,yc-y,0))
                m.face([b[i-1],b[i],inner[i],inner[i-1]],'1c2831','interior',N)
            connect(inner,ring(1.071,-.027),'303e4b','interior',back)
            for d,col,n in ((dist,'1b374e61',normal),(dist-.005,'90baca21',back)):
                if side:
                    m.face(ring(.971,d),col,'glass',n)
                else:
                    a=ring(.973,d)
                    for u in (.71,.37,0):
                        b=ring(u,d)
                        connect(a,b,col,'glass',n)
                        a=b

def line_cab(m,z0,zn,zdesk,shape):
    """Cab liner, support for the roller blind and defrost air nozzles."""
    I='interior'
    a=z0+.017
    m.box(-1.319,3.095,a,1.319,3.123,zn,'ccd4d8',I)
    for s in (-1,1):
        m.box(s*1.30,2.971,a,s*1.408,3.102,zn,'495661',I)
        m.box(s*1.294,1.003,a,s*1.398,1.50,zn,'42515d',I)
        m.box(s*1.28,1.471,a,s*1.392,1.532,zn,SATIN,I)
        m.box(s*.752,3.069,a+.101,s*.883,3.098,zn-.056,'566473',I)
        m.box(s*.761,3.058,a+.135,s*.873,3.077,zn-.093,'fff4da','light')
        m.box(s*.804,2.953,zn-.084,s*.849,3.106,zn+.017,'7d858d',I)
    m.rod((-.811,3.017,zn-.035),(.811,3.017,zn-.035),.044,'666f77',I,10)
    m.box(-.778,2.961,zn-.08,.778,3.016,zn-.074,'263748',I)
    m.box(-.793,2.95,zn-.094,.793,2.973,zn-.067,SATIN,I)
    for j in range(-6,6):
        x,X=j*.181,(j+1)*.181
        y=1.793
        def ledge(x):return shape(x,1.81,-.021)
        m.face([(x,y,zdesk+.309),(X,y,zdesk+.309),ledge(X),ledge(x)],VINYL,I,(0,1,0))
        m.face([(x,y,zdesk+.309),(X,y,zdesk+.309),(X,.98,zdesk+.309),(x,.98,zdesk+.309)],'37444c',I,(0,0,-1))
        if -5<=j<5:
            for d in (.085,.117):
                m.box(x+.01,y+.008,ledge(x+.091)[2]-d-.008,X-.01,y+.017,ledge(x+.091)[2]-d,'1a232b',I)

    # Windshield demisters, two shoe-guards beside the desk and a sill
    # separating the electronics compartment from the cab footwell.
    m.box(-1.32,.938,zdesk+.146,1.32,.998,zdesk+.471,'343f46',I)
    for s in (-1,1):
        x=1.086*s
        front=shape(x,1.81,-.021)
        back=(x,1.793,zdesk+.309)
        m.face([back,front,(x,.96,front[2]),(x,.96,back[2])],'29323a',I,(s,0,0))
        end=shape(s*1.29,1.81,-.121)
        join=(s*1.305,1.675,zdesk+.093)
        m.face([join,back,front,end],'465462',I,(0,1,0))
        m.face([(join[0],.969,join[2]),join,back,(x,.969,back[2])],'505f6c',I,(-s,0,0))
        m.rod((s*1.307,1.215,zdesk+.078),(s*1.307,1.693,zdesk+.078),.018,SATIN,I,6)
        for j in range(4):
            m.box(s*1.25,1.33+.039*j,zdesk+.104,s*1.16,1.351+.039*j,zdesk+.121,'1f2e39',I)
        m.box(s*.536,1.791,shape(s*.551,1.81,-.169)[2],s*.838,1.833,shape(s*.551,1.81,-.117)[2],'151f24',I)
        for j in range(4):
            t=shape(s*.551,1.81,-.169+.013*j)[2]
            m.face([(s*.546,1.8335,t),(s*.832,1.8335,t),(s*.832,1.8335,t+.005),(s*.546,1.8335,t+.005)],'667784',I,(0,1,0))

def desk(key):
    return {'nj1':(1.52,-.434),'su1':(1.30,0.),'wx1':(1.37,0.)}[key]


class Driver:
    def __init__(self,m,key,r,e):
        self.m,self.u,self.k,self.r,self.e=m,MODELS[key],key,r,e
        self.rake=soften(RAKE[key],.16)
        self.bow=soften(BOW[key],.16)
        if key=='nj1':
            panel=[(.083,2.15),(.095,2.115),(.127,2.103),(.839,2.103),
                   (.882,2.126),(.896,2.182),(.852,2.856),(.837,2.899),
                   (.803,2.913),(.12,2.913),(.086,2.896),(.078,2.848)]
            panes=[[(s*x,y) for x,y in panel] for s in (-1,1)]
        elif key=='su1':
            panes=[opposite([(0,2.08),(.638,2.08),(.681,2.091),(.707,2.115),
                (.714,2.149),(.759,2.792),(.751,2.835),(.721,2.866),(.681,2.875),(0,2.88)])]
        else:
            panes=[opposite([(0,1.872),(.776,1.894),(.835,1.923),(.856,1.97),
                (.918,2.78),(.906,2.828),(.867,2.863),(.818,2.875),(0,2.88)])]
        self.screen=Glazing(m,panes)
        b=e-sample(self.rake,1.99)-self.bow[-1][1]-.149
        t=e-sample(self.rake,2.735)-self.bow[-1][1]-.091
        quarter=[(r+1.069,1.982),(b-.054,2.058),(b,2.095),(t,2.703),
                 (t-.023,2.735),(r+1.069,2.742)]
        self.sides={s:Glazing(m,[bevel(r+.528,2.336,.555,.815,.059),quarter],s) for s in (-1,1)}

    def xyz(self,x,y,stand=0):
        w=max(.00001,sample(ROOF,y))
        d=sample(self.rake,y)+sample(self.bow,abs(x)*1.42/w)*w/1.42
        return x,y,self.e-d+stand

    def shell(self):
        # Skin subdivided along exact livery breaks and tangent discontinuities.
        bands=self.u['bands']
        ys=sorted(set(y for y,_ in self.rake+ROOF+bands))
        for y,Y in zip(ys,ys[1:]):
            W,V=sample(ROOF,y),sample(ROOF,Y)
            col=next((c for top,c in bands if Y<=top),bands[-1][1] if Y<=3.322 else SILVER)
            for s in (-1,1):
                def at(u,y,w):return self.xyz(s*w*u/1.42,y)
                # Slanted corner return: side paint terminates behind the front surround.
                A,B=at(1.42,y,W),at(1.42,Y,V)
                self.sides[s].face([(s*W,y,self.r),A,B,(s*V,Y,self.r)],col,(s,1 if y>3.175 else 0,0),True)
                c=PEARL
                if self.k=='nj1': c=PEARL if Y<=1.352 else BLUE
                if self.k=='wx1' and y>=2.881: c=CERISE
                if self.k=='su1' and y>=3.034: c=LIME
                if y>3.54:c=CARBON
                for (x,_),(X,_) in zip(self.bow,self.bow[1:]):
                    self.screen.face([at(x,y,W),at(X,y,W),at(X,Y,V),at(x,Y,V)],c,(s,.5,1),True)
        self.m.box(-1.33,.759,self.r,1.33,.91,self.e-.665,FRAME)
        self.m.box(-1.37,.892,self.r,1.37,.916,self.e-.927,INK)

    def panel(self,rows,c,stand=.008,group='body',step=.19):
        """A stripe following the curved windscreen. Rows are y, left and right x."""
        # Split each patch at the exact break points of both profile curves.
        # This keeps the paint on the surface at the rounded corners as well.
        for A,B in zip(rows,rows[1:]):
            cuts=[A]+[mix(A,B,(y-A[0])/(B[0]-A[0])) for y,_ in (self.rake if c==CERISE else RAKE[self.k]) if A[0]<y<B[0]]+[B]
            for (y,l,r),(Y,L,R) in zip(cuts,cuts[1:]):
                xs={0.,1.}
                for a,b,h in ((l,r,y),(L,R,Y)):
                    if abs(b-a)<.0001:continue
                    for t,_ in (self.bow if c==CERISE else BOW[self.k]):
                        v=t*sample(ROOF,h)/1.42
                        for x in (v,-v):
                            f=(x-a)/(b-a)
                            if .001<f<.999:xs.add(round(f,5))
                seq=sorted(xs)
                for u,v in zip(seq,seq[1:]):
                    if v-u<1e-7:continue
                    self.screen.face([self.xyz(a+(b-a)*i,h,stand)
                        for a,b,i,h in [(l,r,u,y),(l,r,v,y),(L,R,v,Y),(L,R,u,Y)]],
                        c,(0,0,1))

    def centre(self,rows,c,stand=.008):
        self.panel([(y,-x,x) for y,x in rows],c,stand)

    def word(self,x,y,w,h,t,fg,bg,stand=.08,group='light',font='bold'):
        self.m.label([self.xyz(x+u*w/2,y+v*h/2,stand)
                      for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]],t,fg,bg,group,font)

    def lamp(self,x,y,r,g,c,depth=.035):
        n=(.17*x,.08,1)
        self.m.rod(self.xyz(x,y,depth-.027),self.xyz(x,y,depth+.016),r,SATIN,n=16)
        for j in range(4):
            t=(j+.5)*tau/4
            self.m.disc(self.xyz(x+.889*r*cos(t),y+.889*r*sin(t),depth+.047),n,.005,'94a2af',n=6)
        for i,(k,h) in enumerate([(1,INK),(.80,STEEL),(.735,'37302f'),(.65,c),(.43,'fffdf4' if g=='headlight' else 'ff8171')]):
            self.m.disc(self.xyz(x,y,depth+.021+i*.0028),n,k*r,h,'body' if i<3 else g,n=20)

    def wiper(self,a,b,c,d):
        def bearing(P,off):return self.xyz(P[0],P[1],off)
        self.m.rod(bearing(a,.012),bearing(a,.103),.036,FRAME)
        self.m.disc(bearing(a,.108),(0,0,1),.033,INK)
        for delta in (-.018,.018):
            self.m.rod(bearing((a[0]+delta,a[1]),.104),bearing((b[0]+delta,b[1]),.104),.011,FIBRE,n=5)
        self.m.rod(bearing(c,.101),bearing(b,.106),.016,FIBRE,n=6)
        self.m.rod(bearing(d,.101),bearing(b,.106),.016,FIBRE,n=6)
        self.m.rod(bearing(b,.088),bearing(b,.117),.023,CARBON,n=8)
        self.m.disc(bearing(b,.119),(0,.27,1),.015,SATIN,n=8)
        self.m.rod(bearing(c,.085),bearing(d,.085),.009,NEOPRENE,n=6)
        self.m.rod(bearing(a,.109),bearing(mix(a,b,.32),.109),.021,'212c35',n=7)

    def sidewall(self,s):
        z=self.r+.528
        m=self.m
        def p(a,b,y,Y,c,o=.004):
            m.face(side(s,self.r+(a+b)/2,(y+Y)/2,b-a,Y-y,1.42+o),c)
        # Door main seal, aluminium side rails, sill and steps.
        for h in (.103,.954):
            p(h-.012,h+.012,1.011,2.935,FRAME)
            p(h-.009,h+.001,1.011,2.935,INK,.006)
        for h in (1.025,2.923):p(.106,.954,h-.011,h+.011,FRAME)
        p(.094,.964,1.034,1.061,STEEL)
        for o,w,h,c in [(.008,.666,.932,FIBRE),(.011,.606,.874,FRAME),(.015,.563,.831,TEAL)]:
            self.sides[s].face([(s*(1.42+o),y,u) for u,y in rounded(z,2.336,w,h,.052)],c,(s,0,0))
        self.sides[s].mount(lambda z,y,d:(s*(1.42+d),y,z),.021)
        for i in range(6):
            m.box(s*1.419,1.244+i*.038,z-.25,s*1.431,1.26+i*.038,z+.25,'394650')
        m.box(s*1.386,1.804,z-.342,s*1.325,1.849,z+.351,SATIN,'interior')
        m.box(s*1.423,1.613,z-.331,s*1.455,1.737,z-.252,FRAME)
        m.box(s*1.452,1.662,z-.315,s*1.479,1.699,z-.104,SILVER)
        for i in range(2):
            h=1.24+i*1.348
            m.box(s*1.425,h,z+.407,s*1.45,h+.094,z+.452,STEEL)
        for u in [.18,.866]:
            m.rod((s*1.395,.647,self.r+u),(s*1.386,.921,self.r+u),.024,FRAME,n=5)
        m.box(s*1.36,.626,z-.391,s*1.449,.659,z+.396,STEEL)
        # The triangular cab lookouts are shorter on the two B cars.
        nz=self.u['nose']
        top=nz-sample(self.rake,2.87)-self.bow[-1][1]-.028
        base=nz-sample(self.rake,1.81)-self.bow[-1][1]-.023
        def pane(q,c,dep):
            self.sides[s].face([(s*(1.42+dep),y,self.r+u) for u,y in q],c,(s,0,0))
        pane([(.96,1.705),(base,1.83),(top,2.87),(.96,2.87)],CARBON,.006)
        if top>1.164:
            v=[(1.033,1.881),(base-.102,1.993),(top-.04,2.758),(1.033,2.788)]
            pane(v,FIBRE,.009)
            pane([mix(p,((top+base+2)/4,2.39),.12) for p in v],TEAL,.013)

    def sill(self):
        m=self.m
        E=self.e
        paint=PEARL
        # Insulated traction coupler plate, socket, air lines and electrical heads.
        m.box(-.59,.386,E-1.377,.59,.906,E-.584,INK)
        m.box(-.215,.536,E-.626,.215,.761,E-.126,CARBON)
        m.box(-.254,.477,E-.163,.254,.779,E-.047,FRAME)
        m.box(-.242,.494,E-.056,.242,.767,E-.035,STEEL)
        m.rod((.102,.643,E-.04),(.102,.643,E-.016),.102,FRAME,n=10)
        m.disc((.102,.643,E-.011),(0,0,1),.084,FIBRE)
        m.rod((-.091,.619,E-.044),(-.091,.619,E-.006),.077,'68727e')
        m.box(-.193,.806,E-.372,.193,.89,E-.089,CARBON)
        for s in (-1,1):
            m.rod((s*.181,.528,E-.409),(s*.326,.463,E-.807),.033,INK)
            row=[(.553,.425),(.913,.446),(1.146,.472),(1.297,.531),(1.391,.632),(1.42,.793)]
            row=soften(row,.12)
            for (x,z),(X,Z) in zip(row,row[1:]):
                for lo,hi,c,o in [(.394,.447,SILVER,.031),(.447,.886,paint,0),(.886,.912,INK,.012)]:
                    m.face([(s*x,lo,E-z-o),(s*X,lo,E-Z-o),(s*X,hi,E-Z),(s*x,hi,E-z)],c,normal=(s,0,1))
                m.face([(s*x,.394,E-z-.031),(s*X,.394,E-Z-.031),(s*X,.394,E-1.51),(s*x,.394,E-1.51)],FRAME,normal=(0,-1,0))
            m.box(s*.528,.398,E-1.363,s*.554,.896,E-.428,FRAME)
            m.box(s*1.26,.413,E-1.69,s*1.419,.889,E-.794,paint)
            if self.k=='su1':
                for h in (.53,.688):m.box(s*1.419,h,E-1.358,s*1.431,h+.081,E-1.128,FRAME)
            else:
                x=.984
                n=3 if self.k=='nj1' else 6
                m.box(s*(x-.184),.536,E-.498,s*(x+.184),.849,E-.439,INK)
                for j in range(n):
                    y=.54+.292*j/n
                    m.box(s*(x-.188),y,E-.468,s*(x+.188),y+.149/n,E-.357 if n==3 else E-.396,'333c45')

    def nanjing(self):
        # Two-piece windscreens and a conspicuous central emergency door.
        self.centre([(1.351,.683),(1.545,.723),(1.775,.796),(1.98,.919),(2.093,.961)],'4b789b',.012)
        self.centre([(1.978,.971),(2.168,.972),(3.025,.941),(3.243,.934),(3.316,.888)],INK,.023)
        for s in (-1,1):
            self.panel([(1.351,s*.676,s*.992),(1.545,s*.716,s*.989),
                        (1.775,s*.789,s*.989),(1.98,s*.91,s*.974)],'4c5d6b',.015)
            self.panel([(2.084,s*.052,s*.917),(2.136,s*.044,s*.939),(2.937,s*.043,s*.897),
                        (2.974,s*.066,s*.887)],GLASS,.036)
            self.wiper((s*.401,1.793),(s*.737,2.302),(s*.575,2.187),(s*.903,2.416))
            self.lamp(.839*s,1.543,.146,'headlight','ffce7e',.04)
            self.lamp(.875*s,1.824,.069,'taillight','ef3634',.037)
        self.panel([(.937,-.006,.006),(1.362,-.008,.008),(1.653,-.008,.008),(2.052,-.006,.006)],'4a525b',.022)
        self.centre([(3.003,.814),(3.216,.787)],FIBRE,.051)
        self.centre([(3.286,.917),(3.341,.954),(3.405,.954),(3.419,.9)],CARBON,.027)
        self.word(0,3.113,1.135,.138,'1  中国药科大学','ff7750',FIBRE,.08)
        self.word(.513,2.806,.238,.117,'095','c02135','ebead7',.071,'body','din')
        self.word(.754,2.806,.227,.117,'096','285097','ebead7',.071,'body','din')
        for x,w in [(.513,.238),(.754,.227)]:
            self.m.face([self.xyz(x+u*w*.51,2.806+v*.061,.068) for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                        'b4c5cb','interior',(0,0,-1))

    def suzhou(self):
        # A near-circular chin sweeps up the pillars of the pale green visor.
        rim=[(1.134,.174),(1.177,.348),(1.264,.53),(1.408,.691),(1.616,.806),
             (1.84,.869),(2.157,.911),(2.775,.978),(3.124,1.011),(3.316,1.04),
             (3.424,1.009),(3.511,.904),(3.562,.758)]
        self.centre(rim,LIME,.02)
        self.centre([(y+.067 if y<1.84 else y,x-.065 if y<3.1 else x-.098) for y,x in rim],'548b2d',.031)
        self.centre([(1.255,.115),(1.281,.27),(1.343,.421),(1.478,.576),(1.652,.695),
                     (1.862,.759),(2.183,.799),(2.787,.856),(3.125,.876),(3.328,.942),
                     (3.445,.933),(3.522,.866),(3.57,.727)],INK,.046)
        self.centre([(2.042,.714),(2.091,.743),(2.876,.784),(2.919,.753)],'435969',.059)
        self.centre([(2.949,.761),(3.24,.798)],FIBRE,.056)
        self.word(0,3.094,1.012,.163,'1  钟 南 街','ff7650',FIBRE,.084)
        self.wiper((-.22,1.708),(.262,2.222),(.025,2.12),(.591,2.379))
        # Interlocking Suzhou rings.
        for s in (-1,1):
            x=s*.062
            for i in range(15):
                def arc(i,r):
                    t=(i/18+.069)*tau
                    return self.xyz(x+s*.105*r*cos(t),1.557+.065*r*sin(t),.061)
                self.m.face([arc(i,.68),arc(i+1,.68),arc(i+1,1),arc(i,1)],
                            '0388bf' if s==1 else 'e15d22',normal=(0,0,1))
            # The lower stripe bends down over the corner of the body.
            def stripe(x,h):
                X,Y,Z=self.xyz(s*x,h,.016)
                return X+s*.008*(x/1.42)**15,Y,Z
            marks=[(.717,1.152,1.163),(.941,1.216,1.289),(1.099,1.274,1.376),
                   (1.216,1.31,1.434),(1.336,1.332,1.467),(1.393,1.337,1.474),(1.42,1.337,1.474)]
            stations=sorted({x for x,_,_ in marks}|{x for x,_ in self.bow if x>.717})
            lo,hi=[(x,y) for x,y,_ in marks],[(x,h) for x,_,h in marks]
            marks=[(x,sample(lo,x),sample(hi,x)) for x in stations]
            for (x,y,h),(X,Y,H) in zip(marks,marks[1:]):
                self.m.face([stripe(x,y),stripe(X,Y),stripe(X,H),stripe(x,h)],LIME,normal=(s,0,1))
            self.panel([(1.425,s*.869,s*.974),(1.521,s*.876,s*1.079),
                        (1.761,s*.992,s*1.185),(1.955,s*1.113,s*1.269),
                        (2.006,s*1.176,s*1.234)],STEEL,.028,step=.055)
            for i,(x,y) in enumerate([(.973,1.547),(1.073,1.724),(1.169,1.902)]):
                self.lamp(s*x,y,.086 if i!=1 else .064,'taillight' if i==2 else 'headlight','fa3841' if i==2 else 'ffe3ac',.061)

    def wuxi(self):
        # Wave at the base of the vermilion cowl and the reflected wave on the glass.
        self.centre([(1.173,.846),(1.238,1.011),(1.453,1.225),(1.647,1.343),
                     (1.808,1.388),(2.299,1.373),(2.867,1.344),(3.097,1.34),
                     (3.301,1.274),(3.45,1.121),(3.517,.976)],CERISE,.011)
        self.centre([(1.171,.85),(1.174,.846),(1.191,.688),(1.223,.482),(1.245,.256),(1.251,.02)],PEARL,.025)
        self.centre([(1.65,.79),(1.67,.864),(1.719,.931),(1.808,.974),(1.926,.985),
                     (2.217,1.011),(2.786,1.057),(3.09,1.094),(3.294,1.101),
                     (3.42,1.076),(3.508,.969),(3.561,.844),(3.591,.554)],INK,.027)
        self.centre([(1.619,.806),(1.658,.783),(1.681,.562),(1.742,.323),(1.763,.011)],CERISE,.036)
        self.centre([(1.771,.713),(1.795,.81),(1.861,.86),(1.955,.876),
                     (2.855,.939),(2.9,.902)],GLASS,.044)
        self.centre([(1.745,.711),(1.776,.688),(1.836,.402),(1.862,.02)],INK,.05)
        self.centre([(2.96,.868),(3.19,.883)],FIBRE,.045)
        self.word(0,3.077,1.066,.143,'1  南 方 泉','ff8752',FIBRE,.085)
        self.wiper((0,1.515),(-.42,2.067),(-.699,2.112),(.026,2.004))
        for s in (-1,1):
            self.lamp(1.092*s,1.389,.085,'headlight','ffedc3',.05)
            self.lamp(1.169*s,1.593,.113,'taillight','ed3135',.056)
        self.m.disc(self.xyz(0,1.074,.043),(0,0,1),.103,'be2330',n=20)
        self.panel([(1.035,-.096,-.066),(1.08,-.045,.012),(1.107,-.024,.006)],PEARL,.052)
        self.panel([(1.035,.074,.091),(1.098,.008,.061),(1.107,-.014,.024)],PEARL,.052)

def front(m,key,root,end):
    cab=Driver(m,key,root,end)
    cab.shell()
    for s in [-1,1]:cab.sidewall(s)
    cab.sill()
    {'nj1':cab.nanjing,'su1':cab.suzhou,'wx1':cab.wuxi}[key]()
    cab.screen.mount(cab.xyz,{'nj1':.045,'su1':.069,'wx1':.051}[key])
    line_cab(m,root,root+desk(key)[0]+.069,root+desk(key)[0],cab.xyz)
