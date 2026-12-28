"""Ningbo NBL1, Shaoxing ZBM02 and Changzhou PM111. Half-shell stations
use the developed front width so trim wraps continuously onto the car sides.
"""
from math import pi,sin,cos,atan2
from coaches import side,rounded
from hangzhou import _fair,_liner,_cab_trim,_sash,_METAL,_RUBBER

def desk(key):
    return {'nb1':1.17,'sx1':1.32,'cz1':1.35}[key],0.
WHITE='edf1f2'
BLACK='121925'
TINT='293d4b'
ALLOY='b7c4cb'
STEEL='75828c'
GREY='414d58'
DARK='202b35'
RED='e21429'
MAG='d31d45'
BLUE='1552b3'
ICE='159ac1'
MODELS={
 'nb1':dict(city='宁波',line='1',model='NBL1',train='B',doors=4,head=20.354,mid=19.52,nose=2.56,
      bands=[(1.174,WHITE),(1.236,ICE),(1.269,WHITE),(1.349,BLUE),(1.391,WHITE),(1.503,BLUE),
             (1.745,WHITE),(2.903,BLACK),(3.09,WHITE)],door='bands',accent=BLUE,seat='4f93c9',
      number='01006',dest='霞浦',start='高桥西',via=['梁祝','鼓楼','东门口','樱花公园','东环南路','长江路'],
      consist='HPMMPT',sources=['https://china-emu.cn/Trains/UrbanRails/Model/M-913-T.html',
        'https://www.chinametro.net/index.php?aid=37589&id=539&m=mobilenewscon',
        'https://zh.wikipedia.org/wiki/宁波轨道交通1号线'],
      note='三条深浅蓝色腰线在车头汇成海浪，立式灯组分列深色前窗两侧。'),
 'sx1':dict(city='绍兴',line='1',model='ZBM02',train='B',doors=4,head=20.9,mid=19.52,nose=2.94,
      bands=[(1.624,WHITE),(1.773,MAG),(2.917,BLACK),(3.058,WHITE),(3.09,MAG)],door='bands',
      accent=MAG,seat='ad5269',number='01020',dest='芳泉',start='姑娘桥',
      via=['杨汛桥','钱清','中国轻纺城','黄酒小镇','城市广场','鲁迅故里'],consist='HPMMPT',
      sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-514-T.html',
               'https://www.china-emu.cn/UrbanRails/Line/330601/',
               'https://zh.wikipedia.org/wiki/绍兴轨道交通1号线'],
      note='取材于京车批次，红色面框绕过前灯，再向两侧上扬，形成脸谱造型。'),
 'cz1':dict(city='常州',line='1',model='PM111',train='B',doors=4,head=20.9,mid=19.52,nose=2.91,
      bands=[(1.627,WHITE),(1.73,RED),(3.003,BLACK),(3.09,RED)],door='bands',
      accent=RED,seat='cd5e69',number='0102',dest='森林公园',start='南夏墅',
      via=['科教城南','湖塘','文化宫','常州火车站','奥体中心','常州北站'],consist='HPMMPT',
      sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-379-T.html',
               'https://jsnews.jschina.com.cn/hxms/201805/t20180530_1642435.shtml',
               'https://zh.wikipedia.org/wiki/常州地铁1号线'],
      note='「红小梦」在红黑面罩上嵌入银色 V 形饰带，两翼沿灯组向车侧延伸。')
}

# Height versus setback from the coupling plane. The three shells have different
# side corner radii, roof shoulders, brow overhangs and lower skirt setbacks.
STATIONS={
 'nb1':[(.91,.359),(1.1,.304),(1.47,.266),(1.88,.253),(2.36,.298),
        (2.82,.379),(3.09,.463),(3.175,.494),(3.322,.558),(3.454,.656),
        (3.54,.775),(3.582,.891),(3.608,.994),(3.616,1.1)],
 'sx1':[(.91,.353),(1.12,.306),(1.455,.262),(1.771,.281),(2.208,.386),
        (2.724,.566),(3.09,.711),(3.175,.757),(3.322,.841),(3.454,.941),
        (3.54,1.044),(3.582,1.157),(3.608,1.279),(3.616,1.411)],
 'cz1':[(.91,.418),(1.128,.362),(1.594,.306),(1.92,.285),(2.459,.335),
        (2.837,.46),(3.09,.567),(3.175,.611),(3.322,.695),(3.454,.796),
        (3.54,.903),(3.582,.998),(3.608,1.143),(3.616,1.286)]
}
ROOF=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
      (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
EDGE=1.7
def interp(table,y):
    for (lo,a),(hi,b) in zip(table,table[1:]):
        if y<=hi:return a+(b-a)*max(0,(y-lo)/(hi-lo))
    return table[-1][1]

class Cab:
    def __init__(self,m,key,root,end):
        self.m,self.r,self.e,self.key=m,root,end,key
        self.wiper_points=None
        self.stations=_fair(STATIONS[key],lambda a,b: a[0]>=3.09)
        self.radius,self.depth,self.bow={'nb1':(.324,.506,.152),'sx1':(.409,.605,.087),'cz1':(.45,.664,.241)}[key]
    def pt(self,u,y,h=0):
        s=1 if u>=0 else -1
        a=1.42-self.radius
        t=max(0,abs(u)-a)/(EDGE-a)*pi*.5
        x=min(a,abs(u))+self.radius*sin(t)
        z=self.e-interp(self.stations,y)-self.depth*(1-cos(t))-self.bow*(x/1.42)**2*(y<3.616)
        return (s*(x*interp(ROOF,y)/1.42+h*sin(t)),y+h*min(.28,max(0,y-3.1)),z+h*cos(t))
    def shell(self,col):
        m=self.m
        for s in (-1,1):
            a=1.42-self.radius
            stations=[a*i/8 for i in range(9)]+[a+(EDGE-a)*i/11 for i in range(1,12)]
            for (y,z),(Y,Z) in zip(self.stations,self.stations[1:]):
                for u,v in zip(stations,stations[1:]):
                    base=col
                    if y>=3.322 and v<1.11 and self.key!='sx1': base=BLACK
                    if y>=3.175 and self.key=='sx1': base=MAG
                    # Integrate the upper edge of the Ningbo mask into the roof
                    # sections as the shoulder contracts to the crown.
                    def wrap(t,b):
                        if self.key!='nb1' or b<=3.322:return t
                        cut={3.454:1.176,3.54:1.296,3.582:1.47,3.608:1.581,3.616:1.631}[b]
                        return cut*t/a if t<=a else cut+(t-a)*(EDGE-cut)/(EDGE-a)
                    m.face([self.pt(s*wrap(t,b),b) for t,b in ((u,y),(u,Y),(v,Y),(v,y))],
                           base,'shell',normal=(s,.5,1))
                m.face([self.pt(s*EDGE,y),self.pt(s*EDGE,Y),
                        (s*interp(ROOF,Y),Y,self.r),(s*interp(ROOF,y),y,self.r)],MAG if self.key=='sx1' and y>=3.175 else col,'shell',normal=(s,.5,0))
        for s in (-1,1):
            m.box(s*.635,.756,self.r,s*1.398,.91,self.e-1.324,GREY)
            m.box(s*1.307,.680,self.r,s*1.406,.758,self.e-1.392,DARK)
        m.box(-1.327,.764,self.e-1.793,1.327,.918,self.e-.639,DARK)
    def shape(self,s,rows,c,h=.013,n=5,g='body'):
        # Each level has a left and a right developed coordinate.
        for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
            cut=1
            if max(r,R)>1.01 and max(y,Y)<3.54:
                cut=max(cut,round(max(abs(r-R),abs(l-L))/.098))
            def coord(k,j):
                frac=k/cut
                a=l+(L-l)*frac
                b=r+(R-r)*frac
                return self.pt(s*(a+(b-a)*j/n),y+(Y-y)*frac,h)
            for k in range(cut):
                for i in range(n):
                    self.m.face([coord(k,i),coord(k+1,i),coord(k+1,i+1),coord(k,i+1)],c,g,(s,.18,1))
    def flank(self,s,rows,c,h=.006):
        # Each row is (distance from root, bottom, top); None follows the
        # local point at the end of the curved 90-degree front corner.
        for (z,y,Y),(q,a,b) in zip(rows,rows[1:]):
            pts=[]
            for t,u in ((z,y),(z,Y),(q,b),(q,a)):
                x,v,w=self.pt(s*EDGE,u,h)
                pts.append((x,v,w if t is None else self.r+t))
            self.m.face(pts,c,normal=(s,0,0))
    def faceprint(self,x,y,w,h,t,c,bg,off=.06,g='body',font='din'):
        self.m.label([self.pt(x+i*w/2,y+j*h/2,off)
                      for i,j in ((-1,1),(-1,-1),(1,-1),(1,1))],t,c,bg,g,font)
    def strip(self,s,rows,c,h=.02,n=6):
        self.shape(s,[(y,0,x) for y,x in rows],c,h,n)
    def wiper(self,u,v,U,V):
        self.wiper_points=(u,v,U,V)
    def wiper_hardware(self):
        u,v,U,V=self.wiper_points
        m=self.m
        tip=self.pt(u,v,.081)
        hinge=self.pt(U,V,.083)
        m.rod(tip,hinge,.0175,'111721',n=6)
        m.rod(self.pt(u-.07,v,.081),self.pt(U-.046,V,.083),.009,'151925',n=5)
        # A split blade follows the bow on the middle of the glazing.
        def blade(t,h):return self.pt(U+.117*t,V+.353*t,h)
        for t in (-1,-.5,0,.5):
            m.rod(blade(t,.079),blade(t+.5,.079),.014,_RUBBER,n=7)
        m.rod(blade(-.52,.079),blade(0,.109),.009,GREY,n=6)
        m.rod(blade(.52,.079),blade(0,.109),.009,GREY,n=6)
        m.disc(self.pt(u,v,.099),(0,0,1),.047,DARK,n=14)
        m.disc(self.pt(u,v,.104),(0,0,1),.028,_METAL,n=12)
        m.disc(self.pt(u,v,.109),(0,0,1),.013,BLACK,n=6)
        m.disc(blade(0,.115),(0,0,1),.025,DARK,n=10)
        m.disc(blade(0,.117),(0,0,1),.011,_METAL,n=8)
    def lamp(self,s,u,y,r,tail=False,h=.065):
        m=self.m
        p=self.pt(s*u,y,h)
        a=atan2((u-min(1.42-self.radius,u))*1.8+self.bow*1.9,1)
        n=(s*sin(a),.08,cos(a))
        def off(t):return tuple(x+y*t for x,y in zip(p,n))
        self.m.rod(off(-.068),p,r,_METAL,n=14)
        m.disc(off(.002),n,r*.928,'b9bec4',n=14)
        self.m.disc(off(.004),n,.84*r,'11171d',n=14)
        self.m.disc(off(.011),n,.69*r,'822c2f' if tail else 'aac1ce',n=14)
        self.m.disc(off(.014),n,.565*r,'ff302a' if tail else 'fffadd','taillight' if tail else 'headlight',n=14)
        m.disc(off(.017),n,r*.423,'ff6454' if tail else 'f8fdff','taillight' if tail else 'headlight',n=12)
        x,Y,z=off(.022)
        m.disc((x,Y+.32*r,z),n,r*.135,'ff867d' if tail else WHITE,n=8)
    def driver(self,s):
        m=self.m
        nb=self.key=='nb1'
        sx=self.key=='sx1'
        x=s*1.433
        z=self.r+.496
        # Driver door, inset seal and rectangular glass. Side paint flows through it.
        for d in (-1,1):
            m.box(x,1.001,z+.377*d-.009,x+s*.009,2.973,z+.377*d+.009,DARK)
            m.box(x,1.445,z+.309*d-.016,x+s*.024,1.665,z+.309*d+.016,ALLOY)
        for y in (.995,2.964):
            m.box(x,y,z-.388,x+s*.013,y+.017,z+.388,DARK)
        def pane(c,w,a,b,base):
            for j,col in enumerate((BLACK,base,TINT)):
                W=w-.063*j
                m.face([(s*(1.435+.004*j),y,z) for z,y in rounded(c,(a+b)/2,W,b-a-.056*j,.07)],
                        col,normal=(s,0,0))
            m.face([(s*1.448,y,z) for z,y in [(c-.24*w,a+.07),(c-.47*w,b-.089),
                      (c-.22*w,b-.089),(c-.04*w,a+.07)]],'374e5e',normal=(s,0,0))
        pane(z,.6,1.812,2.867,'111723')
        if not sx:
            # The rear quarter light is cut on a bevel before the front pillar.
            t=self.r+.898
            for i,c in enumerate((BLACK,TINT)):
                y=1.794+.068*i
                u=2.876-.068*i
                q=self.e-(1.251 if nb else 1.505)
                m.face([(s*(1.429+.004*i),Y,Z) for Y,Z in [(y,t+.035*i),(y,q-.045*i),
                    (y+.09,q+.014-.045*i),(u-.132,q-.096-.03*i),(u,q-.19-.04*i),(u,t+.035*i)]],c,normal=(s,0,0))
        m.box(s*1.432,1.498,z+.279,s*1.468,1.541,z+.343,GREY)
        m.box(s*1.32,.821,z-.36,s*1.467,.862,z+.37,_METAL)
        for j in range(8):
            h=z-.285+.076*j
            m.box(s*1.429,.86,h,s*1.464,.867,h+.047,DARK)
        for t in range(4):
            m.box(s*1.462,.8,z-.3+t*.177,s*1.469,.821,z-.173+t*.177,DARK)
    def windshield(self,lo,hi,width,label_y):
        # Bonded glazing with edge gasket, sunshield, reflections, display.
        for s in (-1,1):
            for k,col in enumerate(('090f17','555f66',TINT)):
                y=lo+k*.023
                Y=hi-k*.022
                w=width-k*.028
                self.strip(s,[(y,w-.155),(y+.033,w-.076),(y+.09,w-.043),
                            (y+.352,w-.016),(Y-.335,w),(Y-.058,w-.002),(Y-.015,w-.044),(Y,w-.128)],col,.036+k*.012,11 if k==2 else 7)
            self.shape(s,[(lo+.076,.508,.576),(lo+.341,.452,.54),(hi-.36,.35,.474),
                          (hi-.084,.302,.421)],'344b5b',.071,1)
            self.shape(s,[(hi-.199,0,width-.081),(hi-.077,0,width-.078)],'1e303e',.064,5)
            self.shape(s,[(lo+.15,.05,.402),(lo+.29,.076,.309)],'202f3c',.066,2)
        target=MODELS[self.key]['dest']
        self.faceprint(-.446,label_y,.148,.16,'1','ffd080','151a1f',.069,'light')
        self.faceprint(.056,label_y,.167*len(target),.167,target,
                       'ff6a3e' if self.key=='cz1' else 'ffb957','111922',.072,'light','bold')
    def shackle(self):
        m=self.m
        e=self.e
        m.box(-.456,.481,e-1.672,.456,.858,e-.741,DARK)
        m.rod((0,.65,e-1.24),(0,.65,e-.223),.127,'2d3741',n=10)
        m.rod((0,.65,e-.42),(0,.65,e-.289),.152,STEEL,n=10)
        m.box(-.214,.491,e-.226,.213,.796,e-.053,STEEL)
        m.box(-.246,.519,e-.177,.253,.779,e-.049,ALLOY)
        for s in (-1,1):
            m.disc((s*.114,.651,e-.041),(0,0,1),.097,DARK,n=8)
            m.disc((s*.114,.651,e-.037),(0,0,1),.077,'0d1521',n=8)
            for v in (.551,.752):
                m.disc((s*.205,v,e-.036),(0,0,1),.016,WHITE,n=6)
            m.rod((s*.475,.634,e-.723),(s*.298,.398,e-.452),.036,BLACK,n=6)
            m.rod((s*.298,.398,e-.452),(s*.139,.476,e-.231),.036,BLACK,n=6)
        m.rod((-.108,.65,e-.035),(-.108,.65,e-.012),.059,GREY,n=8)
        m.box(.192,.576,e-.185,.247,.69,e-.104,'efa323')
    def plinth(self,s,color,h,bottom,vent=False):
        m=self.m
        e=self.e
        def block(u,v,a,b,vals,col):
            x,X=vals
            m.box(u*s,a,e+x,v*s,b,e+X,col)
        block(.702,1.279,bottom,.917,(-1.294,-.571),color)
        block(.755,1.368,bottom+.056,.917,(-1.519,-.697),color)
        block(.647,1.218,bottom+.084,.931,(-1.227,-.486),color)
        block(.626,1.268,.856,.958,(-.782,-.414),color)
        for j in range(4):
            y=h-.083+j*.052
            block(.754,1.179,y-.02,y+.02,(-.606,-.405),GREY)
            block(.771,1.163,y-.012,y+.012,(-.413,-.39),STEEL if vent else DARK)
    def ningbo(self):
        self.shell(WHITE)
        m=self.m
        for s in (-1,1):
            # Three seaward ribbons merge under the lamp alcove.
            for lower,upper,c,low,high in [(1.174,1.236,ICE,1.172,1.173),(1.269,1.349,BLUE,1.182,1.193),
                                         (1.391,1.503,BLUE,1.218,1.318)]:
                self.flank(s,[(0,lower,upper),(.734,lower,upper),(.919,(low+lower)/2,(high+upper)/2),(None,low,high)],c)
            for u,v,a,b,c in [(1.195,1.217,1.029,1.059,ICE),(1.235,1.32,1.062,1.139,BLUE)]:
                for i in range(12):
                    def edge(j,k):
                        t=j/12
                        return self.pt(s*EDGE*t,(a,b)[k]+((u,v)[k]-(a,b)[k])*(.5-.5*cos(pi*t)),.015)
                    m.face([edge(i,0),edge(i,1),edge(i+1,1),edge(i+1,0)],c,normal=(s,0,1))
            self.flank(s,[(0,1.745,2.903),(.996,1.745,2.903),(1.102,1.797,2.818),(1.211,1.923,2.64)],BLACK)
            self.driver(s)
            self.plinth(s,'526574',.697,.526,True)
            self.strip(s,[(1.181,.185),(1.215,.407),(1.285,.578),(1.402,.738),
                (1.605,.849),(1.881,.902),(2.345,.939),(2.853,.971),(3.09,1.002),
                (3.175,1.042),(3.322,1.096)],BLACK,.015,6)
            self.shape(s,[(1.203,0,.187),(1.238,.305,.398),(1.302,.511,.57),
                (1.419,.678,.722),(1.612,.793,.826),(1.889,.872,.897)],'2985e2',.028,4)
            self.shape(s,[(1.385,.772,.855),(1.47,.808,1.011),
                    (1.625,.867,1.093),(1.877,.91,1.14),(1.918,.929,1.087)],BLACK,.019,3)
            self.shape(s,[(1.413,.804,.858),(1.481,.838,.991),(1.625,.894,1.074),
                           (1.863,.937,1.109),(1.887,.952,1.078)],'a0b2c3',.026,3)
            for u,y,r,t in [(.934,1.514,.055,True),(.978,1.652,.073,False),(1.01,1.799,.078,False)]:
                self.lamp(s,u,y,r,t)
        self.windshield(1.854,2.916,.883,3.102)
        self.wiper(-.208,1.759,.346,2.265)
        m.disc(self.pt(0,1.476,.043),(0,0,1),.137,WHITE,n=20)
        m.disc(self.pt(0,1.476,.049),(0,0,1),.116,BLUE,n=20)
        for s in (-1,1):
            self.shape(s,[(1.398,.053,.066),(1.478,0,.071),(1.554,0,.095)],WHITE,.054,2)
    def shaoxing(self):
        self.shell(WHITE)
        m=self.m
        for s in (-1,1):
            # The opera-mask red side fades into a narrow cant rail.
            self.flank(s,[(0,1.624,1.773),(.948,1.624,1.773),(1.103,1.742,2.498),(None,1.926,2.598)],MAG)
            self.flank(s,[(0,1.773,2.917),(.93,1.773,2.917),(1.028,1.879,2.883),(1.092,2.105,2.762)],BLACK,.011)
            self.flank(s,[(0,3.058,3.175),(.89,3.058,3.175),(1.,2.987,3.175),
                          (1.022,1.976,3.175),(None,1.927,3.175)],MAG,.009)
            # A two-tone brow laid over the upper cylindrical part of the nose.
            self.driver(s)
            self.shape(s,[(1.308,.31,.471),(1.351,.622,.891),(1.391,.789,1.033),
                (1.516,.99,1.263),(1.718,1.107,1.463),(1.926,1.114,EDGE),
                (2.208,1.086,EDGE),(2.724,1.066,EDGE),(3.09,1.065,EDGE),
                (3.175,1.058,EDGE),(3.322,1.025,EDGE),(3.454,.958,EDGE)],MAG,.015,6)
            self.strip(s,[(3.351,1.133),(3.454,1.209),(3.54,1.439),
                          (3.582,EDGE),(3.608,EDGE),(3.616,EDGE)],MAG,.019,6)
            self.strip(s,[(1.298,.286),(1.326,.694),(1.362,.913),(1.44,1.136),(1.475,1.148)],MAG,.022,6)
            # White tusks and nearly triangular lower headlight openings.
            self.strip(s,[(1.616,.158),(1.657,.436),(1.736,.711),(1.856,.931),
                   (1.986,1.021),(2.208,1.056),(2.724,1.094),(3.081,1.095),
                   (3.175,1.086),(3.255,1.043),(3.295,.963),(3.332,.749),(3.354,.309)],BLACK,.024,6)
            self.shape(s,[(1.616,.72,.811),(1.663,.689,.953),(1.731,.685,1.037),
                           (1.864,.888,1.087),(2.004,.981,1.109),(2.229,1.04,1.082)],'c3afbc',.034,4)
            self.shape(s,[(1.64,.72,.791),(1.675,.684,.882),(1.824,.879,1.039),
                           (1.954,.981,1.093),(2.17,1.047,1.074)],ALLOY,.044,3)
            self.lamp(s,.821,1.739,.091,False,.085)
            self.lamp(s,.978,1.858,.047,True,.085)
            self.shape(s,[(1.449,.58,1.074),(1.502,.574,1.026),(1.535,.574,.976)],'f3e4ec',.032,4)
            for v in (.797,.848,.899):
                m.box(s*.596,v,self.e-.755,s*1.078,v+.043,self.e-.351,DARK)
        self.windshield(1.992,3.008,.955,3.132)
        self.wiper(.033,1.911,-.431,2.402)
        self.faceprint(0,1.181,.493,.087,'010201','50616b',WHITE,.028)
        m.disc(self.pt(0,1.752,.053),(0,0,1),.121,MAG,n=24)
        for s in (-1,1):
            self.shape(s,[(1.686,.014,.061),(1.734,.01,.099),(1.763,.014,.074),(1.816,.035,.061)],WHITE,.066,2)
    def changzhou(self):
        self.shell(RED)
        m=self.m
        for s in (-1,1):
            # Near-black wing from the side windows to under the headlights.
            self.flank(s,[(0,.91,1.627),(.943,.91,1.627),(1.218,.91,1.556),(1.547,.91,1.284),
                         (None,.91,1.098)],WHITE,.005)
            self.flank(s,[(0,1.73,3.003),(.946,1.73,3.003),(1.123,1.716,2.985),
                         (1.30,1.652,2.836),(None,1.491,2.433)],BLACK,.009)
            self.driver(s)
            self.plinth(s,RED,.901,.401)
            self.strip(s,[(1.148,0),(1.172,.101),(1.329,.258),(1.59,.539),(1.853,.806),
                      (2.082,.943),(2.459,1.019),(2.837,1.088),(3.09,1.124),(3.175,1.129),
                      (3.322,1.144),(3.454,1.196),(3.54,1.232),(3.582,1.379),
                      (3.608,1.46),(3.616,1.55)],ALLOY,.018,6)
            self.strip(s,[(1.262,0),(1.296,.081),(1.57,.385),(1.841,.683),(1.973,.806),
                      (2.174,.899),(2.459,.978),(2.837,1.051),(3.09,1.093),(3.175,1.1),
                      (3.322,1.117),(3.454,1.161),(3.54,1.2),(3.582,1.343),
                      (3.608,1.429),(3.616,1.53)],BLACK,.029,6)
            self.shape(s,[(.931,.571,.771),(1.176,.842,1.188),(1.486,.926,EDGE),
                           (1.705,1.018,EDGE),(1.92,1.211,EDGE),(2.172,1.486,EDGE),
                           (2.436,1.699,EDGE)],BLACK,.014,7)
            self.shape(s,[(1.249,.936,1.049),(1.425,.957,1.174),(1.59,.993,1.255),
                       (1.734,1.113,1.301),(1.95,1.298,1.325)],'313d4a',.029,4)
            self.lamp(s,1.112,1.563,.078,False,.084)
            self.lamp(s,1.206,1.708,.067,False,.091)
            self.lamp(s,1.086,1.378,.052,True,.079)
            self.shape(s,[(1.005,.645,.829),(1.291,.902,1.01),(1.441,.95,1.023)],
                       '2a333a',.03,3)
        self.windshield(1.933,2.996,.881,3.166)
        self.wiper(-.152,1.845,.293,2.263)
        self.faceprint(0,1.054,.432,.125,'0102',BLACK,RED,.027)
        for s in (-1,1):
            m.rod(self.pt(.101*s,1.533,.067),self.pt(.101*s,1.713,.067),.014,RED,n=5)
            m.rod(self.pt(.055*s,1.554,.067),self.pt(.055*s,1.666,.067),.012,RED,n=5)
        for y,w in [(1.712,.103),(1.665,.052),(1.536,.1)]:
            m.rod(self.pt(-w,y,.067),self.pt(w,y,.067),.014,RED,n=5)

def front(m,key,root,end):
    cab=Cab(m,key,root,end)
    lo,hi,w={'nb1':(1.854,2.916,.883),'sx1':(1.992,3.008,.955),'cz1':(1.933,2.996,.881)}[key]
    lo+=.076
    hi-=.076
    w-=.087
    profile=[(lo,w-.155),(lo+.028,w-.083),(lo+.08,w-.052),
             (lo+.312,w-.022),(hi-.328,w),(hi-.059,w-.002),
             (hi-.021,w-.036),(hi,w-.124)]
    windows=[_sash(.496,2.3395,.413,.866,.058)]
    if key!='sx1':
        far=end-root-(1.251 if key=='nb1' else 1.505)
        windows.append([(.968,1.897),(far-.076,1.897),(far-.071,1.974),
                        (far-.172,2.661),(far-.261,2.766),(.968,2.766)])
    with _liner(m,root,profile,windows,TINT):
        {'nb1':cab.ningbo,'sx1':cab.shaoxing,'cz1':cab.changzhou}[key]()
    _cab_trim(m,root,end,key,profile,windows,lambda x,y,d:cab.pt(x,y,.062+d),desk(key)[0])
    cab.wiper_hardware()
    cab.shackle()
