"""Original cab lofts for Changsha CSL2, Nanchang CCD5092 and Hefei PM183.
+Z faces the platform camera. Lengths refer to the coupling planes.
"""
from math import cos,sin,pi
from bisect import bisect_right
from coaches import side, rounded

W='edf0f2'
WINE='913345'
SCARLET='db233f'
VERMILION='de132d'
GLASS='182736'
INK='121c26'
RIM='2c3741'
DARK='212b32'
BONE='c9d4d9'
SOOT='10161c'

MODELS={
 'cs2':dict(city='长沙',line='2',model='CSL2',train='B',doors=4,head=20.352,mid=19.52,nose=2.57,
            bands=[(1.392,W),(1.532,WINE),(3.09,W)],door='bands',
            accent='39aacc',seat='a9b4bf',number='0201',dest='光达',start='龙虎岭',
            via=['梅溪湖西','溁湾镇','橘子洲','五一广场','长沙火车站','长沙火车南站'],
            consist='HPMMPT',note='株机铝合金车体，枣红腰线在司机室下方向车头收拢。',
            sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-932-T.html',
                     'https://www.china-emu.cn/UrbanRails/Line/430102/',
                     'https://jtt.hunan.gov.cn/jtt/xxgk/gzdt/jtyw1/201308/t20130814_3744595.html',
                     'https://hunan.sina.com.cn/news/m/2013-08-09/211665071.html']),
 'nc1':dict(city='南昌',line='1',model='CCD5092',train='B',doors=4,head=20.38,mid=19.52,nose=2.5,
            bands=[(1.511,W),(1.648,SCARLET),(1.727,W),(2.881,INK),(3.09,W)],door='bands',
            accent='cf2042',seat='b5c3ca',number='0161',dest='昌北机场',start='麻丘',
            via=['瑶湖西','艾溪湖东','八一广场','滕王阁','秋水广场','双港'],
            consist='HPMMPT',note='北延、东延增购车，圆灯前脸与黑色贯通窗带。车长按 B 型车近似取值。',
            sources=['https://www.china-emu.cn/UrbanRails/Line/360101/',
                     'https://www.toursline.cn/archives/EfQsmRAD',
                     'https://www.ncmtr.com/topic_detail_4/1472.html']),
 'hf1':dict(city='合肥',line='1',model='PM183',train='B',doors=4,head=20.9,mid=19.52,nose=2.93,
            bands=[(1.451,W),(1.544,VERMILION),(1.624,W),(2.896,INK),(2.976,VERMILION),(3.09,W)],door='bands',
            accent='cf192d',seat='a9baca',number='0128',dest='九联圩',start='张洼',
            via=['合肥火车站','大东门','包公园','合肥南站','滨湖会展中心','云谷路'],
            consist='HPMMPT',note='增购批次，前窗两侧红色飘带搭配弯月形灯框。',
            sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-409-T.html',
                     'https://www.china-emu.cn/UrbanRails/Line/340101/',
                     'https://www.trainnets.com/archives/71348',
                     'https://k.sina.cn/article_7517400647_1c0126e47059043fe9.html'])
}

# Vertical stations. Point 1 is the nose setback from the coupling plane,
# point 2 the lateral curvature at 1.25m. These distinguish the sloping
# Zhuzhou screen from the more upright long Puzhen cheeks.
PROFILE={
 'cs2':[(.395,.452,.12),(.83,.389,.12),(.91,.384,.12),(1.25,.337,.124),
        (1.51,.375,.119),(2.9,.775,.101),(3.155,.879,.111),
        (3.343,1.03,.106),(3.515,1.23,.096),(3.616,1.553,.099)],
 'nc1':[(.395,.413,.12),(.756,.336,.10),(.945,.316,.088),(1.28,.323,.083),
        (1.544,.364,.075),(2.956,.545,.066),(3.19,.604,.069),
        (3.33,.687,.073),(3.488,.849,.079),(3.58,1.068,.086),(3.616,1.36,.092)],
 'hf1':[(.395,.492,.166),(.85,.352,.126),(1.15,.324,.129),(1.47,.36,.126),
        (1.777,.404,.126),(2.997,.703,.123),(3.17,.792,.126),
        (3.342,.925,.132),(3.477,1.097,.125),(3.58,1.382,.11),(3.616,1.747,.094)]
}
ARCH=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
      (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0.)]

def interp(points,y):
    i=min(len(points)-1,max(1,bisect_right([q[0] for q in points],y)))
    a,b=points[i-1:i+1]
    t=max(0,min(1,(y-a[0])/(b[0]-a[0])))
    return tuple(x+(z-x)*t for x,z in zip(a[1:],b[1:]))

# Wuhan's cab shares these moulding and glazing tools. Each front has its
# own setback profile, clear aperture, corner glazing and wiper geometry.
from contextlib import contextmanager
from aperture import planes,split

def _fair(rows,limit=None):
    """Retain the hardpoints, adding monotone cubic mid-stations."""
    def tangent(i,j):
        def slope(i):
            a,b=rows[i:i+2]
            return (b[j]-a[j])/(b[0]-a[0])
        if i==0:return slope(0)
        if i==len(rows)-1:return slope(i-1)
        a,b=slope(i-1),slope(i)
        return 2*a*b/(a+b) if a*b>0 else 0.
    out=[]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        out.append(a)
        if limit and not limit(a,b):continue
        out.append(tuple((x+y)/2+(b[0]-a[0])*.125*(tangent(i,j)-tangent(i+1,j))
                         for j,(x,y) in enumerate(zip(a,b))))
    return out+[rows[-1]]

def _sash(y0,y1,l,r,L=None,R=None,rad=.054):
    """Rounded tapered opening in local front XY or side ZY."""
    if L is None:L=l
    if R is None:R=r
    levels=[]
    for i in range(4):
        angle=i*pi/6
        levels.append((y0+rad*(1-cos(angle)),rad*(1-sin(angle))))
    levels+=[(y1-(y-y0),d) for y,d in reversed(levels)]
    return [(y,l+(L-l)*(y-y0)/(y1-y0)+d,r+(R-r)*(y-y0)/(y1-y0)-d)
            for y,d in levels]

def _contour(rows):
    return [(r,y) for y,l,r in rows]+[(l,y) for y,l,r in reversed(rows)]

@contextmanager
def _apertures(m,root,screens,vents):
    """Remove the actual footprint of each pane from all shell and trim
    layers. Work on convex panels before triangulation to avoid slivers."""
    original=m.face
    def masks(items):
        return [(planes(_contour(rows)),min(l for y,l,r in rows),max(r for y,l,r in rows),
                 rows[0][0],rows[-1][0]) for rows in items]
    front,side=masks(screens),masks(vents)
    def trim(points,c,g='body',normal=None,uv=None):
        pts=list(points)
        if g not in ('body','interior') or uv is not None or min(p[1] for p in pts)>=3.02 or max(p[1] for p in pts)<1.81:
            return original(pts,c,g,normal,uv)
        flank=all(abs(p[0])>1.243 for p in pts)
        xyz=[(z-root,y,x) for x,y,z in pts] if flank else pts
        parts=[xyz]
        for edges,left,right,bottom,top in (side if flank else front):
            if max(p[0] for p in xyz)<=left or min(p[0] for p in xyz)>=right or max(p[1] for p in xyz)<=bottom or min(p[1] for p in xyz)>=top:continue
            remain=[]
            for poly in parts:
                if any(max(a*u+b*v+d for u,v,w in poly)<1e-9 for a,b,d in edges):
                    remain.append(poly)
                else:
                    out,inside=split(poly,edges)
                    remain.extend(q for q in out if len(q)>=3)
            parts=remain
        for poly in parts:
            original([(x,y,z+root) for z,y,x in poly] if flank else poly,c,g,normal)
    m.face=trim
    try:yield
    finally:
        if getattr(original,'__self__',None) is m:del m.face
        else:m.face=original

def _glass(m,pos,rows,side=0):
    """Double-faced tinted safety glass, bonded black gasket and interior reveal."""
    axis=(side,0,0) if side else (0,0,1)
    inside=tuple(-s for s in axis)
    lines=[]
    for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
        lines.append((y,l,r))
        if Y-y>.36:
            for t in (.265,.53,.807):
                lines.append((y+t*(Y-y),l+t*(L-l),r+t*(R-r)))
    lines.append(rows[-1])
    n=1 if side else 9 if rows[3][2]-rows[3][1]>1 else 4
    for (y,l,r),(Y,L,R) in zip(lines,lines[1:]):
        for j in range(n):
            coords=[(l+(r-l)*j/n,y),(l+(r-l)*(j+1)/n,y),(L+(R-L)*(j+1)/n,Y),(L+(R-L)*j/n,Y)]
            cold=Y>=rows[-1][0]-.095
            m.face([pos(u,v,.017) for u,v in coords],'1f384f8a' if cold else '223e545d','glass',axis)
            m.face([pos(u,v,.008) for u,v in coords],'8db4c632' if cold else '86abbf23','glass',inside)
    def edge(k):
        expanded=[]
        for i,(y,l,r) in enumerate(lines):
            t=min(1.,min(i,len(lines)-1-i)/3.)
            dy=k*(1.-t)*(-1 if i<4 else 1)
            expanded.append((y+dy,l-k,r+k))
        # Sample both horizontal seals on the same bow as the laminated pane.
        def across(row):
            y,l,r=row
            return [(l+(r-l)*j/n,y) for j in range(1,n)]
        return ([(r,y) for y,l,r in expanded]+across(expanded[-1])[::-1]+
                [(l,y) for y,l,r in reversed(expanded)]+across(expanded[0]))
    prev=None
    for inset,depth,c,g in [(.018,.035,INK,'body'),(.002,.038,'36444f','body'),
                            (-.003,.018,'0b141c','body'),(-.004,-.057,'283744','interior'),
                            (.034,-.072,'414c55','interior')]:
        path=edge(inset)
        ring=[pos(x,y,depth) for x,y in path]
        if prev:
            for i,p in enumerate(ring):
                face=[prev[i-1],prev[i],p,ring[i-1]]
                vec=axis if g=='body' else inside
                if depth==-.057:
                    x,y=path[i]
                    du=(rows[3][1]+rows[3][2])/2-x
                    dv=(rows[0][0]+rows[-1][0])/2-y
                    vec=(0,dv,du) if side else (du,dv,0)
                m.face(face,c,g,vec)
        prev=ring

def _shell_liner(m,root,pos,screens,vents,desk_z):
    # Inner return to the cheek, charcoal sidewalls and a padded front shelf.
    end=max(row[2] for v in vents for row in v)+root+.036
    def ring(y,s):
        return [(s*1.362,y,root),(s*1.362,y,end),pos(s*1.165,y,-.067)]
    levels=(1.,1.715,1.936,2.535,2.951,3.139)
    for s in (-1,1):
        for y,Y in zip(levels,levels[1:]):
            a,b=ring(y,s),ring(Y,s)
            for j in range(2):
                m.face([a[j],a[j+1],b[j+1],b[j]],'434f5b' if y<1.936 else '313e4a','interior',(-s,0,-.5))
            for j in range(6):
                x=s*1.165*j/6
                X=s*1.165*(j+1)/6
                m.face([pos(x,y,-.067),pos(X,y,-.067),pos(X,Y,-.067),pos(x,Y,-.067)],
                       '2b3742' if y>=1.715 else '48535e','interior',(0,0,-1))
        for y in (1.,3.135):
            p=ring(y,s)
            edge=p+[pos(s*1.165*(5-j)/6,y,-.067) for j in range(6)]+[(0,y,root)]
            m.face(edge,'26313a' if y<2 else '707e86','interior',(0,1 if y<2 else -1,0))
        for j in range(4):
            m.box(s*.897,3.103,root+.19+j*.051,s*1.223,3.126,root+.218+j*.051,'313d46','interior')
        m.box(s*.539,3.114,root+.222,s*.84,3.136,root+.331,'67767e','interior')
        m.box(s*.559,3.097,root+.233,s*.82,3.114,root+.319,'eae5d0','light')
        # A padded scuttle bridges the console and windscreen. Leave the
        # central escape hatch clear on the three-panel Wuhan cab.
        lo=.406 if len(screens)>1 else 0.
        def ledge(u,t,dy=0):
            x=s*(lo+(1.166-lo)*u)
            z0=root+desk_z+.236
            back=pos(x,1.74,-.047)[2]
            return x,1.714+.034*t+dy,z0+(back-z0)*t
        for j in range(7):
            u,U=j/7,(j+1)/7
            m.face([ledge(u,0),ledge(U,0),ledge(U,1),ledge(u,1)],
                   '282828@leather','interior',(0,1,0))
        m.face([ledge(0,0),ledge(1,0),ledge(1,0,-.057),ledge(0,0,-.057)],'222933','interior',(0,0,-1))
        if lo:
            m.face([ledge(0,0),ledge(0,1),ledge(0,1,-.057),ledge(0,0,-.057)],'202d38','interior',(-s,0,0))
        for u,U,t,T,dy,c in [(.123,.82,.568,.849,.003,'495564'),(.129,.814,.58,.838,.005,'111923')]:
            m.face([ledge(u,t,dy),ledge(U,t,dy),ledge(U,T,dy),ledge(u,T,dy)],c,'interior',(0,1,0))
        for j in range(12):
            u=.15+j*.055
            m.face([ledge(u,.574,.007),ledge(u+.022,.574,.007),ledge(u+.022,.845,.007),
                    ledge(u,.845,.007)],'465360','interior',(0,1,0))
        # The inner handle sits below the opening, behind the gasket.
        z=root+vents[0][3][2]-.041
        m.rod((s*1.318,1.507,z),(s*1.318,1.756,z),.019,'a7acb0@metal','interior',7)
        for y in (1.503,1.759):
            m.rod((s*1.318,y,z),(s*1.377,y,z),.021,'88939a','interior',6)

def _complete(m,root,pos,screens,vents,arms):
    for rows in screens:
        _glass(m,pos,rows)
        y,l,r=rows[-1]
        a,b=pos(l,y+.061,-.108),pos(r,y+.061,-.108)
        m.rod(a,b,.034,'212d39','interior',9)
        m.rod((a[0],a[1]-.043,a[2]),(b[0],b[1]-.043,b[2]),.011,'87939c','interior',5)
    for s in (-1,1):
        for rows in vents:
            _glass(m,lambda u,v,d:(s*(1.42+d),v,root+u),rows,s)
    for x,y,a,b,c,d in arms:
        # Parked pantograph wiper. Twin arms, hinge pin, blade and metal spine.
        m.rod(pos(x,y,.036),pos(x,y,.096),.037,RIM,n=9)
        m.rod(pos(x,y,.098),pos(a,b,.098),.014,SOOT,n=7)
        m.rod(pos(x+.037,y,.088),pos(a+.031,b,.088),.008,'56606c',n=5)
        for t,T in ((-.49,-.15),(-.15,.18),(.18,.51)):
            m.rod(pos(a+t*c,b+t*d,.076),pos(a+T*c,b+T*d,.076),.014,SOOT,n=6)
            m.rod(pos(a+t*c+.01,b+t*d,.08),pos(a+T*c+.01,b+T*d,.08),.005,'71808b',n=5)
        m.rod(pos(a,b,.075),pos(a,b,.106),.024,'35414c',n=7)
        m.disc(pos(a,b,.108),(0,.24,1),.011,'9099a4',n=7)

def _projector(m,f,x,y,r,group):
    # Recessed reflector bowl with a bright lens and satin raised retaining ring.
    hot=group=='headlight'
    n=20 if r>.066 else 14
    prev=None
    for z,k,c in [(.03,1.16,SOOT),(.047,1.12,'505f6c'),(.053,.977,'bec9cf'),
                  (.048,.836,'344353' if hot else '772330'),(.051,.704,'e2e4d4' if hot else 'ba3843')]:
        ring=[f(x+k*r*cos(i*2*pi/n),y+k*r*sin(i*2*pi/n),z) for i in range(n)]
        if prev:
            for i,p in enumerate(ring):
                m.face([prev[i-1],prev[i],p,ring[i-1]],c,'body',(0,0,1))
        prev=ring
    m.face(ring,'b9c5cd' if hot else '96293c','body',(0,0,1))
    for z,k,c,g in [(.055,.686,'fff5d2' if hot else 'ff3236',group),
                    (.058,.493,'ffffff' if hot else 'ff8671',group)]:
        m.face([f(x+k*r*cos(i*2*pi/n),y+k*r*sin(i*2*pi/n),z) for i in range(n)],c,g,(0,0,1))
    m.disc(f(x-r*.231,y+r*.448,.059),(0,.175,1),r*.117,'edfaff',n=6)


class Cab:
    def __init__(self,m,key,root,end):
        self.m,self.k,self.root,self.end=m,key,root,end
        self.p=_fair(PROFILE[key])
        self.arms=[]
        self.u=MODELS[key]
        self._shell()
        self._operator()
        self._coupling()
    def f(self,x,y,extra=0):
        d,c=interp(self.p,y)
        return (x,y,self.end-d-c*(x/1.25)**2+extra)
    def _shell(self):
        m,root=self.m,self.root
        # A continuous shoulder shrinks into the roof ellipse. The side
        # transition in the final .2m is lofted independently of plan radius.
        ys=sorted(set([.89,.91,1.00,1.85,2.435]+[v[0] for v in self.p]+[v[0] for v in ARCH]+[v[0] for v in self.u['bands']]))
        zlim=self.end-({'cs2':1.59,'nc1':1.12,'hf1':1.645}[self.k])
        curves={'cs2':(.112,.17,.268),'nc1':(.132,.197,.316),'hf1':(.117,.204,.364)}[self.k]
        self.zlim=zlim
        def section(y,s):
            w=interp(ARCH,y)[0]
            width=w*(.984 if self.k=='hf1' else .986)
            if y<.89: width*=.92+.08*(y-.395)/.495
            x1=width*.875
            t=self.f(s*x1,y)[2]
            line=[(s*min(w,1.296),y,root if y>=.89 else self.end-1.88),
                  (s*w,y,zlim if y>=.89 else self.end-1.727),
                  (s*width,y,t-curves[-1]),
                  (s*(width*.986),y,t-curves[1]),
                  (s*(width*.951),y,t-curves[0]),
                  (s*(width*.917),y,t-.053)]
            # Full-width sides at the body joint, including the skirt.
            if y>=.89:line[0]=(w*s,y,root)
            if t-curves[-1]<line[1][2]:line[1]=(line[1][0],y,(line[0][2]+t-curves[-1])*.5)
            line += [self.f(s*x1*j/13,y) for j in range(13,-1,-1)]
            return line
        self.section=section
        for s in (-1,1):
            for y,Y in zip(ys,ys[1:]):
                a,b=section(y,s),section(Y,s)
                band=next((c for h,c in self.u['bands'] if h>=Y),W)
                for i in range(len(a)-1):
                    c=band if i==0 and y>=.91 else W
                    if y>=3.54 and i<2:c='d1dadd'
                    if y<.91:
                        c=({'cs2':'4b545a','nc1':'e9edf1','hf1':'e9edf1'}[self.k] if Y<.91 else '47525a')
                    # A genuine cutout for the automatic coupler.
                    if y<.89 and i>=15:continue
                    m.face([a[i],b[i],b[i+1],a[i+1]],c,normal=(s,.2,1))
                if y<.89:
                    m.face([a[15],b[15],(b[15][0],Y,self.end-1.68),(a[15][0],y,self.end-1.68)],DARK,normal=(-s,0,0))
        # Top of the coupling bay, rubber bottom folds and central recess.
        m.box(-.56,.402,self.end-1.679,.56,.885,self.end-1.657,SOOT)
        m.box(-.425,.852,self.end-1.78,.425,.89,self.end-.427,DARK)
    def surf(self,rows,c,offset,segments=8,g='body',s=1):
        # Paint a contoured panel following the actual slope of the shell.
        for (y,x,X),(v,u,U) in zip(rows,rows[1:]):
            limits=[y]+[q[0] for q in self.p if y<q[0]<v]+[v]
            def section(h):
                t=(h-y)/(v-y)
                l=x+(u-x)*t
                r=X+(U-X)*t
                return [self.f(s*(l+(r-l)*i/segments),h,offset) for i in range(segments+1)]
            for h,H in zip(limits,limits[1:]):
                a,b=section(h),section(H)
                for q in range(segments):
                    self.m.face([a[q],a[q+1],b[q+1],b[q]],c,g,(0,0,1))
    def mask(self,rows,c,offset,n=12):
        self.surf([(h,-w,w) for h,w in rows],c,offset,n)
    def sign(self,x,y,w,h,string,fg,bg,g='light',font='bold',depth=.038):
        # Four corners rest above the outside glass. Avoid back-facing glyphs.
        self.m.label([self.f(x+t*w/2,y+r*h/2,depth) for t,r in ((-1,1),(-1,-1),(1,-1),(1,1))],
                     string,fg,bg,g,font)
    def _operator(self):
        m,root,lim=self.m,self.root,self.zlim
        is_cs=self.k=='cs2'
        door=root+(.38 if is_cs else .444)
        dh=2.063 if is_cs else 2.18
        width=.631 if is_cs else .697
        for s in (-1,1):
            def line(z1,y1,z2,y2,paint,x=1.426):
                m.face(side(s,(z1+z2)/2,(y1+y2)/2,z2-z1,y2-y1,x),paint)
            def pane(z,y,w,H,R,x,c):
                m.face([(s*x,b,a) for a,b in rounded(z,y,w,H,R)],c,normal=(s,0,0))
            # Slightly recessed door seam, rubber window gasket and sliding
            # vent. The burgundy Changsha stripe sweeps down the cab flank.
            if is_cs:
                for z,t in [(root,root+.25),(root+.25,lim)]:
                    line(z,1.34,t,1.556,W,1.422)
                for i in range(10):
                    def station(j):
                        u=j/10
                        return root+(lim-root)*u,1.532-.171*u*u,1.392-.431*u*u
                    a,b,c=station(i)
                    A,B,C=station(i+1)
                    m.face([(s*1.425,y,z) for z,y in ((a,c),(A,C),(A,B),(a,b))],WINE,normal=(s,0,0))
                    m.face([(s*1.426,y,z) for z,y in ((a,c+.032),(A,C+.032),(A,C+.052),(a,c+.052))],W,normal=(s,0,0))
                # Follow the actual shoulder mesh as the red ribbon runs
                # down onto the anti-climber. Narrow ivory pinstripe inside.
                for i in range(9):
                    def curve(q,y):
                        p=self.section(y,s)
                        t=q/9
                        x=(1-t)*p[1][0]+t*p[2][0]+s*.007
                        z=(1-t)*p[1][2]+t*p[2][2]
                        return x,y,z
                    def edge(q):
                        t=q/9
                        return .958-.044*t,1.361-.426*t**1.16
                    l,h=edge(i)
                    L,H=edge(i+1)
                    m.face([curve(i,l),curve(i+1,L),curve(i+1,H),curve(i,h)],WINE,normal=(s,0,0))
                    if i<5:
                        m.face([(x+s*.002,y,z) for x,y,z in [
                            curve(i,l+.032),curve(i+1,L+.032),curve(i+1,L+.052-.004*(i+1)),
                            curve(i,l+.052-.004*i)]],W,normal=(s,0,0))
            for k in (-1,1):
                z=door+width*k/2
                line(z-.008,1.006,z+.008,1.006+dh,RIM,1.429)
                for j in (1.24,1.941,2.874):
                    m.box(s*1.426,j,z-.014,s*1.446,j+.075,z+.014,'94a3ad')
            for y in (1.01,1.006+dh):line(door-width/2,y,door+width/2,y+.014,RIM,1.429)
            for x,w,H,c in [(1.431,width-.068,1.042,RIM),(1.434,width-.108,1.,SOOT),(1.436,width-.15,.959,'24394b')]:
                pane(door,2.35,w,H,.052,x,c)
            pane(door,2.695,width-.167,.193,.028,1.439,'354f61')
            line(door-.18,2.593,door+.188,2.611,SOOT,1.441)
            for a in (-.022,.022):
                line(door-.212+a,2.055,door-.204+a,2.751,'587181',1.441)
            m.box(s*1.432,1.582,door-.254,s*1.443,1.674,door-.15,'6f7b86')
            m.box(s*1.445,1.632,door-.24,s*1.46,1.653,door-.118,BONE)
            m.box(s*1.354,.867,door-width/2,s*1.462,.906,door+width/2,'78858c')
            for i in range(3):
                z=door+width/2-.105
                line(z,1.109+.043*i,z+.057,1.119+.043*i,'667889',1.437)
            line(door-width/2+.035,1.022,door+width/2-.035,1.044,'c0c8ce',1.435)
            if not is_cs:
                # Small convex cab side camera fairing and telltale.
                m.box(1.416*s,3.028,lim+.128,1.487*s,3.112,lim+.321,'c8d0d8')
                m.box(1.424*s,3.036,lim+.125,1.481*s,3.095,lim+.145,RIM)
                m.disc((s*1.454,3.066,lim+.123),(0,0,-1),.018,INK,n=8)
                line(door-.044,3.105,door+.044,3.154,INK,1.427)
                line(door-.033,3.118,door+.033,3.141,'f8c25d',1.431)
            if lim-root>1.125:
                a=door+width/2+.055
                b=lim+.024
                for x,d,c in [(1.427,.0,SOOT),(1.432,.029,'2a4359')]:
                    pane((a+b)/2,2.344,b-a-2*d,1.028-2*d,.047,x,c)
            m.label(side(s,door-.056 if is_cs else door,1.143 if is_cs else 1.207,.351 if is_cs else .423,.097,1.433),self.u['number'],'29343e',W,font='din')
    def _coupling(self):
        m,z=self.m,self.end
        # Central coupling body with electric sockets, mating cone and hose.
        m.box(-.275,.48,z-1.669,.275,.805,z-.928,DARK)
        m.rod((0,.652,z-1.03),(0,.652,z-.24),.111,'505e69',n=10)
        m.box(-.244,.536,z-.307,.244,.76,z-.097,'69757d')
        m.box(-.138,.747,z-.341,.139,.808,z-.113,'454d54')
        m.box(-.179,.477,z-.288,.179,.53,z-.128,RIM)
        for s in (-1,1):
            m.rod((.086*s,.646,z-.104),(.086*s,.646,z-.08),.08,'8c999d',n=10)
            m.disc((.086*s,.646,z-.078),(0,0,1),.063,SOOT,n=10)
            if s>0:m.rod((.086,.646,z-.078),(.086,.646,z-.008),.043,BONE,n=10)
            for y in (.505,.784):
                for j in range(3):
                    m.disc((s*(.021+j*.038),y,z-.109 if y>.6 else z-.124),(0,0,1),.011,'89929b',n=6)
            m.rod((.206*s,.552,z-.272),(.273*s,.389,z-.527),.023,SOOT,n=6)
            m.rod((.273*s,.389,z-.527),(.297*s,.561,z-.84),.023,SOOT,n=6)
            for j in range(4):
                y=.531+j*.072
                a,b=1.214,.658
                m.face([self.f(s*x,h,.024) for x,h in ((a,y),(b,y),(b,y+.061),(a,y+.061))],RIM,normal=(0,0,1))
                m.face([self.f(s*x,h,.044) for x,h in ((a,y+.044),(b,y+.044),(b,y+.061),(a,y+.061))],'69727d',normal=(0,0,1))
    def glass(self,bot,top,low_width,high_width):
        # Recessed windscreen with a projecting seal, sky reflected softly
        # on the pane and driver's dark console just visible at the base.
        for j,c in enumerate(('080f15','405260')):
            lo=bot+j*.023
            hi=top-j*.023
            a,b=low_width-.022*j,high_width-.022*j
            self.mask([(lo,a-.062),(lo+.02,a-.033),(lo+.062,a),
                       (hi-.06,b),(hi-.021,b-.019),(hi,b-.065)],c,.022+j*.006,10)
    def blade(self,*points):
        self.arms.append(points)
    def bulb(self,x,y,r,group):
        _projector(self.m,self.f,x,y,r,group)
    def route(self,y,w):
        self.mask([(y-.119,w+.051),(y+.094,w+.051),(y+.12,w+.014)],'0b1118',.032,10)
        text=self.u['dest']
        self.sign(-w+.117,y,.127,.163,self.u['line'],'ff9031','0b1118',font='din',depth=.048)
        self.sign(.091,y,.177*len(text),.167,text,'ffb049','0b1118',depth=.055)
    def changsha(self):
        # Boxy nose apron with a tall rearward swept windscreen, diagonal
        # twin round lamps in light-coloured trapezoidal inserts.
        self.mask([(1.165,.27),(1.181,.54),(1.228,.827),(1.324,1.055),
                   (1.447,1.187),(1.58,1.21),(2.342,1.2),(3.054,1.162),
                   (3.278,1.121),(3.439,1.015),(3.492,.911),(3.531,.753),
                   (3.557,.489),(3.562,.12)],'606b78',.008)
        self.mask([(1.27,.192),(1.292,.511),(1.36,.83),(1.429,1.019),
                   (1.51,1.13),(1.599,1.173),(3.065,1.124),(3.292,1.057),
                   (3.413,.99),(3.473,.855),(3.503,.622),(3.514,.319)],
                  '141d29',.016)
        self.glass(1.793,2.989,.891,.848)
        self.route(3.138,.603)
        for s in (-1,1):
            self.surf([(1.409,.829,.96),(1.439,.798,1.028),
                       (1.522,.797,1.107),(1.735,.84,1.096),
                       (1.79,.878,1.037)],BONE,.022,4,s=s)
            self.bulb(s*.966,1.652,.085,'headlight')
            self.bulb(s*.899,1.494,.047,'taillight')
            self.m.disc(self.f(s*.704,3.135,.039),(0,.4,1),.035,'546775',n=8)
            self.m.disc(self.f(s*.704,3.135,.044),(0,.4,1),.023,'202f38',n=8)
        self.blade(.068,1.576,-.537,2.316,-.201,.863)
        self.sign(0,1.415,.391,.1,self.u['number'],W,'141d29',g='body',font='din',depth=.031)
        self.sign(.0,1.053,.651,.113,'长沙地铁','4c5660',W,g='body',depth=.022)
        for s in (-1,1):
            self.surf([(.917,.63,1.167),(.946,.774,1.098),(.981,.943,.975)],WINE,.01,5,s=s)
    def nanchang(self):
        # Uninterrupted dark fascia, narrow top display and wide lower lamp
        # panel. The two white strokes of the front badge meet in a notch.
        self.mask([(1.115,.304),(1.128,.683),(1.162,.933),(1.231,1.044),
                   (1.318,1.099),(1.428,1.108),(2.837,1.091),
                   (3.144,1.063),(3.311,1.035),(3.407,.977),(3.481,.815),
                   (3.543,.58),(3.571,.19)],'0e1622',.012)
        self.mask([(1.202,.811),(1.267,1.005),(1.371,1.071),(1.772,1.071)],'192433',.017)
        self.glass(1.783,2.994,1.059,1.014)
        self.route(3.126,.631)
        for s in (-1,1):
            self.bulb(.803*s,1.487,.09,'headlight')
            self.bulb(.991*s,1.474,.044,'taillight')
            self.surf([(.554,.453,.769),(.644,.425,.754),(.804,.337,.752),
                       (.854,.258,.748),(.89,.0,.782)],DARK,.014,5,s=s)
        self.blade(-.062,1.725,-.742,2.356,-.125,.962)
        self.surf([(1.36,-.236,.236),(1.551,-.236,.236)],SCARLET,.026,4)
        self.surf([(1.393,-.186,-.116),(1.463,-.087,-.023),(1.499,-.036,-.002)],'fffffa',.032,3)
        self.surf([(1.4,-.048,.037),(1.464,.034,.119),(1.508,.099,.17)],'fffffa',.032,3)
        self.surf([(1.428,-.054,.015),(1.456,-.086,.067),(1.483,-.067,.034),(1.499,-.031,-.002)],'fffffa',.034,2)
        self.surf([(.919,-.42,.42),(1.019,-.42,.42)],DARK,.019,4)
        self.sign(.0,.972,.346,.096,self.u['number'],'fb523b',DARK,font='din',depth=.032)
    def hefei(self):
        self.mask([(1.608,.18),(1.628,.432),(1.692,.651),(1.797,.83),
                   (1.964,.977),(2.168,1.057),(2.414,1.074),(2.945,1.053),
                   (3.22,.992),(3.343,.924),(3.445,.773),(3.507,.524),
                   (3.531,.242)],'101b28',.013)
        # Concave red cheek ribbons fork round the windscreen.
        for s in (-1,1):
            self.surf([(1.679,.623,.628),(1.82,.844,.956),(1.95,.959,1.095),
                       (2.135,1.034,1.169),(2.384,1.056,1.195),(2.976,1.045,1.14),
                       (3.202,.977,1.051),(3.319,.917,.939),(3.344,.911,.911)],
                      VERMILION,.018,4,s=s)
            self.surf([(1.034,.719,.949),(1.073,.755,1.222),(1.14,.834,1.222),(1.407,1.071,1.222),
                       (1.58,1.177,1.222)],VERMILION,.011,5,s=s)
            self.surf([(1.066,.683,.946),(1.106,.633,1.064),(1.217,.629,1.164),
                       (1.302,.713,1.203),(1.352,.872,1.203),(1.506,.986,1.187),
                       (1.566,1.062,1.173)],SOOT,.021,5,s=s)
            self.surf([(1.115,.708,.922),(1.162,.664,1.043),(1.262,.676,1.137),
                       (1.29,.875,1.152),(1.364,.943,1.156),(1.503,1.026,1.13)],
                      'b8c0c7',.029,5,s=s)
            self.bulb(s*.751,1.218,.068,'taillight')
            self.bulb(s*1.031,1.336,.107,'headlight')
        self.glass(1.993,3.031,.891,.825)
        self.route(3.166,.541)
        self.blade(-.062,1.815,.487,2.456,.448,.763)
        self.sign(0,1.027,.392,.127,self.u['number'],RIM,W,g='body',font='din',depth=.02)
        # Nested arch monogram in relief.
        for q in (0,.043):
            y=1.259+q*.34
            r=.133-q
            for s in (-1,1):
                self.surf([(y,r-.029,r),(1.396,r-.029,r)],VERMILION,.019,2,s=s)
            for i in range(12):
                def point(j,t):
                    return self.f((r-t)*cos(j*pi/12),1.396+(r-t)*sin(j*pi/12),.019)
                self.m.face([point(i,0),point(i+1,0),point(i+1,.029),point(i,.029)],VERMILION,normal=(0,0,1))
        self.surf([(1.264,-.046,.046),(1.383,-.046,.046)],VERMILION,.019,2)
        for s in (-1,1):
            # Continue the side stripe over the tapered moulding.
            def wrap(i,y):
                x,y,z=self.section(y,s)[i]
                return x+s*.012,y,z+(.019 if i>1 else -.001)
            self.m.face([wrap(1,1.451),wrap(2,1.414),wrap(2,1.49),wrap(1,1.544)],VERMILION,normal=(s,0,0))
            # A swept return wraps the red lamp surround onto the cheek.
            for n in range(2,6):
                def trace(i,high):
                    y=[0,0,1.49,1.517,1.551,1.581,1.58][i] if high else [0,0,1.414,1.275,1.167,1.108,1.069][i]
                    if i==6: return self.f(s*1.222,y,.011)
                    return wrap(i,y)
                self.m.face([trace(n,0),trace(n+1,0),trace(n+1,1),trace(n,1)],VERMILION,normal=(s,0,1))

def desk(key):
    return {'cs2':1.246,'nc1':1.312,'hf1':1.431}[key],0.

def front(m,key,root,end):
    bot,top,bw,tw={'cs2':(1.793,2.989,.891,.848),
                   'nc1':(1.783,2.994,1.059,1.014),
                   'hf1':(1.993,3.031,.891,.825)}[key]
    screens=[_sash(bot+.061,top-.06,-bw+.055,bw-.055,-tw+.055,tw-.055,.073)]
    if key=='cs2':
        vents=[_sash(1.884,2.816,.149,.611,rad=.044)]
    else:
        vents=[_sash(1.884,2.816,.179,.709,rad=.044)]
        vents.append(_sash(1.878,2.808,.892,1.354 if key=='nc1' else 1.251,rad=.047))
    with _apertures(m,root,screens,vents):
        cab=Cab(m,key,root,end)
        {'cs2':cab.changsha,'nc1':cab.nanchang,'hf1':cab.hefei}[key]()
        _shell_liner(m,root,cab.f,screens,vents,desk(key)[0])
    _complete(m,root,cab.f,screens,vents,cab.arms)
