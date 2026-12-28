"""CRH6A, Guangzhou–Zhuhai intercity colours. Longitudinal distances run aft."""
from bisect import bisect_right
from math import sqrt, acos, cos

from mesh import add, mul, unit
from crh1a import _pchip, _inside, _furnish, _round, _sidewindows, _lining, _seal
from coaches import SIL, BAND, rounded

NOSE = 5.40
BLUE = '1456ae'
BANDS = [(1.66, SIL), (1.76, BLUE), (1.803, SIL), (2.883, BAND), (3.09, SIL)]

# Horizontal sections. The last two abscissae follow the hatch, then the
# windscreen surround and its inset glass. The roof returns to the coach arc.
# height / half-beam / depth at centre / depth at side / surround / glass
_LEVELS = [
    (.522, 1.097, .63,  2.03, .27,  .18),
    (.555, 1.152, .39,  1.97, .42,  .29),
    (.607, 1.224, .226, 1.91, .58,  .39),
    (.691, 1.305, .104, 1.85, .705, .54),
    (.774, 1.393, .038, 1.83, .765, .63),
    (.910, 1.420, .006, 1.84, .798, .67),
    (1.05, 1.420, .018, 1.85, .797, .67),
    (1.22, 1.420, .066, 1.89, .762, .64),
    (1.39, 1.420, .138, 1.93, .706, .59),
    (1.53, 1.420, .224, 1.99, .63,  .53),
    (1.61, 1.420, .282, 2.03, .536, .45),
    (1.65, 1.420, .316, 2.06, .397, .33),
    (1.69, 1.420, .35,  2.09, .43,  .31),
    (1.716,1.420, .374, 2.11, .496, .34),
    (1.768,1.420, .42,  2.15, .544, .38),
    (1.90, 1.420, .54,  2.23, .595, .40),
    (1.99, 1.420, .627, 2.29, .627, .412),
    (2.09, 1.420, .723, 2.37, .662, .297),
    (2.116,1.420, .749, 2.39, .67,  .384),
    (2.17, 1.420, .805, 2.44, .688, .443),
    (2.32, 1.420, .966, 2.57, .742, .496),
    (2.54, 1.420,1.21,  2.76, .816, .568),
    (2.80, 1.420,1.516, 2.99, .899, .658),
    (3.00, 1.420,1.79,  3.18, .956, .72),
    (3.09, 1.420,1.925, 3.27, .978, .741),
    (3.175,1.417,2.06,  3.36, .997, .756),
    (3.245,1.39938,2.183, 3.436,1.013,.733),
    (3.28, 1.39057,2.249, 3.48, 1.021,.643),
    (3.322,1.38, 2.33,  3.53, 1.027,.637),
    (3.454,1.281,2.613, 3.67, 1.014,.669),
    (3.540,1.116,2.869, 3.78, .962, .652),
    (3.582,.870, 3.071, 3.89, .782, .53),
    (3.608,.510, 3.316, 4.00, .43,  .28),
    (3.616,0.,   3.59,  4.13, 0.,   0.),
]


_SIDE = 24


def desk(key):
    return 2.58,0.


def _stations():
    extra=[.539,.579,.647,.734,.829,.985,1.461,2.197,2.664,3.357,3.51,3.571,3.612]
    return _pchip(_LEVELS,sorted(set(extra+[row[0] for row in _LEVELS])))


def _arc(y, width, nose, aft, mask, glass):
    """Coordinates of half a level, stored as (x, y, distance from tip)."""
    if width == 0:
        return [(0, y, nose)] * (_SIDE+1) + [(0, y, NOSE)]
    # The profile is almost flat between the lights, more curved at the cheeks.
    lead = [.006, glass*.46, glass*.81, glass-.018, glass, glass+.042,
            (glass+mask)*.5+.012, mask-.018, mask]
    # Preserve ordering across the narrow tip and the underslung pilot.
    for j in range(len(lead)-2,-1,-1):
        lead[j]=min(lead[j],lead[j+1]-.004)
    # Uniform angular intervals maintain the rounding where the hatch
    # narrows abruptly below the lamp bank.
    alpha = acos(mask/width)
    xx = [0] + lead + [width*cos(alpha*i/15) for i in range(14,-1,-1)]
    # Open the underside aft of the pilot to expose the forward bogie.
    if y < .774:
        stop = 2.32 + (y-.522)*1.19
    else:
        stop = NOSE
    return [(x, y, nose+(aft-nose)*(1-sqrt(max(0, 1-(x/width)**2)))**1.15)
            for x in xx] + [(width, y, stop)]


def _shade(y, j):
    if y < 1.69:
        if y < 1.65 and j in (0, 8) and y >= .555:
            return '798791' if j == 8 else 'a2acb3'
        if j < 9 and (.522 <= y < .555 or 1.65 <= y < 1.69):
            return 'acb5bc'
        if y < .774 and j >= _SIDE-3:
            return '74828e' if y < .691 else '94a1ab'
        if j >= _SIDE-1 and y < .91:
            return 'bdc6ce' if y >= .774 else '65737d'
        return SIL
    if j >= 9:
        if j == _SIDE and y >= 3.54:
            return 'b2bbc3'
        return SIL
    if y >= 3.54:
        return '3c4956' if y < 3.582 else '4b5661'
    if j == 8:
        return '38434e'
    if y < 1.90:
        return '303b47'
    if 2.09 <= y < 3.28 and j == 5:return '0b141e'
    return '18212a' if y < 3.322 else '273341'


def _pilot(m, end, s):
    # The short grey obstacle deflector recedes at the corners and at its top.
    for x, x1 in zip((0, .55, .89, 1.07), (.55, .89, 1.07, 1.175)):
        def edge(u, y):
            return (s*u, y, end - .76 - .4*u*u - (y-.23)*.67)
        for lo, hi, color in ((.235,.264,'36424e'), (.264,.514,'64737f'), (.514,.66,'46535f')):
            m.face([edge(x,lo),edge(x1,lo),edge(x1,hi),edge(x,hi)], color, normal=(s*.38,.4,1))
        m.face([edge(x,.235),edge(x1,.235),(s*x1,.235,end-2.44),(s*x,.235,end-2.44)],
               '343f49',normal=(0,-1,0))
    m.face([edge(1.175,.235),edge(1.175,.66),(s*1.175,.66,end-2.738),
            (s*1.175,.235,end-2.44)],'54626d',normal=(s,0,0))
    m.face([(s*1.175,.235,end-2.44),(0,.235,end-2.44),
            (0,.66,end-2.738),(s*1.175,.66,end-2.738)],'3e4955',normal=(0,0,-1))


def front(m, root, end):
    assert abs(end-root-NOSE) < .01
    loft=_stations()
    levels=[_arc(*row) for row in loft]
    heights=[r[0] for r in loft]
    # Convex sections in depth/height define through-apertures in the
    # outer metal, the interior moulding and finally the painted band.
    door_lite=_round(4.15,2.553,.295,.469,.045)
    quarter=[(1.727,2.399),(1.991,2.399),(2.228,2.519),(2.854,2.873),
             (2.867,2.904),(2.790,3.018),(2.749,3.018),(2.238,2.765),(1.884,2.537)]


    for s in (-1, 1):
        def world(p):
            return (s*p[0], p[1], end-p[2])

        def at(v, y, axis=0):
            # Project trim onto the exact triangular skin, either from the
            # front (x) or from the side (depth), including the cheek radius.
            i = bisect_right(heights,y)-1
            t = (y-heights[i]) / (heights[i+1]-heights[i])
            below, above = levels[i], levels[i+1]
            def blend(a,b):
                return add(mul(a,1-t),mul(b,t))
            line = [blend(a,b) for a,b in zip(below,above)]
            j = max(0, min(_SIDE, bisect_right([q[axis] for q in line],v)-1))
            diag = blend(below[j],above[j+1])
            a,b = (line[j],diag) if v < diag[axis] else (diag,line[j+1])
            if b[axis] == a[axis]:
                return world(a)
            f = (v-a[axis])/(b[axis]-a[axis])
            return world(add(mul(a,1-f),mul(b,f)))

        shell=_sidewindows(m,end,root,s,[door_lite,quarter])
        for a,b in zip(levels,levels[1:]):
            for j in range(_SIDE+1):
                # Consistent triangulation fixes the diagonal used by at().
                points = [world(q) for q in (a[j],a[j+1],b[j+1],b[j])]
                if s < 0:
                    points = [points[0],points[3],points[2],points[1]]
                y=a[0][1]
                n=(s*.43,.72 if y>1.14 else -.34,1)
                if 2.09<=y<3.28 and j<5:
                    col='1d394c89' if y>=3.09 else '21456367' if y>=2.32 else '1f3e566f'
                    m.face(points,col,'glass',n)
                    m.face([(u,v,w-.007) for u,v,w in points],'85b5d024','glass',mul(n,-1))
                else:
                    shell(points,_shade(y,j),n,'455561' if 3.175<=y<3.322 else _lining(y,j<_SIDE-5))
        lo,hi=heights.index(2.09),heights.index(3.28)
        window=([world(p) for p in levels[lo][:6]]+[world(r[5]) for r in levels[lo+1:hi+1]]+
                [world(p) for p in levels[hi][4::-1]])
        for a,b in zip(window,window[1:]):
            m.face([a,b,_inside(b,root),_inside(a,root)],'242e3b','interior',(-a[0],2.6-a[1],0))
            m.rod(add(a,(0,.004,.003)),add(b,(0,.004,.003)),.008,'334155',n=5)
        _furnish(m,root,root+desk('crh6a')[0],
                 [world(p) for p in levels[heights.index(3.322)]],s,
                 [world(p) for p in levels[lo][:_SIDE+1]])

        bottom = [world(p) for p in levels[0]]
        m.face(bottom + [(0,.522,bottom[-1][2])], '424e58', normal=(0,-1,0))
        for a,b in zip(levels,levels[1:]):
            if a[0][1] >= .774:
                break
            x,y,z = world(a[-1])
            u,v,w = world(b[-1])
            m.face([(0,y,z),(x,y,z),(u,v,w),(0,v,w)],'35434f',normal=(0,-1,-1))
        _pilot(m,end,s)

        # The two intermediate markers of the six-lamp cluster turn red when
        # this end trails the consist. Inactive lenses retain dark reflectors.
        for n, x in enumerate((.086,.253,.419)):
            y = 1.798
            axis = unit((s*x*.59,.94,1))
            p = at(x,y)
            for lift,rad,col in ((.009,.099,'131c25'),(.016,.088,'8694a0'),
                                 (.021,.072,'343e48'),(.026,.058,'65727f')):
                m.disc(add(p,mul(axis,lift)),axis,rad,col,n=16)
            group = 'taillight' if n==1 else 'headlight'
            col = ('a9bbca','ff273c','fffbe8')[n]
            m.disc(add(p,mul(axis,.031)),axis,.057 if n<2 else .072,col,group,n=16)
            m.disc(add(p,mul(axis,.037)),axis,.022,'ffbdc5' if n==1 else 'ffffff',group,n=10)
            m.disc(add(p,mul(axis,.043)),axis,.073,'b1c8db30','glass',n=16)

        # Blue and orange chevrons wrap round the shoulder under the cab pane.
        def panel(rows, color, lift, count=1):
            def loc(d,y):
                return add(at(d,y,2),(s*lift,.22*lift,max(0,3.32-d)*lift))
            for a,b in zip(rows,rows[1:]):
                for k in range(count):
                    def line(t):
                        return loc(a[1]+t*(a[2]-a[1]),a[0]), loc(b[1]+t*(b[2]-b[1]),b[0])
                    u,v = line(k/count)
                    w,x = line((k+1)/count)
                    shell([u,v,x,w],color,(s,.3,.25),coat=True)

        panel([(1.66,5.05,NOSE),(1.76,4.65,NOSE)],BLUE,.007)
        panel([(1.655,4.49,4.56),(1.699,3.53,4.16),(1.80,3.054,3.423),
               (1.962,2.581,2.883),(2.157,2.26,2.536),(2.30,2.048,2.358),
               (2.452,2.309,2.609),(2.624,2.64,2.912),(2.754,3.012,3.197),
               (2.843,3.42,3.532),(2.883,3.836,3.847)],BLUE,.013,3)
        panel([(1.803,4.08,NOSE),(1.85,3.692,NOSE),(1.969,3.247,NOSE),
               (2.138,2.899,NOSE),(2.331,2.684,NOSE),(2.527,2.941,NOSE),
               (2.704,3.245,NOSE),(2.825,3.576,NOSE),(2.883,3.915,NOSE)],BAND,.008,3)
        panel([(1.803,4.066,4.096),(1.85,3.599,3.727),(1.969,3.086,3.266),
               (2.138,2.726,2.918),(2.331,2.472,2.702),(2.527,2.769,2.96),
               (2.704,3.135,3.272),(2.825,3.529,3.603),(2.883,3.91,3.932)],
              'ef7c22',.018,2)
        panel([(2.35,1.585,2.04),(2.394,1.637,2.126),(2.574,1.882,2.43),
               (2.808,2.248,2.922),(2.863,2.345,3.003),(2.986,2.566,2.842),
               (3.083,2.772,2.793)],'101c28',.015,4)
        def pane(profile,rise):
            return [add(at(d,y,2),(s*rise,0,0)) for d,y in profile]
        surround=[(2.3+1.08*(d-2.3),2.7+1.081*(y-2.7)) for d,y in quarter]
        _seal(m,pane(surround,.022),pane(quarter,.017),s,root)

        # Narrow driver access with external handrails, rain strip and latches.
        def rim(d,y,w,h,r,x):
            return [(s*x,v,end-u) for u,v in _round(d,y,w,h,r)]
        door = 4.15
        outer = rim(door,2.053,.594,2.096,.075,1.446)
        inner = rim(door,2.053,.554,2.056,.058,1.446)
        for j in range(len(outer)):
            m.face([outer[j-1],outer[j],inner[j],inner[j-1]], '34414b',normal=(s,0,0))
        _seal(m,rim(door,2.553,.357,.538,.067,1.428),rim(door,2.553,.295,.469,.045,1.431),s,root)
        for y in (1.1,1.163,1.226,1.289):
            m.box(s*1.424,y,end-door-.131,s*1.436,y+.028,end-door+.131,'475562')
        m.box(s*1.316,1.16,end-door-.264,s*1.334,2.267,end-door+.264,'acb8c0','interior')
        m.rod((s*1.286,1.904,end-door+.186),(s*1.286,2.22,end-door+.186),.017,'acb9bd@metal','interior')
        for y in (1.904,2.22):
            m.rod((s*1.286,y,end-door+.186),(s*1.319,y,end-door+.186),.019,'5f7382','interior')
        for t in (-1,1):
            z = end-door+t*.499
            m.box(s*1.439,1.12,z-.047,s*1.453,2.477,z+.047,'4d5962')
            m.rod((s*1.475,1.15,z),(s*1.475,2.461,z),.023,'cbd2d6',n=6)
            for y in (1.158,2.456):
                m.box(s*1.414,y-.028,z-.031,s*1.483,y+.028,z+.031,'87939d')
        m.box(s*1.407,3.115,end-door-.392,s*1.452,3.139,end-door+.392,'a1abb3')
        m.box(s*1.419,1.631,end-door+.094,s*1.451,1.778,end-door+.224,'75838c')
        m.box(s*1.45,1.684,end-door+.084,s*1.47,1.715,end-door+.216,'d6dcdf')
        m.box(s*1.368,.948,end-door-.31,s*1.469,.986,end-door+.31,'84919b')
        m.box(s*1.419,1.938,end-door+.088,s*1.438,2.027,end-door+.232,'c5cfd3')
        m.face(rim(4.195,.841,.318,.05,.017,1.417),'26323c',normal=(s,0,0))
        m.face(rim(4.786,.856,.151,.139,.019,1.421),'202c35',normal=(s,0,0))
        # Three tapered brush strokes beside the lettering.
        for k in range(3):
            def sweep(t,w):
                x = -.096-.211*t+.191*t*t+k*(.010+.053*t)+w*.041*t
                y = .106-.201*t+k*.034*t
                return (s*1.435,2.352+y,end-5.012-s*(x-.159))
            for n in range(5):
                a,b = n/5,(n+1)/5
                m.face([sweep(a,0),sweep(b,0),sweep(b,1),sweep(a,1)],'f4f5ef',normal=(s,0,0))
        m.label([(s*1.435,2.352+v*.093,end-5.012-s*(u*.214+.116))
                 for u,v in ((-1,1),(-1,-1),(1,-1),(1,1))],
                'CRH','f4f5ef',BAND,font='din')

        # Side service cover with a quarter-turn lock.
        panel([(1.14,1.365,1.485),(1.157,1.343,1.507),
               (1.30,1.343,1.507),(1.318,1.365,1.485)],'98a6ae',.008,2)
        panel([(1.151,1.369,1.481),(1.163,1.354,1.496),
               (1.294,1.354,1.496),(1.307,1.369,1.481)],SIL,.014,2)
        panel([(1.216,1.455,1.518),(1.245,1.455,1.518)],'5f6d7a',.022)

        # Central hatch edges and upper curve carry a narrow rubber gasket.
        for y in (.549,1.663):
            for x,x2 in ((0,.137),(.137,.271),(.271,.404)):
                a,b = at(x,y),at(x2,y)
                m.face([add(p,(0,d,.002)) for p,d in ((a,-.009),(a,.009),(b,.009),(b,-.009))],
                       '798791',normal=(0,0,1))
        if s == 1:
            def blade(x,y):
                return add(at(x,y),(.004,.024,.038))
            for path, radius in (([(.04,2.115),(.223,2.196),(.406,2.332),(.546,2.657)],.016),
                                 ([(.401,2.304),(.481,2.502),(.557,2.714),(.63,2.922),(.70,3.14)],.019)):
                for a,b in zip(path,path[1:]):
                    m.rod(blade(*a),blade(*b),radius,'10181f',n=8)
            m.rod(blade(.079,2.122),blade(.388,2.307),.010,'344355',n=7)
            m.rod(blade(.388,2.307),blade(.568,2.704),.010,'344355',n=7)
            for x,y,r in ((.04,2.115,.042),(.407,2.332,.022),(.549,2.654,.029)):
                endpin=add(blade(x,y),(0,.021,.016))
                m.rod(blade(x,y),endpin,r,'2e3b45',n=10)
                m.disc(add(endpin,(0,.002,.002)),(0,.75,.7),r*.5,'839099',n=9)
            for x,y in ((.49,2.544),(.623,2.905),(.691,3.11)):
                m.rod(at(x,y),blade(x,y),.012,'252d34',n=6)
