"""Five-module trams of Songjiang, Hexi and Qilin. +Z is the front, Y=1 is the floor."""
from bisect import bisect_right
from math import sin,cos,pi,hypot,ceil
from coaches import side,stripe,rounded

YELLOW='ffbb20'
WARM='f6a614'
MILK='f3f3ed'
WHITE='eff4f5'
JADE='8cc94a'
PINE='419b6b'
BLACK='10171d'
MASK='17222a'
GLASS='223949'
STEEL='9eafb8'
BLACKOUT='091014'

MODELS={
 'sjt':dict(city='上海',line='松江T1线',model='Citadis 302 蚕宝宝',number='SJ0127',
       kind='tram',accent='efa618',head=7.65,mid=6.65,nose=2.38,consist='HMPMT',
       lengths=[7.65,6.65,4.4,6.65,7.65],doors=2,headDoors=1,doorsList=[1,2,0,2,1],
       doorwidth=1.26,bands=[(1.03,WARM),(1.53,YELLOW),(2.935,MASK),(3.09,YELLOW)],
       door=MASK,door_trim=YELLOW,start='仓华路',dest='新桥火车站',
       via=['三新北路','玉树路','松江体育中心','松东路','锦昔路','新庙三路'],
       seat='row',seatcolor='ebb547',pole='e4a834',
       sources=['https://www.shobserver.com/wx/detail.do?id=20658',
                'https://m.thepaper.cn/newsDetail_forward_1483092',
                'https://www.china-emu.cn/UrbanRails/Line/312001/',
                'https://www.metro-magazine.com/news/keolis-inaugurates-final-section-of-chinese-tram-network'],
       note='松江“蚕宝宝”采用蜜瓜黄车身和圆弧形前窗。五个模块中，每侧六处门区按 1、2、0、2、1 排列。'),
 'njhx':dict(city='南京',line='河西线',model='PM069',number='XC01-003',
       kind='tram',accent='445b71',head=7.39,mid=6.46,nose=2.47,consist='HMMMT',
       lengths=[7.39,6.46,4.53,6.46,7.39],doors=2,headDoors=1,doorsList=[1,2,0,2,1],
       doorwidth=1.26,bands=[(1.05,'d6dee0'),(1.494,WHITE),(1.518,'909ca2'),
                             (2.972,'131c25'),(3.09,WHITE)],
       door='172129',start='奥体中心东门',dest='鱼嘴',
       via=['富春江西街','元通','博览中心东门','江山大街','平良大街','吴侯街'],
       seat='row',seatcolor='4781b3',pole='a0b0b8',
       sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-355-T.html',
                'https://www.china-emu.cn/UrbanRails/Line/320191/',
                'https://newtown.nanjing.gov.cn/gzdt/202412/t20241231_5045332.html',
                'https://yht.nanjing.gov.cn/rednanjing/hsjy/hsrl/202504/t20250410_5121843.html'],
       note='选用河西线早期黑白涂装，宽黑窗带下接白色裙板。示例呈现站间行驶状态，两端的单开门改为游戏双扇门。'),
 'njql':dict(city='南京',line='麒麟线',model='PM068',number='XC02-005',
       kind='tram',accent='7cba40',head=7.39,mid=6.46,nose=2.41,consist='HMMMT',
       lengths=[7.39,6.46,4.53,6.46,7.39],doors=2,headDoors=1,doorsList=[1,2,0,2,1],
       doorwidth=1.26,bands=[(1.017,PINE),(1.34,JADE),(1.565,MILK),(2.914,MASK),
                             (3.017,JADE),(3.09,MILK)],
       door=MASK,door_trim=JADE,start='马群',dest='石杨路',
       via=['百水桥路','马高路','天泉路','南湾营街','麒麟生态公园','光华路'],
       seat='row',seatcolor='9fc866',pole='a7b9b3',
       sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-354-T.html',
                'https://www.china-emu.cn/UrbanRails/Line/320192/',
                'https://news.jstv.com/a/20171031/160453.shtml',
                'https://zh.wikipedia.org/wiki/南京有轨电车'],
       note='麒麟线浅绿涂装，车侧以弧形绿带呼应沿途公园。五模块铰接编组，两端的单开门改为游戏双扇门。')
}

# Fore-aft offsets sampled along the centreline. The low apron turns in
# underneath the lamp assembly. Wider rounded corners on the Songjiang cab.
PROFILE={
 'sjt':[(.50,.34),(.58,.265),(.73,.171),(.94,.108),(1.13,.076),(1.27,.071),
        (1.44,.086),(1.69,.139),(2.05,.238),(2.48,.375),(2.79,.506),
        (3.02,.616),(3.175,.71),(3.322,.826),(3.454,.99),(3.54,1.124),
        (3.582,1.28),(3.608,1.48),(3.616,1.70)],
 'njhx':[(.50,.243),(.56,.174),(.78,.124),(.88,.12),(.93,.152),
         (1.07,.113),(1.33,.113),(1.54,.159),(1.82,.241),(2.18,.36),
         (2.55,.508),(2.97,.704),(3.175,.822),(3.322,.923),(3.454,1.045),
         (3.54,1.189),(3.582,1.336),(3.608,1.525),(3.616,1.694)],
 'njql':[(.50,.24),(.62,.153),(.85,.091),(.97,.083),(1.03,.092),(1.18,.08),
         (1.38,.117),(1.66,.183),(1.92,.257),(2.42,.417),(2.73,.524),
         (3.02,.637),(3.175,.71),(3.322,.808),(3.454,.929),(3.54,1.032),
         (3.582,1.158),(3.608,1.36),(3.616,1.605)]
}
TURN={
 'sjt':[(0,0),(.225,.009),(.45,.032),(.65,.073),(.794,.111),(.914,.159),
        (1.008,.211),(1.096,.281),(1.164,.361),(1.241,.477),(1.308,.605),
        (1.361,.741),(1.396,.877),(1.415,1.014),(1.42,1.112)],
 'njhx':[(0,0),(.225,.005),(.45,.021),(.65,.047),(.8,.078),(.915,.113),
         (1.01,.159),(1.098,.207),(1.163,.268),(1.252,.377),(1.326,.521),
         (1.383,.701),(1.409,.83),(1.42,.986)],
 'njql':[(0,0),(.225,.006),(.45,.025),(.65,.052),(.79,.084),(.936,.134),
         (1.034,.179),(1.101,.226),(1.178,.299),(1.255,.414),(1.318,.565),
         (1.384,.752),(1.413,.919),(1.42,1.011)]
}
WIDTH=[(.50,1.26),(.56,1.34),(.73,1.396),(.91,1.42),(3.09,1.42),
       (3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),
       (3.582,.87),(3.608,.51),(3.616,0.)]

def lerp(table,x):
    j=max(1,min(len(table)-1,bisect_right(table,(x,1e4))))
    (a,l),(b,r)=table[j-1:j+1]
    return l+(r-l)*(x-a)/(b-a)

def _refine(ring):
    """Add chord-length Hermite stations between existing hard reference points."""
    # Length parameterisation also rounds over the near-vertical corner wrap.
    def tangent(j):
        a=ring[max(0,j-1)]
        b=ring[min(len(ring)-1,j+1)]
        n=hypot(b[0]-a[0],b[1]-a[1])
        return ((b[0]-a[0])/n,(b[1]-a[1])/n)
    sampled=[]
    for j,((x,y),(X,Y)) in enumerate(zip(ring,ring[1:])):
        sampled.append((x,y))
        span=hypot(X-x,Y-y)
        if span<.069:continue
        u,v=tangent(j)
        U,V=tangent(j+1)
        a=(x+X)*.5+span*(u-U)*.125
        c=(y+Y)*.5+span*(v-V)*.125
        if x+.0005<a<X-.0005 and abs((X-x)*(c-y)-(Y-y)*(a-x))>.00138*span:
            sampled.append((a,max(min(y,Y),min(max(y,Y),c))))
    return sampled+[ring[-1]]

def desk(key):
    return ({'sjt':1.164,'njhx':1.214,'njql':1.188}[key],0.)

# Clear opening inside the bonded black frit.  The Citadis carries a soft oval
# pane, the two Puzhen cars have broad, noticeably straighter windscreens.
BONDS={
 'sjt':[(1.691,.689),(1.754,.873),(1.89,.986),(2.21,1.013),(2.628,.986),
        (2.784,.948),(2.862,.848),(2.875,.692)],
 'njhx':[(1.69,.779),(1.733,.921),(1.821,.992),(2.24,.965),(2.738,.92),
         (2.807,.884),(2.853,.816)],
 'njql':[(1.715,.676),(1.766,.822),(1.856,.923),(2.256,.953),
         (2.701,.921),(2.777,.881),(2.815,.754)]
}

def cab_shell(m,key,b,tip):
    p=_refine(PROFILE[key])
    turn=_refine(TURN[key])
    base={'sjt':YELLOW,'njhx':WHITE,'njql':MILK}[key]
    def at(x,y,d=.009):
        return x,y,tip-lerp(p,y)-lerp(turn,abs(x))+d
    def edge(y):
        w=lerp(WIDTH,y)
        return at(w,y,0)[2]
    def shade(y,x):
        if y<.56:return '303d45'
        if key=='sjt' and y<.73:return WARM
        if key=='njhx' and .88<y<.935:return '53626b'
        if key=='njql':
            if y<.755:return PINE
            if y<1.03 or (y<1.18 and x<1.11):return JADE
            if 2.914<y<3.017 and x>1.12:return JADE
        if 1.57<y<2.91 and x>1.392:return MASK
        return base
    stops={'sjt':[],'njhx':[.88,.935],'njql':[.755,2.914,3.017]}[key]
    levels=sorted(set([y for y,_ in p+WIDTH]+stops+
                      [1.03,1.57,1.665,1.688,1.741,2.73,2.77,2.806,2.91]))
    # Both families have a closed lower fairing, no external coupling bar.
    for s in (-1,1):
        for a,c in zip(levels,levels[1:]):
            w,W=lerp(WIDTH,a),lerp(WIDTH,c)
            half=max(w,W)
            cuts=[x for x,_ in turn if x<half]+[half]
            def pt(x,y):
                return at(s*min(x,lerp(WIDTH,y)),y,0)
            for x,X in zip(cuts,cuts[1:]):
                m.face([pt(x,a),pt(X,a),pt(X,c),pt(x,c)],shade((a+c)/2,(x+X)/2),normal=(s,0,1))
            if 1.665<=a and c<=2.806:
                # Flush two-sided side window with radiused corners, separate
                # rubber masking, stainless runner and inset internal reveal.
                def contour(y):
                    taper=max(0.,1.741-y,y-2.73)
                    rounding=(taper/.076)**2*.056
                    return b+.079+rounding,edge(y)-.061-rounding
                x,z=contour(a);X,Z=contour(c)
                def sheet(l,r,L,R,d,paint,group='body',facing=1):
                    m.face([(s*d,a,l),(s*d,a,r),(s*d,c,R),(s*d,c,L)],paint,
                           group,(facing*s,0,0))
                sheet(b,x,b,X,1.417,BLACK)
                sheet(z,edge(a),Z,edge(c),1.417,BLACK)
                m.face([(s*1.417,a,edge(a)),pt(w,a),pt(W,c),(s*1.417,c,edge(c))],
                       BLACK,normal=(0,0,1))
                sheet(x,z,X,Z,1.416,'29425863','glass')
                sheet(x,z,X,Z,1.396,'7798a82a','glass',-1)
                for lo,hi,direction in [(x,X,1),(z,Z,-1)]:
                    m.face([(s*1.42,a,lo),(s*1.333,a,lo),(s*1.333,c,hi),
                            (s*1.42,c,hi)],'25313a',normal=(0,0,direction))
                sheet(b,x,b,X,1.333,'394954','interior',-1)
                sheet(z,edge(a),Z,edge(c),1.333,'374652','interior',-1)
            else:
                # recess the side sheet by 3 mm at the applied strips
                inset=.003 if .91<=a and c<=3.09 else 0.
                out=[(s*(w-inset),a,b),(s*(w-inset),a,edge(a)),
                     (s*(W-inset),c,edge(c)),(s*(W-inset),c,b)]
                if inset:
                    m.face([out[1],pt(w,a),pt(W,c),out[2]],base,normal=(0,0,1))
                    if a==.91 or c==3.09:
                        h=.91 if a==.91 else 3.09
                        m.face([(s*1.417,h,b),(s*1.42,h,b),pt(1.42,h),(s*1.417,h,edge(h))],
                               base,normal=(0,1 if h==.91 else -1,0))
                m.face(out,shade((a+c)/2,1.42),normal=(s,1 if a>3.09 else -1,0))
                if 1.03<=a<3.09:
                    paint='455562' if a<1.65 else '35414a'
                    m.face([(s*1.334,a,b),(s*1.334,a,edge(a)),(s*1.334,c,edge(c)),
                            (s*1.334,c,b)],paint,'interior',(-s,0,0))
            # The rear edge of the A-pillar follows the side window taper.
            if 1.03<=a and c<=3.09:
                def rail(y):
                    return [(s*1.334,y,edge(y)),at(s*1.278,y,-.063),
                            at(s*1.11,y,-.083)]
                ia,ic=rail(a),rail(c)
                for j,col in enumerate(('45525a','323e4b')):
                    m.face([ia[j],ia[j+1],ic[j+1],ic[j]],col,'interior',(-s,0,-1))
        bottom=[(0,.50,b)]+[at(s*min(x,1.26),.5,0) for x,_ in turn]+[(s*1.26,.5,b)]
        m.face(bottom,'303d45',normal=(0,-1,0))
        # Concealed return above the glass, behind the destination box.
        ridge=[(s*1.334,3.09,edge(3.09)),at(s*1.278,3.09,-.063)]
        ridge.extend(at(s*x,3.09,-.083) for x in (1.11,.94,.69,.38,0.))
        m.face([(0,3.09,b)]+ridge[::-1]+[(s*1.334,3.09,b)],'a6b1b9','interior',(0,-1,0))
        # A sliding ventilation pane, recessed handle and cap over the sill.
        for y in (1.665,2.806):
            m.box(s*1.337,y-.016,b+.069,s*1.42,y+.017,edge(y)-.038,BLACK)
        m.box(s*1.357,1.683,b+.216,s*1.42,2.789,b+.248,'18252d')
        m.box(s*1.339,1.948,b+.219,s*1.357,2.091,b+.245,STEEL,'interior')
        m.box(s*1.295,1.59,b+.025,s*1.335,1.656,edge(1.65),'233540','interior')
        m.box(s*1.293,1.657,b+.029,s*1.348,1.672,edge(1.65),'7d8c93','interior')
        stripe(m,s,b+.027,b+.042,.925,2.906,'56636a',1.42)
        for j in range(3):
            stripe(m,s,b+.109,b+.446,1.091+.044*j,1.109+.044*j,'626f76',1.42)
        # Compact rear view cameras with folding, swept-back supports.
        q=b+.446
        m.rod((s*1.146,3.524,q),(s*1.369,3.578,q+.125),.026,BLACK,n=6)
        m.box(s*1.327,3.531,q+.026,s*1.412,3.622,q+.224,BLACK)
        for r,delta,col in ((.029,.025,'34414b'),(.022,.019,'101722'),(.016,.014,'3f7089')):
            m.disc((s*1.369,3.577,q+delta),(0,0,-1),r,col,n=12)
        m.disc((s*1.375,3.58,q+.011),(0,0,-1),.005,'c0e7ee',n=7)
        m.box(s*1.336,3.615,q+.043,s*1.406,3.637,q+.21,base)
    return at

def _seal(m,key,outline,at):
    # Seal the cut ends of the inner shell, with a thin, raised compression
    # gasket and a larger chamfer opening toward the driver.
    for a,c in zip(outline,outline[1:]+outline[:1]):
        div=ceil(max(abs(a[0]-c[0]),abs(a[1]-c[1]))/.119)
        for j in range(div):
            def p(index,dx,d):
                f=index/div
                x=a[0]+f*(c[0]-a[0])
                y=a[1]+f*(c[1]-a[1])
                return at(x*(1+dx),2.235+(y-2.235)*(1+dx*1.53),d)
            for r,R,z,Z,col,g,facing in [
                (0,.001,.045,-.047,'161d21','interior',-1),
                (.001,.064,-.047,-.085,'293540','interior',-1),
                (0,.009,.045,.048,'172328','body',1),
                (.009,.018,.048,.042,'4b575a','body',1),
                (.018,.024,.042,.032,'161b20','body',1)]:
                n=(-a[0],2.235-a[1],-.01) if r==0 and g=='interior' else (0,0,facing)
                m.face([p(j,r,z),p(j+1,r,z),p(j+1,R,Z),p(j,R,Z)],col,g,n)
            # Wrap the lining into the inner bead instead of leaving a gap
            # at the reveal where the windscreen turns toward the driver.
            if a[1]!=c[1]:
                s=1 if a[0]>0 else -1
                lo,hi=p(j,.064,-.085),p(j+1,.064,-.085)
                m.face([lo,hi,at(1.11*s,hi[1],-.083),at(1.11*s,lo[1],-.083)],
                       '263239','interior',(-s,0,-1))
    start,end=BONDS[key][0][0],BONDS[key][-1][0]
    for s in (-1,1):
        for y,cap,color in ((start,1.03,'3d4a56'),(end,3.09,'61707b')):
            h=2.235+(y-2.235)*(1+.064*1.53)
            X=[0,.38,.69,.94,1.11]
            for x,u in zip(X,X[1:]):
                m.face([at(s*x,h,-.085),at(s*u,h,-.085),at(s*u,cap,-.083),at(s*x,cap,-.083)],
                       color,'interior',(0,0,-1))

def front(m,key,b,tip):
    u=MODELS[key]
    sh=key=='sjt'
    green=key=='njql'
    base=YELLOW if sh else MILK if green else WHITE
    from aperture import cut
    outline=[(w,y) for y,w in BONDS[key]]+[(-w,y) for y,w in reversed(BONDS[key])]
    with cut(m,b,outline):
        at=cab_shell(m,key,b,tip)
    _seal(m,key,outline,at)
    def patch(shape,col,d=.009,g='body'):
        m.face([at(x,y,d) for x,y in shape],col,g,(0,0,1))
    def label(x,y,w,h,text,fg,bg,d=.028,g='body',font='din'):
        m.label([at(x+a*w/2,y+c*h/2,d) for a,c in ((-1,1),(-1,-1),(1,-1),(1,1))],text,fg,bg,g,font)
    def path(points,col,rad=.012,d=.022,g='body'):
        for (x,y),(X,Y) in zip(points,points[1:]):
            m.rod(at(x,y,d),at(X,Y,d),rad,col,g,n=6)
    def ribbon(cuts,col,d):
        # Variable width horizontal segments, subdivided where the rake changes.
        for s in (-1,1):
            for (a,l,r),(c,L,R) in zip(cuts,cuts[1:]):
                # Subdivide even a short rise when the mask splays rapidly.
                extra=round(max(abs(r-R),abs(l-L))/.07)
                ys=sorted(set([a]+[a+(c-a)*j/extra for j in range(1,extra)]+
                              [h for h,_ in PROFILE[key] if a<h<c]+[c]))
                def point(y,t):
                    f=(y-a)/(c-a)
                    t+=.49*t*(1-t)*max(0.,min(1.,(r+(R-r)*f-l-(L-l)*f-.65)*3.))
                    return s*((l+(L-l)*f)*(1-t)+(r+(R-r)*f)*t),y
                sub=max(1,round(max(r-l,R-L)/.114))
                for y,Y in zip(ys,ys[1:]):
                    for i in range(sub):
                        t,v=i/sub,(i+1)/sub
                        patch([point(y,t),point(y,v),point(Y,v),point(Y,t)],col,d)
    def mask(cuts,col,d):
        if cuts[-1][0]>1.69 and cuts[0][0]<2.876:
            with cut(m,b,outline,glaze=[GLASS,'203341']):
                ribbon([(y,0,w) for y,w in cuts],col,d)
        else:ribbon([(y,0,w) for y,w in cuts],col,d)
    if sh:
        # A long, oval windscreen with a pinched lower edge, sweeping yellow posts.
        mask([(1.264,.13),(1.29,.445),(1.364,.741),(1.461,.93),(1.608,1.068),
              (1.804,1.137),(2.218,1.166),(2.788,1.107),(3.042,1.051),
              (3.178,.981),(3.259,.816),(3.296,.462),(3.309,.12)],BLACK,.012)
        mask([(1.499,.172),(1.552,.597),(1.632,.864),(1.744,1.0),(1.873,1.054),
              (2.23,1.084),(2.665,1.048),(2.872,.996),(2.92,.875),(2.927,.147)],GLASS,.023)
        ribbon([(1.264,.13,.155),(1.29,.445,.482),(1.364,.741,.781),(1.461,.93,.974),
                (1.608,1.068,1.099),(1.804,1.137,1.159),(2.218,1.166,1.183)],'ffe599',.016)
        label(0,3.063,.624,.185,'1号线','ffe387',BLACK,.055,'light','bold')
        label(0,1.425,.573,.111,u['number'],'f8f8ef',BLACK,.051)
        # Road registration plate and the concealed emergency hitch.
        patch(rounded(0,.891,.51,.156,.021),BLACK,.016)
        label(0,.891,.47,.122,'沪SJ027','2b312d','ffe163',.028,'body','bold')
        ribbon([(.644,0,.279),(.663,0,.341),(.702,0,.365),(.718,0,.31)],'a56916',.009)
        mask([(.652,.237),(.668,.337),(.699,.348),(.711,.25)],WARM,.015)
    else:
        if green:
            mask([(1.006,.09),(1.045,.467),(1.143,.877),(1.368,1.143),
                  (1.611,1.237),(2.29,1.202),(2.824,1.15),(3.096,1.026),
                  (3.192,.865),(3.265,.52),(3.273,.13)],JADE,.012)
            mask([(1.143,.17),(1.208,.589),(1.331,.872),(1.577,1.078),
                  (1.896,1.126),(2.482,1.092),(2.932,1.028),(3.092,.929),
                  (3.182,.692),(3.204,.123)],BLACK,.021)
            mask([(1.469,.125),(1.522,.569),(1.628,.827),(1.817,.988),
                  (2.27,1.016),(2.764,.982),(2.839,.919),(2.868,.723)],GLASS,.032)
            label(0,1.357,.63,.102,u['number'],MILK,BLACK,.04)
        else:
            mask([(.985,.433),(1.022,.819),(1.105,1.104),(1.234,1.205),
                  (1.51,1.216),(1.811,1.171),(2.319,1.127),(2.868,1.055),
                  (3.084,.99),(3.19,.873),(3.225,.613)],BLACK,.013)
            mask([(1.481,.171),(1.514,.762),(1.588,.991),(1.709,1.073),
                  (2.228,1.036),(2.861,.968),(2.907,.872)],'203341',.026)
            ribbon([(1.005,.416,.453),(1.046,.836,.879),(1.131,1.081,1.116),
                    (1.264,1.16,1.184)],'bdcace',.029)
            label(0,1.228,.708,.127,u['number'],WHITE,BLACK,.033)
        label(0,3.007,.765,.183,('石杨路' if green else '鱼嘴'),'ffc563',BLACK,.074,'light','bold')
        # Centre maintenance door and low tow-cover catches.
        for s in (-1,1):
            path([(s*.55,.58),(s*.557,.751),(s*.502,.811),(s*.3,.832),(0,.832)],
                 PINE if green else 'acb5b9',.009,.012)
            patch(rounded(s*.391,.743,.126,.037,.008),'405057',.018)
            for i in range(4):
                x=.78+i*.069
                patch([(s*x,.653),(s*(x+.033),.653),(s*(x+.073),.793),(s*(x+.04),.793)],
                      '315c50' if green else '627079',.012)
    # Recessed lampholders, layered projector lenses and red rear markers.
    def housing(shape,col,d):
        # Curved holder must follow the outer corner of the nose.
        center=tuple(sum(row)/len(shape) for row in zip(*shape))
        for a,c in zip(shape,shape[1:]+shape[:1]):
            mid=tuple((x+y)/2 for x,y in zip(a,c))
            for u,v in ((a,mid),(mid,c)):
                U,V=(tuple((x+y)/2 for x,y in zip(center,p)) for p in (u,v))
                patch([center,U,V],col,d)
                patch([U,u,v,V],col,d)
    def eye(x,y,r,t,red=False):
        # Projectors nest in an annular spun bezel, followed by an optical
        # bowl with a front lens, day signature and separate hot centre.
        axis=(x*.382,.06,1)
        def rim(mult,z):return m._ring(at(x,y,t+z),axis,r*mult,18)
        shape=[(1.125,-.006,BLACKOUT),(1.086,.013,'53616a'),(1.01,.022,'c9d4da'),
               (.903,.019,'182124'),(.823,.009,'6d737b'),(.71,.013,'b8c6d0')]
        for (u,d,col),(v,D,_) in zip(shape,shape[1:]):
            p,q=rim(u,d),rim(v,D)
            for i in range(18):
                m.face([p[i-1],p[i],q[i],q[i-1]],col,normal=axis)
        m.face(rim(.719,.014),'842638' if red else 'a0b5c4','body',axis)
        stage='taillight' if red else 'headlight'
        m.face(rim(.67,.019),'eb2933' if red else 'ffecc0',stage,axis)
        m.face(rim(.478,.024),'ff8a6e' if red else 'fffef9',stage,axis)
        m.face(rim(.59,.029),'ffd7c52a' if red else '81b6d32a','glass',axis)
        # Fine, cold glint on the lens even with the lights turned off.
        m.disc(at(x-r*.266,y+r*.328,t+.036),axis,r*.128,'e7f9ff',n=9)
    for s in (-1,1):
        def mir(seq):return [(s*x,y) for x,y in seq]
        if sh:
            housing(mir([(.694,1.047),(.733,.992),(.923,1.005),(1.092,1.16),(1.189,1.47),
                       (1.057,1.396),(.805,1.259),(.694,1.162)]),MASK,.027)
            eye(s*.831,1.125,.102,.046)
            eye(s*1.018,1.257,.068,.051,True)
            path(mir([(.749,1.036),(.889,1.049),(1.057,1.206),(1.138,1.377)]),
                 'ffebc8',.016,.048,'headlight')
        elif green:
            housing(mir([(.741,1.084),(.817,1.016),(1.026,1.052),(1.161,1.193),
                       (1.236,1.497),(1.085,1.409),(.862,1.272)]),BLACK,.036)
            eye(s*.916,1.161,.098,.057)
            eye(s*1.091,1.269,.062,.062,True)
            path(mir([(.819,1.05),(.994,1.079),(1.127,1.218),(1.191,1.401)]),
                 'e3fff0',.014,.056,'headlight')
        else:
            housing(mir([(.607,1.201),(.702,1.139),(.937,1.171),(1.112,1.335),
                       (1.145,1.495),(.956,1.451),(.69,1.334)]),'384958',.035)
            eye(s*.777,1.259,.089,.061)
            eye(s*.978,1.328,.06,.061,True)
            path(mir([(.645,1.197),(.744,1.172),(.938,1.203),(1.076,1.329),(1.113,1.433)]),
                 'edf7ff',.015,.054,'headlight')
        # Small side repeater.
        m.box(1.416*s,1.347,b+.301,1.42*s,1.399,b+.414,'f6a122')
    # Black frit under the glass.
    dash=[(1.549,.366),(1.596,.657),(1.646,.77),(1.673,.806)] if sh else (
         [(1.547,.426),(1.593,.638),(1.68,.776),(1.7,.797)] if green else
         [(1.541,.616),(1.591,.841),(1.65,.93),(1.672,.936)])
    mask(dash,'1a2c39',.042)

    if sh:
        # Diagonally parked sweep arm below the running number display.
        blade=[(-.419,1.692),(-.132,1.764),(.19,1.836),(.495,1.921),(.886,2.033)]
        path(blade,BLACKOUT,.019,.076)
        path([(x,y+.012) for x,y in blade],'526471',.007,.091)
        m.disc(at(.16,1.828,.094),(.03,.32,1),.026,'738592',n=14)
        path([(-.81,1.77),(-.556,1.881),(-.181,1.934),(.171,1.828)],BLACKOUT,.015,.067)
        path([(-.008,1.888),(.171,1.828)],'52646e',.01,.085)
        m.disc(at(-.81,1.77,.07),(-.28,.15,1),.037,'394e58')
    else:
        # Pantographic wipers on the two Puzhen fleets.
        l=-.72
        for x in (l,l+.046):
            path([(x,1.668),(x+.216,1.84),(.047+x-l,2.08),(.169+x-l,2.138)],BLACKOUT,.013,.066)
            m.disc(at(x,1.667,.067),(0,.15,1),.031,'475560')
        path([(.134,1.622),(.171,1.986),(.195,2.279),(.236,2.657)],BLACKOUT,.021,.079)
        path([(.205,1.973),(.212,2.041),(.217,2.289)],'748694',.008,.084)
        m.disc(at(.185,2.14,.094),(.055,.243,1),.025,'69818b',n=14)
    # Upper visor and running marker.
    m.box(-.125,3.602,b+.142,.125,3.681,b+.479,base)
    m.box(-.097,3.627,b+.48,.097,3.668,b+.495,'f9f0de','headlight')

def decorate(m,key,s,lo,hi,cab):
    length=hi-lo
    if length<.58:return
    z=(lo+hi)/2
    if key=='njql':
        # Successive grass-green strokes, kept within the solid sill panel.
        for j in range(24):
            def point(i,h):
                t=i/24
                return s*1.428,1.342+.071*sin(2*pi*t)+h,lo+.038+(length-.076)*t
            for h,H,c in [(-.105,0,JADE),(0,.035,PINE),(.035,.114,MILK)]:
                m.face([point(j,h),point(j,H),point(j+1,H),point(j+1,h)],c,normal=(s,0,0))
    if length<1.31:return
    text,bg,fg={'sjt':('松江有轨电车',YELLOW,'433b33'),
                'njhx':('河西有轨电车',WHITE,'324352'),
                'njql':('麒麟有轨电车',JADE,'173d33')}[key]
    y=1.247 if key!='njql' else 1.144
    w=min(1.09,length-.22)
    m.label(side(s,z,y,w,.158,1.436),text,fg,bg)
    if key=='sjt':
        m.label(side(s,z,1.114,.956,.057,1.436),'SONGJIANG TRAM',fg,bg,font='din')
    if length>1.85:
        for t in (-1,1):
            m.disc((s*1.427,1.052,z+t*(length/2-.172)),(s,0,0),.026,'697683',n=6)
