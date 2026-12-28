"""Three families of normal-conducting F-rail vehicles.

Longitudinal sections include half the coupling gap. End lengths share
the remainder of published train lengths after middle cars are placed.
Fenghuang uses approximate dimensions of the Zhuzhou three-car platform.
"""
from math import sin, cos, pi
from bisect import bisect_right
from coaches import side,rounded

PEARL='edf0ef'
RED='c92336'
GOLD='e3ac68'
OCHRE='b4552c'
BAND='202a33'
SHADE='121b24'
RUBBER='0b1017'
MIRROR='7997a3'
NICKEL='c8d1d5'
GLASS='233d4d'
ALLOY='87929a'
MODELS={
'bs1':dict(city='北京',line='S1线',model='唐山 玲龙号',number='S1 004',kind='maglev',
    accent='a35c34',head=15.6,mid=14.6,nose=3.35,consist='HMMMMT',doors=2,headDoors=2,doorwidth=1.34,
    bands=[(1.51,PEARL),(1.707,'c7304c'),(1.749,'ec8490'),(2.881,BAND),(3.09,PEARL)],
    door='bands',seatcolor='76aaba',brand='北京磁浮',
    start='石厂',dest='苹果园',via=['小园','栗园庄','上岸','桥户营','四道桥','金安桥'],
    sources=['https://fgw.beijing.gov.cn/gzdt/fgzs/gzdt/202004/t20200417_1814910.htm',
             'https://www.xinhuanet.com/politics/2017-06/14/c_1121137922.htm',
             'https://www.visitbeijing.com.cn/article/47QrtwOLYDH',
             'https://photo.china.com.cn/2017-12/30/content_50179010_2.htm'],
    note='中车唐山「玲龙号」，深灰弧面前罩配红白腰带，客室设两侧长椅。'),
'csm':dict(city='长沙',line='磁浮快线',model='株机磁浮 · 红白版',number='CF003',kind='maglev',
    accent='c61d37',head=16.34,mid=15.6,nose=4.09,consist='HMT',doors=2,headDoors=2,doorwidth=1.29,
    bands=[(1.465,PEARL),(1.515,'ef6273'),(1.72,RED),(2.878,SHADE),(3.09,PEARL)],
    door='bands',seat='row',seatcolor='286789',brand='长沙磁浮',
    start='磁浮高铁',dest='磁浮机场',via=['磁浮㮾梨'],
    sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-461-T.html',
             'https://www.icswb.com/h/100481/20160505/413850.html',
             'https://www.crbbg.com/info/1043/1765.htm',
             'https://www.xinhuanet.com/english/2017-05/06/c_136261791_5.htm'],
    note='取材于首批机场接驳列车的红白黑配色，采用后倾大风挡与向车头收窄的红腰带。'),
'fhm':dict(city='凤凰',line='磁浮观光快线',model='株机 金凤凰',number='FH001',kind='maglev',
    accent='c67932',head=16.34,mid=15.6,nose=3.84,consist='HMT',doors=2,headDoors=2,doorwidth=1.32,
    bands=[(1.132,'9b4120'),(1.229,'c36129'),(1.526,GOLD),(1.569,'f7d79c'),
           (2.937,'192936'),(3.09,GOLD)],
    door='bands',seat='row',seatcolor='b76a43',pole='bea074',brand='凤凰磁浮',
    start='凤凰古城',dest='凤凰等待',via=['凤凰迎宾','凤凰揽胜'],
    sources=['https://www.thepaper.cn/newsDetail_forward_19278010',
             'https://www.china-emu.cn/Trains/UrbanRails/Model/M-590-T.html',
             'https://hn.rednet.cn/content/2021/09/15/10144132.html'],
    note='湘西观光车采用香槟金色与深色窗带，侧面加入凤羽纹样。长度按株机三节编组平台近似取值。')
}

# Fore/aft sections defined by height, nose retreat, and shoulder depth.
# The different crown and chin lines determine the silhouette in profile.
SECTIONS={
'bs1':[(.472,.549,.58),(.568,.389,.621),(.8,.202,.703),(.91,.171,.73),(1.106,.147,.749),
 (1.327,.159,.766),(1.588,.212,.782),(1.783,.285,.79),(2.076,.409,.816),
 (2.407,.607,.816),(2.748,.855,.788),(3.09,1.139,.74),
 (3.175,1.218,.735),(3.322,1.366,.697),(3.454,1.527,.663),(3.54,1.68,.577),
 (3.582,1.787,.419),(3.608,1.904,.242),(3.616,2.012,0)],
'csm':[(.411,.749,.926),(.54,.456,.967),(.727,.235,.993),(.91,.182,1.054),(1.035,.178,1.064),
 (1.237,.244,1.102),(1.47,.396,1.137),(1.709,.634,1.123),(1.945,.89,1.095),
 (2.245,1.211,1.076),(2.779,1.761,1.025),(3.09,2.09,1.017),(3.175,2.193,1.002),
 (3.322,2.381,.933),(3.454,2.589,.847),(3.54,2.754,.676),(3.582,2.86,.539),
 (3.608,2.962,.327),(3.616,3.044,0)],
'fhm':[(.452,.62,.89),(.61,.36,.902),(.776,.236,.944),(.91,.179,.986),(1.108,.157,1.029),
 (1.31,.181,1.043),(1.512,.259,1.074),(1.773,.432,1.076),(1.962,.572,1.069),
 (2.247,.797,1.043),(2.574,1.059,1.018),(2.898,1.344,.988),(3.09,1.539,.967),
 (3.175,1.629,.937),(3.322,1.817,.881),(3.454,2.016,.766),(3.54,2.164,.655),
 (3.582,2.313,.513),(3.608,2.431,.283),(3.616,2.552,0)]}
CROWN={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}

# The outer loft is sampled at additional stations with a non-overshooting
# cubic spline. Brake, sill and crown reference stations remain unchanged.
SHOULDER=[0,.115,.224,.329,.441,.54,.632,.716,.771,.816,.859,.91,.935,.964,.98,.992,1.]
WINDSHIELDS={
 'bs1':[(1.82,.811),(1.843,.913),(1.905,1.007),(2.091,1.047),
        (2.407,1.05),(2.748,1.052),(2.953,1.031),(3.004,.954)],
 'csm':[(1.792,.698),(1.844,.79),(1.945,.857),(2.245,.938),(2.779,1.001),
        (2.914,.991),(2.973,.907)],
 'fhm':[(1.646,.549),(1.709,.687),(1.773,.731),(1.962,.812),(2.247,.923),
        (2.574,.999),(2.898,1.014),(2.977,.995),(3.017,.906)]}
SIDEGLASS={
    'bs1':[(.797,1.873),(1.84,1.851),(1.592,2.286),(1.177,2.85),(.797,2.85)],
    'csm':[(.73,1.867),(1.867,1.855),(1.24,2.562),(.894,2.824),(.73,2.824)],
    'fhm':[(.801,1.773),(1.751,1.846),(2.049,1.993),(1.274,2.861),(.801,2.861)]
}

def desk(key):
    return {'bs1':1.32,'csm':1.40,'fhm':1.45}[key],0.

def _fair(section, count=2):
    # Monotone Hermite interpolation handles the shoulder's change of
    # curvature close to the roof without reversing the leading edge.
    def slope(i,j):
        a,b=section[i],section[i+1]
        return (b[j]-a[j])/(b[0]-a[0])
    def tangent(i,j):
        if not i:return slope(0,j)
        if i==len(section)-1:return slope(i-1,j)
        a,b=slope(i-1,j),slope(i,j)
        return 2*a*b/(a+b) if a*b>0 else 0
    result=[]
    for i,(a,b) in enumerate(zip(section,section[1:])):
        result.append(a)
        span=b[0]-a[0]
        for step in range(1,count):
            u=step/count
            smooth=u*u*(3-2*u)
            result.append((a[0]+u*span,)+tuple(
                (1-smooth)*a[j]+smooth*b[j]+span*(u*(1-u)**2*tangent(i,j)-
                  u*u*(1-u)*tangent(i+1,j)) for j in range(1,len(a))))
    return result+[section[-1]]

def _side_windows(key):
    window=[(1.111+(x-1.111)*.886,2.25+(y-2.25)*.872) for x,y in SIDEGLASS[key]]
    driver=rounded(.381,2.326,.433,.916,.045)
    return window,driver

def _side_skin(m,key,b,s,points,col,x=1.42,inside=False):
    # Intersection in the door plane. The pressed side, black masking
    # and inner liner all use the same cutout to avoid a blocked cab view.
    from aperture import split,planes
    parts=[points]
    for hole in _side_windows(key):
        walls=planes(hole)
        parts=[p for q in parts for p in split(q,walls)[0] if len(p)>=3]
    for p in parts:
        m.face([(s*x,y,b+z) for z,y in p],col,
               'interior' if inside else 'body',(-s if inside else s,0,0))

def _front_hole(key):
    # Inset frit border, narrower near the lower corners of the cockpit.
    # A symmetric convex outline keeps every underlying fairing layer clear.
    ring=[(w-.033,y+.013 if j==0 else y-.024 if j==len(WINDSHIELDS[key])-1 else y)
          for j,(y,w) in enumerate(WINDSHIELDS[key])]
    return ring+[(-x,y) for x,y in ring[::-1]]

def _body(m,key,b,tip):
    rows=[]
    outline=_fair([(y,r,w,CROWN.get(y,1.42-max(0,.91-y)**1.5*.646))
                   for y,r,w in SECTIONS[key]])
    for y,retreat,roll,width in outline:
        line=[]
        for t in SHOULDER:
            # Broader centre of the Beijing front, more rounded airport prow.
            w={'bs1':.15,'csm':.45,'fhm':.32}[key]
            arc=(w*t**2+(1-w)*t**5)*.751+.249*t**16
            line.append((width*t,y,tip-retreat-roll*arc))
        line.append((width,y,b))
        rows.append(line)
    paint=GOLD if key=='fhm' else PEARL
    for s in (-1,1):
        for j,(r,r2) in enumerate(zip(rows,rows[1:])):
            y=r[0][1]
            for i in range(len(r)-1):
                c=paint
                if j<2: c='49535b'
                elif y<.91:c=OCHRE if key=='fhm' else 'cbd0d1'
                elif key=='bs1' and i<13 and y<3.54:c='363e48'
                if y>=3.322 and i<8:c=SHADE
                verts=[(x*s,h,z) for x,h,z in (r[i],r[i+1],r2[i+1],r2[i])]
                if i==len(r)-2 and y>=.91 and y<3.09:
                    side=[(z-b,h) for x,h,z in verts]
                    _side_skin(m,key,b,s,side,c)
                    _side_skin(m,key,b,s,side,'9caab1' if y<1.74 else '3a4d5b',1.354,True)
                else:
                    m.face(verts,c,normal=(s,0,1))
        m.face([(x*s,y,z) for x,y,z in rows[0]]+[(0,rows[0][0][1],b)],'434c53',normal=(0,-1,0))

    # Interpolate the actual mesh triangles, so features stay on the curved skin.
    def at(x,y,lift=.011):
        j=min(len(rows)-2,max(0,bisect_right(outline,(y,100))-1))
        r,n=rows[j:j+2]
        t=(y-r[0][1])/(n[0][1]-r[0][1])
        def interp(a,b):
            return tuple(a[i]+t*(b[i]-a[i]) for i in [0,2])
        u=abs(x)
        i=next(i for i in range(len(r)-2) if interp(r[i+1],n[i+1])[0]>=u-1e-6)
        k=interp(r[i],n[i+1])
        (x0,z0),(x1,z1)=(k,interp(r[i+1],n[i+1])) if t<1 and u>=k[0] else (interp(r[i],n[i]),k)
        return x,y,z0+(z1-z0)*(u-x0)/max(x1-x0,1e-9)+lift
    return at

def _face(m,key,b,at):
    def plate(P,c,h=.013,g='body'):
        m.face([at(x,y,h) for x,y in P],c,g,(0,0,1))
    def bar(rows,c,lift,g='body'):
        # Fit the horizontal bands to the actual sloped face.
        rows=_fair(rows,2) if len(rows)>3 and rows[-1][0]-rows[0][0]>.4 else rows
        for s in (-1,1):
            for (y,w),(y2,w2) in zip(rows,rows[1:]):
                row=[(s*i*w,y) for i in (0,.21,.404,.565,.705,.82,.917,1)]
                nxt=[(s*i*w2,y2) for i in (0,.21,.404,.565,.705,.82,.917,1)]
                for i in range(len(row)-1):
                    plate([row[i],row[i+1],nxt[i+1],nxt[i]],c,lift,g)
    def text(x,y,w,h,t,fg,bg,level=.06,g='body',font='bold'):
        m.label([at(x+w*i*.5,y+h*k*.5,level) for i,k in [(-1,1),(-1,-1),(1,-1),(1,1)]],t,fg,bg,g,font)
    bj=key=='bs1'
    cs=key=='csm'
    if bj:
        bar([(1.036,.623),(1.09,.792),(1.32,.86),(1.47,.976),(1.588,1.071),(1.736,1.183),(2.11,1.211),
             (2.788,1.21),(3.09,1.194),(3.322,1.136)],SHADE,.031)
        panes=WINDSHIELDS[key]
        text(0,1.459,.84,.178,'北京磁浮','fafbfb',SHADE)
        text(0,1.242,.382,.086,'S1 004',NICKEL,SHADE,font='din')
        led='苹果园'
    elif cs:
        bar([(1.386,.426),(1.42,.663),(1.47,.78),(1.71,.946),(1.945,1.02),
             (2.245,1.062),(2.779,1.101),(3.09,1.132),(3.322,1.119)],SHADE,.031)
        panes=WINDSHIELDS[key]
        text(0,1.576,.438,.115,'CF003',NICKEL,SHADE,font='din')
        text(0,1.123,.68,.131,'长沙磁浮',RED,PEARL)
        led='黄花机场'
    else:
        bar([(1.157,.182),(1.22,.495),(1.31,.62),(1.512,.783),(1.773,.891),
             (1.962,.953),(2.247,1.051),(2.574,1.146),(2.898,1.189),(3.09,1.165),(3.322,1.1)],SHADE,.032)
        panes=WINDSHIELDS[key]
        text(0,1.376,.536,.109,'凤凰磁浮','ffd693',SHADE)
        led='凤凰等待'
    bar([(y,w+.039) for y,w in panes],RUBBER,.042)
    bar(panes,GLASS,.052)
    # Rubber frit and inner return remain under the windshield trim.
    # The transparent surface is generated by the aperture processor.
    # Destination LEDs inset into a recessed black header.
    bar([(3.058,.54),(3.104,.588),(3.246,.588),(3.287,.54)],RUBBER,.044)
    text(0,3.173,.639 if bj else .731,.147,led,'ffd174',RUBBER,.083,'light')

def _fittings(m,key,b,at):
    bj=key=='bs1'
    cs=key=='csm'
    y0=WINDSHIELDS[key][0][0]
    def plate(P,c,h=.013,g='body'):
        m.face([at(x,y,h) for x,y in P],c,g,(0,0,1))
    def bar(rows,c,lift,g='body'):
        for s in (-1,1):
            for (y,w),(y2,w2) in zip(rows,rows[1:]):
                for a in range(4):
                    plate([(s*i*W/4,Y) for i,Y,W in
                        [(a,y,w),(a+1,y,w),(a+1,y2,w2),(a,y2,w2)]],c,lift,g)
    # The windshield reveal meets the sloped outer mask. It protects
    # the laminated edges and defines an inner lip around the viewing area.
    ring=_front_hole(key)
    for p,q in zip(ring,ring[1:]+ring[:1]):
        sub=10 if p[1]==q[1] else 2
        for j in range(sub):
            r,t=[tuple(v+(w-v)*f/sub for v,w in zip(p,q)) for f in [j,j+1]]
            for d,D,c in ((.053,.068,'1d2932'),(.068,-.038,'09121b'),(-.038,-.096,'404f5f')):
                pts=[at(*r,d),at(*t,d),at(*t,D),at(*r,D)]
                m.face(pts,c,'interior',(-r[0],2.4-r[1],-1))
    # Dark interior lining wraps around the outer posts, then under the sunblind.
    rhs=ring[:len(ring)//2]
    for s in (-1,1):
        for (x,y),(X,Y) in zip(rhs,rhs[1:]):
            u=at(1.42*s,y,0)
            v=at(1.42*s,Y,0)
            m.face([at(s*x,y,-.096),at(s*X,Y,-.096),(s*1.354,Y,v[2]),(s*1.354,y,u[2])],
                   '293943','interior',(-s,0,-1))
        for i in [0,-1]:
            x,y=rhs[i]
            z=b+desk(key)[0]
            if i==0:
                yLower,colour=1.44,'343f45'
            else:
                yLower,colour=3.142,'697785'
            for j in range(7):
                a=x*j/7
                A=x*(j+1)/7
                m.face([at(s*a,y,-.096),at(s*A,y,-.096),(s*A,yLower,z),(s*a,yLower,z)],
                       colour,'interior',(0,1 if i==0 else -1,-1))
            # On the Changsha shell the upper valance turns sharply back
            # into the roof. Keep its outside corner inside that return.
            edge_z=min(z,at(1.414,yLower,-.08)[2])
            m.face([at(s*x,y,-.096),(s*1.354,y,at(1.42,y,0)[2]),(s*1.354,yLower,edge_z),(s*x,yLower,z)],
                   colour,'interior',(0,1 if i==0 else -1,-1))
        # Short valance and visor pivot above the driver's line of sight.
        m.box(s*.831,2.963,b+.64,s*.887,3.095,b+.815,'323e47','interior')
    m.rod((-.854,3.029,b+.721),(.854,3.029,b+.721),.048,'374957','interior')
    m.box(-.79,2.924,b+.735,.79,2.969,b+.758,'435663','interior')
    # Linked parallel arms; blade follows the contour rather than a straight chord.
    for j in range(2):
        x=.064*j-.135
        p=at(x,y0-.08,.084)
        m.rod(at(x,y0-.08,.021),p,.029,ALLOY,n=7)
        mid=at(x+.27,y0+.216,.092)
        m.rod(p,mid,.018,RUBBER,n=6)
        m.rod(mid,at(.519+.034*j,2.356,.087),.012,RUBBER,n=6)
    m.rod(at(.484,2.356,.095),at(.574,2.356,.095),.018,ALLOY,n=8)
    for a in (2.119,2.646):
        m.rod(at(.548,2.356,.107),at(.548,a,.092),.009,'485362',n=6)
    for a,h in [(1.962,2.18),(2.18,2.4),(2.4,2.62),(2.62,2.84)]:
        m.rod(at(.548,a,.086),at(.548,h,.086),.014,RUBBER,n=6)

    for s in (-1,1):
        # Segmented lamp nacelles with a raised rim and an inner marker line.
        if bj:
            lamp=[(.752,1.135,1.263),(.869,1.104,1.381),(.967,1.132,1.466),
                  (1.064,1.213,1.566),(1.138,1.319,1.627),(1.206,1.512,1.695),(1.232,1.664,1.704)]
            lights=[(.888,1.224,.078),(1.042,1.359,.094),(1.157,1.526,.053)]
        elif cs:
            lamp=[(.649,1.177,1.228),(.766,1.141,1.337),(.889,1.144,1.391),(.983,1.17,1.457),
                  (1.072,1.235,1.508),(1.196,1.398,1.614),(1.256,1.603,1.626)]
            lights=[(.823,1.247,.068),(.99,1.306,.093),(1.132,1.452,.061)]
        else:
            lamp=[(.489,1.049,1.09),(.661,1.073,1.275),(.817,1.152,1.418),(.949,1.263,1.547),
                  (1.057,1.371,1.711),(1.158,1.528,1.79),(1.261,1.748,1.868)]
            lights=[(.72,1.228,.061),(.888,1.344,.089),(1.061,1.533,.064)]
        if cs:
            # The narrow crimson flash rises from the lower pair of running lights.
            strip=[(.491,1.086,1.09),(.627,1.089,1.126),(.8,1.091,1.125),(.979,1.111,1.147),
                   (1.125,1.192,1.258),(1.229,1.313,1.394),(1.313,1.575,1.642)]
            for (x,y,top),(x1,y1,top1) in zip(strip,strip[1:]):
                plate([(s*x,y),(s*x1,y1),(s*x1,top1),(s*x,top)],RED,.031)
        for i,((x,y,Y),(x1,y1,Y1)) in enumerate(zip(lamp,lamp[1:])):
            for depth,c,off in [(0,'899aa7',.021),(.018,RUBBER,.035),(.043,'323e48',.046)]:
                if min(Y-y,Y1-y1)<2*depth:continue
                plate([(s*x,y+depth),(s*x1,y1+depth),(s*x1,Y1-depth),(s*x,Y-depth)],c,off)
            if i>0:
                r=[(s*x,y+.03),(s*x1,y1+.03),(s*x1,y1+.054),(s*x,y+.054)]
                plate(r,'afc6cb',.057)
                plate(r,'ff273b',.067,'taillight')
        # Projectors on elliptical, sloping nacelles. Both the metal
        # bevel and the inner silver reflector return to the recessed lens.
        for x,y,r in lights:
            def hoop(scale,depth):
                return [at(s*(x+scale*r*cos(i*pi/8)),y+scale*r*sin(i*pi/8),depth)
                        for i in range(16)]
            outer=hoop(1.064,.056)
            for a,d,c in [(1.,.079,'93a4b1'),(.871,.087,'d6e2e8'),(.762,.069,'26313c'),(.655,.077,'abbbc4')]:
                inner=hoop(a,d)
                for i in range(16):
                    m.face([outer[i-1],outer[i],inner[i],inner[i-1]],c,'body',(0,0,1))
                outer=inner
            m.face(outer,'6a899e','body',(0,0,1))
            m.face(hoop(.607,.086),'fffbd8','headlight',(0,0,1))
        # lower skid and inspection grooves
        paint='303e48' if bj or cs else '863815'
        for n in range(3):
            y=.694+n*.04
            for x in (.723,.833,.943):
                plate([(s*x,y),(s*(x+.101),y+.017),(s*(x+.101),y+.033),(s*x,y+.016)],paint,.019)
    bar([(.632,.333),(.692,.417),(.829,.413),(.897,.337)],'525e66',.015)
    bar([(.65,.312),(.705,.39),(.815,.39),(.881,.326)],'28333f',.023)
    # Recessed access panel catches, with a drilled centre.
    for s in (-1,1):
        for y in (.708,.806):
            m.disc(at(s*.358,y,.029),(0,0,1),.016,NICKEL,n=8)
            m.disc(at(s*.358,y,.032),(0,0,1),.008,RUBBER,n=6)
    for x in (-.143,.143):
        m.rod(at(x,.745,.029),at(x,.745,.086),.089,'6b7883',n=10)
        m.disc(at(x,.745,.093),(0,0,1),.053,SHADE,n=10)

def _sides(m,key,b):
    u=MODELS[key]
    bj=key=='bs1'
    cs=key=='csm'
    base=GOLD if key=='fhm' else PEARL
    for s in (-1,1):
        def skin(P,c,h=.005):
            _side_skin(m,key,b,s,P,c,1.42+h)
        def rect(x,y,X,Y,c,h=.005):
            skin([(x,y),(x,Y),(X,Y),(X,y)],c,h)
        if bj:
            skin([(0,1.749),(.766,1.743),(1.873,1.825),(1.565,2.438),
                 (1.266,2.854),(0,2.881)],BAND)
            skin([(0,1.51),(0,1.75),(1.101,1.805),(2.168,1.031),(1.543,1.18)],'c7304c',.007)
            skin([(0,1.707),(0,1.749),(1.101,1.806),(1.101,1.756)],'ec8490',.01)
            skin([(1.101,1.806),(2.168,1.031),(1.101,1.756)],'ec8490',.01)
        elif cs:
            skin([(0,1.72),(.781,1.719),(1.936,1.841),(.938,2.878),(0,2.878)],SHADE)
            skin([(0,1.465),(.93,1.256),(2.457,1.112),(1.936,1.841),(.781,1.721),(0,1.721)],RED,.007)
            skin([(0,1.465),(.93,1.256),(2.457,1.112),(.939,1.426),(0,1.512)],'ef6273',.009)
            skin([(.547,1.671),(1.936,1.841),(2.457,1.112)],'a71a33',.01)
        else:
            skin([(0,1.569),(1.1,1.57),(1.819,1.728),(2.172,1.956),
                 (1.308,2.927),(0,2.937)],'192936')
            skin([(0,1.133),(.968,1.133),(1.993,1.035),(2.453,1.187),
                 (1.811,1.183),(1.115,1.24),(0,1.229)],'c36129',.009)
            skin([(0,1.526),(0,1.569),(1.1,1.57),(1.1,1.505)],'f7d79c',.009)
            skin([(1.1,1.505),(1.1,1.57),(1.819,1.728),(1.819,1.671)],'f7d79c',.009)
            skin([(1.819,1.671),(1.819,1.728),(2.172,1.956)],'f7d79c',.009)
        # Open glazing for both the drop-light and the back-swept corner window.
        for poly in _side_windows(key):
            for sign,col,dep in ((s,'233e526b',1.421),(-s,'7eabb828',1.414)):
                m.face([(s*dep,y,b+z) for z,y in poly],col,'glass',(sign,0,0))
            for (z,y),(Z,Y) in zip(poly,poly[1:]+poly[:1]):
                for x,X,col in [(1.351,1.405,'47545c'),(1.405,1.448,RUBBER)]:
                    m.face([(s*x,y,b+z),(s*x,Y,b+Z),(s*X,Y,b+Z),(s*X,y,b+z)],col,
                           'interior',(0,2.27-y,sum(i for i,j in poly)/len(poly)-z))
        skin(SIDEGLASS[key],RUBBER,.013)

        # Notched driver's door and split drop window.
        for x,h in [(.061,.078),(.683,.701)]:
            rect(x,1.011,h,3.014,'58646f',.019)
        rect(.061,1.011,.701,1.032,'58646f',.019)
        rect(.061,2.995,.701,3.014,'58646f',.019)
        skin(rounded(.381,2.326,.504,.989,.051),RUBBER,.023)
        m.box(s*1.354,2.564,b+.142,s*1.446,2.602,b+.61,RUBBER)
        m.box(s*1.442,2.554,b+.143,s*1.451,2.568,b+.611,MIRROR)
        rect(.143,1.305,.218,1.46,'56616e',.025)
        rect(.162,1.318,.194,1.444,NICKEL,.028)
        for y in (1.176,1.85,2.736):
            m.box(s*1.439,y,b+.666,s*1.458,y+.101,b+.708,ALLOY)
        m.box(s*1.361,.953,b+.042,s*1.465,.996,b+.718,ALLOY)
        for y in [1.222,1.71]:
            m.box(s*1.421,y,b+.788,s*1.47,y+.034,b+.83,MIRROR)
        m.rod((s*1.469,1.242,b+.806),(s*1.469,1.719,b+.806),.015,NICKEL,n=5)
        m.label(side(s,b+1.392,1.412,.581,.101,1.445),u['number'],
                'f1f6fa' if cs else SHADE,'bc1d32' if cs else base,font='din')

def decorate(m,key,s,lo,hi,cab):
    if hi-lo<.56:return
    u=MODELS[key]
    center=(lo+hi)*.5
    if key=='fhm':
        # Three feather barbs, with a diamond inlay, below the panoramic band.
        for t in (-1,1):
            for j,col in enumerate(('fff0bb','cd7a35','f9ca84')):
                def dot(x,y):
                    z=center+t*(hi-lo)*(.149+.34*x)
                    return (s*(1.424+j*.001),1.334+.127*sin(pi*x*.86)-j*.048+y,z)
                for i in range(10):
                    a=i/10
                    d=a+.1
                    m.face([dot(a,0),dot(d,0),dot(d,.043*(1-d)),dot(a,.043*(1-a))],col,normal=(s,0,0))
            for span,c,h in [(.059,'f8d38d',1.431),(.036,'b95b21',1.433),(.015,'f8d38d',1.435)]:
                m.face([(s*h,1.337+dy*span,center+t*.117*(hi-lo)+dz*span) for dy,dz in
                        ((-1,0),(0,1),(1,0),(0,-1))],c,normal=(s,0,0))
    if hi-lo>=3.4:
        label=u['brand']
        tone=GOLD if key=='fhm' else PEARL
        w=min(1.116,.192*(hi-lo))
        m.label(side(s,center,1.347,w,.159,1.433),label,
                {'csm':RED,'fhm':'682d21','bs1':'3e4b5a'}[key],tone,font='serif' if key=='fhm' else 'bold')
        if key!='fhm':
            m.label(side(s,center,1.203,w*1.128,.072,1.431),
                    'CHANGSHA MAGLEV' if key=='csm' else 'BEIJING MAGLEV','526373',tone,font='din')

def front(m,key,b,tip):
    from aperture import cut
    with cut(m,b,_front_hole(key),glaze=[GLASS]):
        at=_body(m,key,b,tip)
        _face(m,key,b,at)
    _fittings(m,key,b,at)
    _sides(m,key,b)
