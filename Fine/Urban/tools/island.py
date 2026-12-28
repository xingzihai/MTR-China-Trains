"""Pearl River & Hainan low-floor fleet. Lofted fronts, side graphics, running lamps."""
from math import sin,cos,pi
from coaches import side

GREEN='67b633'
JADE='228c56'
MINT='98d442'
TEAL='029596'
TURQ='12c1e8'
BLUE='0785c5'
SEA='15599c'
SIL='d9dfe2'
WHT='f3f6f6'
SHADOW='5a6671'
RIM='111b26'
BLACK='101822'
NIGHT='263446'

MODELS={
    'nh':dict(city='佛山',line='南海有轨电车1号线',mapCode='南海',model='SFY05',number='NH108',
        kind='tram',accent='61a53a',head=12.08,mid=11.03,nose=2.63,
        consist='HPT',doors=2,headDoors=2,doorwidth=1.32,
        bands=[(1.10,SIL),(1.225,JADE),(1.49,GREEN),(1.58,MINT),(1.64,SIL),(2.89,RIM),(3.09,SIL)],
        seat='row',seatcolor='77bb52',pole='9eb1b7',door='1a2634',door_trim='80c742',
        start='𧒽岗',via=['华翠路','夏东','平南','玉器街','三山新城北','林岳西'],dest='林岳东',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-165-T.html',
                 'https://www.china-emu.cn/UrbanRails/Line/440681/',
                 'https://www.jprailfan.com/newtransit/rail/rnt10.php',
                 'https://www.fsonline.com.cn/FS_PLUS/1080356.html?alias=home'],
        note='三模块全铰接车，银灰车体与两道绿色腰带相接。中间模块装受电弓。'),
    'gm':dict(city='佛山',line='高明氢能示范线',mapCode='高明',model='SFY06',number='GM104',
        kind='tram',demo=True,accent='008d81',head=12.08,mid=11.03,nose=2.68,
        consist='HMT',doors=2,headDoors=2,doorwidth=1.32,
        bands=[(1.04,TEAL),(1.11,MINT),(1.60,WHT),(2.865,RIM),(3.035,WHT),(3.09,TEAL)],
        seat='row',seatcolor='139496',pole='bdc6c8',door='1a2736',door_trim='b0dc54',
        start='沧江路',via=['跃华路','怡乐路','荷城','文化中心','明湖公园','体育中心'],dest='智湖',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-660-T.html',
                 'https://m.thepaper.cn/newsDetail_forward_5109775',
                 'https://zh.wikipedia.org/wiki/高明区现代有轨电车示范线',
                 'https://m.jiemian.com/article/11538092.html'],
        note='历史示范车型。使用氢燃料电池，车侧有绿叶与花纹，沿线无接触网。线路于 2024 年 8 月 6 日暂停运营。'),
    'sytr':dict(city='三亚',line='有轨电车1号线',mapCode='T1',model='长客储能式低地板电车',number='T106',
        kind='tram',accent='048ed0',head=7.70,mid=6.65,nose=2.49,consist='HMMMT',
        lengths=[7.70,6.65,4.35,6.65,7.70],doorsList=[1,2,0,2,1],doors=2,headDoors=1,doorwidth=1.30,
        bands=[(1.13,SEA),(1.38,BLUE),(1.55,TURQ),(1.65,WHT),(2.86,RIM),(3.012,BLUE),(3.09,TURQ)],
        seat='row',seatcolor='158acc',pole='94b7c1',door='182d3e',door_trim='16c3e0',
        start='三亚火车站',via=['凤凰路','水城路','解放路','友谊街','迎宾路','光明街'],dest='建港路',
        sources=['https://gzw.gz.gov.cn/qy/qydt/content/post_6833056.html',
                 'https://www.china-emu.cn/UrbanRails/Line/460201/',
                 'https://m.cnr.cn/hainan/xw/tp/20200818/t20200818_525213473.shtml',
                 'https://www.sanya.gov.cn/sanyasite/syyw/202612/594ce7265a1d4adf9f62a6b1996b6a5d.shtml'],
        note='海蓝色五模块储能电车。车身绘有白色浪花，区间无接触网。按游戏乘降空间调整门宽和模块长度。')
}

# Cab stations are (height, recession from the front, depth of rolled edge,
# half-width). The roof terminates at the same cross-section as the passenger bay.
CROWN=[(3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),
       (3.582,.87),(3.608,.51),(3.616,0)]
SECTIONS={
'nh':[(.465,.375,.58,1.212),(.573,.222,.63,1.335),(.727,.137,.628,1.403),
      (.906,.125,.609,1.42),(1.07,.116,.61,1.42),(1.29,.128,.625,1.42),
      (1.53,.164,.64,1.42),(1.68,.193,.65,1.42),(2.03,.278,.68,1.42),
      (2.46,.419,.675,1.42),(2.86,.59,.66,1.42),(3.09,.698,.66,1.42)],
'gm':[(.463,.430,.617,1.218),(.548,.311,.62,1.309),(.719,.217,.639,1.391),
      (.906,.186,.657,1.42),(1.08,.152,.668,1.42),(1.27,.146,.682,1.42),
      (1.48,.173,.693,1.42),(1.68,.206,.701,1.42),(2.03,.286,.712,1.42),
      (2.51,.451,.717,1.42),(2.86,.621,.74,1.42),(3.09,.761,.73,1.42)],
'sytr':[(.453,.597,.598,1.208),(.578,.299,.671,1.325),(.743,.139,.68,1.4),
        (.91,.104,.692,1.42),(1.104,.141,.715,1.42),(1.30,.203,.731,1.42),
        (1.53,.292,.772,1.42),(1.72,.366,.799,1.42),(2.05,.501,.818,1.42),
        (2.52,.713,.799,1.42),(2.859,.884,.798,1.42),(3.09,1.023,.795,1.42)]}
FOREHEAD={'nh':[.749,.865,.999,1.14,1.305,1.47,1.613],
          'gm':[.824,.938,1.08,1.197,1.349,1.518,1.704],
          'sytr':[1.086,1.210,1.341,1.454,1.572,1.673,1.825]}
TAPER=[(0,0),(.24,.009),(.45,.033),(.618,.074),(.733,.126),(.816,.196),
       (.895,.308),(.941,.428),(.975,.568),(.994,.753),(1,1)]

def _curve(points):
    """Midpoint Hermite subdivision, zero tangents at local section extrema."""
    out=[]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        left=points[i-1] if i else a
        right=points[i+2] if i+2<len(points) else b
        def mid(l,x,y,r):
            f=y-x
            def slope(d):
                return 2*f*d/(f+d) if d*f>0 else 0
            return (x+y)/2+(slope(x-l)-slope(r-y))/8
        out.extend((a,tuple(mid(*v) for v in zip(left,a,b,right))))
    return out+[points[-1]]

def _loft(m,key,b,tip):
    ocean=key=='sytr'
    base=BLUE if ocean else WHT if key=='gm' else SIL
    seq=SECTIONS[key]
    rows=_curve(seq+[(y,d,min(.63,tip-b-d-.055),x) for (y,x),d in zip(CROWN,FOREHEAD[key])])
    taper=TAPER[:3]+_curve(TAPER[3:])
    # Trim recess in the cab flanks; the joint itself still meets the body at 1.42.
    rows=[(h,r,d,min(1.406,w)) for h,r,d,w in rows]
    def point(u,j,s):
        y,r,d,w=rows[j]
        f,v=taper[u]
        return (s*w*f,y,tip-r-d*v)
    low,high=seq[7][0],seq[10][0]
    for s in (-1,1):
        for j in range(len(rows)-1):
            y=rows[j][0]
            shade=base
            if y<seq[1][0]: shade='343e45'
            elif y<seq[2][0]: shade=SEA if ocean else SHADOW
            elif y>=3.54: shade='b7c2ca'
            for u in range(len(taper)-1):
                c=RIM if 3.09<=y<3.322 and not ocean and u<9 else shade
                pts=[point(u,j,s),point(u+1,j,s),point(u+1,j+1,s),point(u,j+1,s)]
                m.face(pts,c,normal=(s,.2 if y>3.09 else 0,1))
                # Continuous A-pillar, lower apron and roof lining facing the operator.
                if .9<=y<3.322:
                    liner='384754' if low<=y<high else ('b6c1c9' if y>=high else '4c5a64')
                    m.face([(x*.953,h,z-.048) for x,h,z in pts],liner,normal=(-s,-.2 if y>=3.09 else 0,-1))
            if low<=y<high:continue
            def flank(k):
                x,h,z=point(-1,k,s)
                return [(x,h,z),(x,h,b+.057),(s*min(1.42, x*s*1.01),h,b)]
            a,d=flank(j),flank(j+1)
            for k in range(2):
                m.face([a[k],a[k+1],d[k+1],d[k]],shade,normal=(s,0,0))
            if .9<=y<3.322:
                m.face([(x*.953,h,max(z-.048,b)) for x,h,z in [a[0],a[-1],d[-1],d[0]]],
                       liner,'interior',(-s,0,0))
        # Close the underside of the crown ahead of the common ceiling panel.
        top=next(j for j,r in enumerate(rows) if r[0]==3.322)
        ridge=[point(i,top,s) for i in range(len(taper))]
        arch=[(x*.953,h,z-.048) for x,h,z in ridge]
        m.face([(0,3.322,b)]+arch+[(arch[-1][0],3.322,b)],'bcc8ce','interior',(0,-1,0))
        y=rows[0][0]
        m.face([(0,y,b)]+[point(i,0,s) for i in range(len(taper))]+[(s*rows[0][3],y,b)],RIM,normal=(0,-1,0))
        # The side lights are cut through both skins. Their leading edges track
        # the sloped A-pillars, with a return moulding between the two faces.
        end=tip-(1.78 if ocean else 1.44)
        sidewin=[(b+.14,1.737),(end+.246,1.737),(end+.285,1.746),(end+.323,1.774),
                 (end+.342,1.811),(end+.342,1.835),(end+.006,2.705),(end-.015,2.744),
                 (end-.043,2.77),(end-.084,2.785),(b+.143,2.785),(b+.111,2.779),
                 (b+.085,2.761),(b+.069,2.737),(b+.064,2.708),(b+.064,1.814),
                 (b+.07,1.784),(b+.086,1.76),(b+.112,1.743)]
        def strip(pts,paint,x=1.414):
            m.face([(s*x,h,z) for z,h in pts],paint,normal=(s,0,0))
        cuts=[point(-1,j,s) for j,row in enumerate(rows) if low<=row[0]<=high]
        def frame(inner):
            x=1.406*(.953 if inner else 1)
            shift=.048 if inner else 0
            a=[(s*x,h,z-shift) for _,h,z in cuts]
            # Triangulate from a rectangle to the rounded window using four fans.
            far=[(s*x,h,b) for h in (low,high)]
            ring=[(s*x,h,z) for z,h in sidewin]
            color,group,n=('50606c','interior',(-s,0,0)) if inner else (RIM,'body',(s,0,0))
            def f(pts):m.face(pts,color,group,n)
            f([ring[0],far[0],a[0],ring[1]])
            f([a[0]]+ring[1:6])
            f([ring[5]]+a+[ring[6]])
            f([a[-1]]+ring[6:10])
            f([ring[9],a[-1],far[1],ring[10]])
            f([far[1]]+ring[10:15])
            f([ring[14],far[1],far[0],ring[15]])
            f([far[0]]+ring[15:]+[ring[0]])
            m.face(ring,'93b4be38' if inner else '203b506c','glass',n)
            return ring
        outer,inner=frame(False),frame(True)
        for i in range(len(outer)):
            _,h,z=outer[i]
            m.face([outer[i-1],outer[i],inner[i],inner[i-1]],'1f2a33',normal=(0,2.25-h,(end+b)*.5-z))
        m.box(s*1.304,1.685,b+.015,s*1.35,1.726,end+.237,'273844','interior')
        m.box(s*1.331,1.73,b+.295,s*1.415,2.81,b+.33,RIM)
        m.box(s*1.339,2.638,b+.067,s*1.412,2.658,end+.026,'445864')
        strip([(b+.023,.91),(b+.038,.91),(b+.038,3.083),(b+.023,3.083)],'7c8891')
        strip([(b+.078,1.45),(b+.14,1.45),(b+.14,1.612),(b+.078,1.612)],SHADOW)
        strip([(b+.094,1.457),(b+.121,1.457),(b+.121,1.602),(b+.094,1.602)],SIL,1.419)
        for i in range(4):
            lo=b+.15+i*.087
            strip([(lo,.787),(lo+.041,.787),(lo+.08,.889),(lo+.039,.889)],RIM,1.412)
        c=GREEN if key=='nh' else TEAL if key=='gm' else TURQ
        head=tip-(1.25 if ocean else 1.08)
        strip([(b,1.143),(head,1.16),(head-.20,1.42),(b,1.51)],c,1.409)
        strip([(b,1.515),(head-.202,1.427),(head-.25,1.465),(b,1.579)],MINT if key!='sytr' else WHT,1.409)
        # Flush rear-view camera in the rounded shoulder. Recessed glass and
        # chamfered protective hood remain inside the tram's loading gauge.
        z=tip-(1.13 if ocean else .866 if key=='gm' else .807)
        m.rod((s*1.297,2.719,z-.235),(s*1.375,2.612,z+.04),.022,SHADOW,n=8)
        m.rod((s*1.38,2.612,z),(s*1.334,2.612,z+.134),.038,RIM,n=12)
        for off,r,c in [(.001,.033,'82909a'),(.004,.028,BLACK),(.007,.022,'25537a'),(.010,.013,'132938')]:
            m.disc((s*(1.38+off*.34),2.612,z-off),(s*.34,0,-1),r,c,n=12)
    def at(x,y,lift=.016):
        k=next(i for i,r in enumerate(rows[1:]) if r[0]>=y)
        h,r,d,w=rows[k];H,R,D,W=rows[k+1]
        f=(y-h)/(H-h)
        u=abs(x)/(w+(W-w)*f)
        i=next(i for i in range(len(taper)-1) if taper[i+1][0]>=u)
        a,v=taper[i]; A,V=taper[i+1]
        return (x,y,tip-r-(R-r)*f-(d+(D-d)*f)*(v+(V-v)*(u-a)/(A-a))+lift)
    return at

def desk(key):
    return (1.30 if key=='sytr' else 1.34,0.)

def front(m,key,b,tip):
    from aperture import cut
    data=MODELS[key]
    ocean=key=='sytr'
    hydrogen=key=='gm'
    accent=TEAL if hydrogen else BLUE if ocean else GREEN
    def panel(pts,c,lift=.012,g='body'):
        m.face([at(x,y,lift) for x,y in pts],c,g,(0,0,1))
    def fill(rows,c,lift=.014):
        slices=[0,.36,.59,.77,.881,.96,1]
        for s in (-1,1):
            for (y,w),(Y,W) in zip(rows,rows[1:]):
                for l,r in zip(slices,slices[1:]):
                    panel([(s*l*w,y),(s*r*w,y),(s*r*W,Y),(s*l*W,Y)],c,lift)
    def text(x,y,w,h,string,fg,bg,off=.042,g='body',font='bold'):
        m.label([at(x+dx*w/2,y+dy*h/2,off) for dx,dy in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                string,fg,bg,g,font)
    def line(pts,w,c,d=.044,group='body'):
        for a,b in zip(pts,pts[1:]):
            m.rod(at(*a,d),at(*b,d),w,c,group,n=6)
    # Continuous rounded glazing across two related Sifang noses and the
    # more raked, rounded window of the Changchun-built Sanya tram.
    if ocean:
        mask=[(.893,.47),(.948,.691),(1.106,.783),(1.3,.881),(1.53,.959),(1.72,1.018),
              (2.05,1.107),(2.52,1.164),(2.859,1.175),(3.09,1.093),(3.175,1.008),(3.274,.846)]
        glass=[(1.455,.496),(1.532,.738),(1.72,.861),(2.05,.971),(2.52,1.048),(2.806,1.032),(2.877,.952)]
    elif hydrogen:
        mask=[(1.044,.50),(1.094,.654),(1.27,.803),(1.48,.912),(1.68,.993),
              (2.03,1.066),(2.51,1.143),(2.86,1.181),(3.09,1.173),(3.175,1.125),(3.30,1.02)]
        glass=[(1.473,.63),(1.557,.823),(1.68,.857),(2.03,.952),(2.51,1.004),(2.834,1.065),(2.889,.985)]
    else:
        mask=[(1.13,.8),(1.228,.971),(1.29,1.007),(1.53,1.06),(1.68,1.087),
              (2.03,1.115),(2.46,1.147),(2.86,1.178),(3.09,1.184),(3.175,1.14),(3.30,1.028)]
        glass=[(1.503,.784),(1.562,.923),(1.68,.963),(2.03,.99),(2.46,1.015),(2.86,1.068),(2.892,.976)]
    # Rounded clear aperture set within the black ceramic band. Clip the
    # underlying shells and enamel independently of wipers and lamp units.
    if ocean:
        edge=[(1.64,.603),(1.657,.704),(1.736,.792),(2.05,.902),(2.51,.985),(2.71,.974),(2.764,.949),(2.782,.899)]
    elif hydrogen:
        edge=[(1.624,.659),(1.641,.735),(1.701,.795),(2.02,.894),(2.745,.977),(2.787,.96),(2.81,.91)]
    else:
        edge=[(1.64,.802),(1.658,.865),(1.712,.91),(2.746,.994),(2.789,.98),(2.82,.95),(2.833,.894)]
    outline=[(w,y) for y,w in edge]+[(-w,y) for y,w in reversed(edge)]
    with cut(m,b,outline,glaze=['23374b']):
        at=_loft(m,key,b,tip)
        fill(mask,RIM)
        fill(glass,'23374b',.027)
    # The aperture return joins the inner pillar mouldings to the pane.
    # Break long edges along the camber of the window and the cant of the shell.
    rim=[]
    for (x,y),(X,Y) in zip(outline,outline[1:]+outline[:1]):
        steps=1+int(max(abs(X-x),abs(Y-y))/.145)
        rim.extend((x+(X-x)*i/steps,y+(Y-y)*i/steps) for i in range(steps))
    for i,(x,y) in enumerate(rim):
        X,Y=rim[i-1]
        m.face([at(X,Y,.027),at(x,y,.027),at(x,y,-.086),at(X,Y,-.086)],
               '182632',normal=(-x,2.2-y,0))
    fill([glass[0],glass[1]],'192c3b',.033)
    fill([glass[-2],glass[-1]],'345165',.032)
    text(0,3.063,1.28,.202,data['dest'],'ffbe52','0f1825',.047,'light')
    text(0,1.294 if ocean else 1.351,.515,.114,data['number'],'f6f6f3',RIM,.041,font='din')
    # Two wiper arms, pivot collars and a short stainless window seal.
    for s in (-1,1):
        x=s*.412; h=1.549 if ocean else 1.59
        tilt=(0,.39 if ocean else .22,1)
        m.rod(at(x,h,.022),at(x,h,.056),.046,'434d56',n=12)
        m.disc(at(x,h,.073),tilt,.034,BLACK,n=14)
        m.disc(at(x,h,.076),tilt,.015,'acbac0',n=6)
        line([(x,h),(x+.092,h+.311),(x+.181,h+.613)],.014,'0e1620',.056)
        line([(x+.113,h+.276),(x+.181,h+.613),(x+.255,h+1.031)],.015,BLACK,.061)
        line([(x+.126,h+.276),(x+.195,h+.611),(x+.268,h+1.029)],.005,'6c7d85',.068)
        m.disc(at(x+.181,h+.613,.083),tilt,.019,'617482',n=10)
        m.disc(at(x+.181,h+.613,.087),tilt,.009,RIM,n=10)
        def local(pts):return [(s*x,y) for x,y in pts]
        if ocean:
            wing=[(.68,.85),(.899,.984),(1.016,1.23),(1.116,1.52),(1.216,1.94),(1.25,2.195)]
            paints=(WHT,TURQ)
            way=[(.805,.93),(.956,1.106),(1.079,1.349),(1.191,1.605),(1.259,1.802)]
            lamps=[(.933,1.051,.064),(1.015,1.21,.077),(1.101,1.397,.058)]
        elif hydrogen:
            wing=[(.54,.923),(.767,1.033),(.945,1.26),(1.069,1.595),(1.183,2.024),(1.253,2.44)]
            paints=(TEAL,MINT)
            way=[(.787,.863),(.91,1.01),(1.012,1.194),(1.13,1.43),(1.194,1.592)]
            lamps=[(.877,.953,.053),(.973,1.118,.071),(1.083,1.31,.08)]
        else:
            wing=[(.051,1.025),(.485,1.031),(.875,1.09),(1.086,1.285),(1.188,1.53),(1.262,1.866)]
            paints=(GREEN,MINT)
            way=[(.77,.891),(.931,.931),(1.068,1.032),(1.173,1.171),(1.236,1.307)]
            lamps=[(.861,.924,.067),(1.016,.993,.077),(1.143,1.136,.065)]
        wing=_curve(wing)
        for (x,y),(X,Y) in zip(wing,wing[1:]):
            for i,paint in enumerate(paints):
                d=.041 if i==0 else .019
                o=i*.066
                panel(local([(x+o,y-o),(X+o,Y-o),(X+o+d,Y-o-d),(x+o+d,y-o-d)]),paint,.025)
        # Sculpted lamp pod with three recessed bezels and separate running
        # and rear markers for reversed workings.
        line(local(way),.103,RIM,-.027)
        for j,(x,y,r) in enumerate(lamps):
            # A recessed projector cup with a rolled satin lip, a dark
            # annulus and independently lit centres. Follow the nose rake.
            cool=j<2
            def circle(rad,lift):
                return [at(s*(x+rad*cos(i*pi/8)),y+rad*sin(i*pi/8),lift) for i in range(16)]
            last=circle(r+.018,.038)
            for rad,d,color in [(r+.011,.104,'6a7b86'),(r+.004,.105,'d7e0e0'),
                                (r*.87,.098,'122535')]:
                ring=circle(rad,d)
                for i in range(len(ring)):
                    m.face([last[i-1],last[i],ring[i],ring[i-1]],color,normal=(s*.26,.16,1))
                last=ring
            m.face(last,'fdf6ce' if cool else 'ef283f','headlight' if cool else 'taillight',(s*.26,.16,1))
            m.face(circle(r*.53,.107),'f8fcff' if cool else 'ff6063',
                   'headlight' if cool else 'taillight',(s*.26,.16,1))
        line(local([(.08,.722),(.538,.731),(.801,.754),(1.044,.811),(1.183,.92)]),.026,BLACK,.022)
        line(local([(.04,.669),(.527,.683),(.868,.72),(1.131,.777)]),.017,'b5c4c8',.025)
        for j in range(3):
            yy=.835+.054*j
            panel(local([(.185,yy),(.604,yy+.017),(.604,yy+.04),(.185,yy+.023)]),BLACK,.027)
    if hydrogen:
        text(0,1.174,.185,.132,'H2','bde775',RIM,.046)
    if ocean:
        line([(-.441,1.15),(-.27,1.105),(0,1.088),(.27,1.106),(.441,1.15)],.017,TURQ,.043)
    else:
        line([(-.393,1.445),(.0,1.437),(.393,1.445)],.012,accent,.042)

def decorate(m,key,s,lo,hi,cab):
    span=hi-lo
    if span<.84:return
    z=(lo+hi)/2
    def dab(points,color,d=1.429):
        m.face([(s*d,y,x) for x,y in points],color,normal=(s,0,0))
    if key=='nh':
        if span>1.74:
            m.label(side(s,z,1.35,1.235,.191,1.43),'南海有轨电车','ffffff',GREEN)
        for d in (-1,1):
            for j in range(3):
                a=z+d*(span*.5-.09-j*.083)
                dab([(a-.038,1.234),(a+.031,1.234),(a+.12,1.473),(a+.051,1.473)],'87c541')
    elif key=='gm':
        # A chain of flowers and paired leaves on the white body panel.
        for j in (-1,1):
            pivot=z+j*(span*.5-.267)
            for n in range(5):
                a=2*pi*n/5+.167
                def petal(r,t):
                    return pivot+r*cos(a)-t*sin(a),1.346+r*sin(a)+t*cos(a)
                dab([petal(r,t) for r,t in ((0,0),(.09,.045),(.165,.035),(.188,0),(.164,-.033),(.102,-.05))],
                    TEAL if n%2 else MINT)
            m.disc((s*1.435,1.346,pivot),(s,0,0),.039,'e3b740',n=9)
        if span>2.22:
            m.label(side(s,z,1.336,1.17,.2,1.434),'高明  H2  氢能',TEAL,WHT)
    else:
        def wave(j):
            x=lo+.065+(span-.13)*j/20
            y=1.355+.152*sin(2*pi*j/20)
            return x,y
        for j in range(20):
            a,c=wave(j); b,d=wave(j+1)
            dab([(a,c),(a,c+.05),(b,d+.05),(b,d)],WHT)
            dab([(a,c-.042),(a,c-.075),(b,d-.075),(b,d-.042)],'79ddf3')
        if span>1.64:
            m.label(side(s,z,1.022,1.15,.16,1.43),'三亚  SANYA',WHT,SEA)
