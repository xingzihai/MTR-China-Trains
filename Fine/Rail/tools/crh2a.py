"""CRH2A. Raised glazed canopy, upper lamps, split shroud and recessed snow wing."""
from bisect import bisect_right
from math import cos, sin, tau
from mesh import add, mul, unit
from coaches import side, rounded

NOSE = 8.45
WHITE, BLUE = 'e9edef', '1246a3'
BANDS = [(1.635,WHITE), (1.802,BLUE), (3.09,WHITE)]

# Cross sections from the entrance vestibule to the knuckle cover.
# z, half beam, belly, widest chine, crown, cab/tip section blend
LOFT = [
 (0.,1.42,.755,1.25,3.616,0.),
 (.92,1.42,.755,1.25,3.616,0.),
 (1.68,1.42,.755,1.25,3.614,.03),
 (2.21,1.42,.755,1.25,3.608,.30),
 (2.62,1.42,.755,1.25,3.596,.68),
 (2.87,1.42,.755,1.25,3.583,.89),
 (3.08,1.42,.755,1.25,3.569,1.),
 (3.32,1.42,.755,1.25,3.547,1.),
 (3.55,1.418,.755,1.245,3.496,1.01),
 (3.84,1.413,.755,1.232,3.362,1.05),
 (4.15,1.407,.755,1.214,3.116,1.13),
 (4.51,1.395,.755,1.191,2.796,1.25),
 (4.84,1.38,.755,1.167,2.543,1.39),
 (5.21,1.361,.755,1.141,2.366,1.54),
 (5.62,1.334,.754,1.117,2.272,1.70),
 (6.04,1.30,.752,1.093,2.197,1.79),
 (6.44,1.252,.749,1.072,2.121,1.84),
 (6.85,1.192,.746,1.055,2.027,1.88),
 (7.22,1.124,.744,1.043,1.916,1.92),
 (7.54,1.043,.744,1.034,1.796,1.95),
 (7.82,.944,.751,1.027,1.666,1.98),
 (8.03,.83,.767,1.022,1.528,2.),
 (8.20,.684,.792,1.019,1.383,2.),
 (8.33,.498,.837,1.016,1.247,2.),
 (8.41,.308,.903,1.014,1.14,2.),
 (NOSE,.046,.996,1.013,1.031,2.)]
Z = [a[0] for a in LOFT]

# Normalized half sections from the side chine, moving up and inwards.
CAB = [(1,0),(.994,.159),(.979,.232),(.926,.432),(.862,.588),
       (.796,.708),(.726,.802),(.645,.875),(.540,.933),(.397,.973),(.211,.994),(0,1)]
CAP = [(1,0),(.997,.108),(.983,.213),(.946,.361),(.885,.505),
       (.81,.631),(.72,.744),(.611,.836),(.487,.906),(.341,.961),(.18,.991),(0,1)]


def section(row):
    z,w,base,chine,top,k = row
    shell=[(1.42,1.25),(1.42,1.635),(1.42,1.802),(1.42,2.545),
           (1.42,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),
           (1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
    a=[(x/1.42,(y-1.25)/2.366) for x,y in shell]
    if k>=1: a,b,k=CAB,CAP,k-1
    else: b=CAB
    profile=[(w*(x+(u-x)*k),chine+(top-chine)*(y+(v-y)*k))
             for (x,y),(u,v) in zip(a,b)]
    fraction=max(0,min(1,(z-3.5)/4.6))
    skirt=[(0,0),(.66,.015),(.90,.105),(.98,.31),(1,.55)]
    fairing=[(0,0),(.5,.048),(.758,.173),(.916,.399),(.986,.689)]
    belly=[(w*(x+(u-x)*fraction),base+(chine-base)*(y+(v-y)*fraction))
           for (x,y),(u,v) in zip(skirt,fairing)]
    return belly+profile


def desk(key):
    return 3.43,0.


def _cubic(xs,columns):
    """Shape-preserving Hermite interpolation of a family of section curves."""
    derivatives=[]
    for ys in columns:
        widths=[b-a for a,b in zip(xs,xs[1:])]
        slopes=[(b-a)/w for a,b,w in zip(ys,ys[1:],widths)]
        d=[slopes[0]]
        for a,b,u,v in zip(slopes,slopes[1:],widths,widths[1:]):
            d.append(0. if a*b<=0 else 3*(u+v)/((u+2*v)/a+(v+2*u)/b))
        derivatives.append(d+[slopes[-1]])
    def evaluate(x):
        i=max(0,min(len(xs)-2,bisect_right(xs,x)-1))
        w=xs[i+1]-xs[i]
        t=(x-xs[i])/w
        q=t*t*(3-2*t)
        return tuple(y[i]*(1-q)+y[i+1]*q+w*t*(1-t)*((1-t)*d[i]-t*d[i+1])
                     for y,d in zip(columns,derivatives))
    return evaluate


class _Canopy:
    """The skin and laminated panes share an exact boundary in (station, section)
    space. Both CRH2 nose families use this construction, each with its own
    measured loft, opening shapes and paint. No hidden panel under the visor.
    """
    def __init__(self,m,root,stations,profile,stencils,base):
        from aperture import split
        self.m,self.root=m,root
        zs=[a[0] for a in stations]
        profiles=[profile(row) for row in stations]
        cap=self.cap=len(profiles[0])-1
        self.frames={}
        self.points={}
        self.curve=_cubic(zs,list(zip(*[[v for pt in row for v in pt] for row in profiles])))
        cross=[0]
        for j in range(cap):
            if j<6 or j>=cap-5:cross.append(j+.5)
            cross.append(j+1)
        # Sample the mould more closely where the knuckle cover turns under.
        cuts=set(zs)
        for a,b in zip(zs,zs[1:]):
            if a>=5.3 or (b-a>.3 and a<2): cuts.add((a+b)*.5)
        paint=[]
        for col,poly in stencils:
            z,lo,hi=zip(*poly)
            cuts.update(z)
            paint.append((col,z[0],z[-1],_cubic(z,[lo,hi])))
        cuts=sorted(cuts)
        self.cuts=cuts
        def emit(polygon,c,lining):
            pane=c[0]=='*'
            for side in (-1,1):
                outside=[self.point(z,h,side,0.) for z,h in polygon]
                if side<0:outside[1:]=outside[:0:-1]
                m.face(outside,c[1:] if pane else c,'glass' if pane else 'body')
                if lining:
                    inside=[(x*.968,1.67+.971*(y-1.67),z-.018*(z-root)/5.4)
                            for x,y,z in outside]
                    inside[1:]=inside[:0:-1]
                    m.face(inside,'91b0c32d' if pane else lining,'glass' if pane else 'interior')
        for z,w in zip(cuts,cuts[1:]):
            layers=[]
            for c,lo,hi,bound in reversed(paint):
                if lo<=z and w<=hi:
                    a,b=bound(z)
                    f,g=bound(w)
                    layers.append((c,a,b,f,g))
            for l,h in zip(cross,cross[1:]):
                i,j=bisect_right(zs,z)-1,int(l)
                col=base(i,j)
                # Uniform paint around the rolled end. The enamel response
                # and the actual surface curvature supply the underside tone.
                if z>=7.2 and j<5:col='e5eaec'
                raw=[[(z,l),(z,h),(w,h),(w,l)]]
                lining=None
                if z<5.62 and l>=5:
                    lining=('283847' if h<8 or z>=3.2 else
                            'b6bbbe' if h<cap-3 else 'c8c9c4')
                for c,a,b,f,g in layers:
                    if not raw or max(b,g)<=l or min(a,f)>=h:continue
                    if min(b,g)>=h and max(a,f)<=l:
                        for p in raw:emit(p,c,('222f3a' if c=='101924' else lining))
                        raw=[]
                        break
                    # Two oriented halfplanes for each trapezoidal part of the mask.
                    edges=[(a-f,w-z,f*z-a*w),(g-b,z-w,b*w-g*z)]
                    rem=[]
                    for poly in raw:
                        outside,inside=split(poly,edges)
                        rem.extend(p for p in outside if len(p)>=3)
                        if len(inside)>=3:
                            emit(inside,c,('222f3a' if c=='101924' else lining))
                    raw=rem
                for p in raw:emit(p,col,lining)
        for s in (-1,1):
            m.face([self.point(zs[-1],h,s,0.) for h in cross],WHITE,normal=(0,0,1))

    def point(self,z,h,s,offset=.009):
        if z not in self.frames:
            t=self.curve(z)
            self.frames[z]=_cubic(list(range(self.cap+1)),[t[::2],t[1::2]])
        if (z,h) not in self.points:
            x,y=self.frames[z](h)
            self.points[z,h]=(x,y)
        x,y=self.points[z,h]
        p=(s*x,y,self.root+z)
        if not offset:return p
        return add(p,mul(unit((s*max(0.,min(1.,(self.cap-h)/4.8)),
                               min(1.,max(0.,(h-7)/6.)),.58 if h>=10 or z>7 else .0)),offset))


def _projector(m,p,n,red=False):
    """Stepped reflector, gasket, polished rim and live amber-white/red lamp."""
    n=unit(n)
    before=None
    for r,d,c in [(.095,-.038,'131c27'),(.091,.0,'34404b'),(.082,.006,'acb6bd'),
                  (.079,.003,'e3e3dd'),(.067,-.008,'4b616d'),(.059,.004,'9d4350' if red else 'c4d8db')]:
        ring=m._ring(add(p,mul(n,d)),n,r,14)
        if before:
            for i in range(14):
                m.face([before[i-1],before[i],ring[i],ring[i-1]],c)
        before=ring
    m.face(before,'662639' if red else 'd3dce1',normal=n)
    m.disc(add(p,mul(n,.006)),n,.053,'ff2f36' if red else 'fff6d7',
           'taillight' if red else 'headlight',n=10)


def _pantograph(m,hinge,pivot,path):
    """Parked wiper with parallel arms, hinge cap and curved blade carrier."""
    m.rod(hinge,add(hinge,(0,-.04,-.041)),.049,'172330',n=10)
    for y in (0.,-.025):
        m.rod(add(hinge,(0,y,0)),add(pivot,(0,y,0)),.010,'212b35',n=6)
    m.rod(add(pivot,(0,-.029,0)),add(pivot,(0,.009,.008)),.022,'151b26',n=7)
    m.disc(add(hinge,(0,.009,.012)),(0,.6,1),.019,'74818c',n=8)
    for a,b in zip(path,path[1:]):
        m.rod(a,b,.014,'111923',n=6)


def _liner(m,root,desk,end,shell):
    """Forward equipment apron, demister slots, cab side moulding and lights."""
    i='interior'
    # An inward curving valance links the console to the glass sill.
    # Enclose the forward equipment bay at the termination of the liner.
    # Its dark cap is a true cross section and cannot poke through the bonnet.
    for side in (-1,1):
        edge=[]
        for j in range(10,2*shell.cap+1):
            x,y,z=shell.point(end+.083,j*.5,side,0.)
            edge.append((x*.982,1.67+.989*(y-1.67),z))
        m.face([(0,1.03,z),*edge],'212d39',i,(0,0,-1))
    prev=None
    for off,w,y in [(desk+.248,.92,1.715),(desk+.443,.89,1.79),
                    (end-.44,.846,1.884),(end-.21,.774,1.944),(end,.64,2.004)]:
        z=root+off
        rim=[(x*w,y+.041*x*x,z) for x in (-1,-.83,-.4,0,.4,.83,1)]
        if prev:
            for j in range(6):
                m.face([prev[j],rim[j],rim[j+1],prev[j+1]],
                       '282828@leather' if j in (0,5) else '242f38',i,(0,1,-.33))
        for x in (-1,1):
            if prev:
                a,b=prev[0 if x<0 else -1],rim[0 if x<0 else -1]
                m.face([a,b,(b[0],.983,z),(a[0],.983,a[2])],'24303b',i,(x,0,0))
        prev=rim
    z=root+end
    for j in range(6):
        a,b=prev[j:j+2]
        m.face([a,b,(b[0],2.181,z+.036),(a[0],2.181,z+.036)],'213141',i,(0,0,-1))
    m.box(-.891,.988,root+desk+.242,.891,1.73,root+desk+.292,'262f39',i)
    for s in (-1,1):
        for k in range(4):
            z=root+end-.243+.026*k
            m.rod((s*.186,1.946+.007*k,z),(s*.556,1.969+.007*k,z),
                  .0085,'0d151d',i,5)
        # Handrail fixed to the vestibule door and low-voltage cab lighting.
        z=root+.869
        m.rod((s*1.202,1.246,z),(s*1.202,2.498,z),.019,'a7acb0@metal',i,8)
        for y in (1.246,2.498):
            m.rod((s*1.202,y,z),(s*1.371,y,z),.022,'798896',i,7)
        m.box(s*.404,3.255,root+.279,s*.591,3.389,root+1.734,'68737b',i)
        m.box(s*.429,3.244,root+.339,s*.567,3.256,root+1.674,'fff5e1','light')
        for zz in (.46,1.353):
            m.box(s*.426,3.237,root+zz,s*.578,3.25,root+zz+.018,'a5b1b9',i)
        m.box(s*1.101,.973,root+.037,s*1.369,1.178,root+1.396,'444f5b',i)
        m.box(s*.788,1.,root+desk-.421,s*1.076,1.537,root+desk+.431,'43505c',i)
        m.box(s*.783,1.536,root+desk-.436,s*1.073,1.563,root+desk+.428,'282828@leather',i)


def crew(m,s,root,serial):
    # Small fixed crew door, window, raised handle and sill.
    z=root+.484
    for w,h,r,x,y,c in [(.576,1.977,.059,1.427,2.027,'586572'),(.54,1.944,.05,1.432,2.026,WHITE),
                         (.372,.67,.075,1.437,2.472,'67737c'),(.342,.644,.063,1.441,2.472,'111b27'),
                         (.298,.60,.056,1.445,2.472,'273e50')]:
        m.face([(s*x,b,a) for a,b in rounded(z,y,w,h,r)],c,normal=(s,0,0))
    m.face(side(s,z,1.7185,.538,.167,1.437),BLUE)
    m.face(side(s,z,2.658,.294,.041,1.448),'435e70')
    m.box(s*1.421,3.044,z-.328,s*1.468,3.072,z+.331,'c0cbd3')
    m.box(s*1.435,1.722,z-.21,s*1.449,1.831,z-.11,'34424d')
    m.box(s*1.447,1.755,z-.204,s*1.457,1.786,z-.116,'c2ccd0')
    for y in (1.285,2.802):
        m.box(s*1.429,y,z+.254,s*1.449,y+.092,z+.304,'9ea9af')
    # CRH mark reads left to right on both sides.
    center=root+1.493
    def point(u,v):
        return s*1.422,1.963+.371*v,center-s*(u+.070*v-.032)
    m.label([point(x,y) for x,y in [(-.671,1),(-.671,0),(.131,0),(.131,1)]],
            'CRH','161f2a',WHITE,font='din')
    # Four tapered blue ribbons, each swept around its own centreline.
    for ctrl in [((10,1),(20,6),(9,17),(1,11)),
                 ((11,0),(22,4),(21,17),(5,24)),
                 ((13,0),(24,3),(28,19),(13,32)),
                 ((15,0),(26,3),(33,20),(23,37))]:
        prev=None
        for i in range(10):
            t=i/9
            u=1-t
            p,q,r,w=ctrl
            def bez(j):
                return u**3*p[j]+3*t*u*u*q[j]+3*u*t*t*r[j]+t**3*w[j]
            dx,dy=[(q[j]-p[j])*u*u+2*(r[j]-q[j])*t*u+(w[j]-r[j])*t*t for j in (0,1)]
            k=(.113+2.66*t)/(dx*dx+dy*dy)**.5
            edge=[(s*1.424,2.363-.012*(bez(1)+b*k*dx),
                   center-s*(.214+.014*(bez(0)-b*k*dy))) for b in (-1,1)]
            if prev: m.face([*prev,*edge[::-1]],BLUE,normal=(s,0,0))
            prev=edge
    m.label(side(s,root+1.506,1.271,.902,.154,1.422),
            serial,'26333e',WHITE,font='din')


def pilot(m,root):
    # Recessed snow wing with paired removable wear plates.
    for s in (-1,1):
        prev=None
        for x,t in [(0,7.846),(.45,7.631),(.89,7.354),(1.102,7.139),(1.243,6.772),
                    (1.307,6.356),(1.344,5.784),(1.361,5.332)]:
            z=root+t
            low=.314+max(0,5.86-t)*.785
            p=[(s*x,low,z),(s*x*.989,low+.061,z-.013),
               (s*x*.963,.625+.12*max(0,5.86-t),z-.112),(s*x,.811,z)]
            if prev:
                for j,c in enumerate(['626f79','c8d2d9','b4c0c9']):
                    m.face([prev[j],p[j],p[j+1],prev[j+1]],c,normal=(s,0,1))
                m.face([(0,low,z),p[0],prev[0],(0,prev[0][1],prev[0][2])],'515c65',normal=(0,-1,0))
            prev=p
        def wear(x,y):
            return s*x,y,root+7.85-x*.48-(y-.314)*.373
        m.face([wear(x,y) for x,y in [(.073,.36),(.42,.36),(.42,.511),(.073,.511)]],
               'a4b2bb',normal=(s,0,1))
        for i in range(4):
            m.disc(add(wear(.12+i*.084,.433),(0,0,.011)),(s*.48,.373,1),.017,'48525f',n=7)
        m.box(s*1.228,.392,root,s*1.384,.759,root+1.55,'909fa9')
        m.box(s*1.285,.746,root,s*1.41,.785,root+1.552,'616f7c')
        for i in range(4):
            m.face(side(s,root+.677,.458+.066*i,1.044,.037,1.391),'485766')
        m.box(s*.662,3.523,root,s*.882,3.659,root+1.86,'adb8c2')
        for i in range(4):
            z=root+.438*i
            m.box(s*.683,3.658,z,s*.862,3.698,z+.415,'cbd1d4')


def front(m,root,end,serial='CRH2A-2212'):
    assert abs(end-root-NOSE)<.001
    pilot(m,root)
    rubber='101924'
    # All trim and window boundaries follow the loft itself. The swept quarter
    # light and the two halves of the main pane are separated by a real post.
    paint=[
        (BLUE,[(1.68,6,7),(2.21,6,6.91),(2.48,6,6.68),(2.86,6,6.0)]),
        (rubber,[(2.205,7.24,7.76),(2.26,7.12,7.845),(2.69,7.12,7.57),(2.74,7.19,7.49)]),
        ('*27445296',[(2.242,7.24,7.72),(2.28,7.18,7.776),(2.67,7.18,7.531),(2.70,7.23,7.475)]),
        (BLUE,[(2.66,10.92,10.93),(2.87,10.31,11.03),(3.09,9.99,10.96),(3.55,9.74,10.81),
               (3.84,9.67,10.84),(4.15,9.73,11.14),(4.51,10.16,12.44),(4.95,11.26,16),
               (5.21,12.29,16),(5.48,13.69,16),(5.54,15.05,16)]),
        (rubber,[(2.60,11.16,11.28),(2.66,10.87,11.64),(2.87,10.76,12.35),
                  (3.08,10.66,12.94),(3.32,10.59,13.72),(3.49,10.57,16),(3.84,10.64,16),
                  (4.15,10.99,16),(4.51,11.99,16),(4.84,13.13,16),(5.09,14.63,16),
                  (5.14,15.53,16)]),
        ('*263f5494',[(2.69,11.21,11.40),(2.87,11.02,11.89),(3.08,10.91,12.16),
                       (3.55,10.82,12.29),(3.92,10.99,12.24),(4.2,11.45,12.21),(4.39,12.035,12.114)]),
        ('*23394a70',[(3.97,12.58,16),(4.15,12.52,16),(4.51,12.67,16),
                      (4.71,13.24,16),(4.97,14.71,16),(5.05,15.52,16)]),
        ('*2c435789',[(3.97,12.77,16),(4.055,12.68,16),(4.15,12.73,13.53),(4.46,12.79,12.81)]),
        ('394d5d',[(3.555,13.99,16),(3.62,13.07,16),(3.86,12.77,16),(3.91,12.89,16)])
    ]
    def color(i,j):
        if j<=2:return ('75828c','aab7c0','cbd5db')[j] if i<15 else ('c8d0d5','d5dfe3','e2e8eb')[j]
        if j==3 and i<13:return 'd9e2e5'
        if j==6 and i<=1:return BLUE
        if j>=9 and i==0:return ('e0e5e7','dde2e5','d6dbdf','cdd4da','bbc3cb','b2bbc3','a6b0b9')[j-9]
        if j>=12 and i==1:return 'd5dcdf'
        return 'e5eaec' if i>=19 else WHITE
    shell=_Canopy(m,root,LOFT,section,paint,color)
    _liner(m,root,desk(None)[0],5.14,shell)
    for s in (-1,1):
        crew(m,s,root,serial)
        def on(z,h,d=.01):return shell.point(z,h,s,d)
        for j,x in enumerate([.098,.294,.49]):
            _projector(m,on(3.754,16-x/.287,.047),unit((s*(.04+j*.057),.825,.67)),j==2)
        _pantograph(m,on(5.11,13.29,.063),on(4.56,12.934,.065),
                     [on(z,h,.045) for z,h in [(4.77,13.19),(4.56,12.954),
                                                (4.34,12.877),(4.03,12.841)]])
        # Seal against the raised forward window, with a slender satin edge.
        line=[(3.958,12.49),(4.155,12.422),(4.48,12.545),(4.73,13.144)]
        for (a,b),(c,d) in zip(line,line[1:]):
            m.rod(on(a,b,.016),on(c,d,.016),.010,'56636b',n=6)
        # The three characters follow the two-dimensional curvature of the hood.
        uv=m.atlas.lettering('和谐号','1e2831',WHITE,'serif')
        for z,Z1 in [(5.62,5.83),(5.83,6.04),(6.04,6.24),(6.24,6.28)]:
            for j in (13,13.5,14,14.5,15,15.5):
                pts=[on(t,h,.0036) for t,h in [(z,j),(z,j+.5),(Z1,j+.5),(Z1,j)]]
                coords=[(uv[0][0]+(uv[3][0]-uv[0][0])*(.5+s*(16-h)/6),
                         uv[0][1]+(uv[1][1]-uv[0][1])*(t-5.62)/.66)
                        for t,h in [(z,j),(z,j+.5),(Z1,j+.5),(Z1,j)]]
                m.face(pts,None,normal=(s,1,.4),uv=coords)
        # Dark gasket encircling the two retractable covers and the centre joint.
        seam=[(7.46,1.4),(7.40,4.6),(7.414,7),(7.485,9.2),
              (7.58,10.62),(7.68,12.27),(7.76,14.1),(7.8,16)]
        for (a,l),(b,h) in zip(seam,seam[1:]):
            for j in range(4):
                t=j/4
                z,u=a+(b-a)*t,l+(h-l)*t
                v,k=z+(b-a)/4,u+(h-l)/4
                m.face([on(z,u),on(v,k),on(v+.02,k),on(z+.02,u)],'46535e',normal=(s,.3,1))
    _spine(m,shell,[7.80]+Z[20:-1],16)


def _spine(m,shell,stations,h):
    from detail.loft import split_seal
    # Crossing the entire tip at constant physical width avoids the
    # vanishing crease produced by a constant angular width.
    top=[stations[0]]+[a for a in shell.cuts if a>stations[0]]
    bottom=[a for a in reversed(shell.cuts) if a>=stations[0]-.3]
    path=[shell.point(a,h,1,0.) for a in top]+[shell.point(a,0,1,0.) for a in bottom]
    split_seal(m,path,path[len(top)-1][2]+.003,'71818c',.00425,.0037)
