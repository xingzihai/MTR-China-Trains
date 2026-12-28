"""Two five-section Taiwan LRVs. Tip points towards positive Z.
Original lofts in metres. Glazing follows the front skin and the tapered
driver's side sash is open through the full depth of the lining.
"""
from math import pi,sin,cos,sqrt
from bisect import bisect_right
from coaches import side,stripe
from aperture import cut

WHITE='f5f6f1'
INK='101b23'
PANE='334957'
PEAR='9ecc46'
GREEN='61b649'
PINE='359442'
SEA='17aecd'
DEEP='098bb9'
FOAM='8bddd9'
BLUE='51c3d4'

MODELS={
 'khlrt':dict(city='高雄',line='环状轻轨',model='CAF Urbos 3',number='08',
     kind='tram',mapCode='C',accent='75b936',head=8.08,mid=6.65,nose=2.81,consist='HMMMT',
     lengths=[8.08,6.65,4.7,6.65,8.08],doors=1,doorsList=[1,1,0,1,1],doorwidth=1.3,
     bands=[(1.024,'cecfcd'),(1.515,WHITE),(1.612,PEAR),(2.928,INK),(3.09,PEAR)],
     door=INK,door_trim=PEAR,seatcolor='a8ca49',pole='9fa8ae',noNumber=True,
     start='籬仔內',via=['前鎮之星','夢時代','高雄展覽館','真愛碼頭','駁二大義','哈瑪星','美術館','愛河之心','凱旋公園'],dest='籬仔內',
     sources=['https://mtbu.kcg.gov.tw/FAQs/C004600?PageType=1&id=197ec037-d14b-460e-9c86-f1b677a76d93',
     'https://www.krtc.com.tw/KLRT/station_info?n=C14','https://www.krtc.com.tw/KLRT/station_guide',
     'https://takao.kcg.gov.tw/article/2232'],
     note='高雄一阶珍珠绿电车，按顺行环线展示。五模块合计 34.16 米，四对客门为适应游戏头车乘降重新分配。中央充电弓按站间收弓状态制作。'),
 'dhlrt':dict(city='新北',line='淡海轻轨',model='行武者號 · TRSC',number='01',
     kind='tram',mapCode='V',accent='15afca',head=8.2,mid=6.65,nose=2.93,consist='HMPMT',
     lengths=[8.2,6.65,4.75,6.65,8.2],doors=1,doorsList=[1,1,0,1,1],doorwidth=1.3,
     bands=[(1.002,DEEP),(1.301,SEA),(1.411,BLUE),(1.516,FOAM),(1.61,WHITE),
            (2.935,INK),(2.974,WHITE),(3.09,SEA)],
     door=INK,door_trim=BLUE,seatcolor='4bb6ce',pole='adb9c0',noNumber=True,
     start='淡水漁人碼頭',via=['沙崙','台北海洋大學','濱海沙崙','濱海義山','淡水行政中心','新市一路','淡金北新','淡江大學','淡金鄧公','竿蓁林'],dest='紅樹林',
     sources=['https://www.ntmetro.com.tw/basic/?mode=detail&node=19',
              'https://www.dorts.ntpc.gov.tw/documentary/articleInfo/l19ZonrQdveD?page=415',
              'https://www.ntmetro.com.tw/basic/?node=10136',
              'https://www.ntmetro.com.tw/archive/file/%E6%B7%A1%E6%B5%B7%E8%BC%95%E8%BB%8C%E8%B7%AF%E7%B7%9A%E5%9C%96.pdf'],
     note='淡水河水蓝色与白浪渐层车身。选取淡水渔人码头至红树林方向，五模块合计 34.45 米。中央模块升弓，客门位置与地板高度按游戏空间适配。')
}

# The CAF has a forward-tilted lower nose meeting a nearly upright,
# egg-shaped glass mask. The TRSC visor recedes further above its sill.
# Heights, rake offset, corner depth, half-width.
CAF=[
 (.495,.414,.411,1.248),(.572,.298,.465,1.322),(.69,.235,.486,1.357),
 (.883,.137,.53,1.393),(.968,.121,.538,1.412),(1.107,.119,.564,1.42),
 (1.39,.137,.57,1.42),(1.619,.169,.585,1.42),(1.965,.239,.6,1.42),
 (2.417,.34,.63,1.42),(2.828,.469,.641,1.42),(3.09,.56,.655,1.42),
 (3.175,.604,.658,1.417),(3.322,.702,.643,1.38),(3.454,.846,.587,1.281),
 (3.54,.978,.492,1.116),(3.582,1.132,.373,.87),(3.608,1.263,.236,.51),
 (3.616,1.399,.148,0)]
TRSC=[
 (.495,.391,.449,1.226),(.566,.269,.529,1.314),(.683,.166,.596,1.378),
 (.794,.124,.645,1.399),(.947,.106,.668,1.415),(1.079,.12,.68,1.42),
 (1.312,.174,.691,1.42),(1.537,.251,.723,1.42),(1.873,.38,.738,1.42),
 (2.277,.543,.762,1.42),(2.811,.776,.779,1.42),(3.09,.909,.787,1.42),
 (3.175,.955,.786,1.417),(3.322,1.054,.763,1.38),(3.454,1.179,.675,1.281),
 (3.54,1.298,.541,1.116),(3.582,1.418,.419,.87),(3.608,1.502,.303,.51),
 (3.616,1.619,.153,0)]

def desk(key):
    return (1.443 if key=='khlrt' else 1.392,0.)

def stations(points):
    # Shape-preserving interpolation in longitudinal section.
    def tangent(i,c):
        def slope(j):
            a,b=points[j:j+2]
            return (b[c]-a[c])/(b[0]-a[0])
        if i==0:return slope(0)
        if i==len(points)-1:return slope(i-1)
        a,b=slope(i-1),slope(i)
        return 2*a*b/(a+b) if a*b>0 else 0.
    for i,(a,b) in enumerate(zip(points,points[1:])):
        yield a
        step=b[0]-a[0]
        if step>.045:
            yield ((a[0]+b[0])*.5,)+tuple((a[c]+b[c])*.5+step*(tangent(i,c)-tangent(i+1,c))*.125 for c in (1,2,3))
    yield points[-1]

class GlassHouse:
    def __init__(self,m,key,base,tip):
        self.m,self.base,self.tip=m,base,tip
        self.caf=key=='khlrt'
        self.rows=list(stations(CAF if self.caf else TRSC))
        self.u=MODELS[key]
        self.accent=PEAR if self.caf else SEA
        self.arc=[]
        for i in range(25):
            t=i*pi/48.
            drop=1.-cos(t)
            self.arc.append((sin(t),drop*(.39+.61*drop) if self.caf else drop))
    def section(self,h):
        i=min(len(self.rows)-2,max(0,bisect_right(self.rows,(h,99.))-1))
        a,b=self.rows[i:i+2]
        p=(h-a[0])/(b[0]-a[0])
        return tuple(x+(y-x)*p for x,y in zip(a[1:],b[1:]))
    def at(self,x,h,d=0.):
        a,r,w=self.section(h)
        f=abs(x)/max(w,1e-5)
        i=max(0,min(len(self.arc)-2,bisect_right(self.arc,(f,20))-1))
        (u,p),(v,q)=self.arc[i:i+2]
        return (x,h,self.tip-a-r*(p+(f-u)*(q-p)/(v-u))+d)
    def band(self,x1,x2,h1,h2,c,d,g='body',steps=15):
        # Two differently sized half-spans of a masked surface.
        for sign in (-1,1):
            old=None
            for j in range(steps+1):
                t=sin(j*pi/(2*steps))*sign
                pair=(self.at(x1*t,h1,d),self.at(x2*t,h2,d))
                if old:self.m.face([old[0],pair[0],pair[1],old[1]],c,g,(0,0,1))
                old=pair
    def mask(self,outline,color,offset):
        for (h,x),(H,X) in zip(outline,outline[1:]):
            self.band(x,X,h,H,color,offset)
    def ribbon(self,sign,samples,color,lift,g='body'):
        old=None
        for x,y,X,Y in samples:
            row=(self.at(sign*x,y,lift),self.at(sign*X,Y,lift))
            if old:self.m.face([old[0],row[0],row[1],old[1]],color,g,(0,0,1))
            old=row
    def plate(self,x,y,w,h,txt,fg,bg,d=.04,g='body',font='bold'):
        pts=[self.at(x+i*w/2,y+j*h/2,d) for i,j in ((-1,1),(-1,-1),(1,-1),(1,1))]
        self.m.label(pts,txt,fg,bg,g,font)
    def shell(self):
        # Align actual apertures and gasket breaklines, so there are
        # neither opaque faces nor coplanar polygons behind either pane.
        levels=sorted({p[0] for p in self.rows}|{1.515,1.61,1.668,1.688,1.725,1.755,2.526,2.566,2.783,2.817,2.838,2.928})
        for sign in (-1,1):
            for h,H in zip(levels,levels[1:]):
                y=.5*(h+H)
                paint=(('303843' if y<.63 else WHITE if y<3.16 else PEAR)
                     if self.caf else ('394952' if y<.62 else DEEP if y<.92 else SEA))
                a,r,w=self.section(h)
                A,R,W=self.section(H)
                for (i,t),(j,T) in zip(self.arc,self.arc[1:]):
                    plane=[(sign*i*w,h,self.tip-a-r*t),(sign*j*w,h,self.tip-a-r*T),
                           (sign*j*W,H,self.tip-A-R*T)]
                    if W>.0001:plane.append((sign*i*W,H,self.tip-A-R*t))
                    self.m.face(plane,paint,normal=(sign*.24,.26,1.))
                def corners(v):
                    off,rad,wd=self.section(v)
                    edge=self.tip-off-rad
                    if y<=1.668 or y>=2.838:return (self.base,edge)
                    u=max(0,.087-min(v-1.668,2.838-v))
                    adjust=.087-sqrt(max(0,.087**2-u*u))
                    return (self.base,self.base+.108+adjust,self.base+.494-adjust*.5,
                            self.base+.557+adjust*.5,edge-.116-adjust,edge)
                u,v=corners(h),corners(H)
                for j in range(len(u)-1):
                    pane=(j==3 or j==1 and not 2.526<y<2.566)
                    skin=(INK if 1.61<y<2.928 else self.accent if y>2.928 or 1.515<y<1.61 else paint)
                    for inner in [False,True]:
                        x=sign*(w-.011*inner)
                        X=sign*(W-.011*inner)
                        if pane:color='769bac2f' if inner else '1f3d5163'
                        else:color='414d58' if inner else skin
                        self.m.face([(x,h,u[j]),(x,h,u[j+1]),(X,H,v[j+1]),(X,H,v[j])],
                                color,'glass' if pane else 'interior' if inner else 'body',
                                (sign*(-1 if inner else 1),0,0))
            y,a,r,w=self.rows[0]
            self.m.face([(sign*w*i,y,self.tip-a-r*t) for i,t in self.arc]+[(sign*w,y,self.base),(0,y,self.base)],'343c45',normal=(0,-1,0))
    def lamp(self,s,x,y,r,f=1.,rear=False,fog=False):
        def circle(k,d):
            return [self.at(s*(x+r*k*cos(pi*j/10)),y+r*f*k*sin(pi*j/10),d) for j in range(20)]
        wire=circle(1.27,.035)
        for k,d,col in [(1.09,.053,'273644'),(.99,.063,'c8d6de'),(.88,.053,'5a676f'),(.72,.07,'c3d7dd')]:
            inner=circle(k,d)
            for j in range(20):self.m.face([wire[j-1],inner[j-1],inner[j],wire[j]],col,normal=(0,0,1))
            wire=inner
        self.m.face(circle(.76,.055),'862639' if rear else '8b999a',normal=(0,0,1))
        for j in range(20):
            self.m.face([wire[j-1],wire[j],self.at(s*x,y,.083)],'ff385a' if rear else 'ffefc7' if fog else 'f6ffff','taillight' if rear else 'headlight',(0,0,1))
    def screen(self):
        if self.caf:
            band=[(1.231,.241),(1.269,.556),(1.355,.849),(1.488,1.103),(1.682,1.255),(1.917,1.31),(2.413,1.303),(2.826,1.262),(3.085,1.213),(3.25,1.148),(3.382,1.044),(3.446,.87),(3.493,.649)]
            frame=[(1.565,.432),(1.588,.758),(1.664,.989),(1.769,1.128),(2.31,1.141),(2.733,1.095),(2.92,1.032),(2.993,.939),(3.01,.8)]
        else:
            band=[(1.062,.375),(1.086,.655),(1.153,.812),(1.297,1.063),(1.54,1.219),(1.905,1.272),(2.329,1.261),(2.675,1.228),(2.946,1.163),(3.185,1.071),(3.31,.976),(3.391,.794),(3.429,.477)]
            frame=[(1.534,.3),(1.566,.696),(1.668,1.031),(1.781,1.114),(2.219,1.102),(2.587,1.043),(2.845,.986),(2.961,.904),(2.985,.747)]
        edge=[(x-.023,y+.036*(2.25-y)) for y,x in frame]
        opening=edge+[(-x,y) for x,y in reversed(edge)]
        with cut(self.m,self.base,opening,glaze=[PANE]):
            self.shell()
            self.mask(band,INK,.013)
            self.mask([(y+.026*(y-2.26),x+.036) for y,x in frame],'060e16',.023)
            self.mask(frame,PANE,.03)
        for p,q in zip(opening,opening[1:]+opening[:1]):
            n=max(1,int(abs(p[0]-q[0])/.138)+1)
            def lip(k):
                x,y=(a+(b-a)*k/n for a,b in zip(p,q))
                return self.at(x,y,.031),self.at(x*1.024,2.27+(y-2.27)*1.044,-.029)
            for i in range(n):
                a,b=lip(i);c,d=lip(i+1)
                self.m.face([a,b,d,c],'3c464e','interior',(0,0,-1))
        at=self.at
        # Curved directional lighting, formed in the same coordinates as the glass.
        for sign in (-1,1):
            if self.caf:
                contour=[(x,y,x+.068,y-.033) for y,x in band[2:-1]]
                self.ribbon(sign,contour,PEAR,.028)
                self.ribbon(sign,[(x+.065,y-.031,x+.086,y-.039) for x,y,_,_ in contour],GREEN,.032)
                self.ribbon(sign,[(.0,1.161,.0,1.202),(.49,1.197,.49,1.232),(.775,1.261,.775,1.304),(.956,1.338,.956,1.392)],PEAR,.031)
                self.ribbon(sign,[(.731,1.03,.731,1.241),(.827,.966,.827,1.297),(.994,.985,.994,1.334),(1.119,1.038,1.119,1.39),(1.273,1.258,1.273,1.473),(1.311,1.378,1.311,1.479)],INK,.032)
                self.lamp(sign,.881,1.119,.114,.89)
                self.lamp(sign,1.088,1.211,.081,1.,True)
                self.ribbon(sign,[(.813,1.013,.813,1.039),(.934,1.021,.934,1.046),(1.083,1.099,1.083,1.121),(1.237,1.231,1.237,1.267)],'fffce6',.064,'headlight')
            else:
                self.ribbon(sign,[(.347,.951,.384,1.007),(.742,1.056,.764,1.103),(.991,1.235,1.008,1.272),(1.22,1.485,1.24,1.569),(1.336,1.623,1.355,1.72)],WHITE,.033)
                self.ribbon(sign,[(.828,.923,.828,1.057),(.957,.936,.957,1.161),(1.105,1.016,1.105,1.324),(1.251,1.147,1.251,1.47),(1.303,1.309,1.303,1.498)],INK,.038)
                self.lamp(sign,.974,1.054,.092,.874)
                self.lamp(sign,1.157,1.216,.088,.96,True)
                self.lamp(sign,.762,.768,.052,.91,False,True)
                self.ribbon(sign,[(.809,.847,.808,.9),(1.022,.884,1.025,.938),(1.154,.953,1.157,1.009),(1.252,1.047,1.253,1.111),(1.337,1.199,1.335,1.242)],'d6feff',.052,'headlight')
                self.ribbon(sign,[(.266,.745,.266,.821),(.603,.781,.602,.845),(.887,.834,.854,.881)],'88de85',.027)
                self.ribbon(sign,[(.915,2.987,.98,2.991),(1.045,2.778,1.107,2.796),(1.12,2.503,1.156,2.519)],FOAM,.043)
            self.m.rod((sign*1.407,2.922,self.base+.944),(sign*1.473,2.92,self.base+1.195),.021,INK)
            self.m.box(sign*1.432,2.714,self.base+1.127,sign*1.488,2.934,self.base+1.252,INK)
            self.m.box(sign*1.434,2.745,self.base+1.121,sign*1.483,2.915,self.base+1.128,'8faeb8')
            # Axle, bearings and fabric shade inside the brow.
            z=at(.714,3.053,-.058)[2]
            self.m.box(.731*sign,3.008,z-.045,.791*sign,3.123,z+.034,'3b494e','interior')
            self.m.label(side(sign,self.base+.36,1.294,.352,.143,1.43),self.u['number'],PINE if self.caf else WHITE,WHITE if self.caf else SEA,font='din')
        self.m.rod((-.74,3.057,z),(.74,3.057,z),.037,'6d7a83','interior',n=10)
        self.m.box(-.719,3.004,z-.039,.719,3.037,z-.016,'293544','interior')
        self.plate(0,3.156,1.057,.201,'順 行' if self.caf else 'V01 紅樹林','ffb948','08141b',.103 if not self.caf else .068,'light')
        self.plate(0,1.388,.321,.089,'CAF' if self.caf else self.u['number'],'e9f4ff',INK,.049,font='din')
        self.plate(0,.974 if self.caf else .903,.436,.108,self.u['number'] if self.caf else '新北捷運',PINE if self.caf else WHITE,WHITE if self.caf else DEEP,.036)
        self.mask([(.581,.192),(.61,.251),(.744,.251),(.784,.191)],INK,.026)
        self.mask([(.621,.151),(.713,.151)],'495961',.034)
        self.m.rod(at(-.093,.667,.059),at(.093,.667,.059),.024,'879aa1')
        # Single double-link pantograph wiper with an articulated blade.
        hand=-1 if self.caf else 1
        for j in range(2):
            a=hand*(.116+.061*j)
            self.m.rod(at(a,1.461,.048),at(a,1.461,.091),.022,'73818a')
            self.m.rod(at(a,1.461,.082),at(hand*(.515+.055*j),2.224,.099),.012,'0d131c')
        self.m.rod(at(hand*.49,2.224,.099),at(hand*.591,2.224,.099),.021,'2c3641')
        for j in range(6):
            y=1.715+j*.167
            self.m.rod(at(hand*.543,y,.061),at(hand*.543,y+.167,.061),.014,INK,n=6)
        for y in [1.971,2.482]:
            self.m.rod(at(hand*.543,2.224,.099),at(hand*.543,y,.06),.011,'1b2935')

def front(m,key,b,tip):
    GlassHouse(m,key,b,tip).screen()

def decorate(m,key,s,lo,hi,cab):
    length=hi-lo
    if length<.19:return
    mid=(lo+hi)/2
    kh=key=='khlrt'
    if kh:
        # Pearl green window surrounds with asymmetric return at the sill.
        for a,k in ((lo+.006,1),(hi-.006,-1)):
            def ring(t):
                z=a+k*min(length*.218,.29)*(1.-sin(pi*t*.5))
                y=1.588+.301*(1.-cos(pi*t*.5))
                return ((s*1.425,y,z),(s*1.425,y+.063,z+.072*k))
            for j in range(8):
                a1,a2=ring(j/8);b1,b2=ring((j+1)/8)
                m.face([a1,b1,b2,a2],PEAR,normal=(s,0,0))
        stripe(m,s,lo,hi,1.503,1.532,GREEN,1.426)
        if length>1.4:
            m.label(side(s,mid,1.265,min(length-.17,.976),.171,1.43),'高雄輕軌',PINE,WHITE)
    else:
        # Pale glints, a green reflection and blue water at different amplitudes.
        def wave(t):
            u=(.5-.5*cos(2*pi*t))
            v=(.5-.5*cos(4*pi*t))
            return [(s*1.426,y,lo+t*length) for y in [.996,1.156-.132*u,
              1.335-.201*u+.038*v,1.376-.18*u+.033*v,1.427-.137*u,
              1.485-.092*u,1.534-.058*u,1.61]]
        row=wave(0)
        for j in range(24):
            nxt=wave((j+1)/24)
            for a,c in enumerate([DEEP,SEA,'72ce96',BLUE,'6dd4db','a0e4e4',WHITE]):
                m.face([row[a],row[a+1],nxt[a+1],nxt[a]],c,normal=(s,0,0))
            row=nxt
        if length>1.68:
            m.label(side(s,mid,1.098,1.088,.121,1.433),'淡海輕軌',WHITE,SEA)
    if length>1.66:
        m.label(side(s,mid,3.001,1.206,.097,1.432),'KAOHSIUNG LRT' if kh else 'DANHAI LRT',INK if kh else WHITE,PEAR if kh else SEA,font='din')

def upper(m,key,u,a,b,zs,dw):
    # Retain common roof profile/light rail equipment. A folded storage
    # collector for the catenary-free section sits over the centre module.
    from metro import equipment
    equipment(m,key,u,None,a,b,zs,dw)
    if key!='khlrt' or u['nd']!=0:return
    for sign in (-1,1):
        x=sign*.345
        m.rod((x,3.852,-1.319),(x,4.004,.871),.026,'3c444a')
        m.rod((x,4.004,.871),(x,4.086,-.642),.022,'525f64')
        m.rod((x,3.74,-1.319),(x,3.852,-1.319),.077,'8a6552')
        m.rod((x,4.092,-.667),(x,4.135,-.667),.047,'374855')
        m.box(-.747,4.131,-.67+sign*.117,.747,4.166,-.636+sign*.117,'635850')
        m.box(-.689,4.166,-.67+sign*.117,.689,4.179,-.636+sign*.117,'343638')
        m.rod((x,4.133,-.791),(x,4.133,-.531),.017,'424b50')
