"""Two four-door designs: Hohhot's white horned cab and Wenzhou's silver dolphin."""
from math import cos, sin, pi, ceil
from coaches import side
from xibei import CabSkin,cab_pane,profile

MILK='f0f2f3'
SEA='067cc1'
BLUE='0775c7'
BLACK='101722'
INK='1b2633'
WHITE='eff2f5'
TINT='293b4b'
SILVER='c1cad2'
EDGE='929da9'
DARK='39424c'
RED='c51e36'
MODELS={
    'hh1':dict(city='呼和浩特',line='1',model='CCD5024',train='B',doors=4,
        head=19.52,mid=19.0,nose=2.47,bands=[(3.09,MILK)],door=SEA,
        accent='c6273a',seat='4796c5',number='0106',dest='伊利健康谷',start='白塔',
        via=['呼和浩特东站','内蒙古大剧院','东影路','新华广场','西龙王庙','孔家营'],
        consist='HPMMPT',sources=['https://www.china-emu.cn/UrbanRails/Line/150101/',
        'https://www.crrcgc.cc/crrcgc/2019-01/17/article_87BEA9D4004B4E3CB12A21F98CFA6C3B.html',
        'https://inews.nmgnews.com.cn/system/2019/04/05/012684113.shtml',
        'https://www.tidsolar.com/sys-nd/104.html'],
        note='蓝白车身搭配上扬的牛角形车灯，六辆编组沿青城东西向行驶。'),
    'wzs1':dict(city='温州',line='S1',model='GSYE13',train='D',doors=4,
        head=24.82,mid=22.8,nose=3.67,doorwidth=1.3,
        bands=[(1.321,SILVER),(1.496,BLUE),(1.58,WHITE),(2.943,INK),
               (3.003,WHITE),(3.09,BLUE)],door='bands',
        accent='0b83c8',seat='6eb0d8',number='S0111',dest='双瓯大道',start='桐岭',
        via=['动车南','三垟湿地','奥体中心','机场','灵昆','瓯江口'],
        consist='HPPT',sources=['https://china-emu.cn/UrbanRails/Line/330301/',
        'https://china-emu.cn/Trains/UrbanRails/Model/Detail-254-305-S.html',
        'https://zjnews.zjol.com.cn/zjnews/wznews/201704/t20170401_3402309.shtml',
        'https://news.66wz.com/system/2020/06/10/105281547.shtml'],
        note='海豚造型的市域 D 型列车，前端设偏置逃生门和双组高位头灯。')
}

# Width at a given height. Both roof outlines match the common car body.
PROFILE=[(.26,1.035),(.41,1.183),(.64,1.329),(.83,1.384),(.91,1.42),
         (3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
         (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0.)]

def interp(points,y):
    for (a,x),(b,X) in zip(points,points[1:]):
        if y<=b:return x+(X-x)*(y-a)/(b-a)
    return points[-1][1]

def desk(key):
    return (1.57,.315) if key=='wzs1' else (1.262,0.)

def _lights(w):
    if w:
        # The retractable evacuation hatch is on the driver's right. The
        # uninterrupted main pane occupies the other two thirds of the cab.
        windows=[cab_pane(1.909,2.79,-.825,-.218,-.871,-.228),
                 cab_pane(1.904,2.79,-.062,.824,-.076,.873)]
        sides=[cab_pane(1.89,2.759,.159,.591,.159,.591,.043),
               cab_pane(1.807,2.776,1.322,2.422,1.319,1.881,.072)]
    else:
        windows=[[ (1.808,-.783,.783),(1.836,-.861,.861),(1.887,-.911,.911),
                   (1.964,-.933,.933),(2.793,-.954,.954),(2.90,-.933,.933),
                   (2.973,-.884,.884),(2.996,-.813,.813)]]
        sides=[cab_pane(1.873,2.813,.338,.791,.338,.791)]
    return windows,sides

def front(m,key,root,end):
    w=key=='wzs1'
    u=MODELS[key]
    # Distance from the coupling point to the foremost centre of each section.
    if w:
        line=[(.26,.60),(.41,.51),(.64,.359),(.83,.277),(.91,.239),
              (1.08,.215),(1.369,.205),(1.46,.24),(1.525,.282),
              (2.04,.432),(2.60,.69),(3.09,1.006),(3.322,1.196),
              (3.454,1.36),(3.54,1.513),(3.616,1.867)]
        mask=[(1.461,.956),(2.523,1.054),(3.09,1.108),(3.322,1.089),(3.489,.985),(3.59,.611),(3.616,0.)]
        breaks=[.26,.41,.64,.83,.91,1.08,1.18,1.369,1.46,1.525,1.625,1.8,2.04,2.28,2.6,2.82,3.09]
        rear=end-1.94
    else:
        line=[(.33,.612),(.51,.437),(.73,.309),(.91,.238),(1.112,.215),
              (1.295,.231),(1.84,.318),(2.5,.395),(3.09,.524),
              (3.322,.634),(3.454,.76),(3.54,.936),(3.616,1.29)]
        mask=[(1.063,.01),(1.105,.302),(1.175,.544),(1.31,.757),(1.52,.944),
              (1.786,1.105),(2.15,1.151),(2.62,1.127),(3.09,1.089),
              (3.322,1.018),(3.454,.884),(3.54,.694),(3.616,0.)]
        breaks=[.33,.41,.51,.64,.73,.83,.91,1.063,1.105,1.175,1.31,1.52,
                1.68,1.786,1.84,2.15,2.5,2.62,2.855,3.09]
        rear=end-1.4
    def depth(x,y):
        width=interp(PROFILE,y)
        # A shallow bow across the front, rolled back at the outer shoulders.
        bow=(x*x+.3**2)**.5-.3
        return profile(line,y)+.072*bow+.073*max(0,abs(x)-.72)+(.25 if w else .288)*min(1,width/.9)*max(0,(abs(x)-width+.372)/.372)**2
    def p(x,y,d=0):
        return (x,y,end-depth(x,y)+d)
    def panel(pts,c,d,g='body'):
        m.face([p(x,y,d) for x,y in pts],c,g,(0,.19,1))
    def glass(s,rows,c,d):
        for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
            nx=max(2,ceil(max(R-L,r-l)/.159))
            ny=max(1,ceil((Y-y)/.205))
            def xy(i,j):
                h=j/ny
                return (s*((l+(r-l)*i/nx)*(1-h)+(L+(R-L)*i/nx)*h), y+(Y-y)*h)
            for i in range(nx):
                for j in range(ny):
                    panel([xy(i,j),xy(i+1,j),xy(i+1,j+1),xy(i,j+1)],c,d)
    def sign(text,x,y,dx,dy,fg,bg,d=.037,g='light',font='bold'):
        m.label([p(x+a*dx/2,y+b*dy/2,d) for a,b in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                text,fg,bg,g,font)
    def stripe(s,x,points,c):
        m.face([(s*x,h,root+t) for t,h in points],c,normal=(s,0,0))
    def line3(pts,c,r=.012,g='body',d=.052):
        for a,b in zip(pts,pts[1:]):
            n=max(1,ceil(max(abs(a[0]-b[0]),abs(a[1]-b[1]))/.21))
            def sample(i):
                return p(*(x+(X-x)*i/n for x,X in zip(a,b)),d)
            for i in range(n):
                m.rod(sample(i),sample(i+1),r,c,g,n=5)
    def lens(x,y,r,small=False):
        n=(.23*x,.23 if w and y>2 else -.05,1)
        for k,(factor,c,g) in enumerate(((1,BLACK,'body'),(.93,'4c5d6a','body'),(.82,EDGE,'body'),(.65,'eaf4f5','body'),(.57,'fffbea','headlight'))):
            m.disc(p(x,y,.058+k*.005),n,r*factor,c,g,n=16)
        m.disc(p(x,y,.08),n,r*.396,'f4faff','headlight',n=11)
        for t in (-1,1):
            m.disc(p(x+t*r*.704,y+.077*r,.08),n,r*.064,'2f4251',n=6)
        if not small:m.rod(p(x-.032,y+.014,.081),p(x+.032,y+.014,.081),.008,'ffffff','headlight',5)
    def roundel(x,y,z,r,s=0):
        def at(dx,dy):
            return (1.429*s,y+r*dy,z-s*r*dx) if s else p(x+r*dx,y+r*dy,.049)
        def band(a,b,c,t):
            for i in range(24):
                A=a+(b-a)*i/24; B=A+(b-a)/24
                m.face([at(v*cos(q),v*sin(q)) for v,q in [(1,A),(1,B),(t,B),(t,A)]],c,
                       normal=(s,0,0) if s else (0,0,1))
        if w:
            band(-pi*.31,pi*1.31,'ba1529',.765)
            for t in (-1,1):
                m.face([at(t*dx,dy) for dx,dy in ((.099,.376),(.374,.176),(.59,-.183),(.192,-.957),(-.002,-.685),(.258,-.137),(.003,.105))],
                       'cf1c2c',normal=(s,0,0) if s else (0,0,1))
            m.disc(at(0,.284),(s,0,0) if s else (0,0,1),.213*r,'e53234',n=10)
        else:
            band(0,2*pi,SEA,.796)
            for t in (-1,1):
                pts=[(-.93,.006),(-.705,.324),(-.13,.317),(.176,.594),(.68,.594),(.074,.009)]
                m.face([at(t*a,t*b) for a,b in pts],SEA,normal=(s,0,0) if s else (0,0,1))
    # Outer shell: side paint rolls into the swept side window, then into the nose.
    heights=breaks+[a for a,_ in PROFILE if a>3.09]
    heights=sorted(set(heights+[(a+b)/2 for a,b in zip(heights,heights[1:]) if b-a>.125 or (a>.29 and b<.91)]))
    cab=CabSkin(m,root,p,*_lights(w))
    def face_row(s,y):
        half=interp(PROFILE,y)
        spread=max(0,min(half-.008,interp(mask,max(y,mask[0][0]))))
        accent=min(half,spread+(.062 if w and y>=1.46 else 0))
        samples=(0,.152,.28,.38,.48,.565,.631,.705,.736,.8,.85,.889,.921,.951,.978,1)
        xx=[min(spread,t*half) for t in samples]
        xx.extend([max(accent,t*half) for t in samples])
        return [p(x*s,y) for x in xx]
    with cab:
        for s in (-1,1):
            cab.lined=True
            for y,Y in zip(heights,heights[1:]):
                row=face_row(s,y); top=face_row(s,Y)
                for j in range(len(row)-1):
                    if w: c='747f8c' if y<.64 else SILVER if y<.91 else WHITE
                    else: c='d2d9df' if y<.64 else MILK
                    if j<15 and y>=mask[0][0]: c=BLACK
                    if w and j==15 and y>=1.46: c=BLUE
                    m.face([row[j],row[j+1],top[j+1],top[j]],c,
                           normal=(s*.22,.4 if y>2 else -.1,1))
                x,X=interp(PROFILE,y),interp(PROFILE,Y)
                if y>=.91:
                    t0=root if y>=3.09 or not w else rear
                    t1=root if y>=3.09 or not w else rear
                    c=WHITE if w else MILK
                    if w and y>=3.09:c=BLUE if y<3.322 else 'bdc6cc'
                    m.face([(s*x,y,t0),row[-1],top[-1],(s*X,Y,t1)],c,normal=(s,.5,0))
                elif w or y>=.41:
                    m.face([(s*x,y,end-1.808),row[-1],top[-1],(s*X,Y,end-1.808)],
                           SILVER if w else MILK,normal=(s,-.45,0))
            if w:
                # The bright blue belt sweeps up to the base of the triangular cab pane.
                stations=[(root,1.321,1.496,1.58,2.943,3.003),(root+.522,1.326,1.50,1.59,2.943,3.003),
                          (root+1.135,1.397,1.541,1.642,2.943,3.003),
                          (rear,1.518,1.606,1.685,2.943,3.003)]
                for left,right in zip(stations,stations[1:]):
                    ar=[.91]+list(left[1:])+[3.09]; br=[.91]+list(right[1:])+[3.09]
                    for i,c in enumerate([SILVER,BLUE,WHITE,INK,WHITE,BLUE]):
                        m.face([(s*1.42,ar[i],left[0]),(s*1.42,ar[i+1],left[0]),
                                (s*1.42,br[i+1],right[0]),(s*1.42,br[i],right[0])],c,normal=(s,0,0))

                cab.lined=False
                stripe(s,1.422,[(1.73,1.686),(2.63,1.597),(2.011,2.897),(1.73,2.943)],INK)
                stripe(s,1.424,[(1.282,1.761),(2.558,1.651),(1.936,2.799),(1.271,2.844)],BLACK)
                stripe(s,1.424,[(1.73,1.518),(1.73,1.606),(2.677,1.534),(2.71,1.497)],BLUE)
                stripe(s,1.424,[(1.73,3.003),(1.73,3.09),(2.02,3.09),(1.943,3.064)],BLUE)
                roundel(0,2.422,root+.995,.152,s)
            else:
                cab.lined=False
                stripe(s,1.424,[(1.091,.95),(1.101,.95),(1.101,3.09),(1.091,3.09)],'becbd0')
                roundel(0,1.399,root+.554,.106,s)
                m.label(side(s,root+.566,1.234,.435,.071,1.431),'呼和浩特地铁',SEA,MILK)
            # Driver door outline and handle.
            start=.071 if w else .218
            for t in (start,start+.68):
                stripe(s,1.433,[(t,.975),(t+.011,.975),(t+.011,3.072),(t,3.072)],'627281')
            for y in (.972,3.062):
                stripe(s,1.433,[(start,y),(start+.685,y),(start+.685,y+.011),(start,y+.011)],'778291')
            m.box(1.434*s,1.555,root+start+.052,1.457*s,1.616,root+start+.204,EDGE)
            m.box(1.458*s,1.563,root+start+.091,1.464*s,1.586,root+start+.183,DARK)
        # Twin high markers and an asymmetric emergency hatch on the Wenzhou cab.
        if w:
            for l,r in [(-.867,-.191),(-.112,.867)]:
                glass(1,[(1.816,l,r),(2.983,l-.06,r+.061)],'202b36',.018)
            for s in (-1,1):
                for x in [.624,.779]: lens(x*s,2.91,.058,True)
                glass(s,[(1.001,.908,1.228),(1.094,.902,1.294),
                         (1.256,.901,1.302),(1.319,.907,1.277)],BLACK,.019)
                glass(s,[(1.025,.925,1.154),(1.114,.924,1.261),
                         (1.259,.928,1.277),(1.284,1.005,1.257)],'566476',.034)
                lens(.998*s,1.148,.074,True);lens(1.147*s,1.177,.067,True)
                m.disc(p(1.22*s,1.239,.054),(.51*s,-.09,1),.037,'ec3049','taillight',10)
                for y in [.691,.752,.812,.873]:
                    glass(s,[(y,.803,1.171),(y+.027,.799,1.174)],DARK,.022)
            roundel(0,1.187,0,.13)
            line3([(-.878,1.015),(-.884,1.453),(-.924,2.964),(-.929,3.087),(-.16,3.087),(-.148,1.015),(-.878,1.015)],'465361',.009,d=.047)
            sign('S1  双瓯大道',0,3.203,.981,.13,'ffb655',BLACK)
            sign('S0111',0,.479,.562,.111,BLACK,SILVER,.042,'body','din')
        else:
            for s in (-1,1):
                # Distinct white upswept horn, red marker / cold white central projector.
                glass(s,[(1.146,.478,.511),(1.232,.553,.731),(1.351,.62,.893),
                         (1.537,.771,1.072),(1.813,1.016,1.172),(2.214,1.166,1.181)],BLACK,.023)
                glass(s,[(1.175,.537,.544),(1.269,.578,.738),(1.388,.661,.882),
                         (1.559,.776,1.044),(1.812,1.057,1.14),(2.073,1.156,1.161)],'dde4e8',.041)
                glass(s,[(1.157,.509,.525),(1.279,.545,.621),(1.421,.591,.678),
                         (1.573,.774,.784)],'8e2f44',.049)
                glass(s,[(1.191,.526,.543),(1.267,.56,.591),(1.429,.626,.669)],'ff3a47',.053)
                glass(s,[(1.252,.556,.581),(1.37,.602,.637)],'ec3244',.059)
                panel([(s*.542,1.21),(s*.612,1.291),(s*.68,1.426),(s*.606,1.379)],'ef2639',.064,'taillight')
                lens(.838*s,1.523,.083)
            roundel(0,1.329,0,.125)
            sign('1  伊利健康谷',0,3.143,1.107,.154,'ff7e41','0f131b',.046)
            sign('0106',.73,3.117,.262,.081,'edf2fa',BLACK,.047,'body','din')
    cab.glaze()
    if w:
        # Wenzhou single rolling pantograph wiper follows the curved visor.
        line3([(.284,1.661),(.639,2.243),(.76,2.554)],'070e14',.016,d=.07)
        line3([(.329,1.658),(.704,2.249),(.79,2.487)],'212b32',.012,d=.074)
        line3([(.742,2.118),(.802,2.766)],'0c131b',.016,d=.085)
        line3([(.742,2.145),(.797,2.724)],'55646e',.006,d=.101)
        pivots=[(.284,1.661),(.759,2.491)]
    else:
        pivots=[]
        for s in (-1,1):
            line3([(.07*s,1.64),(.295*s,1.841),(.757*s,2.108)],'0d151b',.016,d=.059)
            line3([(.081*s,1.615),(.302*s,1.807),(.739*s,2.073)],'313a41',.009,d=.068)
            line3([(.201*s,1.769),(.874*s,2.183)],'070f17',.015,d=.078)
            line3([(.228*s,1.784),(.851*s,2.164)],'43505c',.006,d=.093)
            pivots.extend(((.071*s,1.636),(.501*s,1.951)))
    for x,y in pivots:
        m.rod(p(x,y,.051),p(x,y,.109),.026,'35404b',n=9)
        m.disc(p(x,y,.111),(0,.2,1),.015,'b0bec7',n=7)
    # Rubber-edged sill, recessed inspection cover and crew door hinges.
    for s in (-1,1):
        a=root+(.071 if w else .218)
        m.box(s*1.31,.895,a,s*1.463,.945,a+.694,'384451')
        m.box(s*1.346,.947,a+.058,s*1.462,.959,a+.622,'a7acb0@metal')
        for y in (1.26,1.736,2.663):
            z=a+.681
            m.rod((s*1.434,y,z),(s*1.434,y+.117,z),.014,'728290',n=8)
        m.box(s*1.42,1.535,a+.038,s*1.436,1.635,a+.219,'2f404f')
        m.disc((s*1.44,1.508,a+.151),(s,0,0),.019,'838e96',n=8)
        if w:
            z=root+1.06
            for j in range(6):
                m.box(s*1.42,1.096+.03*j,z-.202,s*1.428,1.111+.03*j,z+.201,'626f7a')
    # Projecting coupler, damper, jaw and pilot skirt.
    for s in (-1,1):
        if not w:
            glass(s,[(.42,.262,.989),(.552,.25,1.158),(.799,.255,1.199),
                     (.858,.432,1.091)],'24303a',.025)
            for y in (.523,.587,.651,.715):
                glass(s,[(y,.629,.997),(y+.026,.623,1.002)],DARK,.041)
        glass(s,[(.574,0,.529),(.71,0,.647),(.889,0,.691),(.926,0,.64)],'1b2026',.041)
        m.box(.18*s,.668,end-.335,.363*s,.822,end-.171,'252932')
        m.box(.207*s,.706,end-.167,.317*s,.786,end-.144,'595d62')
        m.disc((s*.264,.75,end-.128),(0,0,1),.027,'33383c',n=8)
    m.box(-.175,.621,end-.33,.175,.9,end-.081,DARK)
    m.box(-.141,.636,end-.081,.139,.801,end-.014,'20252a')
    m.box(-.032,.674,end-.014,.101,.792,end-.006,'6f767b')
    m.box(-.152,.828,end-.088,.139,.872,end-.054,'565957')
    m.box(-1.032,.622,root,1.032,.909,end-1.805,DARK)
    for s in (-1,1):
        m.box(1.226*s,.697,root,1.419*s,.909,end-1.806,SILVER if w else MILK)

def door_art(m,key,s,center,h,x,g):
    """White knot at the centre seam, with the halves fixed to their own leaves."""
    if key!='hh1':return
    t=1 if g.endswith('_p') else -1
    def point(u,v):
        return (x*s,v,center+t*(u-h/2))
    def mark(points,c=MILK):
        m.face([point(*p) for p in points],c,g,(s,0,0))
    def path(points):
        for (a,b),(A,B) in zip(points,points[1:]):
            length=((b-B)**2+(a-A)**2)**.5
            dx,dy=(B-b)*.009/length,(a-A)*.009/length
            mark([(a-dx,b-dy),(A-dx,B-dy),(A+dx,B+dy),(a+dx,b+dy)])
    # The small diamond and interlinked lozenges are split at the door edge.
    path([(.032,1.211),(.053,1.301),(.143,1.411),(.027,1.539),(.092,1.633),(.029,1.759)])
    path([(.03,1.291),(.109,1.397),(.034,1.474),(.141,1.595),(.032,1.706)])
    path([(.027,1.377),(.101,1.473),(.032,1.568)])
    mark([(.054,1.348),(.083,1.397),(.054,1.442),(.029,1.397)])
    mark([(.031,1.079),(.044,1.191),(.031,1.241)])
    mark([(.026,1.732),(.048,1.766),(.026,1.834)])
    for y,toward in [(1.071,1),(2.938,-1)]:
        mark([(h-.226,y),(h-.026,y),(h-.026,y+.168*toward),
              (h-.08,y+.057*toward)])

def decorate(m,key,s,lo,hi,cab):
    z=(lo+hi)*.5
    if abs(z)>2: return
    if key=='hh1':
        m.label(side(s,z,1.429,1.156,.179,1.427),'呼和浩特地铁',SEA,MILK)
        m.label(side(s,z,1.272,1.149,.084,1.427),'HOHHOT METRO',SEA,MILK,font='din')
    else:
        m.label(side(s,z,1.18,1.22,.164,1.427),'温州轨道交通','303c46',SILVER)
