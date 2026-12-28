"""Jinhua CCD5038. The Wuju opera mask is lofted into the cab shell."""
from coaches import side
from xinan import Glazing,symmetrical,quarter,fair,optics,overhead,footwell

WHITE='eff0ec'
RED='cb1535'
GRAY='879199'
LOW='565d65'
COAL='131924'
GLASS='254256'
TRIM='080f16'
STEEL='aebbc3'
MODELS={'jh1':dict(city='金华',line='金义东',model='CCD5038',train='B',doors=3,
        head=20.24,mid=19.52,nose=3.57,doorwidth=1.4,
        bands=[(1.459,WHITE),(1.566,RED),(1.639,WHITE),(2.821,COAL),(3.09,RED)],
        door='bands',accent='cb1535',seat='4184a5',number='0103',dest='秦塘',start='金华站',
        via=['双溪西路','万达广场','金华南站','义亭','稠江','绣湖'],consist='HMMMMT',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-685-T.html',
                 'https://www.china-emu.cn/UrbanRails/Line/330701/',
                 'https://news.zgyww.cn/system/2021/08/10/010210476.shtml',
                 'https://www.sohu.com/a/437893934_678792'],
        note='金义段的市域 B 型列车，黑底前脸上两道红弧取自婺剧脸谱。')}

# Parameter, width, recess from centreline, extent of the red "eyebrow".
SECTIONS=[
    (0,0,0,1.122,1.126),(.20,.20,.006,1.132,1.139),
    (.35,.35,.018,1.149,1.194),(.45,.45,.030,1.179,1.268),
    (.55,.55,.047,1.221,1.364),(.65,.65,.067,1.279,1.49),
    (.75,.75,.095,1.362,1.661),(.85,.85,.128,1.468,1.877),
    (.94,.94,.169,1.594,2.145),(1.,1.,.207,1.710,2.39),
    (1.07,1.07,.26,1.897,2.714),(1.14,1.14,.328,2.104,2.977),
    (1.21,1.204,.419,2.378,3.105),(1.29,1.264,.535,2.625,3.164),
    (1.4,1.313,.69,2.804,3.188),(1.6,1.374,.94,2.879,3.197),
    (1.8,1.402,1.19,2.881,3.19),(2.0,1.414,1.465,2.866,3.164),
    (2.3,1.42,1.805,2.845,3.194),(2.6,1.42,2.15,2.833,3.223),
    (2.9,1.42,2.477,2.827,3.261),(3.2,1.42,2.84,2.821,3.307),
    (3.57,1.42,3.45,2.821,3.322)]
TOP=[(.91,1.42),(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
     (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0.)]
SLOPE=[(.91,.29),(1.04,.189),(1.30,.064),(1.58,.008),(1.83,0.),(2.02,.022),
       (2.29,.087),(2.57,.184),(2.82,.31),(3.08,.474),(3.09,.483),(3.175,.56),(3.21,.59),
       (3.322,.75),(3.454,.974),(3.54,1.19),(3.582,1.31),(3.608,1.43),(3.616,1.506)]

def at(data,t,n=1):
    for a,b in zip(data,data[1:]):
        if t<=b[0]:
            return a[n]+(b[n]-a[n])*(t-a[0])/(b[0]-a[0])
    return data[-1][n]

def desk(key):
    return 1.58,0.


# Additional arc stations around the prominent pair of scarlet brows.
# Preserve the same transition into the B stock extruded body.
SECTION_HD=fair(SECTIONS)
SLOPE_HD=fair(SLOPE)


def front(m,key,root,end):
    def skin(u,y,d=.0):
        t=abs(u)
        x=at(SECTION_HD,t)
        z=at(SECTION_HD,t,2)
        a=at(TOP,y)/1.42
        b=at(SLOPE_HD,y)
        # The roof, unlike the shoulder, twists back into a single ridge.
        z=z+(3.45-z)*b/3.45
        f=min(1,max(0,(t-.83)/1.06))
        return ((x*a+d*f)*(1 if u>=0 else -1),y,end-.12-z+d*(1-f))
    # u is an unrolled abscissa. The same opening cuts the GRP plate,
    # eyebrow colours, overlapping door layers and the inner side wall.
    window=[(1.836,.326),(1.859,.431),(1.947,.541),(2.058,.609),
            (2.279,.689),(2.511,.741),(2.608,.744),(2.648,.732),(2.677,.681)]
    glazing=Glazing(m,skin,[symmetrical(window)],depth=.044,n=12)
    quarterlight=[(1.965,1.53,2.2),(2.037,1.475,2.299),(2.294,1.487,2.299),
                  (2.568,1.583,2.299),(2.652,1.737,2.278),(2.68,1.816,2.215)]
    flank={}
    for s in [-1,1]:
        def sidepos(u,y,d,s=s):return skin(u*s,y,d)
        flank[s]=Glazing(m,sidepos,[quarterlight,quarter(2.945,2.298,.401,.647,.052)],
                         (s,0,.17),depth=.029,n=5)
    def plate(s,poly,c,d=0,liner=False):
        pts=[(s*x,y) for x,y in poly]
        if min(x for x,y in poly)>=1.21:
            flank[s].plate(poly,c,d,'44535c' if liner else None)
        else:
            glazing.plate(pts,c,d,'303f4c' if liner else None)
    def sheet(s,rows,col,d=.01,n=3,g='body'):
        for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
            for i in range(n):
                poly=[(x+(X-x)*j/n,h) for x,X,j,h in
                     [(l,r,i,y),(l,r,i+1,y),(L,R,i+1,Y),(L,R,i,Y)]]
                if g=='body':plate(s,poly,col,d)
                else:m.face([skin(s*x,h,d) for x,h in poly],col,g,(s*.5,.17,1))
    def logo(x,y,r,c,d):
        m.disc(skin(x,y,d),(0,-.242,1),r,c,n=24)

    for s in (-1,1):
        # The continuous graphic travels around the rounded cheeks to the
        # window line. Subdivide both sides at common levels for a clean slope.
        def cuts(row):
            t,x,z,p,q=row
            frac=min(1,(t/2.07)**2.15)
            h=.965+.494*frac
            return [.91,h,h+.082+.025*frac,h+.138+.042*frac,p,q,3.616]
        stations=[row for j,row in enumerate(SECTION_HD) if j%2==0 or .84<row[0]<1.64]
        for a,b in zip(stations,stations[1:]):
            l,r=cuts(a),cuts(b)
            for j,c in enumerate([WHITE,RED,WHITE,COAL,RED,COAL if a[0]<1.21 else 'd7dade']):
                i0,i1=l[j],l[j+1]
                k0,k1=r[j],r[j+1]
                # Intersect the angular strip with horizontal reference planes.
                u,v=a[0],b[0]
                start=[(u,i0),(v,k0),(v,k1),(u,i1)]
                for k,(level,_) in enumerate(SLOPE_HD[1:],1):
                    if k%2 and (level>3.09 or level<1.158 or u>=1.65):continue
                    low=[];high=[]
                    for i,p in enumerate(start):
                        x,y=p;X,Y=start[i-1]
                        if (y<level)!=(Y<level):
                            pt=(x+(X-x)*(level-y)/(Y-y),level)
                            low.append(pt);high.append(pt)
                        (low if y<level else high).append(p)
                    if len(low)>2:
                        if level<=3.09:
                            plate(s,low,c,liner=level>(1.18 if u>=1.21 else 1.58))
                        else:
                            m.face([skin(s*t,h) for t,h in low],c,normal=(s*.64,.23,.75))
                    start=high
                    if not high:break
        # Front window: bent edges, black gasket, silver outline, recessed blue pane.
        aperture=[(1.748,0,.387),(1.782,0,.509),(1.866,0,.625),(2.02,0,.701),
                  (2.29,0,.777),(2.57,0,.836),(2.675,0,.83),(2.738,0,.761)]
        for shrink,c,d in [(0.,TRIM,.014),(.026,STEEL,.023),(.039,LOW,.027),(.066,GLASS,.038)]:
            sheet(s,[(2.25+(y-2.25)*(1-1.9*shrink),0,h-shrink) for y,_,h in aperture],c,d,7)
        sheet(s,[(2.76,0,.78),(2.82,0,.872),(2.982,0,.861),(3.018,0,.785)],TRIM,.018,6)
        sheet(s,[(2.795,.536,.813),(2.848,.539,.832),(2.86,.547,.812)],'e2edf0',.038,3,'light')
        # The three lamps follow the upward curve of each eye.
        sheet(s,[(1.286,.712,.832),(1.358,.796,1.008),(1.472,.907,1.107),
                 (1.609,1.002,1.136),(1.825,1.098,1.152),(1.889,1.144,1.15)],'535d65',.022,4)
        for x,y,r,mode in [(.922,1.395,.053,'taillight'),(1.018,1.512,.079,'headlight'),(1.10,1.686,.043,'headlight')]:
            optics(m,skin,x*s,y,r,.062,mode=='taillight')

        # Driver's side glazing sweeps up into the painted eyebrow.
        for c,d,pad in [(TRIM,.012,0.),('435664',.016,.033),(GLASS,.023,.051)]:
            sheet(s,[(1.887+pad,1.412+pad,2.274-pad),(1.975+pad,1.381+pad,2.373-pad),
                      (2.334,1.413+pad,2.373-pad),(2.62,1.523+pad,2.373-pad),
                      (2.731-pad,1.68+pad,2.35-pad),(2.756-pad,1.764+pad,2.29-pad)],c,d,8)
        for t in (2.56,3.344):
            m.rod(skin(s*t,.943,.007),skin(s*t,2.91,.007),.009,LOW,n=5)
        sheet(s,[(1.884,2.692,3.198),(1.956,2.646,3.246),(2.62,2.646,3.246),
                 (2.724,2.691,3.198)],TRIM,.019)
        sheet(s,[(1.939,2.721,3.172),(2.661,2.721,3.172)],GLASS,.027)
        m.box(1.425*s,1.285,root+.551,1.448*s,1.493,root+.636,'6f7c86')
        m.box(1.448*s,1.365,root+.505,1.46*s,1.417,root+.631,'a7acb0@metal')
        m.box(1.308*s,1.693,root+.48,1.387*s,1.722,root+.741,'a7acb0@metal','interior')
        m.rod(skin(2.524*s,1.141,-.058),skin(2.524*s,3.079,-.058),.012,'182634','interior',6)
        m.box(1.293*s,1.827,root+1.016,1.377*s,1.864,root+1.458,'333e49','interior')
        # Concealed demister slot between control panel and steeply raked nose.
        for i in range(8):
            x=i*.136*s;X=(i+1)*.136*s
            m.face([(x,1.624,root+1.747),(X,1.624,root+1.747),skin(X,1.709,-.049),skin(x,1.709,-.049)],
                   '282828@leather','interior',(0,1,0))
            m.face([(x,3.149,root+1.813),(X,3.149,root+1.813),skin(X,3.09,-.049),skin(x,3.09,-.049)],
                   '465562','interior',(0,-1,0))
        # Close the return into the forward overhead corners along the arc.
        points=[1.088,1.21,1.29,1.4,1.6,1.8,2.0,2.3,2.6,2.9,3.2,3.57]
        for a,b in zip(points,points[1:]):
            p,q=skin(s*a,3.09,-.049),skin(s*b,3.09,-.049)
            def ceiling(u,pos):
                return (s*min(1.301,u),3.149,min(pos[2],root+1.813))
            m.face([p,q,ceiling(b,q),ceiling(a,p)],'465562','interior',(-.24*s,-1,-.15))
        for j in range(4):
            zz=2.783+.042*j
            m.box(.243*s,1.694+j*.002,root+zz,.799*s,1.697+j*.002,root+zz+.015,'131d26','interior')
        # Lateral camera on the frame behind the curved quarter light.
        m.box(s*1.416,2.826,root+.647,s*1.443,2.925,root+.839,'314153')
        m.rod((s*1.43,2.872,root+.594),(s*1.43,2.872,root+.672),.03,STEEL,n=9)
        m.disc((s*1.43,2.872,root+.593),(0,0,-1),.023,TRIM,n=9)
        m.disc((s*1.43,2.872,root+.591),(0,0,-1),.012,'4d819c',n=9)
        m.label(side(s,root+.659,1.16,.46,.104,1.432),'0103',LOW,WHITE,font='din')
        # Lower fairing is split for the coupler pocket.
        levels=[(.315,.638,1.132,.661),(.415,.634,1.26,.514),(.714,.636,1.354,.414),
                (.813,.631,1.399,.405),(.888,.576,1.411,.408),(.91,.532,1.42,.41)]
        def row(y,x0,w,z):
            return [(s*x,y,end-h) for x,h in [(x0,z),(w*.69,z+.019),(w*.834,z+.067),
                                    (w*.939,z+.164),(w*.986,z+.312),(w,z+.532),(w,1.852)]]
        for bot,top in zip(levels,levels[1:]):
            l,r=row(*bot),row(*top)
            for i in range(len(l)-1):
                m.face([l[i],l[i+1],r[i+1],r[i]],GRAY if top[0]<.812 else WHITE,normal=(s*.62,-.24,1))
            m.face([l[0],r[0],(s*top[1],top[0],end-1.03),(s*bot[1],bot[0],end-1.03)],LOW,normal=(-s,0,0))
        bottom=row(*levels[-1])
        target=[skin(s*t,.91) for t in [.532,.98,1.18,1.4,1.6,1.86,2.535]]
        for j in range(6):
            m.face([bottom[j],bottom[j+1],target[j+1],target[j]],WHITE,normal=(0,-1,0))
        m.box(s*1.248,.738,root,s*1.42,.91,end-1.65,WHITE)
        m.box(s*.716,.483,end-.506,s*1.05,.741,end-.429,LOW)
        for j in range(6):
            x=s*(.735+j*.057)
            m.box(x,.499,end-.43,x+s*.018,.72,end-.417,TRIM)
        m.box(.415*s,.487,end-.878,.568*s,.792,end-.764,TRIM)
        m.rod((s*.458,.556,end-.812),(s*.21,.438,end-.359),.029,TRIM,n=5)
    # Windshield wiper, marking and two-line destination.
    for x0,y0,x1,y1 in [(-.13,1.575,.414,2.093),(-.056,1.589,.451,2.068),
                          (.099,1.855,.573,2.291)]:
        p=[skin(x0+(x1-x0)*t,y0+(y1-y0)*t,.082 if x0<0 else .101) for t in [0,.333,.667,1]]
        for a,b in zip(p,p[1:]):m.rod(a,b,.012 if x0<0 else .018,TRIM,n=6)
        if x0<0:
            m.rod(skin(x0,y0,.053),skin(x0,y0,.107),.032,LOW,n=9)
            m.disc(skin(x0,y0,.11),(0,0,1),.014,STEEL,n=7)
    m.rod(skin(.414,2.093,.087),skin(.414,2.093,.14),.026,'425261',n=9)
    footwell(m,root,root+1.747,1.088,1.624)
    overhead(m,root,1.813,RED)
    logo(0,1.364,.181,STEEL,.025)
    logo(0,1.364,.165,WHITE,.032)
    m.face([skin(x,y,.049) for x,y in [(-.131,1.342),(.062,1.486),(.126,1.487),(-.036,1.339)]],RED,normal=(0,0,1))
    m.face([skin(x,y,.049) for x,y in [(-.108,1.269),(.055,1.407),(.124,1.405),(-.032,1.269)]],RED,normal=(0,0,1))
    m.label([skin(x,y,.055) for x,y in [(-.414,2.979),(-.414,2.844),(.414,2.844),(.414,2.979)]],
            '金义东   秦塘','ffce67',TRIM,'light')
    m.label([skin(x,y,.056) for x,y in [(-.242,2.84),(-.242,2.784),(.242,2.784),(.242,2.84)]],
            'QINTANG','ffd887',TRIM,'light','din')
    m.box(-.65,.362,end-1.28,.65,.914,end-1.042,TRIM)
    m.box(-.548,.836,end-1.04,.548,.916,end-.383,LOW)
    m.box(-.639,.311,end-.864,.639,.364,end-.526,LOW)
    m.rod((0,.628,end-1.13),(0,.628,end-.27),.121,GRAY,n=8)
    m.box(-.249,.532,end-.291,.249,.793,end-.09,LOW)
    m.box(-.167,.714,end-.14,.167,.834,end-.061,STEEL)
    m.box(-.229,.508,end-.078,.229,.715,end-.019,TRIM)
    for x in [-.124,.124]:
        m.disc((x,.615,end-.013),(0,0,1),.079,STEEL)
        m.disc((x,.615,end-.008),(0,0,1),.055,LOW)
