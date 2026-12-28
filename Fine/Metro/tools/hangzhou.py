"""Puzhen PM0G in Hangzhou and the PM179 airport express."""
from math import sin, cos, pi, sqrt, copysign
from coaches import side, rounded

WHITE, PINK, INK = 'eef0ed','d22041','121c24'
SEA, AQUA, SKY='2267a4','1fb2b7','85cfe1'
GLASS,GLINT,SEAL='243c49','436172','0d151b'
SILL,ALLOY,STEEL='424b56','c0ccd2','76848d'
MODELS={
 'hz1':dict(city='杭州',line='1',model='PM0G',train='B',doors=4,
            head=20.75,mid=19.52,nose=2.65,
            bands=[(1.477,WHITE),(1.78,PINK),(2.88,INK),(3.09,WHITE)],
            door='bands',accent=PINK,seat='a8b9c0',number='01016',
            dest='湘湖',start='萧山国际机场',
            via=['下沙江滨','客运中心','火车东站','武林广场','龙翔桥','城站'],
            consist='HPMMPT',note='红白笑脸 · 花生形双圆灯组',
            sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-341-T.html',
                     'https://hznews.hangzhou.com.cn/chengshi/content/2011-04/15/content_3692966_3.htm',
                     'https://www.china-emu.cn/UrbanRails/Line/330101/']),
 'hz19':dict(city='杭州',line='19',model='PM179',train='A',doors=5,
             head=25.21,mid=22.8,nose=3.29,
             bands=[(1.074,WHITE),(1.219,SEA),(1.397,AQUA),(1.555,SKY),(1.841,WHITE),(2.864,INK),(3.09,WHITE)],
             door=INK,accent='168e9f',seat='77bada',number='19019',
             dest='永盛路',start='火车西站',
             via=['创景路','沈塘桥','西湖文化广场','火车东站（东广场）','御道','萧山国际机场'],
             consist='HPMMPT',note='机场轨道快线 · 钱塘潮三色带',
             sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-408-T.html',
                      'https://hwyst.hangzhou.com.cn/xwfb/content/2022-09/19/content_8357140.htm',
                      'https://www.china-emu.cn/UrbanRails/Line/330119/'])
}

# Shared between the two Jiangnan front modules. The skin and its decals are
# trimmed against one developed aperture, then the surviving skin is lined.
from contextlib import contextmanager
from aperture import planes,split
_METAL='a7acb0@metal'
_HIDE='282828@leather'
_RUBBER='181e22@rubber'

def desk(key):
    return (1.23 if key=='hz1' else 1.31),0.

def _fair(rows,keep=lambda a,b:False):
    """Insert shape-preserving cubic midpoints, retaining original paint cuts."""
    def m(i,j):
        y,a=rows[i][0],rows[i][j]
        Y,b=rows[i+1][0],rows[i+1][j]
        return (b-a)/(Y-y)
    def slope(i,j):
        if not i:return m(i,j)
        if i==len(rows)-1:return m(i-1,j)
        a,b=m(i-1,j),m(i,j)
        return 0 if a*b<=0 else 2*a*b/(a+b)
    out=[]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        out.append(a)
        h=b[0]-a[0]
        if keep(a,b):continue
        out.append(((a[0]+b[0])*.5,)+tuple(
            (a[j]+b[j])*.5+h*(slope(i,j)-slope(i+1,j))*.125 for j in range(1,len(a))))
    return out+[rows[-1]]

def _sash(z,y,w,h,r=.052):
    return [(z+dx*(w/2-r)+r*cos(a*pi/2),y+dy*(h/2-r)+r*sin(a*pi/2))
            for i,(dx,dy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for a in (i,i+.333333,i+.666667,i+1)]

def _mirror(rows):
    side=[(w,y) for y,w in rows]
    return side+[(-x,y) for x,y in reversed(side)]

@contextmanager
def _liner(m,root,profile,windows,pane):
    """Match all exterior layers to front and side glass using convex clipping.
    Positions are clipped in XY at the nose and ZY along both driver doors.
    """
    face=m.face
    def prepare(loop):
        xs,ys=zip(*loop)
        return min(xs),max(xs),min(ys),max(ys),planes(loop)
    front=[prepare(_mirror(profile))]
    sides=[prepare(loop) for loop in windows]
    def lay(points,c,g='body',normal=None,uv=None):
        pts=list(points)
        shell=g=='shell'
        if not shell and (g!='body' or not c or uv is not None):
            return face(pts,c,g,normal,uv)
        if shell:g='body'
        side=all(abs(p[0])>1.36 for p in pts) and (max(p[0] for p in pts)-min(p[0] for p in pts)<.014)
        s=1 if pts[0][0]>0 else -1
        def map_pt(p):
            x,y,z=p
            return (z-root,y,x) if side else p
        def unmap(p):
            a,y,b=p
            return (b,y,a+root) if side else p
        def inside(p):
            x,y,z=p
            return x*.975,y,max(root,z-.031*(1-(abs(x)/1.42)**5))
        def place(ps):
            if len(ps)<3:return
            face(ps,c,g,normal)
            if shell and max(p[1] for p in ps)>.97 and min(p[1] for p in ps)<3.322:
                paint='374653' if not side else '6f8089' if sum(p[1] for p in ps)/len(ps)<1.8 else '414e5c'
                # Reverse the winding of the exterior skin for the cab lining.
                face([inside(p) for p in ps],paint,'interior',tuple(-n for n in normal))
        if min(p[1] for p in pts)>3.18 or max(p[1] for p in pts)<1.72:
            return place(pts)
        local=list(map(map_pt,pts))
        xs,ys,_=zip(*local)
        parts=[local]
        for l,r,b,t,edges in sides if side else front:
            if max(xs)<=l or min(xs)>=r or max(ys)<=b or min(ys)>=t:continue
            remaining=[]
            for poly in parts:
                out,inner=split(poly,edges)
                remaining.extend(v for v in out if len(v)>=3)
                if c==pane and len(inner)>=3:
                    q=list(map(unmap,inner))
                    n=(s,0,0) if side else (0,0,1)
                    face(q,'20435768' if side else '1b374c52','glass',n)
                    face([(x-(s*.007 if side else 0),y,z-(0 if side else .007)) for x,y,z in q],
                          '7ea4ba28','glass',tuple(-j for j in n))
            parts=remaining
        for poly in parts:
            place(list(map(unmap,poly)))
    m.face=lay
    try:yield
    finally:
        if getattr(face,'__self__',None) is m: del m.face
        else:m.face=face

def _cab_trim(m,base,tip,key,profile,windows,surface,offset):
    # Black ceramic edging, moulded returns and an interior windscreen reveal.
    def loop(a,b,color,group,normal):
        for i in range(len(a)):
            m.face([a[i-1],a[i],b[i],b[i-1]],color,group,normal)
    ring=_mirror(profile)
    front=[surface(x,y,.0) for x,y in ring]
    inner=[surface(x,y,-.078) for x,y in ring]
    outer=[surface(x*1.028,2.42+(y-2.42)*1.047,.002) for x,y in ring]
    back=[surface(x*1.026,2.42+(y-2.42)*1.042,-.082) for x,y in ring]
    loop(front,outer,'0e161f','body',(0,0,1))
    for j in range(len(ring)):
        x,y=ring[j]
        m.face([front[j-1],front[j],inner[j],inner[j-1]],'2b3945','interior',(-x,2.42-y,0))
    loop(inner,back,_RUBBER,'interior',(0,0,-1))
    for s in (-1,1):
        for window in windows:
            C=sum(z for z,y in window)/len(window)
            H=sum(y for z,y in window)/len(window)
            a=[(s*1.432,y,base+z) for z,y in window]
            b=[(s*1.368,y,base+z) for z,y in window]
            c=[(s*1.356,H+(y-H)*1.061,base+C+(z-C)*1.12) for z,y in window]
            for i,(z,y) in enumerate(window):
                m.face([a[i-1],a[i],b[i],b[i-1]],'26333d','interior',(0,H-y,C-z))
            loop(b,c,'182432','interior',(-s,0,0))
        # Cabin handles, hinges, padded elbow rest and a metallic latch.
        m.box(s*1.26,1.688,base+.195,s*1.38,1.743,base+.799,_HIDE,'interior')
        m.rod((s*1.302,1.274,base+.17),(s*1.302,1.644,base+.17),.018,_METAL,'interior',8)
        for y in (1.274,1.644):
            m.rod((s*1.302,y,base+.17),(s*1.386,y,base+.17),.014,_METAL,'interior',6)
        m.box(s*1.35,1.505,base+.685,s*1.381,1.642,base+.803,'162634','interior')
        m.box(s*1.324,1.57,base+.621,s*1.35,1.606,base+.75,_METAL,'interior')
        m.box(s*1.311,2.989,base,s*1.38,3.159,base+.852,'62737e','interior')
        m.box(s*1.235,3.08,base,s*1.328,3.167,base+.852,'b0b9c1','interior')
    # Cantilevered overhead panel with slotted demister returns.
    limit=min(offset+.20,min(surface(0,3.13,0)[2]-base-.13,1.455))
    m.box(-1.02,3.19,base,1.02,3.224,base+limit,'b2bfc4','interior')
    for s in (-1,1):
        m.box(s*.456,3.171,base+.24,s*.835,3.191,base+.56,'808b91','interior')
        for j in range(5):
            z=base+.285+j*.054
            m.box(s*.492,3.168,z,s*.79,3.172,z+.027,'22313d','interior')
    m.box(-.377,3.177,base+.203,.377,3.192,base+.408,'d1d9da','interior')
    m.box(-.312,3.175,base+.259,.312,3.178,base+.353,'fcf8e7','light')
    # A continuous padded brow meets the demister shelf below the front window.
    deck=profile[0][0]-.086
    reach=base+offset+.298
    def shelf(x,t,h=0.):
        z=surface(x,deck,-.13)[2]
        return x,1.679+t*(deck-1.679)+h,reach+t*(z-reach)
    for i in range(-10,10):
        l,r=i*.101,(i+1)*.101
        a,b,c,d=shelf(l,0),shelf(r,0),shelf(r,1),shelf(l,1)
        m.face([a,b,c,d],_HIDE,'interior',(0,1,0))
        m.face([d,c,surface(r,deck+.025,-.045),surface(l,deck+.025,-.045)],
               '273039','interior',(0,1,0))
        m.face([a,b,(r,1.05,reach),(l,1.05,reach)],'26303c','interior',(0,0,-1))
    for side in (-1,1):
        # Raised vent rails, seven elongated nozzles and a low sun-blind housing.
        for j in range(7):
            a=side*(.138+.103*j)
            b=side*(.213+.103*j)
            for h,t,C in [(.006,.059,'414b55'),(.009,.032,'0e151c')]:
                m.face([shelf(x,.793+u,h) for x,u in ((a,-t),(a,t),(b,t),(b,-t))],
                       C,'interior',(0,1,0))
    blind_y=min(3.163,profile[-1][0]+.104)
    blind_z=surface(.624,blind_y,-.299 if key=='hz19' else -.164)[2]
    m.box(-.68,blind_y-.041,blind_z-.056,.68,blind_y+.058,blind_z+.046,'26303b','interior')
    m.rod((-.657,blind_y-.043,blind_z),(.657,blind_y-.043,blind_z),.014,'7d8b98','interior',8)
    for s in (-1,1):
        m.box(s*.665,blind_y-.06,blind_z-.059,s*.71,blind_y+.064,blind_z+.051,_METAL,'interior')
    # Padded footwell extending under the console; ends where the nose sweeps away.
    m.box(-.982,.964,base+offset+.15,.982,1.0,base+offset+.387,_RUBBER,'interior')

# Sections from the pilot up through the roof. Distance of the front from
# the coupling plane; extra setback at the cheek where it joins the side.
LOCAL=[(.407,.632,.48),(.58,.55,.52),(.82,.515,.56),(.91,.484,.592),
       (1.067,.402,.659),(1.226,.363,.698),(1.477,.35,.733),(1.78,.369,.729),
       (1.964,.396,.739),(2.34,.47,.717),(2.88,.61,.681),(3.09,.685,.661),
       (3.175,.723,.63),(3.322,.827,.567),(3.454,.988,.456),
       (3.54,1.132,.343),(3.582,1.249,.24),(3.608,1.367,.129),(3.616,1.496,0.)]
EXPRESS=[(.407,.962,.757),(.58,.821,.92),(.82,.648,1.109),(.91,.563,1.19),
         (1.074,.433,1.334),(1.219,.376,1.4),(1.397,.366,1.46),(1.555,.39,1.486),
         (1.69,.436,1.512),(1.841,.507,1.526),(2.05,.64,1.479),
         (2.33,.84,1.411),(2.627,1.066,1.348),(2.864,1.268,1.284),
         (3.09,1.468,1.169),(3.175,1.551,1.134),(3.322,1.739,1.035),
         (3.454,1.932,.897),(3.54,2.145,.712),(3.582,2.388,.478),
         (3.608,2.661,.231),(3.616,2.892,0.)]
ARCH={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}
DIVS=[0,.117,.236,.344,.45,.552,.642,.727,.797,.861,.911,.951,.98,.994,.999,1.]

def section(row,u,end,fast):
    y,d,w=row[:3]
    width=row[3]
    t=abs(u)
    # The local has a rather flat central pane and rounded edges. The PM179
    # curves in plan from the centre and has a distinctly deeper rake.
    contour=(1-sqrt(max(0,1-t*t)))*(1 if fast else .82+.18*t*t)
    if fast: contour=.71*contour+.29*t*t
    return (width*u,y,end-d-w*contour)

def front(m,key,root,end):
    info=MODELS[key]
    fast=key=='hz19'
    # Densify the leading curve without disturbing the swept livery junctions.
    rows=_fair([(*r,ARCH.get(r[0],1.42)) for r in (EXPRESS if fast else LOCAL)],
               lambda a,b: (fast and 1.074<=a[0]<1.555) or a[0]>=3.54 or b[0]-a[0]<.157)
    def P(u,y,lift=.0):
        k=next((i for i,r in enumerate(rows) if r[0]>=y),len(rows)-1)
        low,hi=rows[max(0,k-1)],rows[k]
        if low==hi: low=rows[0]; hi=rows[1]
        t=(y-low[0])/(hi[0]-low[0])
        # Sample the same surface as the body mesh, including its flat facets.
        u0=abs(u)
        j=next((i for i,a in enumerate(DIVS[1:]) if a>=u0),len(DIVS)-2)
        a,b=DIVS[j:j+2]
        v=(u0-a)/(b-a)
        def interp(r):
            x,_,z=section(r,a,end,fast)
            X,_,Z=section(r,b,end,fast)
            return x+(X-x)*v,z+(Z-z)*v
        x,z=interp(low)
        X,Z=interp(hi)
        return (copysign(x+(X-x)*t,u)+u*lift*.46,y,z+(Z-z)*t+lift)
    P.cuts=[r[0] for r in rows]
    profile=([(1.887,.169),(1.951,.573),(2.092,.871),(2.28,1.046),(2.601,1.143),
              (2.884,1.143),(3.032,1.068),(3.102,.94),(3.109,.758)] if fast else
             [(1.761,.292),(1.837,.546),(1.939,.737),(2.09,.933),(2.279,1.071),
              (2.548,1.215),(2.833,1.205),(2.906,1.125),(2.938,1.023)])
    windows=[_sash(.573 if fast else .586,2.352,.477,.693,.048)]
    if fast:windows.append([(1.002,2.016),(1.094,2.016),(1.022,2.222),(1.002,2.222)])
    else:windows.append([(1.083,2.016),(1.422,2.016),(1.317,2.735),(1.265,2.774),(1.083,2.774)])
    with _liner(m,root,profile,windows,GLASS):
        for s in (-1,1):
            for low,high in zip(rows,rows[1:]):
                y=(low[0]+high[0])*.5
                c=next((c for top,c in info['bands'] if top>=y),WHITE)
                if y<.91: c=SILL
                if y>3.54: c='cbd3d8'
                a,b=section(low,s,end,fast),section(high,s,end,fast)
                m.face([(a[0],a[1],root),a,b,(b[0],b[1],root)],c,'shell',normal=(s,max(0,y-3.09),0))
                for u,v in zip(DIVS,DIVS[1:]):
                    front_color=c
                    if y>.91:
                        if y>3.54: front_color='cbd3d8'
                        elif y>1.78: front_color=WHITE
                        elif not fast: front_color=WHITE
                    def skin(a,b,A,B,col):
                        m.face([section(low,a*s,end,fast),section(low,b*s,end,fast),
                                section(high,B*s,end,fast),section(high,A*s,end,fast)],
                               col,'shell',normal=(s*u,y-1.91,1))
                    if fast and 1.074<y<1.555:
                        # Paint the Qiantang waves in the actual body panels.
                        boundaries={1.074:.284,1.219:.466,1.397:.592,1.555:.701}
                        a,b=boundaries[low[0]],boundaries[high[0]]
                        if b<=u or a>=v:
                            skin(u,v,u,v,WHITE if v<=a else c)
                        else:
                            def point(t,h):
                                return P(t*s,low[0]+h*(high[0]-low[0]))
                            def part(t):
                                return max(0,min(1,(t-a)/(b-a)))
                            left=[point(u,1)]
                            if u<a: left.extend([point(u,0),point(a,0)])
                            else: left.append(point(u,part(u)))
                            if v>b: left.append(point(b,1))
                            else: left.extend([point(v,part(v)),point(v,1)])
                            right=[point(max(a,u),0),point(v,0),point(v,part(v))]
                            if v>b: right.append(point(b,1))
                            if u>a: right.append(point(u,part(u)))
                            m.face(left,WHITE,'shell',normal=(s*u,0,1))
                            m.face(right,c,'shell',normal=(s*u,0,1))
                    else:
                        skin(u,v,u,v,front_color)
        # Undertray stays clear of the leading wheel set.
        for a,b in zip(DIVS,DIVS[1:]):
            for s in (-1,1):
                A=section(rows[0],a*s,end,fast)
                B=section(rows[0],b*s,end,fast)
                m.face([A,B,(B[0],.407,end-1.94),(A[0],.407,end-1.94)],SILL,normal=(0,-1,0))
        cheeks(m,root,end,fast,info,P)
        glazing(m,P,info,fast)
    _cab_trim(m,root,end,key,profile,windows,lambda x,y,d:P(x/1.43564,y,.036+d),desk(key)[0])
    for s in (-1,1):wiper(m,P,s,fast)
    lights(m,P,fast)
    pilot(m,P,end,fast)

def patch(m,P,s,rows,paint,lift,group='body'):
    # (y, inner, outer) half sections draped across the moulded front.
    for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
        cuts=[y]+[h for h in P.cuts if y<h<Y]+[Y]
        for a,b in zip(cuts,cuts[1:]):
            def layer(h):
                t=(h-y)/(Y-y)
                left,right=l+(L-l)*t,r+(R-r)*t
                return [left]+[u for u in DIVS if left<u<right]+[right]
            low,high=layer(a),layer(b)
            i=j=0
            while i<len(low)-1 or j<len(high)-1:
                q=[P(s*low[i],a,lift)]
                if j==len(high)-1 or (i<len(low)-1 and low[i+1]<=high[j+1]):
                    i+=1
                    q.extend([P(s*low[i],a,lift),P(s*high[j],b,lift)])
                else:
                    q.extend([P(s*high[j+1],b,lift),P(s*high[j],b,lift)])
                    j+=1
                m.face(q,paint,group,(s*l,0,1))

def cheeks(m,root,end,fast,info,P):
    for s in (-1,1):
        if not fast:
            # The red line terminates in an upswept wedge at the lamp.
            patch(m,P,s,[(1.477,.991,1),(1.59,.928,1),(1.78,.858,1),
                         (1.923,.908,1),(2.061,.962,1),(2.18,.998,1)],PINK,.013)
            patch(m,P,s,[(2.18,.998,1),(2.399,.96,1),(2.88,.967,1)],INK,.012)
        z=root+(.573 if fast else .586)
        w=.768 if fast else .737
        def flat(z,y,w,h,c,x):
            m.face(side(s,z,y,w,h,x),c,normal=(s,0,0))
        # Recessed cab door, full-length shut lines, individual window seals.
        for d in (-1,1):
            flat(z+d*w*.5,2.031,.019,2.014,SILL,1.425)
        flat(z,3.036,w,.019,SILL,1.425)
        flat(z,1.022,w,.017,SILL,1.425)
        for x,ww,hh,c in [(1.43,.62,.85,SEAL),(1.434,.564,.796,GLINT),(1.437,.53,.757,GLASS)]:
            m.face([(s*x,Y,Z) for Z,Y in rounded(z,2.352,ww,hh,.071)],c,normal=(s,0,0))
        flat(z,2.659,.493,.023,GLINT,1.439)
        flat(z,2.16,.531,.036,SEAL,1.44)
        flat(z+.261,1.848,.095,.122,SILL,1.432)
        flat(z+.267,1.858,.067,.061,ALLOY,1.438)
        m.box(1.434*s,1.831,z+.125,1.459*s,1.858,z+.26,STEEL)
        for Y in (1.158,1.916,2.941):
            m.box(s*1.423,Y-.054,z-w*.5-.009,s*1.438,Y+.054,z-w*.5+.016,STEEL)
        flat(z,1.11,.445,.036,STEEL,1.432)
        # Small line disc on the cab side, clear of the waist bands.
        dot=1.69 if fast else 1.314
        m.disc((1.437*s,dot,z),(s,0,0),.101,info['accent'],n=14)
        m.label(side(s,z,dot,.128 if fast else .072,.12,1.442),info['line'],WHITE,info['accent'],font='din')
        # Perforated footstep and its two outriggers.
        for d in (-1,1):
            m.box(s*1.275,.71,z+d*.221-.028,s*1.453,.898,z+d*.221+.028,SILL)
        m.box(s*1.344,.69,z-.282,s*1.477,.736,z+.282,_METAL)
        for j in range(9):
            zz=z-.25+j*.058
            m.box(s*1.439,.736,zz,s*1.472,.742,zz+.033,SEAL)
        flat(z,.716,.505,.014,ALLOY,1.479)
        # Door status beacon above cab side.
        flat(z,3.068,.176,.04,SILL,1.425)
        flat(z,3.072,.118,.022,'e7a34c',1.428)
        # Fixed wrap-around sight glass ahead of the driver door.
        def window_sect(y0,y1,back,edge,x,c):
            def q(y):
                return [(s*x,y,root+back),(s*x,y,P(s,y)[2]+edge)]
            m.face(q(y0)+q(y1)[::-1],c,normal=(s,0,0))
        for lo,hi,back,edge,x,c in [(1.91,2.856,1.015,-.013,1.426,SEAL),
                                    (1.956,2.816,1.05,-.042,1.43,GLASS)]:
            if not fast:
                window_sect(lo,hi,back,edge,x,c)
            else:
                # PM179 cab tapers ahead of the side door.
                window_sect(lo,2.246,back-.077,edge,x,c)
        if not fast:
            flat(root+1.185,2.774,.229,.021,GLINT,1.437)

def glazing(m,P,info,fast):
    if fast:
        outline=[(1.65,.04),(1.677,.254),(1.764,.495),(1.957,.734),(2.258,.897),
                 (2.604,.971),(2.943,.987),(3.154,.955),(3.323,.91),(3.457,.8),
                 (3.506,.637),(3.524,.04)]
        edge=[(1.834,.03),(1.847,.168),(1.913,.428),(2.075,.676),
              (2.269,.776),(2.601,.85),(2.902,.85),(3.074,.794),
              (3.148,.707),(3.167,.542)]
        led_y=3.287
    else:
        outline=[(1.234,.032),(1.271,.275),(1.325,.414),(1.473,.582),
                 (1.695,.679),(1.993,.798),(2.236,.921),(2.436,.984),
                 (2.775,.997),(3.012,.978),(3.231,.938),(3.372,.867),
                 (3.458,.72),(3.485,.24)]
        edge=[(1.702,.044),(1.735,.269),(1.799,.433),(1.91,.581),
              (2.082,.714),(2.268,.816),(2.548,.897),(2.846,.892),
              (2.929,.841),(2.98,.762)]
        led_y=3.137
    for s in (-1,1):
        # Contrasting mask and the deep blue compound windscreen.
        patch(m,P,s,[(y,0,u) for y,u in outline],INK,.018)
        patch(m,P,s,[(y,u*.96,u) for y,u in outline[1:-1]],'303d45',.022)
        patch(m,P,s,[(y,0,u) for y,u in edge],GLASS,.034)
        patch(m,P,s,[(y,max(0,u-.031),u) for y,u in edge],SEAL,.043)
        patch(m,P,s,[(y,u*.89,max(u*.89,u-.035)) for y,u in edge[2:-1]],'304c5d',.039)
        if fast:
            patch(m,P,s,[(3.02,.41,.773),(3.07,.302,.749),(3.122,.05,.679)],'304d60',.052)
            patch(m,P,s,[(2.078,.52,.558),(2.184,.603,.687),(2.344,.672,.715)],'375769',.048)
        else:
            patch(m,P,s,[(2.753,.723,.841),(2.846,.63,.831),(2.925,.568,.786)],'385464',.044)
    # Red LED route and destination in the upper black visor.
    for u,v,text in [(-.57,-.23,info['number']),(-.126,.51,' '+info['dest']+' ')]:
        top=led_y+(.067 if fast else .098)
        bot=led_y-(.067 if fast else .098)
        # The express brow rakes sharply into the roof. Keep the original
        # lettering UVs but drape each panel over the leading fairing.
        uv=m.atlas.lettering(text,'ff5b43','0b1016','din' if u<-.2 else 'bold')
        steps=7 if u<-.2 else 12
        def node(i,j):
            r=i/steps
            h=top+(bot-top)*j
            t=u+(v-u)*r
            return P(t,h,.044),((1-r)*uv[0][0]+r*uv[2][0],(1-j)*uv[0][1]+j*uv[2][1])
        for i in range(steps):
            points,tex=zip(*(node(i+dx,j) for dx,j in ((0,0),(0,1),(1,1),(1,0))))
            m.face(points,None,'light',(0,0,1),uv=tex)
    crest(m,P,1.425 if fast else 1.505,fast)
    if fast:
        def badge(u,y):
            x,Y,z=P(0,y,.02)
            return (u,Y,z)
        m.label([badge(-.246,1.196),badge(-.246,1.112),badge(.246,1.112),badge(.246,1.196)],
                info['number'],INK,WHITE,font='din')

def wiper(m,P,s,fast):
    # Rubber, pivot and pantograph arm sit proud of the curved glass.
    start=1.921 if fast else 1.797
    base=P(.143*s,start,.069)
    m.disc(base,(.16*s,.51,1),.036,STEEL,n=9)
    m.disc(P(.143*s,start,.076),(.16*s,.51,1),.024,SEAL,n=9)
    m.disc(P(.143*s,start,.082),(.16*s,.51,1),.012,_METAL,n=9)
    m.disc(P(.5*s,start+.206,.091),(.19*s,.45,1),.023,SILL,n=9)
    def run(pts,r,col):
        for a,b in zip(pts,pts[1:]):
            m.rod(a,b,r,col,n=5)
    for d in (-.005,.015):
        pts=[P(s*a,b+d,.072) for a,b in [(.143,start),(.309,start+.075),(.5,start+.206)]]
        run(pts,.009,SEAL)
    blade=[P(s*a,b,.078) for a,b in [(.29,start+.037),(.476,start+.18),(.623,start+.32),(.704,start+.475)]]
    run(blade,.015,_RUBBER)
    run([P(s*a,b,.093) for a,b in [(.335,start+.072),(.477,start+.186),(.559,start+.251)]],.007,'505a62')

def crest(m,P,y,fast):
    lift=.078 if not fast else .034
    red='d90f2e'
    # Hangzhou's tunnel and white arches.
    def flat(x,h):
        _,Y,z=P(0,y+h,lift)
        return x,Y,z
    for j in range(14):
        a,b=pi*j/14,pi*(j+1)/14
        m.face([flat(cos(t)*r,.015+sin(t)*r)
                for t,r in [(a,.135),(a,.102),(b,.102),(b,.135)]],red,normal=(0,0,1))
    for s in (-1,1):
        for j in range(8):
            a,b=pi*j/8,pi*(j+1)/8
            m.face([flat(.041*s+cos(t)*r,-.016+sin(t)*r)
                    for t,r in [(a,.053),(a,.021),(b,.021),(b,.053)]],red,normal=(0,0,1))
        for l,r,b,t in [(.101,.135,-.047,.016),(.062,.094,-.056,-.014),
                        (0,.02,-.048,-.015),(0,.143,-.086,-.062)]:
            m.face([flat(s*x,v) for x,v in [(l,b),(r,b),(r,t),(l,t)]],red,normal=(0,0,1))

def lights(m,P,fast):
    def lens(u,y,r,s,lift,red=False):
        # Concentric lamp bezels, angled along the front cheek.
        for radius,offset,c,group in [(1.09,.002,SEAL,'body'),(.967,.007,_METAL,'body'),
                                      (.797,.011,'501f29' if red else '59707d','body'),
                                      (.651,.018,'ff3a31' if red else 'fff4be','taillight' if red else 'headlight')]:
            q=[P(s*(u+cos(pi*i/10)*radius*r*(.52 if fast else .616)),
                 y+sin(pi*i/10)*radius*r,lift+offset) for i in range(20)]
            m.face(q,c,group,(s*.6,0,1))
        # A polished ring, projector core and one small specular catch.
        n=(s*.6,0,1)
        p=P(s*u,y,lift+.028)
        m.disc(p,n,r*.39,'ff6b52' if red else 'fffeec','taillight' if red else 'headlight',14)
        m.disc(P(s*(u-.144*r),y+.216*r,lift+.04),n,r*.127,'c26b70' if red else 'fcffff',n=9)
    for s in (-1,1):
        if fast:
            eye=[(1.561,.481,.555),(1.595,.458,.643),(1.687,.497,.766),
                 (1.836,.653,.876),(2.014,.799,.944),(2.161,.901,.963),
                 (2.299,.963,.987)]
            patch(m,P,s,eye,SEAL,.03)
            patch(m,P,s,[(y,l+.016,r-.016) for y,l,r in eye[:-1]],'344756',.041)
            patch(m,P,s,[(y,r-.036,r-.017) for y,l,r in eye[:-1]],SKY,.049)
            patch(m,P,s,[(1.593,.531,.611),(1.627,.556,.694),(1.661,.622,.714),
                         (1.764,.752,.79),(1.943,.883,.902)],'f3faff',.063,'headlight')
            lens(.565,1.695,.076,s,.061)
            lens(.687,1.764,.067,s,.061)
            lens(.79,1.875,.057,s,.061,True)
        else:
            # Peanut-shaped surround and two lamp bowls on each side.
            eye=[(1.288,.693,.74),(1.317,.647,.782),(1.394,.613,.807),
                 (1.473,.625,.817),(1.559,.684,.833),(1.632,.715,.893),
                 (1.734,.738,.914),(1.811,.783,.921),(1.86,.842,.901),(1.876,.866,.88)]
            patch(m,P,s,eye,'8d999e',.031)
            patch(m,P,s,[(y,l+.011,r-.011) for y,l,r in eye[1:-1]],SEAL,.042)
            lens(.719,1.435,.135,s,.054)
            lens(.826,1.729,.12,s,.054,True)
            # Finely ribbed indicators at the foot of each lamp.
            patch(m,P,s,[(1.48,.8,.811),(1.557,.823,.844),(1.58,.827,.858)],'f4ad5a',.069)

def pilot(m,P,end,fast):
    for s in (-1,1):
        # Unpainted bumper, toe strip and access cover.
        patch(m,P,s,[(.437,0,1),(.505,0,1)],STEEL,.017)
        patch(m,P,s,[(.539,0,.967),(.592,0,.967)],'232d34',.024)
        patch(m,P,s,[(.409,0,.153),(.856,0,.155),(.898,0,.13)],'111a22',.039)
        patch(m,P,s,[(.981,0,.855),(1.002,0,.868)],'a5b3ba',.018)
        if not fast:
            for j in range(3):
                y=1.072+.043*j
                patch(m,P,s,[(y,.62,.797),(y+.012,.622,.799)],STEEL,.017)
        # Air hoses and attachment clamps.
        m.rod((s*.29,.715,end-.635),(s*.259,.389,end-.375),.029,SEAL,n=7)
        m.rod((s*.259,.389,end-.375),(s*.193,.356,end-.232),.029,SILL,n=7)
        m.rod((s*.19,.354,end-.231),(s*.17,.349,end-.18),.039,STEEL,n=7)
    m.box(-.139,.576,end-1.47,.139,.721,end-.136,SEAL)
    m.box(-.183,.56,end-.316,.183,.77,end-.076,SILL)
    m.box(-.136,.568,end-.099,.155,.743,end-.031,'242b30')
    m.box(-.164,.762,end-.302,.164,.838,end-.059,'596674')
    m.box(-.134,.812,end-.323,.134,.852,end-.048,'818a91')
    for s in (-1,1):
        m.disc((.071*s,.652,end-.02),(0,0,1),.047,STEEL if s==1 else SEAL,n=8)
