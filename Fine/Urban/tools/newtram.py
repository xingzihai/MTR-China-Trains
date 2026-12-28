"""Wire-free articulated cars of the Ji River and Ci Lake lines.

A cross section is swept around the driver. The ribbons, bezels and lamp
clusters are built on that surface rather than placed on a flat front panel.
"""
from math import sin,cos,pi
from bisect import bisect_right
from coaches import side

GOLD='d6a049'
BRASS='a96923'
SILVER='d7dbdc'
PEARL='edf1ec'
INK='111a23'
PANE='223745'
BLUE='1675aa'
CYAN='1ba5c0'
JADE='75bf51'
MODELS={
    'ts':dict(city='天水',line='有轨电车1号线',model='通号 伯约号',number='013',
        kind='tram',accent='b77823',head=7.45,mid=6.45,nose=2.43,
        consist='HMMMT',doors=2,headDoors=1,doorwidth=1.26,
        lengths=[7.45,6.45,4.4,6.45,7.45],doorsList=[1,2,0,2,1],
        bands=[(.987,BRASS),(1.535,GOLD),(1.568,'f3d490'),(2.929,INK),(3.09,SILVER)],
        door=INK,door_trim='d5a347',seatcolor='d87339',pole='8b5b37',
        start='景坤西郡三中',dest='分路口',
        via=['伏羲庙','兰天广场','五里铺','阳坡东','天水南站','天水机场'],
        sources=['https://thtz.crsc.cn/news/tsi_3842_8133_49606.html',
                 'https://www.hunan.gov.cn/hnyw/zwdt/201903/t20190325_5300340.html',
                 'https://www.china-emu.cn/UrbanRails/Line/620501/',
                 'https://www.sohu.com/a/257207868_669078'],
        note='五模块储能电车，上银下金的车身配龙须形灯带。选取延伸后的主线方向，模块长度与门位按游戏空间近似。'),
    'hs':dict(city='黄石',line='有轨电车1号线',model='中车株机 年年有余',number='0101',
        kind='tram',accent='0998b9',head=9.86,mid=8.435,nose=2.74,
        consist='HMMT',doors=2,headDoors=1,doorwidth=1.3,
        bands=[(.984,BLUE),(1.12,CYAN),(1.409,PEARL),(1.525,JADE),(1.591,CYAN),
               (2.928,INK),(3.09,PEARL)],door=INK,door_trim='65b3c7',
        seatcolor='94644d',pole='a0b6bd',start='黄石大道',dest='市民之家',
        via=['江家湾','未苏湾','黄石北站','磁湖路','黄石西站','奥体中心'],
        sources=['https://jtj.huangshi.gov.cn/zwgk/fdzdgknr/tzgg2/202512/t20251231_1295767.html',
                 'https://www.cnhubei.com/pcmedia/detail?account_id=746&id=1406046',
                 'https://www.china-emu.cn/Trains/UrbanRails/Model/M-686-T.html',
                 'https://www.china-emu.cn/UrbanRails/Line/420201/'],
        note='四模块储能电车。造型取材于磁湖锦鲤，圆润车头配蓝绿双带和巧克力色座椅。门位与单节长度按总长近似。')
}

# Station data: height, longitudinal retreat, roll radius, cabin half-beam.
_PROFILES={
 'ts':[(.48,.369,.59,1.32),(.557,.25,.593,1.37),(.771,.185,.606,1.399),
       (.962,.135,.58,1.42),(1.213,.098,.584,1.42),(1.42,.092,.565,1.42),
       (1.64,.116,.558,1.42),(1.78,.136,.552,1.42),(2.092,.204,.565,1.42),
       (2.477,.302,.584,1.42),(2.842,.424,.607,1.42),(3.09,.534,.631,1.42),
       (3.175,.581,.655,1.417),(3.322,.691,.665,1.38),(3.454,.819,.67,1.281),
       (3.54,.947,.657,1.116),(3.582,1.109,.621,.87),(3.608,1.275,.54,.51),
       (3.616,1.48,.37,0)],
 'hs':[(.492,.449,.708,1.274),(.568,.331,.742,1.312),(.685,.191,.744,1.385),
       (.869,.124,.744,1.405),(1.064,.098,.778,1.42),(1.306,.127,.79,1.42),
       (1.532,.189,.788,1.42),(1.79,.267,.796,1.42),(2.097,.375,.812,1.42),
       (2.387,.499,.835,1.42),(2.782,.697,.858,1.42),(3.09,.867,.82,1.42),
       (3.175,.926,.799,1.417),(3.322,1.052,.762,1.38),(3.454,1.211,.74,1.281),
       (3.54,1.353,.726,1.116),(3.582,1.487,.684,.87),(3.608,1.624,.56,.51),
       (3.616,1.786,.49,0)]
}

def desk(key):
    return (1.26 if key=='ts' else 1.32,0.)

def _stations(key):
    """Hermite half-stations, with zero tangent at changes of direction."""
    rows=_PROFILES[key]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        yield a
        if b[0]-a[0]<.055:continue
        mid=[(a[0]+b[0])*.5]
        for k in (1,2,3):
            def slope(n):
                x,y=rows[n:n+2]
                return (y[k]-x[k])/(y[0]-x[0])
            def tangent(n):
                if n in (0,len(rows)-1):return slope(i)
                f,g=slope(n-1),slope(n)
                return 2*f*g/(f+g) if f*g>0 else 0
            mid.append(.5*(a[k]+b[k])+.125*(b[0]-a[0])*(tangent(i)-tangent(i+1)))
        yield tuple(mid)
    yield rows[-1]

def _shell(m,key,rear,tip):
    rows=list(_stations(key))
    dragon=key=='ts'
    # Edges flatter on the dragon, more elliptical on the koi.
    curve=[(sin(i*pi/44),1-cos(i*pi/44)) for i in range(23)]
    if dragon:curve=[(w,v*(.61+.39*v)) for w,v in curve]
    def section(y):
        j=max(0,min(len(rows)-2,bisect_right(rows,(y,1e4))-1))
        a,b=rows[j:j+2]
        f=(y-a[0])/(b[0]-a[0])
        return tuple((1-f)*u+f*v for u,v in zip(a[1:],b[1:]))
    def surface(x,y,lift=0):
        off,radius,width=section(y)
        u=abs(x)/max(width,.001)
        i=max(0,min(len(curve)-2,bisect_right(curve,(u,2))-1))
        (a,p),(b,q)=curve[i:i+2]
        return x,y,tip-off-radius*(p+(q-p)*(u-a)/(b-a))+lift
    # In the straight section the cab side is a ruled wall. Split it at
    # the sliding window, mullions and seals so it is transparent both ways.
    def sidewall(sign,a,h,col):
        low=1.563 if dragon else 1.59
        steps=[a]+[y for y in (low,1.702,1.714,1.744,2.456,2.478,2.53,2.786,2.816,2.828,2.928) if a<y<h]+[h]
        for i,j in zip(steps,steps[1:]):
            y=.5*(i+j)
            def bounds(t):
                d,r,w=section(t)
                z=tip-d-r
                if not 1.702<y<2.828:return [rear,z]
                # Small radius on all corners, swept forward quarter light.
                f=min(t-1.702,2.828-t)
                k=max(0,.042-f)
                e=.042-(.042**2-k*k)**.5
                return [rear,rear+.109+e,rear+.625-e,rear+.68+e,z-.089-e,z]
            l,r=bounds(i),bounds(j)
            for k in range(len(l)-1):
                c=INK if low<y<2.928 else col
                pane=k in (1,3)
                if k==1 and 2.456<y<2.53:
                    c=INK if y>2.478 else '879ca6'
                    pane=False
                for inside in (False,True):
                    x0,x1=[sign*(section(t)[2]-(.009 if inside else 0)) for t in (i,j)]
                    pts=[(x0,i,l[k]),(x0,i,l[k+1]),(x1,j,r[k+1]),(x1,j,r[k])]
                    tint='7597a827' if inside else '22394b64'
                    lining='343f49' if c==INK else '727c82'
                    m.face(pts,tint if pane else lining if inside else c,
                           'glass' if pane else 'interior' if inside else 'body',
                           (-sign if inside else sign,0,0))
    for sign in (-1,1):
        prev=None
        for y,d,r,w in rows:
            row=[(sign*w*x,y,tip-d-r*z) for x,z in curve]+[(sign*w,y,rear)]
            if prev:
                col=('313941' if y<.6 else BRASS if dragon and y<.8 else GOLD if dragon and y<=1.64
                     else SILVER if dragon else BLUE if y<.87 else PEARL)
                wall=prev[0][1]>=1.06 and y<=3.09
                if wall:sidewall(sign,prev[0][1],y,col)
                for i in range(len(row)-1-int(wall)):
                    # At the crown both halves converge onto one ridge.
                    pts=[prev[i],prev[i+1],row[i+1]]
                    if i or w:pts.append(row[i])
                    m.face(pts,col,normal=(sign,.4,1))
            else:
                m.face(row+[(0,y,rear)],'313b43',normal=(0,-1,0))
            prev=row
    return surface,section

def front(m,key,b,tip):
    dragon=key=='ts'
    u=MODELS[key]
    from aperture import cut
    def face(points,color,d=.014,g='body'):
        m.face([at(x,y,d) for x,y in points],color,g,(0,0,1))
    def strip(samples,color,d=.016,g='body'):
        for x,y in zip(samples,samples[1:]):
            face([x[0],x[1],y[1],y[0]],color,d,g)
    def bar(x,y,w,h,txt,fg,bg,d=.035,g='body',font='bold'):
        m.label([at(x+w*i*.5,y+h*j*.5,d) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                txt,fg,bg,g,font)
    def span(rows,col,d,g='body'):
        for s in (-1,1):
            for (ay,aw),(by,bw) in zip(rows,rows[1:]):
                strip([((s*aw*f,ay),(s*bw*f,by)) for f in (sin(i*pi/24) for i in range(13))],col,d,g)
    # Two independent mask patterns and differently proportioned front screens.
    if dragon:
        outline=[(1.278,.425),(1.3,.655),(1.369,.853),(1.48,1.044),(1.615,1.193),
                 (1.827,1.23),(2.45,1.218),(2.861,1.172),(3.18,1.12),
                 (3.314,1.056),(3.393,.943),(3.435,.798)]
        sill,top=1.693,2.98
        def screen(y):return 1.089-.054*(y-sill)
    else:
        outline=[(1.239,.406),(1.295,.634),(1.414,.941),(1.553,1.147),
                 (1.732,1.216),(1.958,1.239),(2.355,1.208),(2.688,1.163),
                 (3.01,1.084),(3.191,.989),(3.313,.842),(3.381,.617),(3.401,.387)]
        sill,top=1.632,2.922
        def screen(y):return 1.124-.114*(y-sill)-.032*(y-sill)**2
    rim=[(.287,sill+.019),(.683,sill+.037),(.884,sill+.077),
          (screen(sill+.159)-.025,sill+.159),(screen(2.106)-.025,2.106),
          (screen(2.483)-.025,2.483),(screen(top-.12)-.025,top-.12),
          (screen(top)-.09,top-.048),(screen(top)-.196,top-.019)]
    opening=rim+[(-x,y) for x,y in reversed(rim)]
    with cut(m,b,opening,glaze=[PANE]):
        at,sect=_shell(m,key,b,tip)
        span(outline,INK,.016)
        for v,c,d in ((.035,'060d15',.023),(0,PANE,.031)):
            trim=[(sill-v,.309),(sill+.018-v,.708),(sill+.059-v,.913),
                  (sill+.141-v,screen(sill+.141)+v),(2.106,screen(2.106)+v),
                  (2.483,screen(2.483)+v),(2.78,screen(2.78)+v),
                  (top-.105,screen(top-.105)+v),(top-.027+v,screen(top)-.069+v),
                  (top+v,screen(top)-.181)]
            span(trim,c,d)
    # The return trim covers the exposed cut edge from inside the cab.
    for p,q in zip(opening,opening[1:]+opening[:1]):
        steps=max(1,int(abs(p[0]-q[0])/.105)+1)
        def lip(t):
            x,y=(v*(1-t)+w*t for v,w in zip(p,q))
            return at(x,y,.032),at(x*1.029,y+.031*(y-2.29),-.024)
        for k in range(steps):
            a1,a2=lip(k/steps)
            b1,b2=lip((k+1)/steps)
            m.face([a1,a2,b2,b1],'303a43','interior',(0,0,-1))
    # Retracted sunblind and roller. Both brackets follow the inner brow.
    axle=at(.746,top+.086,-.089)[2]
    m.rod((-.727,top+.066,axle),(.727,top+.066,axle),.037,
          '414d54','interior',n=12)
    m.box(-.701,top+.008,axle-.044,.701,top+.041,axle-.025,'26333b','interior')
    m.box(-.063,top-.01,axle-.052,.063,top+.023,axle-.019,'64737b','interior')
    for s in (-1,1):
        x=s*.741
        m.box(x-.022,top+.022,axle-.04,x+.022,top+.115,axle+.055,'303b42','interior')
        m.disc((x,top+.068,axle-.042),(0,0,-1),.011,'99a6ac','interior',n=6)
    # Backlit destination display, flush against the top mask.
    cy=top+.145
    span([(cy-.109,.55),(cy-.073,.61),(cy+.072,.61),(cy+.106,.55)],'080e12',.028)
    bar(0,cy,.922,.152,'1  '+u['dest'],'ffd45f' if dragon else 'ff9259','0b1217',.068,'light')
    # Articulated wiper and side mirrors.
    hand=-1 if dragon else 1
    blade=hand*.572
    for j in range(2):
        cx=hand*(.063+.057*j)
        m.rod(at(cx,sill-.059,.02),at(cx,sill-.059,.081),.025,'4c565b',n=9)
        m.rod(at(cx,sill-.059,.081),at(hand*(.54+.043*j),2.24,.101),.011,'0a1318',n=6)
        m.disc(at(cx,sill-.059,.084),(0,0,1),.013,'9dabad',n=6)
    m.rod(at(hand*.533,2.24,.102),at(hand*.594,2.24,.102),.023,'232b33')
    m.disc(at(blade,2.24,.129),(0,0,1),.011,'9fa9ac',n=8)
    # Both pressure yokes bend around the curved screen.
    for y,z in zip([1.816,2.063,2.32,2.57],[2.063,2.32,2.57,2.69]):
        m.rod(at(blade,y,.053),at(blade,z,.053),.014,'111a21',n=6)
    for h in (2.012,2.468):
        m.rod(at(blade,2.24,.102),at(blade,h,.057),.012,'36434c',n=6)
    for s in (-1,1):
        if dragon:
            # Dragon whiskers, split gold brows, vertical lamp returns.
            def whisk(t):return .072+t*1.232,1.376+.087*t+.05*t*t+.398*t**5
            for l,h,c,d,g in [(-.061,.082,INK,.023,'body'),(-.038,.05,'d3c2a4',.033,'body'),
                              (-.009,.031,'fff6cf',.041,'headlight')]:
                strip([((s*x,y+l),(s*x,y+h)) for x,y in [whisk(j/28) for j in range(29)]],c,d,g)
            line=[(1.07,2.91),(1.085,3.105),(1.116,3.219),(1.175,3.301),
                  (1.268,3.333),(1.322,3.328)]
            strip([((s*x,y),(s*(x+.048-.008*i),y-.012)) for i,(x,y) in enumerate(line)],GOLD,.031)
            lamps=[(.977,1.191,.105),(1.17,1.294,.082)]
            points=[(.766,1.089),(.812,1.186),(1.034,1.348),(1.254,1.457),
                    (1.281,1.33),(1.219,1.189),(.975,1.055),(.844,1.043)]
            face([(s*x,y) for x,y in points],INK,.022)
        else:
            # Suspended blue rim, white pearl chin and green fish-tail flash.
            def flow(t):return 1.312*t,1.217+.305*t*t+.272*t**4
            for l,h,c,d in [(-.108,.051,BLUE,.026),(-.054,.012,CYAN,.032),(-.012,.01,'a2def1',.039)]:
                strip([((s*x,y+l),(s*x,y+h)) for x,y in [flow(j/28) for j in range(29)]],c,d)
            strip([((s*(1.04+.213*t),1.426+.21*t),(s*(1.04+.295*t),1.424+.142*t))
                   for t in (0,.3,.6,.86,1)],JADE,.047)
            lamps=[(.904,1.116,.094),(1.094,1.23,.073)]
            points=[(.693,1.08),(.753,1.168),(.925,1.258),(1.203,1.398),
                    (1.18,1.223),(1.094,1.103),(.879,.988),(.739,.981)]
            face([(s*x,y) for x,y in points],INK,.025)
            strip([((s*x,y),(s*x,y+.034)) for x,y in ((.746,1.005),(.883,.979),(1.04,1.051),(1.154,1.134))],
                   'ddffff',.052,'headlight')
            strip([((s*x,y),(s*x,y+.105)) for x,y in ((0,.723),(.48,.753),(.811,.823),(1.023,.919),(1.226,1.067))],
                  JADE,.029)
        for j,(x,y,r) in enumerate(lamps):
            # Chamfered reflector cup. Keep each circular row attached to the
            # curved face, with the lens centre bowed out very slightly.
            def lens(f,d):
                return [at(s*(x+r*f*cos(i*pi/10)),y+r*f*sin(i*pi/10),d) for i in range(20)]
            outer=lens(1.15,.027)
            for f,d,col in [(1.08,.047,'57636b'),(.93,.055,'c5d2d1'),
                            (.79,.046,'1f2d3b'),(.65,.059,'b87b75' if j else '94a99e')]:
                inner=lens(f,d)
                for k in range(20):
                    m.face([outer[k-1],inner[k-1],inner[k],outer[k]],col,normal=(0,0,1))
                outer=inner
            # Unlit lens beneath the direction-dependent emissive surface.
            m.face(lens(.67,.049),'702b36' if j else '526370',normal=(0,0,1))
            centre=at(s*x,y,.068)
            for k in range(20):
                m.face([outer[k-1],centre,outer[k]],'ff3448' if j else 'fff7e1',
                        'taillight' if j else 'headlight',(0,0,1))
        # Smooth over the transition from front mask to side windows.
        def sidepane(poly,c,d):
            m.face([(s*(1.42+d),y,b+z) for z,y in poly],c,normal=(s,0,0))
        def edge(y):
            v,r,w=sect(y)
            return tip-r-v-b
        for a,h,c in ((.983,1.125,CYAN),(1.408,1.528,JADE),(1.528,1.599,CYAN)) if not dragon else ((1.527,1.569,'f3d490'),):
            sidepane([(0,a),(0,h),(edge(h),h),(edge(a),a)],c,.003)
        for y in (1.,1.053):
            sidepane([(.215,y),(.215,y+.021),(.655,y+.021),(.655,y)],'79542a' if dragon else '157a91',.012)
        m.label(side(s,b+.469,1.274,.519,.13,1.432),'CRSC' if dragon else u['number'],INK,GOLD if dragon else PEARL,font='din')
        # Cantilever anchored to the solid lintel, above the sliding pane.
        m.rod((1.407*s,2.874,b+.886),(1.47*s,2.866,b+1.18),.028,INK)
        m.rod((1.47*s,2.868,b+1.18),(1.47*s,2.783,b+1.18),.021,'45535b')
        def pod(f,z):
            return [(s*(1.463+f*(.023*a+.012*cos(t))),
                     2.669+f*(.128*h+.028*sin(t)),b+z)
                    for j,(a,h) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                    for t in ((j+k/3)*pi/2 for k in range(4))]
        shell=pod(.81,1.108)
        m.face(shell,'6d8998',normal=(0,0,-1))
        for f,z,c in [(1,1.128,'283841'),(1,1.207,INK),(.74,1.265,'303943')]:
            profile=pod(f,z)
            for j in range(len(profile)):
                x,y,_=profile[j]
                m.face([shell[j-1],shell[j],profile[j],profile[j-1]],c,
                       normal=((x-s*1.463)*4,y-2.669,z-1.18))
            shell=profile
        m.face(shell,INK,normal=(0,0,1))
    # Nose service cover and recessed tow port.
    y=1.108 if dragon else .983
    bar(0,y,.37,.093,u['number'],'492e19' if dragon else BLUE,GOLD if dragon else PEARL,.009,font='din')
    span([(.606,.214),(.634,.295),(.753,.295),(.789,.214)],INK,.018)
    span([(.645,.186),(.747,.186)],'4a5054',.03)
    for s in (-1,1):
        m.disc(at(s*.157,.697,.043),(0,0,1),.024,'9ea8ae')
        m.disc(at(s*.157,.697,.045),(0,0,1),.011,'39434d',n=6)
    span([(.671,.095),(.693,.115),(.716,.095)],'202831',.035)
    span([(.688,.082),(.699,.082)],'798990',.039)

def decorate(m,key,s,lo,hi,cab):
    span=hi-lo
    if span<.35:return
    def ribbon(t):
        q=sin(pi*t)**2
        if key=='ts':
            return [1.533-.126*q,1.565-.094*q,1.569-.002*q]
        return [1.406-.306*q,1.523-.224*q,1.591-.112*q]
    def row(t):
        return [(s*1.425,y,lo+t*span) for y in [1.075]+ribbon(t)+[1.621]]
    for i in range(20):
        a,b=row(i/20),row((i+1)/20)
        for j,col in enumerate((GOLD,'f3d490',BRASS,INK) if key=='ts' else (PEARL,JADE,CYAN,INK)):
            m.face([a[j],a[j+1],b[j+1],b[j]],col,normal=(s,0,0))
    if span>1.48:
        if key=='ts':
            m.label(side(s,(lo+hi)/2,1.224,1.14,.177,1.431),'天水有轨电车','55391e',GOLD,font='serif')
        else:
            m.label(side(s,(lo+hi)/2,1.253,.956,.129,1.432),'黄石有轨电车','143848',JADE)
