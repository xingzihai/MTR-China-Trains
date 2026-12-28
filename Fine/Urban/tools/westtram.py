"""Sichuan and Yunnan low-floor articulated trams and the Lijiang panoramic set.

Vehicle geometry is adapted to the MTR platform height. The module lengths
in particular are estimates for gameplay rather than construction drawings.
"""
from bisect import bisect_right
from math import cos, sin, pi
from coaches import side, stripe

TURQ='13bdb4'
RUBY='d42239'
LAKE='27aae1'
GOLD='eab44f'
DARK='171f2b'
GLAZE='1e3042'
BLK='101724'
WHITE='eff5f5'
ALLOY='aebdc4'
MODELS={
 'cdt':dict(city='成都',line='蓉2号线',model='Citadis 302 · 蓝绿',number='209',kind='tram',
            accent='009d9a',head=7.45,mid=6.4,consist='HMPMT',nose=2.43,
            lengths=[7.45,6.4,4.9,6.4,7.45],doorsList=[1,2,0,2,1],doors=2,headDoors=1,doorwidth=1.25,
            seat='row',seatcolor='2390ce',pole='94a5ad',door=DARK,door_trim='4ad2c7',
            bands=[(1.019,'395468'),(1.077,TURQ),(1.484,'eff4ef'),(1.619,TURQ),
                   (2.888,DARK),(3.09,TURQ)],
            start='成都西站',via=['土龙路','新业路','电子科大','合信路','天映路','晨光','望丛祠'],dest='郫县西站',
            sources=['https://www.casco.com.cn/classic/case_details.aspx?id=80',
                     'https://zh.wikipedia.org/wiki/成都有轨电车蓉2号线',
                     'https://commons.wikimedia.org/wiki/File:Chengdu_Tram_Line_2_Train_at_Hexin_Road_Station.jpg',
                     'https://www.sohu.com/a/143988135_355523'],
            note='蓉 2 主线，取材于蓝绿色 209 号车。五个铰接模块，中央短节带受电弓，两侧各有一节双门车。'),
 'ws':dict(city='文山',line='普者黑4号线',mapCode='4',model='昆明中车 · 四模块储能车',number='402',kind='tram',
           accent='c5253e',head=9.36,mid=8.47,consist='HMMT',nose=2.81,
           doors=2,headDoors=1,doorwidth=1.31,seat='row',seatcolor='b94042',pole='d1d7d6',
           bands=[(1.09,RUBY),(1.13,'ecb680'),(1.462,WHITE),(1.607,RUBY),
                  (2.9,'211c25'),(3.09,RUBY)],door='211c25',door_trim='bf2e39',
           start='普者黑高铁站',via=['物流园北','密纳','瓦窑冲','高枧槽','黑箐龙','人民医院'],dest='游客中心',
           sources=['https://yn.yunnan.cn/system/2020/11/26/031143079.shtml',
                    'https://www.china-emu.cn/UrbanRails/Line/532604/',
                    'https://ynjstzkg.com/artview/46/31043.html',
                    'https://www.ynws.gov.cn/wszzf/aqsc/pc/content/content_2016343919689064448.html'],
           note='云南丘北，四模块无接触网储能电车。红白涂装以山水剪影、菱形织纹点缀。'),
 'lj':dict(city='丽江',line='雪山观光火车',mapCode='雪山',model='株机 · 全景山地列车',number='105',kind='tram',
           accent='168ac3',head=13.84,mid=12.4,consist='HPT',nose=3.25,
           doors=2,headDoors=2,doorwidth=1.3,seat='row',seatcolor='345277',pole='c3ac81',
           bands=[(1.038,'156aa1'),(1.409,LAKE),(1.455,GOLD),(2.965,'182a40'),
                  (3.01,GOLD),(3.09,LAKE)],door='182a40',door_trim=GOLD,noNumber=True,
           start='游客中心',via=[],dest='玉龙雪山',
           sources=['https://www.yn.xinhuanet.com/20250212/49a52544b84e46bd96241c5e9609b3eb/c.html',
                    'https://jtt.hunan.gov.cn/xxgk/gzdt/szdt1/202502/t20250214_33587275.html',
                    'https://geohub.ynsmhy.com/articles/3283',
                    'https://www.zgjtb.com/2025-04/03/content_459786.html'],
           note='蓝金色三节山地观光车。圆弧全景风挡配金色窗线和雪峰装饰，选取开通初期两站直达的交路。')
}

# The section through each prow is described by (height, nose setback, corner radius).
SHAPES={
 'cdt':[(.46,.26,.76),(.578,.192,.75),(.765,.16,.725),(.852,.148,.75),
        (.914,.123,.75),(1.11,.128,.79),(1.33,.145,.827),(1.473,.163,.85),
        (1.617,.193,.866),(1.841,.241,.887),(2.12,.311,.912),(2.399,.403,.937),
        (2.648,.506,.959),(2.89,.638,.963),(3.09,.763,.957),(3.175,.824,.931),
        (3.322,.939,.919),(3.454,1.079,.91),(3.54,1.209,.901),(3.582,1.333,.845),
        (3.608,1.472,.726),(3.616,1.595,.49)],
 'ws':[(.46,.41,.646),(.562,.315,.657),(.671,.256,.679),(.801,.193,.715),
       (.872,.16,.734),(1.04,.122,.772),(1.214,.117,.782),(1.406,.146,.799),
       (1.601,.212,.822),(1.843,.314,.86),(2.141,.457,.877),(2.459,.624,.884),
       (2.771,.804,.872),(2.904,.887,.865),(3.09,1.012,.846),(3.175,1.075,.834),
       (3.322,1.205,.815),(3.454,1.361,.819),(3.54,1.5,.788),(3.582,1.623,.73),
       (3.608,1.757,.721),(3.616,1.876,.61)],
 'lj':[(.46,.572,.857),(.564,.42,.892),(.691,.319,.934),(.875,.204,.998),
       (1.029,.149,1.056),(1.25,.116,1.15),(1.443,.125,1.197),(1.612,.161,1.226),
       (1.857,.235,1.241),(2.095,.332,1.259),(2.36,.474,1.26),(2.627,.642,1.256),
       (2.819,.782,1.223),(2.962,.902,1.207),(3.09,1.029,1.209),(3.175,1.125,1.175),
       (3.322,1.31,1.171),(3.454,1.52,1.153),(3.54,1.705,1.083),(3.582,1.861,1.056),
       (3.608,2.063,.946),(3.616,2.199,.739)]
}
CROWN={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}
PAINT={'cdt':TURQ,'ws':RUBY,'lj':LAKE}


# Flat-plane cut profiles have concave half-width functions, so the complete
# silhouette of each pane is a convex aperture in the body and in the mask.
PANES={
 'cdt':[(1.556,.682),(1.587,.898),(1.683,1.011),(1.892,1.057),
        (2.345,1.034),(2.711,.995),(2.871,.938),(2.91,.794)],
 'ws':[(1.528,.493),(1.591,.709),(1.75,.872),(1.999,.947),(2.313,.989),
       (2.61,1.025),(2.885,1.042),(2.988,.968)],
 'lj':[(1.482,.434),(1.591,.632),(1.822,.806),(2.057,.896),(2.32,.929),
       (2.519,.894),(2.743,.807),(2.887,.708),(2.939,.646)]
}
def desk(key):
    return {'cdt':1.13,'ws':1.23,'lj':1.34}[key],0.

def _stations(key):
    # Shape-preserving Hermite tangents at each original station. Use the
    # exact common roof ring at the joint; add rows for the side-light lip.
    knots=SHAPES[key]
    def slopes(col):
        sec=[(b[col]-a[col])/(b[0]-a[0]) for a,b in zip(knots,knots[1:])]
        return [sec[0]]+[2*l*r/(l+r) if l*r>0 else 0 for l,r in zip(sec,sec[1:])]+[sec[-1]]
    tans={j:slopes(j) for j in (1,2)}
    rows=[]
    for i,(a,b) in enumerate(zip(knots,knots[1:])):
        lo,hi=a[0],b[0]
        w,W=CROWN.get(lo,1.42),CROWN.get(hi,1.42)
        def interp(j,t):
            return a[j]+(b[j]-a[j])*(3-2*t)*t*t+((1-t)*tans[j][i]-t*tans[j][i+1])*t*(1-t)*(hi-lo)
        vals=[lo]+[y for y in (1.681,2.855) if lo<y<hi]
        if hi-lo>.16 or abs(a[1]-b[1])>.108:
            vals.append((lo+hi)*.5)
        for y in sorted(vals):
            t=(y-lo)/(hi-lo)
            rows.append((y,interp(1,t),interp(2,t),w+t*(W-w)))
    rows.append((*knots[-1],0))
    return rows

def shell(m,key,b,tip):
    rows=[]
    ys=[]
    cuts=(0,.131,.257,.369,.464,.548,.62,.683,.738,.788,.832,.872,.905,.934,.956,.975,.988,.996,.9995,1)
    tint=PAINT[key]
    stations=_stations(key)
    for y,h,r,width in stations:
        # Elliptical returns on the sightseeing set, squared knuckles on the city cars.
        exponent={'cdt':2.78,'ws':3.30,'lj':2.19}[key]
        width=min(width,1.412)
        row=[(w*width,y,tip-h-r*(1-(1-w**exponent)**(1/exponent))) for w in cuts]
        row.append((width,y,b))
        rows.append(row)
        ys.append(y)
    for s in (-1,1):
        for idx,(row,nxt) in enumerate(zip(rows,rows[1:])):
            # Return to the full body profile around the common rear joint.
            if stations[idx][3]>row[-1][0]:
                m.face([(s*row[-1][0],ys[idx],b),(s*stations[idx][3],ys[idx],b),
                        (s*stations[idx+1][3],ys[idx+1],b),(s*nxt[-1][0],ys[idx+1],b)],
                       tint,normal=(0,0,1))
            for j in range(len(row)-1):
                y=row[0][1]
                if j==len(row)-2 and y>=1.681 and nxt[0][1]<=2.855:continue
                clr=tint
                if y<.55:clr='253343'
                elif key=='cdt' and .578<=y<.852:clr='355062'
                elif key=='ws' and .562<=y<.801:clr='343642'
                elif key=='lj' and .564<=y<.875:clr='156aa1'
                elif j>=len(row)-2 and y>1.49 and nxt[0][1]<3.09:clr=DARK
                elif key=='cdt' and .914<=y<1.473:clr=WHITE
                elif key=='lj' and y>3.54:clr='4ab9e3'
                tri=[(s*x,y,z) for x,y,z in (row[j],row[j+1],nxt[j+1],nxt[j])]
                m.face(tri,clr,normal=(s,1 if y>1.32 else -1,1))
        floor=[(s*x,y,z) for x,y,z in rows[0]]
        m.face([(0,.46,b)]+floor,'1c2731',normal=(0,-1,0))
    # Intersect the triangles of the cladding to attach strips, bezels, wipers and badges.
    def at(x,y,d=.008):
        j=max(0,min(len(rows)-2,bisect_right(ys,y)-1))
        t=(y-ys[j])/(ys[j+1]-ys[j])
        p,q=rows[j],rows[j+1]
        def mix(l,r):return (l[0]*(1-t)+r[0]*t,l[2]*(1-t)+r[2]*t)
        xx=abs(x)
        i=next(i for i in range(len(cuts)-1) if mix(p[i+1],q[i+1])[0]>=xx-1e-8)
        a=mix(p[i],q[i])
        c=mix(p[i+1],q[i+1])
        d0=mix(p[i],q[i+1])
        (l,z),(h,w)=(a,d0) if xx<d0[0] else (d0,c)
        return (x,y,z+d+(w-z)*(xx-l)/(h-l))
    def sill(y):
        j=max(0,min(len(rows)-2,bisect_right(ys,y)-1))
        a,c=rows[j][-2],rows[j+1][-2]
        return a[2]+(c[2]-a[2])*(y-a[1])/(c[1]-a[1])-b
    return at,sill

def front(m,key,b,tip):
    from aperture import cut
    pane=PANES[key]
    outline=[(x,y) for y,x in pane]+[(-x,y) for y,x in reversed(pane)]
    with cut(m,b,outline):
        at,sill,y0,yd,oval,sign,curve=_fascia(m,key,b,tip)
    _windscreen(m,key,b,at,sill,y0,yd,oval,sign,curve)
    _lining(m,key,b,at,sill)

def _lining(m,key,b,at,sill):
    """The driver's moulded reveal follows the aperture, including its sill."""
    pane=PANES[key]
    low,high=pane[0][0],pane[-1][0]
    ys=sorted(set([low,high,.996,1.072,1.323,1.681,2.855,3.047,3.218]+
                  [y for y,w in pane]+[y for y,_,_ in SHAPES[key] if 1.07<y<3.218]))
    def width(y):
        for (z,w),(Z,W) in zip(pane,pane[1:]):
            if z<=y<=Z:return w+(W-w)*(y-z)/(Z-z)
        return 0
    for s in (-1,1):
        for y,Y in zip(ys,ys[1:]):
            above=y>=high
            below=Y<=low
            tint='87959d' if above else '364653' if below else '505e69'
            if y>=3.047:tint='b9c1c4'
            def band(h):
                edge=0 if above or below else width(h)
                return [at(s*(edge+t*(1.393-edge)),h,-.057) for t in (0,.318,.55,.733,.862,.938,.978,1)]
            a,c=band(y),band(Y)
            for j in range(1,len(a)):
                m.face([a[j-1],a[j],c[j],c[j-1]],tint,'interior',(-s,0,-1))
            window=1.681<=y and Y<=2.855
            tail,head=(b+sill(y),b+sill(Y)) if window else (b,b)
            m.face([a[-1],c[-1],(s*1.393,Y,head),(s*1.393,y,tail)],tint,'interior',(-s,0,0))
            if y==.996:
                for l,r in zip(a,a[1:]):
                    m.face([l,r,(r[0],y,b),(l[0],y,b)],'4a5661@rubber','interior',(0,1,0))
            if Y==3.218:
                for l,r in zip(c,c[1:]):
                    m.face([l,r,(r[0],Y,b),(l[0],Y,b)],'c9d0d2','interior',(0,-1,0))

def _fascia(m,key,b,tip):
    p=MODELS[key]
    at,sill=shell(m,key,b,tip)
    def plate(poly,col,d=.009,g='body'):
        m.face([at(x,y,d) for x,y in poly],col,g,(0,0,1))
    levels=_stations(key)
    def section(cuts,col,d,detail=7):
        for s in (-1,1):
            steps=[]
            for (y,a),(Y,A) in zip(cuts,cuts[1:]):
                steps.append((y,a))
                for h,_,_,_ in levels:
                    if y<h<Y:
                        steps.append((h,a+(A-a)*(h-y)/(Y-y)))
            steps.append(cuts[-1])
            for (y,a),(Y,A) in zip(steps,steps[1:]):
                for i in range(detail):
                    k=s*i/detail
                    t=s*(i+1)/detail
                    plate([(k*a,y),(t*a,y),(t*A,Y),(k*A,Y)],col,d)
    def sign(x,y,w,h,txt,fg,bg,d=.052,g='body',font='bold'):
        m.label([at(x+dx*w/2,y+dy*h/2,d) for dx,dy in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                txt,fg,bg,g,font)
    def oval(x,y,w,h,c,d,g='body',n=20):
        rim=[(x+w*cos(i*2*pi/n),y+h*sin(i*2*pi/n)) for i in range(n)]
        for i in range(n):
            plate([(x,y),rim[i-1],rim[i]],c,d,g)
    def curve(pts,c,w,d,g='body'):
        for a,A in zip(pts,pts[1:]):
            m.rod(at(*a,d),at(*A,d),w,c,g,n=6)
    def beam(s,x,y,r):
        # Machined stepped reflector, recessed emitter and convex cover.
        rings=[(1.3,.045,'172434'),(1.231,.056,'a7acb0@metal'),(1.091,.061,'c7d4dc'),
               (1.019,.058,'effaff'),(.807,.053,'566473')]
        last=None
        for radius,d,color in rings:
            band=[at(s*x+radius*r*cos(j*pi/9),y+radius*r*.965*sin(j*pi/9),d) for j in range(18)]
            if last:
                for j in range(18):m.face([last[j-1],last[j],band[j],band[j-1]],color,normal=(0,0,1))
            last=band
        oval(s*x,y,r*.84,r*.82,'48556b',.054)
        oval(s*x,y,r*.76,r*.74,'fff3ce',.058,'headlight')
        oval(s*x,y,r*.73,r*.72,'ff3a3e',.063,'taillight')
        oval(s*x-r*.4,y+r*.47,r*.243,r*.116,'eaf0f8',.069,n=10)
    if key=='cdt':
        # Blunt Citadis nose. Broad, radiused black mask and swept light pockets.
        section([(1.104,.195),(1.154,.608),(1.224,.893),(1.332,1.07),(1.531,1.156),
                 (1.812,1.178),(2.17,1.169),(2.48,1.135),(2.89,1.087),(3.08,1.044),
                 (3.192,.962),(3.247,.811),(3.275,.549)],DARK,.016,12)
        for s in (-1,1):
            curve([(s*.097,1.171),(s*.422,1.192),(s*.78,1.252),(s*.938,1.307),
                   (s*1.08,1.413),(s*1.167,1.559)],TURQ,.028,.049)
            oval(s*.859,1.454,.229,.126,'0a111c',.031)
            beam(s,.791,1.442,.073)
            beam(s,.966,1.485,.043)
            oval(s*1.067,1.589,.038,.029,'f1872e',.054,'light')
        sign(0,1.357,.374,.129,p['number'],'eeeae5',DARK,.046,font='din')
        # Low front fairing and flush rescue hitch panel.
        section([(.606,.338),(.627,.377),(.784,.389),(.81,.336)],'20313e',.013,3)
        section([(.632,.316),(.761,.347)],'59717c',.022,3)
        y0,yd=1.61,3.036
    elif key=='ws':
        # Two red columns frame the windscreen, silver canards arch across the bow.
        section([(1.317,.322),(1.376,.657),(1.531,.91),(1.745,1.043),(2.04,1.078),
                 (2.39,1.106),(2.771,1.136),(3.081,1.145),(3.21,1.08),(3.29,.916),
                 (3.337,.658)],DARK,.015,11)
        for s in (-1,1):
            # Spanning the corner using short strips prevents long faces clipping the prow.
            pairs=[(0,.889,.967),(.352,.907,1.005),(.655,.967,1.127),(.813,1.046,1.237),
                   (.946,1.145,1.364),(1.067,1.308,1.533),(1.157,1.523,1.721),
                   (1.222,1.721,1.839),(1.235,1.887,1.898)]
            for j,((x,y,Y),(X,z,Z)) in enumerate(zip(pairs,pairs[1:])):
                plate([(x*s,y),(X*s,z),(X*s,Z),(x*s,Y)],WHITE,.024)
            plate([(s*.646,1.151),(s*.862,1.201),(s*1.02,1.388),(s*.843,1.357)],DARK,.033)
            plate([(s*.843,1.357),(s*1.02,1.388),(s*1.121,1.627),(s*1.023,1.524)],DARK,.034)
            beam(s,.826,1.265,.054)
            beam(s,.981,1.408,.045)
            curve([(s*.93,1.283),(s*1.036,1.416),(s*1.112,1.563)],'ffc468',.014,.05,'light')
        oval(0,1.225,.097,.099,GOLD,.03)
        oval(0,1.225,.078,.079,RUBY,.039)
        plate([(-.066,1.219),(-.026,1.276),(.043,1.192),(.077,1.216)],WHITE,.043)
        sign(0,.753,.344,.135,p['number'],WHITE,'343642',.05,font='din')
        y0,yd=1.636,3.13
    else:
        # Large circular mountain-view window. Three concentric rolled surrounds.
        # Metal surrounds are annuli; the single dark backing is cut out
        # with the body. The overlapping inner edge prevents pinholes.
        previous=None
        for radius,c,d in [(1.194,BLK,.012),(1.169,'b07d39',.029),
                           (1.141,'fbe691',.031),(1.091,'efbb4c',.026),
                           (1.078,'bb9144',.011)]:
            band=[at(radius*sin(pi*i/36),2.247-(radius-.001)*cos(pi*i/36),d) for i in range(72)]
            if previous:
                for j in range(72):
                    m.face([previous[j-1],previous[j],band[j],band[j-1]],c,normal=(0,0,1))
            previous=band
        section([(2.247-1.098*cos(pi*i/30),1.099*sin(pi*i/30)) for i in range(31)],DARK,.015,11)
        for s in (-1,1):
            oval(s*.926,1.063,.175,.152,GOLD,.026)
            oval(s*.926,1.063,.151,.131,'182736',.034)
            beam(s,.926,1.063,.083)
            oval(s*1.129,1.173,.053,.043,'ffa844',.041,'light')
            curve([(s*.361,.81),(s*.622,.822),(s*.954,.884),(s*1.103,.955)],'a0e3f7',.013,.029)
        sign(0,1.357,.339,.114,p['number'],WHITE,DARK,.053,font='din')
        sign(0,.824,.496,.113,'L S R C',WHITE,LAKE,.039,font='din')
        y0,yd=1.603,3.03
    return at,sill,y0,yd,oval,sign,curve

def _windscreen(m,key,b,at,sill,y0,yd,oval,sign,curve):
    p=MODELS[key]
    levels=PANES[key]
    glass=[]
    for (y,w),(Y,W) in zip(levels,levels[1:]):
        glass.append((y,w))
        for h,_,_,_ in _stations(key):
            if y<h<Y:glass.append((h,w+(W-w)*(h-y)/(Y-y)))
    glass.append(levels[-1])
    # Actual laminated glass. A folded black gasket follows its perimeter
    # back to the cabin lining so there is no white gap seen from the seat.
    def pane(points):
        m.face([at(x,y,.031) for x,y in points],'22394b64','glass',(0,0,1))
        m.face([at(x,y,.024) for x,y in points],'7597a827','glass',(0,0,-1))
    def gasket(p,q,tangent):
        n=(*tangent,0)
        m.face([at(*p,-.068),at(*p,.042),at(*q,.042),at(*q,-.068)],'181e22@rubber','interior',n)
        m.face([at(*p,-.067),at(*p,.041),at(*q,.041),at(*q,-.067)],'181e22@rubber',normal=tuple(-k for k in n))
    for s in (-1,1):
        for (y,w),(Y,W) in zip(glass,glass[1:]):
            for j in range(9):
                l,r=j/9,(j+1)/9
                pane([(s*l*w,y),(s*r*w,y),(s*r*W,Y),(s*l*W,Y)])
            gasket((s*w,y),(s*W,Y),(-s,0))
            m.face([at(s*w,y,.043),at(s*W,Y,.043),at(s*(W+.024),Y,.042),at(s*(w+.024),y,.042)],
                   '303944',normal=(0,0,1))
        for (y,w),d in [(glass[0],1),(glass[-1],-1)]:
            for j in range(9):
                a,A=s*w*j/9,s*w*(j+1)/9
                gasket((a,y),(A,y),(0,d))
                m.face([at(a,y,.043),at(A,y,.043),at(A,y-.022*d,.044),at(a,y-.022*d,.044)],
                       '253642',normal=(0,0,1))
    # Small segmented LED destination panels fit the double curvature.
    label=p['dest']
    cw=.169 if key!='lj' else .132
    for i,c in enumerate(label):
        sign((i-(len(label)-1)*.5)*cw,yd,cw+.001,.168 if key!='lj' else .139,
             c,'ffc554','101725',.061,'light')
    for i in (-1,1):
        oval(i*.052,yd+.146,.033,.022,'fcf0ce',.05,'headlight',10)
    # A paired parallel-link arm with capped pivots, sprung blade and washer.
    a=(-.41,1.798)
    end=(-.681,2.601)
    for x in (-.043,.011):
        curve([(x,y0+.028),(-.241+x,y0+.222),(-.506+x,2.119)],'1b232c',.013,.061)
        oval(x,y0+.028,.033,.032,'7b8489',.087,n=10)
    blade=[(a[0]+(end[0]-a[0])*j/8,a[1]+(end[1]-a[1])*j/8) for j in range(9)]
    curve(blade,'0c1018',.014,.05)
    curve([(x+.015,y) for x,y in blade[1:-1]],'303942',.009,.065)
    oval(-.522,2.12,.043,.032,'171e27',.076)
    oval(-.522,2.12,.016,.016,ALLOY,.082,n=10)
    for s in (-1,1):
        # Full-depth trapezoid side light. The glass sits between painted
        # metal and a separate inner moulding with a bronze sliding rail.
        def sidepanel(start,end,low,high,color,xoff,group='body',inner=False):
            m.face([(s*xoff,low,b+start[0]),(s*xoff,low,b+start[1]),
                    (s*xoff,high,b+end[1]),(s*xoff,high,b+end[0])],
                   color,group,(-s if inner else s,0,0))
        levels=sorted(set([1.681,1.765,1.806,2.74,2.792,2.855]+[y for y,_,_,_ in _stations(key) if 1.681<y<2.855]))
        def bounds(y):
            extent=sill(y)
            recess=.039 if y in (1.765,2.792) else 0
            return 0,.102+recess,.139+recess,extent-.107-recess,extent-.057-recess,extent
        for low,high in zip(levels,levels[1:]):
            cuts=[bounds(y) for y in (low,high)]
            for j in range(5):
                windowed=j==2 and low>=1.765 and high<=2.792
                z0,z1=[u[j:j+2] for u in cuts]
                outer=BLK if j in (0,4) else '344455'
                sidepanel(z0,z1,low,high,'243e5067' if windowed else outer,1.412,
                          'glass' if windowed else 'body')
                sidepanel(z0,z1,low,high,'7597a827' if windowed else '47525c',1.393,
                          'glass' if windowed else 'interior',True)
        a=sill(2.855)
        p1=sill(1.681)
        stripe(m,s,b+.205,b+.224,1.765,2.792,'69818c',1.417)
        stripe(m,s,b+.096,b+a-.016,1.686,1.712,'a7acb0@metal',1.419)
        if key=='ws':
            m.face([(s*1.416,1.13,b),(s*1.416,1.462,b),
                    (s*1.416,1.447,b+p1-.34),(s*1.416,1.323,b+.743)],
                   WHITE,normal=(s,0,0))
            m.face([(s*1.416,1.09,b),(s*1.416,1.13,b),
                    (s*1.416,1.323,b+.743),(s*1.416,1.298,b+.743)],
                   'ecb680',normal=(s,0,0))
        if key=='lj':
            stripe(m,s,b,b+p1,1.409,1.455,GOLD,1.416)
        if key=='cdt':
            stripe(m,s,b,b+p1,1.482,1.618,TURQ,1.416)
        # Cast rear-view camera pod: tapered hood, perimeter trim and inset lens.
        z=b+a-.079
        m.rod((s*1.398,2.831,z-.072),(s*1.332,2.699,z+.028),.024,DARK,n=8)
        m.rod((s*1.367,2.734,z+.028),(s*1.314,2.734,z+.028),.033,'59636a',n=8)
        pod=[]
        for dep,r,h,tint in [(-.061,.056,.104,'151e26'),(-.042,.069,.119,'333f47'),
                             (.077,.068,.114,'212b34'),(.097,.047,.084,'414a51')]:
            ring=[(s*(1.331+r*cos(j*pi/7)),2.63+h*sin(j*pi/7),z+dep) for j in range(14)]
            if pod:
                for j in range(14):
                    m.face([pod[j-1],pod[j],ring[j],ring[j-1]],tint,normal=(s*cos((j-.5)*pi/7),sin((j-.5)*pi/7),0))
            else:m.face(ring,'111720',normal=(0,0,-1))
            pod=ring
        m.face(pod,PAINT[key],normal=(0,0,1))
        for d,r,c in [(.062,.043,'929fa5'),(.065,.037,'111927'),(.068,.027,'334969'),(.071,.015,'0e2334')]:
            m.disc((1.331*s,2.643,z-d),(0,0,-1),r,c)
        m.disc((1.319*s,2.655,z-.073),(0,0,-1),.008,'c4e4ee',n=8)
        m.box(s*1.409,1.275,b+.14,s*1.42,1.342,b+.297,'e89539')

def decorate(m,key,s,lo,hi,cab):
    span=hi-lo-.056
    if span<.32:return
    z=(lo+hi)/2
    def motif(points,c,d=1.429):
        m.face([(s*d,y,zz) for zz,y in points],c,normal=(s,0,0))
    if key=='cdt':
        if span>1.18:
            m.label(side(s,z,1.291,.951,.164,1.428),'成都有轨电车','1b7e82','eff4ef')
        # Air intake near the articulated end.
        if cab and span>1.65:
            for j in range(4):
                stripe(m,s,lo+.075,lo+.294,1.179+j*.051,1.195+j*.051,'748b8a',1.427)
    elif key=='ws':
        # Gold lozenges echo woven borders, over a layered karst horizon.
        n=max(1,round(span/.263))
        for j in range(n):
            a=lo+.028+span*j/n
            h=span/(2*n)
            x=a+h
            q=a+h*2
            y=1.284+.104*sin(j*2.413)
            motif([(a,1.128),(x,y),(q,1.128)],'d2c8ab')
            motif([(a,1.128),(x,y-.057),(q,1.128)],'bc5650',1.433)
            for w,k,c,d in [(.081,.054,'f5d77a',1.432),(.047,.033,RUBY,1.437)]:
                motif([(x-w,1.531),(x,1.531+k),(x+w,1.531),(x,1.531-k)],c,d)
    else:
        if cab and span>1.17:
            m.label(side(s,z,1.23,.912,.159,1.429),'丽江轨交  105','f5fafc',LAKE)
            return
        # Paired snow caps drawn as tiny angular facets under the panoramic windows.
        n=max(1,round(span/.7))
        for j in range(n):
            a=lo+.028+span*j/n
            h=span/(2*n)
            H=1.212+.142*(.5+.5*sin(4.2*j))
            x=a+h
            q=a+2*h
            motif([(a,1.038),(x,H),(q,1.038)],'a9e4f3')
            motif([(x,H),(x-.74*h,1.038),(q,1.038)],'5293bc',1.433)
            motif([(x-.37*h,H-.37*(H-1.038)),(x,H),(x+.31*h,H-.31*(H-1.038)),
                   (x,H-.22*(H-1.038))],WHITE,1.437)
