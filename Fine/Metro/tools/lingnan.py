"""Guangdong cabs with individually lofted fairings, visors, lamps and markings."""
from math import pi, cos, sin
from bisect import bisect_right
from coaches import side, rounded
from aperture import split, planes

W='f2f3ef'
F='d62234'
D='ca1830'
B='07539f'
G='e4ae42'
I='101b27'
TRIM='384b5a'
SIL='acb9c2'
GL='213847'
LENS='405666'
INK='10151a'
LIT='fff5d5'
MODELS={
 'fs2':dict(city='佛山',line='2',model='SFM53',train='B',doors=4,
    head=20.02,mid=19.52,nose=2.61,number='02A043',consist='HPMMPT',
    bands=[(1.02,'828e95'),(1.34,W),(1.69,F),(1.785,W),(2.867,I),(3.09,W)],
    door='a4adb2',accent=F,seat='9eaab1',dest='南庄',start='广州南站',
    via=['林岳西','登洲','湾华','魁奇路','石湾','张槎'],
    sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-691-T.html',
             'https://www.trainnets.com/archives/62123',
             'https://huacheng.gz-cmc.com/pages/2021/12/24/f3981578c7f5417e8464c4f9a7c23b2d.html'],
    note='佛山红腰带与银灰车门，前灯取意岭南醒狮。'),
 'dg2':dict(city='东莞',line='2',model='PM063',train='B',doors=3,doorwidth=1.4,
    head=21.26,mid=19.52,nose=3.62,number='02004',consist='HPMMPT',
    bands=[(1.012,'7d8a92'),(1.415,W),(1.613,D),(1.658,W),(1.723,D),
           (1.801,W),(2.853,I),(3.09,W)],
    door='bands',accent=D,seat='4f8aab',dest='东莞火车站',start='虎门火车站',
    via=['展览中心','寮厦','西平','鸿福路','东城','榴花公园'],
    sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-350-T.html',
             'https://www.chinametro.net/index.php?aid=40851&id=539&m=mobilenewscon',
             'https://www.rmzxw.com.cn/c/2014-10-24/397387.shtml?n2m=1'],
    note='长车头、红白飘带，每辆车单侧三对客门。'),
 'gz18':dict(city='广州',line='18',model='D1',train='D',doors=4,headDoors=3,doorwidth=1.5,
    head=24.6,mid=22.8,nose=4.68,number='18A003',consist='HPMMMMPT',
    bands=[(1.03,'88949c'),(1.342,W),(1.392,G),(1.724,B),(1.812,W),(2.884,I),(3.09,W)],
    door='bands',accent=B,seat='737f86',dest='万顷沙',start='冼村',
    via=['磨碟沙','沙溪','南村万博','番禺广场','横沥'],
    sources=['https://www.crrcgc.cc/crrcgc/2020-10/09/article_180646B2965A4BEEB634837CBFFB7108.html',
             'https://gzw.gz.gov.cn/qy/qydt/content/post_6727537.html',
             'https://zh.wikipedia.org/wiki/广州地铁十八号线／二十二号线列车'],
    note='湾区蓝与金色腰线，飞翼形车头，端车单侧三对门，中间车四对门。')
}

# At each waterline: height, longitudinal setback of centre, width at
# cheek, length of rounded corner, extent of the comparatively flat brow.
LINES={
 'fs2':[(.57,.56,1.235,.308,.54),(.697,.425,1.34,.31,.59),(.91,.36,1.396,.322,.645),
        (1.02,.319,1.41,.331,.65),(1.23,.286,1.42,.368,.64),(1.51,.292,1.42,.433,.645),
        (1.707,.316,1.42,.446,.672),(1.83,.344,1.42,.451,.69),(2.27,.409,1.42,.444,.68),
        (2.82,.508,1.42,.467,.673),(3.09,.58,1.42,.486,.658),(3.175,.611,1.417,.492,.648),
        (3.322,.696,1.38,.51,.62),(3.454,.799,1.281,.475,.58),
        (3.54,.912,1.116,.387,.55),(3.582,1.01,.87,.308,.35),(3.608,1.12,.51,.203,.15),
        (3.616,1.303,0,0,0)],
 'dg2':[(.516,.735,1.157,.623,.37),(.69,.547,1.244,.591,.332),(.91,.377,1.303,.658,.35),
        (1.053,.312,1.34,.701,.356),(1.265,.249,1.381,.753,.37),
        (1.455,.232,1.398,.841,.37),(1.669,.266,1.412,.871,.363),
        (1.804,.333,1.42,.892,.394),(2.10,.523,1.42,.865,.413),
        (2.448,.756,1.42,.853,.417),(2.785,.999,1.42,.793,.434),(3.09,1.233,1.42,.731,.401),
        (3.175,1.317,1.417,.71,.387),(3.322,1.493,1.38,.602,.351),(3.454,1.712,1.281,.474,.32),
        (3.54,1.877,1.116,.412,.318),(3.582,2.024,.87,.317,.308),(3.608,2.134,.51,.215,.21),
        (3.616,2.331,0,0,0)],
 'gz18':[(.445,.694,1.079,1.26,.153),(.657,.449,1.14,1.349,.142),(.91,.261,1.202,1.359,.152),
         (1.085,.168,1.237,1.354,.161),(1.229,.125,1.295,1.375,.178),
         (1.422,.134,1.335,1.383,.179),(1.648,.199,1.382,1.443,.199),
         (1.835,.305,1.395,1.451,.219),(2.022,.508,1.41,1.44,.231),
         (2.31,.88,1.42,1.409,.246),(2.59,1.282,1.42,1.32,.25),
         (2.855,1.696,1.42,1.201,.233),(3.09,2.099,1.42,1.024,.216),
         (3.175,2.282,1.417,.944,.204),(3.322,2.642,1.38,.816,.18),
         (3.454,2.965,1.281,.701,.15),(3.54,3.235,1.116,.522,.111),
         (3.582,3.472,.87,.363,.094),(3.608,3.694,.51,.201,.048),(3.616,3.858,0,0,0)]
}
ARCH=[(.41,1.42),(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
      (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
def lerp(a,b,t):
    return a+(b-a)*t

def desk(key):
    return {'fs2':1.29,'dg2':1.52,'gz18':1.60}[key],0.


def sample(rows,y):
    j=min(len(rows)-1,max(1,bisect_right(rows,(y,99))))
    a,b=rows[j-1],rows[j]
    t=(y-a[0])/(b[0]-a[0])
    if rows is ARCH or not 0<t<1:
        return tuple(lerp(x,X,t) for x,X in zip(a[1:],b[1:]))
    # Tangents vanish at local extrema to retain the distinct stepped waists.
    def blend(k):
        def slope(i):
            p,q=rows[i:i+2]
            return (q[k]-p[k])/(q[0]-p[0])
        def tangent(i):
            if i==0:return slope(i)
            if i==len(rows)-1:return slope(i-1)
            m,n=slope(i-1),slope(i)
            return 2*m*n/(m+n) if m*n>0 else 0.
        return (lerp(a[k],b[k],t*t*(3-2*t))+
                (b[0]-a[0])*t*(1-t)*((1-t)*tangent(j-1)-t*tangent(j)))
    return tuple(blend(k) for k in range(1,len(a)))


GLAZING={
 'fs2':[(1.839,0),(1.878,.49),(1.921,.671),(2.103,.741),(2.731,.759),(2.833,.737),(2.884,.69)],
 'dg2':[(1.805,.033),(1.842,.409),(1.944,.632),(2.124,.708),(2.608,.768),(2.817,.785),(2.867,.735)],
 'gz18':[(1.887,.01),(1.955,.361),(2.085,.502),(2.308,.613),(2.638,.71),(2.846,.731),(2.901,.68)]
}

def _ports(key):
    r={'fs2':.437,'dg2':.375,'gz18':.416}[key]
    return [(.084,r-.027,2.014,2.765,.045),(r+.04,.948,2.022,2.774,.044)]

def _port(l,r,a,b,s):
    return [(l,a+.037),(l+.019,a),(r-.022,a),(r,a+.046),
            (r-s,b-.046),(r-s-.024,b),(l+.023,b),(l,b-.038)]

class Cab:
    def __init__(self,m,key,root,end):
        self.m,self.key,self.root,self.end=m,key,root,end
        self.rows=LINES[key]
        self.facets=[]
        self.pane=GLAZING[key]
        self.cut=planes([(x,y) for y,x in self.pane]+[(-x,y) for y,x in reversed(self.pane)])
        self.slots=[planes(_port(*r)) for r in _ports(key)]

    def p(self,u,y,d=0):
        back,w,bend,flat=sample(self.rows,y)
        t=max(0,(abs(u)-flat)/(1-flat))
        # The flat centre flows into a tightly radiused cheek.
        f=.29*u*u+.71*(.61*t*t+.39*t**5)
        return (u*w,y,self.end-back-bend*f+d)

    def q(self,t,y,s,d=0):
        x,_,z=self.p(1,y)
        return s*(lerp(sample(ARCH,y)[0],x,t*t)+d),y,lerp(self.root,z,t)

    def composite(self,points,col,offset=0.,mask=False):
        # Work in surface coordinates. The same edge cuts the metal, adhesive
        # and inner trim; every resulting glass patch follows the actual rake.
        out,glass=split(points,self.cut)
        normal=(points[0][0],0,1)
        def panel(poly,d,c,g,n):
            self.m.face([(x,y,z+d) for u,h,x,y,z in poly],c,g,n)
        for poly in out:
            if len(poly)>2:
                panel(poly,offset,col,'body',normal)
                if not mask and 1.65<points[0][1]<3.18:
                    panel(poly,-.037,'293947','interior',(-normal[0],0,-1))
        if len(glass)>2 and not mask:
            panel(glass,.002,'21405c69','glass',normal)
            panel(glass,-.006,'7396b12d','glass',(-normal[0],0,-1))

    def flank(self,pts,s,c,d):
        pieces=[pts]
        if max(y for t,y in pts)>2.014 and min(y for t,y in pts)<2.774:
            for edges in self.slots:
                pieces=[p for polygon in pieces for p in split(polygon,edges)[0] if len(p)>2]
        for polygon in pieces:
            self.m.face([self.q(t,y,s,d) for t,y in polygon],c,normal=(s,0,0))
            if d==0 and 1.34<pts[0][1]<3.14:
                self.m.face([self.q(t,y,s,-.052) for t,y in polygon],
                            '344556' if pts[0][1]>1.79 else '7a8b96','interior',(-s,0,0))

    def skin(self):
        m=self.m
        gz=self.key=='gz18'
        fs=self.key=='fs2'
        band=MODELS[self.key]['bands']
        layers=sorted(set([r[0] for r in self.rows]+[v for v,c in band]+[.91]))
        layers=sorted(set(layers+[(r[0]+t[0])*.5 for r,t in zip(self.rows,self.rows[1:])
                                      if r[0]>=3.09 or r[0]<1.06 or t[0]-r[0]>.26]))
        us=[0,.176,.345,.49,.62,.728,.809,.871,.923,.955,.981,1]
        for s in (-1,1):
            for y,Y in zip(layers,layers[1:]):
                fc=W
                if Y<=.91: fc=TRIM if gz else F if fs else '566574'
                if fs and (1.02<Y<1.33 or Y>3.09):fc=F
                if gz and 1.085<Y<3.54:fc=B
                for a,b in zip(us,us[1:]):
                    ij=[(s*a,y),(s*b,y),(s*b,Y),(s*a,Y)]
                    points=[self.p(*pt) for pt in ij]
                    cut=Y>self.pane[0][0] and y<self.pane[-1][0] and a<.81
                    if not cut:
                        m.face(points,fc,normal=(s*a,0,1))
                        if 1.47<Y<3.18:
                            m.face([(x*.973,h,z-.045) for x,h,z in points],
                                   '334454','interior',(-s*a,0,-1))
                    for tri in ((0,1,2),(0,2,3)):
                        if cut:self.composite([(*ij[i],*points[i]) for i in tri],fc)
                        self.facets.append((min(s*a,s*b),max(s*a,s*b),y,Y,
                                            [(*ij[i],*points[i]) for i in tri]))
                sc=next((col for h,col in band if h>=Y),W)
                if Y<=.91:sc='566574'
                # Waist stripes continue around the leading corners.
                for t,T in [(0,.35),(.35,.67),(.67,1)]:
                    col=sc
                    if fs and Y>3.09 and t>=.35:col=F
                    if gz and t>=.67 and Y>1.085 and Y<3.54:col=B
                    if gz and t==.35 and sc==G:col=B
                    if Y>3.454 and not (fs and t>=.35):col='cfd9de'
                    self.flank([(t,y),(t,Y),(T,Y),(T,y)],s,col,0)
            low=layers[0]
            for a,b in zip(us,us[1:]):
                m.face([(0,low,self.p(1,low)[2]-.10),self.p(s*a,low),self.p(s*b,low)],TRIM,normal=(0,-1,0))
        # The roof flattens at the last station and meets the saloon roof.
        m.box(-1.235,.69,self.root,1.235,.894,self.end-1.27,TRIM)

    def patch(self,y,Y,l,r,L,R,col,d,group,uv=None):
        # Clip the paint to the underlying metal triangles. This keeps both
        # thin bands and destination lettering flush across the cheek radius.
        for x1,x2,y1,y2,tri in self.facets:
            if x2<=min(l,L) or x1>=max(r,R) or y2<=y or y1>=Y:
                continue
            points=tri
            for a,b,c in ((0,1,-y),(0,-1,Y),(Y-y,l-L,L*y-l*Y),(y-Y,R-r,r*Y-R*y)):
                out=[]
                prev=points[-1]
                hp=a*prev[0]+b*prev[1]+c
                for pt in points:
                    h=a*pt[0]+b*pt[1]+c
                    if (hp<0)!=(h<0):
                        out.append(tuple(lerp(j,k,hp/(hp-h)) for j,k in zip(prev,pt)))
                    if h>=0: out.append(pt)
                    prev,hp=pt,h
                points=out
                if len(points)<3: break
            if len(points)<3: continue
            if col==INK and d==.009:
                self.composite(points,col,d,True)
                continue
            tex=None
            if uv:
                tex=[(lerp(uv[1][0],uv[2][0],(q[0]-l)/(r-l)),
                      lerp(uv[1][1],uv[0][1],(q[1]-y)/(Y-y))) for q in points]
            self.m.face([(q[2],q[3],q[4]+d) for q in points],col,group,
                        normal=((x1+x2)/2,0,1),uv=tex)

    def scarf(self,rows,col,d,s=1,group='body'):
        for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
            if s<0: l,r,L,R=-r,-l,-R,-L
            self.patch(y,Y,l,r,L,R,col,d,group)

    def visor(self,rows,glass,s):
        self.scarf([(y,0,u) for y,u in rows],INK,.009,s)
        assert glass==self.pane
        # Bonded windscreen edge and deep, matte dashboard return.
        for j,((y,a),(Y,b)) in enumerate(zip(glass,glass[1:])):
            v=self.p(s*a,y,.008);w=self.p(s*b,Y,.008)
            self.m.rod(v,w,.014,'21303d',n=6)
            self.m.face([v,w,self.p(s*b,Y,-.052),self.p(s*a,y,-.052)],'222f3e',
                        'interior',(-s,0,-.1))
            if j<3:
                stop=self.root+desk(self.key)[0]+.226
                start=0 if not j else s*a*1.415
                lip=[self.p(s*a,y,-.052),self.p(s*b,Y,-.052),
                     (s*b*1.415,1.734,stop),(start,1.734,stop)]
                self.m.face(lip,'28313a@leather','interior',(0,1,0))
                if not j and a>0:
                    self.m.face([lip[-1],lip[0],self.p(0,y,-.052)],'28313a@leather','interior',(0,1,0))
                if j==2:
                    self.m.face([lip[1],lip[2],(s*1.322,1.734,stop),
                                 self.p(s*.933,1.792,-.067)],
                                '25313e','interior',(0,1,0))
        for y,last in (glass[0],glass[-1]):
            for j in range(5):
                a=s*last*j/5;b=s*last*(j+1)/5
                self.m.face([self.p(a,y,.008),self.p(b,y,.008),
                             self.p(b,y,-.054),self.p(a,y,-.054)],'34404f','interior',(0,1 if y<2 else -1,0))

    def label(self,u,y,w,h,caption,fg,bg=INK,g='body',font='bold'):
        uv=self.m.atlas.lettering(caption,fg,bg,font)
        self.patch(y-h/2,y+h/2,u-w/2,u+w/2,u-w/2,u+w/2,None,.026,g,uv)

    def line(self,pts,r,c,d=.029,group='body'):
        for a,b in zip(pts,pts[1:]):
            self.m.rod(self.p(*a,d),self.p(*b,d),r,c,group,n=5)

    def projector(self,u,y,r,on):
        for radius,shade,d,g in ((1.21,INK,.033,'body'),(1.06,SIL,.039,'body'),(.94,LENS,.045,'body'),
                                  (.8,'e5f9ff' if on else 'ae242f',.051,'body'),
                                  (.68,'fffbe1' if on else 'ff2833',.057,'headlight' if on else 'taillight')):
            points=[self.p(u+radius*r*.73*cos(k*pi/10),y+radius*r*sin(k*pi/10),d) for k in range(20)]
            for j in range(20):
                self.m.face([self.p(u,y,d),points[j-1],points[j]],shade,g,normal=(u,0,1))

    def driver(self,s,tend,accent):
        # Sliding driver's window and the rear-facing cab access door.
        def panel(pts,col,d):
            self.flank(pts,s,col,d)
        def pane(l,r,a,b,d,c,slant):
            panel([(l,a+.03),(l+.02,a),(r-.022,a),(r,a+.065),
                   (r-slant,b-.066),(r-slant-.034,b),(l+.029,b),(l,b-.042)],c,d)
        pane(.065,tend,1.975,2.81,.016,INK,.045)

        pane(tend+.019,.979,1.973,2.812,.015,INK,.037)
        for args in _ports(self.key):
            slot=_port(*args)
            for col,d,sign in [('24446262',.005,s),('7695b229',-.005,-s)]:
                self.m.face([self.q(t,y,s,d) for t,y in slot],col,'glass',(sign,0,0))
            for p,q in zip(slot,slot[1:]+slot[:1]):
                self.m.face([self.q(*p,s,.016),self.q(*q,s,.016),
                             self.q(*q,s,-.053),self.q(*p,s,-.053)],'26313e','interior',(-s,0,-.001))
        panel([(.085,2.429),(tend-.041,2.429),(tend-.043,2.45),(.085,2.45)],TRIM,.028)
        self.m.rod(self.q(.084,2.43,s,.018),self.q(tend-.056,2.43,s,.018),.012,'a7acb0@metal',n=6)
        for t in (.032,tend+.004):
            for a,b in [(1.016,1.454),(1.454,1.822),(1.822,2.782),(2.782,2.995)]:
                panel([(t,a),(t+.009,a),(t+.009,b),(t,b)],'63717b',.012)
        for y in (1.016,2.994):
            panel([(.032,y),(tend+.01,y),(tend+.01,y+.013),(.032,y+.013)],'63717b',.009)
        panel([(.089,1.748),(.193,1.748),(.193,1.788),(.089,1.788)],TRIM,.024)
        panel([(.096,1.76),(.183,1.76),(.183,1.775),(.096,1.775)],SIL,.03)
        for i in range(2):
            self.m.box(1.225*s,.647+i*.157,self.root+.147,1.46*s,.68+i*.157,self.root+.667,TRIM)
        self.m.label(side(s,self.root+.415,1.187,.536,.12,1.431),MODELS[self.key]['number'],TRIM,W,font='din')
        panel([(.103,2.878),(.255,2.878),(.255,2.942),(.103,2.942)],TRIM,.017)
        panel([(.119,2.892),(.238,2.892),(.238,2.93),(.119,2.93)],'ffbd48',.02)
        for j in range(4):
            y=1.062+j*.044
            panel([(.53,y),(.753,y),(.753,y+.018),(.53,y+.018)],'5e6a74',.015)
        panel([(.29,1.727),(.304,1.727),(.304,1.899),(.29,1.899)],SIL,.026)

    def detail(self):
        m=self.m
        reach=self.p(1,3.113)[2]-.036
        stop=self.root+desk(self.key)[0]+.231
        m.box(-1.322,.925,self.root,1.322,.996,stop,'525e68','interior')
        m.box(-1.326,3.135,self.root,1.326,3.185,reach,'c7cfd0','interior')
        for s in (-1,1):
            # Close the console return and add the pair of demister outlets.
            m.box(s*.771,1.039,stop,s*1.318,1.729,stop+.043,'334350','interior')
            m.box(s*.785,1.711,stop-.037,s*1.315,1.734,stop,'465666','interior')
            for i in range(5):
                x=s*(.87+i*.059)
                m.box(x,1.41,stop-.01,x+.027*s,1.55,stop,'152334','interior')
            for i in range(2):
                m.box(s*.89,1.729,stop+.019+i*.024,s*1.216,1.738,stop+.031+i*.024,'152334','interior')
            m.box(.629*s,3.12,self.root+.099,.712*s,3.137,reach-.06,'fff4de','light')
            for k in range(5):
                x=.82+.048*k
                m.box(x*s,3.13,self.root+.23,(x+.016)*s,3.139,reach-.16,'495765','interior')
            for i in range(9):
                a=s*i/9;b=s*(i+1)/9
                m.face([(a*1.328,3.138,reach),(b*1.328,3.138,reach),
                        self.p(b,2.906,-.051),self.p(a,2.906,-.051)],'475662','interior',(0,-1,-.04))
                m.face([self.p(a,2.906,-.051),self.p(b,2.906,-.051),
                        self.p(b,2.864,-.056),self.p(a,2.864,-.056)],'253240','interior',(0,0,-1))
            z=self.q(.046,1.825,s,-.072)[2]
            m.rod((s*1.31,1.468,z),(s*1.31,1.898,z),.018,'a7acb0@metal','interior')
            for h in (1.47,1.887):
                m.rod((s*1.31,h,z),(s*1.4,h,z),.018,'566573','interior')
            # Exterior wiper pivots, articulated arm and resilient blade.
            p,j,k={'fs2':((.54,1.841),(.358,1.951),(.214,2.127)),
                   'dg2':((.538,1.883),(.423,1.993),(.323,2.126)),
                   'gz18':((.418,1.964),(.336,2.057),(.246,2.155))}[self.key]
            def v(q,d=.043,du=0):return self.p(s*(q[0]+du),q[1],d)
            m.rod(v(p,.002),v(p,.068),.035,TRIM,n=10)
            m.disc(v(p,.07),(0,0,1),.021,'94a1a8',n=8)
            m.rod(v(p,.045,.018),v(j,.045,.018),.007,INK,n=6)
            m.rod(v(j,.045,.018),v(k,.052,.018),.007,INK,n=6)
            m.rod(v(k,.029),v(k,.07),.021,TRIM,n=8)
            m.disc(v(k,.071),(0,0,1),.012,'acb9c2',n=6)

    def hook(self):
        # Buffer beam and exposed automatic coupler, mounted in a black recess.
        m=self.m
        z=self.end
        m.box(-.362,.653,z-.438,.362,.999,z-.271,INK)
        m.box(-.271,.707,z-.31,.271,.902,z-.132,TRIM)
        m.box(-.209,.699,z-.145,.209,.911,z-.081,'66747f')
        m.box(-.213,.932,z-.25,.213,.97,z-.155,SIL)
        for s in (-1,1):
            m.rod((s*.135,.828,z-.081),(s*.135,.828,z-.037),.081,TRIM,n=8)
            m.disc((s*.135,.828,z-.031),(0,0,1),.051,INK,n=8)
            m.rod((s*.279,.834,z-.251),(s*.355,.572,z-.189),.027,TRIM,n=6)
            m.box(s*.306,.536,z-.238,s*.381,.593,z-.15,'c88c42')
        m.box(-.05,.709,z-.091,.05,.783,z-.011,INK)

def foshan(c):
    # The rounded, red-framed mask is interrupted by sharply upswept lamp pockets.
    c.hook()
    for s in (-1,1):
        c.driver(s,.437,F)
        c.scarf([(1.227,.27,.84),(1.34,.39,.94),(1.535,.62,1),(1.69,.765,1),
                 (1.83,.826,.997),(2.24,.873,.976),(2.81,.842,.947),(3.09,.733,.914),
                 (3.21,.59,.88),(3.322,0,.799)],F,.005,s)
        c.visor([(1.642,.0),(1.733,.465),(1.86,.739),(2.039,.811),
                 (2.773,.817),(3.071,.748),(3.169,.629),(3.209,0)],
                [(1.839,0),(1.878,.49),(1.921,.671),(2.103,.741),
                 (2.731,.759),(2.833,.737),(2.884,.69)],s)
        c.scarf([(1.265,.461,.559),(1.383,.472,.771),(1.513,.52,.843),
                 (1.654,.667,.891),(1.777,.815,.895),(1.847,.889,.89)],I,.02,s)
        c.scarf([(1.302,.523,.553),(1.386,.542,.693),(1.476,.671,.811),
                 (1.571,.798,.848),(1.701,.877,.878)],SIL,.027,s)
        c.projector(s*.60,1.496,.101,True)
        c.projector(s*.766,1.609,.058,False)
        c.line([(s*.509,1.327),(s*.653,1.391),(s*.776,1.469),(s*.833,1.562)],.015,LIT,.045,'headlight')
        c.line([(s*.54,1.841),(s*.358,1.951),(s*.214,2.127)],.015,INK,.043)
        c.line([(s*.095,2.005),(s*.35,2.248)],.018,INK,.049)
        # Bronze relief in the skirt.
        c.scarf([(.704,.467,.771),(.838,.51,.913),(.907,.772,.924)],'8c1723',.017,s)
        c.scarf([(.752,.541,.743),(.784,.595,.793)],'b2c0c5',.025,s)
    c.label(0,3.013,.545,.148,'2   南庄','ffac53',INK,'light')
    c.label(0,1.116,.365,.099,'02A043',W,F,font='din')
    # White-red interlocking monogram, centred on the bow.
    c.line([(-.054,1.517),(.01,1.593),(.074,1.537),(.022,1.475),(.022,1.372)],.022,F)
    c.line([(-.07,1.39),(-.07,1.466),(.018,1.536)],.022,F)
    c.line([(-.015,1.423),(.018,1.45),(.075,1.41)],.019,F)

def dongguan(c):
    # PM063 has a deeper bell mouth and two ribbons per flank.
    c.hook()
    for s in (-1,1):
        c.driver(s,.375,D)
        c.visor([(1.655,0),(1.7,.421),(1.789,.626),(1.946,.744),(2.237,.81),
                 (2.8,.87),(3.089,.845),(3.207,.761),(3.264,.601),(3.285,0)],
                [(1.805,.033),(1.842,.409),(1.944,.632),(2.124,.708),
                 (2.608,.768),(2.817,.785),(2.867,.735)],s)
        c.scarf([(.91,.519,.833),(1.053,.378,.753),(1.265,.221,.483),
                 (1.415,.252,.51),(1.455,.27,.521),(1.568,.524,.819),(1.613,.753,1)],D,.009,s)
        c.scarf([(1.415,.967,1),(1.507,.84,1),(1.613,.754,1)],D,.008,s)
        c.scarf([(1.456,.411,.438),(1.614,.668,.827),(1.658,.759,1),
                 (1.723,.944,1)],D,.018,s)
        c.scarf([(1.087,.544,.604),(1.242,.436,.749),(1.382,.473,.817),
                 (1.487,.593,.865),(1.578,.78,.888),(1.647,.872,.873)],INK,.026,s)
        c.scarf([(1.145,.555,.601),(1.284,.509,.719),(1.387,.502,.767),
                 (1.465,.673,.807),(1.535,.812,.835)],TRIM,.036,s)
        c.projector(s*.582,1.323,.106,True)
        c.projector(s*.737,1.413,.069,True)
        c.projector(s*.824,1.496,.046,False)
        c.line([(s*.483,1.247),(s*.638,1.181),(s*.758,1.327),(s*.838,1.477)],.014,LIT,.055,'headlight')
        c.scarf([(.613,.416,.784),(.751,.387,.886),(.873,.457,.916)],D,.011,s)
        c.line([(s*.538,1.883),(s*.423,1.993),(s*.323,2.126)],.016,INK,.039)
        c.line([(s*.162,1.996),(s*.456,2.23)],.017,INK,.049)
    c.label(0,3.003,.689,.168,'2  东莞火车站','ffd96e',INK,'light')
    c.label(0,1.081,.298,.089,'02004',I,W,font='din')
    for s in (-1,1):
        c.line([(s*.107,1.291),(s*.107,1.459),(s*.059,1.527),(0,1.563)],.021,D,.031)
        c.line([(s*.062,1.308),(s*.062,1.438),(0,1.483)],.014,D,.03)
    c.line([(0,1.276),(0,1.461)],.019,D,.038)

def guangzhou(c):
    # A low, streamlined blue prow opening into gold-capped white wings.
    for s in (-1,1):
        c.driver(s,.416,B)
        for (l,h),(r,H) in zip(((.35,1.342),(.60,1.369),(.74,1.421),(.89,1.548)),
                               ((.60,1.369),(.74,1.421),(.89,1.548),(1,1.652))):
            c.m.face([c.q(l,h,s,.006),c.q(l,h+.054,s,.006),
                      c.q(r,H+.054,s,.006),c.q(r,H,s,.006)],G,normal=(s,0,0))
        c.scarf([(1.085,0,1),(1.237,0,1),(1.435,0,.688),(1.606,0,.428),
                 (1.719,0,.212),(1.761,0,.001)],W,.008,s)
        c.scarf([(1.246,.498,.998),(1.31,.311,.995),(1.413,.384,.971),
                 (1.535,.526,.912),(1.723,.688,1),(1.834,.806,.936)],B,.016,s)
        c.scarf([(1.285,.173,.298),(1.348,.406,.531),(1.441,.584,.651),
                 (1.645,.831,1),(1.717,.989,1)],G,.027,s)
        c.visor([(1.755,.006),(1.819,.349),(1.943,.571),(2.107,.661),
                 (2.57,.791),(2.907,.843),(3.091,.821),(3.195,.74),(3.293,.576),(3.326,0)],
                [(1.887,.01),(1.955,.361),(2.085,.502),(2.308,.613),
                 (2.638,.71),(2.846,.731),(2.901,.68)],s)
        # Wing-shaped light rails with two projectors and a marker.
        c.scarf([(1.415,.459,.472),(1.52,.479,.669),(1.643,.535,.774),
                 (1.775,.661,.835),(1.969,.827,.901),(2.098,.914,.92)],'b0cad6',.025,s)
        c.scarf([(1.455,.487,.492),(1.551,.508,.657),(1.65,.554,.754),
                 (1.802,.705,.832),(1.944,.837,.883),(2.033,.888,.889)],I,.034,s)
        c.projector(s*.61,1.609,.077,True)
        c.projector(s*.718,1.721,.061,True)
        c.projector(s*.81,1.857,.044,False)
        c.line([(s*.518,1.5),(s*.659,1.581),(s*.754,1.697),(s*.818,1.799),(s*.886,1.976)],
               .013,LIT,.064,'headlight')
        c.line([(s*.418,1.964),(s*.336,2.057),(s*.246,2.155)],.014,INK,.044)
        c.line([(s*.105,2.071),(s*.399,2.227)],.017,INK,.054)
        # Flush two-part cover over the automatic coupler.
        c.line([(0,.826),(s*.244,.826),(s*.319,.928),(s*.308,1.124),(s*.214,1.19),(0,1.19)],.009,'8e9ca2',.023)
        c.scarf([(.612,.364,.491),(.731,.442,.803),(.843,.717,.895)],INK,.015,s)
        # Red fork over the coupling hatch.
        c.line([(s*.102,1.612),(s*.061,1.537),(s*.035,1.466),(s*.018,1.397),(s*.018,1.302)],.02,F,.035)
    c.line([(0,.816),(0,1.195)],.009,'a5b4bc',.027)
    c.label(0,3.035,.74,.146,'18   万顷沙','fff1a2',INK,'light')
    c.label(0,.701,.305,.077,'18A003',SIL,TRIM,font='din')

def front(m,key,root,end):
    c=Cab(m,key,root,end)
    c.skin()
    {'fs2':foshan,'dg2':dongguan,'gz18':guangzhou}[key](c)
    c.detail()
