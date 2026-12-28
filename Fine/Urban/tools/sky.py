"""Cab and body decoration for three suspended two-car demonstrators / services.

The sight lines through the first row are real: there are no opaque polygons
behind the windscreen. Dimensions of the two experimental vehicles are
approximations. The ends of their test tracks are shown in lieu of stops.
"""
from math import sin, cos, pi
from bisect import bisect_right
from coaches import side
from functools import lru_cache
INK='121c29'
NIGHT='1b2a39'
SILVER='c6d0da'
BLUE='1077ce'
NAVY='194487'
ICE='66e4fa'
WHITE='f2f4f2'
ROSE='eb2234'
RED='c9102c'
DARKRED='980a24'
CREAM='f7f5e9'
BLACK='1a1c24'
GOLD='ffca69'
METAL='929da4'
RUBBER='080f19'
MODELS={
    'whsky':dict(
        city='武汉',line='光谷空轨旅游线',model='光谷光子号',number='0101',
        kind='sky',head=12.,mid=11.,nose=2.35,consist='HT',doors=2,headDoors=2,doorwidth=1.34,
        accent='097cc9',bands=[(1.073,NAVY),(1.25,BLUE),(1.29,ICE),(1.54,SILVER),
                        (2.921,INK),(2.978,BLUE),(3.09,SILVER)],
        seatcolor='7cc8f2',pole='a3bbc4',door=INK,door_trim='1486df',
        start='九峰山',dest='龙泉山',via=['高新大道','高新二路','高新四路','综保区'],
        sources=['https://www.wehdz.gov.cn/2022/ztzl_75799/gggzh/kgjj/',
                 'https://jtj.wuhan.gov.cn/jtzx/zwdt/202302/t20230207_2147620.shtml',
                 'https://epaper.qingdaonews.com/qdzb/resfile/2023-05-16/A02/A02.pdf'],
        note='两辆编组的悬挂式单轨。蓝银车体配折线灯带，大面积玻璃前窗和侧窗适合空中观景。'),
    'red':dict(
        city='赣州',line='兴国红轨试验线',model='兴国号 · 永磁磁浮',number='XG01',demo=True,
        kind='sky',head=10.,mid=9.,nose=2.14,consist='HT',doors=1,headDoors=1,doorwidth=1.32,
        accent=RED,bands=[(1.184,RED),(1.314,ROSE),(1.605,WHITE),(2.888,'262531'),(3.09,RED)],
        seatcolor='eabe97',pole='a39d91',door='bands',door_trim=RED,
        start='永丰站',dest='静调库',via=[],
        sources=['https://dpc.ganzhou.gov.cn/gzsfgw/fgwzyzqszjj/202208/e9f44553125149eaa26f0f3ea013f182.shtml',
                 'https://www.crecg.com/web/xwzx61/zfgsdt39/2025021110092163915/index.html',
                 'https://www.wuhan.gov.cn/sy/whyw/202112/t20211218_1876121.shtml'],
        note='江西兴国悬挂式永磁磁浮试验车，红白涂装与星群图案。按试验段两端标注，车长和门位近似，游戏中共用空轨梁。'),
    'cdsky':dict(
        city='成都',line='双流空铁试验线',model='熊猫空铁',number='KT01',demo=True,
        kind='sky',head=9.,mid=8.8,nose=2.02,consist='HT',doors=1,headDoors=1,doorwidth=1.25,
        accent='297969',bands=[(1.031,BLACK),(1.61,WHITE),(2.89,BLACK),(3.09,WHITE)],
        seatcolor='668385',pole='4b595b',door=BLACK,
        start='试验站',dest='静调库',via=[],
        sources=['https://news.cnr.cn/native/city/20170327/t20170327_523679661.shtml',
                 'https://www.kankanews.com/detail/ZGwkDWzYn2x',
                 'https://www.cdrx.net/cdrx/news/2016/12/9/65422_1.shtml'],
        note='成都双流新能源悬挂式空铁试验车，灵感来自早期熊猫造型与山水涂装。两端为试验设施示意，车长和门位近似。')
}

# Height, fore-aft inset from coupler plane, side corner depth. Each nose
# has its own side elevation. The black area is pierced by a genuine window.
ELEVATION={
    'whsky':[(.627,.541,.765),(.769,.365,.773),(.886,.264,.705),(.91,.247,.704),
             (1.099,.163,.695),(1.301,.139,.669),(1.52,.155,.659),
             (1.734,.179,.661),(2.09,.273,.665),(2.47,.392,.678),
             (2.87,.562,.678),(3.09,.679,.701),(3.322,.842,.713),
             (3.497,1.018,.718),(3.616,1.446,.705)],
    'red':[(.627,.395,.526),(.801,.214,.509),(.91,.176,.498),
           (1.27,.152,.497),(1.575,.155,.501),(1.79,.171,.51),
           (2.02,.198,.531),(2.48,.276,.534),(2.891,.366,.551),
           (3.09,.429,.575),(3.322,.561,.589),(3.47,.698,.595),(3.616,1.09,.621)],
    'cdsky':[(.627,.501,.629),(.767,.252,.652),(.91,.185,.649),(1.104,.143,.628),
             (1.403,.147,.611),(1.706,.189,.604),(2.18,.302,.586),
             (2.586,.463,.618),(2.854,.599,.649),(3.09,.719,.668),
             (3.322,.892,.669),(3.513,1.083,.656),(3.616,1.354,.591)]}

WIDTH=[(.627,1.076),(.721,1.27),(.823,1.38),(.91,1.42),(3.09,1.42),(3.175,1.417),
       (3.322,1.38),(3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
# y, half-width of actual aperture through the mask
PANE={
    'whsky':[(1.52,.628),(1.69,.918),(1.793,.967),(2.708,1.073),(2.794,1.049),(2.883,.898)],
    'red':[(1.763,.731),(1.811,.874),(1.902,.914),(2.72,.939),(2.809,.882),(2.839,.765)],
    'cdsky':[(1.855,.655),(1.894,.779),(2.019,.868),(2.533,.921),(2.684,.862),(2.762,.67)]}

# Run the paint break under the lamp bands. Moving the dark mask with the
# glass edge would leave an abrupt corner where the two surfaces separate.
MASK={
    'whsky':[(1.046,.48),(1.29,.91),(1.557,1.183),(2.62,1.253),(2.89,1.137),
             (3.145,1.013),(3.318,.814),(3.405,.725)],
    'red':[(1.557,.986),(1.79,1.083),(2.71,1.146),(3.027,1.066),(3.272,.888)],
    'cdsky':[(1.66,.866),(1.755,.961),(1.924,1.043),(2.54,1.078),
             (2.784,1.048),(3.051,.913)]}

def desk(key):
    """Offset from saloon bulkhead, and lateral sight line for the MTR driver."""
    return {'whsky':1.18,'red':1.09,'cdsky':.965}[key],0.

def _slopes(rows,k):
    # Shape preserving cubic tangents. The crown rolls over without a kink
    # and the windscreen widens to its maximum with a horizontal tangent.
    h=[b[0]-a[0] for a,b in zip(rows,rows[1:])]
    v=[(b[k]-a[k])/d for a,b,d in zip(rows,rows[1:],h)]
    def end(h,H,d,D):
        t=((2*h+H)*d-h*D)/(h+H)
        if t*d<=0:return 0.
        return max(-3*abs(d),min(t,3*abs(d)))
    result=[end(h[0],h[1],v[0],v[1])]
    for d,D,l,L in zip(v,v[1:],h,h[1:]):
        result.append(0. if d*D<=0 else 3*(l+L)/((l+2*L)/d+(L+2*l)/D))
    result.append(end(h[-1],h[-2],v[-1],v[-2]))
    return result

_SLOPES={(id(p),k):_slopes(p,k)
         for p in [*ELEVATION.values(),*PANE.values(),*MASK.values(),WIDTH] for k in range(1,len(p[0]))}

def interp(rows,y,k=1):
    i=max(0,min(len(rows)-2,bisect_right(rows,(y,1e9))-1))
    a,b=rows[i:i+2]
    h=b[0]-a[0]
    t=max(0.,min(1.,(y-a[0])/h))
    da,db=_SLOPES[id(rows),k][i:i+2]
    return a[k]+(b[k]-a[k])*t*t*(3-2*t)+h*t*(1-t)*(da*(1-t)-db*t)

def _strip(m,F,path,width,lift,col,g='body'):
    """Follow the mask rails with a band of constant optical width."""
    for a,b in zip(path,path[1:]):
        x,y=a
        X,Y=b
        dx,dy=X-x,Y-y
        d=width*.5/(dx*dx+dy*dy)**.5
        m.face([F(x+dy*d,y-dx*d,lift),F(X+dy*d,Y-dx*d,lift),
                F(X-dy*d,Y+dx*d,lift),F(x-dy*d,y+dx*d,lift)],col,g,(0,0,1))

def _crown_lamp(m,F,x,y,rx,ry,lift,light,stage,slope=0):
    """A flared collar, black lens retainer and domed projector."""
    n=20
    def ring(size,depth):
        return [F(x+size*(rx*cos(i*2*pi/n)+slope*sin(i*2*pi/n)),y+size*ry*sin(i*2*pi/n),lift+depth)
                for i in range(n)]
    A=ring(1.,0)
    for r,d,c in [(.97,.009,'373f49'),(.83,.015,'dce3e7'),(.76,.014,'8d9ba7'),(.67,.008,RUBBER),(.58,.01,'426278')]:
        B=ring(r,d)
        for i in range(n):
            m.face([A[i-1],A[i],B[i],B[i-1]],c,'body',(0,0,1))
        A=B
    m.face(A,'8ca2ab',normal=(0,0,1))
    axis=F(x,y,lift+.025)
    for i in range(n):
        m.face([A[i-1],A[i],axis],light,stage,(0,0,1))
    # A small crescent of the reflector remains visible when the lamp is off.
    _strip(m,F,[(x+rx*t,y+ry*h) for t,h in [(-.33,.27),(-.12,.43),(.10,.44),(.27,.33)]],
           ry*.106,lift+.028,'e1ecf0')

def shell(m,key,b,tip):
    pf=ELEVATION[key]
    window=PANE[key]
    low=window[0][0]
    high=window[-1][0]
    flat=.075 if key=='whsky' else .091 if key=='cdsky' else .045
    @lru_cache(maxsize=2048)
    def F(x,y,d=0):
        width=interp(WIDTH,y)
        f=abs(x)/(width or 1)
        return (x,y,tip-interp(pf,y)-interp(pf,y,2)*(flat*f*f+(.992-flat)*f**9)+d)
    def corner(y):
        return F(interp(WIDTH,y),y)[2]
    def mask(y):
        return interp(window,min(high,max(low,y)))
    def joint(y):
        # Match the straight roof chords of the adjoining saloon at z=b.
        i=max(0,min(len(WIDTH)-2,bisect_right(WIDTH,(y,1e9))-1))
        (lo,x),(hi,X)=WIDTH[i:i+2]
        return x+(X-x)*(y-lo)/(hi-lo)
    seams=[.91,1.046,1.115,1.326,1.557,1.66,2.826,2.89,3.051,3.272,3.405]
    levels=sorted(set([y[0] for arr in [pf,WIDTH,window] for y in arr]+seams))
    # The flat windscreen needs few subdivisions. Spend the extra rings on
    # the crown, the lower bumper return and the curved window corners.
    cuts=[(lo+hi)*.5 for lo,hi in zip(levels,levels[1:])
          if (lo<.91 or hi>3.09 or low<=lo<low+.223 or hi>=high-.12 and hi<=high)
          and hi-lo>.044]
    levels=sorted(levels+cuts)
    # The V-shaped Wuhan light band draws the seams quickly outboard here.
    # Shorter spans keep the small corner facets from twisting in that bend.
    if key=='whsky':
        levels=sorted(set(levels+[1.072,1.144,1.179,1.208,1.247,1.278,1.355,1.405,1.458]))
    nwind=5
    nside=17
    for s in [-1,1]:
        for y,Y in zip(levels,levels[1:]):
            a=(y+Y)/2
            glazed=low<a<high
            if key=='whsky':
                mid=NAVY if a<.91 else BLUE if a<1.046 else INK if a<3.405 else SILVER
                edge=NAVY if a<1.046 else BLUE if a<1.557 else SILVER
                pane='23476162'
            elif key=='red':
                mid=DARKRED if a<.91 else RED if a<1.557 else INK if a<3.272 else RED
                edge=RED if a>.91 else DARKRED
                pane='23405060'
            else:
                mid=BLACK if a<.91 or 1.66<a<3.051 else WHITE
                edge=BLACK if a<.91 else WHITE
                pane='22405363'
            def row(h):
                w=interp(WIDTH,h)
                border=min(w*.89,interp(MASK[key],h))
                u=min(mask(h),border-.079*w)
                steps=[0,.258*u,.507*u,.719*u,.887*u,u]
                steps.extend(u+(border-u)*t for t in (.104,.328,.562,.789,1.))
                steps.extend(border+(w-border)*t for t in (.213,.397,.564,.708,.824,.922,1.))
                return [F(s*x,h) for x in steps]+[(s*joint(h),h,b)]
            lower,upper=row(y),row(Y)
            for n in range(len(lower)-1):
                poly=[lower[n],lower[n+1],upper[n+1],upper[n]]
                normal=(s*.6, -.44 if a<.91 else .64 if a>3.09 else 0, 1 if n<nside else .05)
                inner=tuple(-d for d in normal)
                # An inset inner skin keeps the reverse surface out of the
                # exterior depth buffer when shaders use two-sided triangles.
                lining=[(.979*x,2.055+.982*(h-2.055),b+.982*(z-b)) for x,h,z in poly]
                wind=glazed and n<nwind
                sidewindow=n==nside and 1.66<a<2.826
                if wind or sidewindow:
                    m.face(poly,'1c344f91' if wind and a>high-.097 else pane,'glass',normal)
                    m.face(lining,'7aa3b01d','glass',inner)
                else:
                    paint=mid if n<nwind+5 else edge
                    if n==nwind and glazed:paint=RUBBER
                    if key=='whsky' and n>=nside-2 and 1.557<a<2.89:paint=INK
                    if key=='red' and n==nside and 1.326<a<1.557:paint=WHITE
                    m.face(poly,paint,normal=normal)
                    m.face(lining,NIGHT if a<1.735 or n<=nwind+1 else '536779','interior',inner)
        for h in [low,high]:
            for i in range(5):
                x=s*mask(h)*i/5
                X=s*mask(h)*(i+1)/5
                m.rod(F(x,h,.004),F(X,h,.004),.016,RUBBER,n=6)
        edgepts=[(s*mask(y),y) for y in levels if low<=y<=high]
        _strip(m,F,edgepts,.033,.011,RUBBER)
        _strip(m,F,[(x+s*.012,h) for x,h in edgepts],.005,.016,'485868')
        # Two rows of ceramic frit along the inner upper edge, drawn as a
        # narrow darkening gradient above normal eye level.
        for y0,y1,shade in [(high-.063,high-.029,'080e162f'),(high-.029,high-.008,'080e1659')]:
            for i in range(8):
                def pt(t,h):
                    p=F(s*mask(h)*t,h,.004)
                    return p
                m.face([pt(i/8,y0),pt((i+1)/8,y0),pt((i+1)/8,y1),pt(i/8,y1)],shade,'glass',(0,0,1))
        # A triangular side light between the cab frame and rake of the screen.
        for h in (1.66,2.826):
            m.rod((s*1.411,h,b),(s*1.411,h,corner(h)),.024,INK,n=6)
        m.box(1.386*s,1.668,b,1.424*s,2.829,b+.048,INK)
        for a,c in [(1.661,1.92),(1.92,2.30),(2.30,2.588),(2.588,2.833)]:
            m.rod((1.413*s,a,corner(a)),(1.413*s,c,corner(c)),.024,RUBBER,n=8)
        m.rod((s*1.403,1.663,b+.101),(s*1.403,2.83,b+.101),.021,'3c515c',n=6)
        # A side safety railing leaves the central driving position clear.
        m.rod((s*1.232,1.789,b),(s*1.193,1.789,corner(1.8)-.056),.024,METAL,'interior',7)
    y=.627
    ring=[(1.076,y,b)]+[F(1.076*j/20,y) for j in range(20,-21,-1)]+[(-1.076,y,b)]
    m.face(ring,'434d59',normal=(0,-1,0))
    m.box(-1.271,.933,b,1.271,.996,tip-.774,'6c7d86','interior')
    # Tall front viewing windows leave the side posts, cable channels and
    # narrow sun-blind housing visible from the operator's eye position.
    for s in (-1,1):
        x=1.248*s
        m.box(x-.023,1.037,b+.062,x+.023,2.881,b+.108,'43535f','interior')
        for h in (1.296,1.754,2.634):
            m.rod((x,h,b+.089),(s*1.382,h,b+.09),.013,'b5c3ce','interior',6)
        m.box(s*1.07,1.051,b+.11,s*1.289,1.223,b+.464,'515d65','interior')
        for j in range(5):
            m.box(1.066*s,1.103+.024*j,b+.153,1.07*s,1.114+.024*j,b+.425,'1c2933','interior')
    z=max(b+.12,F(.76,high+.056)[2]-.197)
    m.box(-.817,high+.044,z-.037,.817,high+.11,z+.051,NIGHT,'interior')
    m.rod((-.803,high+.047,z-.029),(.803,high+.047,z-.029),.021,'70838a','interior',10)
    for x in (-.699,0,.699):
        m.box(x-.029,high+.039,z-.047,x+.029,high+.118,z+.062,'45525a','interior')
    return F,corner

def face_details(m,key,F):
    def panel(x,y,w,h,text,fg,bg,g='body',d=.035,font='bold'):
        m.label([F(x+i*w*.5,y+j*h*.5,d) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],text,fg,bg,g,font)
    def dot(s,x,y,rx,ry,col,d=.028,g='body',tilt=0):
        def point(theta):
            return F(s*(x+rx*cos(theta)+tilt*sin(theta)),y+ry*sin(theta),d)
        ctr=F(s*x,y,d)
        count=28 if rx>.11 else 20
        for k in range(count):
            m.face([ctr,point(2*pi*k/count),point(2*pi*(k+1)/count)],col,g,(0,0,1))
    def swathe(s,coords,c,d=.023,g='body'):
        for (x,y,w),(X,Y,W) in zip(coords,coords[1:]):
            for j in range(4):
                def p(t,i):
                    return F(s*(x+(X-x)*t+i*(w+(W-w)*t)),y+(Y-y)*t,d)
                strips=5 if max(x+w,X+W)>1.1 else 1
                for k in range(strips):
                    a,b=k/strips,(k+1)/strips
                    m.face([p(j/4,a),p((j+1)/4,a),p((j+1)/4,b),p(j/4,b)],c,g,(0,0,1))
    if key=='whsky':
        panel(0,3.067,1.019,.155,'光谷光子号','b9f5ff',RUBBER,'light')
        panel(0,1.242,.475,.11,'0101',SILVER,INK,font='din')
    elif key=='red':
        panel(0,3.034,.96,.175,'永磁磁浮',GOLD,RUBBER,'light')
        panel(0,1.347,.699,.19,'兴国号',GOLD,RED)
        panel(0,1.143,.378,.089,'XG01',WHITE,RED,font='din')
    else:
        panel(0,2.92,.929,.154,'双流空铁','d6ffd8',RUBBER,'light')
        dot(1,0,1.406,.167,.097,BLACK)
        dot(1,.046,1.444,.04,.016,METAL,.036)
    for s in (-1,1):
        if key=='whsky':
            # Chip-inspired angular mask, chamfered blue flanks and cyan LEDs.
            swathe(s,[(.285,1.049,.62),(.783,1.296,.255),(1.137,1.609,.153),
                      (1.232,2.697,.082),(1.075,2.932,.215),(.947,3.14,.233),
                      (.871,3.302,.181)],BLUE,.033)
            swathe(s,[(0,1.058,.364),(.614,1.283,.119),(.944,1.508,.132),
                      (1.078,1.637,.088),(1.172,2.112,.062),(1.217,2.666,.045),
                      (1.089,2.896,.047)],ICE,.052,'light')
            swathe(s,[(.438,1.147,.205),(.798,1.349,.153),(1.019,1.529,.12),
                      (1.126,1.644,.073)],'effaff',.061,'headlight')
            swathe(s,[(1.098,2.901,.066),(.949,3.09,.051),(.681,3.311,.082)],'d6e4ee',.057)
            swathe(s,[(.614,1.201,.162),(.973,1.451,.119),(1.111,1.596,.08)],'f42d4f',.067,'taillight')
            dot(s,.915,1.46,.072,.055,RUBBER,.076,tilt=.038)
            _crown_lamp(m,F,s*.915,1.46,.066,.046,.08,'fffce6','headlight',s*.035)
            swathe(s,[(.011,1.375,.052),(.149,1.429,.041),(.18,1.476,.008)],BLUE,.035)
            swathe(s,[(0,1.394,.021),(.111,1.455,.03),(.131,1.478,.006)],ICE,.037)
        elif key=='red':
            swathe(s,[(.733,1.172,.205),(.764,1.297,.342),(.954,1.55,.242),
                      (1.035,1.807,.191),(1.12,2.714,.116),(1.04,3.027,.086),(.853,3.271,.091)],WHITE,.036)
            swathe(s,[(.843,1.195,.153),(.896,1.402,.247),(1.024,1.589,.271),
                      (1.133,1.803,.223),(1.251,1.945,.093)],DARKRED,.047)
            for j in range(2):
                x=.912+.149*j
                y=1.384+.119*j
                dot(s,x,y,.119,.118,INK,.061)
                _crown_lamp(m,F,s*x,y,.097,.097,.067,'ffeab9' if j==0 else 'fa3144',
                            'headlight' if j==0 else 'taillight')
            swathe(s,[(.099,1.025,.185),(.483,1.104,.129),(.687,1.208,.061)],GOLD,.025)
        else:
            # Giant panda eye patches with concentric lamps and dark rounded ears.
            dot(s,.879,1.53,.251,.338,BLACK,.044,tilt=-.092)
            dot(s,.841,1.521,.131,.126,'535564',.058)
            _crown_lamp(m,F,s*.841,1.521,.102,.099,.064,'f7f7db','headlight')
            dot(s,.911,1.318,.043,.041,'f63848',.077,'taillight')
            dot(s,1.079,3.074,.198,.207,BLACK,.044,tilt=-.074)
            dot(s,1.034,3.044,.111,.104,'302f38',.053,tilt=-.03)
            for j in range(8):
                def at(t):
                    return F(s*t*.362,1.355-.115*sin(pi*t*.856),.035)
                m.rod(at(j/8),at((j+1)/8),.016,BLACK,n=6)
    # Two links mount to the sill, each following the curvature of the glass.
    low=PANE[key][0][0]
    y=low-.038
    for i in (0,1):
        x=.066+i*.072
        m.rod(F(x,y,.008),F(x,y,.062),.032,'303740',n=10)
        m.rod(F(x,y,.063),F(x,y,.086),.022,'6f7883',n=6)
        m.disc(F(x,y,.088),(0,0,1),.012,RUBBER,n=8)
        # Pivot, shoulder, carriage and edge of the articulated squeegee.
        chain=[F(x,y,.073),F(x+.282,(y+2.24)*.5,.076),F(.613+i*.039,2.24,.078)]
        for l,r in zip(chain,chain[1:]):m.rod(l,r,.011,RUBBER,n=6)
    for a,b in [(1.913,2.085),(2.085,2.24),(2.24,2.411),(2.411,2.623)]:
        m.rod(F(.632,a,.061),F(.632,b,.061),.013,INK,n=6)
        m.rod(F(.632,a,.046),F(.632,b,.046),.007,'394650',n=5)
    m.rod(F(.632,2.183,.065),F(.632,2.287,.065),.023,'354453',n=8)
    # Narrow service-cover relief in the lower valance.
    lower=.808 if key=='whsky' else .785
    line=[(-.378,lower),(-.389,lower-.023),(-.389,lower-.08),(-.364,lower-.1),
          (.365,lower-.1),(.388,lower-.08),(.388,lower-.023),(.371,lower),(-.378,lower)]
    _strip(m,F,line,.009,.012,'202837')
    for s in (-1,1):
        m.disc(F(s*.32,lower-.053,.011),(0,-.36,1),.014,'818b94',n=9)

def cab_sides(m,key,b,corner):
    for s in (-1,1):
        def p(t,y,dx=.007):
            return (s*(1.42+dx),y,b+t*(corner(y)-b))
        def poly(xy,c,dx=.007):
            m.face([p(t,y,dx) for t,y in xy],c,normal=(s,0,0))
        if key=='whsky':
            for row,col in enumerate([NAVY,BLUE,ICE,SILVER]):
                def band(t,j):
                    return [1.,1.073+.51*t*t,1.25+.343*t*t,1.29+.33*t*t,1.651][j]
                for j in range(12):
                    t,u=j/12,(j+1)/12
                    poly([(t,band(t,row)),(u,band(u,row)),(u,band(u,row+1)),(t,band(t,row+1))],col)
            poly([(0,2.924),(0,2.978),(.72,3.082),(1,3.08),(1,3.019)],BLUE)
        elif key=='red':
            poly([(0,1.314),(0,1.605),(1,1.417),(1,1.299)],WHITE)
            # 28 stars on each cab side, grouped in four slightly offset rows.
            for j in range(4):
                for i in range(7):
                    x=.101+i*.118+.021*(j%2)
                    h=.982+j*.077+.042*x*x
                    def star(a):
                        angle=pi*(a*.2-.5)
                        radius=(.032 if a%2==0 else .013)*(.643+.357*x)
                        return p(x+radius*cos(angle),h-radius*sin(angle),.017)
                    for k in range(10):
                        m.face([p(x,h,.017),star(k),star(k+1)],GOLD,normal=(s,0,0))
        else:
            poly([(0,1.603),(.29,1.652),(.922,1.596),(1,1.25),(1,1.652),(0,1.652)],BLACK)
        m.box(1.367*s,1.045,b,1.426*s,1.59,b+.024,METAL)
        for i in range(3):
            z=b+.146+i*.086
            m.box(s*1.414,2.951,z,s*1.43,3.028,z+.046,INK)

def decorate(m,key,s,lo,hi,cab):
    span=hi-lo
    if span<.26:return
    center=(lo+hi)*.5
    def panel(pts,color,x=1.426):
        m.face([(s*x,y,z) for z,y in pts],color,normal=(s,0,0))
    def label(cy,w,h,txt,fg,bg):
        m.label(side(s,center,cy,w,h,1.438),txt,fg,bg)
    if key=='whsky':
        for c,start,end in [(NAVY,.977,1.067),(BLUE,1.067,1.252),(ICE,1.252,1.295),(SILVER,1.295,1.541)]:
            def knot(z,h):
                return lo+z*span,h+(h-.977)*.234*sin(pi*z)**2
            for j in range(24):
                a=j/24
                b=(j+1)/24
                panel([knot(a,start),knot(a,end),knot(b,end),knot(b,start)],c)
        if span>3.1:label(1.442,1.224,.153,'光谷光子号',NAVY,SILVER)
    elif key=='red':
        for j in range(12):
            a,b=j/12,(j+1)/12
            def loc(t,v):
                return lo+t*span,1.184+.105*sin(pi*t)+v
            panel([loc(a,-.02),loc(a,.12),loc(b,.12),loc(b,-.02)],ROSE)
            panel([loc(a,.116),loc(a,.127),loc(b,.127),loc(b,.116)],GOLD,1.428)
        if span>1.96:label(1.503,.786,.141,'兴国号',RED,WHITE)
    else:
        # Layered karst hills, bamboo green and mist blue. The panda's
        # face and limbs are built from geometry rather than an image.
        for level,c in enumerate(['b6d9cf','72b2a9','438478']):
            for j in range(40):
                def hill(k):
                    t=k/40
                    y=1.349-level*.097+.076*sin(13*t+level)+.049*cos(27*t-.48*level)
                    return lo+t*span,y
                panel([(hill(j)[0],1.034),hill(j),hill(j+1),(hill(j+1)[0],1.034)],c,1.426+level*.002)
        if span<.87:return
        def disk(u,y,w,h,c,k):
            panel([(center+u+w*cos(i*pi/12),y+h*sin(i*pi/12)) for i in range(24)],c,1.43+.002*k)
        for sign in [-1,1]:
            disk(.136*sign,1.532,.055,.057,BLACK,1)
            disk(.122*sign,1.211,.075,.086,BLACK,1)
        disk(0,1.27,.141,.116,WHITE,2)
        disk(0,1.421,.181,.146,BLACK,2)
        disk(0,1.421,.174,.14,WHITE,3)
        for sign in [-1,1]:
            disk(.076*sign,1.43,.044,.057,BLACK,4)
            disk(.064*sign,1.448,.011,.014,WHITE,5)
        disk(0,1.386,.024,.015,BLACK,4)
        for sign in [-1,1]:
            for k in range(3):
                z=center+sign*(.213+k*.068)
                panel([(z,1.279),(z+sign*.019,1.465),(z+sign*.036,1.494),(z+sign*.021,1.279)],'306e4c',1.439)
                panel([(z,1.345),(z-sign*.056,1.414),(z-sign*.072,1.459),(z+sign*.006,1.39)],'568f6c',1.441)

def front(m,key,b,tip):
    F,corner=shell(m,key,b,tip)
    face_details(m,key,F)
    cab_sides(m,key,b,corner)
