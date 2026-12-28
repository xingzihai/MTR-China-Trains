"""Beijing third-rail stock. Rounded Sifang visor and Changchun escape-door cab."""
from bisect import bisect_right
from math import pi, sin, cos
from coaches import side, rounded

from contextlib import contextmanager
from aperture import planes,split

ALLOY='a7acb0@metal'
GASKET='181e22@rubber'
PAD='282828@leather'

def desk(key):
    # The Changchun car has an escape hatch. Its driving station is offset.
    return {'bj1':(1.407,0.),'bj2':(1.455,-.53)}[key]


def fair(rows):
    """Refine sampled longitudinal sections with non-overshooting Hermite splines."""
    steps=[(v-y)/(u-x) for (x,y),(u,v) in zip(rows,rows[1:])]
    deriv=[steps[0]]+[2*p*q/(p+q) if p*q>0 else 0 for p,q in zip(steps,steps[1:])]+[steps[-1]]
    out=[]
    for i,((x,y),(u,v)) in enumerate(zip(rows,rows[1:])):
        out.extend(((x,y),((x+u)/2,(y+v)/2+(u-x)*(deriv[i]-deriv[i+1])/8)))
    return out+[rows[-1]]


class Port:
    """A laminated cab light. Cross-sections trace the cab's actual surface.
    The flanged seal and return close the cut edge of both body and liner.
    The same section data is used to trim every underlying paint panel.
    """
    def __init__(self,project,side,lo,hi,left,right,r,upper=None,nx=2):
        self.project=project
        self.side=side
        self.nx=nx
        self.lo,self.hi=lo,hi
        self.rows=[]
        upper=upper or (left,right)
        # Tangent quarter arcs, sloped pillar where the cheek narrows at the crown.
        def row(y,pad):
            k=(y-lo)/(hi-lo)
            self.rows.append((y,left+(upper[0]-left)*k+pad,right+(upper[1]-right)*k-pad))
        for i in range(4):
            row(lo+r*(1-cos(pi*i/6)),r*(1-sin(pi*i/6)))
        for i in range(1,4):
            row(lo+r+(hi-lo-2*r)*i/4,0)
        for i in range(3,-1,-1):
            row(hi-r*(1-cos(pi*i/6)),r*(1-sin(pi*i/6)))
        self.outline=[(l,y) for y,l,_ in self.rows]+[(r,y) for y,_,r in self.rows[::-1]]
        self.edges=planes(self.outline)
        self.a=min(left,upper[0])
        self.b=max(right,upper[1])

    def surface(self,m):
        project=self.project
        outside=(self.side,0,0) if self.side else (0,0,1)
        inside=tuple(-a for a in outside)
        def ring(y,l,r,d):
            return [project(l+(r-l)*i/self.nx,y,d) for i in range(self.nx+1)]
        # A thin outer layer, light interior tint and upper sun band.
        for h,normal,c in [(.042,outside,'213b5177' if self.side else '19384970'),
                           (.036,inside,'80a8bd25')]:
            last=None
            for j,(y,l,r) in enumerate(self.rows):
                new=ring(y,l,r,h)
                if last:
                    for i in range(self.nx):
                        tint='1833449f' if h>.04 and j>=len(self.rows)-3 else c
                        m.face([last[i],last[i+1],new[i+1],new[i]],tint,'glass',normal)
                last=new
        # Keep intermediate points along the top/bottom of a deeply curved pane.
        rim=[]
        for y,l,r in self.rows: rim.append((l,y))
        y,l,r=self.rows[-1]
        rim.extend((l+(r-l)*i/self.nx,y) for i in range(1,self.nx))
        for y,l,r in self.rows[::-1]:rim.append((r,y))
        y,l,r=self.rows[0]
        rim.extend((r+(l-r)*i/self.nx,y) for i in range(1,self.nx))
        mid=(self.lo+self.hi)*.5
        cx=(self.a+self.b)*.5
        def contour(h,w):
            return [project(x+(x-cx)*w*2/(self.b-self.a),y+(y-mid)*w*2/(self.hi-self.lo),h) for x,y in rim]
        # Recessed flange, compressible lip, light-catching indented edge and deep reveal.
        old=contour(.038,.026)
        for h,w,color,g,n in [(.051,.019,'2b3843','body',outside),(.053,0,'101a24','body',outside),
                              (-.117,0,'273847','interior',None),(-.121,.025,'364655','interior',inside)]:
            new=contour(h,w)
            for i,b in enumerate(old):
                toward=n
                if not n:
                    x,y=rim[i]
                    X,Y=rim[i-1]
                    toward=(0,mid-(y+Y)*.5,cx-(x+X)*.5) if self.side else (cx-(x+X)*.5,mid-(y+Y)*.5,0)
                m.face([old[i-1],b,new[i],new[i-1]],color,g,toward)
            old=new


@contextmanager
def openings(m,root,ports):
    """Clip the outer plating, window surrounds and inward facing shell in one pass."""
    emit=m.face
    def trimmed(points,c,g='body',normal=None,uv=None):
        p=list(points)
        if g not in ('body','interior') or uv is not None or max(a[1] for a in p)<1.78 or min(a[1] for a in p)>3.04:
            return emit(p,c,g,normal,uv)
        xs,ys,zs=zip(*p)
        if min(xs)>1.235 or max(xs)<-1.235:
            side=1 if min(xs)>0 else -1
            flat=[(z-root,y,x) for x,y,z in p]
            rev=lambda x,y,z:(z,y,x+root)
        else:
            side=0
            flat=p
            rev=lambda x,y,z:(x,y,z)
        x0,x1=min(t[0] for t in flat),max(t[0] for t in flat)
        y0,y1=min(ys),max(ys)
        candidates=[port for port in ports if port.side==side and port.a<x1 and port.b>x0
                    and port.lo<y1 and port.hi>y0]
        if not candidates:return emit(p,c,g,normal,uv)
        # Split triangles at the reveal, rejecting pieces outside the footprint of
        # subsequent cuts so nested panels do not get unnecessary triangle fans.
        def planar():
            a,b,c=flat[:3]
            n=((b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),
               (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),
               (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
            return all(abs(sum(u*(v-w) for u,v,w in zip(n,t,a)))<1e-9 for t in flat[3:])
        source=[flat] if planar() else [[flat[0],flat[j],flat[j+1]] for j in range(1,len(flat)-1)]
        for base in source:
            polys=[base]
            for port in candidates:
                nxt=[]
                for poly in polys:
                    if any(all(a*v[0]+b*v[1]+d<-1e-8 for v in poly) for a,b,d in port.edges):
                        nxt.append(poly)
                    else:
                        left,_=split(poly,port.edges)
                        nxt.extend(piece for piece in left if len(piece)>2)
                polys=nxt
            for poly in polys:
                emit([rev(*v) for v in poly],c,g,normal)
    m.face=trimmed
    try:yield
    finally:m.face=emit
    for port in ports:port.surface(m)


def side_ports(root,shapes):
    def project(s):
        return lambda x,y,h:(s*(1.42+h*.58 if h>0 else 1.42+h),y,root+x)
    return [Port(project(s),s,*args,nx=1) for s in (-1,1) for args in shapes]


def lining(m,key,root,at):
    """Moulded side and inner cab skins. Narrow crown and lower kick panels
    bridge the glazing edges to the driver partition and the instrument shelf.
    """
    i='interior'
    classic=key in ('bj1','bj2')
    shade='26333e' if key in ('bj1','bj19') else '384451'
    span=1.32 if classic else 1.11
    for s in (-1,1):
        def section(y):
            corner=at(s*1.42,y,-.081) if classic else at(s*span,y,-(.563 if key=='bj19' else .382))
            run=[at(s*span*k,y,-.083) for k in (0,.276,.535,.73,.897,1)]
            run.append((1.338*s,y,corner[2]))
            run.append((1.338*s,y,root))
            return run
        prev=section(.99)
        for h in [1.309,1.779,2.314,2.735,2.945,3.157]:
            ring=section(h)
            for j in range(1,len(prev)):
                c=shade if h>1.779 or j<6 else '81909a'
                m.face([prev[j-1],prev[j],ring[j],ring[j-1]],c,i,(-s,0,-1))
            prev=ring
        m.face([(0,3.157,root)]+prev,'b1bbc0',i,(0,-1,0))
        start=section(1.002)
        m.face([(0,1.002,root)]+start,'353c45',i,(0,1,0))
        # Recessed vent and individually mounted adjustable sun-shade rollers.
        z=at(s*.991,3.07,-.178)[2]
        m.rod((s*.126,3.026,z),(s*.974,3.026,z),.034,'333e48',i,8)
        m.box(s*.191,2.982,z-.015,s*.923,3.023,z,'24303b',i)
        for x in (.156,.954):
            m.box(s*(x-.022),2.978,z-.037,s*(x+.022),3.157,z+.041,'65737f',i)
        a=root+.381
        m.box(s*.902,3.119,a,s*1.136,3.153,a+.552,'89959e',i)
        for j in range(7):
            m.box(s*.927,3.115,a+.047+.072*j,s*1.111,3.12,a+.081+.072*j,'303e47',i)
        # Interior hand pocket below the side light and a metal door handle.
        m.box(s*1.297,1.683,root+.218,s*1.341,1.805,root+1.087,shade,i)
        m.box(s*1.262,1.729,root+.207,s*1.316,1.75,root+1.106,PAD,i)
        # The low heater return lies under the cab-side armrest. It stays
        # recessed so the forward and lateral sight lines remain clear.
        m.box(s*1.312,1.125,root+.811,s*1.339,1.464,root+1.218,'5f6c78',i)
        m.box(s*1.302,1.149,root+.832,s*1.317,1.436,root+1.192,GASKET,i)
        for j in range(5):
            h=1.173+j*.054
            m.face([(s*1.299,y,root+t) for y,t in ((h,.84),(h,1.182),(h+.023,1.182),(h+.023,.84))],
                   '808d98',i,(-s,0,0))
        m.rod((s*1.222,1.334,root+.552),(s*1.222,1.604,root+.552),.016,ALLOY,i,6)
        for y in (1.334,1.604):
            m.rod((s*1.221,y,root+.552),(s*1.341,y,root+.552),.021,'586775',i,6)
        # Retain the escape hatch's distinctive lighter inner stiles on split screens.
        if key!='bj1':
            x=.368 if key!='bj14' else .377
            for y,Y in [(1.26,1.867),(1.867,2.29),(2.29,2.839),(2.839,2.98)]:
                m.face([at(s*(x+u),v,-.113) for u,v in [(-.023,y),(.023,y),(.023,Y),(-.023,Y)]],
                       '8f9ca6',i,(0,0,-1))
            if s>0:
                z=at(.31,1.716,-.165)[2]
                m.box(.191,1.567,z,.31,1.803,z+.1,'1d2a38',i)
                m.box(.208,1.606,z-.014,.294,1.766,z,'89392e',i)
                for h in (1.637,1.742):
                    m.box(.239,h-.012,z-.05,.264,h+.012,z-.011,'dc6a47',i)
                m.rod((.251,1.628,z-.045),(.251,1.748,z-.045),.014,'f5af58',i,6)
                m.label([at(x,y,-.133) for x,y in [(.155,1.74),(.155,1.669),(-.155,1.669),(-.155,1.74)]],
                        '应急疏散门','ebe9dc','912e22',g=i)
        else:
            m.face([at(s*x,y,-.126) for x,y in [(.522,1.784),(.546,1.784),(.546,2.879),(.522,2.879)]],
                   '26323c',i,(0,0,-1))


def projector(m,at,x,y,r,h,tail):
    """Satin trim, recessed reflector, dark seal and a convex lamp cover."""
    steps=16 if r<.07 else 20
    def ring(scale,depth):
        return [at(x+r*scale*cos(j*2*pi/steps),y+r*scale*sin(j*2*pi/steps),depth)
                for j in range(steps)]
    old=ring(1,h)
    for k,d,c in [(.975,h+.01,'8c9ca6'),(.86,h+.013,'dee5e6'),(.754,h+.009,'1f292f'),
                  (.643,h+.013,'7a2833' if tail else 'a6b8c1')]:
        new=ring(k,d)
        for j in range(steps):
            m.face([old[j-1],old[j],new[j],new[j-1]],c,normal=(0,0,1))
        old=new
    m.face(old,'6b2434' if tail else '728b9b',normal=(0,0,1))
    group='taillight' if tail else 'headlight'
    m.face(ring(.569,h+.015),'ff3341' if tail else 'fffae9',group,normal=(0,0,1))
    cap=ring(.44,h+.023)
    outer=ring(.756,h+.016)
    for j in range(steps):
        m.face([outer[j-1],outer[j],cap[j],cap[j-1]],'92a7b742','glass',(0,0,1))
    m.face(cap,'dfedf328','glass',(0,0,1))


SIL,EDGE,STEEL='cbd0d1','a7aeb3','727f89'
COAL,INK,PANE='26323c','111a22','28404e'
RED,BLUE='bf2632','1b5293'
SCARLET,IVORY='d22234','eef2ed'

MODELS={
 'bj1':dict(city='北京',line='1',model='SFM04',train='B',doors=4,
        head=19.74,mid=19.52,nose=2.77,number='01048',consist='HMMMMT',
        bands=[(1.026,EDGE),(1.34,SIL),(1.65,RED),(3.09,SIL)],door='bands',
        accent=RED,seat='cc633b',dest='苹果园',start='环球度假区',
        via=['土桥','四惠','建国门','天安门东','复兴门','公主坟'],
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-143-T.html',
                 'https://2427junction.com/chinabeijing01.html',
                 'https://www.bjsubway.com/station/xltcx/line1/2013-08-19/3.html?sk=1'],
        note='1号线八通线，银色车身、红色腰带和弧形大风挡。'),
 'bj2':dict(city='北京',line='2',model='DKZ16',train='B',doors=4,
        head=19.92,mid=19.52,nose=2.48,number='02012',consist='HMMMMT',
        bands=[(1.025,EDGE),(1.328,SIL),(1.634,BLUE),(3.09,SIL)],door='bands',
        accent=BLUE,seat='336eab',dest='环行',start='西直门',
        via=['积水潭','雍和宫','东直门','建国门','北京站','复兴门'],
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-124-T.html',
                 'https://2427junction.com/chinabeijing02.html',
                 'https://zh.wikipedia.org/wiki/北京地铁DKZ16型电动车组'],
        note='2号线环线，前脸中部有纵向应急疏散门，俗称“创可贴”。')
}

# Longitudinal offsets and lateral curvature of the two windscreens.  The
# driving ends share a loading gauge but differ in bow and vertical rake.
GAUGE=[(.89,1.42),(3.09,1.42),(3.175,1.417),(3.322,1.38),
       (3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0.)]
RIM=[0,.144,.29,.424,.56,.675,.776,.855,.914,.961,.988,1.]
BOW=[
    [0.,.005,.022,.047,.086,.137,.196,.26,.336,.429,.542,.694],
    [0.,.001,.004,.008,.015,.023,.036,.057,.092,.135,.196,.291]]
RACK=[
    [(.91,.317),(1.026,.24),(1.34,.179),(1.65,.151),(1.846,.151),
     (2.178,.165),(2.725,.234),(3.09,.321),(3.175,.356),(3.322,.441),
     (3.454,.568),(3.54,.689),(3.582,.78),(3.608,.864),(3.616,.898)],
    [(.91,.255),(1.025,.219),(1.328,.184),(1.634,.173),(1.79,.171),
     (2.24,.185),(2.87,.231),(3.09,.257),(3.175,.265),(3.322,.309),
     (3.454,.386),(3.54,.492),(3.582,.589),(3.608,.675),(3.616,.739)]]

CROWN=fair(GAUGE)

def interp(tab,t):
    j=max(1,min(len(tab)-1,bisect_right([q[0] for q in tab],t)))
    (a,x),(b,y)=tab[j-1:j+1]
    return x+(y-x)*(t-a)/(b-a)


class Shell:
    def __init__(self,m,key,root,end):
        self.m,self.spec,self.root,self.end=m,MODELS[key],root,end
        self.loop=key=='bj2'
        self.rack=[q for j,q in enumerate(fair(RACK[self.loop])) if q[0]>=1.65 or j%2==0]
        self.bow=fair(list(zip(RIM,BOW[self.loop])))
        self.rim=[x for j,(x,_) in enumerate(self.bow) if x>=.903 or j%2==0]

    def point(self,x,y,h=0):
        k=interp(self.bow,abs(x)/1.42)
        return (x,y,self.end-interp(self.rack,y)-k+h)

    def outer(self):
        m=self.m
        bands=self.spec['bands']
        # Cap the curved nose with a shallow crown. Sides stay on gauge until
        # they reach the last station of the front bow.
        for (y,l),(Y,u) in zip(self.rack,self.rack[1:]):
            W=interp(CROWN,Y)
            w=interp(CROWN,y)
            col=next((c for top,c in bands if top>=Y),SIL if Y<3.4 else 'b2bbbf')
            for d in (-1,1):
                for a,b in zip(self.rim,self.rim[1:]):
                    m.face([self.point(d*w*a,y),self.point(d*w*b,y),
                            self.point(d*W*b,Y),self.point(d*W*a,Y)],col,normal=(0,0,1))
                m.face([(d*w,y,self.root),self.point(d*w,y),self.point(d*W,Y),
                        (d*W,Y,self.root)],col,normal=(d,1,0))
        contour=[self.point(t*1.42,.91) for t in [-v for v in self.rim[::-1]]+self.rim[1:]]
        m.face([(-1.42,.91,self.root)]+contour+[(1.42,.91,self.root)],'384148',normal=(0,-1,0))

    def panel(self,rows,color,h=.008,side=1):
        # Clip the paint to each facet. Densely spaced panels that simply
        # interpolate from edge to edge can intersect the bow at the corners.
        def clip(poly,limit,d):
            out=[]
            a=poly[-1]
            for b in poly:
                if (b[0]-limit)*(a[0]-limit)<0:
                    k=(limit-a[0])/(b[0]-a[0])
                    out.append((limit,a[1]+k*(b[1]-a[1])))
                if (b[0]-limit)*d>=0: out.append(b)
                a=b
            return out
        xs=[1.42*t for t in [-v for v in self.rim[::-1]]+self.rim[1:]]
        for low,high in zip(rows,rows[1:]):
            cuts=[y for y,_ in self.rack if low[0]<y<high[0]]
            prev=low
            for Y in cuts+[high[0]]:
                dt=(Y-low[0])/(high[0]-low[0])
                nxt=tuple(p+(q-p)*dt for p,q in zip(low,high))
                a,b,c=prev
                A,B,C=nxt
                quad=[(b,a),(c,a),(C,A),(B,A)]
                for l,r in zip(xs,xs[1:]):
                    if l>=max(c,C) or r<=min(b,B): continue
                    poly=clip(clip(quad,l,1),r,-1)
                    if len(poly)>=3:
                        self.m.face([self.point(side*x,y,h) for x,y in poly],color,'body',(0,0,1))
                prev=nxt

    def writing(self,x,y,w,h,t,ink,ground,depth,style='bold',g='body'):
        uv=self.m.atlas.lettering(t,ink,ground,style)
        # Follow the curvature of the front rather than using a single plane.
        n=4
        for i in range(n):
            pos=[]; coords=[]
            for q,d in [(i,0),(i,1),(i+1,1),(i+1,0)]:
                pos.append(self.point(x+w*(q/n-.5),y+h*(.5-d),depth))
                coords.append((uv[0][0]+(uv[3][0]-uv[0][0])*q/n,uv[d][1]))
            self.m.face(pos,None,g,uv=coords)

    def light(self,d,x,y,r,tail):
        projector(self.m,self.point,x*d,y,r,.037,tail)

    def blade(self,x,y,X,Y,depth,c,r):
        self.m.rod(self.point(x,y,depth),self.point(X,Y,depth),r,c,n=5)

    def wipers(self,d):
        if self.loop:
            low,top=d*.535,d*1.102
            y,Y=1.966,2.737
            x=d*.911
        else:
            low,top=d*.083,d*.941
            y,Y=1.85,2.612
            x=d*.728
        a,b=(low+top)*.5,(y+Y)*.5
        self.blade(x,y-.056,a,b,.073,'101820',.021)
        self.blade(x-d*.044,y-.056,a-d*.021,b,.073,'22313a',.012)
        for i in range(4):
            self.blade(low+(top-low)*i/4,y+(Y-y)*i/4,
                       low+(top-low)*(i+1)/4,y+(Y-y)*(i+1)/4,.058,'0b151d',.016)
        self.m.rod(self.point(x,y-.056,.036),self.point(x,y-.056,.089),.038,INK,n=10)
        self.m.disc(self.point(x,y-.056,.091),(0,0,1),.019,ALLOY,n=8)
        self.m.disc(self.point(a,b,.086),(0,0,1),.012,'6e7882',n=8)
        self.blade(a,b,low+(top-low)*.64,y+(Y-y)*.64,.079,'65737c',.006)

    def sfm(self):
        # Wraparound laminated screen and high centre-mounted destination LED.
        for d in (-1,1):
            self.panel([(1.665,0,.884),(1.709,0,1.10192),(1.846,0,1.265),
                        (2.178,0,1.353),(2.725,0,1.354),(3.09,0,1.324),
                        (3.175,0,1.298),(3.322,0,1.186),(3.393,0,.992),
                        (3.435,0,.719)],INK,.012,d)
            self.panel([(1.769,0,.902),(1.846,0,1.12),(2.178,0,1.27),
                        (2.725,0,1.266),(3.042,0,1.208),(3.09,0,1.152),
                        (3.175,0,1.065),(3.235,0,.83)],'233844',.02,d)
            self.panel([(2.664,0,1.243),(2.725,0,1.237),(3.026,0,1.185),
                        (3.09,0,1.122),(3.154,0,1.059)],'2b4150',.026,d)
            self.panel([(1.787,0,.92),(1.846,0,1.091),(1.929,0,1.112)],'182a35',.035,d)
            self.panel([(2.87,.906,.993),(3.036,.728,.802)],'354e5e',.033,d)
            self.panel([(1.292,.985,1.095),(1.322,.871,1.184),(1.423,.841,1.21),
                        (1.581,.862,1.197),(1.65,.93,1.176),(1.69,1.041,1.125)],
                        '162027',.021,d)
            # Flush emergency hatch cut through the centre of the round mask.
            self.panel([(1.018,.471,.486),(1.104,.533,.548),(1.65,.533,.548),
                        (1.81,.528,.543)],'545b61',.015,d)
            self.panel([(1.733,.527,.549),(2.74,.527,.549),
                        (2.867,.483,.504)],'121b22',.041,d)
            self.light(d,.987,1.48,.122,False)
            self.light(d,1.144,1.564,.059,True)
        self.panel([(2.868,-.564,.564),(2.924,-.617,.617),
                    (3.09,-.617,.617),(3.158,-.535,.535)],'111a20',.038)
        self.writing(0,3.029,.559,.178,self.spec['dest'],'ff943c','111a20',.064,g='light')
        self.writing(.884,2.899,.231,.117,'048','ff6239','111a20',.065,'din','light')
        self.writing(-.882,2.899,.255,.117,'1号线','fbab5c','111a20',.065,g='light')
        self.writing(-.296,1.495,.389,.179,'北京','fffbef',RED,.008,'serif')
        self.writing(.283,1.491,.438,.149,self.spec['number'],'fbf5e5',RED,.008,'din')
        self.panel([(1.011,-.48,.48),(1.025,-.483,.483)],'545b61',.014)
        self.panel([(1.052,-.414,.414),(1.108,-.452,.452),
                    (1.207,-.452,.452),(1.245,-.415,.415)],EDGE,.015)
        self.panel([(1.067,-.404,.404),(1.119,-.437,.437),
                    (1.196,-.437,.437),(1.233,-.404,.404)],SIL,.021)

    def dkz(self):
        self.panel([(2.88,-.48,.48),(3.09,-.48,.48),(3.322,-.48,.48),
                    (3.385,-.42,.42)],INK,.008)
        for d in (-1,1):
            # The visor has separate, nearly upright windscreens. Narrow
            # pillars either side of the centre evacuation hatch are silver.
            self.panel([(1.74,.375,1.267),(1.79,.375,1.335),(2.24,.375,1.364),
                        (2.87,.375,1.347),(3.09,.375,1.307),(3.175,.375,1.277),
                        (3.322,.375,1.144),(3.385,.375,.937)],INK,.013,d)
            self.panel([(1.877,.465,1.148),(1.924,.405,1.213),
                        (2.24,.405,1.249),(2.87,.405,1.218),
                        (3.011,.464,1.162)],PANE,.025,d)
            self.panel([(1.893,.538,1.131),(1.931,.488,1.196),
                        (2.034,.488,1.208)],'192b36',.032,d)
            self.panel([(1.184,.737,1.079),(1.222,.665,1.173),(1.328,.635,1.225),
                        (1.53,.638,1.225),(1.604,.696,1.171),(1.625,.784,1.076)],
                        '13315b',.016,d)
            self.panel([(1.248,.766,1.071),(1.308,.705,1.153),
                        (1.498,.705,1.153),(1.552,.767,1.1)],INK,.026,d)
            self.light(d,.846,1.401,.123,False)
            self.light(d,1.063,1.414,.084,True)
            self.blade(.54*d,1.779,1.16*d,1.779,.039,STEEL,.018)
            self.blade(.54*d,1.784,1.16*d,1.784,.042,'c0c8ca',.009)
        # Raised and edged emergency door, with an inset opening panel.
        def hatch(offset,c,h):
            self.panel([(1.011+offset,-.243,.243),(1.057+offset,-.338,.338),
                        (1.141+offset,-.387+offset,.387-offset),(1.634,-.387+offset,.387-offset),
                        (2.24,-.387+offset,.387-offset),(2.87,-.387+offset,.387-offset),
                        (3.09,-.387+offset,.387-offset),(3.175,-.364+offset,.364-offset),
                        (3.322,-.297+offset,.297-offset),(3.382-offset,-.195,.195)],c,h)
        hatch(0,'0e1418',.022)
        hatch(.019,'e4e8e5',.036)
        self.panel([(1.845,-.206,.206),(1.928,-.278,.278),(2.24,-.278,.278),
                    (2.803,-.278,.278),(2.867,-.202,.202)],'18202a',.047)
        self.panel([(1.903,-.195,.195),(1.95,-.237,.237),
                    (2.24,-.237,.237),(2.78,-.237,.237),(2.824,-.185,.185)],
                   '324958',.058)
        self.writing(0,1.58,.434,.209,'北京',SCARLET,'e4e8e5',.043,'serif')
        self.writing(0,1.306,.412,.14,self.spec['number'],'252d35','e4e8e5',.043,'din')
        self.writing(-.816,3.148,.454,.183,'环 行','ffa83d','101922',.042,g='light')
        self.writing(.861,3.155,.367,.159,'2号线','ff8b31','101922',.042,g='light')
        self.writing(0,3.022,.421,.135,'LOOP','fcc157','152331',.062,'din','light')
        for y in (1.2,2.325,2.872):
            self.m.box(-.397,y,self.point(-.385,y)[2]+.04,-.308,y+.067,
                       self.point(-.385,y)[2]+.077,STEEL)

    def cabside(self,s):
        m=self.m
        z=self.root
        if self.loop:
            self.m.box(s*1.402,1.034,z+.116,s*1.426,3.041,z+.941,STEEL)
        else:
            self.m.box(s*1.402,1.034,z+.125,s*1.426,3.041,z+.95,STEEL)
        def trim(a,b,y,Y,c,x):
            m.face(side(s,z+(a+b)*.5,(y+Y)*.5,b-a,Y-y,x),c)
        def pane(a,b,y,Y,c,x,r):
            m.face([(s*x,v,z+u) for u,v in rounded((a+b)*.5,(y+Y)*.5,b-a,Y-y,r)],
                   c,normal=(s,0,0))
        y=1.053
        for h,c in self.spec['bands']:
            if h>y:
                trim(.144,.921,y,min(3.023,h),c,1.429)
                y=h
        pane(.207,.858,1.864,2.858,INK,1.434,.073)
        pane(.245,.821,1.906,2.811,PANE,1.44,.063)
        for a in (.112,.951):
            m.rod((s*1.449,1.153,z+a),(s*1.449,1.792,z+a),.018,'c0c7c8',n=6)
            for h in (1.153,1.792):
                m.rod((s*1.419,h,z+a),(s*1.449,h,z+a),.024,'7e878d',n=6)
        m.box(s*1.433,1.705,z+.191,s*1.459,1.747,z+.335,'454c51')
        t=1.775 if self.loop else 1.582
        pane(1.02,t,1.905,2.89,INK,1.426,.058)
        pane(1.06,t-.056,1.948,2.837,PANE,1.431,.044)
        trim(1.022,t,2.911,2.956,'353f49',1.433)
        m.label(side(s,z+1.281,1.191,.436,.085,1.429),
                self.spec['number'],'252d35',SIL,font='din')
        m.box(s*1.414,1.013,z+.128,s*1.469,1.041,z+.956,EDGE)
        for y in (.634,.812):
            m.box(s*1.233,y,z+.173,s*1.452,y+.045,z+.918,STEEL)
            m.box(s*1.45,y+.014,z+.174,s*1.46,y+.04,z+.916,'d7d9d9')

    def cab_roof(self):
        m=self.m
        a=self.root+.162
        if self.loop:
            # Independent driver-cab HVAC pod on the loop train.
            m.box(-.579,3.592,a,.579,3.694,a+1.065,'84939d')
            m.box(-.562,3.694,a+.015,.562,3.725,a+1.05,'c7cfd4')
            m.rod((0,3.722,a+.537),(0,3.744,a+.537),.389,'424e58',n=16)
            for j in range(-5,6):
                v=.065*j
                w=(.377**2-v**2)**.5
                m.box(-w,3.744,a+.524+v,w,3.754,a+.551+v,EDGE)
            for d in (-1,1):
                m.box(d*.449,3.723,a+.113,d*.5,3.734,a+.925,STEEL)
                for i in range(4):
                    m.box(d*.578,3.63,a+.08+.215*i,d*.585,3.679,a+.225+.215*i,COAL)
        else:
            # Antenna base, fairing and the two short cab roof rain channels.
            m.box(-.29,3.607,a+.137,.29,3.652,a+.868,EDGE)
            m.box(-.191,3.651,a+.233,.191,3.709,a+.419,'f1f2e9')
            m.box(-.108,3.651,a+.556,.108,3.686,a+.758,'7a8189')
            for d in (-1,1):
                m.box(d*.896,3.554,self.root,d*.939,3.604,a+1.208,EDGE)

    def chassis(self):
        m=self.m
        e=self.end
        m.box(-1.234,.746,e-1.922,1.234,.911,e-.811,COAL)
        # Snow/pilot beam follows the lower bow. Keep a cutout for the coupler.
        for s in (-1,1):
            row=[self.point(s*1.42*u,.91) for u in self.rim]
            for a,b in zip(row,row[1:]):
                inner=[(x*.97,.717,z-.062) for x,_,z in (a,b)]
                m.face([a,b,*inner[::-1]],'566371',normal=(s,0,1))
                m.face([*inner,(0,.717,e-1.12)],'2d3943',normal=(0,-1,0))
            m.box(.42*s,.465,e-.92,.744*s,.795,e-.544,COAL)
        for s in (-1,1):
            m.box(s*1.235,.791,self.root,s*1.361,.908,e-.769,'454b52')
            m.box(s*.45,.453,e-1.382,s*1.186,.79,e-.654,'343e49')
            for j in range(4):
                m.box(s*.498,.484+.07*j,e-.676,s*1.154,.512+.07*j,e-.637,'59636f')
            m.box(s*.575,.334,e-.852,s*1.064,.477,e-.56,'262f38')
            m.box(s*.587,.323,e-.847,s*1.079,.358,e-.525,'687581')
            for x in (.516,.866,1.129):
                m.disc((x*s,.791,e-.628),(0,0,1),.024,EDGE,n=6)
            m.rod((.663*s,.768,e-.576),(.315*s,.517,e-.345),.061,INK,n=6)
            m.box(s*.227,.504,e-.267,s*.32,.683,e-.198,EDGE)
        m.box(-.423,.395,e-1.043,.423,.768,e-.461,INK)
        m.box(-.16,.509,e-.522,.167,.789,e-.146,STEEL)
        m.box(-.271,.47,e-.225,.27,.74,e-.122,'4f5a63')
        m.box(-.232,.493,e-.124,.236,.719,e-.083,COAL)
        m.rod((.119,.619,e-.116),(.119,.619,e-.027),.084,'77838d')
        m.disc((-.111,.614,e-.074),(0,0,1),.069,'070f17')
        m.box(-.214,.745,e-.421,.214,.827,e-.122,'f6be34')
        m.box(-.166,.756,e-.123,.166,.818,e-.119,'2e3641')


def front(m,key,root,end):
    cab=Shell(m,key,root,end)
    pt=cab.point
    if cab.loop:
        ports=[Port(pt,0,1.94,2.94,.407,1.212,.045,(.407,1.167),6),
               Port(pt,0,1.94,2.94,-1.212,-.407,.045,(-1.167,-.407),6),
               Port(pt,0,1.939,2.794,-.218,.218,.051,nx=4)]
    else:
        ports=[Port(pt,0,1.939,2.824,-1.168,1.168,.127,(-1.242,1.242),20)]
    t=1.775 if cab.loop else 1.582
    ports+=side_ports(root,[(1.925,2.791,.26,.803,.056),(1.969,2.816,1.075,t-.077,.047)])
    with openings(m,root,ports):
        cab.outer()
        if cab.loop: cab.dkz()
        else: cab.sfm()
        for s in (-1,1):
            cab.cabside(s)
        lining(m,key,root,pt)
    for s in (-1,1):
        cab.wipers(s)
        for a,b,y,Y in [(.259,.812,2.65,2.671),(1.115,t-.116,2.705,2.736)]:
            m.box(s*1.329,y,root+a,s*1.451,Y,root+b,STEEL)
        if not cab.loop:
            # Outer stile of the glazed evacuation leaf.
            cab.panel([(1.933,.527,.549),(2.74,.527,.549),(2.867,.483,.504)],
                      '121b22',.055,s)
    cab.cab_roof()
    cab.chassis()
