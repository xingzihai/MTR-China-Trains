"""Two Beijing 5-module low-floor cars and a TEDA demonstrator.
Dimensions of individual modules interpolate the published total length.
"""
from math import sin, cos, pi
from bisect import bisect_right
from coaches import side

RED='d31d2d'
BONE='f4f4ef'
INK='111b24'
BLUE='0791d1'
GREEN='76ba33'
GOLD='b7c66a'
CHROME='cdd5d4'
PEARL='d4dd9d'

MODELS={
    'bjx':dict(city='北京',line='西郊线',model='大连 Sirio',number='XJ007',kind='tram',
        accent='c82434',head=7.95,mid=6.12,nose=2.56,consist='HMPMT',
        lengths=[7.95,6.12,4.21,6.12,7.95],doors=1,headDoors=1,doorsList=[1,1,0,1,1],
        doorwidth=1.24,seat='long',seatcolor='dd6152',pole='adbac2',noNumber=True,
        bands=[(1.078,RED),(1.56,BONE),(2.915,'24323c'),(3.09,BONE)],door='bands',
        start='巴沟',via=['颐和园西门','茶棚','万安','植物园'],dest='香山',
        sources=['https://jtw.beijing.gov.cn/xxgk/xwfbh/201912/t20191209_1007565.html',
                 'https://www.crrcgc.cc/dl/2019-10/10/article_A0764BC885F2485F9810B9BA4B91165E.html',
                 'https://finance.people.com.cn/n1/2017/0628/c1004-29367147.html',
                 'https://china-emu.cn/UrbanRails/Line/110061/'],
        note='五模块低地板车。红色前罩收成一道裙线，端车侧上方点缀香山红叶。'),
    'bjy':dict(city='北京',line='亦庄T1线',model='BQK02',number='YZ105',kind='tram',
        accent='66ae34',head=8.12,mid=6.46,nose=2.48,consist='HMPMT',
        lengths=[8.12,6.46,4.34,6.46,8.12],doors=1,headDoors=1,doorsList=[1,1,0,1,1],
        seat='row',seatcolor='66a5ce',pole='b1bdc3',doorwidth=1.25,
        bands=[(1.217,GREEN),(1.254,'b8db77'),(1.554,BONE),(2.925,'17242f'),(3.09,BLUE)],door='bands',
        start='屈庄',via=['瑞合庄','泰河路','亦庄同仁','荣昌东街','经海一路'],dest='定海园',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-107-T.html',
                 'https://www.china-emu.cn/UrbanRails/Line/110062/',
                 'https://www.thepaper.cn/newsDetail_forward_10605223',
                 'https://www.sohu.com/a/441738245_391288'],
        note='亦庄新城的蓝白绿三色电车，造型取意“小亦”，驾驶室侧窗向前延伸。'),
    'teda':dict(city='天津',line='开发区导轨电车1号线',model='Translohr STE3',number='03',kind='tram',
        accent='839c34',head=8.84,mid=7.32,nose=2.98,consist='HPT',
        doors=2,headDoors=1,doorwidth=1.22,seat='row',seatcolor='6a93ac',pole='efc857',
        bands=[(1.082,'8ea644'),(1.565,PEARL),(2.956,'293636'),(3.09,GOLD)],door=INK,
        start='学院区北',via=['第十一大街','第九大街','第五大街','第三大街','第一大街'],dest='泰达',
        sources=['https://news.enorth.com.cn/system/2006/12/07/001483233.shtml',
                 'https://zsb.tust.edu.cn/docs/2020-09/cb1d24758b68498bbdcf6356ecd7ef92.pdf#page=33',
                 'https://k.sina.cn/article_1002429827_3bbfdd83019017uwm.html'],
        note='历史车型，原线已停运。三节浅金绿色胶轮导轨电车，游戏中按双轨有轨电车适配。')
}

# Each station defines y, setback at the centre and depth of the turn towards
# the flank. The articulated railcars differ most in the crown and lower lip.
PROFILES={
'bjx':[(.496,.282,.999),(.561,.214,1.045),(.773,.18,1.046),(.828,.171,1.035),
       (.91,.164,1.015),(1.078,.149,1.007),(1.25,.14,.98),(1.493,.145,.939),
       (1.56,.158,.928),(1.775,.214,.879),(2.05,.308,.855),(2.48,.486,.837),
       (2.795,.633,.823),(2.915,.709,.812),(3.09,.825,.801),
       (3.175,.893,.777),(3.322,1.037,.757),(3.454,1.197,.678),(3.54,1.354,.61),
       (3.582,1.477,.554),(3.608,1.61,.47),(3.616,1.783,.376)],
'bjy':[(.496,.19,.624),(.56,.162,.62),(.745,.149,.604),(.786,.158,.598),
       (.91,.169,.595),(1.08,.177,.589),(1.217,.194,.598),(1.254,.201,.601),
       (1.395,.231,.61),(1.554,.288,.637),(1.75,.365,.658),(2.15,.514,.674),
       (2.48,.625,.702),(2.78,.719,.734),(2.925,.765,.74),(3.09,.788,.764),
       (3.175,.818,.762),(3.322,.89,.721),(3.454,1.01,.681),(3.54,1.145,.636),
       (3.582,1.263,.603),(3.608,1.378,.541),(3.616,1.554,.479)],
'teda':[(.496,.345,1.127),(.542,.274,1.121),(.689,.161,1.13),(.751,.139,1.153),
        (.91,.164,1.141),(1.082,.217,1.121),(1.318,.287,1.107),(1.565,.364,1.096),
        (1.826,.444,1.094),(2.155,.553,1.089),(2.515,.706,1.083),(2.792,.886,1.061),
        (2.956,1.037,1.043),(3.09,1.139,1.028),(3.175,1.215,.985),
        (3.322,1.369,.922),(3.454,1.557,.819),(3.54,1.723,.741),(3.582,1.872,.674),
        (3.608,2.031,.562),(3.616,2.156,.487)]
}
CORNERS={
'bjx':[(0,0),(.25,.009),(.46,.04),(.60,.085),(.729,.15),(.813,.224),(.887,.329),
       (.939,.464),(.971,.608),(.993,.793),(1,1)],
'bjy':[(0,0),(.23,.013),(.478,.052),(.65,.11),(.784,.183),(.861,.258),(.928,.368),
       (.962,.483),(.982,.621),(.995,.813),(1,1)],
'teda':[(0,0),(.194,.036),(.396,.104),(.533,.181),(.643,.262),(.756,.366),(.858,.498),
        (.928,.627),(.97,.756),(.993,.883),(1,1)]
}
SHOULDER={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}
LIVERY={'bjx':RED,'bjy':GREEN,'teda':PEARL}

def desk(key):
    return {'bjx':1.18,'bjy':1.06,'teda':1.26}[key],0.

def fair(points,section=False):
    """Monotone Hermite midpoints keep moulded corners tangent to the flanks."""
    def slope(p,q):
        return 2*p*q/(p+q) if p*q>0 else 0
    out=[]
    for j,(a,b) in enumerate(zip(points,points[1:])):
        out.append(a)
        mid=[]
        for i,(x,y) in enumerate(zip(a,b)):
            t=slope(x-points[j-1][i],y-x) if j else (0 if i==1 and not section else y-x)
            u=slope(y-x,points[j+2][i]-y) if j+2<len(points) else (0 if i==0 else y-x)
            mid.append((x+y)/2+(t-u)/8)
        out.append(tuple(mid))
    return out+[points[-1]]

def skin(m,key,b,tip):
    """Loft section rings, with literal end-joint width up to the roof."""
    p=fair([(y,d,r,SHOULDER.get(y,min(1.42,1.32+(y-.49)*.37)))
            for y,d,r in PROFILES[key]],True)
    for h in (1.72,2.79):
        j=bisect_right(p,(h,100))
        a,c=p[j-1:j+1]
        f=(h-a[0])/(c[0]-a[0])
        p.insert(j,(h,)+tuple(x+(y-x)*f for x,y in zip(a[1:],c[1:])))
    corners=fair(CORNERS[key])
    rings=[]
    for y,d,r,w in p:
        rings.append([(w*x,y,tip-d-r*z) for x,z in corners]+[(w,y,b)])
    for s in [-1,1]:
        for j,(a,c) in enumerate(zip(rings,rings[1:])):
            y=(p[j][0]+p[j+1][0])*.5
            for i in range(len(a)-1):
                if y<.56: col='333a3d'
                elif y<.80: col=LIVERY[key] if key=='teda' else '424952'
                elif y>3.09:col={'bjx':BONE,'bjy':BLUE,'teda':GOLD}[key]
                elif y>=1.565 and y<2.915: col=INK
                else:col=LIVERY[key]
                if key=='bjx' and y>=2.915:col=BONE
                if key=='bjy' and y>=2.925:col=BLUE
                if key=='teda' and y>=2.956:col=GOLD
                if y>3.322 and i<=11: col=INK if key!='bjx' else BONE
                # Near the apron, preserve a sharp shut line across the offset brow.
                if key=='bjx' and .773<y<.828: col='691822'
                if key=='bjy' and .745<y<.786: col='326846'
                if key=='teda' and .689<y<.751: col='354338'
                if i==len(a)-2 and 1.72<y<2.79:
                    # Keep both side windows open from the driver's eye. Each
                    # leading post follows the changing nose depth at this ring.
                    _,h,z=a[i]
                    _,H,Z=c[i]
                    def flank(x,l,r,L,R,color,g='body',outer=1):
                        m.face([(s*x,h,l),(s*x,h,r),(s*x,H,R),(s*x,H,L)],
                               color,g,(s*outer,0,0))
                    flank(1.42,b,b+.09,b,b+.09,INK)
                    flank(1.42,z-.105,z,Z-.105,Z,INK)
                    flank(1.414,z-.126,z-.096,Z-.126,Z-.096,'404e57')
                    for x,color,n in ((1.419,'28445760',1),(1.411,'7597a827',-1)):
                        flank(x,b+.09,z-.105,b+.09,Z-.105,color,'glass',n)
                    flank(1.405,z-.126,z,Z-.126,Z,'333e49','interior',-1)
                    continue
                m.face([(s*x,h,z) for x,h,z in (a[i],a[i+1],c[i+1],c[i])],col,normal=(s,0,1))
        base=[(s*x,h,z) for x,h,z in rings[0]]
        m.face(base+[(0,base[0][1],b)],'373f45',normal=(0,-1,0))
    # Evaluate the actual facet of the shell before placing masks or bezels.
    def on(x,y,lift=.01):
        k=max(0,min(len(p)-2,bisect_right(p,(y,100))-1))
        h=(y-p[k][0])/(p[k+1][0]-p[k][0])
        def mix(i,j):
            v,u=rings[k][i],rings[k+1][j]
            return v[0]*(1-h)+u[0]*h,v[2]*(1-h)+u[2]*h
        ax=abs(x)
        i=next(i for i in range(len(corners)-1) if mix(i+1,i+1)[0]>=ax-1e-8)
        ax0,z0=mix(i,i)
        ax1,z1=mix(i+1,i+1)
        xd,zd=mix(i,i+1)
        if xd>ax and xd>ax0:ax1,z1=xd,zd
        elif ax1>xd:ax0,z0=xd,zd
        return (x,y,z0+(z1-z0)*(ax-ax0)/(ax1-ax0)+lift)
    return on

def front(m,key,b,tip):
    from aperture import cut
    xj=key=='bjx'
    ted=key=='teda'
    body=LIVERY[key]
    u=MODELS[key]
    def face(poly,c,d,g='body'):
        m.face([on(x,y,d) for x,y in poly],c,g,(0,0,1))
    def sign(x,y,w,h,txt,fg,bg,d=.073,g='body',f='din'):
        m.label([on(x+w*i/2,y+h*j/2,d) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],txt,fg,bg,g,f)
    def band(cuts,col,d,g='body'):
        # Tuples are (height, inner edge, outer edge). Closed rows meet on centreline.
        n=max(2,round(max(r-l for y,l,r in cuts)/.089))
        for signum in [-1,1]:
            for (y,l,r),(Y,L,R) in zip(cuts,cuts[1:]):
                def row(a,x,z,i):return signum*(x+(z-x)*i/n),a
                for j in range(n):
                    face([row(y,l,r,j),row(y,l,r,j+1),row(Y,L,R,j+1),row(Y,L,R,j)],col,d,g)
    def oval(x,y,rx,ry,c,d,g='body'):
        for i in range(24):
            def p(j):return x+rx*cos(j*pi/12),y+ry*sin(j*pi/12)
            face([(x,y),p(i),p(i+1)],c,d,g)
    def lens(x,y,r,tail=False):
        for f,c,d in [(1.10,CHROME,.066),(.94,'18212b',.07),(.78,'687a82',.074)]:
            oval(x,y,r*f,r*f,c,d)
        oval(x,y,.68*r,.68*r,'ec2f3f' if tail else 'fff9db',.084,'taillight' if tail else 'headlight')
    if xj:
        mask=[(1.374,0,.28),(1.416,0,.715),(1.505,0,.977),(1.613,0,1.106),
              (1.79,0,1.151),(2.18,0,1.17),(2.64,0,1.15),(2.915,0,1.114),
              (3.09,0,1.071),(3.175,0,1.021),(3.276,0,.856),(3.306,0,.617)]
        corners=[(1.609,.563),(1.663,.836),(1.767,.973),(2.06,1.044),
                 (2.48,1.069),(2.741,1.039),(2.89,.987),(2.918,.864)]
        visor=3.102
        wiper=.69
    elif ted:
        mask=[(.928,0,.139),(1.014,0,.31),(1.18,0,.52),(1.313,0,.721),
              (1.565,0,.902),(1.82,0,1.02),(2.15,0,1.096),(2.51,0,1.129),
              (2.79,0,1.115),(2.96,0,1.081),(3.09,0,1.063),(3.175,0,.968),
              (3.322,0,.777),(3.409,0,.543)]
        corners=[(1.363,.218),(1.45,.438),(1.565,.647),(1.83,.841),(2.155,.956),
                 (2.515,1.019),(2.792,1.024),(2.91,.947),(2.976,.839)]
        visor=3.148
        wiper=.482
    else:
        mask=[(1.214,0,.446),(1.258,0,.72),(1.336,0,.92),(1.475,0,1.042),
              (1.627,0,1.15),(2.15,0,1.239),(2.48,0,1.264),(2.78,0,1.24),
              (2.925,0,1.19),(3.09,0,1.157),(3.175,0,1.101),(3.322,0,.945),(3.398,0,.744)]
        corners=[(1.524,.551),(1.591,.768),(1.705,.938),(2.15,1.066),(2.48,1.108),
                 (2.78,1.104),(2.93,1.043),(2.98,.932)]
        visor=3.16
        wiper=-.774
    opening=[(r-.028,y) for y,r in corners]+[(-r+.028,y) for y,r in reversed(corners)]
    with cut(m,b,opening):
        on=skin(m,key,b,tip)
        band(mask,INK,.015)
        band([(y,r-.044,r) for y,l,r in mask[2:-1]],'090f15',.024)
    # Curved laminated pane, black frit, edge reveal and padded inner frame.
    # Subdivide at identical fractions along each row so adjacent rows weld.
    rows=[]
    for (y,r),(Y,R) in zip(corners,corners[1:]):
        rows.extend([(y,r),((y+Y)/2,(r+R)/2)])
    rows.append(corners[-1])
    band([(y,r-.032,r+.014) for y,r in rows],'0b1218',.038)
    for s in (-1,1):
        for (y,r),(Y,R) in zip(rows,rows[1:]):
            a,c=s*(r-.028),s*(R-.028)
            m.face([on(a,y,.038),on(c,Y,.038),on(c,Y,-.052),on(a,y,-.052)],
                   '34414c','interior',(-s,0,0))
            m.face([on(a,y,-.052),on(c,Y,-.052),on(c+s*.08,Y,-.052),on(a+s*.08,y,-.052)],
                   '53606a','interior',(0,0,-1))
            tint='22444465' if ted else '22394b64'
            if y>=corners[-3][0]:tint='1c385489'
            for i in range(12):
                poly=[(a*i/12,y),(a*(i+1)/12,y),(c*(i+1)/12,Y),(c*i/12,Y)]
                face(poly,tint,.031,'glass')
                m.face([on(x,h,.022) for x,h in poly],'7597a827','glass',(0,0,-1))
        for (h,r),k in ((rows[0],1),(rows[-1],-1)):
            for i in range(12):
                a=s*(r-.028)*i/12
                c=s*(r-.028)*(i+1)/12
                m.face([on(a,h,.038),on(c,h,.038),on(c,h,-.052),on(a,h,-.052)],
                       '34414c','interior',(0,k,0))
        # Wrap the inner shell around the rake of the cab. Taper the A-post
        # lining near the side window so the rounded exterior stays unbroken.
        def lining(y,r):
            result=[]
            for f in (0,.36,.67,.872,.965,1.):
                x,h,z=on(s*(r+.052+(1.42-r-.052)*f),y,-.052)
                result.append((x-s*.019*f,h,z))
            return result
        for (y,r),(Y,R) in zip(rows,rows[1:]):
            v,w=lining(y,r),lining(Y,R)
            for j in range(len(v)-1):
                m.face([v[j],v[j+1],w[j+1],w[j]],'404c57','interior',(-s,0,-1))
        # Overhead equipment cover and windscreen sill meet the raised edge.
        for (h,r),top in ((rows[0],False),(rows[-1],True)):
            edge=[on(s*(r-.028)*i/12,h,-.052) for i in range(13)]+lining(h,r)
            def return_edge(x,y,z):
                if top:
                    return (x*.979,3.121,max(b+.17,z-.275))
                return (x*.88,1.008,min(z-.026,b+desk(key)[0]+.32))
            for v,w in zip(edge,edge[1:]):
                a,c=return_edge(*v),return_edge(*w)
                m.face([v,w,c,a],'818e95' if top else '343f4c','interior',(0,-1 if top else 1,-1))
                if top:
                    m.face([a,c,(c[0],3.121,b+.083),(a[0],3.121,b+.083)],
                           'bac3c9','interior',(0,-1,0))
        # Recessed overhead vent and the rail for the pull-down shade.
        m.box(s*.213,3.109,b+.46,s*.68,3.126,b+.568,'687580','interior')
        for j in range(4):
            z=b+.469+.024*j
            m.face([(x,3.107,q) for x,q in ((s*.229,z),(s*.663,z),(s*.663,z+.012),(s*.229,z+.012))],
                   '1b2832','interior',(0,-1,0))
    h,r=rows[-1]
    z=on(.6,h,-.125)[2]
    m.rod((-.63,h+.026,z),(.63,h+.026,z),.024,'293644','interior',10)
    for s in (-1,1):
        m.box(s*.605,h+.003,z-.028,s*.652,h+.068,z+.021,'64717a','interior')
    # Printed LED dot-board bezel, then route lettering.
    led=.445 if xj else .528 if not ted else .374
    band([(visor+delta,0,w*led) for delta,w in [(-.124,.876),(-.089,1),(.087,1),(.129,.86)]],'081118',.035)
    sign(0,visor,led*1.53,.158,u['dest'] if xj or ted else 'T1 定海园','ffad59','081118',.085,'light','bold')
    # Bowed blade and twin parallel links retain a constant stand-off on the compound windscreen.
    py=corners[0][0]-.058
    for x in (-.036,.036):
        m.rod(on(x,py,.044),on(x,py,.091),.029,'3d454c',n=7)
        m.disc(on(x,py,.094),(0,0,1),.015,'a8b8bc',n=6)
        q=[on(x+(wiper-.53*x)*j/3,py+(.789*j/3),.089) for j in range(4)]
        for a,c in zip(q,q[1:]):m.rod(a,c,.011,'0c1119',n=5)
    q=[on(wiper*(.92+i*.031),py+.298+.175*i,.096) for i in range(7)]
    for a,c in zip(q,q[1:]):m.rod(a,c,.015,'070f17',n=5)
    # Different headlamp housings and lower fairings.
    if xj:
        band([(1.056,.754,.889),(1.114,.679,1.013),(1.224,.662,1.168),
              (1.386,.799,1.21),(1.417,1.11,1.182)],'561a25',.026)
        band([(1.087,.778,.879),(1.156,.724,1.049),(1.232,.732,1.118),
              (1.363,.821,1.18),(1.384,1.109,1.157)],'202630',.047)
        for s in [-1,1]:
            lens(.838*s,1.208,.105)
            lens(1.039*s,1.278,.062,True)
            oval(.606*s,1.108,.032,.046,'ffc351',.03,'light')
        sign(0,1.158,.511,.141,u['number'],BONE,RED)
        # Weather cover and buffer connector recessed underneath.
        band([(.562,0,.31),(.778,0,.406),(.871,0,.325)],'19232c',.031)
        m.box(-.194,.604,tip-.283,.194,.799,tip-.064,'303b42')
        m.box(-.174,.623,tip-.072,.174,.777,tip-.045,'677279')
        for s in [-1,1]:m.disc((.083*s,.705,tip-.035),(0,0,1),.049,INK)
    elif ted:
        band([(.986,.485,.653),(1.075,.474,.826),(1.219,.644,.997),
              (1.459,.91,1.096),(1.574,1.053,1.098)],'425339',.025)
        band([(1.016,.505,.641),(1.085,.509,.803),(1.226,.672,.976),
              (1.451,.935,1.063),(1.526,1.041,1.078)],INK,.042)
        for s in [-1,1]:
            lens(.676*s,1.128,.082)
            lens(.851*s,1.261,.074)
            lens(.994*s,1.405,.041,True)
        oval(0,1.165,.108,.103,'c6d9d2',.043)
        oval(0,1.165,.085,.08,'5a875d',.051)
        sign(0,1.158,.093,.063,'T','ffffff','5a875d')
        for y in (.805,.85,.895):
            band([(y,0,.46),(y+.016,0,.451)],'536849',.031)
    else:
        band([(1.029,.563,.833),(1.098,.533,1.03),(1.191,.647,1.163),
              (1.307,.918,1.24),(1.51,1.156,1.264),(1.592,1.249,1.275)],BONE,.036)
        band([(1.069,.617,.821),(1.123,.59,1.013),(1.196,.692,1.129),
              (1.298,.966,1.192),(1.414,1.138,1.217)],'14212d',.052)
        for s in [-1,1]:
            lens(.783*s,1.159,.076)
            lens(.951*s,1.216,.065)
            lens(1.106*s,1.283,.039,True)
        band([(1.386,.893,.958),(1.498,.992,1.052),(1.742,1.095,1.142),
              (2.15,1.173,1.207)],BLUE,.039)
        sign(0,1.373,.469,.106,u['number'],BONE,INK)
        for y in (.932,.966,1):
            band([(y,0,.359),(y+.016,0,.382)],'3a6733',.023)
    # The driver's side glazing is cut back along a measured return on each ring.
    for s in (-1,1):
        def panel(vertices,c,d=.006):
            m.face([(s*(1.42+d),y,b+z) for z,y in vertices],c,normal=(s,0,0))
        def strip(z,Z,y,Y,c,d=.007):panel([(z,y),(Z,y),(Z,Y),(z,Y)],c,d)
        if xj:
            panel([(0,1.078),(.726,1.165),(1.264,1.456),(1.327,1.56),(0,1.56)],BONE)
            strip(.414,.438,1.676,2.846,INK,.014)
        elif ted:
            strip(.38,.416,1.665,2.888,INK,.014)
            panel([(0,.914),(1.371,.914),(.508,1.08),(0,1.08)],'8ea644')
            m.label(side(s,b+.412,1.316,.529,.128,1.435),'下车门','25442e',PEARL)
        else:
            panel([(0,1.217),(.419,1.246),(1.398,1.554),(0,1.554)],BONE)
            strip(.53,.562,1.693,2.864,INK,.014)
        strip(.083,.317,2.575,2.604,'7293a4',.016)
        strip(.064,.089,1.704,2.839,'405769',.017)
        if not ted:
            m.label(side(s,b+.44,1.417,.51,.102,1.433),u['number'],'333c43',BONE,font='din')
        # Direction indicator, wing mirror stalk and housing.
        strip(.771,.895,1.447,1.507,'d38220',.018)
        m.box(s*1.397,2.787,b+.604,s*1.435,2.845,b+.698,INK)
        m.rod((s*1.423,2.817,b+.659),(s*1.495,2.75,b+.85),.019,INK,n=8)
        # Split wing mirror with a convex cap, satin edging and lower blind spot glass.
        def mirror(z,w,h):
            return [(s*(1.49+w*cos(j*pi/10)),2.633+h*sin(j*pi/10),b+z) for j in range(20)]
        back=mirror(.807,.061,.124)
        for z,w,h,c in ((.82,.069,.135,INK),(.866,.066,.13,'26343c'),(.896,.046,.096,'30414b')):
            rim=mirror(z,w,h)
            for i in range(20):
                m.face([back[i-1],back[i],rim[i],rim[i-1]],c,normal=(s*cos(i*pi/10),sin(i*pi/10),.05))
            back=rim
        m.face(back,'30414b',normal=(0,0,1))
        m.face(mirror(.807,.061,.124),INK,normal=(0,0,-1))
        m.face(mirror(.804,.052,.115),'92a9b7',normal=(0,0,-1))
        m.box(s*1.444,2.569,b+.799,s*1.536,2.578,b+.807,INK)

def decorate(m,key,s,lo,hi,cab):
    span=hi-lo
    if span<.61:return
    z=(lo+hi)/2
    if key=='bjx' and cab:
        # Mirrored, serrated seven-point leaves on the white header.
        def leaf(z,y,size,rot,hue):
            v=[(0,1),(.187,.612),(.381,.766),(.334,.298),(.878,.597),(.786,.236),
               (1,.185),(.601,-.152),(.858,-.298),(.264,-.563),(.056,-.433),(.021,-.879)]
            poly=v+[(-x,t) for x,t in v[:0:-1]]
            def pt(x,h):return (s*1.432,y+size*(cos(rot)*h+sin(rot)*x),z+size*(cos(rot)*x-sin(rot)*h))
            for i in range(len(poly)):m.face([pt(0,0),pt(*poly[i-1]),pt(*poly[i])],hue,normal=(s,0,0))
        for i,(size,rot,c) in enumerate([(.051,-.58,'ef9866'),(.08,.32,RED),(.057,1.28,'e44530')]):
            leaf(z+(i-1)*.192,3.005,size,rot,c)
    if span>1.25 and cab:
        bg=PEARL if key=='teda' else BONE
        brand='泰达新交通' if key=='teda' else '北京公交'
        m.label(side(s,z,1.388,.76,.128,1.432),brand,'215c7b' if bg==BONE else '467143',bg)
    if key=='bjy' and span>1.02:
        for j in range(10):
            def knot(i,y):
                t=i/10
                return (s*1.427,1.198-.114*sin(t*pi)**2+y,lo+.041+(span-.082)*t)
            m.face([knot(j,0),knot(j,.027),knot(j+1,.027),knot(j+1,0)],'c9e790',normal=(s,0,0))
