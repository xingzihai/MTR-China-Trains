"""Sculpted cabs for Chengdu DKZ67 and Guangzhou SFM08/L2.
The DKZ67 commemorates the special launch livery. Numbers are illustrative.
"""
from math import cos,sin,pi
from coaches import side,rounded
from xinan import fair,Glazing,overhead,side_light,quarter,symmetrical,optics,footwell

SIL='d9dcdb'
PINK='c83972'
BLUSH='f8b7cb'
DARK='14212b'
BLACK='101820'
GOLD='e7b459'
SKY='a8cbdc'
SEA='184479'
RED='ca303e'
WHITE='f1f3ed'
GLAZE='273e50'

MODELS={
 'cd3':dict(city='成都',line='3',model='DKZ67 盼达号',train='B',doors=4,head=20.14,mid=19.52,nose=2.85,
    bands=[(1.061,SIL),(1.102,PINK),(1.555,SIL),(1.758,PINK),(1.809,BLUSH),
           (2.822,SIL),(2.86,BLUSH),(3.09,SIL)],door='bands',
    accent='c83972',seat='d37e95',number='0301',dest='成都医学院',start='双流西站',
    via=['太平园','省体育馆','春熙路','动物园','熊猫大道','钟楼'],consist='HPMMPT',
    sources=['https://china-emu.cn/Trains/UrbanRails/Model/M-496-T.html',
             'https://news.cnr.cn/native/city/20160731/t20160731_522840129.shtml',
             'https://news.sina.com.cn/c/2016-07-31/doc-ifxunuyk4220798.shtml'],
    note='以开通时的“盼达号”为灵感，配蜀锦色飘带、熊猫图案和脚印。方向牌采用延伸后的站名。'),
 'gz5':dict(city='广州',line='5',model='SFM08 · L2',train='L',doors=3,head=17.6,mid=17.76,nose=2.91,
    bands=[(1.504,SKY),(1.586,SEA),(1.61,WHITE),(1.708,RED),(3.09,WHITE)],door='bands',
    accent='ca303e',seat='81a9bc',number='05x021',dest='黄埔新港',start='滘口',
    via=['坦尾','广州火车站','区庄','珠江新城','车陂南','文冲'],consist='HMMMMT',
    sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-170-T.html',
             'https://zh.wikipedia.org/wiki/廣州地鐵五號線列車',
             'https://umt1998.tongji.edu.cn/article/doi/10.16037/j.1007-869x.2020.06.042'],
    note='直线电机 L 型车，车腰有红蓝双色带。正线依靠第三轨供电，每侧三对客门。')
}

# Each station defines elevation, radius and longitudinal setback at the centre.
# Roof stations reproduce the adjoining saloon extrusion, lens and chin profiles
# change independently along the height of each cab.
ROOF=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),
      (3.582,.87),(3.608,.51),(3.616,0)]
CD=[(.465,1.17,.51),(.618,1.29,.373),(.802,1.393,.257),(.91,1.42,.222),
    (1.045,1.42,.186),(1.335,1.42,.149),(1.533,1.42,.155),(1.758,1.42,.205),
    (2.01,1.42,.231),(2.55,1.42,.307),(2.913,1.42,.387)]
GZ=[(.472,1.177,.692),(.65,1.298,.521),(.807,1.36,.444),(.91,1.42,.343),
    (1.179,1.42,.233),(1.421,1.42,.175),(1.578,1.42,.167),(1.82,1.42,.215),
    (2.16,1.42,.313),(2.74,1.42,.537),(2.966,1.42,.638)]
CD += [(y,w,d) for (y,w),d in zip(ROOF,[.427,.455,.519,.598,.702,.789,.858,.913])]
GZ += [(y,w,d) for (y,w),d in zip(ROOF,[.701,.746,.853,.99,1.116,1.219,1.289,1.32])]

def lerp(a,b,t):
    return a+(b-a)*t

def station(table,y):
    for a,b in zip(table,table[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return lerp(a[1],b[1],t),lerp(a[2],b[2],t)
    return table[-1][1:]

def desk(key):
    return (1.46,0.) if key=='cd3' else (1.38,-.53)


def shell(m,cd,root,end):
    tbl=fair(CD if cd else GZ)
    paint=SIL if cd else WHITE
    R=.341 if cd else .385
    # Rounded shoulders at the yawed front corners. x is in physical metres.
    def front(x,y,off=0):
        w,d=station(tbl,y)
        u=min(1,abs(x)/max(w,.00001))
        k=max(0,(u-.713)/.287)
        curve=(.156*u*u+R*k**3)*(w/1.42)
        return (x,y,end-d-curve+off)
    if cd:
        panes=[symmetrical([(1.749,.501),(1.768,.929),(1.821,1.066),(1.938,1.13),
                (2.028,1.137),(2.534,1.1),(2.79,1.004),(2.888,.909),(2.909,.781)])]
    else:
        # Separate hinged emergency door and narrow, split windscreens.
        # Stand on the right looking forward in the driver's direction.
        right=[(1.844,.462,1.057),(1.885,.412,1.146),(1.968,.412,1.152),
               (2.651,.412,1.062),(2.837,.412,1.009),(2.906,.461,.954),(2.923,.503,.885)]
        panes=[right,[(h,-b,-a) for h,a,b in right],symmetrical(
                [(1.872,.252),(1.943,.311),(2.779,.287),(2.837,.249)])]
    visor=Glazing(m,front,panes,depth=.038 if cd else .055,n=14 if cd else 5)
    def edge(s,y):
        return front(s*station(tbl,y)[0],y)
    def deck(a,b,lo,hi,colour,d=.014,g='body',n=2):
        # Left and right edges each given by their lower and upper X.
        for j in range(n):
            t=j/n
            t1=(j+1)/n
            pts=[(lerp(a[0],b[0],t),lo),(lerp(a[0],b[0],t1),lo),
                 (lerp(a[1],b[1],t1),hi),(lerp(a[1],b[1],t),hi)]
            if g=='body':visor.plate(pts,colour,d)
            else:m.face([front(x,y,d) for x,y in pts],colour,g,(0,0,1))
    def mask(rows,c,d,n=7,g='body'):
        for (y,x),(Y,X) in zip(rows,rows[1:]):
            cuts=[y]+[h for h,w,dep in tbl if y<h<Y]+[Y]
            for a,b in zip(cuts,cuts[1:]):
                u,v=[lerp(x,X,(h-y)/(Y-y)) for h in (a,b)]
                for s in (-1,1):
                    deck((0,0),(u*s,v*s),a,b,c,d,g,n)
    def badge(x,y,w,h,letters,fill,bg,d=.043,g='body',font='bold'):
        # Texture the curved panel in strips with shared UV edges.
        uv=m.atlas.lettering(letters,fill,bg,font)
        for j in range(6):
            def xy(a,b):
                return (x+(a/6-.5)*w,y+h*(.5-b))
            q=[(j,0),(j,1),(j+1,1),(j+1,0)]
            m.face([front(*xy(a,b),d) for a,b in q],None,g,(0,0,1),
                   [(lerp(uv[0][0],uv[3][0],a/6),uv[b][1]) for a,b in q])
    def cord(points,offset,r,c):
        for a,b in zip(points,points[1:]):
            w=(.5*(a[0]+b[0]),.5*(a[1]+b[1]))
            for u,v in [(a,w),(w,b)]:
                m.rod(front(*u,offset+.023),front(*v,offset+.023),r,c,n=6)
            if r>.015:
                m.rod(front(*w,offset+.02),front(*w,offset+.05),.021,'364454',n=7)
                m.disc(front(*w,offset+.052),(0,0,1),.01,'a7b2bd',n=7)
    def module(x,y,r,tail=False):
        optics(m,front,x,y,r,.066,tail)
    for s in (-1,1):
        bot=edge(s,1.935)[2]-root-.132
        top=edge(s,2.825)[2]-root-.106
        light=[(1.922,1.154,bot-.08),(1.984,1.092,bot),(2.75,1.092,top),
               (2.795,1.116,top-.05)]
        sidewalls=side_light(m,s,root,[quarter(.525,2.332,.536,.813,.071),light])
        for (y,w,_),(Y,W,_) in zip(tbl,tbl[1:]):
            row=[0,.123,.241,.373,.5,.625,.713,.773,.813,.848,.877,.91,.94,.963,.984,1]
            col=paint
            if Y<=.91: col='65727c' if cd else '485f76'
            elif y>=3.54: col='b4bfc4'
            elif y>=3.322 and not cd: col=SKY
            elif y<1.533 and not cd: col=SKY
            fcol=col if cd else (SEA if 1.421<=y<1.82 else col)
            for a,b in zip(row,row[1:]):
                pts=[(s*a*w,y),(s*b*w,y),(s*b*W,Y),(s*a*W,Y)]
                if Y<=3.09 and y>=.91:
                    liner='334653' if y>1.75 else '647684'
                    if a>=.877:liner=None
                    visor.plate(pts,fcol,liner=liner)
                else:m.face([front(x,h) for x,h in pts],fcol,normal=(s*.25,0,1))
            sidecolour=col
            if Y<=.91: sidecolour='5e6f79'
            if Y<=3.09 and y>=.91:
                q=edge(s,y)[2]-root
                Q=edge(s,Y)[2]-root
                liner='425460' if y>1.75 else '8493a0'
                sidewalls.plate([(0,y),(q,y),(Q,Y),(0,Y)],sidecolour,liner=liner)
                m.face([front(s*.877*w,y,-.049),(s*1.356,y,root+q),
                        (s*1.356,Y,root+Q),front(s*.877*W,Y,-.049)],
                       '334653','interior',(-s,0,-1))
            else:
                m.face([(s*w,y,root),edge(s,y),edge(s,Y),(s*W,Y,root)],sidecolour,
                       normal=(s,1 if y>=3.09 else 0,0))
        # A narrow sill, dark grooves and painted side waist bands.
        for y,Y,c in ([(1.058,1.102,PINK),(1.554,1.759,PINK),(1.759,1.81,BLUSH),
                       (2.822,2.86,BLUSH)] if cd else
                      [(1.503,1.586,SEA),(1.586,1.61,WHITE),(1.61,1.708,RED)]):
            q=1.423*s
            sidewalls.plate([(0,y),(edge(s,y)[2]-root,y),(edge(s,Y)[2]-root,Y),(0,Y)],c,.003)
        m.box(1.389*s,.853,root+.027,1.418*s,.907,end-1.185,'414e57')
        z=root+.525
        # Cab side door with rubber seals, inset quarter-light, handle, latch
        # and a separate triangular driver's window following the windscreen.
        def sidepanel(points,c,x):
            sidewalls.plate([(zz-root,y) for zz,y in points],c,x-1.42)
        for w,h,c,x in [(.851,2.038,'61707a',1.426),(.817,2.014,paint,1.429)]:
            sidepanel(rounded(z,2.021,w,h,.075),c,x)
        for y,Y,c in ([(1.058,1.102,PINK),(1.554,1.759,PINK),(1.759,1.81,BLUSH),
                       (2.822,2.86,BLUSH)] if cd else
                      [(1.026,1.503,SKY),(1.503,1.586,SEA),(1.586,1.61,WHITE),(1.61,1.708,RED)]):
            sidewalls.plate([(.12,y),(.93,y),(.93,Y),(.12,Y)],c,.012)
        for w,h,c,x in [(.654,.945,DARK,1.434),(.588,.88,GLAZE,1.438)]:
            sidepanel(rounded(z,2.332,w,h,.087),c,x)
        m.box(s*1.438,2.52,z-.293,s*1.45,2.552,z+.294,'798a97')
        m.box(s*1.439,1.715,z-.368,s*1.451,1.821,z-.246,'52636b')
        m.box(s*1.45,1.743,z-.354,s*1.478,1.772,z-.21,'b3bfc4')
        m.box(s*1.203,.905,z-.462,s*1.468,.958,z+.463,'859097')
        for e in (-1,1):
            m.rod((s*1.434,1.143,z+.419*e),(s*1.434,1.429,z+.419*e),.019,'94a1ad',n=5)
        for off,c,x in [(0,DARK,1.427),(.038,GLAZE,1.431)]:
            a=z+.505+off
            b=edge(s,2.89)[2]-.033-off
            B=edge(s,1.873)[2]-.066-off
            sidepanel([(a,1.854+off),(B-.078,1.854+off),(B,1.948+off),
                       (b,2.805-off),(b-.062,2.858-off),(a+.06,2.858-off),
                       (a,2.797-off)],c,x)
        m.face(side(s,z,1.288,.509,.116,1.437),paint if cd else SKY)
        if cd:
            m.label(side(s,z,1.285,.58,.128,1.443),'盼 达 号',PINK,SIL,font='bold')
        else:
            m.label(side(s,z,1.278,.58,.115,1.443),'05x021',SEA,SKY,font='din')
        m.box(s*1.409,1.07,root+.033,s*1.472,1.926,root+.061,'a7acb0@metal')
        m.box(s*1.348,1.13,root+.963,s*1.361,3.037,root+.998,'23303c','interior')
        m.box(s*1.329,1.866,root+.162,s*1.361,1.901,root+.891,'202c32','interior')
        m.box(s*1.291,1.744,root+.161,s*1.35,1.775,root+.357,'a7acb0@metal','interior')
        m.box(s*1.348,2.869,root+.164,s*1.365,2.901,root+.872,'8998a0','interior')
        # Tinted height strip on the emergency exit; inside latch and hinge rail.
        if not cd:
            for y in (1.166,1.684,2.299,2.729):
                m.rod(front(s*.39,y,-.067),front(s*.39,y+.088,-.067),.013,'a7acb0@metal','interior',6)
            m.rod(front(s*.373,1.021,-.055),front(s*.373,2.965,-.055),.013,'27323a','interior',7)
        z=root+desk('cd3' if cd else 'gz5')[0]+.17
        for j in range(6):
            p,q=s*j*.21,s*(j+1)*.21
            m.face([(p,3.149,z),(q,3.149,z),front(q,3.09,-.049),front(p,3.09,-.049)],
                   '51616a','interior',(0,-1,0))
            m.face([(p,1.622,z),(q,1.622,z),front(q,1.656,-.048),front(p,1.656,-.048)],
                   '282828@leather','interior',(0,1,0))
    footwell(m,root,root+desk('cd3' if cd else 'gz5')[0]+.17,1.26,1.622)
    overhead(m,root,desk('cd3' if cd else 'gz5')[0]+.17,PINK if cd else SEA)
    if cd:
        # Paired sweeping eyebrows echo the bronze masks and brocade ribbon.
        mask([(1.518,.415),(1.553,.914),(1.632,1.177),(1.814,1.285),
              (2.52,1.225),(2.925,1.144),(3.079,1.085),(3.247,.916),
              (3.329,.669),(3.358,.328),(3.36,.002)],BLACK,.013,10)
        mask([(1.729,.451),(1.748,.951),(1.817,1.102),(1.983,1.156),
              (2.567,1.114),(2.807,1.017),(2.911,.919),(2.932,.802)],
             '294052',.023,9)
        mask([(2.741,.992),(2.831,.936),(2.891,.833)],'385469',.029)
        mask([(1.079,.05),(1.138,.552),(1.203,.71),(1.369,.726),
              (1.542,.593),(1.623,.33),(1.625,.004)],PINK,.015)
        for s in (-1,1):
            # Winged housings turn up around the sides of the driver's visor.
            lines=[(.34,1.093,1.159),(.617,1.185,1.361),(.848,1.256,1.489),
                   (1.031,1.321,1.529),(1.172,1.419,1.643),(1.267,1.492,1.718),
                   (1.337,1.529,1.743),(1.388,1.553,1.753),(1.42,1.554,1.758)]
            for (x,y,h),(X,Y,H) in zip(lines,lines[1:]):
                a=[(x*s,y),(X*s,Y),(X*s,H),(x*s,h)]
                m.face([front(*p,.025) for p in a],PINK,normal=(s,0,1))
                m.face([front(x*s,y,.029),front(X*s,Y,.029),
                        front(X*s,Y+.024,.029),front(x*s,y+.024,.029)],GOLD,normal=(s,0,1))
            for o,a,b,c in [(.027,1.275,1.588,'8c939e'),(.033,1.291,1.572,DARK)]:
                for i in range(5):
                    x=.637+i*.112
                    X=x+.112
                    k=i*.041
                    j=.092 if i==0 else .005
                    f=.074 if i==4 else .005
                    m.face([front(x*s,a+k+j,o),front(X*s,a+k+.041+f,o),
                            front(X*s,b+k+.041-f,o),front(x*s,b+k-j,o)],c,normal=(s,0,1))
            module(.785*s,1.468,.093)
            module(.991*s,1.549,.085)
            module(1.124*s,1.588,.053,True)
            cord([(.192*s,1.716),(.643*s,1.949),(.849*s,1.991)],.064,.014,BLACK)
            cord([(.352*s,1.932),(.753*s,1.964),(.999*s,1.985)],.069,.019,'111d27')
            m.rod(front(.216*s,1.734,.058),front(.216*s,1.734,.084),.039,BLACK,n=8)
            for k in range(4):
                m.box(s*.65,.583+k*.045,end-.45,s*.94,.608+k*.045,end-.324,'344451')
        badge(.146,3.092,1.056,.201,'成都医学院','ffd886',BLACK,.038,'light')
        badge(-.6,3.084,.19,.203,'3','ffffff',PINK,.036,'light','din')
        badge(.006,1.004,.404,.119,'0301',DARK,SIL,.032,'body','din')
        panda(m,lambda x,y,z:front(x,1.376+y,.037+z),.177,(0,0,1))
    else:
        # Sloped deep-blue brow over a pale blue lower skirt. Narrow emergency
        # exit occupies the middle of the wrap-around windscreen.
        mask([(1.386,.477),(1.397,1.012),(1.523,1.267),(1.817,1.283),
              (2.752,1.168),(3.05,1.075),(3.178,.947),(3.226,.703)],
             BLACK,.014,10)
        mask([(1.76,.874),(1.79,1.119),(1.862,1.183),(2.643,1.083),
              (2.853,1.026),(2.95,.936)],GLAZE,.026,9)
        mask([(2.809,.982),(2.908,.932),(2.931,.851)],'3b5261',.032)
        mask([(1.171,.77),(1.325,1.079),(1.471,1.241),(1.762,1.246),
              (1.814,1.12),(1.827,.845)],SEA,.036,9)
        mask([(.955,.402),(1.089,.428),(2.861,.401),(2.94,.358)],'111e29',.041,4)
        mask([(.982,.358),(1.477,.381),(1.798,.372)],SEA,.048,4)
        mask([(1.835,.285),(1.911,.337),(2.81,.309),(2.867,.263)],'24394a',.049,4)
        for s in (-1,1):
            for i in range(2):
                module((.812+i*.234)*s,1.572,.098)
            module(.59*s,1.579,.057,True)
            m.rod(front(.501*s,1.806,.084),front(.501*s,1.806,.121),.031,'45515e',n=8)
            m.disc(front(.501*s,1.806,.124),(0,0,1),.015,'a6b0b7',n=8)
            cord([(.501*s,1.806),(.789*s,2.222),(.875*s,2.405)],.072,.013,BLACK)
            cord([(.604*s,2.018),(.808*s,2.343),(.975*s,2.599)],.076,.018,BLACK)
            for y,Y in ((1.026,1.421),(1.421,1.578),(1.578,1.82),(1.82,2.16),(2.16,2.74),(2.74,2.881)):
                deck((s*.39,s*.39),(s*.404,s*.404),y,Y,'0a151d',.057,n=1)
            for y in (1.112,1.676,2.315,2.729):
                m.rod(front(s*.398,y,.059),front(s*.398,y+.086,.059),.017,'808c93',n=6)
            for j in range(5):
                a=1.233+j*.036
                b=a+.036
                for y,Y,c in [(1.496,1.586,SEA),(1.614,1.709,RED)]:
                    m.face([front(s*a,y,.021),front(s*b,y,.021),front(s*b,Y,.021),
                            front(s*a,Y,.021)],c,normal=(s,0,1))
            for j in range(3):
                m.face([front(s*x,1.023+.053*j+dy,.015) for x,dy in
                        [(.713,0),(1.049,.044),(1.04,.064),(.705,.022)]],
                       '495e74',normal=(s,0,1))
            # Twin curved red strokes of the horn motif.
            for k in range(6):
                t=k*pi/12
                T=t+pi/12
                def horn(t,r):
                    return front(s*(.204-r*cos(t)),1.463+r*sin(t),.063)
                m.face([horn(t,.192),horn(T,.192),horn(T,.134),horn(t,.134)],RED,normal=(0,0,1))
            m.face([front(s*x,y,.063) for x,y in [(.012,1.463),(.012,1.269),(.07,1.269),(.07,1.463)]],RED,normal=(0,0,1))
        badge(.116,3.08,.798,.164,'黄埔新港','ffab46',BLACK,.046,'light')
        badge(-.452,3.08,.149,.164,'5','fcfbf3',RED,.046,'light','din')
        badge(.002,1.101,.573,.111,'05x021',WHITE,SEA,.058,'body','din')
    # Recessed side-camera tubes at the driver's end.
    for s in (-1,1):
        m.box(s*1.407,2.911,root+.196,s*1.463,3.018,root+.436,'4f646f')
        m.rod((s*1.438,2.963,root+.17),(s*1.438,2.963,root+.224),.036,'303c44',n=8)
        m.disc((s*1.438,2.963,root+.166),(0,0,-1),.023,'65838e',n=10)
        m.disc((s*1.438,2.963,root+.164),(0,0,-1),.013,'101821',n=10)
    # Draw gear, electrical contacts, hoses and track guards.
    m.box(-.418,.44,end-.84,.418,.924,end-.21,'202d38')
    m.box(-.128,.578,end-1.03,.128,.787,end-.073,'525d62')
    m.box(-.241,.547,end-.172,.241,.799,end-.047,'3b464e')
    m.box(-.205,.576,end-.052,.205,.756,end-.033,'6f7c81')
    for s in [-1,1]:
        m.rod((s*.111,.648,end-.044),(s*.111,.648,end-.012),.063,DARK,n=8)
        for j in range(3):
            m.disc((s*(.039+j*.065),.765,end-.043),(0,0,1),.012,'997d46',n=6)
        m.rod((s*.504,.677,end-.717),(s*.382,.401,end-.241),.031,DARK,n=6)
        m.rod((s*.382,.401,end-.241),(s*.31,.544,end-.122),.03,DARK,n=6)
        m.box(s*.773,.243,end-.879,s*1.018,.524,end-.693,'404950')
        m.box(s*.681,.241,end-.747,s*1.102,.287,end-.63,'58616a')

def panda(m,point,r,normal):
    def disk(x,y,w,h,col,depth,n=9,tilt=0):
        m.face([point((x+w*cos(t))*r,(y+h*sin(t)+tilt*cos(t))*r,depth)
                for t in [i*2*pi/n for i in range(n)]],col,normal=normal)
    for s in (-1,1):
        disk(s*.763,.582,.358,.354,BLACK,0)
    disk(0,0,.987,.807,BLACK,.003,16)
    disk(0,0,.946,.766,WHITE,.005,16)
    for s in (-1,1):
        disk(s*.451,.023,.244,.295,BLACK,.008,10,-s*.113)
        disk(s*.405,.116,.062,.062,WHITE,.011,6)
    disk(0,-.207,.122,.078,BLACK,.009,7)

def decorate(m,key,s,lo,hi,cab):
    if hi-lo<1.1: return
    center=(lo+hi)/2
    if key=='gz5':
        m.label(side(s,center,1.274,.786,.148,1.427),'广州地铁',SEA,SKY)
        return
    # Pink ear silhouettes sit above each saloon window and clear the fleet tag.
    r=min((hi-lo-.48)/2,1.2275)
    for d in (-1,1):
        for radius,c,x in ((.228,PINK,1.423),(.17,BLUSH,1.426)):
            points=[(s*x,2.799+radius*sin(j*pi/10),center+d*(r-.206)+radius*cos(j*pi/10))
                    for j in range(11)]
            m.face(points,c,normal=(s,0,0))
        m.face(side(s,center+d*(r+.035),2.339,.068,.926,1.424),BLUSH)
    m.face(side(s,center,1.848,r*2+.139,.06,1.426),BLUSH)
    # A panda crest and a trail of prints set into the magenta ribbons.
    panda(m,lambda x,y,d:(s*(1.425+d),1.345+y,center-x*s),.247,(s,0,0))
    for sign in [-1,1]:
        for i in (1,2):
            z=center+sign*(hi-lo)*(.037+.139*i)
            if abs(z-center)<.393:continue
            y=1.341+.079*(-1)**i
            m.disc((1.426*s,y,z),(s,0,0),.072,PINK,n=8)
            for j in (-1,0,1):
                m.disc((1.426*s,y+.103-.027*abs(j),z+.078*j),(s,0,0),.037,PINK,n=6)

def front(m,key,root,end):
    shell(m,key=='cd3',root,end)
