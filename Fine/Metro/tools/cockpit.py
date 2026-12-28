"""Workstations for the Metro fleet. Driver looks towards +Z.

MTR switches the cabopen / cabclosed lamps. The panels are equipment
legends, scale marks and diagrams only. The authoritative speed readout
is MTR's driving HUD. Built for visibility with the game's eye height.

Instrument arrangements adapted to the available clearance, not to scale.
Control function and human factors references.
https://mooc1.chaoxing.com/mooc-ans/nodedetailcontroller/visitnodedetail?courseId=234829251&knowledgeId=744128906
https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3QsMTEyMzM3#page=20
https://xnjdxb.swjtu.edu.cn/cn/article/doi/10.3969/j.issn.0258-2724.20200133
"""
from functools import lru_cache
from math import sin,cos,radians,pi
from PIL import Image,ImageDraw,ImageFont

COVER='222d39'
GASKET='10191f'
STEEL='a7acb0@metal'
VINYL='282828@leather'
RUBBER='181e22@rubber'
RIM='8e9da2'
WHITE='e9f3f4'
ORANGE='f49628'
I='interior'
TYPE='/usr/share/fonts/opentype/noto/NotoSansCJK-'

# Layout classes for game use. The dial range is not the speed limit.
REGIONAL={'gz18','cd18','hz19','bj19','wzs1','jh1','dg2','sz11','gz3'}
VINTAGE={'bj1','bj2','hkm','sh1','gz1','sz1','tj1'}
PNEUMATIC={'sy1','cd1','wh2','cq1','xa2','hz1','nb1','km1','su1','cs2','gz5','sh11','heb1','dl2'}
PANORAMA={'ty2','sh14'}
HK={'hkq','hkm'}

def scale(key,u):
    return 200 if key in REGIONAL or u.get('train')=='D' else 100

def layout(key,u,center,x):
    return dict(k=.595 if abs(x)>.22 else 1.,vmax=scale(key,u),base=1.749,x=x)

@lru_cache(None)
def _font(n):
    return ImageFont.truetype(TYPE+'Bold.ttc',n,index=2)

@lru_cache(None)
def _art(name,hk=False):
    """Shared high-resolution gauge faces, display glass and key legends."""
    w,h={'door':(252,174),'pressure':(201,201),'plate':(426,59),'traction':(72,168),
         'switches':(364,78),'system':(311,194),'emergency':(142,34),
         'manual':(204,53),'ato':(311,194),'express':(311,194),'call':(187,58),'keys':(242,123)}.get(name,(288,186))
    dark='#0b1e2a'
    ink='#d6f0ff'
    cyan='#78dbe5'
    amber='#ffbe4c'
    pale='#8ba9bd'
    im=Image.new('RGB',(w,h),dark)
    d=ImageDraw.Draw(im)
    def text(x,y,s,n,col=ink):
        if hk:
            s=s.translate(str.maketrans("级车门紧急动牵引确认照明鸣笛系统辅助空调开关图车辆通信刹稳减图速","級車門緊急動牽引確認照明鳴笛系統輔助空調開關圖車輛通信剎穩減圖速"))
        d.text((x,y),s,fill=col,font=_font(n),anchor='mm')
    def box(x,y,X,Y,c,outline=None,width=1,r=0):
        d.rounded_rectangle((x,y,X,Y),r,fill=c,outline=outline,width=width)
    def line(pts,c=ink,r=1):
        d.line(pts,c,width=r)
    if name=='plate':
        box(0,0,w-1,h-1,'#293342','#8996a1',2,3)
        for x,tx,div in [(8,'加一级',128),(134,'减一级',254),(260,'停稳开关门',420)]:
            if x>8:line([(x-3,10),(x-3,h-10)],'#546472',2)
            box(x+2,9,x+42,h-10,'#b9d1da','#e6f4f5',2,7)
            text(x+22,27,{8:'↑',134:'↓',260:'←'}[x],28,'#152b3e')
            text((div+x+47)//2,28,tx,20)
    elif name=='door':
        box(0,0,w-1,h-1,'#142633')
        text(w/2,17,'車門  /  DOORS' if hk else '客室车门   DOOR',19)
        line([(12,35),(239,35)],'#376177',2)
        for x,title in [(66,'已关'),(186,'已开')]:
            box(x-52,43,x+52,164,'#0c1921','#4a6678',2,8)
            box(x-38,53,x+38,85,'#344454','#0a141e',2,4)
            gap=2 if x<120 else 10
            for sign in (-1,1):
                X=x+sign*(12+gap)
                box(X-10,97,X+10,128,None,ink,2,2)
                box(X-6,101,X+6,113,cyan)
            text(x,143,title,18)
    elif name=='traction':
        box(0,0,w-1,h-1,'#16242b')
        for y,v,c in [(18,'牵引','#93dfc2'),(80,'惰行',ink),(148,'制动','#ffa653')]:
            text(37,y,v,20,c)
        for y in range(36,66,7):
            for Y,c in [(y,'#8ecdcc'),(h-y-2,amber)]:line([(12,Y),(51,Y)],c,2)
    elif name=='switches':
        box(0,0,w-1,h-1,'#243442','#7d92a0',2,4)
        for j,txt in enumerate(['照明','雨刷','鸣笛','确认']):
            x=46+j*90
            if j:line([(x-45,6),(x-45,70)],'#516874')
            text(x,59,txt,20)
    elif name=='emergency':
        box(0,0,w-1,h-1,'#7b2829','#b98979',2)
        text(w/2,14,'紧急制动',21,'#fff1d2')
    elif name=='manual':
        box(0,0,w-1,h-1,'#3d4f5a','#70808a',2,4)
        text(w/2,24,'应急驾驶',23)
    elif name=='system':
        box(0,0,w-1,h-1,'#0a2634')
        box(0,0,w-1,33,'#16506c')
        text(53,15,'车辆系统',19)
        text(248,15,'TCMS',16,cyan)
        # Schematic: controller, bus and inverter branches. No live values.
        for j,(label,col) in enumerate([('牵引',cyan),('制动',amber),('辅助',pale)]):
            x=56+j*99
            line([(x,88),(x,126)],col,2)
            box(x-37,120,x+37,152,'#102638',col,2,4)
            text(x,134,label,17,col)
        line([(57,107),(255,107)],pale,2)
        for i in range(3):
            x=15+96*i
            box(x,54,x+87,88,None,ink,2,7)
            if i<2:line([(x+87,77),(x+96,77)],pale,2)
            for t in range(4):
                box(x+9+19*t,61,x+20+19*t,72,cyan)
            for t in (13,65):box(x+t,89,x+t+9,93,pale)
        for i,title in enumerate(['图示','车门','空调','通信']):
            x=i*77
            box(x,161,x+74,193,'#187590' if not i else '#1e4054')
            text(x+37,175,title,16)
    elif name=='keys':
        for row in range(3):
            for side in range(2):
                left=121*side
                color=['#ad6220','#327795','#394c60'][row]
                box(left,41*row,left+120,41*row+40,color)
                text(left+60,41*row+19,('左' if side==0 else '右')+['开门','关门','确认'][row],23,'#fff3d4')
    elif name=='call':
        box(0,0,w-1,h-1,'#2d3944','#778087',2)
        text(93,26,'PA    /    PTT',25)
    elif name=='express':
        # Route schematic for the longer-distance express variants.
        box(0,0,w-1,36,'#18475f')
        text(65,17,'行车信息',20)
        text(243,17,'DMI',18,cyan)
        for j,color in enumerate(['#276480','#173f54','#173f54','#71482a']):
            x=19+68*j
            box(x,60,x+62,96,color,'#54849a',2,4)
            text(x+31,76,['区间','通过','运行','停车'][j],17)
            line([(x+21,103),(x+42,103)],amber if j==3 else pale,3)
        for i in range(4):
            x=24+i*84
            if i<3:line([(x,133),(x+84,133)],cyan,5)
            d.ellipse((x-6,127,x+6,139),fill=ink)
        text(74,169,'始发站',17,pale)
        text(227,169,'终点站',17,pale)
    elif name=='ato':
        box(0,0,w-1,36,'#136572')
        text(63,17,'全自动运行',18)
        text(244,17,'ATO',18,ink)
        for s in (-1,1):
            line([(155+s*28,63),(155+s*113,146)],ink,4)
            line([(155+s*18,63),(155+s*88,146)],cyan,2)
        for y,r in [(69,20),(88,29),(106,44),(129,67)]:
            line([(155-r,y),(155+r,y)],pale,3)
        text(155,168,'应急操纵面板',19,amber)
    else:
        analog=name=='pressure'
        face='#14272d' if analog else '#0e2234'
        box(0,0,w-1,h-1,face)
        if not analog:
            for j in range(2,12):line([(22,j*13),(264,j*13)],'#11293c')
        x,y,r=(100,100,93) if analog else (144,108,101)
        def p(deg,d):return x+cos(radians(deg))*d,y+sin(radians(deg))*d
        if analog:
            d.ellipse((x-r,y-r,x+r,y+r),fill='#192729',outline='#bac6bf',width=2)
        for j in range(65 if analog else 51):
            deg=144+j*(3.9375 if analog else 5.04)
            c=(ink if j<52 else '#f46a53') if analog else (ink if j<42 else amber)
            if j%(8 if analog else 5)==0:
                v=j//(8 if analog else 5)
                text(*p(deg,r-31),str(v*2 if analog else v*(20 if name=='speed200' else 10)),14 if analog else 13,c)
            line([p(deg,r-5),p(deg,r-(18 if j%(8 if analog else 5)==0 else 11))],c,3 if j%5==0 else 2)
            if j<50 and not analog:line([p(deg,r-1),p(deg+5.06,r-1)],amber if j>=40 else cyan,3)
        if analog:
            text(100,75,'制动',16,ink)
            text(100,134,'bar',14,ink)
            line([p(144,77),p(324,18)],'#f7f7ed',4)
            line([p(252,78),p(72,18)],'#f26851',4)
            d.ellipse((94,94,106,106),fill='#922b19')
        else:
            text(144,92,'速度',18,'#ebf7fc')
            text(144,115,'km/h',13,cyan)
            text(144,160,'ATP',15,amber)
            for s in [-1,1]:
                for j in range(12):
                    xx=25 if s<0 else w-39
                    box(xx,26+j*10,xx+13,32+j*10,'#315064')
                text(32 if s<0 else w-32,161,'牵引' if s<0 else '制动',13,pale)
    return im

class Desk:
    def __init__(self,m,key,u,z,x):
        self.m=m
        self.key=key
        self.z=z
        design=layout(key,u,z,x)
        self.auto=key in PANORAMA or bool(u.get('auto'))
        self.express=design['vmax']>100
        self.vintage=key in VINTAGE
        self.mon=key in PNEUMATIC or self.vintage
        self.hk=key in HK
        self.k=design['k']
        self.narrow=self.k<1.
        self.mid=x
        self.base=design['base']
        self.half=.756
        self.accent=u.get('accent','487594')
        self.code=u.get('number','')
        self.panel=('394545@rubber' if self.vintage else '424f5b@rubber')
        self.trim=('94815f' if self.vintage else '79929d' if self.express else RIM)
        self.grip='d4713b' if self.vintage else '339fa7' if self.auto else ORANGE
    def P(self,u,h,d):return self.mid-self.k*u,h,self.z+d
    def box(self,u,y,d,w,h,l,c,g=I):
        self.m.box(*self.P(u-w/2,y-h/2,d-l/2),*self.P(u+w/2,y+h/2,d+l/2),c,g)
    def rod(self,a,b,r,c,g=I,n=8):
        self.m.rod(self.P(*a),self.P(*b),r,c,g,n=n)
    def dial(self,u,d,r,H,c,g=I,n=9,y=None):
        h=self.base if y is None else y
        self.rod((u,h,d),(u,h+H,d),r*(.78 if self.narrow else 1.),c,g,n)
    def plate(self,name,coords,g=I,normal=(0,1,0)):
        key='metro-cab/'+name+('/hk' if self.hk else '')
        atlas=self.m.atlas
        if key not in atlas.tiles:atlas.tile(key,_art(name,self.hk))
        self.m.face(coords,None,g,normal,uv=atlas.tiles[key])
    def label(self,name,u,y,d,w,l,g=I):
        self.plate(name,[self.P(u+i*w*.5,y,d+j*l*.5) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],g)
    def plinth(self):
        base,a=self.base,self.half
        b=self.box
        b(0,1.051,.133,1.232,.102,.191,'313e47')
        b(0,(1.099+base-.056)*.5,.184,1.211,base-1.155,.138,'6d7c87')
        for s in (-1,1):
            b(s*(a-.155),(1+base-.061)*.5,.012,.206,base-1.061,.399,'475661')
            b(s*(a-.155),1.071,-.194,.183,.123,.014,'202a32')
            for i in range(4):b(s*(a-.155),1.241+.031*i,-.192,.141,.014,.012,'1b2c34')
            if not self.auto:
                b(.17*s,1.114,-.031,.085,.067,.17,'26303c')
                b(.17*s,1.153,-.064,.134,.026,.155,RUBBER)
                for i in range(3):b(.17*s,1.167,-.099+.034*i,.126,.005,.012,'5b6571')
        # Raised padding with a softened edge, formed from successively inset rings.
        path=[(-a+.052,-.279),(a-.052,-.279),(a-.018,-.272),(a,-.244),(a,.111),
              (a-.021,.211),(a-.103,.254),(-a+.103,.254),(-a+.021,.211),(-a,.111),(-a,-.244),(-a+.018,-.272)]
        rings=[]
        for y,k,c in [(base-.108,.943,COVER),(base-.099,.977,self.trim),
                      (base-.061,1,self.accent),(base-.046,1,COVER),(base-.014,1,COVER),
                      (base,.985,'424f5b')]:
            ring=[self.P(x*k,y,d*k) for x,d in path]
            if rings:
                for j in range(len(ring)):
                    self.m.face([rings[-1][j-1],ring[j-1],ring[j],rings[-1][j]],c,I,(ring[j][0]-self.mid,0,ring[j][2]-self.z))
            else:self.m.face(ring,COVER,I,(0,-1,0))
            rings.append(ring)
        self.m.face(rings[-1],self.panel,I,(0,1,0))
        self.rod((-a+.051,base-.019,-.271),(a-.051,base-.019,-.271),.018,VINYL,n=12)
        # Lateral grille and rack covers.
        for s in (-1,1):
            for i in range(5):
                b(s*(a-.068)+.016*i-.032,base+.002,.059,.008,.006,.123,GASKET)
        self.label('plate',0,base+.002,-.205,.412,.061)
    def monitor(self,name,u,w,h,center=None,rot=0):
        # A sloping, canted hood. Local u is driver-right, H is up the panel.
        y=self.base+.146 if center is None else center
        A=radians(53)
        ca,sa=cos(A),sin(A)
        cr,sr=cos(rot),sin(rot)
        def pt(U,V,D):
            z=.119+ca*V-sa*D
            return self.P(u+cr*U+sr*(z-.119),y+sa*V+ca*D,.119-sr*U+cr*(z-.119))
        N=(sr*sa/self.k,ca,-cr*sa)
        a=w/2
        b=h/2
        # Groove, satin seam, raised bezel and narrow black gasket.
        prev=None
        for dr,depth,c in [(0,-.048,GASKET),(.003,-.009,'293540'),(.008,0,self.trim),(.012,.005,COVER),(.025,.005,'1a2430'),(.029,.002,GASKET)]:
            ring=[pt((a-dr)*i,(b-dr)*j,depth) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]]
            if prev is None:self.m.face(ring,COVER,I,tuple(-x for x in N))
            else:
                for j in range(4):
                    U,V=(1 if j==3 else -1 if j==1 else 0),(1 if j==0 else -1 if j==2 else 0)
                    nom=tuple(N[k]+(pt(U,V,0)[k]-pt(0,0,0)[k])*1.22 for k in range(3))
                    self.m.face([prev[j-1],ring[j-1],ring[j],prev[j]],c,I,nom)
            prev=ring
        self.box(u,(y+self.base-.014)*.5,.181,w*.52,y-self.base+.014,.061,'212b35')
        if name=='pressure':
            self.m.face(prev,GASKET,I,N)
            # The gauge remains round even on a narrow cab desk.
            # Use the same local frame for the scale and its stepped rim.
            r=min(a*self.k,b)-.018
            def ring(r,D):
                return [pt(r*cos(j*pi/16)/self.k,r*sin(j*pi/16),D) for j in range(32)]
            edge=ring(r,.003)
            for rr,D,c in [(r,.009,'434950'),(r-.004,.014,'9fadb2'),(r-.009,.014,'272f38'),(r-.011,.012,'131921')]:
                newer=ring(rr,D)
                for j in range(len(edge)):
                    delta=tuple(edge[j][i]-pt(0,0,.003)[i] for i in range(3))
                    self.m.face([edge[j-1],edge[j],newer[j],newer[j-1]],c,I,tuple(N[i]+delta[i]*3 for i in range(3)))
                edge=newer
            img=_art(name,self.hk)
            key='metro-cab/'+name+('/hk' if self.hk else '')
            uv=self.m.atlas.tile(key,img)
            tex=[]
            for j in range(32):
                ang=j*pi/16
                tex.append((uv[0][0]+(uv[2][0]-uv[0][0])*(.5+.5*cos(ang)),uv[2][1]+(uv[0][1]-uv[2][1])*(.5+.5*sin(ang))))
            self.m.face(edge,None,I,N,uv=tex)
        else:self.plate(name,prev,'light',N)
        # Engraved corner bolts and one white power LED.
        for s in (-1,1):
            for t in (-1,1):
                self.m.disc(pt(s*(a-.017),t*(b-.016),.006),N,.0039,'b8c7cd',I,6)
        if name=='door':
            for mode,color,px in [('cabopen','ffb02f',186),('cabclosed','64ffb5',66)]:
                X,Y=(px/252-.5)*(w-.058),(.5-69/174)*(h-.058)
                width=(w-.058)*.251
                self.m.face([pt(X+i*width/2,Y+j*.009,.0055) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],color,mode,N)
        if self.express and name!='speed200':
            for j in range(6):
                self.m.face([pt((j-2.5)*.029+i*.011,-b+.014+t*.004,.006) for i,t in [(-1,1),(-1,-1),(1,-1),(1,1)]],'707f89',I,N)
    def controller(self,u):
        b=self.box
        base=self.base
        # Cast aluminium quadrant, lever gate, scale and telescopic dust boot.
        d=-.129
        b(u,base+.012,d,.208,.024,.231,'202830')
        b(u,base+.026,d,.184,.009,.212,'66747c')
        b(u,base+.033,d,.164,.006,.206,GASKET)
        self.label('traction',u-.042,base+.037,d,.074,.198)
        U=u+.034
        for j in range(4):
            b(U,base+.042+j*.013,d,.071-j*.007,.012,.103-j*.014,RUBBER if j%2 else '40474d')
        self.rod((U,base+.076,d),(U,base+.169,d-.035),.016,STEEL,n=10)
        H=base+.17
        self.rod((U,base+.147,d-.032),(U,H+.027,d-.032),.029,'18212b')
        self.rod((U-.114,H,d-.032),(U+.051,H,d-.032),.03,VINYL,n=14)
        b(U-.03,H+.027,d-.036,.134,.016,.024,self.grip)
        for end in (-.114,.054):
            self.rod((U+end-.004,H,d-.032),(U+end+.004,H,d-.032),.028,'8b989e')
        self.rod((U-.124,H,d-.032),(U-.116,H,d-.032),.016,'be3429')
    def mushroom(self,u):
        d=-.092
        for y,h,r,c in [(0,.008,.085,GASKET),(.008,.009,.073,'eac741'),(.017,.037,.033,'7e2523'),
                         (.054,.031,.054,'b92221'),(.085,.009,.049,'ed473e'),(.094,.004,.043,'cd2824')]:
            self.dial(u,d,r,h,c,n=14,y=self.base+y)
        self.label('emergency',u,self.base+.004,-.222,.16,.041)
        # Partial protective collar, leaving palm access to the red cap.
        for sign in (-1,1):
            loop=[]
            for j in range(8):
                theta=radians(-42+12*j)
                loop.append((u+sign*.091*cos(theta),self.base+.037,d+.091*sin(theta)))
            for j in range(1,len(loop)):
                a,z=loop[j-1],loop[j]
                self.rod(a,z,.005,'efd151',n=5)
                low=lambda p:(p[0],self.base+.002,p[2])
                for normal in ((sign,0,0),(-sign,0,0)):
                    self.m.face([self.P(*q) for q in (low(a),a,z,low(z))],'bfa339',I,normal)

    def switchbank(self):
        # Independently modelled switches with contrasting cap and escutcheon.
        base=self.base
        self.label('switches',0,base+.003,-.079,.371,.107)
        for i,c in enumerate(['dfebe5','718790','f4b738','49ad82']):
            u=(i-1.5)*.091
            d=-.059
            self.dial(u,d,.032,.012,GASKET,n=10)
            self.dial(u,d,.028,.007,'9ba2a5',y=base+.012,n=10)
            if i<2:
                self.dial(u,d,.024,.028,'212d32',y=base+.019,n=10)
                self.box(u,base+.047,d,.017,.007,.039,c)
                self.box(u,base+.052,d+.012,.008,.004,.009,WHITE)
            else:
                self.dial(u,d,.023,.022,c,y=base+.019,n=10)
                self.dial(u,d,.019,.002,'fbd893' if i==2 else '86c597',y=base+.041,n=10)
        for s in (-1,1):
            t=.293*s
            self.box(t,base+.003,-.133,.098,.006,.197,GASKET)
            for i,c in enumerate(['c48229','77adc1','586978']):
                d=-.065-.066*i
                self.box(t,base+.014,d,.073,.019,.048,c)
                name='metro-cab/keys'+('/hk' if self.hk else '')
                if name not in self.m.atlas.tiles:self.m.atlas.tile(name,_art('keys',self.hk))
                tl,_,br,_=self.m.atlas.tiles[name]
                tex=[];corners=[]
                for x,y in [(-1,1),(-1,-1),(1,-1),(1,1)]:
                    corners.append(self.P(t+x*.035,base+.0241,d+y*.022))
                    tex.append((tl[0]+(br[0]-tl[0])*(.5+.25*s+.24*x),tl[1]+(br[1]-tl[1])*(i+.5-.47*y)/3))
                self.m.face(corners,None,I,(0,1,0),tex)
                self.box(t,base+.022,d+.025,.054,.005,.002,'a7bec2')
    def build(self):
        self.plinth()
        self.controller(-.505)
        self.mushroom(.49)
        self.switchbank()
        self.monitor('speed200' if self.express else 'speed',0,.361,.254)
        self.monitor('ato' if self.auto else 'pressure' if self.mon else 'express' if self.express else 'system',-.348,.288,.231,rot=-.101)
        self.monitor('door',.348,.272,.231,rot=.101)
        self.sides()
        # Ambient edge light emphasizes the wheel-side separate instrument bank.
        if self.express or self.auto:
            self.box(0,self.base+.005,.010,.739,.009,.012,'13232f')
            self.box(0,self.base+.010,.010,.714,.002,.008,'68d0cb','light')
        if self.hk:
            for side in (-1,1):
                self.box(.361*side,self.base+.003,-.142,.009,.006,.212,'cc574e')
        # Anti-glare lip fitted above each digital speed display.
        for i in (-1,1):
            self.box(.170*i,self.base+.241,.174,.012,.021,.046,'17222b')
        self.box(0,self.base+.250,.177,.354,.009,.052,'273847')
        self.box(0,self.base+.25,.15,.354,.01,.004,self.trim)

    def sides(self):
        """Separate emergency, radio and keyed-selector modules for cab families."""
        b=self.base
        for s in (-1,1):
            u=.603*s
            if self.auto:
                self.box(u,b+.012,.123,.179,.024,.192,self.trim)
                self.label('manual',u,b+.025,.121,.17,.048)
                self.rod((u-.055,b+.031,.183),(u+.055,b+.031,.183),.006,STEEL)
                for off in (-.062,.062):
                    self.box(u+off,b+.03,.065,.025,.012,.028,'303d43')
            elif s<0 and not self.vintage:
                # Flexible radio microphone, blackened mesh head and PTT key.
                self.box(u,b+.011,.112,.162,.022,.178,COVER)
                self.dial(u,.121,.039,.027,STEEL,y=b+.022)
                stem=[(u,b+.047,.121),(u,b+.168,.145),(u+.018,b+.222,.11),(u+.036,b+.234,.052)]
                for p,q in zip(stem,stem[1:]):self.rod(p,q,.008,'323b3e')
                self.rod((u+.03,b+.23,.074),(u+.043,b+.238,.025),.019,'171c1c',n=11)
                self.rod((u+.043,b+.238,.025),(u+.046,b+.24,.017),.014,'3b484e')
                self.label('call',u,b+.024,.051,.122,.037)
            elif s>0 and self.mon:
                self.dial(u,.114,.062,.012,'222a33')
                self.dial(u,.114,.055,.01,STEEL,y=b+.012)
                self.dial(u,.114,.033,.02,'22313f',y=b+.022)
                self.rod((u,b+.036,.114),(u,b+.108,.098),.012,STEEL)
                self.rod((u,b+.091,.106),(u,b+.139,.068),.024,VINYL)
                for j in range(5):
                    a=radians(-70+35*j)
                    self.box(u+.049*sin(a),b+.024,.114+.049*cos(a),.007,.004,.006,WHITE)
            else:
                self.box(u,b+.018,.112,.15,.036,.192,COVER)
                for j,c in enumerate(['e35f41','a5c7cc','5d908b']):
                    self.box(u-.036*s,b+.045,.053+j*.06,.04,.022,.038,c)
                    self.box(u-.036*s,b+.058,.053+j*.06,.027,.005,.009,'2a3742')
                self.dial(u+.029*s,.133,.036,.036,GASKET,n=11,y=b+.036)
                self.dial(u+.029*s,.133,.03,.008,STEEL,n=11,y=b+.072)
                self.box(u+.029*s,b+.082,.133,.012,.011,.034,'323f43')
                for i in range(3):self.box(u+.029*s,b+.038,.042+i*.013,.056,.005,.005,'19262e')
        # Individual cab number is engraved onto a recessed plate.
        label=.667
        self.box(label,b+.003,-.127,.145,.006,.051,'202930')
        self.m.label([self.P(label+a*.066,b+.0065,-.127+d*.018) for a,d in
                      [(-1,1),(-1,-1),(1,-1),(1,1)]],self.code,'e6ecdf','243340',I,'din')
        self.box(-.669,b+.003,-.147,.062,.006,.135,GASKET)
        for i in range(6):
            self.box(-.669,b+.008,-.195+i*.019,.052,.006,.008,'525e64')

def controls(key,u,center,x):
    """World-space handles and door panel centres for the practice viewer."""
    desk=Desk(None,key,u,center,x)
    return {'drive':desk.P(-.502,desk.base+.17,-.161),
            'brake':desk.P(.49,desk.base+.098,-.092),
            'door':desk.P(.348,desk.base+.147,.119)}

def furnish(m,key,u,center,x):
    Desk(m,key,u,center,x).build()
