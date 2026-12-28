"""Chengdu's first silver B trains and the 140 km/h airport service.

Dimensions refer to the ends of the coupling, in metres. The two profiles
are station curves through the face, from the anti-climber up to the crown.
"""
from math import sin, cos, pi
from bisect import bisect_right
from coaches import side, rounded

AL='c1c6cc'
IVORY='f2f4f6'
INK='141b25'
BAND='293343'
DARK='303941'
STEEL='9da9b3'
SKY='4296d1'
DEEP='1d74b9'
ICE='76c6df'
RED='c83738'
GOLD='dba647'
MODELS={
    'cd1':dict(city='成都',line='1',model='SFM06',train='B',doors=4,
        head=19.52,mid=19.52,nose=2.50,
        bands=[(1.468,AL),(1.587,ICE),(1.756,SKY),(1.788,AL),
               (2.849,'303846'),(3.09,AL)],door='bands',
        accent='2776bc',seat='899eaa',number='107',
        start='韦家碾',dest='科学城',via=['火车北站','天府广场','省体育馆','火车南站','世纪城','西博城'],
        consist='HPMMPT',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-540-T.html',
                 'https://zh.wikipedia.org/wiki/成都地铁1号线',
                 'https://www.baike.com/wiki/成都地铁1号线'],
        note='一期首批银色 B 型车，窗带下绘有蓝色波纹，车头两侧各有一列竖排灯。'),
    'cd18':dict(city='成都',line='18',model='SFM64',train='A',doors=4,
        head=25.81,mid=22.8,nose=3.18,
        bands=[(1.532,IVORY),(1.565,GOLD),(1.668,RED),(2.887,BAND),(3.09,IVORY)],
        door='bands',accent='ba3734',seat='ef9254',number='18003',
        start='火车南站',dest='天府机场北',via=['孵化园','世纪城','海昌路','西博城','三岔','天府机场1号2号航站楼'],
        consist='HMPMMPMT',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-160-T.html',
                 'https://www.sohu.com/a/365978444_813537',
                 'https://zh.wikipedia.org/wiki/成都地铁18号线'],
        note='天府机场方向的市域 A 型车，采用红金飘带和后倾风挡，每侧四对客门。')
}

# Height, fore-aft setback and depth of rolled corner. The 18 leans back
# farther, has a lower beltline and a longer, enclosed apron under the cab.
PROFILES={
'cd1':[(.91,.333,.462),(1,.316,.463),(1.12,.310,.466),
       (1.355,.311,.474),(1.571,.315,.479),(1.722,.329,.484),
       (1.823,.350,.486),(1.957,.378,.488),(2.18,.427,.496),
       (2.44,.495,.506),(2.709,.582,.52),(2.945,.674,.538),
       (3.09,.743,.552),(3.175,.786,.568),(3.322,.891,.595),
       (3.454,1.019,.621),(3.54,1.149,.688),(3.582,1.263,.725),
       (3.608,1.421,.684),(3.616,1.615,.541)],
'cd18':[(.91,.314,.731),(1,.324,.731),(1.159,.352,.743),
        (1.306,.39,.748),(1.41,.417,.748),(1.616,.497,.745),
        (1.747,.551,.75),(1.916,.624,.763),(2.145,.737,.771),
        (2.406,.879,.777),(2.705,1.057,.786),(2.93,1.196,.793),
        (3.09,1.305,.799),(3.175,1.37,.802),(3.322,1.498,.801),
        (3.454,1.653,.803),(3.54,1.785,.821),(3.582,1.917,.82),
        (3.608,2.071,.807),(3.616,2.221,.778)]}
SHOULDER=[(0,0),(.21,.005),(.405,.022),(.541,.042),(.653,.072),(.728,.11),
          (.79,.162),(.847,.235),(.892,.314),(.929,.403),(.96,.512),
          (.982,.637),(.996,.791),(1,1)]
ROOF={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}



# Shared glass tooling for the Chengdu and Chongqing builders.  Each opening is
# described as a ruled surface between two rails (y,left,right), in metres.
# The exact same rails trim the sheet metal, reveal and laminated glazing.
def _fair(rows,split=2):
    """Densify a station table with a shape-preserving cubic interpolant."""
    pairs=list(zip(rows,rows[1:]))
    sec=[[(v-u)/(b[0]-a[0]) for u,v in zip(a[1:],b[1:])] for a,b in pairs]
    slopes=[sec[0]]
    for p,q in zip(sec,sec[1:]):
        slopes.append([2*u*v/(u+v) if u*v>0 else 0. for u,v in zip(p,q)])
    slopes.append(sec[-1])
    refined=[]
    for i,(a,b) in enumerate(pairs):
        refined.append(a)
        h=b[0]-a[0]
        for j in range(1,split):
            t=j/split
            row=[a[0]+t*h]
            for x,X,p,q in zip(a[1:],b[1:],slopes[i],slopes[i+1]):
                row.append(x+(X-x)*t*t*(3-2*t)+t*(1-t)*h*((1-t)*p-t*q))
            refined.append(tuple(row))
    return refined+[rows[-1]]


def _window(y0,y1,l,r,rl,rr,radius):
    # Radiused corners tangent to tapered A pillars.
    vs=[]
    for sign in (-1,1):
        for k in range(4):
            t=(k if sign<0 else 3-k)*pi/6
            y=(y0 if sign<0 else y1)-sign*radius*(1-cos(t))
            q=(y-y0)/(y1-y0)
            dx=radius*(1-sin(t))
            vs.append((y,l+(rl-l)*q+dx,r+(rr-r)*q-dx))
    return vs


def _loop(rows):
    return [(l,y) for y,l,r in rows]+[(r,y) for y,l,r in rows[::-1]]


class _CabPress:
    """Trim the visible body and every overlay around the same set of panes."""
    def __init__(self,m,root,face,side):
        from aperture import planes
        self.m,self.root=m,root
        self.face_cuts,self.side_cuts=[],[]
        for target,parts in [(self.face_cuts,face),(self.side_cuts,side)]:
            for row in parts:
                target.append((row[0][0],row[-1][0],min(t[1] for t in row),
                               max(t[2] for t in row),planes(_loop(row))))
    def __getattr__(self,name):
        return getattr(self.m,name)

    def face(self,points,c,g='body',normal=None,uv=None):
        from aperture import split
        pts=list(points)
        if uv is not None or g not in ('body','interior') or max(p[1] for p in pts)<1.79 or min(p[1] for p in pts)>3.12:
            self.m.face(pts,c,g,normal,uv)
            return
        # On a side the horizontal coordinate is the distance along the train,
        # not the transverse X position of the side sheeting.
        side=min(abs(p[0]) for p in pts)>1.31
        work=[[(z-self.root,y,x) for x,y,z in pts] if side else pts]
        cuts=self.side_cuts if side else self.face_cuts
        for lo,hi,left,right,edges in cuts:
            result=[]
            for poly in work:
                if (min(p[1] for p in poly)>=hi or max(p[1] for p in poly)<=lo or
                    min(p[0] for p in poly)>=right or max(p[0] for p in poly)<=left):
                    result.append(poly)
                    continue
                pieces,_=split(poly,edges)
                result.extend(p for p in pieces if len(p)>=3)
            work=result
        for poly in work:
            self.m.face([(x,y,z+self.root) for z,y,x in poly] if side else poly,c,g,normal)


def _seal(m,view,rows,normal,sections=10,rake=0,off=.036,inside=.083):
    """Curved two-sided laminate, rolled seal, deep rabbet and interior garnish."""
    # Align edge tessellation with the pane to avoid seams on compound curves.
    pane=[]
    for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
        n=1+int((Y-y)/(.156 if sections>2 else 2))
        for j in range(n):
            f=j/n
            pane.append([(l+(L-l)*f)*(1-k/sections)+(r+(R-r)*f)*k/sections for k in range(sections+1)]+[y+(Y-y)*f])
    y,l,r=rows[-1]
    pane.append([l+(r-l)*k/sections for k in range(sections+1)]+[y])
    reverse=tuple(-x for x in normal)
    for k in range(len(pane)-1):
        a,b=pane[k:k+2]
        shaded=a[-1]>=rows[-1][0]-.155
        for j in range(sections):
            points=[(a[j],a[-1]),(a[j+1],a[-1]),(b[j+1],b[-1]),(b[j],b[-1])]
            m.face([view(x,y,.007) for x,y in points],
                   '1e335991' if shaded else '1b364a68','glass',normal)
            m.face([view(x,y,.001) for x,y in points],
                   '425a7f54' if shaded else '89a9bf20','glass',reverse)
    arc=[(x,pane[0][-1]) for x in pane[0][:-2]] + [(pt[-2],pt[-1]) for pt in pane[:-1]]
    arc.extend((x,pane[-1][-1]) for x in pane[-1][-2:0:-1])
    arc.extend((pt[0],pt[-1]) for pt in pane[:0:-1])
    from math import hypot
    offsets=[]
    for j,p in enumerate(arc):
        a,b=arc[j-1],arc[(j+1)%len(arc)]
        def norm(dx,dy):
            w=hypot(dx,dy) or 1.
            return dy/w,-dx/w
        u,v=norm(p[0]-a[0],p[1]-a[1])
        f,h=norm(b[0]-p[0],b[1]-p[1])
        k=max(.5,1+u*f+v*h)
        offsets.append(((u+f)/k,(v+h)/k))
    # External compression flange, inner U-channel and upholstered reveal.
    path=[(.024,off-.009,None),(.014,off,'272f38'),(-.005,off-.004,'101821'),
          (-.005,-inside,'333f4c'),(.03,-inside-.011,'283543')]
    old=None
    for shift,d,c in path:
        band=[view(x+u*shift,y+v*shift,d) for (x,y),(u,v) in zip(arc,offsets)]
        if old:
            for i,(v,h) in enumerate(offsets):
                n=normal if d>0 else reverse
                if shift<0 and d<0:
                    n=(-v,-h,rake*h) if normal[0]==0 else (0,-h,-v)
                m.face([old[i-1],old[i],band[i],band[i-1]],c,
                       'interior' if d<0 else 'body',n)
        old=band


def _laminate(m,front,side,at,root,fast=False,bead=.032):
    for r in front:
        _seal(m,at,r,(0,0,1),sections=12 if len(front)==1 else 7,
              rake=-.52 if fast else -.21)
    for sign in (-1,1):
        def wall(t,y,d):return sign*(1.42+d),y,root+t
        for r in side:
            _seal(m,wall,r,(sign,0,0),sections=1,off=bead,inside=.062)


def _liner(tool,root,at,z,x,escape=False):
    """Formed lining follows the body crown and the face below the screen."""
    m=tool.m
    I='interior'
    # Share exact corner vertices between the return liner and the pillars.
    def inner(x,y):
        return at(x,y,-.074-(.067 if abs(x)>1.33 else 0))
    heights=[1,1.37,1.678,1.81,2.17,2.588,2.824,3.061,3.196]
    for s in (-1,1):
        for i,(a,b) in enumerate(zip(heights,heights[1:])):
            colour='53606a' if i<2 else '3a4757' if i==2 else '697683' if i<7 else '97a1a9'
            L=inner(s*1.364,a)[2]
            M=inner(s*1.364,b)[2]
            tool.face([(s*1.364,a,root),(s*1.364,a,L),(s*1.364,b,M),(s*1.364,b,root)],
                      colour,I,(-s,0,0))
        # Driver door handles and a recessed inner hoop by the latch.
        m.box(s*1.366,1.343,root+.534,s*1.338,1.506,root+.725,'465261',I)
        m.box(s*1.339,1.403,root+.559,s*1.308,1.448,root+.718,'9fadb9',I)
        m.box(s*1.362,1.786,root+.069,s*1.318,1.817,root+.746,'303a46',I)
        for y in (1.19,1.604):
            m.rod((s*1.356,y,root+.141),(s*1.276,y,root+.141),.018,'858f9a',I,n=7)
        m.rod((s*1.276,1.19,root+.141),(s*1.276,1.604,root+.141),.018,'a7acb0@metal',I,n=8)
        for j in range(5):
            m.box(s*1.362,1.126+j*.039,root+.47,s*1.35,1.145+j*.039,root+.679,'222e37',I)
        # Recessed communications grille in the upper door recess, stop
        # button with an enamel rim, and a rubber-backed threshold.
        m.box(s*1.364,2.929,root+.279,s*1.318,3.064,root+.635,'56606b',I)
        for j in range(5):
            y=2.953+j*.019
            m.box(s*1.319,y,root+.31,s*1.313,y+.008,root+.606,'222b36',I)
        m.disc((s*1.359,1.563,root+.616),(-s,0,0),.03,'b9c0c5',I,n=12)
        m.disc((s*1.354,1.563,root+.616),(-s,0,0),.023,'ae3328',I,n=12)
        m.box(s*1.33,1.002,root+.095,s*1.365,1.038,root+.739,'384351',I)
    # Vertical ribs hold the headliner on the inside.
    xs=[-.951,-.594,0,.594,.951]
    xs=[-1.364,-1.277,-1.144]+xs+[1.144,1.277,1.364]
    for a,b in zip(heights,heights[1:]):
        for l,r in zip(xs,xs[1:]):
            tool.face([inner(l,a),inner(r,a),inner(r,b),inner(l,b)],
                      '2e3945' if b<2.5 else '445361',I,(0,0,-1))
    for l,r in zip(xs,xs[1:]):
        m.face([(l,3.196,root),(r,3.196,root),inner(r,3.196),inner(l,3.196)],'c1c9cd',I,(0,-1,0))
        m.face([(l,.997,root),(r,.997,root),inner(r,1),inner(l,1)],'44515a',I,(0,1,0))
    # Sunshade cassette just below the ceiling and driver-card lamp.
    w=.565 if escape else .902
    r=at(w+abs(x),3.036,-.226)[2]
    m.box(x-w,3.01,r-.062,x+w,3.092,r+.043,'2b333c',I)
    m.box(x-w+.029,3.011,r-.067,x+w-.029,3.04,r-.064,'8e9ca3',I)
    m.box(x-w+.021,2.94,r-.019,x+w-.021,3.012,r+.004,'253446',I)
    m.box(x-.078,2.932,r-.031,x+.078,2.95,r+.012,'939fa7',I)
    for s in (-1,1):
        p=root+.346
        m.box(s*.626,3.137,p,s*.745,3.198,p+.44,'5e6a76',I)
        m.box(s*.637,3.13,p+.014,s*.734,3.139,p+.426,'fff3d9','light')
    # Demister slots in the shelf beyond the instrument cluster.
    span=(.477 if escape else .783)
    for i in range(8):
        a=x-span+i*span/4
        b=x-span+(i+1)*span/4
        m.face([(a,1.73,z+.188),(b,1.73,z+.188),inner(b,1.785),inner(a,1.785)],
               '282828@leather',I,(0,1,0))
        # Narrow ducts sit flush with the shelf. The rear edge of this
        # shelf is narrower on DKZ40 to leave the escape leaf unobstructed.
        def vent(q,t):
            X,Y,Z=inner(q,1.785)
            return q,1.732+.055*t,z+.188+t*(Z-z-.188)
        for t in (.34,.43,.52):
            m.face([vent(a+.016,t),vent(b-.016,t),vent(b-.016,t+.036),vent(a+.016,t+.036)],
                   '101d27',I,(0,1,0))
    if escape:
        # Interior face of the asymmetric escape leaf on the older DKZ40.
        for s in (.322,1.044):
            for a,b in zip(heights,heights[1:]):
                m.rod(at(s,a,-.107),at(s,b,-.107),.017,'202d39',I,n=6)
        p=at(.663,1.515,-.151)[2]
        m.box(.496,1.44,p,.826,1.597,p+.058,'27323b',I)
        m.box(.54,1.506,p-.04,.76,1.535,p,'df2631',I)

def _shell(m,key,root,end):
    fast=key=='cd18'
    paint=IVORY if fast else AL
    profile=_fair([(y,d,k,ROOF.get(y,1.42)) for y,d,k in PROFILES[key]])
    shoulder=_fair(SHOULDER)
    rows=[]
    for y,d,k,width in profile:
        row=[(w*width,y,end-d-k*v) for w,v in shoulder]
        row.append((width,y,root))
        rows.append(row)
    for s in (-1,1):
        for j,(row,nxt) in enumerate(zip(rows,rows[1:])):
            for i in range(len(row)-1):
                tri=[(s*x,y,z) for x,y,z in (row[i],row[i+1],nxt[i+1],nxt[i])]
                # Both halves meet at x=0 at the crown, where the last
                # centre fan would otherwise double back into the shell.
                if i==0 and nxt[1][0]==0: tri=tri[:3]
                # Color the sloping crown itself. At its summit the surface
                # is nearly horizontal and an offset mask would disappear.
                cap=(row[0][1]>=3.322 and i<12) or (row[0][1]>=3.175 and i<10)
                m.face(tri,INK if cap else paint,normal=(s,1,1))
    # Use the cut of the assembled surface for fine detail, so even small
    # markings and lamp bezels follow the changing slant of the cab.
    def at(x,y,off=.009):
        j=max(0,min(len(profile)-2,bisect_right(profile,(y,1e9))-1))
        t=(y-profile[j][0])/(profile[j+1][0]-profile[j][0])
        r,q=rows[j:j+2]
        def mix(p,b):
            return p[0]*(1-t)+b[0]*t,p[2]*(1-t)+b[2]*t
        xx=abs(x)
        i=next(i for i in range(len(shoulder)-1) if mix(r[i+1],q[i+1])[0]>=xx-1.e-7)
        centre=mix(r[i],q[i+1])
        (l,z),(u,w)=(mix(r[i],q[i]),centre) if xx<centre[0] and t>0 else (centre,mix(r[i+1],q[i+1]))
        return x,y,z+(w-z)*(xx-l)/(u-l)+off
    return at


def _apron(m,key,root,end):
    fast=key=='cd18'
    paint=IVORY if fast else AL
    dark='343d46' if fast else '686d73'
    d=.50 if fast else .435
    p=end-d
    m.box(-1.212,.679,root,1.212,.916,end-.91,DARK)
    m.box(-1.34,.79,end-1.93,1.34,.913,end-.676,DARK)
    m.box(-1.32,.904,end-1.64,1.32,.982,p-.058,paint)
    m.box(-.573,.347 if fast else .462,end-.786,.573,.917,end-.69,INK)
    for s in (-1,1):
        m.box(s*1.254,.728,root,s*1.406,.916,end-1.108,dark)
        m.box(s*1.295,.696,root,s*1.368,.734,end-1.09,DARK)
        prof=([(.244,.446,1.05,.717),(.28,.522,1.123,.629),(.394,.58,1.23,.498),
               (.66,.583,1.372,.37),(.731,.583,1.407,.332),(.912,.583,1.42,.326)]
              if fast else [(.443,.62,.957,.777),(.523,.578,1.147,.666),
                            (.663,.553,1.303,.477),(.767,.553,1.398,.397),(.916,.553,1.42,.347)])
        def points(r):
            y,a,b,h=r
            return [(s*x,y,end-z) for x,z in [(a,h+.057),(.67,h+.036),(.876,h+.049),
                 (b*.933,h+.199),(b,h+.45),(b,1.419),(1.291,1.727)]]
        for i,(r,n) in enumerate(zip(prof,prof[1:])):
            low,high=points(r),points(n)
            for j in range(6):
                m.face([low[j],low[j+1],high[j+1],high[j]],dark if i>0 else DARK,normal=(s,0,1))
            m.face([low[0],high[0],(s*n[1],n[0],end-.974),(s*r[1],r[0],end-.974)],INK,normal=(-s,0,0))
        # Four tread ribs on a projecting buffing plate, flanking the hitch.
        x=.836 if fast else .923
        y=.818 if fast else .941
        wid=.34 if fast else .523
        z=end-(.327 if fast else .274)
        m.box(s*x-wid/2,y-.107,z-.379,s*x+wid/2,y+.097,z,'555e66')
        for j in range(4):
            h=y-.096+j*.055
            m.box(s*x-wid/2,h,z,s*x+wid/2,h+.032,z+.046,'89959c' if fast else 'a7acb0@metal')
        for j in (0,1):
            m.box(s*1.394,.752,end-1.209-j*.385,s*1.413,.873,end-1.012-j*.385,INK)
        for u in (.417,.512):
            m.rod((s*u,.822,end-.659),(s*.251,.59,end-.289),.034,INK,n=6)
    if fast:
        # The airport fleet retains the lower tie across the apron opening.
        m.box(-.538,.244,end-.789,.538,.292,end-.677,DARK)
    # Exposed centre coupler and offset male cone / female socket.
    h=.684 if fast else .643
    m.rod((0,h,end-.853),(0,h,end-.188),.122,DARK)
    m.box(-.225,h-.143,end-.242,.225,h+.117,end-.096,STEEL)
    m.box(-.212,h-.118,end-.096,.212,h+.1,end-.077,'75808a')
    for s in (-1,1):
        m.rod((s*.106,h,end-.094),(s*.106,h,end-.060),.085,'b1babc',n=10)
        m.disc((s*.106,h,end-.057),(0,0,1),.072,INK,n=10)
    m.rod((-.106,h,end-.061),(-.106,h,end-.012),.056,'515c68',n=10)
    m.box(-.187,h-.201,end-.266,.151,h-.142,end-.077,'37404c')
    m.box(-.129,h-.198,end-.076,.097,h-.163,end-.054,'dbac41')


def _glazing(m,key,at):
    fast=key=='cd18'
    paint=IVORY if fast else AL
    def patch(shape,c,lift=.007,g='body'):
        m.face([at(x,y,lift) for x,y in shape],c,g,(0,0,1))
    def letter(x,y,l,h,text,fg,bg,lift=.021,g='body',font='din'):
        m.label([at(x+i*l/2,y+j*h/2,lift) for i,j in ((-1,1),(-1,-1),(1,-1),(1,1))],
                text,fg,bg,g,font)
    # Project bands in short arcs across the face, retaining the rolled corners.
    def layer(cuts,c,lift,xx=(0,.3,.568,.777,.913,1)):
        split=[]
        for (a,w),(b,u) in zip(cuts,cuts[1:]):
            split.append((a,w))
            for y,_,_ in PROFILES[key]:
                if a<y<b: split.append((y,w+(u-w)*(y-a)/(b-a)))
        split.append(cuts[-1])
        for s in (-1,1):
            for (a,w),(b,u) in zip(split,split[1:]):
                for i,j in zip(xx,xx[1:]):
                    patch([(s*w*i,a),(s*w*j,a),(s*u*j,b),(s*u*i,b)],c,lift)
    if fast:
        layer([(1.259,.72),(1.291,.944),(1.367,1.084),(1.58,1.123),
               (1.62,.99),(1.636,.949),(1.972,.991),(2.409,1.032),
               (2.95,1.074),(3.186,1.079),(3.322,1.0902)],INK,.013)
        # Slim red front marker strip beneath the set number.
        for s in (-1,1):
            for i in range(5):
                x=i*.128
                def p(x,d): return s*x,1.308+.073*x*x+d
                patch([p(x,0),p(x,.028),p(x+.128,.028),p(x+.128,0)],'932736',.02)
        letter(0,1.479,.537,.112,'1 8 0 0 3','e4ebed',INK,.023)
        bottom,top=1.873,2.937
        def width(y): return .853+.074*(y-bottom)
        display=3.164
        badge=1.128
    else:
        layer([(1.719,.773),(1.752,.991),(1.816,1.072),(1.962,1.099),
               (2.215,1.112),(2.71,1.123),(3.0,1.108),(3.175,1.083),
               (3.322,1.0902)],INK,.013)
        bottom,top=1.978,2.983
        def width(y): return .972-.011*(y-bottom)
        display=3.174
        badge=1.338
    # The windshield, compression seal and cab interior are fitted after
    # all painted layers are trimmed by the glazing press.
    # LED destination stripe.
    w=.557 if fast else .44
    layer([(display-.104,w-.019),(display-.083,w),(display+.066,w),
           (display+.099,w-.019)],'0b1018',.022,(0,.593,1))
    letter(0,display,w*1.82,.137,'18 天府机场北' if fast else '1 科学城',
           'ffb361' if fast else 'ff765b','111b23',.039,'light','bold')
    # Flush aluminium cap and exposed fasteners on each wiper pivot.
    # Paired wiper arms and an upright blade at the right edge of the glass.
    bx=.52 if fast else .646
    by=bottom+.446
    oy=bottom-.16
    for i in range(2):
        x=.031+i*.063
        m.rod(at(x,oy,.023),at(x,oy,.075),.034,'53606e',n=7)
        m.disc(at(x,oy,.089),(0,.27,1),.018,'a7acb0@metal',n=8)
        m.disc(at(x,oy,.093),(0,.27,1),.008,'161e2c',n=6)
        m.rod(at(x,oy,.075),at(bx+i*.025,by,.081),.012,'101924',n=5)
        m.rod(at(x,oy,.075),at(x+.155,oy+.187,.082),.02,'19252e',n=5)
    # Laminated wiper with rubber lip and parallel stainless pressure arm.
    for j in range(5):
        y=by-.438+.171*j
        m.rod(at(bx,y,.066),at(bx,y+.171,.066),.012,'0e1720',n=6)
        m.rod(at(bx+.005,y,.082),at(bx+.005,y+.171,.082),.007,'495b68',n=5)
    for t in (-.26,0,.26):
        m.rod(at(bx,by+t,.063),at(bx+.005,by+t,.085),.012,'182634',n=6)
    m.rod(at(bx-.034,by-.034,.077),at(bx+.038,by+.023,.082),.026,'101b26',n=8)
    m.disc(at(bx,by,.104),(0,.42,1),.015,'96a3ad',n=8)
    # Blue wing motif. Build the sweep from its changing chord rather than a decal.
    cols=['194d93','2375af','459dce','a7d9e7']
    for row in range(4):
        def v(t,k):
            return -.216+.433*t+.009*k, badge+.07+.072*sin(pi*t**.67)-.042*t-.024*k*(1-t)
        for j in range(9):
            a,b=j/9,(j+1)/9
            patch([v(a,row),v(b,row),v(b,row+1),v(a,row+1)],cols[row],.01)
    letter(0,badge-.052,.399,.066,'METRO','283848',paint,.009)
    if not fast: letter(0,1.151,.224,.077,'107','263942',paint,.009)
    # Distinctive stacks on the silver cars versus swept lamp enclosures
    # and a U-shaped row of marker LEDs on the airport units.
    for s in (-1,1):
        if fast:
            xs=[.823,.943,1.047,1.123,1.197,1.248]
            for index,col in enumerate(('1d2631','81909e','475564')):
                for a,b in zip(xs,xs[1:]):
                    def corner(x,upper):
                        frac=(x-.823)/.425
                        return s*(x+(.029 if upper else 0)+index*(.018-.032*frac)),(1.558+.063*frac-.019*index if upper else 1.303+.093*frac+.018*index)
                    patch([corner(a,0),corner(b,0),corner(b,1),corner(a,1)],col,.022+index*.009)
            for a,b in zip(xs,xs[1:]):
                def led(x,dh): return s*x,1.346+(x-.823)*.219+dh
                if a>.84:
                    patch([led(a,0),led(a,.024),led(b,.024),led(b,0)],'fa3445',.055,'taillight')
            lamps=[(.953,1.448,.075),(1.127,1.487,.058)]
        else:
            for c,lift,z,w in [('5a6670',.012,1.419,.224),('dde4e3',.025,1.418,.191),('303944',.035,1.427,.156)]:
                xs=[1.122-w/2,1.122,1.122+w/2]
                for a,b in zip(xs,xs[1:]):
                    for j in range(4):
                        h=.716-w*.307
                        def lamp(x,t):return s*x,z+t*h*.25
                        patch([lamp(a,j-2),lamp(b,j-2),lamp(b,j-1),lamp(a,j-1)],c,lift)
            lamps=[(1.122,1.221,.085),(1.122,1.425,.068),(1.122,1.619,.079)]
        for i,(x,y,r) in enumerate(lamps):
            # Continuous annular bezel, silver inner wall and projector lens.
            rear=not fast and i==1
            rings=[(1.09,.052,''),(.981,.068,'b9c1c9'),(.807,.07,'485263'),(.66,.087,'c4cdd5')]
            prev=None
            count=14 if r>.064 else 12
            for rad,h,c in rings:
                pts=[at(s*(x+cos(k*2*pi/count)*r*rad),y+sin(k*2*pi/count)*r*rad,h)
                     for k in range(count)]
                if prev:
                    for k in range(count):
                        m.face((prev[k-1],prev[k],pts[k],pts[k-1]),c,normal=(s*.36,.2,1))
                prev=pts
            m.face(prev,'fa2339' if rear else 'fffce0','taillight' if rear else 'headlight',(s*.36,.2,1))
            if not rear:
                m.disc(at(s*(x-.008),y+.012,.095),(s*.35,.29,1),r*.28,'ffffff','headlight',8)


def _sides(m,key,root):
    fast=key=='cd18'
    paint=IVORY if fast else AL
    for s in (-1,1):
        def sheet(poly,c,d=.006,g='body'):
            m.face([(s*(1.42+d),y,root+t) for t,y in poly],c,g,(s,0,0))
        def bar(a,y,b,h,c,d=.007):
            sheet([(a,y),(a,h),(b,h),(b,y)],c,d)
        if fast:
            # Dark band bows downwards around the lower edge of the cab glass.
            sheet([(0,1.668),(0,2.887),(.918,2.887),(1.106,2.80),(1.279,2.495),
                   (1.733,1.65),(1.435,1.736),(.71,1.823)],BAND)
            sheet([(0,1.532),(0,1.566),(.857,1.793)],GOLD)
            sheet([(0,1.565),(0,1.669),(.877,1.803)],RED)
            sheet([(.04,2.564),(.04,2.523),(1.302,1.895)],'c63437',.009)
            rim=[(.781,1.878),(.781,2.881),(.979,2.861),(1.098,2.776),
                 (1.232,2.518),(1.571,1.836),(1.511,1.797)]
            pane=[(.841,1.916),(.841,2.818),(.946,2.812),(1.045,2.733),
                  (1.164,2.503),(1.487,1.879),(1.429,1.858)]
            m.label(side(s,root+1.22,1.247,.69,.11,1.428),'1180031','23303b',IVORY,font='din')
        else:
            bar(0,1.788,.30,2.849,'303846')
            sheet([(0,1.468),(0,1.756),(1.525,1.756),(1.525,1.23)],SKY)
            sheet([(0,1.468),(0,1.587),(1.525,1.23)],ICE,.009)
            sheet([(.586,1.755),(1.525,1.755),(1.525,1.232)],DEEP,.009)
            rim=[(.773,1.864),(.773,2.812),(.826,2.896),(.914,2.88),
                 (1.114,2.658),(1.326,2.279),(1.433,1.894)]
            pane=[(.822,1.923),(.822,2.797),(.86,2.825),(.898,2.815),
                  (1.068,2.606),(1.27,2.245),(1.362,1.943)]
        sheet(rim,'111a22',.013)
        sheet(pane,'294154',.016)
        sheet([(x,2.041+(y-2.041)*.932) for x,y in pane],'273b4a',.017)
        # Driver entry frame, locking escutcheon, sliding pane and handles.
        for half,bottom,top,c,d in [(.373,1.021,3.012,'414952',.011),(.351,1.04,2.993,paint,.014)]:
            sheet(rounded(.403,(bottom+top)/2,half*2,top-bottom,.053),c,d)
        if fast:
            sheet([(.052,1.676),(.052,2.887),(.754,2.887),(.754,1.824)],BAND,.015)
            sheet([(.052,1.575),(.052,1.682),(.754,1.791)],RED,.016)
            sheet([(.052,1.545),(.052,1.575),(.754,1.791)],GOLD,.016)
        else:
            sheet([(.052,1.458),(.052,1.755),(.754,1.755),(.754,1.352)],SKY,.016)
            sheet([(.052,1.458),(.052,1.574),(.754,1.406),(.754,1.352)],ICE,.017)
            bar(.052,1.788,.754,2.849,'303846',.015)
        for z,y,w,h,c,d in [(.407,2.357,.537,.931,INK,.019),(.407,2.353,.459,.854,'3b5060',.022)]:
            sheet(rounded(z,y,w,h,.04),c,d)
        bar(.158,2.624,.651,2.652,'202a34',.024)
        bar(.158,2.586,.651,2.607,'7591a1',.023)
        bar(.139,1.304,.194,1.508,'404951',.02)
        bar(.155,1.322,.178,1.487,'c0d2d6',.023)
        bar(.537,1.054,.664,1.085,'555d65',.019)
        # Ribbed non-slip sill and lock plate on each crew access door.
        for j in range(4):
            bar(.069+j*.078,1.059,.121+j*.078,1.072,'525f6e',.021)
        m.box(s*1.38,.951,root+.034,s*1.461,.997,root+.801,STEEL)
        m.box(s*1.385,.717,root+.056,s*1.464,.749,root+.759,'899299')
        for y in (1.134,2.787):
            m.box(s*1.439,y,root+.746,s*1.452,y+.114,root+.787,'63707e')
        for y in (1.23,2.41):
            m.box(s*1.44,y,root+.887,s*1.478,y+.021,root+.923,'606e78')
        m.rod((s*1.466,1.24,root+.906),(s*1.466,2.421,root+.906),.014,'a7acb0@metal',n=7)


def decorate(m,key,s,lo,hi,cab):
    # Station the ribbon arcs at the jambs so the door livery meets both ends.
    if hi-lo<.28: return
    fast=key=='cd18'
    def knot(u):
        q=sin(pi*u)**2
        if fast:
            return [1.532-.333*q,1.565-.278*q,1.668-.14*q]
        return [1.468-.194*q,1.587-.138*q,1.756-.121*q]
    for i in range(16):
        def row(j):
            t=j/16
            return [(s*1.424,y,lo+(hi-lo)*t) for y in [1.02]+knot(t)+([1.832] if fast else [1.762])]
        a,b=row(i),row(i+1)
        for t,c in enumerate((IVORY,GOLD,RED,BAND) if fast else (AL,ICE,SKY,AL)):
            m.face([a[t],a[t+1],b[t+1],b[t]],c,normal=(s,0,0))


def desk(key):
    return (1.58 if key=='cd18' else 1.22,0.)


def front(m,key,root,end):
    fast=key=='cd18'
    if fast:
        front=[_window(1.873,2.937,-.853,.853,-.932,.932,.097)]
        quarter=[(1.926,.856,1.399),(1.952,.856,1.413),
                 (2.464,.856,1.16),(2.72,.856,1.024),(2.793,.856,.936)]
    else:
        front=[_window(1.978,2.983,-.972,.972,-.96,.96,.092)]
        quarter=[(1.968,.846,1.327),(2.22,.846,1.236),
                 (2.59,.846,1.044),(2.787,.846,.884)]
    sides=[_window(1.94,2.765,.196,.617,.196,.617,.04),quarter]
    tool=_CabPress(m,root,front,sides)
    at=_shell(tool,key,root,end)
    _sides(tool,key,root)
    _glazing(tool,key,at)
    _apron(m,key,root,end)
    z,x=desk(key)
    _liner(tool,root,at,root+z,x)
    _laminate(m,front,sides,at,root,fast)
