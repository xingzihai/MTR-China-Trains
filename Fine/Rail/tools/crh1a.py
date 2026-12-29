"""The early CRH1A cab. Horizontal sections follow the edge of the black mask."""
from bisect import bisect_right
from math import cos, sin, tau
from mesh import add, mul
from coaches import rounded, side

NOSE = 4.9
WHITE, BLUE, BAND = 'e9eef1', '1768ad', '263544'
BANDS = [(1.599,WHITE),(1.741,BLUE),(1.796,WHITE),(2.828,BAND),(3.09,WHITE)]
BLACK, MASK, HATCH = '101823','182332','59646c'

# Height, setback of the centre, width of the half mask, total half-width,
# setback of the shoulder, and curvature of the face. The last rows close
# onto the stainless steel car's roof profile.
LEVELS = [
    (.577,.294,.565,1.186,1.985,.067),
    (.624,.16,.591,1.251,1.985,.065),
    (.696,.073,.61,1.329,1.985,.063),
    (.77,.043,.617,1.378,1.985,.06),
    (.91,.027,.62,1.42,2.045,.059),
    (1.08,.023,.634,1.42,2.07,.058),
    (1.335,.039,.672,1.42,2.08,.052),
    (1.475,.059,.691,1.42,2.09,.05),
    (1.497,.062,.694,1.42,2.09,.05),
    (1.599,.082,.711,1.42,2.105,.051),
    (1.741,.118,.732,1.42,2.13,.055),
    (1.996,.207,.77,1.42,2.165,.059),
    (2.025,.22,.774,1.42,2.172,.059),
    (2.164,.29,.795,1.42,2.22,.064),
    (2.565,.516,.852,1.42,2.29,.076),
    (2.98,.751,.923,1.42,2.374,.084),
    (3.09,.813,.941,1.42,2.408,.087),
    (3.175,.869,.955,1.417,2.436,.089),
    (3.322,.977,.977,1.38,2.51,.091),
    (3.454,1.121,.99,1.281,2.568,.095),
    (3.54,1.307,.953,1.116,2.644,.083),
    (3.582,1.53,.755,.87,2.714,.057),
    (3.608,1.722,.389,.51,2.784,.021),
    (3.616,1.92,0,0,2.854,0),
]
BEND = [(.223,.036),(.45,.094),(.653,.18),(.814,.298),
        (.918,.441),(.976,.61),(.997,.798),(1,1)]


def mix(p,q,t):
    return add(mul(p,1-t),mul(q,t))


# Both intercity cabs are lofted through horizontal stations. Restrict
# section tangents to avoid pushing flanks out past the coach loading gauge.
def _pchip(table, heights):
    from bisect import bisect_right
    x = [r[0] for r in table]
    dx = [b-a for a,b in zip(x,x[1:])]
    curves = []
    for col in list(zip(*table))[1:]:
        sec = [(b-a)/d for a,b,d in zip(col,col[1:],dx)]
        slopes = [sec[0]]
        for a,b,p,q in zip(sec,sec[1:],dx,dx[1:]):
            slopes.append(0. if a*b<=0 else 3*(p+q)/((p+2*q)/a+(q+2*p)/b))
        curves.append((col,slopes+[sec[-1]]))
    out = []
    for u in heights:
        j = max(0, min(len(dx)-1,bisect_right(x,u)-1))
        f = (u-x[j])/dx[j]
        c = f*f*(3-2*f)
        out.append((u,)+tuple((1-c)*v[j]+c*v[j+1]+dx[j]*f*(1-f)*((1-f)*s[j]-f*s[j+1])
                               for v,s in curves))
    return out


def _round(d,y,w,h,r):
    ring=[]
    for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(4):
            a=tau*(i+j/3)/4
            ring.append((d+u*(w/2-r)+r*cos(a),y+v*(h/2-r)+r*sin(a)))
    return ring


def _inside(pt,root):
    x,y,z=pt
    return (x*.945,y,root+.983*(z-root))


def _sidewindows(m,end,root,s,panes):
    """Cut the real side and its liner at matching points on the cab skin.
    Clip in (distance from buffer, height), carrying the shell's X coordinate
    exactly through each edge of the cut, including a curved quarterlight.
    """
    from aperture import planes,split
    windows=[]
    for poly in panes:
        ds,ys=zip(*poly)
        windows.append((min(ds),max(ds),min(ys),max(ys),planes(poly)))
    def draw(points,col,n,liner=None,coat=False):
        def panel(q,glass=False):
            if glass:
                m.face(q,'2343586a','glass',n)
                m.face([(x-.009*s,y,z) for x,y,z in q],'8db2cb24','glass',mul(n,-1))
            else:
                m.face(q,col,'body',n)
                if liner:
                    m.face([_inside(v,root) for v in q],liner,'interior',mul(n,-1))
        corners=[(end-z,y,x) for x,y,z in points]
        ds,ys,xx=zip(*corners)
        edges=[e for lo,hi,y1,y2,e in windows
               if min(ds)<hi and max(ds)>lo and min(ys)<y2 and max(ys)>y1]
        if not edges or max(map(abs,xx))<.8:
            panel(points)
            return
        def unpack(poly):return [(x,y,end-d) for d,y,x in poly]
        for j in range(1,len(corners)-1):
            parts=[[corners[0],corners[j],corners[j+1]]]
            for e in edges:
                todo=[]
                for tri in parts:
                    outer,hole=split(tri,e)
                    if hole and len(hole)>=3 and not coat:panel(unpack(hole),True)
                    todo.extend(p for p in outer if len(p)>=3)
                parts=todo
            for tri in parts:panel(unpack(tri))
    return draw


def _seal(m,outer,inner,s,root):
    """Pair a fine alloy strip with a deep black compression seal."""
    rim=[_inside(p,root) for p in inner]
    for i in range(len(inner)):
        m.face([outer[i-1],outer[i],inner[i],inner[i-1]],'111c28',normal=(s,0,0))
        m.face([inner[i-1],inner[i],rim[i],rim[i-1]],'293744','interior',
               (0,2.59-inner[i][1],(min(v[2] for v in inner)+max(v[2] for v in inner))*.5-inner[i][2]))
        m.face([_inside(outer[i-1],root),_inside(outer[i],root),rim[i],rim[i-1]],'364959','interior',(-s,0,0))


def _lining(y,front):
    if not .91<=y<3.175:return None
    if y<1.80:return '3a4d5b' if y<1.58 else '5c6972'
    if y>=3.09:return '455561'
    return ('243543' if y<2.17 else '354859') if front else 'a1aeb7'


def _furnish(m,root,z,roof,s,lip):
    """Padded cowl under the windscreen, demisters and overhead equipment."""
    I='interior'
    ledge=z+.278
    # Lining of the roof slopes away above the driver to a recessed blind.
    roof=[_inside(v,root) for v in roof]
    m.face(roof+[(0,roof[0][1],root)],'c8d0d2',I,(0,-1,0))
    top=roof[0][1]
    if s==1 and top>3.2:
        m.box(-1.28,3.15,root+.004,1.28,top,root+.034,'a3b2bc',I)
    m.box(s*.714,3.116,root+.04,s*1.25,top,z-.32,'798b95',I)
    m.box(s*.763,3.105,root+.12,s*1.174,3.116,z-.49,'a4acb5',I)
    m.box(s*.842,3.1,root+.19,s*.95,3.107,z-.566,'fff3d7','light')
    for k in range(5):
        x=s*(.993+k*.028)
        m.box(x,3.098,z-1.01,x+.012*s,3.105,z-.551,'384955',I)
    m.box(s*.036,3.118,z-.425,s*.686,top,z+.048,'536572',I)
    m.box(s*.051,3.102,z-.288,s*.657,3.12,z-.154,'2c3e4c',I)
    m.box(s*.065,3.098,z-.266,s*.621,3.102,z-.18,'ffefd7','light')
    # Blanking plates at the sides of the driver's desk.
    m.box(s*.824,1.002,root+.08,s*1.337,1.514,root+.35,'43586b',I)
    m.box(s*1.228,1.574,root+.145,s*1.346,1.842,z+.167,'546777',I)
    m.rod((s*1.177,1.92,root+.285),(s*1.177,1.92,z-.235),.021,'acb9bd@metal',I)
    for c in (root+.285,z-.235):
        m.rod((s*1.177,1.92,c),(s*1.341,1.92,c),.021,'8997a4',I)
    # Leather-covered deck tapers to the exact bottom edge of the glass.
    bottom=[_inside(v,root) for v in lip]
    # One coherent grain orientation across the entire fan of fillets.
    from finishes import texture
    corners=texture(m.atlas,'333d47@leather',[(0,0,0),(1.36,0,2)])
    (u,v),(U,V)=corners
    # The last strakes wrap behind the desk on the CRH1A. Include both
    # extremities of the cowl in the UV footprint of the leather grain.
    back=min(ledge,min(p[2] for p in bottom))
    front=max(ledge,max(p[2] for p in bottom))
    span=max(1.36,max(abs(p[0]) for p in bottom))
    for a,b in zip(bottom,bottom[1:]):
        quad=[(a[0],1.753,ledge),(b[0],1.753,ledge),b,a]
        uv=[(u+(U-u)*(t-back)/(front-back),v+(V-v)*abs(x)/span) for x,_,t in quad]
        m.face(quad,None,I,(0,1,-.2),uv)
    if s>0:m.box(-1.325,1.003,ledge,1.325,1.754,ledge+.043,'374858',I)
    if s==1:m.rod((-1.31,1.752,ledge),(1.31,1.752,ledge),.016,'252d36',I,n=9)
    m.face([bottom[-1],(s*1.3419,1.71,bottom[-1][2]),(s*1.3419,1.71,ledge),(s*1.3419,1.753,ledge)],'253543',I,(-s,0,0))
    for k in range(7):
        a=bottom[0]
        def demist(x,f):
            return (s*x,1.76+(a[1]-1.753)*f,ledge+(a[2]-ledge)*f)
        start=.103+k*.084
        m.face([demist(x,f) for x,f in [(start,.54),(start,.67),(start+.063,.67),(start+.063,.54)]],
               '131d26',I,(0,1,0))


def desk(key):
    return 2.64,0.


def front(m,root,end):
    assert abs((end-root)-NOSE)<.001
    # Vary the width of the central tracts with the station. Four tracks
    # carry etched edge bands and the recessed rubber surround. No separate
    # opaque cap remains behind the windscreen.
    glazing=[(2.16,.619),(2.164,.641),(2.18,.664),(2.201,.674),
             (2.565,.733),(2.988,.797),(3.016,.796),(3.032,.783),(3.04,.758)]
    extra=[.591,.66,.729,.828,.99,1.885,2.127,2.303,2.704,2.842,3.07,3.244,3.39,3.494,3.562,3.595,3.613]
    heights=sorted(set(extra+[r[0] for r in LEVELS+glazing]))
    ys=[r[0] for r in LEVELS]
    levels=_pchip(LEVELS,heights)
    edge={y:g for y,g in _pchip(glazing,[y for y in heights if 2.16<=y<=3.04])}
    bends=_pchip([(i,u,v) for i,(u,v) in enumerate([(0,0)]+BEND)],[i/2 for i in range(1,17)])
    mask,shoulder=8,24
    rows=[]
    for y,d,c,w,p,k in levels:
        h=edge.get(y,.824*c)
        xx=[0,.20*h,.39*h,.57*h,.74*h,.90*h,h,h+(c-h)*.26,c]
        row=[(x,y,end-d-(k*(x/c)**2 if c else 0)) for x in xx]
        row.extend((c+(w-c)*u,y,end-d-k-(p-d-k)*v) for _,u,v in bends)
        row.extend(((w,y,end-3.68),(w,y,root)))
        rows.append(row)
    def point(x,y,lift=.008):
        i=bisect_right(heights,y)-1
        t = (y-heights[i])/(heights[i+1]-heights[i])
        j = next(j for j in range(shoulder) if mix(rows[i][j+1],rows[i+1][j+1],t)[0]>=abs(x))
        a,b = rows[i][j:j+2]
        c,d = rows[i+1][j:j+2]
        # Intersect the triangle split from the inboard lower corner to
        # the upper outboard one. This also keeps small hatches flush.
        mid = mix(a,d,t)
        if abs(x) <= mid[0] and t>0:
            left,right = mix(a,c,t),mid
        else:
            left,right = mid,mix(b,d,t)
        f = (abs(x)-left[0])/(right[0]-left[0])
        return (x,y,mix(left,right,f)[2]+lift)

    def stamp(poly,col,lift=.008,g='body'):
        m.face([point(x,y,lift) for x,y in poly],col,g,(0,0,1))

    def screen(lines,col,lift=.009):
        for (y,w),(v,h) in zip(lines,lines[1:]):
            for u,k in zip((0,.35,.68,.957),(.35,.68,.957,1)):
                stamp([(s*u*w,y),(s*k*w,y),(s*k*h,v),(s*u*h,v)],col,lift)

    for s in (-1,1):
        def pos(p): return (s*p[0],p[1],p[2])
        sidepane=_round(3.097,2.589,.567,.822,.064)
        shell=_sidewindows(m,end,root,s,[sidepane])
        for band,(a,b) in enumerate(zip(rows,rows[1:])):
            y=heights[band]
            i=bisect_right(ys,y)-1
            for j in range(len(a)-1):
                if i<3 and j>=shoulder:continue
                col = WHITE
                if i<4: col = ['93a0aa','aab5bd','c8d0d6','d9e0e4'][i]
                if j<mask and 6<=i<21:
                    col = BLACK if i in (6,11,12) else MASK
                if i==7 and j<shoulder: col = '394753'
                if i>=17 and j>=shoulder:
                    col = ['dde2e5','d6dbdf','cdd4da','bbc3cb','b2bbc3','a6b0b9'][i-17]
                if i==9 and j==shoulder: col = BLUE
                if 9<=i<=15 and j==shoulder+1:
                    if i==9:
                        lo=1.599
                        for hi,tint in BANDS[1:]:
                            m.face(side(s,root+.61,(lo+hi)/2,1.22,hi-lo,1.42),tint)
                            lo=hi
                        m.face(side(-s,root+.61,2.3445,1.22,1.491,-1.342),'aebac1','interior')
                    continue
                if i==9 and mask+6<=j<shoulder:
                    t=(0,.045,.09,.185,.28,.409,.538,.692,.846,.923,1)
                    p=pos(mix(a[j],b[j],t[j-mask-6]))
                    q=pos(mix(a[j+1],b[j+1],t[j-mask-5]))
                    m.face([p,q,pos(b[j+1]),pos(b[j])],WHITE,normal=(s,0,1))
                    m.face([pos(a[j]),pos(a[j+1]),q,p],BLUE,normal=(s,0,1))
                    m.face([_inside(pos(v),root) for v in [a[j],a[j+1],b[j+1],b[j]]],
                           '5c6972','interior',(-s,0,-1))
                    continue
                q = [pos(a[j]),pos(a[j+1]),pos(b[j+1]),pos(b[j])]
                n=(s,.2 if i>15 else 0,1)
                if 2.16<=y<3.04 and j<6:
                    shade='183b586f' if y>=2.842 else '223f555f'
                    m.face(q,shade,'glass',(0,.5,1))
                    m.face([(x,v,z-.008) for x,v,z in q],'7baac429','glass',(0,-.5,-1))
                    continue
                if 2.127<=y<3.07 and j<7: col='0e1721'
                shell(q,col,n,_lining(y,j<mask+10))
        # Recess extends from the outside gasket to the sprung binnacle trim.
        lo,hi=heights.index(2.16),heights.index(3.04)
        opening=[pos(p) for p in rows[lo][:7]]+[pos(r[6]) for r in rows[lo+1:hi+1]]+[pos(p) for p in rows[hi][5::-1]]
        for a,b in zip(opening,opening[1:]):
            n=(-a[0],2.6-a[1],0)
            m.face([a,b,_inside(b,root),_inside(a,root)],'233443','interior',n)
            m.rod(add(a,(0,0,.004)),add(b,(0,0,.004)),.008,'344352',n=5)
        _furnish(m,root,root+desk('crh1a')[0],
                 [pos(v) for v in rows[heights.index(3.175)]],s,
                 [pos(v) for v in rows[heights.index(2.025)][:shoulder+1]])
        # Undertray, bogie cutaway and a separate low, bowed obstacle guard.
        bottom = rows[0][:shoulder+1]
        m.face([pos(p) for p in bottom]+[(0,.577,end-1.985)],'46535f',normal=(0,-1,0))
        m.face([(0,.577,end-1.985)]+[pos(r[shoulder]) for r in rows[:heights.index(.77)+1]]+
               [(0,.77,end-1.985)],HATCH,normal=(0,0,-1))
        m.face([(0,.77,end-1.985),pos(rows[heights.index(.77)][shoulder]),pos(rows[heights.index(.77)][-1]),(0,.77,root)],
               '3e4a53',normal=(0,-1,0))
        blade = [(0,0),(.49,.014),(.851,.075),(1.05,.156),(1.149,.299),(1.167,.547),(1.167,1.204)]
        for (x,u),(X,v) in zip(blade,blade[1:]):
            for y,h,r,t,col in [(.261,.306,.43,.436,'616d77'),(.306,.53,.436,.473,'b1bdc6'),
                                (.53,.608,.473,.511,'9aa8b3')]:
                m.face([(s*x,y,end-r-u),(s*X,y,end-r-v),(s*X,h,end-t-v),
                        (s*x,h,end-t-u)],col,normal=(s,0,1))
        m.face([(s*x,.261,end-.43-u) for x,u in blade]+[(0,.261,end-1.634)],
               '53616e',normal=(0,-1,0))
        m.face([(0,.261,end-1.634),(s*1.167,.261,end-1.634),
                (s*1.167,.608,end-1.715),(0,.608,end-1.715)],HATCH,normal=(0,0,-1))

        for i in range(heights.index(.77),heights.index(1.475)):
            x,y,z=pos(rows[i][shoulder])
            u,v,w=pos(rows[i+1][shoulder])
            m.face([(x+.005*s,y,z),(x+.005*s,y,z-.013),
                    (u+.005*s,v,w-.013),(u+.005*s,v,w)],HATCH,normal=(s,0,0))

        # Three circular optics in each upright recess. Red upper markers
        # are lit on the trailing cab. The two lower lamps light forwards.
        for lift,col,x0,x1,w,y0,y1 in [(.012,'080f16',.595,.665,.105,1.521,1.965),
                                      (.022,'536676',.595,.665,.088,1.543,1.94)]:
            stamp([(s*(x0-w),y0),(s*(x0+w),y0),(s*(x1+w),y1),(s*(x1-w),y1)],col,lift)
        for k in range(3):
            x,y = s*(.607+.021*k),1.608+.133*k
            tail = k==2
            r = [.062,.054,.05][k]
            for z,rad,col,g in [(.026,r+.007,'111c28','body'),(.03,r,'b2bdc3','body'),
                                 (.035,r-.01,'773239' if tail else '697c89','body'),
                                 (.041,r-.015,'ff303b' if tail else 'fff5d6','taillight' if tail else 'headlight')]:
                stamp([(x+rad*cos(j*tau/20),y+rad*sin(j*tau/20)) for j in range(20)],col,z,g)
            m.disc(point(x-.009,y+.011,.046),(s*.21,.27,1),r*.22,'ff9995' if tail else 'ffffff',g,n=10)
            m.disc(point(x-.004,y+.006,.052),(s*.21,.27,1),r-.009,'bacdd233','glass',n=13)
        for y in (1.607,1.916):
            x = s*(.421+.13*(y-1.607))
            m.disc(point(x,y,.016),(0,.3,1),.012,'a7b5bf',n=7)

        # The removable coupler cover follows the lower bulb. A narrow
        # break in the livery separates the cover from the surrounding cowl.
        for i in range(6):
            y,c = LEVELS[i][0],LEVELS[i][2]
            v,h = LEVELS[i+1][0],LEVELS[i+1][2]
            stamp([(s*c,y),(s*(c+.014),y),(s*(h+.014),v),(s*h,v)],HATCH)
        screen([(1.326,.672),(1.338,.673)],'495760')
        for i in range(6):
            y=.821+i*.035
            for x,X in ((.817,.886),(.886,.947),(.947,1.003)):
                stamp([(s*x,y),(s*X,y),(s*X,y+.018),(s*x,y+.018)],'32404a',.011)
        # Cab window and rain deflector, mirror, and the three swept arcs.
        def flank(poly,col,d=.006):
            m.face([(s*(1.42+d),y,end-z) for z,y in poly],col,normal=(s,0,0))
        flank(rounded(3.648,2.42,.009,1.34,0),'98a4b0')
        flank(rounded(3.648,1.24,.009,.66,0),'98a4b0')
        flank(rounded(2.543,1.134,.199,.289,.018),'879098')
        flank(rounded(2.543,1.134,.178,.266,.012),WHITE,.01)
        for h in (1.046,1.223):
            flank(rounded(2.548,h,.077,.018,.006),HATCH,.014)
        flank(rounded(3.248,3.083,1.043,.019,0),'626e79')
        def lip(points,x):return [(s*x,y,end-z) for z,y in points]
        _seal(m,lip(_round(3.097,2.589,.652,.909,.092),1.425),lip(sidepane,1.427),s,root)
        for y in (2.125,3.026):
            m.rod((s*1.429,y,end-3.368),(s*1.429,y,end-2.833),.009,'83929b',n=6)
        m.box(s*1.415,2.962,end-3.547,s*1.47,3.071,end-3.297,'a1aeb7')
        m.box(s*1.467,2.922,end-3.531,s*1.518,3.06,end-3.342,'657887')
        m.box(s*1.49,2.939,end-3.544,s*1.51,3.05,end-3.524,'2b3b46')
        m.label(side(s,end-3.323,1.949,.575,.24,1.426),'CRH','27385e',WHITE,font='din')
        for k in range(3):
            arc = [(2.98-.142*k,2.089-.009*k),(2.896-.15*k,2.003),
                   (2.913-.127*k,1.894),(3.003-.113*k,1.8-.003*k)]
            for (z,y),(u,v),a,b in zip(arc,arc[1:],(.012,.062,.066),(.062,.066,.019)):
                flank([(z,y),(z-a,y),(u-b,v),(u,v)],'234e93',.018)
        m.box(s*.896,3.532,root,s*.939,3.604,end-2.95,'abb5bc')

    # Complete the surround of the top spotlight and the lifting hatch.
    for w,h,col,lift in [(.236,.17,'111822',.024),(.208,.131,'586878',.035)]:
        stamp(rounded(0,3.309,w*2,h,.02),col,lift)
    m.rod(add(point(0,3.31,.047),(0,-.06552,-.08)),point(0,3.31,.047),.098,'394958',n=16)
    for lift,r,col,g in [(.051,.095,'9babb7','body'),(.061,.081,'cad4d7','body'),
                         (.071,.069,'fff3c9','headlight')]:
        m.disc(point(0,3.31,lift),(0,.819,1),r,col,g,n=16)
    m.label([point(x,y,.034) for x,y in [(-.403,1.836),(-.403,1.647),(.403,1.647),(.403,1.836)]],
            '和 谐 号','ecf4f9',MASK,font='serif')
    for w,h,col,lift in [(.229,.226,'74818b',.012),(.206,.203,WHITE,.019)]:
        stamp(rounded(.876,1.196,w,h,.017),col,lift)
    for x in (.802,.95):
        for y in (1.119,1.272):
            m.disc(point(x,y,.024),(.4,0,1),.012,HATCH,n=7)
    stamp([(-.097,.633),(-.074,.704),(.074,.704),(.097,.633)],BLACK,.016)
    stamp([(-.096,1.492),(-.06,1.527),(.06,1.527),(.096,1.492)],'080f16',.016)
    # Paired link arms drive a single long blade, parked on the left.
    for x,y,X,Y,r in [(-.056,2.023,-.649,2.471,.015),(.036,2.023,-.642,2.537,.013),
                      (-.635,2.259,-.673,2.875,.017),(-.651,2.443,-.65,2.551,.026)]:
        m.rod(point(x,y,.081),point(X,Y,.081),r,'0b141c',n=8)
    for x in (-.056,.036):
        m.rod(point(x,2.023,.016),point(x,2.023,.092),.032,'26353f',n=8)
    for x,y in [(-.65,2.492),(-.055,2.024),(.032,2.025)]:
        m.disc(point(x,y,.113),(0,.49,1),.017,'677682',n=9)
    for y in (2.354,2.597,2.793):
        m.rod(point(-.642,y,.055),point(-.67,y,.083),.014,'263542',n=6)
    m.rod(point(-.64,2.249,.049),point(-.674,2.883,.049),.012,'343e45',n=8)
