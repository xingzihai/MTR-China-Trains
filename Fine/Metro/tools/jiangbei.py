"""Puzhen B2 stock for Xuzhou and Nantong. Units in metres, cab points +Z."""
from math import sin, cos, tau, ceil
from coaches import side, rounded

XZ='d3213b'
NT='e22b3f'
ICE='edf1f3'
MOON='e1e6e9'
INK='121b26'
PANE='233a4c'
EDGE='747e89'
BLACK='0c121a'
STL='9faab3'
SKIRT='424b58'
MODELS={
    'xz1':dict(city='徐州',line='1',model='PM112',train='B',doors=4,head=20.90,mid=19.52,nose=2.62,
               doorwidth=1.3,bands=[(1.424,ICE),(1.452,'a01a33'),(1.723,XZ),(1.816,ICE),(2.879,INK),(3.09,ICE)],
               door='bands',accent=XZ,seat='71bdd9',number='01121',dest='徐州东站',start='路窝',
               via=['人民广场','彭城广场','徐州火车站','医科大学','金龙湖'],consist='HPMMPT',
               sources=['https://www.xzdtjt.com/article/31/news/3199.html',
                        'https://china-emu.cn/Trains/UrbanRails/Model/M-380-T.html',
                        'https://www.china-emu.cn/UrbanRails/Line/320301/'],
               note='红色腰带沿车头两侧收拢，前灯轮廓取自叶片。'),
    'nt1':dict(city='南通',line='1',model='PM163',train='B',doors=4,head=20.90,mid=19.52,nose=2.67,
               doorwidth=1.3,bands=[(1.275,MOON),(1.317,NT),(1.382,ICE),(1.65,NT),
                                    (1.814,ICE),(2.882,'202933'),(3.09,ICE)],
               door='bands',accent=NT,seat='ba3244',number='010101',dest='振兴路',start='平潮',
               via=['南通西站','友谊桥','文峰','政务中心','能达商务区'],consist='HPMMPT',
               sources=['https://www.ourjiangsu.com/a/20210118/1610957013152.shtml',
                        'https://www.china-emu.cn/Trains/UrbanRails/Model/M-400-T.html',
                        'https://www.china-emu.cn/UrbanRails/Line/320601/'],
               note='双层红色腰带的弧线取意长江水波，车头配锐角灯组。')
}

# Heights above wheel tread and longitudinal setbacks. The two ends differ in
# the rake of the glass, the crown and the break in the apron.
XZ_PROFILE=[(.73,.453),(.85,.364),(1.05,.308),(1.3,.296),(1.65,.33),
            (1.97,.398),(2.26,.487),(2.84,.698),(3.09,.811),(3.322,.964),
            (3.454,1.068),(3.54,1.18),(3.582,1.29),(3.608,1.395),(3.616,1.5)]
NT_PROFILE=[(.73,.431),(.87,.335),(1.018,.324),(1.21,.285),(1.42,.268),
            (1.635,.292),(1.93,.34),(2.6,.491),(2.88,.532),(3.09,.544),
            (3.322,.615),(3.454,.713),(3.54,.824),(3.582,.931),(3.608,1.045),(3.616,1.16)]
CROWN=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0.)]
XZ_ARC=[(0.,0.),(.25,.012),(.48,.045),(.66,.097),(.78,.149),(.864,.207),(.926,.277),
        (.963,.357),(.986,.444),(.996,.553),(1.,.694)]
NT_ARC=[(0.,0.),(.27,.008),(.51,.024),(.69,.05),(.806,.094),(.88,.144),(.939,.216),
        (.973,.293),(.991,.382),(.998,.481),(1.,.618)]

def interp(v,table):
    if v<=table[0][0]: return table[0][1]
    for (x,a),(X,b) in zip(table,table[1:]):
        if v<=X: return a+(v-x)/(X-x)*(b-a)
    return table[-1][1]

from jiangsu import Glazing, SATIN, NEOPRENE, bevel, soften, line_cab

def desk(key):
    return (1.32 if key=='nt1' else 1.29,-.52)

class Cab:
    def __init__(self,m,key,root,end):
        self.m=m
        self.u=MODELS[key]
        self.nt=key=='nt1'
        self.r=root
        self.e=end
        self.arc=NT_ARC if self.nt else XZ_ARC
        self.prof=NT_PROFILE if self.nt else XZ_PROFILE
        self.red=self.u['accent']
        self.prof=soften(self.prof,.256)
        self.arc=soften(self.arc,.158)
        if self.nt:
            half=[(.372,1.946),(.432,1.926),(.724,1.986),(.94,2.045),
                  (1.048,2.102),(1.157,2.216),(1.218,2.39),(1.246,2.62),
                  (1.24,2.757),(1.154,2.858),(.939,2.898),(.726,2.924),
                  (.431,2.931),(.372,2.906)]
        else:
            half=[(.372,1.949),(.427,1.909),(.685,1.917),(.924,1.935),
                  (1.052,1.979),(1.143,2.075),(1.194,2.224),(1.217,2.347),
                  (1.213,2.65),(1.143,2.804),(.926,2.873),(.687,2.902),
                  (.428,2.923),(.372,2.892)]
        front=[bevel(0,2.421,.63,1.031,.043)]+[[(x*s,y) for x,y in half] for s in (-1,1)]
        self.screen=Glazing(m,front)
        z=root+.497
        wall=end-self.arc[-1][1]
        q=wall-interp(2.81,self.prof)
        p=wall-interp(1.928,self.prof)
        quarter=[(z+.536,1.993),(p-.155,1.993),(p-.113,2.07),(q-.114,2.674),
                 (q-.167,2.721),(z+.536,2.721)]
        self.sides={s:Glazing(m,[bevel(z,2.396,.571,.854,.083),quarter],s) for s in (-1,1)}

    def pt(self,x,y,extra=0):
        w=interp(y,CROWN)
        off=interp(abs(x)/max(.0001,w),self.arc)*w/1.42
        # The raised moulding follows the tighter roof roll closely.
        if extra: extra+=.027*max(0,min(1,(y-3.25)/.105))
        return x+extra*.80*(x/1.42)**9,y,self.e-interp(y,self.prof)-off+extra

    def skin(self):
        m=self.m
        bands=self.u['bands']
        heights=sorted(set([t[0] for t in CROWN+self.prof+bands]+[.91]))
        for a,b in zip(heights,heights[1:]):
            wa,wb=interp(a,CROWN),interp(b,CROWN)
            sidecolor=next((c for y,c in bands if y>=b),ICE if b<3.45 else 'd3dae0')
            if b<=.91: sidecolor=SKIRT
            for s in (-1,1):
                # Keep stripe transitions at matching stations, including the cabin door.
                end1=self.pt(s*wa,a)
                end2=self.pt(s*wb,b)
                self.sides[s].face([(s*wa,a,self.r),end1,end2,(s*wb,b,self.r)],sidecolor,(s,.1,0),True)
                for (u,_),(v,_) in zip(self.arc,self.arc[1:]):
                    def row(t,y):
                        return self.pt(s*t*interp(y,CROWN),y)
                    color=sidecolor
                    if b>3.09: color=ICE
                    if b>.91 and b<=3.09: color=ICE
                    self.screen.face([row(u,a),row(v,a),row(v,b),row(u,b)],color,(s*.3,.04,1),True)
        for s in (-1,1):
            pts=[(0,.73,self.r)]+[self.pt(1.42*s*u,.73) for u,_ in self.arc]+[(1.42*s,.73,self.r)]
            m.face(pts,SKIRT,normal=(0,-1,0))

    def patch(self,s,stations,paint,h,group='body'):
        # (x, lower edge, upper edge), clipped to a one-sided shell.
        for (x,a,b),(X,c,d) in zip(stations,stations[1:]):
            n=ceil(max(b-a,d-c)/.094)
            for j in range(n):
                def q(x,a,b,t):
                    return self.pt(s*x,a+(b-a)*t/n,h)
                pts=[q(x,a,b,j),q(X,c,d,j),q(X,c,d,j+1),q(x,a,b,j+1)]
                if group=='body': self.screen.face(pts,paint,(s*.2,0,1))
                else:self.m.face(pts,paint,group,(s*.2,0,1))

    def strip(self,s,path,thick,paint,h,group='body'):
        self.patch(s,[(x,y-thick/2,y+thick/2) for x,y in path],paint,h,group)

    def sign(self,x,y,w,h,txt,fg,bg,extra=.04,group='body',font='bold'):
        self.m.label([self.pt(x+i*w/2,y+j*h/2,extra) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                     txt,fg,bg,group,font=font)

    def ribbons(self,s):
        if self.nt:
            steps=[(0,1.012,1.063,1.084,1.175),(.34,1.023,1.073,1.097,1.191),
                   (.64,1.048,1.098,1.128,1.238),(.87,1.083,1.135,1.163,1.29),
                   (1.06,1.136,1.184,1.217,1.36),(1.23,1.20,1.244,1.29,1.48),
                   (1.333,1.244,1.285,1.343,1.573),(1.38,1.268,1.311,1.372,1.63),
                   (1.405,1.275,1.317,1.382,1.65),(1.417,1.275,1.317,1.382,1.65),
                   (1.42,1.275,1.317,1.382,1.65)]
            self.patch(s,[(x,a,b) for x,a,b,_,_ in steps],NT,.014)
            self.patch(s,[(x,c,d) for x,_,_,c,d in steps],NT,.019)
        else:
            ribbon=[(0.,1.065,1.102),(.38,1.082,1.133),(.687,1.135,1.212),
                    (.937,1.215,1.306),(1.108,1.288,1.412),(1.227,1.346,1.54),
                    (1.315,1.386,1.638),(1.367,1.41,1.69),(1.4,1.424,1.72),
                    (1.415,1.424,1.723),(1.42,1.424,1.723)]
            self.patch(s,ribbon,XZ,.014)
            self.patch(s,[(x,y,y+.022) for x,y,h in ribbon],'a01a33',.019)

    def glazing(self,s):
        m=self.m
        if self.nt:
            rim=[(0,1.782,3.421),(.37,1.795,3.419),(.76,1.85,3.39),(.979,1.901,3.34),
                 (1.093,1.958,3.30),(1.195,2.082,3.219),(1.25,2.18,3.144),
                 (1.308,2.38,3.083),(1.337,2.46,3.014),(1.35,2.527,2.939)]
            pane=[(0,1.886,2.966),(.39,1.9,2.962),(.729,1.955,2.958),(.956,2.018,2.934),
                  (1.07,2.084,2.915),(1.18,2.206,2.891),(1.243,2.38,2.848),(1.274,2.62,2.788)]
            surround=[(0,1.705,3.503),(.38,1.733,3.489),(.72,1.76,3.45),(.97,1.832,3.407),
                      (1.089,1.896,3.36),(1.183,1.996,3.304),(1.266,2.139,3.21),
                      (1.333,2.284,3.116),(1.384,2.486,2.978),(1.401,2.6,2.88)]
            self.patch(s,surround,NT,.012)
        else:
            rim=[(0,1.742,3.445),(.35,1.747,3.437),(.679,1.754,3.414),(.936,1.788,3.39),
                 (1.072,1.812,3.324),(1.169,1.89,3.237),(1.239,1.936,3.133),
                 (1.284,2.048,3.034),(1.31,2.16,2.878)]
            pane=[(0,1.881,2.954),(.35,1.884,2.952),(.69,1.893,2.932),(.934,1.913,2.9),
                  (1.066,1.954,2.877),(1.17,2.065,2.827),(1.219,2.217,2.773),(1.242,2.335,2.676)]
        # Return the black window band to the flat cab side.
        self.patch(s,[(1.256,2.30,2.939),(1.3,2.184,2.925),(1.334,2.034,2.906),
                      (1.37,1.922,2.894),(1.394,1.88,2.891),(1.415,1.826,2.883),
                      (1.42,1.814,2.88)],self.u['bands'][-2][1],.018)
        self.patch(s,rim,INK,.023)
        self.patch(s,pane,'293e50' if self.nt else '263749',.031)
        self.patch(s,[(x,l-.021,l+.008) for x,l,h in pane],BLACK,.041)
        self.patch(s,[(x,h-.022,h+.021) for x,l,h in pane],BLACK,.046)
        for x,y,c in [(.323,1.82,'657078'),(.345,1.82,BLACK)]:
            self.patch(s,[(x,y,3.325),(x+.015,y,3.325)],c,.054)
        if self.nt:
            a,b=.556,1.138
        else:
            a,b=1.044,.796
        # Compound wipers with a parked blade at each corner of the roll-out exit.
        for dx in [0,.023]:
            p=self.pt((a+dx)*s,1.839 if not self.nt else 1.869,.058)
            q=self.pt((.45*a+.55*b+dx)*s,2.112,.082)
            r=self.pt((b+dx)*s,2.375,.081)
            m.rod(p,q,.0115,BLACK,n=5)
            m.rod(q,r,.0115,BLACK,n=5)
        m.rod(self.pt(b*s,2.129,.072),self.pt(b*s,2.737,.081),.016,BLACK,n=7)
        m.rod(self.pt(b*s,2.113,.059),self.pt(b*s,2.753,.063),.009,NEOPRENE,n=6)
        m.rod(self.pt(b*s,2.375,.061),self.pt(b*s,2.375,.112),.028,BLACK,n=7)
        m.disc(self.pt(b*s,2.375,.114),(s*.13,.25,1),.016,SATIN,n=9)
        m.rod(self.pt(a*s,1.873,.077),self.pt((a*.75+b*.25)*s,1.997,.081),.021,'212b35',n=8)
        m.disc(self.pt(a*s,1.845 if not self.nt else 1.871,.078),(s*.13,.25,1),.032,EDGE,n=8)

    def headlamps(self,s):
        m=self.m
        if self.nt:
            shape=[(.584,1.512,1.554),(.727,1.446,1.604),(.868,1.425,1.681),
                   (1.025,1.458,1.781),(1.145,1.54,1.888),(1.233,1.701,1.95),
                   (1.285,1.902,2.036),(1.302,2.08,2.089)]
            bulbs=[(.839,1.54,.064),(1.035,1.63,.083),(1.187,1.779,.039)]
            streak=[(.696,1.561),(.857,1.625),(1.013,1.718),(1.152,1.831),(1.252,1.971)]
        else:
            shape=[(.604,1.471,1.49),(.709,1.401,1.589),(.843,1.383,1.696),
                   (.972,1.421,1.746),(1.093,1.547,1.773),(1.207,1.721,1.816),
                   (1.278,1.835,1.842)]
            bulbs=[(.777,1.498,.071),(.941,1.592,.091),(1.094,1.689,.043)]
            streak=[(.688,1.459),(.713,1.434),(.817,1.42),(.949,1.451),(1.065,1.569),(1.155,1.693)]
        self.patch(s,shape,'6d7b88',.042)
        self.patch(s,[(x,l+.017,h-.017) for x,l,h in shape if h-l>.036],BLACK,.048)
        self.strip(s,streak,.021,'d8e7f6',.072,'headlight')
        for i,(x,y,r) in enumerate(bulbs):
            def disc(size,extra,c,g='body'):
                ring=[self.pt(s*(x+size*cos(t*tau/21)),y+size*sin(t*tau/21),extra) for t in range(21)]
                m.face(ring,c,g,(s*.3,.19,1))
            disc(r+.014,.059,'26313e')
            disc(r+.010,.063,SATIN)
            disc(r,.069,'6a1923' if i==2 else '364655')
            disc(r-.009,.078,'ff303e' if i==2 else 'fff6db','taillight' if i==2 else 'headlight')
            if i<2: disc(r*.55,.085,'fffffa','headlight')

    def side(self,s):
        m=self.m
        z=self.r+.497
        def panel(zc,y,w,h,x,c,radius=.03):
            self.sides[s].face([(s*x,q,p) for p,q in rounded(zc,y,w,h,radius)],c,(s,0,0))
        # Return each paint band smoothly over the rounded section's shoulder.
        low=.910
        for top,col in self.u['bands']:
            d=.018 if low>=1.8 else .019 if self.nt or low<1.45 else .014
            if col not in (MOON,ICE):
                for j in range(6):
                    l=low+(top-low)*j/6
                    h=low+(top-low)*(j+1)/6
                    def edge(y):
                        return self.pt(s*1.42,y,d)
                    def back(y):
                        x,y,u=edge(y)
                        return (s*1.4201,y,u-.044)
                    m.face([back(l),back(h),edge(h),edge(l)],col,normal=(s,0,0))
            low=top
        # Driver's entrance door and the small quarter-light near the windscreen.
        panel(z,2.009,.813,2.011,1.423,'687079',.046)
        for (lo,hi),col in zip(zip([1.019]+[y for y,c in self.u['bands']], [y for y,c in self.u['bands'][:-1]]+[2.998]),
                               (c for y,c in self.u['bands'])):
            self.sides[s].face(side(s,z,(lo+hi)/2,.779,hi-lo,1.426),col,(s,0,0))
        for j,(w,h,c) in enumerate([(.685,.976,'8898a2'),(.644,.945,BLACK),(.574,.867,PANE)]):
            panel(z,2.396,w,h,1.429+j*.004,c,.088)
        self.sides[s].mount(lambda z,y,d:(s*(1.42+d),y,z),.024)
        m.box(s*1.386,1.84,z-.322,s*1.308,1.89,z+.331,SATIN,'interior')
        panel(z+.253,1.782,.147,.061,1.437,SKIRT,.013)
        panel(z+.259,1.791,.099,.018,1.444,STL,.008)
        wall=self.e-self.arc[-1][1]
        q=wall-interp(2.8,self.prof)
        p=wall-interp(1.928,self.prof)
        for j,c in enumerate([BLACK,PANE]):
            t=.036*j
            self.sides[s].face([(s*(1.43+j*.004),y,Z)for Z,y in [(z+.49+t,1.932+t),(p-.105-t,1.932+t),
                    (p-.057-t,2.043+t),(q-.076-t,2.72-t),(q-.136-t,2.78-t),
                    (z+.49+t,2.78-t)]],c,(s,0,0))
        for t in (-1,1):
            m.rod((s*1.449,1.107,z+t*.449),(s*1.449,1.721,z+t*.449),.015,STL,n=5)
            for h in [1.103,1.718]:
                m.box(s*1.42,h-.023,z+t*.45-.02,s*1.461,h+.023,z+t*.45+.02,EDGE)
        m.box(s*1.241,.827,z-.384,s*1.474,.869,z+.384,SKIRT)
        m.box(s*1.241,.497,z-.361,s*1.458,.555,z+.361,SKIRT)
        for t in (-1,1): m.box(s*1.303,.497,z+t*.337-.025,s*1.345,.835,z+t*.337+.025,STL)
        m.label(side(s,z,1.185,.544,.111,1.435),self.u['number'],INK,MOON if self.nt else ICE,font='din')

    def build(self):
        m=self.m
        self.skin()
        for s in (-1,1):
            self.ribbons(s)
            self.glazing(s)
            self.headlamps(s)
            self.side(s)
        self.sign(.027,3.13,1.01,.209,'1  '+self.u['dest'],'ffad48',BLACK,.093,'light')
        self.sign(-.735,3.084,.319,.121,self.u['number'][:4],'ffe7d2',INK,.065,'light','din')
        self.sign(.0,1.315,.424,.094,self.u['number'],INK,ICE,.021,'body','din')
        self.badge()
        self.apron()

    def badge(self):
        m=self.m
        # Stylised local monograms in relief.
        if self.nt:
            self.patch(1,[(-.137,1.39,1.644),(.137,1.39,1.644)],NT,.031)
            for x,y,X,Y in [(-.101,1.429,-.101,1.603),(-.101,1.603,.008,1.435),(.008,1.438,.008,1.609),
                            (-.052,1.61,.113,1.61),(.072,1.61,.072,1.458)]:
                m.rod(self.pt(x,y,.044),self.pt(X,Y,.044),.014,ICE,n=5)
        else:
            for s in (-1,1):
                self.strip(s,[(0,1.473),(.061,1.499),(.11,1.587),(.131,1.648)],.045,XZ,.026)
                self.strip(s,[(0,1.561),(.061,1.598),(.11,1.68)],.025,XZ,.027)
                self.strip(s,[(0,1.42),(.1,1.42),(.128,1.441)],.028,XZ,.028)

    def apron(self):
        m=self.m
        z=self.e
        m.box(-1.23,.563,z-1.723,1.23,.756,z-.599,SKIRT)
        m.box(-.408,.461,z-.644,.408,.963,z-.247,BLACK)
        m.box(-.116,.563,z-.4,.116,.769,z-.066,EDGE)
        m.box(-.199,.538,z-.128,.199,.8,z-.009,'363e46')
        m.box(-.109,.631,z-.016,.065,.743,z,'1e262f')
        m.box(-.192,.808,z-.141,.192,.902,z-.031,'545f69')
        for s in (-1,1):
            for j in range(4):
                m.box(s*.478,.747+j*.042,z-.474,s*1.157,.771+j*.042,z-.293,BLACK if j%2 else SKIRT)
            for y in (.63,.68): m.disc((s*.146,y,z-.005),(0,0,1),.018,STL,n=6)
            m.rod((s*.31,.655,z-.27),(s*.375,.343,z-.268),.033,BLACK,n=6)
            m.rod((s*.375,.343,z-.268),(s*.602,.417,z-.647),.033,BLACK,n=6)
            m.box(s*.397,.425,z-.819,s*1.261,.736,z-.563,'353f49')
            m.box(s*.42,.446,z-.604,s*1.24,.483,z-.541,STL)
            for j in range(3):
                m.disc((s*(.517+.326*j),.599,z-.55),(0,0,1),.024,STL,n=7)

def front(m,key,root,end):
    cab=Cab(m,key,root,end)
    cab.build()
    cab.screen.mount(cab.pt,.045)
    line_cab(m,root,root+desk(key)[0]+.018,root+desk(key)[0],cab.pt)
