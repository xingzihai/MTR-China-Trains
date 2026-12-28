"""Wuhan's plum-red WHL2 and parrot-green WHL6.

The two cab mouldings share a roof profile. The B car uses a one-piece front
window; the A car has the emergency door between two swept side windscreens.
"""
from math import cos,sin,pi
from coaches import side,rounded
from huazhong import _fair,_sash,_apertures,_shell_liner,_complete,_projector

WHITE='eff2f1'
PINK='e781a8'
GREEN='119761'
INK='101923'
CHAR='222e38'
RUBBER='090f15'
TINT='263e50'
EDGE='9cabb1'
LED='ff613e'
ROOF='c8cecf'
BRIGHT='fbf4dc'

MODELS={
    'wh2':dict(city='武汉',line='2',model='WHL2',train='B',doors=4,
        head=19.94,mid=19.52,nose=2.62,
        bands=[(1.338,WHITE),(1.55,PINK),(1.584,WHITE),(1.625,'da558a'),(3.09,WHITE)],
        door='bands',accent='dc5087',seat='dd7d9b',number='B17',
        dest='天河机场',start='佛祖岭',via=['武汉东站','光谷广场','中南路','江汉路','汉口火车站','金银潭'],
        consist='HMMMMT',note='梅花红腰线，整幅前窗，第三轨受电。',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-459-T.html',
                 'https://www.trainnets.com/archives/88210',
                 'https://news.cnhubei.com/content/2022-01/08/content_14392328.html',
                 'https://wh.bendibao.com/traffic/20211220/134829.shtm']),
    'wh6':dict(city='武汉',line='6',model='WHL6',train='A',doors=5,
        head=24.4,mid=22.8,nose=2.94,
        bands=[(1.309,WHITE),(1.543,GREEN),(1.567,WHITE),(1.602,'78b449'),(3.09,WHITE)],
        door='bands',accent='07894f',seat='3aa47e',number='F13',
        dest='东风公司',start='新城十一路',via=['金银湖公园','常青花园','香港路','江汉路','钟家村','国博中心北'],
        consist='HPMMPT',note='鹦鹉绿腰线，三片式前窗，正中设应急疏散门。',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-601-T.html',
                 'https://fgw.wuhan.gov.cn/xwzx/fgyw/202001/t20200116_863731.html',
                 'https://gzw.wuhan.gov.cn/bmdt/gzyw/202207/t20220708_2002522.html',
                 'https://zh.wikipedia.org/wiki/武汉轨道交通6号线'])}

# Each row is (height, half-width, setback). At the rear the radius follows
# the same seven chords as the roof of the passenger compartment.
B_SHAPE=[(.91,1.42,.038),(1.18,1.42,.007),(1.41,1.42,0),(1.88,1.42,.026),
         (2.55,1.42,.132),(3.09,1.42,.23),(3.175,1.417,.248),(3.322,1.38,.294),
         (3.454,1.281,.363),(3.54,1.116,.462),(3.582,.87,.565),(3.608,.51,.676),(3.616,0,.773)]
A_SHAPE=[(.91,1.42,.021),(1.09,1.42,.007),(1.4,1.42,0),(1.75,1.42,.041),
         (2.32,1.42,.192),(3.09,1.42,.414),(3.175,1.417,.444),(3.322,1.38,.508),
         (3.454,1.281,.604),(3.54,1.116,.722),(3.582,.87,.84),(3.608,.51,.943),(3.616,0,1.038)]

def _blend(rows,y):
    for a,b in zip(rows,rows[1:]):
        if y<=b[0]:
            q=(y-a[0])/(b[0]-a[0])
            return tuple(x+q*(z-x) for x,z in zip(a[1:],b[1:]))
    return rows[-1][1:]

def _sides(m,s,u,root,end,a):
    def panel(ps,c,h=.004,g='body'):
        m.face([(s*(1.42+h),y,t+root) for t,y in ps],c,g,(s,0,0))
    def rect(u0,v0,u1,v1,c,h=.004):
        panel([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],c,h)
    # Livery runs from the passenger saloon up to the driver's hatch.
    y=.91
    for hi,c in u['bands']:
        if c!=WHITE: rect(.0,y,1.16,hi,c,.003)
        y=hi
    if a:
        # The black shoulder rises sharply over the headlamp housing.
        panel([(0,3.033),(1.873,3.033),(2.11,2.1),(2.132,1.72),
               (1.859,1.445),(1.111,1.317),(.045,1.52)],INK,.005)
        panel([(1.04,1.31),(1.686,1.36),(1.954,1.478),(1.623,1.322),(1.04,1.27)],GREEN,.007)
        panel([(0,3.067),(1.754,3.067),(1.897,3.034),(0,3.034)],'acbabb',.005)
    else:
        rect(1.0,1.539,1.952,1.606,'39494f')
        panel([(1.04,1.34),(1.04,1.511),(1.74,1.511),(1.35,1.34)],PINK,.005)
    # Driver's side exit with two gaskets, external grip and release key.
    for i,(w,y,h,c) in enumerate([(.87,2.039,2.015,CHAR),(.818,2.039,1.978,WHITE)]):
        panel(rounded(.586,y,w,h,.064),c,.008+i*.004)
    if not a:
        y=.91
        for hi,c in u['bands']:
            if c!=WHITE: rect(.182,y,.992,hi,c,.015)
            y=hi
    else: rect(.182,1.309,.992,1.543,GREEN,.015)
    for i,(w,h,c) in enumerate([(.725,1.14,RUBBER),(.662,1.078,'435058'),(.636,1.052,TINT)]):
        panel(rounded(.588,2.368,w,h,.055),c,.017+i*.004)
    panel([(.278,2.867),(.713,2.867),(.278,2.435)],'354e5f',.029)
    rect(.654,1.849,.673,2.877,'8297a0',.031)
    rect(.692,1.849,.703,2.877,INK,.032)
    rect(.756,1.639,.904,1.723,'475965',.017)
    rect(.769,1.673,.883,1.698,'c9d2d3',.019)
    for y in (1.24,1.759,2.479,2.858):
        m.box(s*1.428,y-.043,root+.141,s*1.445,y+.043,root+.18,EDGE)
    for y in (1.114,1.716):
        m.rod((s*1.429,y,root+1.065),(s*1.471,y,root+1.065),.017,EDGE,n=5)
    m.rod((s*1.471,1.114,root+1.065),(s*1.471,1.716,root+1.065),.016,EDGE,n=6)
    for y in (.66,.963):
        m.box(s*1.262,y-.048,root+.215,s*1.458,y,root+.973,'616d73')
        m.box(s*1.428,y-.019,root+.217,s*1.469,y+.011,root+.973,'c6cbcb')
    # Trapezoidal corner pane leans back further on the A cars.
    front=1.945 if a else 1.795
    for i,c in enumerate([RUBBER,'4c5c66',TINT]):
        h=.029*i
        panel([(1.117+h,1.88+h),(front-h,1.886+h),(front+.024-h,2.009),
               (front-(.286 if a else .17)-h,2.932-h),(1.117+h,2.932-h)],c,.011+i*.005)
    panel([(1.184,2.859),(front-(.368 if a else .238),2.859),(1.184,2.492)],'3b5263',.026)
    for y in (3.047,3.021):
        rect(.175,y,.984,y+.014,EDGE,.027)
    # Full-width valance is omitted around the leading wheelset.
    m.box(s*1.285,.682,root,s*1.388,.91,root+1.31,'404c55')
    m.box(s*1.386,.832,root,s*1.404,.91,root+1.31,EDGE)

def _equipment(m,base,end,a):
    # Exposed Scharfenberg head and rubber shock pad.
    main='303d47'
    m.box(-1.157,.344,base-.67,1.157,.892,base-.126,'24313a')
    m.box(-.395,.377,base-.144,.395,.889,base-.07,'0f161f')
    m.rod((0,.599,base-.139),(0,.599,end-.185),.142,'3f4649',n=10)
    m.box(-.272,.44,end-.217,.272,.752,end-.069,main)
    for dy in (.763,.807):
        m.box(-.23,dy,end-.204,.23,dy+.031,end-.084,EDGE if dy<.8 else INK)
    for x in (-.154,.154):
        m.rod((x,.594,end-.098),(x,.594,end-.042),.146,EDGE,n=12)
        m.disc((x,.594,end-.036),(0,0,1),.118,INK)
        if x>0:
            m.rod((x,.594,end-.044),(x,.594,end-.009),.075,'53606a',n=10)
            m.disc((x,.594,end-.008),(0,0,1),.049,RUBBER)
    for s in (-1,1):
        width=1.341 if a else 1.324
        m.box(s*.408,.388,base-.944,s*width,.913,base-.007,WHITE if a else CHAR)
        m.box(s*1.316,.672,base-1.285,s*1.383,.91,base-.294,WHITE if a else CHAR)
        m.box(s*.417,.875,base-.389,s*width,.919,base+.002,'33424a')
        m.box(s*.607,.432,base-.113,s*1.199,.824,base+.015,INK)
        for i in range(6):
            y=.461+.066*i
            m.box(s*.631,y,base+.014,s*1.177,y+.028,base+.038,'677581' if a else '3d4952')
        m.box(s*.491,.319,base-.822,s*1.256,.364,base-.107,main)
        m.rod((s*.247,.451,base-.127),(s*.413,.381,base-.074),.032,EDGE,n=6)

BLACK='0d171e'

def _shell(m,key,root,end):
    u=MODELS[key]
    a=key=='wh6'
    arms=[]
    profile=A_SHAPE if a else B_SHAPE
    # Keep the rear edge tangent to the common passenger-car roof chords.
    rows=[(y,_blend(profile,y)[0],off) for y,w,off in _fair(profile,lambda a,b:a[0]<3.54)]
    base=end-(.363 if a else .335)
    curve=[(0,0),(.43,.005),(.78,.018),(1.,.031),(1.146,.054),
           (1.245,.089),(1.326,.145),(1.387,.232),(1.42,.347)]
    curve=_fair(curve,lambda a,b:a[0]>.67)
    def p(x,y,d=0):
        # Explicit matched chords on shell and panels keep the overlay spacing
        # even across the wrapping corners and the curved brow.
        w,off=_blend(rows,y)
        return x,y,base-off-_blend(curve,abs(x))[0]+d
    def chunk(left,right,color,dist=0,group='body'):
        # Loft a strip along the front; split at longitudinal crease lines.
        (x,y),(X,Y)=left
        (x2,_),(X2,_)=right
        lo,hi=min(x,X),max(x2,X2)
        cuts=[t for t in [q[0] for q in curve]+[-q[0] for q in curve[1:]] if lo<t<hi]
        cuts=[lo]+sorted(cuts)+[hi]
        for l,r in zip(cuts,cuts[1:]):
            m.face([p(min(x2,max(x,l)),y,dist),p(min(x2,max(x,r)),y,dist),
                    p(min(X2,max(X,r)),Y,dist),p(min(X2,max(X,l)),Y,dist)],
                    color,group,(0,0,1))
    def patch(lines,c,d,g='body'):
        for (lo,l,r),(hi,L,R) in zip(lines,lines[1:]):
            ys=[lo]+[q[0] for q in rows if lo<q[0]<hi]+[hi]
            def mix(x,X,y):return x+(X-x)*((y-lo)/(hi-lo))
            for y,Y in zip(ys,ys[1:]):
                chunk([(mix(l,L,y),y),(mix(l,L,Y),Y)],[(mix(r,R,y),y),(mix(r,R,Y),Y)],c,d,g)
    def sym(lines,c,d):
        patch([(y,-w,w) for y,w in lines],c,d)
    def quad(x,y,w,h,c,d,g='body'):
        patch([(y-h*.5,x-w*.5,x+w*.5),(y+h*.5,x-w*.5,x+w*.5)],c,d,g)
    def text(x,y,w,h,label,fg,bg,d,font='bold',group='light'):
        m.label([p(x+t*w*.5,y+v*h*.5,d) for t,v in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                label,fg,bg,g=group,font=font)
    def poly(points,c,d,g='body'):
        m.face([p(x,y,d) for x,y in points],c,g,(0,0,1))
    def lamp(x,y,r):
        _projector(m,p,x,y,r,'headlight')
    def wiper(x0,y0,x1,y1,flip):
        arms.append((x0,y0,x1,y1,.045*flip,.68))
    # Full front and rounded shoulders, with actual roof curvature extending
    # back to the end of the passenger saloon.
    sym([(y,w) for y,w,z in rows],WHITE,0)
    for i,((y,w,_),(Y,W,_)) in enumerate(zip(rows,rows[1:])):
        for s in (-1,1):
            m.face([(s*w,y,root),p(s*w,y),p(s*W,Y),(s*W,Y,root)],
                   WHITE if i<7 else ROOF,normal=(s,1 if i>4 else 0,0))
    m.face([(x,.91,root) for x in (-1.42,1.42)]+[p(x,.91) for x,_ in reversed(curve)]+
           [p(-x,.91) for x,_ in curve[1:]],'4e5961',normal=(0,-1,0))
    _equipment(m,base,end,a)
    for s in (-1,1): _sides(m,s,u,root,end,a)
    if a:
        # Crane-like outline around the three windscreens and low green seam.
        sym([(1.046,.585),(1.102,.742),(1.191,.828),(1.486,.929),(2.172,1.128),
             (2.754,1.219),(3.009,1.215),(3.268,1.175),(3.455,1.061),
             (3.538,.941),(3.582,.79),(3.608,.49),(3.616,0)],INK,.007)
        sym([(1.095,.579),(1.138,.733),(1.209,.802),(1.439,.883),
             (1.686,.931),(1.812,.489)],'162736',.013)
        for s in (-1,1):
            def mirror(levels,c,d,g='body'):
                patch([(y,min(s*l,s*r),max(s*l,s*r)) for y,l,r in levels],c,d,g)
            mirror([(1.066,.0,.658),(1.105,.0,.749),(1.172,.741,.805),
                    (1.264,.8,.837)],'46c4a8',.016)
            mirror([(1.846,.428,.772),(1.93,.42,.93),(2.033,.417,1.023),
                    (2.679,.407,1.136),(2.965,.401,1.146),(3.015,.418,1.103)],RUBBER,.019)
            mirror([(1.925,.461,.741),(2.002,.45,.921),(2.076,.446,.981),
                    (2.69,.443,1.093),(2.929,.452,1.096),(2.952,.468,1.083)],TINT,.025)
            mirror([(2.624,.443,1.08),(2.905,.452,1.096),(2.928,.462,1.086)],'374f5f',.029)
            mirror([(2.423,.543,.584),(2.907,.864,.927)],'445968',.031)
            # Silver-framed triangular headlamp pods.
            for j,c in enumerate([INK,'becad0','506777']):
                t=.02*j
                mirror([(1.129+t,.894+t,1.339-t),(1.236+t,.94+t,1.35-t),
                        (1.432,1.049+t,1.35-t),(1.652-t,1.222+t,1.351-t),
                        (1.798-t,1.338-t,1.352-t)],c,.009+.007*j)
            lamp(s*1.152,1.302,.094)
            lamp(s*1.247,1.462,.062)
            strip=[(1.16,.918,1.334),(1.182,.931,1.327),(1.184,.932,.966),(1.454,1.068,1.092),
                   (1.632,1.211,1.23),(1.754,1.315,1.321)]
            mirror(strip,'882936',.032)
            mirror(strip,'fb3946',.039,'taillight')
            wiper(.461*s,1.868,.717*s,2.356,-s)
            # Red corner marker lens above the windshield.
            mirror([(3.077,.952,1.165),(3.133,.964,1.159),(3.164,1.041,1.151)],'912638',.022)
            mirror([(3.081,.955,1.156),(3.125,.982,1.148),(3.151,1.046,1.14)],'ff3240',.027,'taillight')
        # Centre escape hatch, dark seams and glass.
        sym([(.984,.315),(1.021,.39),(1.14,.408),(3.158,.389),(3.212,.355)],RUBBER,.022)
        sym([(1.004,.307),(1.046,.371),(1.149,.384),(3.14,.368),(3.185,.346)],'192734',.027)
        sym([(1.925,.301),(1.961,.336),(2.885,.334),(2.923,.301)],TINT,.031)
        sym([(2.631,.334),(2.88,.334),(2.907,.308)],'41596a',.036)
        quad(0,1.11,.723,.034,'3eb897',.035)
        quad(0,3.063,.662,.192,BLACK,.038)
        text(0,3.061,.612,.145,u['dest'],LED,BLACK,.054)
        text(-.676,3.134,.118,.132,'6',LED,INK,.043,'din')
        text(.665,3.134,.24,.104,'013',LED,INK,.043,'din')
        logo_y=1.515
    else:
        # Broad single cab glass, two upper spotlights and swept side lamps.
        sym([(1.116,.773),(1.151,.846),(1.285,.895),(2.62,.994),(3.194,1.037),
             (3.366,1.016),(3.486,.986),(3.54,.912),(3.582,.771),(3.608,.441),(3.616,0)],INK,.009)
        sym([(1.159,.757),(1.202,.814),(1.77,.863),(2.847,.939),(3.167,.954),
             (3.218,.889)],RUBBER,.017)
        sym([(1.915,.757),(1.942,.813),(2.943,.875),(2.979,.838)],TINT,.023)
        sym([(2.794,.859),(2.943,.875),(2.969,.833)],'344b5e',.029)
        poly([(-.812,1.971),(-.586,1.972),(-.178,2.936),(-.327,2.936)],'3d5668',.037)
        sym([(1.918,.747),(1.948,.803),(2.024,.809),(2.072,.703)],'1b2b38',.039)
        quad(0,3.088,.831,.188,'1e2426',.026)
        text(0,3.088,.734,.145,u['dest'],LED,'1e2426',.033)
        text(.69,2.748,.114,.142,'2','fff6ea',PINK,.033,'din')
        wiper(-.022,1.574,-.639,2.317,1)
        quad(0,1.046,1.528,.126,PINK,.008)
        for s in (-1,1):
            lamp(s*.582,3.086,.079)
            for j,c in enumerate([INK,'536370']):
                t=.023*j
                patch([(q,min(s*l,s*r),max(s*l,s*r)) for q,l,r in
                       [(1.39+t,.913,.958),(1.472,.899,1.282-t),(1.53,.903,1.351-t),
                        (1.624-t,.92,1.349-t),(1.71-t,1.317-t,1.344-t)]],c,.008+j*.007)
            lamp(s*1.008,1.524,.088)
            lamp(s*1.163,1.561,.062)
            m.rod(p(1.273*s,1.596,.00),p(1.273*s,1.596,.04),.042,'8f3239',n=8)
            m.disc(p(1.273*s,1.596,.043),(0,0,1),.035,'fc3839','taillight')
        logo_y=1.367
    # Red folded M emblem and three-character fleet code.
    y=logo_y
    for s in (-1,1):
        poly([(s*x,y+t) for x,t in [(.086,-.067),(.127,-.067),(.127,.082),(.083,.082)]],'d32232',.042)
        poly([(s*x,y+t) for x,t in [(0,-.065),(.02,-.065),(.108,.081),(.064,.081),(0,-.005)]],
             'e02633',.044)
        poly([(s*x,y+t) for x,t in [(0,-.092),(.124,-.075),(.124,-.092),(0,-.109)]],'77a6bc',.043)
    text(0,y-.181,.233,.092,u['number'],'ff4032',INK,.044,'din')

    return p,arms

def desk(key):
    return (1.45,-.53) if key=='wh6' else (1.33,0.)

def front(m,key,root,end):
    # Emergency hatch and the two swept panes are independent openings.
    # Offset the A-stock controls to give a direct view clear of the jamb.
    vents=[_sash(1.861,2.877,.283,.892,rad=.053)]
    if key=='wh6':
        vents.append(_sash(1.959,2.858,1.196,1.863,1.196,1.589,.046))
        screens=[_sash(1.938,2.904,-.312,.312,rad=.047)]
        for side in (-1,1):
            pane=[(1.933,.491,.729),(1.968,.47,.836),(2.053,.444,.949),
                  (2.143,.419,.982),(2.721,.414,1.081),(2.87,.418,1.084),
                  (2.913,.427,1.073),(2.938,.449,1.052)]
            screens.append([(y,min(side*l,side*r),max(side*l,side*r)) for y,l,r in pane])
    else:
        vents.append(_sash(1.959,2.856,1.197,1.708,1.197,1.546,.048))
        screens=[_sash(1.943,2.959,-.796,.796,-.859,.859,.064)]
    with _apertures(m,root,screens,vents):
        f,arms=_shell(m,key,root,end)
        _shell_liner(m,root,f,screens,vents,desk(key)[0])
    _complete(m,root,f,screens,vents,arms)
    if key=='wh6':
        # Escape-door gasket, sill and a guarded red release bar.
        for s in (-1,1):
            for y,Y in ((1.013,1.882),(1.882,2.312),(2.312,3.02)):
                m.face([f(s*x,h,-.091) for x,h in ((.349,y),(.382,y),(.382,Y),(.349,Y))],
                       '171d25','interior',(0,0,-1))
        m.face([f(x,y,-.094) for x,y in ((-.344,1.057),(.344,1.057),(.344,1.822),(-.344,1.822))],
               '5a6873','interior',(0,0,-1))
        m.rod(f(-.277,1.61,-.193),f(.277,1.61,-.193),.024,'b4362f','interior',8)
        for s in (-1,1):
            m.rod(f(s*.27,1.61,-.191),f(s*.27,1.61,-.097),.028,'a7acb0@metal','interior',7)
        m.box(-.353,1.008,f(.355,1.,-.173)[2],.353,1.029,f(.355,1.,-.058)[2],'cdad43','interior')
    else:
        m.face([f(x,y,.026) for x,y in ((.624,2.669),(.752,2.669),(.752,2.827),(.624,2.827))],
               '131d26','interior',(0,0,-1))
