"""Qishuyan passenger diesels. One DF11G section faces +Z, bellows towards -Z."""
from math import cos, sin, pi, sqrt
from running import coupler

MODELS = {'df11': (21.25, 5.65), 'df11g': (22.2, 6.05)}
CREAM, BLUE, WHITE, COBALT = 'f4e6be', '264881', 'e7e9e5', '2455a5'
GRAPHITE, ROOF, FRAME = '444950', '60666d', '343940'
BLACK, STEEL, EDGE = '171d23', '737f88', 'bac2c7'
GLASS, SKY, RED = '20354a', '465f73', 'c22835'


def bevel(x, y, X, Y, r):
    return [(x+r,y),(X-r,y),(X,y+r),(X,Y-r),(X-r,Y),
            (x+r,Y),(x,Y-r),(x,y+r)]


def panel(m, s, x, points, color):
    m.face([(s*x,y,z) for z,y in points], color, normal=(s,0,0))


def side_text(m, s, x, z, y, w, h, name, fg, bg, font='bold'):
    a,b = z+s*w/2,z-s*w/2
    m.label([(s*x,y+h,a),(s*x,y,a),(s*x,y,b),(s*x,y+h,b)], name,fg,bg,font=font)


# One-sided locomotive coordinates. d changes the direction of travel.
# The cab is adapted to the one-block MTR boarding height.
def desk(key):
    return (9.20,.504,7.91,WHITE) if key=='df11g' else (8.69,.504,7.36,BLUE)


def rounded(x,y,X,Y,r,n=4):
    for i,(a,b) in enumerate(((X-r,y+r),(X-r,Y-r),(x+r,Y-r),(x+r,y+r))):
        for k in range(n+1):
            t=(i-1+k/n)*pi*.5
            yield a+r*cos(t),b+r*sin(t)


def screen(g, inset=0):
    return list(rounded(.015+inset,(2.452 if g else 2.400)+inset,
                        1.048-inset,3.484-inset,.092-inset*.74))


def flank(g, inset=0):
    # The leading edge of the sliding side window follows the A-pillar.
    x,X=(8.478,9.918) if g else (7.937,9.611)
    return [(z-.475*max(0,y-2.49)*min(1,max(0,(z-x)/(X-x))),
             y) for z,y in rounded(x+inset,2.472+inset,X-inset,3.454-inset,.082-inset*.76)]


def _facets(rows):
    # Shape-preserving Hermite interpolation across broad shoulders and radii.
    # Keep all exact paint breaks. The cab face uses a flat raked glass plane.
    def tangent(i,k):
        if i==0 or i==len(rows)-1:return 0
        p,q,r=rows[i-1:i+2]
        a=(q[k]-p[k])/(q[0]-p[0])
        b=(r[k]-q[k])/(r[0]-q[0])
        return 2*a*b/(a+b) if a*b>0 else 0
    for i,(p,q) in enumerate(zip(rows,rows[1:])):
        yield p
        h=q[0]-p[0]
        if h<.12 or 2.55<=p[0]<=3.51:continue
        v=[]
        for k in range(1,5):
            v.append((p[k]+q[k])/2 + h*(tangent(i,k)-tangent(i+1,k))*.125)
        yield (p[0]+h*.5,*v,p[-1])
    yield rows[-1]


def outside(m,points,paint,normal,edges,projection,offset,inside):
    # Same XY/ZY outline is shared by the outer shell, seal and inside reveal.
    from aperture import split
    verts=[projection(*p)+p for p in points]
    polys,_=split(verts,edges)
    for poly in polys:
        if len(poly)<3:continue
        ring=[p[2:] for p in poly]
        m.face(ring,paint,normal=normal)
        m.face([tuple(x+y for x,y in zip(p,offset)) for p in ring],inside,'interior',
               tuple(-x for x in normal))


def sealed(m,shape,point,normal):
    prev=None
    for t,k,c,side in ((0,.001,BLACK,1),(.009,.014,'384046',1),
                       (.017,.016,'b0b6ba',1),(.021,.016,'1b2227',1),
                       (.035,.020,'343a41',1),(.044,.011,'1c242b',1),
                       (.044,-.046,'242b32',-1),(.034,-.056,'414952',-1),
                       (.018,-.056,'979999',-1),(.0,-.042,'404a51',-1)):
        ring=[point(x,y,k) for x,y in shape(t)]
        if prev is not None:
            for j in range(len(prev)):
                m.face([prev[j-1],prev[j],ring[j],ring[j-1]],c,
                       'body' if side>0 else 'interior',tuple(a*side for a in normal))
        prev=ring
    for k,col,sign in ((.01,'24435859',1),(.005,'799db528',-1)):
        m.face([point(x,y,k) for x,y in shape(.043)],col,'glass',tuple(a*sign for a in normal))


def shell(m, g):
    # At each waterline define the side width, front centre, width of the
    # frontal mask and the depth of the rounded corner back to the side.
    # The G has a continuous wraparound blue border, tapering under the mask.
    if g:
        rows = [
            (1.19,1.36,10.34,.86,.60, FRAME),
            (1.48,1.42,10.47,.88,.59, FRAME),
            (1.61,1.42,10.51,.48,.56, WHITE),
            (1.74,1.42,10.54,.86,.55, WHITE),
            (1.91,1.42,10.57,1.02,.55, WHITE),
            (2.20,1.42,10.57,1.07,.55, WHITE),
            (2.47,1.42,10.50,1.08,.55, WHITE),
            (2.52,1.42,10.48,1.08,.55, COBALT),
            (2.59,1.42,10.448,1.08,.55, WHITE),
            (2.67,1.42,10.412,1.08,.55, COBALT),
            (3.53,1.42,10.025,1.08,.55, COBALT),
            (3.625,1.407,9.98,1.04,.53, WHITE),
            (3.80,1.35,9.87,1.00,.49, WHITE),
            (3.95,1.23,9.72,.93,.42, WHITE),
            (4.075,1.03,9.51,.82,.34, WHITE),
            (4.15,.81,9.29,.65,.29, ROOF)]
    else:
        rows = [
            (1.19,1.37,9.94,1.08,.34,BLUE),
            (1.52,1.42,10.032,1.08,.34,CREAM),
            (1.59,1.42,10.055,1.08,.34,BLUE),
            (1.98,1.42,10.115,1.08,.34,BLUE),
            (2.33,1.42,10.115,1.08,.34,CREAM),
            (2.42,1.42,10.11,1.08,.34,BLUE),
            (2.49,1.42,10.08,1.08,.34,CREAM),
            (2.56,1.42,10.05,1.08,.34,CREAM),
            (3.53,1.42,9.596,1.08,.34,ROOF),
            (3.62,1.41,9.56,1.07,.35,ROOF),
            (3.82,1.32,9.39,.99,.34,ROOF),
            (3.98,1.15,9.20,.88,.32,ROOF),
            (4.08,.94,9.01,.72,.24,ROOF),
            (4.11,.73,8.92,.59,.21,ROOF)]
    from aperture import planes
    front_cut=planes(screen(g,.003))
    flank_cut=planes(flank(g,.003))
    rows.insert(0,(.956,1.319,10.246 if g else 9.827,1.052,.52 if g else .31,FRAME))
    continuous=list(_facets(rows))
    for s in (-1,1):
        for d in (-1,1):
            rear=g and d<0
            def contour(row):
                y,w,z,a,b,_=row
                if rear:
                    return [(0,y,-10.64),(s*(w-.09),y,-10.64),(s*w,y,-10.55),(s*w,y,0)]
                if g and 2.47<=y<=3.53:z=10.412-.45*(y-2.67)
                if not g and 2.42<=y<=3.53:z=10.05-.454/.97*(y-2.56)
                points=[(0,y,d*z)]
                if g:
                    points.append((s*a,y,d*z))
                    if y<=3.53:a=1.08
                for j in range(12):
                    t=pi*j/22
                    points.append((s*(a+(w-a)*sin(t)),y,d*(z-b*(1-cos(t)))))
                return points+[(s*w,y,d*7.42),(s*w,y,0)]
            for p,q in zip(continuous,continuous[1:]):
                a,b=contour(p),contour(q)
                for j in range(len(a)-1):
                    pts=[a[j],a[j+1],b[j+1],b[j]]
                    col=p[-1]
                    if g and not rear and p[0]>=1.48 and j<len(a)-3:
                        col=GRAPHITE if j==0 and p[0]>=1.61 else COBALT
                    if not rear and j==0 and q[0]>=1.19 and p[0]<3.625:
                        outside(m,pts,col,(0,0,d),front_cut,
                                lambda x,y,z:(s*x,y),(0,0,-d*.042),
                                '414d5c' if p[0]<2.56 else '91989b')
                    elif not rear and j==len(a)-3 and q[0]>=1.19 and p[0]<3.625:
                        outside(m,pts,col,(s,0,0),flank_cut,
                                lambda x,y,z:(d*z,y),(-s*.042,0,0),
                                '848d91' if p[0]>1.98 else 'a8adae')
                    else:
                        m.face(pts,col,normal=(s,0,d))
                        if not rear and 0<j<len(a)-3 and 1.19<=p[0]<3.625:
                            m.face([(x-s*.042*(j/len(a)),y,z-d*.042*(1-j/len(a)))
                                    for x,y,z in pts],'616f7c','interior',(-s,0,-d))
            for p,up,col in ((rows[0],-1,FRAME),(rows[-1],1,ROOF)):
                m.face(contour(p)+[(0,p[0],0)],col,normal=(0,up,0))
    return rows


def windshield(m,d,g):
    slope=.45 if g else .454/.97
    def v(x,y,k):
        return (x,y,d*((10.412 if g else 10.05)-slope*(y-(2.67 if g else 2.56))+k))
    # Ribbed interior sun blind, mullion covers and cab sill vents.
    z,x,door,_=desk('df11g' if g else 'df11')
    # Park the DF11G wiper 48 mm lower so the linkage sits below the near sight line.
    h=2.404 if g else 2.400
    end=10.383 if g else 9.935
    m.box(-1.125,1.31,d*(z+.274),1.125,1.943,d*(end-.159),'454e56','interior')
    m.box(-1.156,1.943,d*(z+.275),1.156,1.962,d*(end-.113),'282828@leather','interior')
    m.box(-1.227,.957,d*(z-.057),1.227,.988,d*(end-.199),'434f59','interior')
    m.box(-1.358,3.487,d*(door-.658),1.358,3.542,d*(end-.42),'b6bdbd','interior')
    m.rod(v(0,h+.003,-.064),v(0,3.456,-.064),.032,'484f55','interior',8)
    for s in (-1,1):
        def pv(x,y,k):return v(s*x,y,k)
        sealed(m,lambda t:screen(g,t),pv,(0,slope,d))
        m.rod(pv(.068,3.422,-.082),pv(.994,3.422,-.082),.04,'364044','interior',8)
        m.face([pv(t,y,-.083) for t,y in ((.074,3.435),(.991,3.435),(.991,3.328),(.074,3.328))],
               '20415774','glass',(0,-slope,-d))
        m.rod(pv(.074,3.327,-.083),pv(.991,3.327,-.083),.010,'6c777d','interior',6)
        for j in range(5):
            m.box(s*.21,1.962,d*(end-.37+j*.036),s*.793,1.968,d*(end-.35+j*.036),BLACK,'interior')
        # Different pivot offsets for the longer sloped cowl, near-flush
        # paired drive arms, sprung yoke, rubber sweep and pivot caps.
        y=h-.014
        for i,x0 in enumerate((.795,.873)):
            m.rod(pv(x0,y,.022),pv(x0,y,.070),.032,'454a53',n=8)
            m.disc(pv(x0,y,.073),(0,slope,d),.022,EDGE,n=7)
            m.rod(pv(x0,y,.068),pv(x0-.299,h+.064,.079),.012,BLACK,n=6)
        m.rod(pv(.496,h+.064,.079),pv(.574,h+.064,.079),.018,STEEL,n=6)
        m.rod(pv(.105,h+.106,.031),pv(.952,h+.059,.031),.011,'161d23',n=5)
        for f in (-1,1):
            m.rod(pv(.532,h+.066,.073),pv(.532+f*.273,h+.082-.015*f,.038),.010,'252b2f',n=5)
    if not g:
        m.box(-1.106,3.516,d*9.51,1.106,3.568,d*9.706,'56595c')


def lamp(m, x, y, d, z, r, group, tail=False):
    normal=(0,0,d)
    # Annular chromed rim with a recess around the sealed beam.
    m.rod((x,y,d*(z-.074)),(x,y,d*z),r,'a7acb0@metal',n=15)
    if not tail:
        for i in range(20):
            m.face([(x+r*k*cos(a),y+r*k*sin(a),d*(z+t))
                    for a,k,t in ((i*pi/10,1.,0),((i+1)*pi/10,1.,0),
                                  ((i+1)*pi/10,.873,.009),(i*pi/10,.873,.009))],
                    'cdd4d6',normal=normal)
    for depth,scale,col,part in [(.004,.90,BLACK,'body'),
                                 (.008,.75,'7b1c28' if tail else '9caeba','body'),
                                 (.012,.59,'52111e' if tail else '627886','body'),
                                 (.016,.75,'ff1e25' if tail else 'fff4c4',group),
                                 (.020,.46,'ff8075' if tail else 'ffffff',group)]:
        m.disc((x,y,d*(z+depth)),normal,r*scale,col,part,n=16)


def face_detail(m, d, g):
    fwd,rev=('headlight','taillight') if d>0 else ('taillight','headlight')
    def plate(points,z,c):
        m.face([(x,y,d*z) for x,y in points],c,normal=(0,0,d))
    if g:
        # Central radiator grille with a downward-pointing bright edge.
        plate([(-.48,2.335),(.48,2.335),(.404,1.734),(-.404,1.734)],10.58,ROOF)
        for s in (-1,1):
            plate([(0,2.056),(s*.414,2.082),(s*.381,1.858),(0,1.737)],10.592,BLACK)
            for i in range(5):
                y=1.771+i*.058
                plate([(0,y),(.373*s,y+.092-.018*i),(.373*s,y+.111-.018*i),(0,y+.019)],10.601,STEEL)
            plate([(s*.62,2.061),(s*.936,2.096),(s*.997,2.453),(s*.694,2.403)],10.575,BLACK)
            plate([(s*.65,2.083),(s*.911,2.122),(s*.97,2.429),(s*.716,2.382)],10.582,ROOF)
            lamp(m,s*.78,2.200,d,10.606,.103,fwd)
            lamp(m,s*.942,1.718,d,10.556,.055,rev,True)
            # High intake slots beside the centre beam.
            for i in range(5):
                y=3.744+i*.04
                m.face([(s*x,h,9.87-.75*(h-3.8)+.021)
                        for x,h in [(.453,y),(.673,y),(.673,y+.021),(.453,y+.021)]],
                       BLACK,normal=(0,.7,1))
        m.disc((0,1.944,10.613),(0,0,1),.067,EDGE)
        m.disc((0,1.944,10.617),(0,0,1),.046,RED)
    else:
        for s in (-1,1):
            plate([(s*x,y) for x,y in bevel(.594,2.007,1.072,2.272,.045)],10.12,'213860')
            lamp(m,s*.941,2.141,d,10.15,.107,fwd)
            lamp(m,s*.72,2.141,d,10.15,.098,rev,True)
            for k in range(3):
                x=s*(.71+k*.068)
                m.disc((x,1.811,d*10.104),(0,0,d),.015,EDGE,n=6)
        plate(bevel(-.557,2.012,.557,2.282,.025),10.123,EDGE)
        plate(bevel(-.547,2.022,.547,2.272,.018),10.129,RED)
        m.label([(x*d,y,d*10.134) for x,y in [(-.516,2.249),(-.516,2.046),(.516,2.046),(.516,2.249)]],
                'DF11 0109','fff6d9',RED,font='din')
    # Headlamp pod moulded into the roof brow.
    z=9.935 if g else 9.59
    m.rod((0,3.829,d*(z-.46)),(0,3.829,d*z),.189,GRAPHITE if g else ROOF,n=16)
    lamp(m,0,3.829,d,z+.017,.163,fwd)


def access(m, s, d, g):
    door=7.91 if g else 7.36
    # Clip the swept red waist stripe with the same aperture as the body.
    from aperture import planes,split
    cut=planes(flank(g,.003))
    def patch(x,points,c):
        outside,_=split(points,cut)
        for poly in outside:
            if len(poly)>=3:panel(m,s,x,[(d*z,y) for z,y in poly],c)
    if g:
        # The pale side field curves forward at the sill. Its red pinstripe
        # runs between a white margin and the cab surround.
        arc=[(9.20,1.48),(9.14,1.78),(9.04,2.10),(8.87,2.55),
             (8.67,2.92),(8.46,3.22),(8.17,3.53)]
        for (z,y),(Z,Y) in zip(arc,arc[1:]):
            patch(1.424,[(7.418,y),(z,y),(Z,Y),(7.418,Y)],WHITE)
            patch(1.427,[(z-.093,y),(z-.03,y),(Z-.03,Y),(Z-.093,Y)],RED)
    a=8.478 if g else 7.937
    b=9.918 if g else 9.611
    m.face([(s*1.378,y,d*z) for y,z in ((1.19,door-.65),(1.19,7.42),
            (3.53,7.42),(3.53,door-.65))],'9ea4a3','interior',(-s,0,0))
    # Sliding pane over a deep reversible reveal. The crew door is supplied by the common kit.
    def side(z,y,k):return s*(1.42+k),y,d*z
    sealed(m,lambda t:flank(g,t),side,(s,0,0))
    m.box(s*1.388,2.488,d*(a+.554),s*1.45,3.447,d*(a+.596),BLACK)
    m.box(s*1.336,2.409,d*a,s*1.397,2.464,d*(b-.008),'46515b','interior')
    m.box(s*1.414,3.517,d*(door-.506),s*1.477,3.56,d*(b-.421),GRAPHITE)
    m.rod((s*1.432,3.298,d*(b-.394)),(s*1.505,3.308,d*(b-.256)),.021,BLACK,n=6)
    m.box(s*1.457,2.987,d*(b-.275),s*1.547,3.324,d*(b-.236),GRAPHITE)
    m.box(s*1.465,3.014,d*(b-.28),s*1.539,3.292,d*(b-.277),EDGE)
    m.rod((s*1.43,3.028,d*(b-.361)),(s*1.507,3.029,d*(b-.256)),.012,BLACK,n=6)
    for i in range(2):
        m.box(s*1.337,2.446,d*(a+.26+i*.211),s*1.403,2.472,d*(a+.31+i*.211),'a7acb0@metal','interior')
    if g:
        side_text(m,s,1.433,9.408,2.264,.743,.113,'DF11G 0052',WHITE,COBALT,'din')
    else:
        side_text(m,s,1.429,d*8.755,2.081,1.147,.176,'DF11 0109',CREAM,RED,'din')
        side_text(m,s,1.429,d*9.568,1.688,.126,.223,'Ⅰ' if d>0 else 'Ⅱ',CREAM,BLUE)


def side_equipment(m,s,g):
    vents=([-7.56,-6.39,-5.22,-4.05,3.08,5.98] if g else [-5.48,-4.39,-3.30,2.93,5.44])
    panes=([-2.85,-1.93,-.99,.55,2.13,4.55,6.98] if g else [-6.51,-2.39,-1.44,.12,1.39,2.0,4.18,6.4])
    for i,z in enumerate(vents):
        w=.546 if g else .492
        panel(m,s,1.424,bevel(z-w,1.676,z+w,3.425,.046),GRAPHITE)
        panel(m,s,1.428,bevel(z-w+.031,1.707,z+w-.031,3.394,.031),BLACK)
        for j in range(16):
            y=1.724+j*.104
            if g:
                col = WHITE if y<2.52 or 2.59<y<2.67 else COBALT
            else:
                col = BLUE if y<2.33 or 2.42<y<2.49 else CREAM
            if i==0: col=GRAPHITE
            # Deep angled slats, with a shadow gap under each lip.
            m.face([(s*x,h,b) for x,b,h in [(1.451,z-w+.042,y),(1.451,z+w-.042,y),
                                             (1.430,z+w-.042,y+.081),(1.430,z-w+.042,y+.081)]],
                   col,normal=(s,0,0))
    for z in panes:
        w=.229 if g else .232
        panel(m,s,1.425,bevel(z-w,2.73,z+w,3.411,.062),STEEL)
        panel(m,s,1.429,bevel(z-w+.015,2.744,z+w-.015,3.397,.054),BLACK)
        panel(m,s,1.433,bevel(z-w+.052,2.783,z+w-.052,3.359,.05),GLASS)
        panel(m,s,1.436,[(z-w+.052,3.098),(z+w-.052,3.196),(z+w-.052,3.309),
                          (z+w-.102,3.359),(z-w+.102,3.359),(z-w+.052,3.309)],SKY)
    # Long shallow gutter, jack points and cast builder's plaque.
    m.box(s*1.416,3.523,-10.502 if g else -6.89,s*1.447,3.555,7.401 if g else 6.89,STEEL)
    for z in (-6.134,-3.54,3.59,6.364):
        m.box(s*1.388,1.18,z-.122,s*1.448,1.31,z+.122,ROOF)
        m.disc((s*1.452,1.246,z),(s,0,0),.041,BLACK,n=8)
    x=6.88 if g else 6.52
    side_text(m,s,1.429,x,1.318,.723,.094,'戚墅堰','ddbe83',GRAPHITE)
    side_text(m,s,1.428,-1.01 if g else -.04,1.321 if g else 1.696,.846,.131,
              '京局京段' if g else '上局沪段',EDGE if g else CREAM,FRAME if g else BLUE,'serif')
    if g:
        side_text(m,s,1.429,-.80,1.864,1.789,.461,'跨越',GRAPHITE,WHITE,'serif')
        for z in (-9.47,-8.68):
            panel(m,s,1.426,bevel(z-.347,2.712,z+.347,3.41,.04),BLACK)
            for i in range(7):
                h=2.751+i*.091
                panel(m,s,1.432,[(z-.316,h),(z+.316,h),(z+.316,h+.065),(z-.316,h+.065)],COBALT)
    else:
        # Open-ring railway emblem above the depot marking.
        for i in range(20):
            a,b=(i-2)*pi/16,(i-1)*pi/16
            panel(m,s,1.436,[(r*cos(t)-.04,2.087+r*sin(t)) for t,r in
                            [(a,.189),(b,.189),(b,.139),(a,.139)]],CREAM)
        for w,y,h in [(.037,1.898,.23),(.104,2.11,.041),(.152,1.875,.045)]:
            panel(m,s,1.436,[(-.04-w,y),(-.04+w,y),(-.04+w,y+h),(-.04-w,y+h)],CREAM)


def fan(m,y,z,r):
    # Fan wells, swept vanes and transverse protective grille.
    for depth,scale,col in [(0,1,STEEL),(.008,.926,BLACK),(.021,.21,ROOF)]:
        m.disc((0,y+depth,z),(0,1,0),r*scale,col,n=20)
    for i in range(10):
        a=pi*i/5
        m.face([(r*k*cos(a+t),y+.016,z+r*k*sin(a+t)) for k,t in
                [(.19,0),(.88,.246),(.88,.504),(.19,.403)]],GRAPHITE,normal=(0,1,0))
    for k in range(-5,6):
        delta=k*r*.167
        w=sqrt((r*.954)**2-delta**2)
        m.face([(x,y+.03,z+delta+h) for x,h in [(-w,-.014),(-w,.014),(w,.014),(w,-.014)]],
               STEEL,normal=(0,1,0))


def top(m,g,rows):
    y=rows[-1][0]
    # Shoulder grilles wrap around the roof quarter-circle.
    for s in (-1,1):
        spans=[(-8.306,-6.219),(1.3,1.761),(4.806,6.869)] if g else [(-5.835,-4.03),(-.741,-.345),(2.544,4.366)]
        for a,b in spans:
            for p,q in zip(rows[-6:],rows[-5:]):
                def roof_strip(t,u,dx,col):
                    def v(k,z):
                        h=p[0]+k*(q[0]-p[0])
                        w=p[1]+k*(q[1]-p[1])
                        return (s*(w+dx),h+dx,z)
                    m.face([v(t,a),v(t,b),v(u,b),v(u,a)],col,normal=(s,1,0))
                roof_strip(0,1,.007,BLACK)
                roof_strip(.01,.24,.013,STEEL)
                roof_strip(.52,.74,.013,ROOF)
        for z in ([-5.67,-3.24,-.49,2.32,4.49] if g else [-3.08,-.142,2.021,4.698]):
            m.box(s*.73,y-.041,z,s*.817,y+.053,z+.151,GRAPHITE)
        if g:
            # Map one word continuously over all three shoulder facets.
            a,b=-2.394+s*2.90,-2.394-s*2.90
            uv=m.atlas.lettering('K U A Y U E',GRAPHITE,WHITE,'din')
            strip=rows[-5:-1]
            def line(p,z):
                return (s*(p[1]+.006),p[0]+.006,z)
            def tex(p,i):
                t=(p[0]-strip[0][0])/(strip[-1][0]-strip[0][0])
                return (uv[i][0],uv[1][1]+t*(uv[0][1]-uv[1][1]))
            for p,q in zip(strip,strip[1:]):
                m.face([line(q,a),line(p,a),line(p,b),line(q,b)],None,
                       normal=(s,1,0),uv=[tex(q,0),tex(p,0),tex(p,2),tex(q,2)])
    for z in ([-9.84,-8.326,-6.414,-4.618,-2.39,-.684,1.62,3.86,5.86,7.812] if g else
              [-6.854,-5.157,-3.49,-1.608,.741,2.497,4.416,6.882]):
        m.box(-.776,y-.02,z,.776,y+.038,z+.046,GRAPHITE)
    for z in ([-7.382,-5.498,-3.513,4.854] if g else [-6.01,-4.297,3.466]):
        m.box(-.774,y,z-.768,.774,y+.054,z+.768,GRAPHITE)
        fan(m,y+.061,z,.734)
    # Raised silencer with twin soot-black exhaust slots.
    a=-.331 if g else -.686
    m.box(-.624,y,a,.624,y+.10,a+1.296,GRAPHITE)
    m.box(-.56,y+.10,a+.048,.56,y+.169,a+1.253,ROOF)
    for s in (-1,1):
        m.box(s*.057,y+.169,a+.217,s*.439,y+.227,a+1.091,FRAME)
        m.face([(s*x,y+.233,a+z) for x,z in bevel(.093,.246,.401,1.056,.051)],BLACK,normal=(0,1,0))
    for d in ([1] if g else [-1,1]):
        z=8.344 if g else 7.812
        m.box(-.648,y,d*(z-.491),.648,y+.109,d*(z+.456),STEEL)
        for i in range(7):
            a=z-.37+i*.115
            m.face([(x,y+.116,d*(a+b)) for x,b in [(-.534,0),(-.534,.063),(.534,.063),(.534,0)]],
                   FRAME,normal=(0,1,0))
        for s in (-1,1):
            # Low forward-facing pneumatic horns.
            m.box(s*.222,y,d*(z+.51),s*.344,y+.155,d*(z+.633),BLACK)
            m.rod((s*.281,y+.136,d*(z+.494)),(s*.281,y+.136,d*(z+.828)),.051,GRAPHITE,n=6)
            m.rod((s*.281,y+.136,d*(z+.776)),(s*.281,y+.136,d*(z+.854)),.079,ROOF,n=8)
            m.disc((s*.281,y+.136,d*(z+.858)),(0,0,d),.064,BLACK,n=8)


def fuel(m,g):
    # Between the trucks the G carries a longer integral tank.
    z=2.612 if g else 2.113
    m.box(-1.143,.418,-z,1.143,1.219,z,FRAME)
    m.box(-.857,.338,-z+.083,.857,.427,z-.083,BLACK)
    for s in (-1,1):
        for k in range(6):
            a=-z+k*z/3
            m.box(s*1.14,.515,a+.029,s*1.176,1.117,a+z/3-.029,GRAPHITE)
            for t in (.08,z/3-.121):
                m.box(s*1.176,.722,a+t,s*1.197,.851,a+t+.036,STEEL)
        for a in (-z*.673,0,z*.673):
            m.box(s*1.139,.419,a-.047,s*1.213,1.196,a+.047,ROOF)
        m.rod((s*1.211,.504,-z),(s*1.211,.504,z),.037,STEEL,n=6)
        for d in (-1,1):
            m.rod((s*.802,.777,d*(z+.067)),(s*.802,.777,d*(z+.684)),.284,FRAME,n=10)
            m.disc((s*.802,.777,d*(z+.688)),(0,0,d),.217,GRAPHITE,n=10)


def pilot(m,d,g):
    z=10.461 if g else 10.012
    m.box(-1.203,.955,d*(z-.956),1.203,1.269,d*(z-.224),FRAME)
    m.box(-1.267,.99,d*(z-.249),1.267,1.224,d*(z-.062),GRAPHITE)
    for s in (-1,1):
        def shield(x,y,offset=0):
            return (s*x,y,d*(z+.015-(1.026-y)*.243+offset))
        points=[(.245,.33),(1.085,.33),(1.299,1.112),(.245,1.112)]
        for k in range(len(points)):
            a,b=points[k-1],points[k]
            m.face([shield(*a),shield(*b),shield(*b,-.284),shield(*a,-.284)],
                   FRAME,normal=(s*(b[1]-a[1]),a[0]-b[0],0))
        m.face([shield(*p) for p in points],ROOF,normal=(0,0,d))
        def detail(pts,col):
            m.face([shield(x,y,.011) for x,y in pts],col,normal=(0,0,d))
        if g:
            for i in range(3):
                a=.357+i*.256
                detail([(a,.386),(a+.067,.386),(a+.137,.76),(a+.069,.76)],BLACK)
        else:
            for i in range(6):
                a,b=.245+i*.13,.245+(i+1)*.13
                detail([(a,.33),(b,.33),(b,.34+(1.025-b)*.559),(a,.34+(1.025-a)*.559)],
                       WHITE if i%2 else RED)
        # Hose outlets, isolation levers, coupling cables and sockets.
        for x in (.468,1.077):
            m.rod((s*x,1.08,d*(z-.089)),(s*x,1.08,d*(z+.106)),.094,BLACK,n=8)
            m.disc((s*x,1.08,d*(z+.109)),(0,0,d),.065,STEEL,n=8)
        m.rod((s*.483,1.048,d*(z+.13)),(s*.699,.544,d*(z+.16)),.033,BLACK,n=6)
        m.rod((s*.699,.544,d*(z+.16)),(s*.716,.467,d*(z+.002)),.034,BLACK,n=6)
        m.box(s*.734,.882,d*(z-.032),s*1.062,.965,d*(z+.133),RED if g else FRAME)
        m.box(s*.799,1.061,d*(z-.074),s*.948,1.145,d*(z+.091),EDGE)
    m.box(-.247,.308,d*(z-.409),.247,.384,d*(z-.139),GRAPHITE)


def gangway(m):
    # Flush rear wall with folded bellows up to the adjoining section.
    m.box(-.724,1.255,-10.724,.724,3.58,-10.637,STEEL)
    m.box(-.655,1.293,-11.064,.655,3.531,-10.701,BLACK)
    for i in range(5):
        a=-10.747-i*.075
        m.box(-.693,1.282,a,.693,3.563,a-.035,FRAME)
    m.box(-.572,1.338,-11.096,.572,3.478,-11.065,BLACK)
    for s in (-1,1):
        m.box(s*.821,.867,-10.739,s*1.116,1.413,-10.386,FRAME)
        m.rod((s*.964,1.114,-10.738),(s*.934,.842,-11.042),.067,BLACK,n=6)
        m.box(s*.829,1.553,-10.711,s*1.138,2.023,-10.631,GRAPHITE)


def build(m,key):
    length,_=MODELS[key]
    g=key=='df11g'
    rows=shell(m,g)
    for s in (-1,1):
        side_equipment(m,s,g)
        coupler(m,length,s)
    top(m,g,rows)
    fuel(m,g)
    if g:
        gangway(m)
    for d in ([1] if g else [1,-1]):
        windshield(m,d,g)
        face_detail(m,d,g)
        pilot(m,d,g)
        for s in (-1,1):
            access(m,s,d,g)
