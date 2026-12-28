"""Low-floor tramcars of Jiangsu and Zhejiang.

The cab is lofted through horizontal station sections.  Windshield, trim and
light carriers are built on the same sections so they follow the rolled nose.
"""
from math import cos, sin, pi
from bisect import bisect_right
from coaches import side, stripe

GLAZE='17222c'
DARK='111a23'
STEEL='92a2ad'
SILVER='c7cfd4'
MILK='f1f2ef'
VIOLET='633598'
PURPLE='703fba'
GREEN='79b839'
PEAR='bed859'
CINNABAR='ec4829'

MODELS={
    'szu1':dict(city='苏州',line='高新有轨电车1号线',model='PM067',number='0106',
        kind='tram',accent='69ab35',head=7.84,mid=5.70,nose=2.45,
        lengths=[7.84,5.70,5.25,5.70,7.84],doorsList=[1,1,0,1,1],
        consist='HMPMT',doors=1,headDoors=1,doorwidth=1.28,
        bands=[(1.047,GREEN),(1.21,PEAR),(1.58,'e5ebda'),(2.923,GLAZE),(3.09,GREEN)],
        door=GLAZE,door_trim='a4ce47',seatcolor='80bc4b',pole='a6b7b7',
        start='狮子山',via=['新区公园','白马涧生态园','阳山南','龙康路','秀岸','石帆'],dest='西洋山',
        note='浦镇首批五模块列车，采用草绿涂装，饱满的车头和弧形下唇组成笑脸。',
        sources=['https://www.crrcgc.cc/pz/2014-10/31/article_069D79DA010C434B95F6C494A64F939A.html',
                 'https://www.china-emu.cn/UrbanRails/Line/320591/',
                 'https://www.sohu.com/a/343828313_492547',
                 'https://d1c4d7gnm6as1q.cloudfront.net/Pictures/2000xAny/6/6/1/10661_tn_cn-suzhou_tram-andrew_benton.jpg']),
    'szu2':dict(city='苏州',line='高新有轨电车2号线',model='PM089',number='0206',
        kind='tram',accent='e8472f',head=7.95,mid=5.66,nose=2.75,
        lengths=[7.95,5.66,5.20,5.66,7.95],doorsList=[1,1,0,1,1],
        consist='HMPMT',doors=1,headDoors=1,doorwidth=1.28,
        bands=[(1.045,'606973'),(1.47,SILVER),(1.58,CINNABAR),(2.92,DARK),(3.03,'dd442b'),(3.09,SILVER)],
        door='242933',door_trim='ed4a2f',seatcolor='ee7d4f',pole='acb7bd',
        start='龙康路',via=['漓江路','树山','通安','虎疁路','兴贤桥北','鸿福路'],dest='苏州新区火车站',
        note='“自由行驶”方案以水滴为灵感，橙红饰线绕过黑色面罩。示例交路前往苏州新区火车站。',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-365-T.html',
                 'https://www.sohu.com/a/250024960_351257','https://www.sndtd.cn/info/list/133',
                 'https://www.sohu.com/a/343828313_492547']),
    'ha':dict(city='淮安',line='有轨电车1号线',model='HADDB',number='012',
        kind='tram',accent=VIOLET,head=9.545,mid=8.65,nose=2.55,consist='HMMT',
        doors=2,headDoors=1,doorwidth=1.30,
        bands=[(1.098,VIOLET),(1.555,'eeeff2'),(1.61,'292038'),(2.91,GLAZE),(3.09,PURPLE)],
        door=GLAZE,door_trim='9372bb',seatcolor='765da7',pole='b2bac7',
        start='体育馆',via=['淮海东路','运河广场','水渡口','政务中心','森林公园'],dest='南门',
        note='株机四模块超级电容电车。车头下缘向两边挑起，车侧以紫色双曲线表现淮安水网。',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-460-T.html',
                 'https://www.stec.net/site/newsdetail/568',
                 'https://zh.wikipedia.org/wiki/淮安有轨电车1号线',
                 'https://sthjt.hunan.gov.cn/uploadfiles/201503/20150330094210272.pdf#page=22']),
    'jx':dict(city='嘉兴',line='有轨电车T1线',model='南湖号',number='001',
        kind='tram',accent='b94a38',head=8.29,mid=6.32,nose=2.74,
        lengths=[8.29,6.32,5.58,6.32,8.29],doorsList=[1,1,0,1,1],
        consist='HMMMT',doors=1,headDoors=1,doorwidth=1.30,
        bands=[(1.015,'67717c'),(1.589,MILK),(2.92,'242c38'),(2.987,'ad4338'),(3.09,MILK)],
        door='262e39',seatcolor='648393',pole='c1b39c',
        start='中山东路安乐路',via=['人民公园','嘉兴火车站','纺工路南溪西路','嘉兴一中','由拳路双溪路'],dest='嘉兴南站',
        note='“南湖号”五模块储能式有轨电车，水乡白车身、镜面窗带，车头两侧深色线条取意行船时的浪花。',
        sources=['https://www.thepaper.cn/newsDetail_forward_9233619',
                 'https://www.seetao.com/details/63653.html',
                 'https://www.china-emu.cn/UrbanRails/Line/330401/',
                 'https://www.camet.org.cn/sy/xydt/8095.shtml'])
}

# y, setback at the centre, setback at corner tangency, vehicle half-width.
# Each tram has its own fore-aft curvature, turn-under, and roof header.
SECTIONS={
'szu1':[(.48,.305,.693,1.308),(.57,.216,.714,1.38),(.74,.095,.745,1.414),
        (.91,.068,.776,1.42),(1.17,.057,.812,1.42),(1.52,.116,.846,1.42),
        (1.82,.175,.843,1.42),(2.25,.276,.819,1.42),(2.73,.435,.785,1.42),
        (3.09,.611,.755,1.42),(3.175,.678,.726,1.417),(3.322,.811,.682,1.38),
        (3.454,.992,.669,1.281),(3.54,1.137,.626,1.116),(3.582,1.27,.539,.87),
        (3.608,1.435,.392,.51),(3.616,1.632,.182,0)],
'szu2':[(.48,.242,.937,1.314),(.63,.134,.958,1.397),(.91,.081,1.025,1.42),
        (1.10,.068,1.097,1.42),(1.40,.09,1.105,1.42),(1.67,.135,1.075,1.42),
        (2.12,.275,1.061,1.42),(2.57,.486,1.05,1.42),(2.96,.755,.956,1.42),
        (3.09,.859,.922,1.42),(3.175,.946,.888,1.417),(3.322,1.114,.846,1.38),
        (3.454,1.322,.776,1.281),(3.54,1.545,.717,1.116),(3.582,1.723,.631,.87),
        (3.608,1.87,.506,.51),(3.616,2.041,.344,0)],
'ha':[(.49,.225,.68,1.285),(.586,.116,.668,1.36),(.78,.069,.661,1.407),
      (.91,.058,.618,1.42),(1.15,.091,.612,1.42),(1.46,.143,.657,1.42),
      (1.7,.212,.681,1.42),(2.18,.39,.692,1.42),(2.68,.592,.704,1.42),
      (3.09,.784,.702,1.42),(3.175,.846,.694,1.417),(3.322,.97,.655,1.38),
      (3.454,1.086,.633,1.281),(3.54,1.216,.624,1.116),(3.582,1.332,.538,.87),
      (3.608,1.489,.426,.51),(3.616,1.592,.367,0)],
'jx':[(.475,.194,.878,1.291),(.604,.101,.867,1.361),(.77,.067,.846,1.395),
      (.91,.071,.849,1.42),(1.13,.089,.845,1.42),(1.37,.139,.845,1.42),
      (1.72,.267,.842,1.42),(2.27,.531,.804,1.42),(2.71,.788,.784,1.42),
      (3.09,1.047,.788,1.42),(3.175,1.133,.766,1.417),(3.322,1.279,.733,1.38),
      (3.454,1.434,.666,1.281),(3.54,1.592,.621,1.116),(3.582,1.71,.567,.87),
      (3.608,1.79,.475,.51),(3.616,1.926,.383,0)]}
SHAPE=[(0,0),(.165,.004),(.333,.016),(.47,.036),(.583,.059),(.69,.098),
       (.771,.151),(.845,.231),(.907,.347),(.951,.471),(.982,.64),(.996,.795),(1.,1.)]

def desk(key):
    """Offset to the centre of the driving desk and the driver's sight line."""
    return (1.33 if key=='jx' else 1.29),0.

def _stations(data,stop):
    """Chordal, monotone centre points keep the original tangencies.
    Preserve hard geometric features, e.g. the roof's rear mating flange.
    """
    out=[]
    def between(a,b,c,d):
        left=b-a
        delta=c-b
        right=d-c
        before=0 if left*delta<=0 else 2*left*delta/(left+delta)
        after=0 if right*delta<=0 else 2*right*delta/(right+delta)
        return .5*(b+c)+.125*(before-after)
    for i,(lo,hi) in enumerate(zip(data,data[1:])):
        out.append(lo)
        if i<stop:
            out.append(tuple(between(a,b,c,d) for a,b,c,d in zip(
                data[max(i-1,0)],lo,hi,data[min(i+2,len(data)-1)])))
    return out+[data[-1]]

def front(m,key,b,tip):
    from aperture import cut
    u=MODELS[key]
    sz,drop,ha,jx=[key==k for k in ('szu1','szu2','ha','jx')]
    body={'szu1':GREEN,'szu2':SILVER,'ha':PURPLE,'jx':MILK}[key]
    edge={'szu1':PEAR,'szu2':CINNABAR,'ha':'e7eaee','jx':'3b414d'}[key]
    sections=_stations(SECTIONS[key],len(SECTIONS[key])-8)
    contour=_stations([(ratio,d**(.69 if drop else .82 if sz else 1.2 if ha else 1.02)) for ratio,d in SHAPE],len(SHAPE))
    rows=[[(r*w,y,tip-z-k*f) for r,f in contour]+[(w,y,b)] for y,z,k,w in sections]
    # Contour of the polycarbonate surround and bonding bead. The opening
    # tapers independently of the outer dark graphic around the windscreen.
    profile={
        'szu1':[(1.657,.719),(1.706,.883),(1.829,1.032),(2.22,1.126),(2.638,1.097),(2.762,1.045),(2.799,.969)],
        'szu2':[(1.688,.713),(1.757,.825),(2.065,.976),(2.429,1.073),(2.694,1.069),(2.766,1.045),(2.799,.969)],
        'ha':[(1.699,.756),(1.742,.873),(1.88,.953),(2.196,1.002),(2.666,1.027),(2.765,.994),(2.799,.924)],
        'jx':[(1.719,.732),(1.78,.872),(1.941,.954),(2.267,1.011),(2.707,1.015),(2.776,.974),(2.799,.912)]
    }[key]
    outline=[(w,y) for y,w in profile]+[(-w,y) for y,w in profile[::-1]]
    with cut(m,b,outline):
        for s in (-1,1):
            for n,(row,q) in enumerate(zip(rows,rows[1:])):
                for i in range(len(contour)-1):
                    color='363f46' if row[0][1]<SECTIONS[key][1][0] else body
                    m.face([(s*x,y,z) for x,y,z in [row[i],row[i+1],q[i+1],q[i]]],color,
                           normal=(s,-.3 if row[0][1]<.91 else 1,1))
            m.face([(s*x,y,z) for x,y,z in rows[0]]+[(0,sections[0][0],b)],DARK,normal=(0,-1,0))
    # Bonded side glass is full-depth. Leave a solid structural return up to
    # the front turn, plus overlapping seals rather than a black painted pane.
    f=tip-b-1.119-(.31 if drop else .078 if ha else .15 if jx else .22)
    sill=1.699
    head=2.792
    fixed=.12
    sidepath=[(sill,f-.124),(1.729,f-.095),(1.918,f-.128),(2.616,f-.402),(2.747,f-.464),(head,f-.509)]
    def lead(y):
        if y<=sill:return sidepath[0][1]
        if y>=head:return sidepath[-1][1]
        n=bisect_right(sidepath,(y,9))
        l,a=sidepath[n-1]
        h,c=sidepath[n]
        return a+(y-l)/(h-l)*(c-a)
    def joint(y):
        n=min(len(rows)-2,max(0,bisect_right(sections,(y,10))-1))
        k1=rows[n][-2]
        k2=rows[n+1][-2]
        t=(y-k1[1])/(k2[1]-k1[1])
        return k1[0]*(1-t)+k2[0]*t,k1[2]*(1-t)+k2[2]*t-b
    planes=sorted(set([r[0] for r in sections]+[y for y,w in sidepath]+[1.575,2.924]))
    for s in (-1,1):
        for y,Y in zip(planes,planes[1:]):
            x,z=joint(y)
            X,Z=joint(Y)
            def wall(a,A,c,C,tint):
                m.face([(x*s,y,b+a),(x*s,y,b+c),(X*s,Y,b+C),(X*s,Y,b+A)],tint,normal=(s,0,0))
            if y>=sill and Y<=head:
                l,h=lead(y),lead(Y)
                wall(0,0,fixed,fixed,DARK)
                wall(l,h,z,Z,DARK)
                for d,tint in ((1,'23405573'),(-1,'89b5be22')):
                    xm=s*(1.419 if d>0 else 1.409)
                    m.face([(xm,y,b+fixed),(xm,y,b+l),(xm,Y,b+h),(xm,Y,b+fixed)],tint,'glass',(d*s,0,0))
                m.face([(s*1.423,y,b+l),(s*1.423,Y,b+h),(s*1.339,Y,b+h),(s*1.339,y,b+l)],'293239','interior',(0,-.3,-1))
                m.face([(s*1.338,y,b+l),(s*1.338,Y,b+h),(s*(X-.074),Y,b+Z),(s*(x-.074),y,b+z)],'414952','interior',(-s,0,0))
            else:
                color=DARK if 1.575<=y<2.924 else '363f46' if y<SECTIONS[key][1][0] else body
                wall(0,0,z,Z,color)
        m.box(s*1.336,1.569,b,s*1.409,sill,b+lead(sill),'353e47','interior')
        m.box(s*1.334,head,b,s*1.409,2.923,b+lead(head),'464c55','interior')
        m.box(s*1.331,sill,b,s*1.41,head,b+fixed,'353d46','interior')
        m.box(s*1.335,1.136,b+.015,s*1.413,1.566,b+lead(sill),'68727a','interior')
        # Narrow fixed pane and pivot. The opaque strip also supports the camera.
        m.box(s*1.376,sill,b+.199,s*1.431,head,b+.229,'141c21')
        for z in (b+.137,b+.201):
            m.box(s*1.369,1.767,z,s*1.392,2.737,z+.008,'98a6af','interior')
        m.box(s*1.317,1.681,b+.086,s*1.378,1.725,b+lead(sill),'575f69','interior')
        m.box(s*1.311,1.729,b+.182,s*1.367,1.757,b+.365,STEEL,'interior')

    def pos(x,y,d=.009):
        # Exact intersection with the diagonally triangulated skin at (x,y).
        j=bisect_right(sections,(y,100))-1
        r,q=rows[j:j+2]
        t=(y-sections[j][0])/(sections[j+1][0]-sections[j][0])
        def mix(p,b):
            return ((1-t)*p[0]+t*b[0],(1-t)*p[2]+t*b[2])
        i=next(k for k in range(len(contour)-1) if mix(r[k+1],q[k+1])[0]+1.e-7>=abs(x))
        split=mix(r[i],q[i+1])
        (x0,z0),(x1,z1)=(mix(r[i],q[i]),split) if abs(x)<split[0] and t>1.e-8 else (split,mix(r[i+1],q[i+1]))
        z=z0+(abs(x)-x0)*(z1-z0)/(x1-x0)
        return x,y,z+d

    def skin(shape,c,d,g='body'):
        # Split tall strips near the corner and at section changes. The
        # narrow facets keep the secondary trim from crossing the shell.
        prev=None
        rows2=[shape[0]]
        for (h,w),(y,v) in zip(shape,shape[1:]):
            cuts=[height for height,z,q,width in SECTIONS[key] if h+.002<height<y-.002]
            if y-h>.239:cuts.append((h+y)/2)
            for q in sorted(set(cuts)):
                rows2.append((q,w+(v-w)*(q-h)/(y-h)))
            rows2.append((y,v))
        edges=[.24,.44,.612,.71,.789,.846,.895,.934,.967,1]
        for y,w in rows2:
            row=[pos(w*f,y,d) for f in [-t for t in edges[::-1]]+[0]+edges]
            if prev:
                for j in range(len(row)-1):m.face([prev[j],prev[j+1],row[j+1],row[j]],c,g,(0,0,1))
            prev=row

    def stroke(points,c,d=.033,r=.012,g='body'):
        for p,q in zip(points,points[1:]):
            m.rod(pos(*p,d),pos(*q,d),r,c,g,n=6)

    def ribbon(s,points,c,d,g='body'):
        prev=None
        for x,y,t in points:
            row=(pos(s*x,y-t,d),pos(s*x,y+t,d))
            if prev:m.face([prev[0],row[0],row[1],prev[1]],c,g,(s,0,1))
            prev=row

    def roundlamp(x,y,r):
        # A concentric projector, silver reflector and amber pilot LEDs.
        # All rings hug the compound-curved lamp tray.
        prev=[]
        rays=[(cos(2*pi*i/24),sin(2*pi*i/24)) for i in range(24)]
        for weight,d,col in [(1.215,.029,None),(1.15,.037,'090f18'),(1.028,.047,'e0e9ef'),
                             (.954,.046,'707e8a'),(.837,.04,'253743'),(.704,.05,'b7cbd6')]:
            pts=[pos(x+r*weight*i,y+r*weight*j,d) for i,j in rays]
            if prev:
                for n,p in enumerate(pts):
                    m.face([prev[n-1],prev[n],p,pts[n-1]],col,normal=(0,0,1))
            prev=pts
        for depth,col,g in ((.052,'6e8493','body'),(.064,'fff7db','headlight'),(.063,'f92332','taillight')):
            p=pos(x,y,depth)
            for n,q in enumerate(prev):
                m.face([prev[n-1],q,p],col,g,(0,0,1))
        for dx,dy in ((-.39,.41),(-.18,.47)):
            m.disc(pos(x+r*dx,y+r*dy,.068),(x*.42,0,1),r*.093,'dfecf5',n=9)
    def sign(txt,y,w,h,offset,colour,bg=DARK,group='light',font='bold'):
        uv=m.atlas.lettering(txt,colour,bg,font)
        def col(t):return uv[0][0]+t*(uv[2][0]-uv[0][0])
        for k in range(8):
            a,l=k/8,(k+1)/8
            pts=[pos(w*(p-.5),y+v*h/2,offset) for p,v in [(a,1),(a,-1),(l,-1),(l,1)]]
            m.face(pts,None,group,(0,0,1),[(col(t),uv[j][1]) for j,t in enumerate([a,a,l,l])])

    # The different outlines carry into the radius and inclination of the main glass.
    if sz:
        mask=[(1.264,.26),(1.317,.68),(1.431,.993),(1.622,1.191),
              (1.822,1.27),(2.22,1.311),(2.73,1.267),(3.09,1.167),
              (3.244,1.009),(3.335,.78)]
    elif drop:
        mask=[(.985,.216),(1.04,.42),(1.18,.644),(1.43,.856),
              (1.719,1.049),(2.065,1.175),(2.429,1.24),(2.738,1.221),
              (3.034,1.12),(3.194,.985),(3.313,.773),(3.382,.563)]
    elif ha:
        mask=[(1.079,.287),(1.12,.66),(1.258,.901),(1.46,1.034),
              (1.721,1.116),(2.196,1.159),(2.69,1.18),(3.09,1.152),
              (3.258,1.098),(3.342,.969)]
    else:
        mask=[(1.181,.411),(1.272,.691),(1.433,.892),(1.789,1.105),
              (2.267,1.175),(2.707,1.172),(3.09,1.115),(3.185,1.061),
              (3.313,.881),(3.36,.701)]
    with cut(m,b,outline):
        skin([(y,w+.055) for y,w in mask],edge,.021)
        skin(mask,DARK,.039)
    # Separate moulded liner. The exterior may be backface-culled in a cab
    # view. Offset the larger inner opening behind the reveal, so there is
    # neither a leak to sky at the rim nor a panel intruding through it.
    liner=[(x*1.021,2.2+(y-2.2)*1.035) for x,y in outline]
    with cut(m,b,liner):
        for s in (-1,1):
            prev=None
            for y in [1.032,1.304,1.575,1.813,2.016,2.305,2.624,2.837,2.975,3.109]:
                row=[pos(s*x,y,-.064) for x in (0,.305,.62,.851,1.008,1.153,1.239,1.299,1.335)]
                row.append((s*1.335,y,b+joint(y)[1]))
                if prev:
                    tint='535d65' if y<1.6 else '747d84' if y>2.95 else '434e57'
                    for i in range(len(row)-1):
                        m.face([prev[i],prev[i+1],row[i+1],row[i]],tint,normal=(-s,0,-1))
                    if y<sill or y>2.837:
                        m.face([prev[-1],row[-1],(s*1.335,y,b),(s*1.335,prev[-1][1],b)],tint,normal=(-s,0,0))
                prev=row
            for left,right in zip(row,row[1:]):
                m.face([(left[0],3.109,b),left,right,(right[0],3.109,b)],'858e94',normal=(0,-1,0))
    # Weather seals: two strips through the cut edge and an interior lip.
    # Follow the arch in plan as well. A straight left-to-right chord
    # would lose several centimetres through the rounded header at centre.
    seal=[]
    for n,(x,y) in enumerate(outline):
        X,Y=outline[n-1]
        steps=18 if Y==y else 2 if abs(Y-y)>.22 else 1
        seal.extend((X+(x-X)*i/steps,Y+(y-Y)*i/steps) for i in range(1,steps+1))
    outline=seal
    inner=[(x*.969,2.214+(y-2.214)*.954) for x,y in outline]
    for n,(x,y) in enumerate(outline):
        X,Y=outline[n-1]
        U,V=inner[n-1]
        a,h=inner[n]
        outer=[pos(X,Y,.046),pos(x,y,.046)]
        edgein=[pos(U,V,.055),pos(a,h,.055)]
        back=[pos(U,V,-.052),pos(a,h,-.052)]
        m.face(outer+edgein[::-1],'101b23',normal=(0,0,1))
        m.face(edgein+back[::-1],'192029','interior',(-x,2.21-y,0))
        m.face(back+[pos(x*1.052,2.2+(y-2.2)*1.074,-.087),pos(X*1.052,2.2+(Y-2.2)*1.074,-.087)],'34404a','interior',(0,0,-1))
    # Use a laminated screen rather than painting an opaque patch over the hull.
    for d,c in ((.044,'233c5064'),(.034,'85acb92a')):
        prev=None
        for y,w in profile:
            row=[pos(w*(j/9),y,d) for j in range(-9,10)]
            if prev:
                for n in range(18):
                    m.face([prev[n],prev[n+1],row[n+1],row[n]],c,'glass',(0,0,1 if d>.04 else -1))
            prev=row
    skin([(2.823,.884),(3.052,.88),(3.105,.823)],DARK,.067)
    sign(('2  ' if drop else 'T1  ' if jx else '1  ')+u['dest'],2.953,1.585 if drop else 1.088,.172,.074,'ffb846')
    sign(u['number'],1.373,.366,.123,.048,'edece6',font='din',group='body')
    for s in (-1,1):
        if sz:
            ribbon(s,[(.394,1.034,.009),(.625,1.084,.114),(.871,1.16,.148),
                      (1.045,1.257,.152),(1.144,1.403,.07),(1.173,1.47,.012)],DARK,.015)
            roundlamp(.815*s,1.158,.109)
            roundlamp(1.023*s,1.27,.073)
            stroke([(s*x,.775+.208*x*x) for x in (0,.24,.47,.66,.842,1.02,1.18,1.26)],DARK,.018,.026)
        elif drop:
            ribbon(s,[(.507,.936,.014),(.749,1.067,.090),(.938,1.214,.126),
                      (1.066,1.368,.161),(1.17,1.562,.127),(1.262,1.839,.009)],GLAZE,.029)
            ribbon(s,[(.627,.983,.01),(.858,1.12,.036),(.999,1.262,.039),
                      (1.129,1.427,.034),(1.215,1.651,.008)],'fff5df',.046,'headlight')
            roundlamp(1.045*s,1.401,.086)
            stroke([(s*x,.778+.113*x*x) for x in (0,.2,.4,.665,.828,.991,1.11)],CINNABAR,.028,.031)
        elif ha:
            ribbon(s,[(0,.75,.043),(.34,.773,.059),(.69,.844,.067),(.916,.941,.078),(1.07,1.067,.084),
                      (1.17,1.28,.066),(1.22,1.411,.018)],'f1f0f6',.021)
            ribbon(s,[(.869,1.045,.015),(.989,1.202,.127),(1.098,1.43,.198),
                      (1.168,1.669,.135),(1.204,1.821,.01)],DARK,.029)
            roundlamp(1.012*s,1.221,.08)
            roundlamp(1.118*s,1.466,.078)
        else:
            ribbon(s,[(.29,.964,.012),(.655,1.023,.041),(.851,1.093,.083),
                      (1.041,1.185,.113),(1.142,1.262,.088),(1.266,1.414,.009)],GLAZE,.022)
            ribbon(s,[(.598,1.007,.012),(.855,1.092,.034),(1.008,1.166,.039),
                      (1.137,1.26,.034),(1.214,1.346,.007)],'f8f5f2',.035,'headlight')
            ribbon(s,[(.6,1.047,.015),(.855,1.125,.029),(1.014,1.192,.028),(1.184,1.302,.021)],'ff463b',.039,'taillight')
            stroke([(s*x,.713+.191*x*x) for x in (0,.3,.5,.674,.884,1.062,1.17,1.237,1.293)],'405260',.021,.022)

        def panel(shape,x,color):
            m.face([(x*s,y,b+z) for z,y in shape],color,normal=(s,0,0))
        stripe(m,s,b,b+.023,1.036,2.92,'495059',1.431)
        if jx:
            panel([(0,1.51),(.429,1.429),(.943,1.276),(1.226,1.191),
                   (.878,1.39),(.368,1.545),(0,1.592)],1.431,'36424c')
        else:
            panel([(0,1.076),(.696,1.132),(f,1.459),(f+.125,1.57),
                   (.677,1.374),(0,1.276)],1.431,edge)
        # Pivoting side pod, flush with the top of the quarter-light. Smoked
        # hood, folded support, aluminium ferrule, recessed lens & amber marker.
        z=b+lead(2.716)+.027
        anchor=(s*1.388,2.816,z+.018)
        hinge=(s*1.467,2.807,z-.043)
        m.rod(anchor,hinge,.032,'343840')
        m.rod(hinge,(s*1.467,2.703,z-.086),.024,'1b2732')
        for offset,r,tint in ((.035,.064,'232f39'),(-.041,.056,'94a7b4'),(-.057,.052,'212830'),
                              (-.079,.042,'47596b'),(-.092,.032,'19303e')):
            m.rod((s*1.464,2.703,z+offset),(s*1.464,2.703,z+offset-(.08 if offset>0 else .023)),r,tint,n=10)
        m.disc((s*1.454,2.713,z-.116),(0,0,-1),.008,'87cfeb',n=8)
        m.box(1.433*s,2.608,z,1.466*s,2.659,z+.134,'26262a')
        m.box(1.465*s,2.615,z+.007,1.476*s,2.648,z+.121,'f1aa3e')
        for off in (0,.152):
            m.disc((1.425*s,1.309,b+.112+off),(s,0,0),.014,'75838b',n=8)
    # Wiper motor, arm linkage, blade axis and replaceable rubber insert.
    stroke([(-.417,1.539),(-.462,1.72),(-.543,1.91),(-.644,2.063),(-.792,2.208)],DARK,.076,.015)
    stroke([(-.915,2.733),(-.861,2.509),(-.792,2.208),(-.743,1.953),(-.691,1.728)],'090f16',.083,.021)
    stroke([(-.359,1.528),(-.384,1.719),(-.474,1.921),(-.573,2.056),(-.792,2.208)],'394449',.08,.008)
    m.rod(pos(-.417,1.539,.044),pos(-.417,1.539,.091),.043,'11161e')
    m.disc(pos(-.417,1.539,.093),(0,.33,1),.024,'647783',n=10)
    m.rod(pos(-.792,2.208,.063),pos(-.792,2.208,.112),.029,'17202a')
    m.disc(pos(-.792,2.208,.113),(0,.32,1),.016,'a3b3bd',n=8)
    stroke([(-.909,2.734),(-.855,2.51),(-.786,2.209),(-.737,1.954),(-.685,1.729)],'73818b',.103,.005)
    for s in (-1,1):
        m.disc(pos(.111*s,1.556,.055),(0,.18,1),.015,'212832',n=8)
    # Sunshade roller, slim instrument visor and end collars behind the header.
    z=pos(.92,3.079,-.059)[2]
    m.rod((-.928,2.905,z),(.928,2.905,z),.032,'4d5863','interior')
    for sign in (-1,1):
        m.rod((sign*.886,2.905,z),(sign*.932,2.905,z),.048,'171e28','interior')
        m.box(sign*.896,2.89,z-.018,sign*.918,3.079,z+.027,'414a51','interior')
    m.box(-.879,2.824,z,.879,2.898,z+.013,'353943','interior')
    # Lower access hatch, two latches, near-black rubber anti-climber edge.
    skin([(.599,.291),(.637,.307),(.811,.317),(.859,.285)],'4a5157',.026)
    skin([(.617,.275),(.638,.29),(.805,.296),(.84,.272)],body,.034)
    for x in (-.235,.235):
        m.disc(pos(x,.786,.041),(0,-.15,1),.018,'4b535a',n=6)

def decorate(m,key,s,lo,hi,cab):
    span=hi-lo
    if span<.27:return
    mid=(lo+hi)/2
    def path(pts,col,x=1.427):
        z0,y0,t0=pts[0]
        for z,y,t in pts[1:]:
            m.face([(s*x,k,mid+s*span*(u-.5)) for u,k in
                    [(z0,y0-t0),(z,y-t),(z,y+t),(z0,y0+t0)]],col,normal=(s,0,0))
            z0,y0,t0=z,y,t
    if key=='ha':
        path([(i/14,1.176+.104*sin(2*pi*i/14),.091) for i in range(15)],VIOLET)
        path([(i/14,1.166-.104*sin(2*pi*i/14),.024) for i in range(15)],'37224b',1.429)
        path([(i/14,1.121-.104*sin(2*pi*i/14),.013) for i in range(15)],'b19dda',1.431)
    if key=='jx' and span>1.22:
        # A long, shallow wake wrapping into the nose-sides.
        for j,c in enumerate(('748894','b7c2c4')):
            path([(i/10,1.15+.056*sin(pi*i/5+j*.82),.012) for i in range(11)],c,1.428+j*.002)
    if key=='szu1':
        path([(i/12,1.179+.074*sin(pi*i/6),.065) for i in range(13)],'bdd946')
        path([(i/12,1.121+.074*sin(pi*i/6),.029) for i in range(13)],GREEN,1.431)
    if span>1.716:
        label={'szu1':'苏州高新有轨电车','szu2':'苏州高新有轨电车','ha':'淮安有轨电车','jx':'南湖号'}[key]
        bg={'szu1':'e5ebda','szu2':SILVER,'ha':'eeeff2','jx':MILK}[key]
        y=1.425 if key=='ha' else 1.394 if key=='szu1' else 1.307 if key=='szu2' else 1.413
        m.label(side(s,mid,y,.603 if key=='jx' else 1.089,.139 if key!='jx' else .198,1.435),
                label,'633598' if key=='ha' else '294155',bg,font='serif' if key=='jx' else 'bold')
