"""The stainless-steel Beijing DKZ53 and the SFM80 express.
The emergency exit, wiper pivots and lens assemblies follow the cab profile.
"""
from math import cos, sin, pi
from coaches import side
from beijing import Port, openings, lining, side_ports, projector, fair

SILVER='c0c8ce'
ROSE='d79b9f'
WHITE='f4f4f0'
PINK='e990c1'
RED='be424a'
BLACK='0d141e'
RUBBER='151e28'
STEEL='798a96'
TRIM='3e4953'
LENS='253849'
GLASS='234153'
EDGE='cbd3da'
MODELS={
 'bj14':dict(city='北京',line='14',model='DKZ53',train='A',doors=5,
    head=24.39,mid=22.8,nose=2.62,
    bands=[(1.021,'929ca5'),(1.06,'d1d6da'),(2.89,SILVER),(2.932,'a4afb8'),(3.09,SILVER)],
    door=ROSE,accent='cb818a',seat='98cf35',number='204',dest='善各庄',start='张郭庄',
    via=['园博园','西局','北京南站','十里河','大望路','望京'],consist='HPMMPT',
    sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-132-T.html',
             'https://www.trainnets.com/archives/47078',
             'https://www.urbanrail.net/as/cn/beij/pix/beijing-line14.htm',
             'https://jtw.beijing.gov.cn/xxgk/xwfbh/201912/t20191209_1007420.html'],
    note='不锈钢车体配浅粉色车门，前脸的灯带贯穿左右。'),
 'bj19':dict(city='北京',line='19',model='SFM80',train='A',doors=5,
    head=24.39,mid=22.8,nose=2.96,
    bands=[(1.017,'d4d7d8'),(1.428,WHITE),(1.556,RED),(1.693,PINK),
           (1.805,WHITE),(2.917,'202733'),(3.09,WHITE)],
    door='bands',accent='be679b',seat='b182a8',number='19020',dest='牡丹园',start='新宫',
    via=['草桥','景风门','牛街','太平桥','平安里','积水潭'],consist='HPMPMMPT',
    sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-159-T.html',
             'https://www.beijing.gov.cn/renwen/sy/whkb/202108/t20210823_2474569.html',
             'https://zh.wikipedia.org/wiki/北京地铁19号线'],
    note='白色前罩和分体式弧形灯组，车侧双色腰线在司机窗后下折。')
}

# Heights, half widths, and setback from the leading coupling plane.
ARCH=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
      (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
DEPTH={
 'bj14':[(.42,.67),(.68,.53),(.91,.495),(1.04,.478),(1.22,.465),
         (1.692,.468),(3.08,.535),(3.31,.562),(3.44,.612),(3.52,.68),
         (3.582,.749),(3.616,.854)],
 'bj19':[(.42,.89),(.76,.635),(.91,.516),(1.06,.434),(1.89,.435),
         (3.09,.729),(3.30,.805),(3.49,.933),(3.58,1.069),(3.616,1.24)]
}


def desk(key):
    return (1.397 if key=='bj14' else 1.556),-.53

DEPTH={k:[p for j,p in enumerate(fair(fair(v))) if j%2==0 or 1.86<p[0]<3.09] for k,v in DEPTH.items()}
ARCH=fair(ARCH)


def lerp(rows,h):
    if h<=rows[0][0]: return rows[0][1]
    for (a,x),(b,y) in zip(rows,rows[1:]):
        if h<=b: return x+(y-x)*(h-a)/(b-a)
    return rows[-1][1]


def profile(m,key,end):
    # The hood, wipers and glass use the same two-part cheek curvature.
    def pt(x,y,d=0):
        return x,y,end-lerp(DEPTH[key],y)-max(0,abs(x)-.385)*(.089 if key=='bj19' else .062)+d
    def patch(s,rows,col,d=.006,g='body'):
        for (y,a,b),(Y,A,B) in zip(rows,rows[1:]):
            # Clip decals to the breaks in the underlying loft to keep
            # lettering, reflective rims and dark glass out of the shell.
            ys=[y]+[h for h,_ in DEPTH[key] if y<h<Y]+[Y]
            for u,v in zip(ys,ys[1:]):
                l=a+(A-a)*(u-y)/(Y-y)
                r=b+(B-b)*(u-y)/(Y-y)
                L=a+(A-a)*(v-y)/(Y-y)
                R=b+(B-b)*(v-y)/(Y-y)
                if l<.385<r and L<.385<R:
                    m.face([pt(s*l,u,d),pt(s*.385,u,d),pt(s*.385,v,d),pt(s*L,v,d)],
                           col,g,(0,0,1))
                    l=L=.385
                m.face([pt(s*l,u,d),pt(s*r,u,d),pt(s*R,v,d),pt(s*L,v,d)],
                       col,g,(0,0,1))
    def tag(x,y,w,h,text,fg,bg=BLACK,g='body',font='bold',d=.033):
        m.label([pt(x+a*w/2,y+b*h/2,d) for a,b in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                text,fg,bg,g,font)
    return pt,patch,tag


def shell(m,key,root,end):
    express=key=='bj19'
    pt,_,_=profile(m,key,end)
    panels=WHITE if express else 'd8dee3'
    flank='414a53' if express else '5d6874'
    heights=sorted({y for y,_ in DEPTH[key]}|{y for y,_ in ARCH}|
                   {.91,1.08,1.294,1.601,1.89,2.88,3.09})
    def section(s,y):
        # The centre opening below the escape hatch contains the automatic coupler.
        w=lerp(ARCH,y)
        if y<.91: w=lerp([(.42,1.196),(.68,1.34),(.91,1.42)],y)
        inner=lerp([(.42,.622),(.802,.576),(.992,.448),(1.08,.404)],y) if y<1.08 else 0.
        u=min(w*(.805 if express else .836),w-.002) if w else 0
        cut=min(u,max(inner,.385))
        face=[pt(s*x,y) for x in (inner,cut,u)]
        # Each cheek is lofted to the full-width bodyside, then straight to root.
        radius=min(.561 if express else .383,w*.5)
        for a in [j*pi/16 for j in range(1,9)]:
            face.append((s*(u+(w-u)*sin(a)),y,face[2][2]-(1-cos(a))*radius))
        start=max(root,end-1.916) if y<.91 else root
        face.append((s*w,y,start))
        return face
    for s in (-1,1):
        for y,Y in zip(heights,heights[1:]):
            a,b=section(s,y),section(s,Y)
            if Y==1.08: b[0]=b[1]=pt(s*.404,Y)
            col=panels if y>=1.08 else flank
            for i in range(len(a)-1):
                # A bright strip at the gutter and dark side frames on the train ends.
                c=col
                if i==len(a)-2 and y>3.322: c='aab4bd' if not express else 'dedfe1'
                if i==len(a)-2 and y>=.91 and Y<=1.08: c=panels
                if i==len(a)-2 and y<.91: c=flank
                m.face([a[i],a[i+1],b[i+1],b[i]],c,'body',
                       (s*min(1,max(0,(i-1)/8)),.94 if y>=3.175 else 0,
                        min(1,(len(a)-2-i)*.16)))
            if Y<=1.08:
                m.face([a[0],b[0],(s*.391,.42+(Y-.42)*.804,end-1.52),(s*.391,.42+(y-.42)*.804,end-1.52)],TRIM,'body',(-s,0,0))
        # Taper the dark coupler fairing into the main sill beam.
        m.face([(s*1.421,.907,section(s,.91)[-2][2]+.004),
                (s*1.421,1.08,section(s,1.08)[-2][2]+.004),
                (s*1.421,1.08,end-1.65),(s*1.421,.907,end-1.929)],flank,'body',(s,0,0))
        # The side beam sits above the bogie and hides the chassis.
        m.box(1.26*s,.704,root,1.412*s,.918,end-1.64,flank)
    # Coupler tunnel below the walkable cab floor. The lead sill curves up at the nose.
    m.box(-1.29,.675,end-1.78,1.29,.978,end-1.514,'202a32')
    m.box(-.553,.465,end-1.618,.553,.963,end-1.438,RUBBER)
    m.box(-.45,.944,end-1.56,.45,.985,end-.48,TRIM)
    m.face([(-.45,.964,end-1.024),(.45,.964,end-1.024),pt(.45,1.08),pt(-.45,1.08)],
           TRIM,'body',(0,-1,0))


def coupler(m,end):
    # A stepped post, pivot socket, cable trough and air hoses.
    m.box(-.159,.594,end-1.48,.159,.771,end-.392,TRIM)
    m.box(-.122,.596,end-.61,.122,.776,end-.269,STEEL)
    for z in (.392,.584):
        m.box(-.157,.558,end-z-.034,.157,.811,end-z+.034,'667280')
    m.box(-.243,.549,end-.296,.243,.805,end-.151,TRIM)
    m.box(-.233,.555,end-.153,.233,.797,end-.106,STEEL)
    m.box(-.208,.544,end-.113,.226,.773,end-.086,'abb3b7')
    m.rod((.093,.671,end-.088),(.093,.671,end-.071),.087,TRIM,n=12)
    m.disc((.093,.671,end-.068),(0,0,1),.063,BLACK,n=12)
    m.rod((-.089,.663,end-.099),(-.089,.663,end-.02),.054,'646f72')
    for s in (-1,1):
        for y in (.584,.734):
            m.disc((s*.185,y,end-.082),(0,0,1),.012,'383c41',n=6)
        pts=[(.324,.858,-1.311),(.381,.542,-1.016),(.306,.457,-.61),(.229,.501,-.4),(.179,.593,-.258)]
        for (x,y,z),(X,Y,Z) in zip(pts,pts[1:]):
            m.rod((s*x,y,end+z),(s*X,Y,end+Z),.025,BLACK,n=5)
        m.box(s*.239,.634,end-.272,s*.264,.713,end-.23,'dbb65d')

def cheeks(m,key,root,end):
    express=key=='bj19'
    for s in (-1,1):
        def panel(rows,c,x=1.424):
            for (y,a,b),(Y,A,B) in zip(rows,rows[1:]):
                m.face([(s*x,y,end-a),(s*x,y,end-b),(s*x,Y,end-B),(s*x,Y,end-A)],
                       c,'body',(s,0,0))
        def block(a,b,y,Y,c,x=1.424):
            panel([(y,a,b),(Y,a,b)],c,x)
        if express:
            # Two diverging strokes below the black ribbon of windows.
            for points,col in (
                ([(.914,1.943,2.174),(1.428,2.12,2.332),(1.556,2.164,2.378)],PINK),
                ([(.914,2.174,2.491),(1.428,2.332,2.657)],RED),
                ([(1.428,2.332,2.96),(1.556,2.378,2.96)],RED),
                ([(1.556,2.164,2.96),(1.693,2.224,2.96)],PINK)):
                panel(points,col)
            block(2.06,2.96,1.805,2.917,'202733')
            panel([(1.208,1.661,2.044),(1.259,1.529,2.082),(1.576,1.36,2.2),
                   (1.807,1.286,2.286),(2.104,1.319,2.436),(2.712,1.501,2.5),
                   (2.854,1.624,2.58),(2.917,1.748,2.7)],RUBBER,1.426)
            panel([(1.783,1.50,2.178),(1.844,1.449,2.214),(2.722,1.662,2.214),
                   (2.788,1.72,2.175)],BLACK,1.429)
            panel([(1.832,1.538,2.15),(1.868,1.487,2.182),(2.702,1.696,2.182),
                   (2.741,1.735,2.147)],GLASS,1.433)
            m.disc((1.434*s,1.587,end-1.607),(s,0,0),.094,BLACK)
            m.disc((1.438*s,1.587,end-1.607),(s,0,0),.052,TRIM)
            block(2.218,2.237,1.151,2.745,'4d5360',1.44)
        else:
            # Flush driver door with its own rubber seal, recessed window, and handle.
            block(1.467,2.465,1.007,3.052,'75808b')
            block(1.479,2.45,1.03,3.037,'d5dce0',1.426)
            for i,col in enumerate((RUBBER,BLACK,GLASS)):
                d=i*.031
                panel([(1.815+d,1.754+d,2.198-d),(1.881+d,1.688+d,2.264-d),
                       (2.803-d,1.688+d,2.264-d),(2.869-d,1.754+d,2.198-d)],col,1.428+i*.003)
            block(2.233,2.368,1.477,1.671,TRIM,1.431)
            m.box(s*1.432,1.5,end-2.314,s*1.456,1.644,end-2.273,EDGE)
            m.box(s*1.264,.848,end-2.487,s*1.481,.91,end-1.423,STEEL)
            block(.973,1.376,1.88,2.829,RUBBER)
            panel([(1.924,1.031,1.329),(2.788,1.078,1.329)],GLASS,1.43)
            for z in (1.508,2.405):
                block(z,z+.03,1.081,1.75,'b3bbc4',1.429)
            # Depot code on the cab side.
            m.label(side(s,end-1.91,1.282,.498,.115,1.435),'204 Tc1',TRIM,'bec5c9',font='din')
            block(2.468,2.62,2.89,2.932,'a4afb8',1.429)
        block(2.358,2.582,2.949,3.015,TRIM,1.432)
        block(2.381,2.557,2.959,3.004,'f1b056',1.435)


def wiper(m,pt,s,express):
    def v(x,y,d=.061): return pt(x*s,y,d)
    if express:
        a,b,c,d=(.777,1.782),(.978,2.34),(.869,1.974),(1.057,2.713)
    else:
        a,b,c,d=(.615,1.912),(.925,2.426),(.835,2.028),(1.024,2.875)
    m.rod(v(*a,.024),v(*a,.079),.041,BLACK,n=8)
    m.disc(v(*a,.08),(0,0,1),.02,'7c8589',n=6)
    for t in (0,.037):
        m.rod(v(a[0]+t,a[1]),v(b[0]+t,b[1]),.009,BLACK,n=5)
    points=[(c[0]+(d[0]-c[0])*i/4,c[1]+(d[1]-c[1])*i/4) for i in range(5)]
    for (x,y),(X,Y) in zip(points,points[1:]):
        m.rod(v(x,y,.059),v(X,Y,.059),.015,BLACK,n=6)
        m.rod(v(x-.006,y,.073),v(X-.006,Y,.073),.007,STEEL,n=5)
    m.rod(v(*b,.044),v(*b,.086),.024,RUBBER,n=8)
    m.disc(v(*b,.087),(0,0,1),.013,'bac6ca',n=8)


def sfm(m,root,end):
    pt,patch,tag=profile(m,'bj19',end)
    for s in (-1,1):
        patch(s,[(1.081,0,.45),(1.284,0,.823),(1.44,0,.995),(1.54,0,1.045),
                 (1.764,0,1.101),(1.89,0,1.124),(3.09,0,1.13),
                 (3.30,0,1.083),(3.49,0,.947),(3.58,0,.652)],BLACK,.012)
        # Upright central access door, two curved wing windows, upper display panels.
        patch(s,[(1.083,0,.393),(1.89,0,.393),(3.09,0,.393),
                 (3.30,0,.393),(3.369,0,.393)],'1a222c',.016)
        patch(s,[(1.107,.393,.411),(1.89,.393,.411),(3.09,.393,.411),
                 (3.3,.393,.411),(3.361,.393,.411)],'080d13',.022)
        patch(s,[(1.89,0,.396),(1.906,0,.396)],'52585c',.021)
        for j,col in enumerate(('6d777f','111a27',GLASS)):
            o=(0,.014,.042)[j]
            edge=3.332 if j!=2 else 2.976
            patch(s,[(1.91+o if j!=2 else 2.107,.412+o,.975-o),
                     (1.947+o if j!=2 else 2.121,.412+o,1.007-o),
                     (2.936,.412+o,1.079-o),
                     (edge-.019,.412+o,1.069-o),
                     (edge,.412+o,1.034-o)],
                  col,.019+j*.004)
        patch(s,[(2.106,0,.243),(2.913,0,.243)],'0c131d',.026)
        patch(s,[(2.145,0,.213),(2.871,0,.213)],'304652',.03)
        patch(s,[(3.103,.461,1.04),(3.296,.461,1.038)],'060d14',.033)
        # Slanted, segmented marker lamps.
        for j,col in enumerate((EDGE,TRIM,'101a25')):
            q=j*.012
            patch(s,[(1.238+q,.503+q,.557-q),(1.283+q,.488+q,.697-q),
                     (1.394,.475+q,.876-q),(1.509,.706+q,.95-q),
                     (1.636-q,.804+q,.986-q),(1.658-q,.86+q,.94-q)],col,.022+j*.004)
        projector(m,pt,s*.625,1.354,.086,.035,False)
        projector(m,pt,s*.862,1.548,.068,.035,True)
        for j in range(5):
            a=.712+.043*j
            h=1.333+.023*j+.002*j*j
            patch(s,[(h,a,a+.025),(h+.033,a-.016,a+.009)],'8ba2ac',.042)
            patch(s,[(h,a,a+.025),(h+.033,a-.016,a+.009)],'f8f4de',.047,'headlight')
        # Ribbed impact absorbers in the dark grey bumper.
        patch(s,[(.802,.803,1.121),(.91,.738,1.124),(1.024,.662,1.104)],
              BLACK,.022)
        for j in range(4):
            y=.826+.055*j
            m.box(.782*s,y,end-.646,1.097*s,y+.023,end-.393,TRIM)
            m.box(.784*s,y+.024,end-.4,1.101*s,y+.028,end-.387,STEEL)
    tag(0,1.649,.464,.167,'北 京','f4efe8','1a222c',font='serif')
    tag(0,1.351,.442,.103,'19020','f5f6f2','1a222c',font='din')
    tag(-.743,3.188,.476,.128,'牡丹园','ffb34a','060d14','light',d=.046)
    tag(.754,3.188,.397,.12,'19号线','ffb34a','060d14','light',d=.046)


def front(m,key,root,end):
    pt,_,_=profile(m,key,end)
    express=key=='bj19'
    if express:
        ports=[Port(pt,0,2.135,2.92,.415,.954,.052,(.415,1.023),4),
               Port(pt,0,2.135,2.92,-.954,-.415,.052,(-1.023,-.415),4),
               Port(pt,0,2.159,2.856,-.198,.198,.034,nx=3)]
        ports+=side_ports(root,[(1.878,2.703,.801,1.428,.042,(.801,1.242))])
    else:
        ports=[Port(pt,0,1.966,2.827,.411,1.012,.045,nx=4),
               Port(pt,0,1.966,2.827,-1.012,-.411,.045,nx=4),
               Port(pt,0,1.934,2.857,-.307,.307,.049,nx=4)]
        ports+=side_ports(root,[(1.899,2.789,.439,.842,.052),
                                 (1.956,2.749,1.312,1.555,.042,(1.312,1.515))])
    with openings(m,root,ports):
        shell(m,key,root,end)
        cheeks(m,key,root,end)
        if express: sfm(m,root,end)
        else: dkz(m,root,end)
        lining(m,key,root,pt)
    for s in (-1,1):
        if express:
            m.box(s*1.334,1.865,end-2.01,s*1.453,2.711,end-1.991,TRIM)
        else:
            m.box(s*1.334,2.015,end-2.21,s*1.453,2.034,end-1.745,STEEL)
        wiper(m,pt,s,express)
    coupler(m,end)


def dkz(m,root,end):
    pt,patch,tag=profile(m,'bj14',end)
    # Rounded bell-shaped graphite mask, interrupted by a single lilac belt.
    band='c787ac'
    for s in (-1,1):
        edge=[(.45,.653,.89),(.496,.646,1.013),(.566,.632,1.102),
              (.65,.625,1.145),(.775,.611,1.158),(.81,.599,1.158),
              (1.024,.47,1.151),(1.068,.425,1.15),(1.089,.382,1.149)]
        patch(s,edge,'dce0e2',.016)
        patch(s,[(y,a+.024,b-.02) for y,a,b in edge],'17202b',.023)
        patch(s,[(1.086,0,1.149),(1.692,0,1.15),(3.08,0,1.133),
                 (3.265,0,1.116),(3.37,0,1.073),(3.422,0,.992),
                 (3.446,0,.902)],'dce0e2',.013)
        patch(s,[(1.083,0,1.129),(1.692,0,1.13),(3.08,0,1.112),
                 (3.262,0,1.096),(3.347,0,1.056),(3.406,0,.976),
                 (3.43,0,.896)],BLACK,.02)
        patch(s,[(1.083,0,.423),(1.107,0,.407)],'c9d0d7',.03)
        patch(s,[(1.116,.378,.4),(3.34,.378,.4)],'363d42',.027)
        patch(s,[(1.697,0,1.119),(1.741,0,1.118)],'26303d',.026)
        # The hinged centre pane is slightly narrower than the driving windscreens.
        patch(s,[(1.865,0,.363),(2.943,0,.363)],'162433',.026)
        patch(s,[(1.912,0,.322),(2.883,0,.322)],'243847',.031)
        for j,col in enumerate(('35414c',BLACK,GLASS)):
            d=j*.012
            patch(s,[(1.866+d,.432+d,1.034-d),(1.902+d,.411+d,1.059-d),
                     (2.889-d,.411+d,1.045-d),(2.921-d,.435+d,1.019-d)],col,.023+j*.004)
        patch(s,[(2.832,.438,1.014),(2.883,.442,1.021)],'1a2c39',.04)
        patch(s,[(1.221,0,1.113),(1.47,0,1.114)],'956783',.036)
        patch(s,[(1.237,0,1.109),(1.453,0,1.109)],band,.041)
        # Horizontal lamps recessed into the colour strip.
        for j,c in enumerate(('b981a0','3c323f','1b1b25')):
            d=j*.011
            patch(s,[(1.234+d,.577+d,1.031-d),(1.283+d,.521+d,1.083-d),
                     (1.409-d,.521+d,1.083-d),(1.456-d,.581+d,1.031-d)],c,.046+.004*j)
        projector(m,pt,s*.977,1.345,.081,.057,False)
        projector(m,pt,s*.776,1.345,.049,.057,True)
        for j in range(3):
            a=.59+j*.036
            patch(s,[(1.308,a,a+.019),(1.375,a,a+.019)],'575260',.06)
    # Plum circular operator emblem with fine silver strokes.
    m.disc(pt(0,1.346,.053),(0,0,1),.119,'8e194e',n=18)
    for a,b in [((0,1.243),(0,1.45)),((-.076,1.345),(.076,1.345))]:
        m.rod(pt(*a,.06),pt(*b,.06),.012,'eeeff2',n=6)
    for s in (-1,1):
        for j in (-1,1):
            m.rod(pt(.071*s,1.345,.06),pt(.042*s,1.345+j*.059,.06),.011,'eeeff2',n=5)
    tag(-.666,3.173,.652,.156,'善各庄','ffbd5d',BLACK,'light',d=.038)
    tag(-.194,3.173,.174,.138,'14','ffbd5d',BLACK,'light','din',.038)
    tag(.674,3.175,.458,.179,'北 京','faf3ee',BLACK,'body','serif',.038)
    tag(-.843,1.599,.365,.103,'204','dee1e6',BLACK,'body','din',.042)
    m.box(-.382,3.583,root+.143,.382,3.663,root+.423,STEEL)
    m.box(-.416,3.653,root+.134,.416,3.702,root+.445,'aeb7be')
