"""Chongqing's standard-B DKZ40 and mountain-profile As DKZ108."""
from math import cos, sin, pi
from coaches import side
from chengdu import _CabPress, _window, _fair, _liner, _laminate

SILVER='b9bec1'
MASK='171d26'
BLACK='10141d'
STEEL='7c8791'
WHITE='edf1f2'
RED='df1b30'
VIOLET='70419b'
MOD1=[(1.01,'878e93'),(1.816,SILVER),(2.867,'4c5358'),(3.09,SILVER)]
MOD10=[(1.02,'bbbec1'),(1.531,WHITE),(1.71,VIOLET),
       (1.74,WHITE),(1.79,'9260ad'),(1.865,WHITE),(2.872,'343e47'),(3.09,WHITE)]
MODELS={
 'cq1':dict(city='重庆',line='1',model='DKZ40',train='B',doors=4,head=20.14,mid=19.52,nose=2.44,
            bands=MOD1,door='b4babe',accent='e0182e',seat='94a7b3',number='010061',
            dest='朝天门',start='璧山',via=['大学城','双碑','磁器口','沙坪坝','大坪','两路口'],
            consist='HPMMPT',sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-336-T.html',
              'https://www.china-emu.cn/UrbanRails/Line/500010/',
              'https://commons.wikimedia.org/wiki/File:Train_Line_1_CRT_at_Shuangbei.jpg'],
            note='红色弧面车头，偏置式逃生门与三角形灯组。'),
 'cq10':dict(city='重庆',line='10',model='DKZ108',train='As',doors=4,head=21.0,mid=20.0,nose=2.71,
             bands=MOD10,door='bands',accent=VIOLET,seat='9672b4',number='100241',
             dest='王家庄',start='兰花路',via=['七星岗','曾家岩','红土地','重庆北站北广场','江北机场T3航站楼','中央公园'],
             consist='HPMMPT',sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-502-T.html',
              'https://www.china-emu.cn/UrbanRails/Line/500100/',
              'https://zfcxjw.cq.gov.cn/zjzj/tszj/gdjt/202211/t20221128_11340152.html',
              'https://cq.cri.cn/20171226/8836a10d-c038-2b2b-4647-89a5cc0b16b0.html'],
             note='山地 As 型车，紫罗兰腰线与横贯式灯带。')
}

def mix(rows,t):
    for (a,x),(b,y) in zip(rows,rows[1:]):
        if t<=b:return x+(y-x)*max(0,(t-a)/(b-a))
    return rows[-1][-1]

# Nose projection from the coupling plane. The two windshields differ in
# inclination, plan radius, window proportions and opening at the roof.
PROW=[(.86,.507),(1.04,.403),(1.25,.338),(1.60,.309),(1.90,.315),
      (2.31,.36),(2.72,.436),(3.09,.531),(3.175,.557),(3.322,.625),
      (3.454,.738),(3.54,.846),(3.582,.96),(3.608,1.13),(3.616,1.25)]
PROW10=[(.86,.501),(1.1,.388),(1.38,.305),(1.58,.294),(1.86,.34),
        (2.18,.409),(2.68,.54),(3.09,.661),(3.175,.701),(3.322,.789),
        (3.454,.904),(3.54,1.035),(3.582,1.18),(3.608,1.31),(3.616,1.39)]
BEVEL=[(0,0),(.45,.003),(.82,.013),(1.048,.038),(1.18,.08),
       (1.277,.144),(1.351,.234),(1.397,.349),(1.42,.509)]
BEVEL10=[(0,0),(.5,.006),(.87,.027),(1.103,.064),(1.19,.101),
         (1.275,.164),(1.353,.255),(1.403,.390),(1.42,.573)]
ARCH=[(.86,1.42),(3.09,1.42),(3.175,1.417),(3.322,1.38),
      (3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,.001)]

def desk(key):
    return (1.32,0.) if key=='cq10' else (1.35,-.35)


def front(m,key,root,end):
    mesh=m
    if key=='cq10':
        front=[_window(1.91,2.809,-.812,.812,-1.009,1.009,.065)]
        sides=[_window(1.948,2.751,.235,.731,.235,.731,.041),
               _window(1.954,2.72,.985,1.264,.985,1.264,.038)]
    else:
        # Off-centre escape hatch and a sliding quarter-light on both sides.
        front=[_window(1.847,2.804,-.946,.23,-.967,.23,.064),
               _window(1.855,3.071,.409,.948,.409,.986,.048)]
        sides=[_window(1.957,2.774,.253,.491,.253,.491,.045),
               _window(1.968,2.77,.566,1.027,.566,.98,.056)]
    m=_CabPress(mesh,root,front,sides)
    modern=key=='cq10'
    spec=MODELS[key]
    pro=_fair(PROW10 if modern else PROW)
    bevel=_fair(BEVEL10 if modern else BEVEL)
    upper=_fair(ARCH)
    def nose(x,y,h=0):
        w=mix(upper,y)
        return x,y,end-mix(pro,y)-mix(bevel,abs(x)*1.42/w)*w/1.42+h
    def patch(rows,col,h=.006,n=6,g='body'):
        # Rows specify left and right x at each height. Fit to the curved shell.
        for (y0,l0,r0),(y1,l1,r1) in zip(rows,rows[1:]):
            for i in range(n):
                a,b=i/n,(i+1)/n
                m.face([nose(x,y,h) for x,y in [(l0+(r0-l0)*a,y0),(l0+(r0-l0)*b,y0),
                         (l1+(r1-l1)*b,y1),(l1+(r1-l1)*a,y1)]],col,g,(0,0,1))
    def band(rows,col,h=.006,n=10,g='body'):
        patch([(y,-w,w) for y,w in rows],col,h,n,g)
    def rect(x,X,y,Y,col,h,g='body',n=3):
        patch([(y,x,X),(Y,x,X)],col,h,n,g)
    def text(x,y,w,b,s,c,bg,h=.04,g='body',f='din'):
        m.label([nose(x+u*w*.5,y+v*b*.5,h) for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]],s,c,bg,g,f)
    def lamp(x,y,r,h,g,marker=False):
        axis=(.27*x,.055,1)
        old=None
        for offs,R,c in [(0,1.08,''),(.009,.96,'898f9a'),(.016,.785,'202f3b'),
                         (.022,.724,'621629' if marker else 'ced6dd')]:
            ring=[nose(x+r*R*cos(i*pi/7),y+r*R*sin(i*pi/7),h+offs) for i in range(14)]
            if old:
                for i in range(14):
                    m.face([old[i-1],old[i],ring[i],ring[i-1]],c,normal=axis)
            old=ring
        m.face(old,'ff2432' if marker else 'fff9e0',g,axis)
        if not marker:
            m.disc(nose(x-.005,y+.008,h+.028),axis,r*.32,'ffffff',g,n=9)
    # Wrap the nose into the roof, and carry the steel side sheet to the cab.
    heights=sorted(set([y for y,_ in pro]+[y for y,_ in ARCH]+[.91,1.28,1.74,2.85]))
    for d in (-1,1):
        for a,b in zip(heights,heights[1:]):
            def at(x,y):
                return nose(d*x*mix(upper,y)/1.42,y)
            for (x,_),(X,_) in zip(bevel,bevel[1:]):
                if modern:
                    col=('a4aeb3' if a<1.28 else 'c6cfd1') if x<1.275 else WHITE
                    if a>=3.09: col='1a222c' if x<1.103 else WHITE
                else:
                    col=RED if x<1.351 else 'cd1728'
                    if a>=3.09 and x<1.048: col='20262f'
                m.face([at(x,a),at(x,b),at(X,b),at(X,a)],col,normal=(d*.67,0,1))
            m.face([(d*mix(upper,a),a,root),at(1.42,a),at(1.42,b),
                    (d*mix(upper,b),b,root)],WHITE if modern else RED,normal=(d,1,0))
        m.box(1.295*d,.674,root,1.42*d,.86,end-1.467,'444d55' if modern else 'a71a2a')
        _cab_side(m,d,root,modern)
    # A thin closing crown at the top of the two half shells.
    m.face([(-.001,3.616,root),(-.001,3.616,end-pro[-1][1]-.001),
            (.001,3.616,end-pro[-1][1]-.001),(.001,3.616,root)],'616975',normal=(0,1,0))
    # The curved bonnet under the cab, with space for the connecting drawbar.
    m.box(-1.196,.679,end-1.8,1.196,.942,end-.72,'212a35')
    m.box(-.57,.311,end-1.6,.57,.889,end-.674,'1c2127')
    for d in (-1,1):
        rim_positions=[0]+[(x-.512)/.908 for x,_ in bevel if x>.512]
        sections=[(.86,1.42,pro[0][1]),(.668,1.404,.49),(.496,1.349,.539),(.316,1.222,.647)]
        def rim(pt,q):
            y,w,dep=pt
            x=.512+(w-.512)*q
            return d*x,y,end-dep-mix(bevel,.512+.908*q)*w/1.42
        for a,b in zip(sections, sections[1:]):
            for j,(u,v) in enumerate(zip(rim_positions,rim_positions[1:])):
                m.face([rim(a,u),rim(a,v),rim(b,v),rim(b,u)],
                       ('858f97' if j<10 else 'e1e8ea') if modern else ('c61122' if j<8 else 'a70e20'),normal=(d*.55,-.14,1))
            for j in (0,1):
                p,q=rim(a,j),rim(b,j)
                m.face([p,q,(q[0],q[1],end-1.467),(p[0],p[1],end-1.467)],
                       ('343c42' if not j else '787f88' if modern else 'a01924'),normal=(d*(2*j-1),0,0))
        # Two ribbed anti-climbers and their dark, chamfered side housings.
        zp=end-.435
        for y,Y,q in [(.765,.786,.018),(.786,.982,.038),(.982,1.012,.018)]:
            m.face([(d*x,t,zp+z) for x,t,z in [(1.124,y,q),(1.217,y,-.047),
                    (1.217,Y,-.047),(1.124,Y,q)]],'434c51',normal=(d,0,1))
        m.box(.544*d,.73,zp-.209,1.116*d,.755,zp+.04,'252c35')
        m.box(.544*d,.755,zp-.25,1.126*d,1.012,zp+.05,'31383e')
        for j in range(4):
            m.box(.558*d,.793+.059*j,zp+.041,1.121*d,.82+.059*j,zp+.073,'a7acb0@metal')
        m.disc((d*.865,.602,end-.484),(d*.14,-.17,1),.085,'38454f')
        m.disc((d*.865,.602,end-.476),(d*.14,-.17,1),.053,'161b22')
    _coupler(m,end,modern)
    if modern:
        # Broad, inward-tapered mask and nearly triangular lower corners.
        band([(1.825,.832),(1.889,.909),(2.22,.975),(2.68,1.072),(3.09,1.154),
              (3.175,1.152),(3.322,1.125),(3.454,1.009),(3.54,.818)],MASK,.016,30)
        band([(1.86,.82),(1.916,.865),(2.18,.925),(2.68,1.03),(2.864,1.066)],BLACK,.024)
        band([(1.91,.80),(1.965,.844),(2.18,.887),(2.68,.99),(2.809,1.009)],
             '24384a',.035)
        band([(2.745,.975),(2.781,.989)],'3b5366',.049,16)
        rect(-.575,.575,2.886,3.099,'100f16',.03)
        text(0,2.985,.917,.161,'10  '+spec['dest'],'ff714b','271a1f',.048,'light','bold')
        band([(1.334,.68),(1.353,.951),(1.418,1.25),(1.611,1.25)],BLACK,.026,18)
        band([(1.403,.672),(1.428,.922),(1.473,1.246),(1.607,1.249)],'741326',.044,18)
        rect(-.671,.671,1.448,1.602,MASK,.056)
        text(0,1.523,.605,.117,spec['number'],'fffaf0',MASK,.065)
        for d in (-1,1):
            patch([(1.457,d*.706,d*.761),(1.51,d*.708,d*1.06),
                   (1.542,d*.722,d*1.145),(1.589,d*.746,d*1.14)],'ada5a3',.058,4)
            patch([(1.45,d*.71,d*.74),(1.482,d*.705,d*.96),
                   (1.542,d*.699,d*1.193),(1.562,d*1.1,d*1.172)],'ff213b',.087,5,'taillight')
            for x,r in [(.786,.051),(.937,.047)]:lamp(d*x,1.53,r,.088,'headlight')
            lamp(1.067*d,1.549,.029,.085,'taillight',True)
            rect(d*.054,d*.612,1.424,1.441,'ff3548',.058,'taillight')
        _badge(m,nose,1.197,'154d89',.238)
        arm=[(.128,1.72),(-.217,2.195),(-.24,2.202)]
        blade=[(-.191,2.045),(-.278,2.666)]
    else:
        # DKZ40 windscreen. Off-centre escape leaf has its own narrow pane.
        band([(1.72,.494),(1.752,1.058),(1.909,1.065),(2.31,1.073),
              (2.72,1.093),(3.09,1.106),(3.175,1.103),(3.322,1.076),
              (3.454,.974),(3.54,.817)],MASK,.017,26)
        band([(1.804,.968),(1.90,.982),(2.31,.99),(2.72,1.003),(3.13,1.016)],BLACK,.021)
        patch([(1.847,-.946,.23),(1.90,-.95,.23),(2.31,-.954,.23),(2.72,-.965,.23),
               (2.804,-.967,.23)],'2b4355',.038,8)
        patch([(1.831,.403,.948),(1.9,.403,.954),(2.31,.403,.974),
               (2.72,.403,.985),(3.094,.403,.99)],'263845',.04)
        rect(-.952,.218,2.86,3.123,'110e14',.039)
        text(-.364,3.007,.932,.16,'1  '+spec['dest'],'ff6353','2b151e',.057,'light','bold')
        text(-.364,2.894,.688,.049,'TO CHAOTIANMEN','f47f68','29151a',.059,'light')
        for y,Y in [(1.19,1.315),(1.315,1.6),(1.6,1.9),(1.9,2.29),(2.29,2.72),(2.72,3.156)]:
            rect(.308,.319,y,Y,'27262e',.048)
            rect(1.051,1.061,y,Y,'27262e',.048)
        rect(.31,1.056,3.143,3.154,BLACK,.043)
        rect(.31,1.056,1.169,1.183,'9d1724',.034)
        rect(.313,.453,1.157,1.209,'ba1421',.047)
        for d in (-1,1):
            patch([(1.239,d*.55,d*.953),(1.29,d*.593,d*1.028),
                   (1.642,d*.97,d*1.03),(1.68,d*1.012,d*1.022)],'551720',.024,4)
            patch([(1.262,d*.598,d*.968),(1.298,d*.63,d*1.006),
                   (1.638,d*.987,d*1.012)],'afb8bb',.043,4)
            lamp(.864*d,1.365,.09,.075,'headlight')
            lamp(.946*d,1.527,.043,.071,'taillight',True)
        _badge(m,nose,1.441,'b81822',.22)
        text(0,1.238,.494,.115,spec['number'],'fff6ec',RED,.038)
        arm=[(-.399,1.585),(.142,2.272),(.18,2.304)]
        blade=[(.12,2.111),(.219,2.772)]
    # Pantograph linkage and rubber blade follow the curvature of the pane.
    for v in (-.012,.022):
        for a,b in zip(arm,arm[1:]):
            m.rod(nose(a[0]+v,a[1],.082),nose(b[0]+v,b[1],.082),
                  .009,'344452' if v>0 else BLACK,n=6)
    def at(f,h):
        (x,y),(X,Y)=blade
        return nose(x+(X-x)*f,y+(Y-y)*f,h)
    for j in range(5):
        for h,r,col in [(.064,.013,'0d1720'),(.083,.007,'4a5462')]:
            m.rod(at(.2*j,h),at(.2*(j+1),h),r,col,n=6)
    for t in (.16,.54,.84):
        m.rod(at(t,.061),at(t,.085),.011,'1c2735',n=6)
    m.rod(nose(*arm[-1],.082),at(.42,.083),.016,'212d38',n=7)
    m.rod(nose(*arm[0],.018),nose(*arm[0],.103),.043,'222830',n=12)
    m.disc(nose(*arm[0],.109),(0,0,1),.021,STEEL)
    z,x=desk(key)
    _liner(m,root,nose,root+z,x,not modern)
    _laminate(mesh,front,sides,nose,root,bead=.025 if modern else .021)


def _coupler(m,end,modern):
    cy=.781 if modern else .734
    m.box(-.199,cy-.141,end-.697,.198,cy+.139,end-.137,'30373d')
    m.box(-.206,cy-.111,end-.165,.206,cy+.104,end-.068,'4e555b')
    m.box(-.19,cy+.114,end-.277,.19,cy+.156,end-.091,'636e79')
    m.rod((-.091,cy,end-.108),(-.091,cy,end-.009),.075,'282e32')
    m.disc((.097,cy,end-.061),(0,0,1),.061,'171d24')
    for d in (-1,1):
        m.disc((d*.145,cy+.06,end-.064),(0,0,1),.011,'afb9c0',n=6)
        m.disc((d*.145,cy-.061,end-.064),(0,0,1),.011,'afb9c0',n=6)
        m.box(d*.253,.484,end-.658,d*.374,.531,end-.545,'576978')
        m.rod((d*.228,cy-.082,end-.503),(d*.362,.444,end-.584),.027,'25292b')
        m.box(d*.221,cy-.084,end-.297,d*.255,cy+.008,end-.229,'9e732d')

def _badge(m,nose,y,c,r):
    # Enamel lozenge with individually outlined italic CRT lettering.
    m.face([nose(r*cos(i*pi/12),y+r*.368*sin(i*pi/12),.026) for i in range(24)],WHITE,normal=(0,0,1))
    def p(x,t):
        return nose((x+.32*t)*r,y+t*r,.039)
    for poly in [[(-.724,-.24),(-.674,.228),(-.496,.259),(-.561,-.233)],
                 [(-.636,.151),(-.619,.257),(-.151,.257),(-.182,.151)],
                 [(-.697,-.236),(-.641,-.134),(-.312,-.134),(-.336,-.236)],
                 [(-.27,-.232),(-.149,.254),(.01,.254),(-.101,-.232)],
                 [(-.11,.147),(-.082,.25),(.306,.25),(.25,.147)],
                 [(.172,.023),(.214,.229),(.352,.224),(.29,.023)],
                 [(-.083,-.023),(-.07,.09),(.311,.09),(.304,-.029)],
                 [(-.06,.015),(.097,.03),(.268,-.205),(.095,-.205)],
                 [(.331,.139),(.36,.253),(.75,.253),(.726,.139)],
                 [(.341,-.237),(.469,.209),(.607,.166),(.49,-.236)]]:
        m.face([p(x,t) for x,t in poly],c,normal=(0,0,1))

def _cab_side(m,s,root,modern):
    def panel(z,y,Z,Y,c,h=.004):
        m.face(side(s,root+(z+Z)*.5,(y+Y)*.5,Z-z,Y-y,1.42+h),c)
    def patch(rows,c,h):
        for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
            m.face([(s*(1.42+h),t,root+v) for v,t in [(l,y),(r,y),(R,Y),(L,Y)]],c,normal=(s,0,0))
    if modern:
        patch([(.928,0,.974),(1.184,0,1.18),(1.85,0,1.386),(2.71,0,1.35),
               (2.91,0,1.304),(3.066,0,1.193),(3.088,0,1.084)],'333c45',.003)
        for lo,hi,c in [(1.53,1.71,VIOLET),(1.74,1.79,'9260ad')]:
            panel(0,lo,1.12,hi,c,.008)
        panel(.078,1.047,.876,2.987,'101923',.012)
        panel(.102,1.075,.853,2.951,'e7ebeb',.015)
        panel(.103,1.53,.852,1.71,VIOLET,.017)
        panel(.103,1.74,.852,1.79,'9260ad',.017)
        panel(.11,1.856,.847,2.868,'303c45',.018)
        panel(.177,1.88,.78,2.817,BLACK,.02)
        panel(.21,1.918,.754,2.789,'234156',.022)
        panel(.961,1.914,1.29,2.762,'2a4250',.016)
        panel(.643,1.363,.806,1.43,'374559',.019)
        panel(.661,1.39,.791,1.416,'a8b7c3',.021)
        for z in (.099,.859):
            for y in (1.18,2.33):
                panel(z-.018,y,z+.018,y+.1,'7d8990',.026)
    else:
        panel(0,.91,.184,1.009,'878e93')
        patch([(1.01,0,.184),(1.44,0,.248),(1.816,0,.279)],SILVER,.004)
        patch([(1.816,0,.279),(2.867,0,.269)],'4c5358',.004)
        patch([(2.867,0,.269),(2.997,0,.189),(3.09,0,.072)],SILVER,.004)
        patch([(1.865,.204,1.053),(1.93,.17,1.136),(2.69,.17,1.094),
               (2.805,.17,1.064),(2.865,.245,.983)],MASK,.009)
        patch([(1.932,.26,1.028),(1.99,.208,1.081),(2.688,.208,1.039),
               (2.806,.259,1)],'283e4f',.016)
        panel(.51,1.911,.54,2.831,BLACK,.021)
        panel(.55,2.686,1.003,2.712,'3e5262',.02)
    panel(.11,.875,.857,.917,'485059',.011)
    for z in (.16,.807):
        m.disc((s*1.436,.896,root+z),(s,0,0),.012,'9da9ad',n=6)

def decorate(m,key,s,lo,hi,cab):
    if key!='cq1' or hi-lo<.81: return
    # Low red elliptical flecks on the unpainted stainless steel skin.
    for d in (-1,1):
        for i in range(7):
            t=i/7
            z=lo+(hi-lo)*(.09+.38*t)
            h=1.399+d*(.325*(1-t)**.96)
            a=(hi-lo)*.037
            m.face([(s*1.425,h+dy,z+dz) for dz,dy in [(-a,.049),(.5*a,.027-d*.012),
                    (a,-.052),(-a*.44,-.023+d*.014)]], 'd33143' if i<4 else 'dd6f7c',normal=(s,0,0))
