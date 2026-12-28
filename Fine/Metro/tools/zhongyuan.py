"""Zhengzhou SFM48, Taiyuan Line 2 and Luoyang's peony-liveried B2.
Arc sections use a shallow cylindrical face, with individual cab profiles
and a deeper return to meet the side wall at each windscreen pillar.
"""
from math import sin,cos,pi
from coaches import side,rounded

INK='12202b'
MASK='10161e'
GLASS='254255'
LITE='527183'
WHITE='f3f2ed'
SILVER='c2c9ce'
GOLD='e9b526'
ZH='ba3028'
TY='dc3340'
LY='dc1f70'

MODELS={
 'zz1':dict(city='郑州',line='1',model='SFM48',train='B',head=20.354,mid=19.52,nose=2.74,doors=4,
     bands=[(1.209,WHITE),(1.251,ZH),(1.276,WHITE),(1.37,ZH),(1.86,WHITE),(2.886,MASK),(3.09,WHITE)],
     door='bands',accent=ZH,seat='9aa5ad',number='01311A',dest='河南大学新区',start='河南工业大学',
     via=['郑州大学','铁炉','绿城广场','二七广场','紫荆山','郑州东站'],consist='HPMMPT',
     note='中车四方增购车，回纹双腰线与竖排双圆灯。',
     sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-556-T.html',
              'https://www.hnr.cn/hnr/3g/3gds/201612/t20161221_2852172.html',
              'https://zh.wikipedia.org/wiki/郑州地铁1号线']),
 'ty2':dict(city='太原',line='2',model='大连全自动 A 型',train='A',head=24.4,mid=22.8,nose=2.96,doors=5,
     bands=[(1.608,SILVER),(1.696,TY),(1.773,SILVER),(2.89,MASK),(3.09,SILVER)],door='bands',
     accent=TY,seat='a0bac3',number='TYM 020021',dest='尖草坪',start='西桥',
     via=['通达街','龙城公园','南中环','长风街','大南门','大北门'],consist='HPMMPT',
     note='不锈钢车体，红银双环前窗与弧形侧灯带。',
     sources=['https://www.trainnets.com/archives/79286','https://www.china-emu.cn/UrbanRails/Line/140102/',
              'https://www.sohu.com/a/406418252_343106']),
 'ly1':dict(city='洛阳',line='1',model='株机 B2 型',train='B',head=20.,mid=19.5,nose=2.73,doors=4,
     bands=[(1.805,WHITE),(2.878,MASK),(3.015,WHITE),(3.09,'e85092')],door='bands',
     accent=LY,seat='badde5',number='01036A',dest='杨湾',start='红山',
     via=['武汉路','牡丹广场','王城公园','应天门','丽景门','夹马营'],consist='HPMMPT',
     note='牡丹与丝带涂装，粉色挑眉与上扬三联灯。',
     sources=['https://4g.dahe.cn/news/20210328818063','https://www.china-emu.cn/UrbanRails/Line/410301/',
              'https://www.sohu.com/a/408753093_676099','https://www.crrcgc.cc/en/2021-04/15/article_CE03AC2973CC4477AC0CC402FC81903B.html'])
}

# (Height, setback, half width of central mask at that height)
SHAPES={
 'zz1':[(.91,.345,.824),(1.04,.31,.834),(1.23,.286,.838),(1.636,.298,.849),
        (1.94,.328,.855),(2.34,.403,.869),(2.8,.511,.889),(3.09,.592,.914),
        (3.175,.626,.922),(3.322,.705,.939),(3.454,.786,.948),(3.54,.877,.94),
        (3.582,.948,.87),(3.608,1.031,.51),(3.616,1.134,0)],
 'ty2':[(.91,.282,1.42),(1.085,.286,1.42),(1.28,.31,1.42),(1.65,.384,1.42),
        (1.94,.447,1.42),(2.4,.569,1.42),(2.86,.707,1.42),(3.09,.793,1.42),
        (3.175,.843,1.417),(3.322,.925,1.38),(3.454,1.012,1.281),(3.54,1.087,1.116),
        (3.582,1.169,.87),(3.608,1.239,.51),(3.616,1.31,0)],
 'ly1':[(.91,.353,0),(1.05,.329,0),(1.176,.319,0),(1.196,.317,.265),(1.239,.314,.454),
        (1.325,.313,.605),(1.45,.315,.734),(1.627,.33,.843),(1.94,.369,.934),
        (2.325,.442,1.01),(2.758,.542,1.074),(3.015,.625,1.10),(3.09,.65,1.108),
        (3.175,.682,1.117),(3.322,.743,1.111),(3.454,.833,1.062),
        (3.54,.91,1.008),(3.582,.996,.87),(3.608,1.064,.51),(3.616,1.155,0)]
}
ROOF={3.09:1.42,3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}

# Shared driver glazing for the central plains and Fujian builds.
from contextlib import contextmanager
from aperture import planes, split

def _fair(rows,depth=.2):
    """Insert intermediate stations via monotone Hermite interpolation."""
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        yield a
        h=b[0]-a[0]
        if h<depth:continue
        mid=[a[0]+h*.5]
        for j in range(1,len(a)):
            slope=(b[j]-a[j])/h
            def tangent(q):
                v,w=rows[q],rows[q+1]
                neighbour=(w[j]-v[j])/(w[0]-v[0])
                return 2*neighbour*slope/(neighbour+slope) if neighbour*slope>0 else 0
            left=tangent(i-1) if i else slope
            right=tangent(i+1) if i+2<len(rows) else slope
            mid.append((a[j]+b[j])*.5+(left-right)*h*.125)
        yield tuple(mid)
    yield rows[-1]

def _rounded(poly):
    return [(.25*a+.75*c,.25*b+.75*d) for i,(c,d) in enumerate(poly)
            for a,b in (poly[i-1],poly[(i+1)%len(poly)])]

def _side_pane(z,w,y,h,r=.062,rake=0):
    a=z-w*.5; b=z+w*.5
    lo=y-h*.5;hi=y+h*.5
    p=[(a,lo+r),(a+r,lo),(b-r,lo),(b,lo+r),(b-rake,hi-r),(b-rake-r,hi),(a+r,hi),(a,hi-r)]
    return _rounded(p)

class Canopy:
    """Trim every underlying shell layer before installing recessed glass."""
    def __init__(self,root,rows,side):
        self.root=root
        self.rows=rows
        self.side=side
        self.cy=(rows[0][0]+rows[-1][0])/2
        def opening(poly,axis):
            us,vs=zip(*poly)
            return (axis,min(us),max(us),min(vs),max(vs),planes(poly))
        self.cuts=[opening([(w,y) for y,w in rows]+[(-w,y) for y,w in rows[::-1]],0)]
        self.cuts.extend(opening([(root+z,y) for z,y in poly],2) for poly in side)

    @contextmanager
    def trim(self,m):
        original=m.face
        def face(points,c,g='body',normal=None,uv=None):
            vs=list(points)
            if g not in ('body','interior') or uv is not None:
                return original(vs,c,g,normal,uv)
            y=[p[1] for p in vs]
            parts=None
            for i,lo,hi,a,b,edges in self.cuts:
                if min(y)>=b or max(y)<=a:continue
                if i==2 and min(abs(p[0]) for p in vs)<1.31:continue
                if i==0 and min(p[2] for p in vs)<self.root+1.:continue
                u=[p[i] for p in vs]
                if min(u)>=hi or max(u)<=lo:continue
                if parts is None:
                    parts=[[vs[0],vs[j-1],vs[j]] for j in range(2,len(vs))]
                def rotate(t):return [(z,y,x) for x,y,z in t] if i==2 else t
                parts=[rotate(q) for f in parts for q in split(rotate(f),edges)[0] if len(q)>=3]
            if parts is None:return original(vs,c,g,normal)
            for f in parts:original(f,c,g,normal)
        m.face=face
        try:yield
        finally:m.face=original

    def line_cabin(self,m,P,desk):
        dark='283441'
        g='interior'
        z=self.root
        # Inner returns follow the individual front profile all the way to each jamb.
        with self.trim(m):
            for s in (-1,1):
                def line(y):
                    q=P(s*1.298,y,-.080)
                    return [(s*1.322,y,z),(s*1.322,y,q[2]-.072)]+[P(s*x,y,-.08) for x in (1.298,1.21,1.109,.972,.72,.42,0)]
                h=1.
                for y in (1.72,1.879,2.14,2.535,2.814,2.979,3.125):
                    lo=line(h);hi=line(y)
                    for i in range(len(lo)-1):
                        m.face([lo[i],lo[i+1],hi[i+1],hi[i]],dark if i>0 else '546471' if y<1.9 else '8b979f',g,(-s,0,-1))
                    h=y
                # Roof and cab floor infill stop before the curved exterior.
                for y,d,c in [(3.125,-1,'637280'),(.997,1,'394957')]:
                    p=line(y)
                    for a,b in zip(p[1:],p[2:]):
                        m.face([a,b,(b[0],y,z),(a[0],y,z)],c,g,(0,d,0))
        for s in (-1,1):
            # Frosted strip, instrument ventilators and outboard grab.
            for y,w,l,c,h in [(3.107,.224,.75,'2b3944',g),(3.095,.123,.684,'e0efed','light')]:
                m.box(s*(.831-w*.5),y,z+.231,s*(.831+w*.5),y+.018,z+.231+l,c,h)
            for i in range(6):
                m.box(s*.303,3.102,z+.26+i*.055,s*.605,3.125,z+.281+i*.055,'263543',g)
            for y in (1.339,1.756):m.rod((s*1.225,y,z+.123),(s*1.323,y,z+.123),.018,'9da8b3',g,n=7)
            m.rod((s*1.225,1.32,z+.123),(s*1.225,1.78,z+.123),.019,'a7acb0@metal',g,n=8)
            # Low instrument glare shield does not obscure the standing view.
            for j in range(6):
                a=s*j*.18;b=s*(j+1)*.18
                m.face([(a,1.734,z+desk+.26),(b,1.734,z+desk+.26),P(b,1.753,-.083),P(a,1.753,-.083)],
                       '282828@leather',g,(0,1,0))
            # Lower shroud depth and louvres for the windscreen heater.
            m.box(s*.143,1.674,z+desk+.263,s*1.08,1.729,z+desk+.342,'25303a',g)
            for j in range(6):
                a=s*(.593+.056*j)
                m.box(a,1.723,z+desk+.289,a+s*.031,1.759,z+desk+.369,'0e1c23',g)
            # Access hatch for the wiper motor beside each front pillar.
            mount=P(s*1.034,2.426,-.111)
            x,y,d=mount
            m.box(x-s*.043,y-.145,d-.024,x+s*.042,y+.145,d+.001,'1c2833',g)
            for Y in (y-.117,y+.117):
                m.disc((x,Y,d-.026),(0,0,-1),.009,'9eacb7',g,7)
            for i in range(4):
                m.box(x-.024,y+.018*i,d-.03,x+.024,y+.018*i+.009,d-.022,'455564',g)
            # Soft black reveal, stepped aluminum profile and double-sided glass.
            for poly in self.side:
                U=sum(i for i,j in poly)/len(poly);V=sum(j for i,j in poly)/len(poly)
                def ring(x,f):
                    return [(s*x,V+(j-V)*f,z+U+(i-U)*f) for i,j in poly]
                for x,d,c in [(1.431,s,'223f545e'),(1.399,-s,'8eb1c32b')]:
                    m.face(ring(x,1.0),c,'glass',(d,0,0))
                for X,F,x,f,c,k in [(1.437,1.075,1.435,.983,'18212a','body'),(1.435,.983,1.409,.969,'566675','body'),
                                 (1.409,.969,1.309,.95,'23303b',g),(1.309,.95,1.31,1.102,'303e4b',g)]:
                    a,b=ring(X,F),ring(x,f)
                    for j in range(len(a)):
                        n=(s if k=='body' else -s,V-a[j][1],z+U-a[j][2])
                        m.face([a[j-1],a[j],b[j],b[j-1]],c,k,n)
                m.box(s*1.274,V-.511,z+U-.273,s*1.323,V-.494,z+U+.276,'475763',g)

    def screen(self,m,P,base):
        # Shade roller and brackets below the display housing.
        y=3.012
        h=P(.73,y,-.15)[2]
        m.rod((-.771,y,h),(.771,y,h),.034,'455461','interior',10)
        m.box(-.696,y-.063,h-.018,.696,y,h+.008,'202b33','interior')
        for s in (-1,1):
            m.box(s*.731,y-.043,h-.012,s*.774,y+.043,h+.077,'151f27','interior')
            m.disc((s*.75,y,h-.018),(0,0,-1),.01,'99a9b5','interior',7)
        # Curved laminated glass, band of solar frit, stepped inner and outer lips.
        r=self.rows;v=self.cy
        for (y,w),(h,W) in zip(r,r[1:]):
            for j in range(-8,8):
                pts=[(w*j/8,y),(w*(j+1)/8,y),(W*(j+1)/8,h),(W*j/8,h)]
                for d,t,c in [(1,base,'203c546b' if y<2.752 else '152f4c94'),(-1,base-.007,'94bbcb28')]:
                    m.face([P(x,a,t) for x,a in pts],c,'glass',(0,0,d))
        xy=[(w,y) for y,w in r]+[(r[-1][1]*t/7,r[-1][0]) for t in range(6,-7,-1)]
        xy+=[(-w,y) for y,w in r[::-1]]+[(r[0][1]*t/7,r[0][0]) for t in range(-6,7)]
        def ring(f,t):return [P(x*f,v+(y-v)*f,t) for x,y in xy]
        prev=ring(1.042,base-.002)
        for f,t,c,g in [(1.019,base+.008,'303e4a','body'),(.995,base+.011,'0b141d','body'),
                        (.989,base-.018,'1c2832','body'),(.973,-.089,'283542','interior'),
                        (1.054,-.1,'1b2630','interior')]:
            nxt=ring(f,t)
            for j,(x,y) in enumerate(xy):
                m.face([prev[j-1],prev[j],nxt[j],nxt[j-1]],c,g,(-x,v-y,1 if g=='body' else -1))
            prev=nxt


def desk(key):
    return ({'zz1':1.377,'ty2':1.565,'ly1':1.32}[key],0.)

def _canopy(key,root):
    rows={
     'zz1':[(1.903,.652),(1.924,.704),(1.964,.739),(2.431,.768),(2.827,.782),(2.865,.765),(2.89,.711)],
     'ly1':[(1.933,.745),(1.947,.773),(1.98,.803),(2.386,.873),(2.787,.915),(2.834,.894),(2.86,.861)],
     'ty2':[(1.865,.83),(1.88,.864),(1.923,.889),(2.4,.949),(2.762,.956),(2.816,.922),(2.84,.882)]}
    if key=='zz1':side=_side_pane(.553,.491,2.369,.73,.078)
    elif key=='ly1':side=_side_pane(.537,.454,2.397,.66,.055)
    else:side=_rounded([(.667,2.103),(1.15,1.941),(1.198,1.996),(1.274,2.655),
                        (1.21,2.741),(.767,2.737)])
    return Canopy(root,list(_fair(rows[key],.245)),[side])

SHAPES={k:list(_fair(v,.193)) for k,v in SHAPES.items()}

def setback(key,y):
    a=SHAPES[key]
    for (h,z,_),(H,Z,_) in zip(a,a[1:]):
        if y<=H:
            return z+(Z-z)*(y-h)/(H-h)
    return a[-1][1]

def front_z(key,end,x,y):
    # Progressively steeper curvature approaching the corner of the cab.
    u=abs(x)
    k={'zz1':.077,'ly1':.07,'ty2':.083}[key]
    return end-setback(key,y)-k*u*u-1.46*max(0,u-1.08)**2-10.7*max(0,u-1.292)**2

def shell(m,key,root,end):
    for s in (-1,1):
        rows=[]
        for y,d,central in SHAPES[key]:
            w=ROOF.get(y,1.42)
            def pt(x): return (s*x,y,front_z(key,end,x,y))
            # Integrate accent piping directly into the loft.
            edge=central
            if key=='ly1' and y>1.32:
                edge=min(w,central+(.196*min(1,(y-1.32)*.65)))
            points=[pt(central*j/10) for j in range(11)]+[pt(edge)]
            points.extend(pt(edge+(w-edge)*r) for r in (.192,.362,.535,.67,.78,.86,.92,.963,.99,1))
            if key=='ty2':
                points=[pt(w*j/14) for j in range(15)]+[pt(w*f) for f in (.94,.963,.981,.994,1.)]
                # Higher return follows the raked black side mask.
                seam=root+.995-.271*(y-1.)
                points.append((s*w,y,seam))
            points.append((s*w,y,root))
            rows.append(points)
        for a,b in zip(rows,rows[1:]):
            for i in range(len(a)-1):
                if key=='ty2':
                    c=MASK if i<20 and a[0][1]>=1.085 else WHITE
                elif i==10: c='e7448c'
                elif i<10: c=MASK
                elif key=='ly1' and 3.015<=a[0][1]<3.322: c='e85092'
                else: c=WHITE
                m.face([a[i],a[i+1],b[i+1],b[i]],c,normal=(s,.12,1))
        # Cap the exposed bottom of the nose.
        for p,q in zip(rows[0],rows[0][1:]):
            m.face([p,q,(q[0],.91,root),(p[0],.91,root)],'37434f',normal=(0,-1,0))

def visor(m,key,end,canopy):
    def P(x,y,t=.018):return (x,y,front_z(key,end,x,y)+t)
    def panel(rings,c,t=.018,g='body'):
        with canopy.trim(m):
            tile(rings,c,t,g)
    def tile(rings,c,t,g):
        # Rows in a windscreen patch are indexed by actual height.
        for (y,w),(h,W) in zip(rings,rings[1:]):
            for j in range(-5,5):
                m.face([P(w*j/5,y,t),P(w*(j+1)/5,y,t),P(W*(j+1)/5,h,t),P(W*j/5,h,t)],c,g,(0,0,1))
    def line(a,b,c,r=.014,t=.025,g='body',steps=4):
        x,y=a
        X,Y=b
        p=P(x,y,t)
        for j in range(1,steps+1):
            q=P(x+(X-x)*j/steps,y+(Y-y)*j/steps,t)
            m.rod(p,q,r,c,g,5)
            p=q
    def label(x,y,w,h,txt,col,bg,lit=False,font='bold',t=.035):
        m.label([P(x+u*w/2,y+v*h/2,t) for u,v in ((-1,1),(-1,-1),(1,-1),(1,1))],txt,col,bg,'light' if lit else 'body',font)
    if key=='ty2':
        # Nested elliptical gasket and the crimson trim, recessed top corners.
        frame=[(1.083,.09),(1.128,.397),(1.217,.658),(1.394,.864),(1.6,.987),
               (1.88,1.079),(2.4,1.142),(2.95,1.145),(3.127,1.126),
               (3.255,1.064),(3.34,.93),(3.39,.627),(3.411,.09)]
        for c,f,t in [('45505a',1.037,.015),('101923',1.018,.022),('dbe0df',.993,.03),
                      (TY,.977,.036),('c7cfd3',.92,.041),('1a2635',.897,.047)]:
            panel([(2.26+(y-2.26)*f,w*f) for y,w in frame],c,t)
        panel([(1.414,.543),(1.535,.76),(1.71,.845),(1.867,.901),(2.54,.997),
               (2.9,1.003),(3.03,.958),(3.128,.847),(3.169,.537)],'293a4c',.054)
        base=.069
        panel([(1.303,.289),(1.407,.588),(1.55,.749),(1.796,.876)],'3d5261',.061)
        # Interlocking stylised uprights on the lower glazing.
        for s in (-1,1):
            line((0,1.462),(s*.143,1.566),'dde4df',.018,.093,steps=1)
            line((s*.143,1.566),(s*.143,1.456),'dde4df',.021,.093,steps=1)
            line((s*.151,1.638),(0,1.536),'dde4df',.017,.093,steps=1)
            for a,b in [((.143,1.6),(.162,1.643)),((.026,1.433),(.131,1.399))]:
                line((s*a[0],a[1]),(s*b[0],b[1]),TY,.018,.094,steps=1)
        label(0,.989,.433,.084,'02002',MASK,WHITE,font='din',t=.025)

        for s in (-1,1):
            curve=[(.819,1.329),(.991,1.55),(1.128,1.858),(1.214,2.218),(1.242,2.367)]
            for a,b in zip(curve,curve[1:]):
                for c,r,t in [('080d18',.071,.026),('606d7c',.048,.054),('1c2532',.035,.078)]:
                    line((s*a[0],a[1]),(s*b[0],b[1]),c,r,t,steps=2)
            for x,y in ((.899,1.432),(.998,1.562),(1.089,1.767),(1.165,1.985)):
                for j,(r,c) in enumerate([(.048,'8894a1'),(.041,'152330'),(.033,'fffbdf')]):
                    m.disc(P(s*x,y,.114+.005*j),(.23*s,.21,1),r,c,'headlight' if j==2 else 'body')
            line((1.2*s,2.08),(1.24*s,2.326),'ff3026',.026,.114,'taillight',steps=2)
        wiper=((.073,1.772),(-.451,2.376),(-.116,2.786))
    elif key=='ly1':
        base=.029
        # Stylised blossom symbol.
        for t in (-1,1):
            for j in range(3):
                x=t*(.059+.047*j)
                y=1.372+.075*j
                m.disc(P(x,y,.039),(.02*t,.07,1),.078,'eb165b',n=9)
            line((0,1.303),(.163*t,1.265),LY,.023,.036,steps=2)
        m.disc(P(0,1.507,.057),(0,0,1),.101,'e82862')
        label(0,1.079,.272,.089,'0103',MASK,WHITE,font='din')
        for s in (-1,1):
            m.disc(P(.791*s,3.02,.036),(s*.16,.3,1),.067,'490f23')
            m.disc(P(.791*s,3.02,.04),(s*.16,.3,1),.047,'ff2047','taillight')
            # Three lenses in a swept pod, increasing height to the flank.
            seed=[(.659,1.262,1.273),(.704,1.254,1.364),(.81,1.261,1.466),
                  (.965,1.295,1.547),(1.101,1.345,1.586),(1.214,1.433,1.595),(1.241,1.503,1.533)]
            for (x,y,u),(X,Y,U) in zip(seed,seed[1:]):
                for c,f,t in [(MASK,1,.018),('364257',.767,.029)]:
                    m.face([P(s*a,(b+d)/2+l*(d-b)*f/2,t) for a,b,d,l in [(x,y,u,-1),(X,Y,U,-1),(X,Y,U,1),(x,y,u,1)]],c,normal=(s*.24,0,1))
            for j,(x,y) in enumerate([(.803,1.367),(.961,1.415),(1.113,1.47)]):
                lens(m,P(s*x,y,.046),s*.183,j==0,.073,.052)
        wiper=((-0.133,1.621),(.344,2.356),(.529,2.825))
    else:
        panel([(1.104,.641),(1.127,.719),(1.19,.749),(1.704,.742),(1.78,.674)],'425363')
        base=.029
        for s in (-1,1):
            # Tangential corners and return strokes of the linked Zhengzhou symbol.
            xy=[(-.02,.136),(-.02,-.067),(-.129,-.067),(-.129,.063),
                (-.073,.063),(-.073,-.019)]
            for a,b in zip(xy,xy[1:]):
                line((s*a[0],1.446+s*a[1]),(s*b[0],1.446+s*b[1]),GOLD,.019,.044,steps=1)
            # Rhomboid optical stack framed by a double red elbow of LEDs.
            for c,dx,dy,t in [(INK,0,0,.015),('445164',.036,.032,.03)]:
                pts=[(.904+dx,1.273+dy),(1.09-dx,1.376+dy),(1.263-dx,1.91-dy),(1.007+dx,1.856-dy)]
                m.face([P(s*x,y,t) for x,y in pts],c,normal=(s*.25,0,1))
            for x,y in [(1.022,1.472),(1.088,1.676)]:
                lens(m,P(s*x,y,.056),s*.179,False,.088,.055)
            for j in range(2):
                for a,b in [((.948+.032*j,1.36),(1.033+.032*j,1.815-.032*j)),
                            ((1.033+.032*j,1.815-.032*j),(1.223,1.857-.032*j))]:
                    line((s*a[0],a[1]),(s*b[0],b[1]),'872833',.013,.057,steps=1)
                    line((s*a[0],a[1]),(s*b[0],b[1]),'ff3835',.011,.075,'taillight',steps=1)
        label(0,1.011,.358,.1,'0131',SILVER,MASK,font='din')
        wiper=((0,1.878),(-.548,2.367),(-.543,2.779))
    canopy.screen(m,P,base)
    a,b,c=wiper
    d=(b[0]-(c[0]-b[0])*.78,b[1]-(c[1]-b[1])*.78)
    for e in (0,.042):line((a[0]+e,a[1]),(b[0]+e,b[1]),'17232f',.013,base+.048,steps=4)
    line(d,c,'101925',.021,base+.064,steps=5)
    for pos,r in [(a,.049),(b,.026)]:
        for i,(scale,col) in enumerate([(1.,'0e1620'),(.58,'667586'),(.28,'283441')]):
            m.disc(P(*pos,base+.068+i*.004),(0,.18,1),r*scale,col,n=12)
    line((d[0]+.013,d[1]),(c[0]+.013,c[1]),'69717b',.006,base+.079,steps=5)
    u=MODELS[key]
    # Keep the LED panel short so no part cuts through the brow curvature.
    y=3.021 if key=='ty2' else 3.065
    panel([(y-.116,.657),(y+.116,.658)],'0b121d',base+.015)
    label(-.494,y,.109,.143,u['line'],'ffa04e','0b121d',True,'din',base+.056)
    label(.097,y,.829 if key=='zz1' else .61,y*.05,u['dest'],'ffc35b','0b121d',True,'bold',base+.056)

def lens(m,p,t,red,r,R):
    x,y,z=p
    prev=m._ring((x,y,z-.008),(t,.05,1),r,18)
    for i,(h,c) in enumerate([(.955*r,'95a0b3'),(.825*r,'2d394a'),(.763*r,'bbc3d0'),(.613*r,'28354a')]):
        ring=m._ring((x,y,z+.004+i*.004),(t,.05,1),h,18)
        for j in range(len(ring)):
            m.face([prev[j-1],prev[j],ring[j],ring[j-1]],c,normal=(t,.05,1))
        prev=ring
    m.face(prev,'28354a',normal=(t,.05,1))
    m.disc((x,y,z+.018),(t,.05,1),R,'ff3030' if red else 'fffada','taillight' if red else 'headlight')

def side_cab(m,key,root,end):
    for s in (-1,1):
        def patch(path,c,x=1.425):
            m.face([(s*x,y,root+z) for z,y in path],c,normal=(s,0,0))
        def stripe(z,Z,y,Y,c,x):
            patch([(z,y),(Z,y),(Z,Y),(z,Y)],c,x)
        def glass(path,zc,yc):
            for j,(scale,c) in enumerate([(1,'0d141e'),(.948,'475562'),(.921,'141c25'),(.85,GLASS)]):
                patch([(zc+(z-zc)*scale,yc+(y-yc)*scale) for z,y in path],c,1.429+j*.002)
        if key=='ty2':
            stripe(0,.314,1.608,1.696,TY,1.426)
            glass([(.592,2.05),(1.182,1.852),(1.23,1.934),(1.33,2.726),
                   (1.23,2.78),(.742,2.768)],1.07,2.28)
            for k in range(7):
                stripe(.099+k*.038,.113+k*.038,2.703,2.78,INK,1.426)
        else:
            # Driver's side access, grab recess, sill and hinges.
            patch(rounded(.527,2.014,.832,1.996,.08),INK)
            patch(rounded(.527,2.014,.798,1.968,.076),WHITE,1.427)
            if key=='zz1':
                stripe(0,.947,1.86,2.886,MASK,1.428)
                patch([(.941,1.86),(.989,1.872),(1.025,1.916),(1.05,2.018),
                       (1.05,2.78),(.999,2.87),(.941,2.886)],MASK,1.429)
                patch(rounded(.51,3.004,.574,.113,.031),'a3abad')
                patch(rounded(.51,3.004,.56,.098,.027),WHITE,1.426)
                for a,b,z in [(1.209,1.251,1.883),(1.276,1.37,1.954)]:
                    stripe(0,.966,a,b,ZH,1.429)
                    patch([(.966,a),(.966,b),(z,1.239)],ZH,1.429)
                glass(rounded(.553,2.369,.58,.876,.117),.553,2.369)
                stripe(.341,.763,2.65,2.691,LITE,1.437)
            else:
                glass(rounded(.537,2.397,.54,.79,.053),.537,2.397)
                stripe(.337,.735,2.657,2.678,LITE,1.437)
                # Raise the ribbon from the field to the driver's droplight.
                for j in range(8):
                    z=j*.125
                    Y=lambda z:1.447+.356*z*z
                    patch([(z,Y(z)),(z+.125,Y(z+.125)),(z+.125,Y(z+.125)+.086),(z,Y(z)+.086)],
                          'a4124e',1.429)
            for z in (.116,.928):
                stripe(z-.01,z+.01,1.08,2.962,'42515b',1.437)
            for y in (1.19,2.547):
                m.box(s*1.435,y,root+.924,s*1.455,y+.102,root+.948,'757b81')
            stripe(.171,.236,1.362,1.606,'32424f',1.434)
            m.rod((s*1.444,1.407,root+.18),(s*1.444,1.517,root+.18),.013,'c9cfd0',n=6)
            m.box(s*1.349,.851,root+.168,s*1.449,.903,root+.917,'a7acb0@metal')
            stripe(.196,.89,.946,.969,'47505a',1.431)

def skirt(m,key,root,end):
    floor=.541 if key=='zz1' else .47
    color='252e39' if key=='zz1' else WHITE
    # Exposed central Scharfenberg pocket, tapered cheeks and parking steps.
    m.box(-1.28,.876,root,1.28,.91,end-.38,'435062')
    m.box(-.64,.535,end-1.309,.64,.89,end-.914,'1b252f')
    for s in (-1,1):
        path=[(.498,.313),(.976,.366),(1.151,.422),(1.292,.51),(1.389,.666),(1.407,.834)]
        if key=='ty2': path=[(.477,.242),(.883,.287),(1.121,.363),(1.258,.456),(1.365,.612),(1.42,.861)]
        path.append((1.42,end-root))
        for i,((x,z),(X,Z)) in enumerate(zip(path,path[1:])):
            for lo,hi,c in [(floor,floor+.037,'6c747c'),(floor+.037,.873,color),
                            (.873,.891,INK),(.891,.91,color)]:
                m.face([(s*x,lo,end-z),(s*X,lo,end-Z),(s*X,hi,end-Z),(s*x,hi,end-z)],c,normal=(s,0,1))
            m.face([(s*x,floor,end-z),(s*X,floor,end-Z),(s*X,floor,max(root,end-Z-.354)),(s*x,floor,max(root,end-z-.354))],'3b454f',normal=(0,-1,0))
        m.box(s*.498,floor,end-.98,s*.523,.916,end-path[0][1],INK)
        for j in range(5):
            z=.319 if key=='ty2' else .388
            y=.572+j*.053
            m.box(s*.674,y,end-z-.127,s*.996,y+.047,end-z+.058,'27323b')
            m.box(s*.679,y+.013,end-z+.058,s*.991,y+.025,end-z+.074,'52616c')
        if key=='zz1':
            m.box(s*.99,.455,end-.926,s*1.218,.557,end-.537,'49515d')
            m.box(s*1.317,.509,root+.183,s*1.425,.546,root+.904,'899498')
        for j in range(2):
            m.rod((s*(.364+.061*j),.779,end-.79),(s*(.201+.064*j),.491,end-.284),.027,'171e25',n=6)
        m.disc((s*.606,.788,end-(.236 if key=='ty2' else .306)),(.06*s,0,1),.031,'e23324')
    m.box(-.119,.577,end-1.21,.119,.759,end-.116,'36404a')
    m.box(-.269,.558,end-.242,.269,.799,end-.072,'59616a')
    m.box(-.255,.572,end-.072,.255,.781,end-.065,'939da3')
    m.box(-.19,.792,end-.221,.19,.847,end-.098,'28333e')
    m.box(-.152,.491,end-.192,.152,.559,end-.085,'171e26')
    m.disc((.106,.669,end-.062),(0,0,1),.084,'212934')
    m.rod((-.106,.668,end-.066),(-.106,.668,end-.012),.051,'24313e')
    for x in (-.221,.221):
        for y in (.61,.745):m.disc((x,y,end-.063),(0,0,1),.014,'29333b',n=7)

def front(m,key,root,end):
    canopy=_canopy(key,root)
    with canopy.trim(m):
        shell(m,key,root,end)
        side_cab(m,key,root,end)
    visor(m,key,end,canopy)
    canopy.line_cabin(m,lambda x,y,t:(x,y,front_z(key,end,x,y)+t),desk(key)[0])
    skirt(m,key,root,end)

def blossom(m):
    """A small painted peony swatch shared by every leaf of this train."""
    key='ly1_peony'
    if key not in m.atlas.tiles:
        from PIL import Image,ImageDraw
        from random import Random
        rng=Random(127)
        im=Image.new('RGB',(512,512),'#'+WHITE)
        d=ImageDraw.Draw(im)
        d.polygon([(0,203),(236,266),(222,332),(0,283)],'#ae1453')
        d.polygon([(512,246),(301,208),(286,284),(512,297)],'#c82368')
        d.ellipse((64,97,461,436),'#840e42')
        def leaf(theta,w,r,center,palette):
            x,y=center
            c,s=cos(theta),sin(theta)
            for i,col in enumerate(palette):
                u=i/len(palette)
                points=[]
                for j in range(36):
                    t=2*pi*j/36
                    a=cos(t)*w*(1-.43*u)*(.72+.26*sin(t))
                    b=r*(.64+.34*sin(t)+.045*sin(6*t+.25)+.021*sin(10*t))
                    b*=1-.72*u
                    points.append((x+c*a-s*b,y+s*a+c*b))
                d.polygon(points,fill='#'+col)
        for j,(n,w,r) in enumerate(((14,129,227),(12,96,187),(9,97,139),(8,69,104),(7,42,68))):
            for k in range(n):
                q=2*pi*k/n+.71*j+rng.uniform(-.14,.14)
                palette=['ff9abd','e94886','cf225d','9a0b44','650b32'] if cos(q)<-.1 else ['e0467e','c1195a','a1083c','7e0937','530626']
                if j>2: palette=['ffc9dc','ff89b6','ea447f','c01b64','8d0846']
                leaf(q,w*rng.uniform(.72,1.15),r*rng.uniform(.73,1.07),(249+6*j,248-14*j),palette)
        for k in range(26):
            a=2*pi*k/26
            x=273+cos(a)*rng.randint(20,44)
            y=192+sin(a)*rng.randint(21,46)
            d.ellipse((x-4,y-5,x+4,y+5),'#f1bc50')
        d.ellipse((258,175,288,209),'#889246')
        im=im.resize((182,182),Image.Resampling.LANCZOS)
        m.atlas.tile(key,im.convert('RGBA'))
    return m.atlas.tiles[key]

def door_art(m,key,s,z,width,x,g):
    t=1 if g.endswith('_p') else -1
    if key=='ly1':
        q=blossom(m)
        if s*t>0:q=q[::-1]
        m.face(side(s,z,1.441,width-.054,.683,x),None,g,uv=q)
    elif key=='zz1':
        # Opposed leiwen motifs return the upper of the two red sill stripes.
        def band(a,b,y,Y,col,d=0):
            u=z+t*width*((a+b)/2-.5)
            m.face(side(s,u,(y+Y)/2,(b-a)*width,Y-y,x+d),col,g)
        band(.033,.964,1.172,1.638,WHITE)
        band(.086,.965,1.209,1.251,ZH,.002)
        band(.086,.166,1.251,1.636,ZH,.002)
        band(.166,.828,1.561,1.636,ZH,.002)
        band(.711,.828,1.417,1.561,ZH,.002)
        band(.373,.711,1.417,1.487,ZH,.002)
        band(.249,.372,1.277,1.487,ZH,.002)
        band(.372,.965,1.277,1.368,ZH,.002)

def decorate(m,key,s,lo,hi,cab):
    if key!='ly1': return
    # Twisting silk streaks have a different visible face on each half-wave.
    n=22
    def end(i):
        a=2*pi*i/n
        y=1.44+.224*sin(a)
        h=.017+.043*abs(cos(a+.35))
        z=lo+(hi-lo)*i/n
        return [(s*1.424,y+l*h,z) for l in (-1,1)]
    for i in range(n):
        a,b=end(i),end(i+1)
        c=LY if (i+1)%n<5 or (i+1)%n>16 else '9d1c4e'
        m.face(a+b[::-1],c,normal=(s,0,0))
