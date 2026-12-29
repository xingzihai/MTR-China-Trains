"""CR200J1-A short set. Shared cab mould for the FXD1-J and KZ driving trailer."""
import math
from mesh import add, mul, unit
from finishes import texture
from running import panto, coupler

MODELS = {'cr200j_power': (19.979, 4.5)}
NOSE = 5.55
JADE, SUN, INK = '09cb69', 'ffdf20', '151e28'
ROOF, MASK, PILOT = '59636e', '434f5c', '424c55'
GLASS, BLACK, STEEL = '233c50', '101820', '9aaab2'
BANDS = [(1.56, JADE), (1.72, SUN), (1.795, JADE), (2.825, INK), (3.09, JADE)]

# Horizontal sections. Height, half breadth, setback of tip, length of curved
# cheek, setback of trailing edge. A shorter skirt clears the leading wheelset.
PROFILE = [
    (.305, 1.016, .655, 1.36, 2.24),
    (.375, 1.061, .612, 1.41, 2.32),
    (.423, 1.100, .585, 1.43, 2.39),
    (.53,  1.176, .388, 1.58, 2.52),
    (.675, 1.252, .259, 1.81, 2.83),
    (.82,  1.363, .165, 1.93, 3.19),
    (.91,  1.415, .107, 2.05, 3.54),
    (.99,  1.42,  .070, 2.09, NOSE),
    (1.2,  1.42,  .035, 2.12, NOSE),
    (1.32, 1.42,  .044, 2.15, NOSE),
    (1.4,  1.42,  .073, 2.15, NOSE),
    (1.49, 1.42,  .145, 2.16, NOSE),
    (1.56, 1.42,  .228, 2.16, NOSE),
    (1.72, 1.42,  .454, 2.04, NOSE),
    (1.795,1.42,  .562, 2.02, NOSE),
    (1.97, 1.42,  .825, 1.90, NOSE),
    (2.15, 1.42, 1.090, 1.83, NOSE),
    (2.29, 1.42, 1.277, 1.83, NOSE),
    (2.44, 1.42, 1.418, 1.82, NOSE),
    (2.65, 1.42, 1.582, 1.86, NOSE),
    (2.825,1.42, 1.746, 1.87, NOSE),
    (3.00, 1.42, 1.955, 1.88, NOSE),
    (3.09, 1.42, 2.082, 1.89, NOSE),
    (3.175,1.417,2.218, 1.91, NOSE),
    (3.322,1.38, 2.482, 1.88, NOSE),
    (3.454,1.281,2.829, 1.82, NOSE),
    (3.54, 1.116,3.196, 1.72, NOSE),
    (3.582,.87,  3.593, 1.59, NOSE),
    (3.608,.51,  4.109, 1.21, NOSE),
    (3.616,0,    4.594, .80, NOSE),
]


def desk(key):
    # Trailer coordinates are relative to the saloon, power car to the bogie midpoint.
    return (7.170 if key=='cr200j_power' else 2.7305),0.


# Horizontal sections are interpolated with monotone cubic tangents at the
# station marks. The panel borders share vertices with the actual cab skin.
def _smooth(table,h):
    from bisect import bisect_right
    t=[r[0] for r in table]
    if h<=t[0]:return table[0][1:]
    if h>=t[-1]:return table[-1][1:]
    i=bisect_right(t,h)-1
    span=t[i+1]-t[i]
    f=(h-t[i])/span
    def channel(j):
        def sec(k):
            return (table[k+1][j]-table[k][j])/(t[k+1]-t[k])
        def slope(k):
            if k==0:return sec(k)
            if k==len(t)-1:return sec(k-1)
            a,b=sec(k-1),sec(k)
            return 2*a*b/(a+b) if a*b>0 else 0
        l,r=table[i][j],table[i+1][j]
        return l+(r-l)*f*f*(3-2*f)+span*f*(1-f)*((1-f)*slope(i)-f*slope(i+1))
    return tuple(channel(j) for j in range(1,len(table[0])))


# u is the angle in 7.5 degree units up to the tangent at 12, then the
# fraction of straight tail. Slots that narrow to zero terminate an aperture.
COWL=[(1.313,0),(1.36,1.36),(1.4,1.87),(1.49,2.32),(1.56,2.62),
      (1.72,3.15),(1.795,3.37),(1.97,3.87),(2.15,4.43),(2.29,4.83),
      (2.44,5.31),(2.65,5.74),(2.825,6.07),(3.,6.37),(3.09,6.49),
      (3.175,6.63),(3.322,6.89),(3.454,7.25),(3.54,9.03),(3.582,13.)]
BEZEL=[(2.24,0),(2.29,2.26),(2.38,3.9),(2.44,4.46),(2.65,5.19),
       (2.825,5.62),(3,5.9),(3.09,5.96),(3.175,5.82),(3.218,4.76),
       (3.248,2.32),(3.26,0)]
WINDSHIELD=[(2.332,0),(2.348,1.51),(2.39,2.63),(2.44,3.43),
            (2.51,4.04),(2.65,4.64),(2.825,5.08),(3,5.41),(3.068,5.47),
            (3.089,5.38),(3.12,4.43),(3.15,2.85),(3.16,0)]
SILL=[(2.175,8.21,8.21),(2.32,8.68,10.73),(2.38,8.88,11.53),(2.44,9.03,12.03),
      (2.474,9.15,12.16),(2.59,9.64,12.44),(2.665,9.97,12.47),(2.825,10.45,12.44),
      (3,11.26,12.4),(3.126,11.982,12.36),(3.162,12.22,12.22)]
LIGHTS=[(2.388,9.735,9.735),(2.425,9.76,10.572),(2.46,9.888,10.767),
        (2.552,10.331,10.891),(2.657,10.822,10.978),(2.671,10.938,10.938)]
PORT=[(2.509,11.74,11.74),(2.533,11.55,12.016),(2.64,11.45,12.235),
      (2.771,11.59,12.295),(2.987,11.953,12.245),(3.039,12.115,12.156),
      (3.04,12.138,12.138)]


def _cab(m,end):
    from functools import lru_cache
    @lru_cache(None)
    def station(y):
        return _smooth(PROFILE,y)
    tags={r[0] for table in (PROFILE,BEZEL,WINDSHIELD,COWL) for r in table}
    for table in (SILL,LIGHTS,PORT):
        tags.update((table[0][0],table[-1][0]))
        tags.update(r[0] for r in table if all(abs(y-r[0])>.032 for y in tags))
    tags.update((3.504,3.572,3.594,3.613))
    heights=[min(tags)]
    for y in sorted(tags)[1:]:
        h=heights[-1]
        n=max(1,math.ceil((y-h)/(.086 if y<1.805 else .142)))
        heights.extend(h+(y-h)*j/n for j in range(1,n))
        heights.append(y)

    def split(y):
        cowl=_smooth(COWL,y)[0]
        brow=_smooth(BEZEL,y)[0]
        pane=min(brow,_smooth(WINDSHIELD,y)[0])
        a,b=_smooth(SILL,y)
        a=max(cowl,a)
        b=max(a,b)
        c,d=(min(b,max(a,x)) for x in _smooth(LIGHTS,y))
        e,f=(min(b,max(d,x)) for x in _smooth(PORT,y))
        # The centre and both side lights are actual breaks in the skin.
        return (0,pane,brow,cowl,a,c,d,e,f,b,13)
    boundaries=[split(y) for y in heights]
    for s in (-1,1):
        def point(h,u,lift=0):
            w,d,r,rear=station(h)
            theta=min(u,12)*math.pi/24
            st,ct=math.sin(theta),math.cos(theta)
            setback=d+r*(1-ct)+max(0,u-12)*(rear-d-r)
            p=(s*w*st,h,end-setback)
            if lift==0:return p
            tangent=max(-.45,min(1.3,(h-1.305)*4))
            return add(p,mul(unit((s*st,tangent*ct,ct)),lift))
        def inner(p):
            x,y,z=p
            return (x*.948,2.5+(y-2.5)*.945,max(end-NOSE,end-(end-z)*.986-.145))
        def rim(h,l,r):
            # Linear tail receives fewer samples than the continuously curved cheek.
            n=max(1,math.ceil((min(12,r)-min(12,l))/.735))
            arc=[l+(min(r,12)-l)*i/n for i in range(n)] if l<12 else []
            if l<12<r:arc.append(12)
            if l>=12:arc.append(l)
            return [(u,point(h,u)) for u in arc+[r]]
        def panel_tri(tri,c,g,up):
            # All sectors share the same winding, including the steep roof.
            if s<0:tri.reverse()
            m.face(tri,c,g)
            if up:
                back=[inner(p) for p in tri[::-1]]
                if g=='glass':m.face(back,'8bb5c422','glass')
                else:m.face(back,'3c4857' if c==INK or c==MASK else 'c5c9cb','interior')
        for i,(h,H) in enumerate(zip(heights,heights[1:])):
            a,b=boundaries[i],boundaries[i+1]
            c='a0adb2' if H<=.423 else PILOT if H<=.91 else ROOF if h>=3.322 else JADE
            tint='152c40a2' if h>=3.09 else '223d515d'
            colors=[tint,INK,ROOF if h>=3.454 else MASK if c==JADE or c==ROOF else c,c,
                    BLACK,'2e455d7d',BLACK,'213a4c71',BLACK,c]
            for j,col in enumerate(colors):
                if a[j]==a[j+1] and b[j]==b[j+1]:continue
                A,B=rim(h,a[j],a[j+1]),rim(H,b[j],b[j+1])
                X=Y=0
                while X<len(A)-1 or Y<len(B)-1:
                    x,y=A[X][1],B[Y][1]
                    if Y==len(B)-1 or X+1<len(A) and A[X+1][0]<B[Y+1][0]:
                        X+=1
                        tri=[x,A[X][1],y]
                    else:
                        Y+=1
                        tri=[x,B[Y][1],y]
                    panel_tri(tri,col,'glass' if j in (0,5,7) else 'body',2.175<=h<3.322)
            if h<.99:
                p,q=point(h,13),point(H,13)
                m.face([p,q,(0,*q[1:]),(0,*p[1:])],PILOT,normal=(0,-.1,-1))
        m.face([p for _,p in rim(.305,0,13)]+[(0,.305,end-2.24)],PILOT,normal=(0,-1,0))
        # Integral black rubber reveals, inner sill moulding and narrow glass trim.
        for j,tab in ((1,WINDSHIELD),(5,LIGHTS),(6,LIGHTS),(7,PORT),(8,PORT)):
            for i,(h,H) in enumerate(zip(heights,heights[1:])):
                if h<tab[0][0] or H>tab[-1][0]:continue
                a,b=point(h,boundaries[i][j]),point(H,boundaries[i+1][j])
                m.face([a,b,inner(b),inner(a)],'171d23','interior',
                       (-s,0,0) if j==1 else (0,0,1 if j%2==0 else -1))
                # Slim rolled edge, sharing the tessellation of the visible aperture.
                if j==1:
                    x=point(h,boundaries[i][j]+.094,.007)
                    y=point(H,boundaries[i+1][j]+.094,.007)
                    m.face([a,b,y,x],'1e2730',normal=(s,.5,1))
        def panel(data,c,lift=.01,g='body'):
            for a,b in zip(data,data[1:]):
                n=max(1,math.ceil(max(a[2]-a[1],b[2]-b[1])/.67))
                def pos(r,k):
                    return point(r[0],r[1]+(r[2]-r[1])*k/n,lift)
                for k in range(n):
                    p=[pos(a,k),pos(a,k+1),pos(b,k+1),pos(b,k)]
                    m.face(p if s>0 else [p[0],p[3],p[2],p[1]],c,g)
        def line(data,c,r=.01,lift=.04):
            for a,b in zip(data,data[1:]):
                m.rod(point(*a,lift),point(*b,lift),r,c,n=5)
        # Twin articulated wipers rest beneath the driver's direct line of sight.
        for i in (-1,1):
            line([(2.307,2.244+i*.067),(2.344,2.224+i*.067),
                  (2.41,1.943+i*.067),(2.44,1.769+i*.067)],'161e25',.009,.059)
        blade=[(2.393,.178),(2.415,1.121),(2.448,1.826),(2.514,2.822),(2.621,3.707)]
        line(blade,'111820',.014,.023)
        line(blade[1:4],'303b44',.011,.044)
        for k,y,u in ((.029,2.44,1.769),(.037,2.30,2.244)):
            m.rod(point(y,u,.015),point(y,u,.08),k,'1e2a32',n=8)
            m.disc(point(y,u,.081),(s*.18,.71,.68),k*.465,'87949d',n=6)
        # High beam above the window.
        panel([(3.284,0,.94),(3.311,0,1.42),(3.358,0,1.30),
               (3.383,0,.58)],'737d84',.026)
        panel([(3.296,.16,.79),(3.318,.14,1.06),(3.355,.15,.87),
               (3.366,.16,.52)],'fff9dc',.048,'headlight')

        # Spear-shaped side lamps on either cheek, metal bezels and twin lamps.
        panel([(1.474,2.56,2.61),(1.56,2.94,3.76),(1.72,3.51,5.28),
               (1.795,3.76,5.78),(1.97,4.26,6.43),(2.15,4.81,6.52),
               (2.24,5.11,6.26),(2.29,5.28,5.83)],MASK,.016)
        for h,u in [(1.818,4.65),(2.045,5.47)]:
            # Projected rings follow the cheek curvature, not a billboard.
            def lens(rad,lift):
                def at(t):
                    a=math.tau*t/18
                    return point(h+rad*.71*math.sin(a),
                                 u+rad*(5.7*math.cos(a)+2.14*math.sin(a)),lift)
                return [at(t) for t in range(18)]
            old=lens(.118,.021)
            for r,c,d in [(.106,'172029',.038),(.098,'b8c5c8',.047),
                          (.082,'60737e',.050),(.072,'d6e7f1',.041),(.066,'343e44',.048)]:
                new=lens(r,d)
                for k,v in enumerate(new):
                    m.face([old[k-1],old[k],v,new[k-1]],c,normal=(s*.5,.56,.68))
                old=new
            m.face(old,'29353b',normal=(s*.5,.56,.68))
            m.face(lens(.063,.053),'fff7d6','headlight',(s*.5,.56,.68))
            if h<2:m.face(lens(.054,.055),'ff3547','taillight',(s*.5,.56,.68))
            for k in (-1,1):
                m.disc(point(h+.079*k,u+.24*k,.046),(s*.5,.56,.68),.008,'d6ddde',n=6)
        # Clamshell seams and a small maintenance hatch on the skirt.
        if s==1:
            line([(.92,0),(1.2,0),(1.32,0),(1.4,0),(1.49,0)],'267c5d',.006,.02)
        line([(.91,5.89),(1.2,5.91),(1.4,5.92),(1.48,5.14),(1.49,4.2),
              (1.49,3.1),(1.49,2.12),(1.49,1.1),(1.49,0)],'247a5c',.009,.021)
        line([(.943,7.06),(1.245,7.06),(1.267,7.19),(1.267,8.72),
              (.943,8.72),(.943,7.06)],'268953',.007,.012)
        # Two separate glazing panels in a tapered dark side housing.
        panel([(2.175,8.21,8.235),(2.32,8.68,10.73),(2.38,8.88,11.53),
               (2.44,9.03,12.029),(2.474,9.15,12.16),
               (2.59,9.64,12.44),(2.665,9.97,12.47),(2.825,10.45,12.44),
               (3,11.26,12.4),(3.162,12.2,12.36)],MASK,.021)
        panel([(2.495,11.53,11.84),(2.578,11.28,12.21),(2.654,11.36,12.36),
               (2.824,11.5,12.33),(3.041,12.011,12.285)],BLACK,.029)
        panel([(2.555,11.58,11.77),(2.64,11.52,12.199),(2.771,11.65,12.257),
               (2.987,12.011,12.198)],GLASS,.046)
        panel([(2.325,9.12,9.16),(2.42,9.51,10.93),(2.545,9.926,11.061),
               (2.718,10.767,11.217)],BLACK,.033)
        panel([(2.389,9.622,9.848),(2.46,9.888,10.767),(2.552,10.331,10.891),
               (2.657,10.822,10.978)],GLASS,.052)
        # Red cap and rail on the centre of the sloping bonnet.
        badge = 'ae3933'
        panel([(1.812,.65,.82),(1.855,.80,1.012),(1.905,.82,1.042),
               (1.953,.694,.954),(1.985,.365,.769),(2.005,0,.572),
               (2.018,0,.126)],badge,.038)
        panel([(1.788,0,.797),(1.819,0,.695),(1.845,0,.29),
               (1.859,0,.175),(1.906,0,.175),(1.925,0,.537),(1.953,0,.537)],badge,.038)
        _arrow(m,s,end)
    _lining(m,end)


def _lining(m,end):
    # A recessed upper binnacle, anti-glare cowl and two perforated defoggers.
    root=end-NOSE
    deck=end-2.8195
    group='interior'
    m.box(-1.282,.89,root,1.282,.999,deck+.258,'424f59@rubber',group)
    m.box(-1.18,1.,deck+.195,1.18,1.836,deck+.223,'3e4a58',group)
    for s in (-1,1):
        m.box(1.323*s,1.0,root,1.382*s,2.175,deck+.189,'ccd2d4',group)
        m.box(.71*s,1,deck+.163,1.334*s,1.916,deck+.2,'465360',group)
        m.box(s*1.104,1.85,root+.055,s*1.35,2.01,deck+.122,'5e6974',group)
        m.box(s*1.09,1.989,root+.035,s*1.33,2.035,deck+.188,'364452',group)
        m.box(s*.802,3.08,root,s*1.109,3.21,root+1.492,'e5e7e4',group)
        m.box(s*.837,3.073,root+.29,s*.986,3.085,root+1.097,'fff5d4','light')
        for j in range(6):
            z=root+1.159+j*.047
            m.box(s*.83,3.069,z,s*1.036,3.086,z+.022,'4f5962',group)
        # Lower side lining spans the transition to the tapered bonnet.
        m.face([(1.349*s,2.175,root),(1.349*s,2.175,deck+.344),
                (1.073*s,2.08,deck+.347),(1.073*s,2.033,root)],'576471',group,(-s,1,0))
        def panel(t):
            a=math.pi/2*t
            return (s*1.329*math.sin(a),2.147-.058*t,end-3.055+1.738*math.cos(a))
        def edge(t):
            return (s*1.329*math.sin(math.pi/2*t),1.826,deck+.201)
        strip=[edge(i/14) for i in range(15)]+[panel(i/14) for i in range(15)]
        uv=texture(m.atlas,'34404c@leather',strip)
        for i in range(14):
            a,b=i/14,(i+1)/14
            quad=[i,i+1,i+16,i+15]
            m.face([strip[k] for k in quad],None,group,(0,1,-.15),[uv[k] for k in quad])
            p,q=panel(a),panel(b)
            m.face([p,q,(q[0],2.334,q[2]-.048),(p[0],2.334,p[2]-.048)],
                   '27303b',group,(-s,.2,-1))
        for i in range(7):
            x=s*(.312+i*.042)
            m.face([(x,1.972,deck+.743),(x+s*.019,1.972,deck+.743),
                    (x+s*.019,2.031,deck+.981),(x,2.031,deck+.981)],'17242b',group,(0,1,-.1))
    m.box(-.807,3.14,root,.807,3.236,root+2.083,'dee1e0',group)
    m.box(-.663,3.113,root+1.937,.663,3.143,root+2.066,'4d5964',group)




def _arrow(m,s,end):
    def plate(coords, color, x):
        m.face([(x*s,y,end-d) for y,d in coords],color,normal=(s,0,0))
    plate([(1.56,NOSE),(1.56,2.475),(1.72,2.77),(1.72,NOSE)],SUN,1.424)
    plate([(1.72,2.77),(1.72,3.51),(2.02,3.96),(2.302,4.52),(2.63,5.47),
           (2.414,4.53),(2.15,3.78)],SUN,1.424)
    plate([(1.795,NOSE),(1.795,3.91),(2.03,4.26),(2.29,4.72),
           (2.54,5.18),(2.671,NOSE)],INK,1.425)


def front(m, root, end):
    """KZ driving trailer. The cab door is on the compartment side."""
    assert abs(end-root-NOSE)<.01
    _cab(m,end)
    for s in (-1,1):
        m.box(1.34*s,.906,root,1.419*s,.991,root+2.01,JADE)


def _side(m,s,z,y,w,h,c,x=1.424,text=None,font='bold'):
    p = [(s*x,y+i*h*.5,z+s*j*w*.5) for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]]
    if text:
        m.label(p,text,c,JADE,font=font)
    else:
        m.face(p,c)


def _monogram(m,s,z):
    # Short, forward-leaning white CR monogram, kept clear of the rear vents.
    def shape(*points):
        m.face([(s*1.432,2.079+.283*y,z-s*(x+.138*(y-.5))) for x,y in points],
               'f0f4f4',normal=(s,0,0))
    shape((-.63,.81),(-.48,1),(-.035,1),(-.035,.803),(-.454,.803))
    shape((-.63,.81),(-.454,.803),(-.454,.194),(-.63,.194))
    shape((-.63,.194),(-.454,.194),(-.035,.194),(-.035,0),(-.48,0))
    shape((-.005,0),(.167,0),(.167,1),(-.005,1))
    shape((.167,.803),(.402,.803),(.578,.82),(.47,1),(.167,1))
    shape((.402,.803),(.578,.82),(.578,.619),(.472,.457),(.402,.656))
    shape((.167,.656),(.402,.656),(.472,.457),(.167,.457))
    shape((.167,.457),(.391,.457),(.67,0),(.433,0))


def _plant(m,a,b):
    # Longitudinal bolted roof, intake banks and high tension cabling.
    for z in (-7.81,-4.18,-1.91,.37,3.51):
        m.box(-.825,3.58,z-.019,.825,3.652,z+.019,'697682')
    for s in (-1,1):
        def p(y,x,z): return (s*x,y,z)
        for i in range(26):
            z = a+.252+i*.51
            m.box(s*1.405,3.145,z-.044,s*1.44,3.19,z+.044,'0a9a56')
        for z,w in [(-7.69,1.02),(-5.52,2.03),(1.56,.99),(3.25,1.97)]:
            m.face([p(3.158,1.442,z-w/2),p(3.361,1.389,z-w/2),
                    p(3.361,1.389,z+w/2),p(3.158,1.442,z+w/2)],'0b6647',normal=(s,1,0))
            for j in range(7):
                x,y = 1.45-.0079*j,3.166+.03*j
                m.face([p(y,x,z-w/2),p(y+.012,x-.002,z-w/2),p(y+.012,x-.002,z+w/2),
                        p(y,x,z+w/2)],'05b65b',normal=(s,1,0))
            for j in range(1,round(w*3)):
                t = z-w/2+j*w/round(w*3)
                m.face([p(3.158,1.456,t-.019),p(3.361,1.406,t-.019),
                        p(3.361,1.406,t+.019),p(3.158,1.456,t+.019)],JADE,normal=(s,1,0))
        m.box(.79*s,3.58,a,.818*s,3.665,b,ROOF)
    m.box(-.72,3.605,-4.07,.1,3.739,-1.98,'7d8992')
    for j in range(12):
        z = -3.976+.164*j
        m.box(-.63,3.739,z,.01,3.768,z+.08,MASK)
    m.box(-.65,3.6,-1.9,.03,3.83,-.11,'68747a')
    m.box(-.55,3.808,-1.441,-.158,3.901,-.622,'adb7bb')
    wire = [(0,3.897,-6.18)]
    for z in (-4.3,-1.79,-.23,.865):
        x = .44
        m.box(x-.113,3.604,z-.115,x+.113,3.711,z+.115,MASK)
        m.rod((x,3.695,z),(x,4.002,z),.051,'612e2a')
        for j in range(4):
            y=3.74+.068*j
            m.rod((x,y,z),(x,y+.022,z),.103,'994c3c',n=6)
        wire.append((x,4.002,z))
    wire.append((0,3.897,2.402))
    for p,q in zip(wire,wire[1:]):
        m.rod(p,q,.026,'bb8750',n=6)
    # Use the common pantograph kinematics with the red-painted FXD1-J arms.
    class Collector:
        box = staticmethod(m.box)
        disc = staticmethod(m.disc)
        _ring = staticmethod(m._ring)
        face = staticmethod(m.face)

        @staticmethod
        def rod(p,q,r,c,**kwargs):
            if c in ('30343a','3d454f'):
                c = 'bc2636'
            m.rod(p,q,r,c,**kwargs)
    panto(Collector,-6.65,3.638,1,True)
    panto(Collector,2.58,3.638,-1,False)
    m.box(-.244,3.61,4.021,.244,3.724,4.307,'9c9c94')


def _chassis(m):
    m.box(-1.156,.901,-9.485,1.156,.954,5.87,'212b31')
    m.box(-1.13,.41,-2.566,1.13,.972,2.58,ROOF)
    m.box(-1.016,.358,-2.453,1.016,.416,2.483,PILOT)
    for s in (-1,1):
        for z in [-2.446,-.562,.563,2.448]:
            m.box(s*1.13,.422,z-.042,s*1.18,.902,z+.042,MASK)
        for z in [-1.51,1.51]:
            _side(m,s,z,.658,1.61,.405,PILOT,1.151)
            for j in range(14):
                _side(m,s,z-.731+j*.112,.661,.064,.396,'73808a',1.164)
        for z in [6.52,-7.117]:
            m.rod((s*.817,.744,z-.67),(s*.817,.744,z+.67),.203,'343d43',n=10)
            for t in (-.45,.45):
                m.rod((s*.817,.744,z+t),(s*.817,.744,z+t+.049),.212,'66717b')
        for t in [-.253,.253]:
            m.box(s*1.266,.324,4.002+t,s*1.337,.932,4.044+t,'67717c')
        for y in (.336,.543,.75):
            m.box(s*1.216,y,3.762,s*1.407,y+.043,4.284,STEEL)


def _access(m,s,b):
    # Crew boarding on the FXD1-J, with inset safety glazing and a sliding plug leaf.
    z=4.022
    ident=('left_' if s<0 else 'right_')+'0'
    g='door_'+ident
    m.doors[g]=(s*1.68,16.5)
    from detail import information
    information.crew(m,g,s,z,w=.78)
    A,B=z-.397,z+.397
    for f,t in [(3.412,A),(B,b)]:
        m.box(1.33*s,1,f,1.42*s,3.09,t,JADE)
        for y,h,c in [(1.64,.16,SUN),(2.233,.876,INK)]:_side(m,s,(f+t)/2,y,t-f,h,c)
    m.box(1.33*s,2.994,A,1.42*s,3.09,B,JADE)
    m.box(1.332*s,.98,A,1.439*s,1.008,B,STEEL)
    def trim(y,Y,l,r,c,x=1.427):
        m.face([(s*x,k,t) for k,t in [(y,l),(Y,l),(Y,r),(y,r)]],c,g,(-s if x<1.4 else s,0,0))
    for lo,hi,l,r,c in [(1.012,2.981,A+.009,A+.185,JADE),(1.012,2.981,B-.185,B-.009,JADE),
                         (1.012,2.043,A+.185,B-.185,JADE),(2.631,2.981,A+.185,B-.185,JADE)]:
        m.box(s*1.369,lo,l,s*1.424,hi,r,c,g)
        trim(lo,hi,l,r,'c1c9cd',1.368)
    trim(1.56,1.72,A+.009,B-.009,SUN)
    for lo,hi,l,r in [(1.795,2.043,A+.009,B-.009),(2.631,2.671,A+.009,B-.009),
                      (2.043,2.631,A+.009,A+.185),(2.043,2.631,B-.185,B-.009)]:trim(lo,hi,l,r,INK)
    for d in (-1,1):
        t=z+d*.396
        m.box(s*1.337,1,t-.009,s*1.432,2.994,t+.009,'1b2932')
        m.rod((s*1.464,1.154,t),(s*1.464,2.941,t),.016,STEEL,n=7)
        for y in (1.168,2.931):
            m.rod((s*1.417,y,t),(s*1.464,y,t),.022,MASK,n=7)
        for x,h,w,c in [(1.429,.665,.504,BLACK),(1.367,.661,.488,'49535c')]:
            x=s*x
            center=2.337
            def loop(width,height,r):
                pts=[]
                for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
                    for j in range(5):
                        t=math.pi/2*(i+j/4)
                        pts.append((x,center+(height/2-r)*b+r*math.sin(t),
                                    z+(width/2-r)*a+r*math.cos(t)))
                return pts
            if (x*s>1.4)==(d>0):
                edge=loop(w,h,.041)
                rim=loop(.419,.579,.029)
                for i in range(len(edge)):
                    m.face([edge[i-1],edge[i],rim[i],rim[i-1]],c,g,(s*d,0,0))
                m.face(rim,'263f5187' if d>0 else '86b7c32a','pane_'+ident,(s*d,0,0))
    m.box(s*1.332,2.981,A,s*1.426,2.996,B,'182632')
    for y in (1.317,1.937,2.535):
        trim(y-.047,y+.047,3.733,3.905,BLACK,1.433)
        m.box(s*1.435,y-.021,3.749,s*1.46,y+.016,3.903,STEEL,g)
    m.box(1.04*s,1,A,1.52*s,1,B,'ffffff','hit_door_'+ident)
    m.face([(-s*1.04,.998,A),(-s*1.041,.998,A),(-s*1.04,.999,A+.001)],PILOT,'ref_'+ident)


def build(m,key):
    length,_ = MODELS[key]
    end = length*.5
    a,b = -end+.524,end-NOSE
    _cab(m,end)
    q=3.412
    m.box(-1.42,.91,a,1.42,3.09,q,JADE)
    m.box(-1.327,.921,q,1.327,1,b,'424f59@rubber','interior')
    m.box(-1.324,1,q,1.324,3.11,q+.031,'9cabb5','interior')
    m.box(-1.333,3.11,q,1.333,3.155,b,'dde1df','interior')
    m.box(-1.23,1,3.50,1.23,1,desk(key)[0]-.28,'ffffff','hit_floor_cab1')
    for s in (-1,1):
        for i in range(22,len(PROFILE)-1):
            y,w = PROFILE[i][:2]
            Y,W = PROFILE[i+1][:2]
            c = JADE if i<24 else ROOF
            m.face([(s*w,y,a),(s*W,Y,a),(s*W,Y,b),(s*w,y,b)],c,normal=(s,1,0))
            m.face([(0,y,a),(s*w,y,a),(s*W,Y,a),(0,Y,a)],c,normal=(0,0,-1))
        _side(m,s,(a+q)/2,1.64,q-a,.16,SUN)
        _side(m,s,(a+q)/2,2.233,q-a,.876,INK)
        _side(m,s,-1.01,2.889,2.06,.365,'102d24',1.43,'复 兴 号','serif')
        _side(m,s,2.866,1.343,1.207,.167,SUN,1.43,'FXD1-J0056','din')
        _monogram(m,s,-6.75)
        _access(m,s,b)
        for z in [-8.654,5.336]:
            _side(m,s,z,1.283,.25,.146,'087746',1.429)
            _side(m,s,z,1.284,.196,.108,'19935b',1.437)
            _side(m,s,z,1.262,.08,.023,STEEL,1.439)
        for z in (-8.67,-7.5,-5.641,-4.012,1.618,2.969,4.901,6.008):
            _side(m,s,z,.983,.086,.054,'c8ded2',1.432)
        m.box(s*.853,1.258,a-.083,s*1.109,1.613,a,MASK)
        for z in (-.09,-.22):
            m.rod((s*.985,1.316,a+z),(s*.65,.789,a+z),.041,BLACK,n=6)
    _plant(m,a,b)
    _chassis(m)
    coupler(m,length,-1)
    # The leading coupler is stowed behind the two-piece aerodynamic cover.
    coupler(m,length-1.624,1)
