"""Northwest metros. Each cab is lofted by level into a swept crown and rounded cheeks."""
from math import cos,sin,pi
from coaches import rounded

SILVER='bec5c9'
CHALK='f2f3f2'
INK='141c27'
RIM='0d1119'
STEEL='858f99'
TYRE='343d46'
RED='c51e37'
INDIGO='294ca7'
SKY='2174ba'
SAFFRON='f06b2b'
WHITE='e9eff3'

MODELS={
    'xa2':dict(city='西安',line='2',model='DKZ27',train='B',doors=4,head=19.52,mid=19.0,nose=2.42,
               bands=[(1.495,SILVER),(1.72,RED),(3.09,SILVER)],door='bands',
               accent=RED,seat='669abd',number='0201',dest='常宁宫',start='草滩',
               via=['西安北站','行政中心','北大街','钟楼','小寨','韦曲南'],consist='HPMMPT',
               note='长客不锈钢车，白色圆角车头配城墙标识与下沉红带。',
               sources=['https://www.crrcgc.cc/ckgf/2016-04/28/article_53EABFF5C0B540F38611D523D31F08C6.html',
                        'https://www.china-emu.cn/UrbanRails/Line/610102/']),
    'lz1':dict(city='兰州',line='1',model='DKZ92',train='A',doors=5,head=24.4,mid=22.8,nose=2.70,
               bands=[(1.489,CHALK),(1.69,INDIGO),(3.09,CHALK)],door='bands',
               accent=INDIGO,seat='5386b3',number='A001',dest='东岗',start='陈官营',
               via=['兰州西站北广场','西站什字','西关','东方红广场','兰州大学','五里铺'],consist='HPMMPT',
               note='跨黄河线路的蓝白车身，前窗中置疏散门，两侧灯罩下嵌红色弧线。',
               sources=['https://www.china-emu.cn/UrbanRails/Line/620101/',
                        'https://www.lzgdjt.com/lzgd/detail.jsp?contentId=45002',
                        'https://www.trainnets.com/archives/47380']),
    'wl1':dict(city='乌鲁木齐',line='1',model='丝绸之路号',train='A',doors=5,head=24.4,mid=22.8,nose=2.86,
               bands=[(1.425,CHALK),(1.622,'244c91'),(3.09,CHALK)],door='bands',
               accent='1666a7',seat='447bc2',number='0101',dest='三屯碑',start='国际机场',
               via=['大地窝堡','八楼','南湖广场','南门','新疆大学'],consist='HPMMPT',
               note='株机高寒车型，整幅风挡与橙色 U 形饰带呼应乌鲁木齐的首字母。',
               sources=['https://www.china-emu.cn/UrbanRails/Line/650101/',
                        'https://www.trainnets.com/archives/26890'])
}

# y, half beam of the front, depth at the centre from the coupling plane.
LINES={
    'xa2':[(.908,1.239,.397),(1.014,1.245,.365),(1.73,1.228,.389),
           (2.35,1.193,.465),(2.91,1.139,.552),(3.09,1.126,.591),
           (3.175,1.108,.613),(3.322,1.045,.666),(3.454,.962,.762),
           (3.54,.802,.881),(3.582,.653,1.006),(3.608,.384,1.141),(3.616,0,1.271)],
    'lz1':[(.912,1.242,.447),(1.035,1.257,.414),(1.718,1.231,.442),
           (2.318,1.19,.528),(2.94,1.164,.625),(3.09,1.147,.665),
           (3.175,1.12,.698),(3.322,1.053,.756),(3.454,.948,.866),
           (3.54,.801,.991),(3.582,.672,1.111),(3.608,.403,1.234),(3.616,0,1.342)],
    'wl1':[(.909,1.283,.472),(1.016,1.305,.424),(1.667,1.294,.471),
           (1.89,1.274,.513),(2.302,1.235,.639),(2.936,1.171,.849),(3.09,1.138,.898),
           (3.175,1.114,.933),(3.322,1.056,.996),(3.454,.915,1.101),
           (3.54,.818,1.199),(3.582,.661,1.31),(3.608,.407,1.412),(3.616,0,1.524)]}
CROWN=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),
       (3.582,.87),(3.608,.51),(3.616,0.)]

def lerp(data,y):
    if y<=data[0][0]: return data[0][1:]
    for a,b in zip(data,data[1:]):
        if y<=b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return tuple(i+t*(j-i) for i,j in zip(a[1:],b[1:]))
    return data[-1][1:]


# Shared with the two regional cars in grassland.py. These throats are cut
# before triangulation of the shell and each appliqué, in either XY or ZY.
from aperture import split, planes
from math import atan2

def profile(data, y):
    """Cubic Hermite interpolant with monotone tangents, including the roof roll."""
    if y<=data[0][0]:return data[0][1]
    for i,((a,x),(b,z)) in enumerate(zip(data,data[1:])):
        if y<=b:
            def slope(j):
                q,v=data[j]
                r,h=data[j+1]
                return (h-v)/(r-q)
            def harmonic(u,v):
                return 2*u*v/(u+v) if u*v>0 else 0.
            m=slope(i)
            left=harmonic(m,slope(i-1)) if i else m
            right=harmonic(m,slope(i+1)) if i+2<len(data) else m
            t=(y-a)/(b-a)
            return x+(z-x)*t*t*(3-2*t)+(b-a)*t*(1-t)*((1-t)*left-t*right)
    return data[-1][1]

def cab_pane(lo,hi,l,r,L,R,radius=.062):
    """Rounded trapezoid with independent upper and lower window widths."""
    out=[]
    for j in range(4):
        a=j*pi/6
        y=lo+radius*(1-cos(a))
        t=(y-lo)/(hi-lo)
        q=radius*(1-sin(a))
        out.append((y,l+(L-l)*t+q,r+(R-r)*t-q))
    for j in range(3,-1,-1):
        a=j*pi/6
        y=hi-radius*(1-cos(a))
        t=(y-lo)/(hi-lo)
        q=radius*(1-sin(a))
        out.append((y,l+(L-l)*t+q,r+(R-r)*t-q))
    return out

def paired(rows):
    return [rows,[(h,-b,-a) for h,a,b in rows]]

class CabSkin:
    """Glazing, inner reveals and shadowed return surfaces of the driver's cab."""
    def __init__(self,m,root,p,windows,sides):
        self.m=m
        self.root=root
        self.p=p
        self.windows=windows
        self.sides=sides
        self.cuts=[]
        self.lined=False
        # Collect sections from the actual swept skin for the ceiling and
        # footwell. A rectangular headlining would protrude through the cheeks.
        self.sections={.988:set(),3.114:set()}
        for side,panes in enumerate((windows,sides)):
            for rows in panes:
                poly=[(l,h) for h,l,r in rows]+[(r,h) for h,l,r in rows[::-1]]
                self.cuts.append((side,min(pt[0] for pt in poly),max(pt[0] for pt in poly),
                                  rows[0][0],rows[-1][0],planes(poly)))
    def __enter__(self):
        self.output=self.m.face
        self.m.face=self.facet
        return self
    def __exit__(self,*args):
        del self.m.face
    def facet(self,points,c,g='body',normal=None,uv=None):
        pts=list(points)
        emit=self.output
        y=min(pt[1] for pt in pts)
        Y=max(pt[1] for pt in pts)
        if g!='body' or uv is not None or Y<.915 or y>=3.28:
            return emit(pts,c,g,normal,uv)
        if self.lined:
            for height,loop in self.sections.items():
                if y<=height<=Y:
                    for i,(a,b,d) in enumerate(pts):
                        A,B,D=pts[i-1]
                        if (B<height)!=(b<height):
                            f=(height-b)/(B-b)
                            loop.add((round(a+(A-a)*f,6),round(d+(D-d)*f,6)))
        x=min(pt[0] for pt in pts)
        X=max(pt[0] for pt in pts)
        side=x>1.12 or X< -1.12
        if side:
            l,r=min(pt[2] for pt in pts)-self.root,max(pt[2] for pt in pts)-self.root
            convert=lambda q:(q[2]-self.root,q[1],q[0])
            recover=lambda q:(q[2],q[1],q[0]+self.root)
        else:
            l,r=x,X
            convert=recover=lambda q:q
        clips=[edges for flag,a,b,h,H,edges in self.cuts if side==flag and l<b and r>a and y<H and Y>h]
        def write(poly):
            emit(poly,c,g,normal)
            if self.lined and normal is not None:
                tint='303e4a' if y<1.7 else '283743'
                inner=[(u*.974,h,z-min(.024,max(0,z-self.root))) for u,h,z in poly]
                emit(inner,tint,'interior',tuple(-v for v in normal))
        if not clips:return write(pts)
        corners=[convert(pt) for pt in pts]
        for j in range(1,len(corners)-1):
            fragments=[[corners[0],corners[j],corners[j+1]]]
            for edges in clips:
                pieces=[]
                for q in fragments:
                    outside,_=split(q,edges)
                    pieces.extend(v for v in outside if len(v)>2)
                fragments=pieces
            for q in fragments:
                write([recover(v) for v in q])
    def glaze(self):
        m=self.m
        for pane in self.windows:self.fit(pane,0)
        for s in (-1,1):
            for pane in self.sides:self.fit(pane,s)
            # Inner lock rail and brushed sliding latch on the crew door.
            z=self.root+self.sides[0][0][1]+.046
            m.box(s*1.362,1.649,z,s*1.383,1.745,z+.213,'182533','interior')
            m.box(s*1.326,1.687,z+.03,s*1.367,1.72,z+.18,'a7acb0@metal','interior')
            m.box(s*1.37,1.842,self.root+.129,s*1.386,1.86,self.root+.741,'101c28','interior')
            m.box(s*1.358,1.029,self.root+.118,s*1.387,1.126,self.root+.748,'53616b','interior')
        for y,section in self.sections.items():
            center=(0.,y,self.root)
            points=sorted(section,key=lambda q:atan2(q[0],q[1]-self.root))
            ring=[(x*.993,y,max(self.root,z-.011)) for x,z in points]
            for a,b in zip(ring,ring[1:]):
                m.face([center,a,b],'45515d' if y>2 else '4a5661@rubber',
                       'interior',(0,-1 if y>2 else 1,0))
        depth=min(self.p(x,3.13)[2] for x in (-1,1))-self.root-.106
        m.box(-1.024,3.101,self.root+depth-.168,1.024,3.122,self.root+depth-.035,'1f2931','interior')
        for s in (-1,1):
            z=self.root+depth-.104
            m.rod((s*.069,3.082,z),(s*.913,3.082,z),.026,'687a86','interior',8)
            m.box(s*.095,3.024,z-.013,s*.902,3.084,z+.004,'202b34','interior')
            m.box(s*.824,3.017,z-.02,s*.903,3.042,z+.011,'6f7981','interior')
            for j in range(4):
                x=s*(.957+.048*j)
                m.box(x,3.109,self.root+.248,x+.019*s,3.115,self.root+.587,'1d2731','interior')
    def fit(self,rows,s):
        m=self.m
        x0=(rows[0][1]+rows[0][2]+rows[-1][1]+rows[-1][2])/4
        y0=(rows[0][0]+rows[-1][0])/2
        # Sweep the rubber bead and the rolled inside trim around each real hole.
        perimeter=[(l,y) for y,l,r in rows]+[(r,y) for y,l,r in rows[::-1]]
        normal=(s,0,0) if s else (0,0,1)
        back=tuple(-k for k in normal)
        def at(x,y,d):
            return (s*(1.42+d),y,self.root+x) if s else self.p(x,y,d)
        rad=max(2*max(abs(x-x0) for x,y in perimeter),.2)
        height=rows[-1][0]-rows[0][0]
        def ring(d,dr):
            return [at(x+(x-x0)*2*dr/rad,y+(y-y0)*2*dr/height,d) for x,y in perimeter]
        peak=.021 if s else .037
        rims=[(peak-.009,.028),(peak,.014),(peak-.002,-.004),(-.057,-.004),(-.055,.052 if s else .048)]
        previous=ring(*rims[0])
        for j,(d,delta) in enumerate(rims[1:]):
            current=ring(d,delta)
            for i,(x,y) in enumerate(perimeter):
                h=(x+perimeter[i-1][0])/2
                v=(y+perimeter[i-1][1])/2
                inward=(0,y0-v,x0-h) if s else (x0-h,y0-v,0)
                col=('17212d','36424d','111c28','303c49')[j]
                m.face([previous[i-1],previous[i],current[i],current[i-1]],col,
                        'body' if j<2 else 'interior',normal if j<2 else inward if j==2 else back)
            previous=current
        # Coated laminate with a slightly darker frit at the upper edge.
        levels=sorted({row[0] for row in rows}|{y0,y0+.19,y0-.19,rows[-1][0]-.088})
        columns=1 if s else max(4,round(rad/.19))
        previous=None
        for y in levels:
            l,r=lerp(rows,y)
            row=[at(l+(r-l)*j/columns,y,peak-.007) for j in range(columns+1)]
            if previous:
                tint='1c344284' if y>rows[-1][0]-.087 else '233f565c' if s else '23455b61'
                for i in range(columns):
                    pts=[previous[i],previous[i+1],row[i+1],row[i]]
                    m.face(pts,tint,'glass',normal)
                    m.face([(x-s*.006,h,z-(.006 if not s else 0)) for x,h,z in pts],
                           '90b8cc25','glass',back)
            previous=row


def desk(key):
    # DKZ cars are driven to one side of the central emergency exit.
    return {'xa2':(1.238,-.526),'lz1':(1.312,-.526),'wl1':(1.427,0.)}[key]

def _lights(key):
    z=.624 if key=='xa2' else .529
    sides=[cab_pane(1.905,2.815,z-.243,z+.243,z-.243,z+.243,.054)]
    a=z+.438
    b=a+{'xa2':.278,'lz1':.442,'wl1':.337}[key]
    sides.append(cab_pane(1.937,2.790,a,b,a,b-.087,.043))
    if key=='wl1':
        wind=[[(1.805,-.726,.726),(1.819,-.788,.788),(1.851,-.816,.816),
               (1.93,-.831,.831),(2.42,-.85,.85),(2.873,-.848,.848),
               (2.952,-.837,.837),(2.985,-.812,.812),(2.998,-.769,.769)]]
    elif key=='xa2':
        wind=paired([(1.869,.434,.774),(1.883,.406,.834),(1.949,.389,.997),
                     (1.987,.390,1.014),(2.867,.403,.955),(2.933,.405,.937),
                     (2.958,.413,.920),(2.973,.434,.882)])
        wind.append(cab_pane(1.837,2.975,-.278,.278,-.31,.31))
    else:
        wind=paired([(1.927,.437,.770),(1.940,.409,.869),(1.965,.399,.931),
                     (2.041,.398,1.031),(2.121,.398,1.045),(2.923,.411,1.009),
                     (2.972,.42,.990),(2.991,.44,.947)])
        wind.append(cab_pane(1.894,2.994,-.276,.276,-.312,.312,.054))
    return wind,sides

class Shell:
    def __init__(self,m,key,root,end):
        self.m=m
        self.key=key
        self.root=root
        self.end=end
        data=LINES[key]
        self.lines=list(data)
        # Intermediate loft sections on the windscreen and roof brow.
        for a,b in zip(data,data[1:]):
            if a[0]>=1.7 and a[0]<3.54:
                y=.5*(a[0]+b[0])
                self.lines.append((y,*(profile([(h,q[j]) for h,*q in data],y) for j in (0,1))))
        self.lines.sort()
        self.bow={'xa2':.102,'lz1':.083,'wl1':.070}[key]
        self.shoulder={'xa2':.355,'lz1':.48,'wl1':.452}[key]

    def pt(self,x,y,lift=0):
        return x,y,self.end-lerp(self.lines,y)[1]-self.bow*x*x+lift

    def section(self,s,y):
        w,d=lerp(self.lines,y)
        beam=lerp(CROWN,y)[0]
        a=self.pt(s*w,y)[2]
        rear=self.root
        z=a-self.shoulder
        ring=[self.pt(s*w*i/9,y) for i in range(10)]
        for i in range(1,10):
            t=i*pi/18
            ring.append((s*(w+(beam-w)*sin(t)),y,z+self.shoulder*cos(t)))
        ring.extend([(s*beam,y,rear+(z-rear)*f) for f in (.84,.66,.28,0)])
        return ring

    def shell(self):
        m=self.m
        # Side band drops to meet a narrower stripe below the front lamps.
        key=self.key
        stripe=MODELS[key]['bands'][1][1]
        start,finish={'xa2':(.997,1.108),'lz1':(1.03,1.139),'wl1':(.916,1.004)}[key]
        a,b=MODELS[key]['bands'][0][0], MODELS[key]['bands'][1][0]
        for s in (-1,1):
            levels=sorted({y for y,w,d in self.lines}|{start,finish})
            levels=[y for y in levels if y<start or y in (start,finish) or y>b]
            rings=[]
            for y in levels:
                ring=self.section(s,y)
                if y in (start,finish):
                    target=a if y==start else b
                    roll=([0,.04,.086,.14,.24,.45,.76,1.,1.] if key=='wl1'
                          else [0,.03,.098,.24,.42,.64,.88,1.,1.])
                    for j in range(10,23):
                        v=(j-9)*5/9 if j<=18 else j-13
                        k=profile(list(enumerate(roll,1)),v) if v>=1 else 0.
                        ring[j]=self.section(s,y+(target-y)*k)[j]
                rings.append(ring)
            self.sideband=[[(z,y) for x,y,z in rings[levels.index(v)][18:][::-1]]
                           for v in (start,finish)]
            for j,(r0,r1) in enumerate(zip(rings,rings[1:])):
                for i in range(len(r0)-1):
                    c=stripe if levels[j]==start else CHALK
                    if key=='xa2' and i==21 and levels[j]!=start: c=SILVER
                    if levels[j]>=3.454 and i>=18:c='d9e0e5'
                    if levels[j]>=3.54 and i>=18:c='bdc7d0'
                    m.face([r0[i],r0[i+1],r1[i+1],r1[i]],c,normal=(s,1 if levels[j]>=3.09 else 0,1))
            m.face([(0,levels[0],self.root)]+rings[0],TYRE,normal=(0,-1,0))
        # The longitudinal crown is closed by the last, zero-width section.

    def panel(self,rows,col,lift=.004,g='body',n=9):
        # Series of left and right contour points on a doubly curved fascia.
        # Projection at the shell breakpoints avoids clipping near the crown.
        rows=sorted(rows+[(y,*lerp(rows,y)) for y,w,d in self.lines
                          if rows[0][0]<y<rows[-1][0] and not any(y==row[0] for row in rows)])
        for (y,left,right),(Y,L,R) in zip(rows,rows[1:]):
            for i in range(n):
                t=i/n
                u=(i+1)/n
                self.m.face([self.pt(left+(right-left)*t,y,lift),
                             self.pt(left+(right-left)*u,y,lift),
                             self.pt(L+(R-L)*u,Y,lift),self.pt(L+(R-L)*t,Y,lift)],col,g,(0,0,1))
    def symmetric(self,rows,col,lift=.004):
        self.panel([(y,-w,w) for y,w in rows],col,lift,n=16)
    def rim(self,s,rows,col,lift=.01,n=3):
        self.panel([(y,s*a,s*b) for y,a,b in rows],col,lift,n=n)

    def tape(self,points,col,thickness=.013,lift=.016,g='body'):
        for (x,y),(X,Y) in zip(points,points[1:]):
            dx,dy=X-x,Y-y
            d=(dx*dx+dy*dy)**.5
            if d<1e-6: continue
            r=dy*thickness/(2*d)
            t=-dx*thickness/(2*d)
            self.m.face([self.pt(x+r,y+t,lift),self.pt(X+r,Y+t,lift),self.pt(X-r,Y-t,lift),self.pt(x-r,y-t,lift)],col,g,(0,0,1))

    def logo(self,y):
        if self.key=='xa2':
            for s in (-1,1):
                self.rim(s,[(y-.157,0,.139),(y-.129,0,.162),(y+.129,0,.162),(y+.157,0,.139)],RED,.015)
                self.tape([(0,y+.05),(s*.079,y+.05),(s*.079,y-.027),(s*.163,y-.027)],WHITE,.033,.021)
                self.tape([(s*.035,y+.047),(s*.035,y-.018)],WHITE,.021,.021)
        elif self.key=='lz1':
            self.m.disc(self.pt(0,y,.031),(0,.05,1),.184,'1376b2',n=26)
            for h in [0.,-.05]:
                self.tape([(-.164,y+.043+h),(-.096,y+.049+h),(-.022,y+.031+h),(.033,y+.003+h),(.097,y-.012+h),(.162,y-.014+h)],'e7f6ff',.027,.048)
            self.tape([(-.104,y+.081),(-.016,y+.112),(.05,y+.108),(.111,y+.063)],'e7f6ff',.023,.048)
        else:
            for s in (-1,1):
                self.tape([(0,y-.034),(s*.081,y+.058),(s*.122,y+.038),(s*.194,y-.042)],WHITE,.043,.024)
                self.tape([(s*.069,y-.033),(s*.109,y+.001),(s*.145,y-.037)],WHITE,.012,.025)

    def display(self,y,width):
        spec=MODELS[self.key]
        a=width/2
        self.symmetric([(y-.131,a-.032),(y-.107,a),(y+.11,a),(y+.135,a-.028)],RIM,.012)
        for x,w,t,c in [(-a+.118,.12,spec['line'],'ffc665'),(.089,width-.344,spec['dest'],'ffa54a')]:
            self.m.label([self.pt(X,Y,.043) for X,Y in [(x-w/2,y+.074),(x-w/2,y-.074),(x+w/2,y-.074),(x+w/2,y+.074)]],t,c,'140f11','light')
        self.tape([(-a+.224,y-.071),(-a+.224,y+.071)],'674025',.01,.026)

    def lamp(self,x,y,r,red=False):
        m=self.m
        n=(2*x*self.bow,.12,1)
        for z,k,c,g in [(.019,1.19,'26313e','body'),(.022,1.15,'6e7880','body'),(.028,1.04,'bcc4c6','body'),
                        (.032,.91,RIM,'body'),(.036,.77,'84262b' if red else '738691','body'),
                        (.039,.65,'ff3629' if red else 'fff6d7','taillight' if red else 'headlight')]:
            m.disc(self.pt(x,y,z),n,r*k,c,g,16)
        for j in (-1,1):
            m.disc(self.pt(x+j*r*.33,y+r*.246,.043),n,.085*r,'ffb7a2' if red else 'fffdea','taillight' if red else 'headlight',8)
        m.disc(self.pt(x,y+.14*r,.044),n,r*.317,'ed5661' if red else 'f5f8ff','taillight' if red else 'headlight',10)
        self.tape([(x-r*.44,y+r*.665),(x-r*.14,y+r*.789),(x+r*.325,y+r*.746)],WHITE,.009,.044)

    def blades(self,pattern):
        m=self.m
        for x,y,u,v,endx,endy in pattern:
            # Crank and paired support, replaceable rubber strip.
            m.disc(self.pt(x,y,.05),(0,.1,1),.043,RIM,n=9)
            m.disc(self.pt(x,y,.054),(0,.1,1),.023,STEEL,n=8)
            a,b=self.pt(x,y,.061),self.pt(u,v,.061)
            m.rod(a,b,.014,'24282c',n=7)
            m.rod(self.pt(u,v,.061),self.pt(u,v,.091),.023,'2b333a',n=8)
            m.disc(self.pt(u,v,.093),(0,.2,1),.013,'98a5ae',n=8)
            m.rod(self.pt(x+.016,y,.063),self.pt(u+.017,v,.063),.006,'33393e',n=4)
            m.rod(self.pt(u-.48*(endx-u),v-.48*(endy-v),.068),self.pt(endx,endy,.068),.015,RIM,n=5)
            m.rod(self.pt(u-.40*(endx-u),v-.40*(endy-v),.075),self.pt(endx,endy,.075),.005,'4e5559',n=4)

    def changan(self):
        self.symmetric([(1.681,.45),(1.73,.756),(1.846,1.071),(1.922,1.147),
                        (2.35,1.123),(2.91,1.051),(3.09,1.013),(3.175,.984),
                        (3.322,.921),(3.412,.86),(3.434,.761)],INK)
        for s in (-1,1):
            self.tape([(s*.319,1.698),(s*.349,2.35),(s*.38,2.911),(s*.378,3.091)],RIM,.035,.025)
            self.tape([(s*.312,1.695),(s*.312,1.206),(s*.282,1.175),(0,1.175)],'9da6ac',.012,.008)
            self.rim(s,[(1.119,.904,1.158),(1.586,.937,1.159),(1.841,.977,1.15),
                        (1.889,1.09,1.153)],'78828d',.011)
            self.rim(s,[(1.143,.925,1.143),(1.6,.952,1.138),(1.836,.995,1.135)],'b9c1c7',.016)
            self.tape([(s*.943,1.179),(s*1.056,1.189),(s*1.114,1.267)],'f4f7ef',.018,.023)
            for i,y in enumerate((1.319,1.511,1.709)):
                self.lamp(s*(1.029+i*.012),y,(.085,.077,.061)[i],i==2)
        self.display(3.17,.904)
        self.logo(1.439)
        self.blades([(-.798,1.732,-.543,2.185,-.814,2.708),(-.588,1.719,-.093,2.023,-.427,2.514)])

    def yellow_river(self):
        self.symmetric([(1.198,.366),(1.25,.399),(1.684,.467),(1.747,.55),
                        (1.802,.701),(1.862,.905),(1.954,1.082),(2.071,1.154),
                        (2.318,1.153),(2.94,1.115),(3.09,1.095),(3.175,1.064),
                        (3.322,1.009),(3.412,.911),(3.447,.809)],INK)
        for s in (-1,1):
            # Windscreen either side of the full-height ramp door.
            self.tape([(s*.359,1.166),(s*.359,1.699),(s*.369,2.318),(s*.37,2.94),(s*.37,3.26)],'040b11',.026,.018)
            self.tape([(s*.337,1.166),(s*.337,1.699),(s*.345,2.318),(s*.35,2.94),(s*.35,3.26)],'46515b',.009,.021)
            self.rim(s,[(1.216,.448,.68),(1.257,.449,.824),(1.34,.462,1.006),
                        (1.536,.502,1.156),(1.917,.968,1.19),(2.018,1.167,1.18)],'bac3ca',.009)
            self.rim(s,[(1.234,.466,.679),(1.266,.469,.804),(1.354,.482,.988),
                        (1.554,.538,1.144),(1.912,.999,1.177),(1.98,1.162,1.17)],'fafaf5',.014)
            self.tape([(s*.526,1.294),(s*.696,1.302),(s*.879,1.367),
                       (s*1.019,1.472),(s*1.09,1.615),(s*1.152,1.868)],'be1c30',.035,.026)
            for i in range(7):
                self.m.disc(self.pt(s*(.611+i*.053),1.305+i*i*.0028,.032),(s*.16,.06,1),.012,'ff4d37','taillight',n=6)
            self.lamp(.612*s,1.488,.071,True)
            self.lamp(.877*s,1.629,.114)
        self.logo(1.501)
        self.display(3.169,1.04)
        self.blades([(-.978,1.926,-.708,2.227,-.912,2.788),(-.733,1.846,-.732,2.212,-.728,2.763)])

    def silk_road(self):
        # Orange U-shaped keyline and tapering blue shoulders around a single screen.
        rows=[(1.264,.515,.611,.933),(1.321,.772,.871,.974),(1.423,.846,.944,1.018),
              (1.667,.89,.989,1.096),(1.89,.918,1.018,1.145),(2.302,.949,1.061,1.213),
              (2.936,.964,1.079,1.171),(3.09,.949,1.055,1.12),(3.175,.923,1.042,1.094),
              (3.322,.886,.976,1.036),(3.42,.829,.911,.939)]
        self.symmetric([(1.191,.715),(1.214,.812),(1.264,.846)]+[(y,b) for y,a,b,c in rows[1:]],SAFFRON,.005)
        self.symmetric([(y,a) for y,a,b,c in rows]+[(3.458,.748)],INK,.012)
        for s in (-1,1):
            self.rim(s,[(y,b,c) for y,a,b,c in rows],SKY,.011)
            self.rim(s,[(1.192,.708,.922),(1.236,.781,1.067),(1.423,.942,1.201),
                        (1.667,1.045,1.258),(1.89,1.108,1.243),(2.302,1.213,1.222)],SKY,.012)
            self.rim(s,[(1.365,1.015,1.089),(1.442,1.021,1.186),(1.667,1.061,1.22),
                        (1.889,1.121,1.202),(2.035,1.169,1.182)],'889ba7',.016)
            self.rim(s,[(1.415,1.051,1.107),(1.512,1.074,1.184),(1.667,1.101,1.192),
                        (1.889,1.145,1.183),(1.968,1.17,1.179)],'d0dfe3',.023)
            for i,y in enumerate((1.51,1.655,1.796)):
                self.lamp(s*(1.118+i*.021),y,.058 if i!=2 else .046,i==2)
            self.tape([(s*.924,1.256),(s*.965,1.556),(s*1.028,2.302),(s*1.035,2.932)],'a44418',.009,.025)
        self.logo(1.506)
        self.display(3.183,1.15)
        self.blades([(-.592,1.743,-.23,2.139,-.545,2.665),(-.422,1.736,.221,2.035,-.051,2.551)])

    def cab_sides(self):
        m,key=self.m,self.key
        belly=CHALK
        z=self.root+(.624 if key=='xa2' else .529)
        # Recessed crew entrance, belt, narrow lamp and driver windows.
        for s in (-1,1):
            def panel(x,Q,c):
                m.face([(s*x,y,w) for w,y in Q],c,normal=(s,0,0))
            def roundrect(x,Z,y,W,H,c,r=.046):
                panel(x,rounded(Z,y,W,H,r),c)
            lo=z-.369
            hi=z+.369
            roundrect(1.423,z,2.014,.744,1.965,'53616b',.05)
            roundrect(1.426,z,2.014,.713,1.934,belly,.043)
            spans=sorted({lo+.017,hi-.017}|{w for line in self.sideband for w,y in line if lo+.017<w<hi-.017})
            for t,T in zip(spans,spans[1:]):
                bottom,top=self.sideband
                panel(1.428,[(t,*lerp(bottom,t)),(t,*lerp(top,t)),(T,*lerp(top,T)),(T,*lerp(bottom,T))],
                      MODELS[key]['bands'][1][1])
            m.box(s*1.431,1.765,z+.196,s*1.444,1.863,z+.311,'3a4852')
            m.box(s*1.44,1.803,z+.109,s*1.465,1.837,z+.289,'b2bbc2')
            for y in [1.175,1.794,2.657]:
                m.box(s*1.423,y,lo-.016,s*1.44,y+.102,lo+.02,STEEL)
            for y in [1.119,1.221]:
                m.box(s*1.426,y,z-.062,s*1.438,y+.016,z+.062,'a3acb3')
            m.box(s*1.423,3.012,z-.162,s*1.44,3.046,z+.162,'b7c1c7')
            m.box(s*1.26,.689,lo-.025,s*1.476,.765,hi+.052,TYRE)
            m.box(s*1.26,.756,lo-.025,s*1.478,.78,hi+.052,STEEL)
            m.box(s*1.25,.703,self.root,s*1.396,.915,hi+.05,'626e78')
            m.box(s*1.268,.86,self.root,s*1.407,.914,hi+.09,'96a0ac')

    def apron(self):
        m,k=self.m,self.key
        e=self.end
        c={ 'xa2':'ecefea','lz1':'2a3540','wl1':SKY}[k]
        # Recessed coupler frame. Outer valance turns under the driver's windows.
        for s in (-1,1):
            def ring(y,z,offset):
                return [(s*a,y,e-b) for a,b in [(.54,z+.051),(.862,z+.015),
                    (1.18,z+.08),(1.32,z+.168),(1.405,z+.37),(1.407,z+.594),
                    (1.386,offset),(1.232,offset),(1.203,z+.572),(.54,z+.501)]]
            setback=self.lines[0][2]
            low=.479 if k=='xa2' else (.379 if k=='wl1' else .413)
            levels=[ring(low,setback+.125,1.78),
                    ring(low+.084,setback+.043,1.8),
                    ring(.791,setback,1.81),ring(.932,setback,1.817)]
            for j,(v,w) in enumerate(zip(levels,levels[1:])):
                for i in range(len(w)):
                    paint=TYRE if j==0 and k!='xa2' else c
                    if j==2 and k=='xa2': paint='1c272f'
                    m.face([v[i-1],v[i],w[i],w[i-1]],paint,normal=(s if i!=0 else -s,0,1 if i<7 else -1))
            m.face(levels[0],TYRE,normal=(0,-1,0))
            m.face(levels[-1],c,normal=(0,1,0))
            # Shutter louvers above the anti-climbers and marker reflectors.
            x=.862*s
            z=e-setback-.014
            y=.763 if k!='xa2' else .89
            height=.103 if k!='xa2' else .067
            m.box(x-.286,y-height,z-.11,x+.286,y+height,z+.012,RIM)
            for j in range(4):
                h=y-height+.027+j*(2*height-.044)/3
                m.box(x-.254,h,z+.01,x+.254,h+.015,z+.039,'4b5864')
            if k=='xa2':
                m.box(x-.088,.593,z-.066,x+.088,.681,z+.009,'69747b')
                m.box(x-.075,.603,z+.007,x+.075,.669,z+.015,'e7d9ca')
            else:
                m.disc((s*.733,.532,z-.031),(0,-.33,1),.048,'96a2ab')
                m.disc((s*.733,.532,z-.027),(0,-.33,1),.029,RIM)
        m.box(-.563,.335,e-1.422,.563,.949,e-1.03,'171e27')
        m.box(-.566,.818,e-.981,.566,.952,e-setback+.004,'24313b')
        # Automatic coupler, air and control connectors, jumper leads.
        m.box(-.109,.562,e-1.042,.109,.738,e-.173,'697583')
        m.rod((0,.668,e-.504),(0,.668,e-.19),.147,'3c454c',n=10)
        m.box(-.24,.518,e-.189,.24,.76,e-.141,STEEL)
        m.box(-.245,.773,e-.276,.245,.817,e-.137,TYRE)
        for s in (-1,1):
            x=.133*s
            m.rod((x,.637,e-.16),(x,.637,e-.121),.116,'a3adb0',n=9)
            if s<0:
                m.disc((x,.637,e-.112),(0,0,1),.084,'1f262c',n=10)
            else:
                m.rod((x,.637,e-.122),(x,.637,e-.011),.06,'687581',n=7)
            m.box(.131*s,.408,e-.208,.218*s,.524,e-.127,'594f43')
            m.disc((s*.175,.461,e-.121),(0,0,1),.029,'e2ae54',n=7)
            m.rod((s*.198,.719,e-.201),(s*.341,.481,e-.601),.028,RIM,n=5)
            m.rod((s*.341,.481,e-.601),(s*.22,.649,e-1.048),.029,TYRE,n=5)
        y=.898 if k=='xa2' else (1.077 if k=='lz1' else 1.073)
        z=e-setback+.011 if k=='xa2' else self.pt(0,y,.024)[2]
        m.label([(-.155,y+.043,z),(-.155,y-.043,z),(.155,y-.043,z),(.155,y+.043,z)],
                MODELS[k]['number'],WHITE if k!='wl1' else INK,
                {'xa2':'24313b','lz1':INDIGO,'wl1':CHALK}[k],font='din')


def front(m,key,root,end):
    f=Shell(m,key,root,end)
    cab=CabSkin(m,root,f.pt,*_lights(key))
    with cab:
        cab.lined=True
        f.shell()
        cab.lined=False
        f.cab_sides()
        # Aperture cuts apply to all fascia paint, but keep the blades in
        # front of the glazing rather than clipping them with the shell.
        arms=f.blades
        f.blades=lambda seq:setattr(f,'parked',seq)
        {'xa2':f.changan,'lz1':f.yellow_river,'wl1':f.silk_road}[key]()
    cab.glaze()
    arms(f.parked)
    f.apron()
    # Closed ramp sill, latch and high visibility release strip.
    if key!='wl1':
        for sx in (-1,1):
            x=sx*.277
            y=1.334
            pt=f.pt(x,y,-.063)
            m.box(pt[0]-.021,y-.111,pt[2]-.026,pt[0]+.021,y+.111,pt[2],'8594a1','interior')
            m.rod((x,1.413,pt[2]-.04),(x,1.705,pt[2]-.084),.016,'e3b04b','interior',8)
        for y in [1.492,1.601,1.704]:
            m.box(-.235,y,f.pt(0,y,-.094)[2],.235,y+.014,f.pt(0,y,-.038)[2],'536373','interior')
