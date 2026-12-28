"""Cab workstations for the Fine urban stock. Driver looks towards +Z.

MTR switches the cabopen / cabclosed lamps. The panels are equipment
legends, scale marks and diagrams only. The authoritative speed readout
is MTR's driving HUD. Built for visibility with the game's eye height.

Controller and human factors references (no third-party images used):
https://www.cqgyzy.edu.cn/index.php?a=show&c=index&catid=35&id=5991&m=content
https://www.gojilin.gov.cn/2022/09/09/c_9821.htm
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
PANEL='424f5b'
RIM='8e9da2'
WHITE='e9f3f4'
ORANGE='f49628'
GREEN='3ad797'
I='interior'
TYPE='/usr/share/fonts/opentype/noto/NotoSansCJK-'

@lru_cache(None)
def _font(n):
    return ImageFont.truetype(TYPE+'Bold.ttc',n,index=2)

@lru_cache(None)
def _art(name,local=False):
    """Shared high-resolution gauge faces, display glass and key legends."""
    w,h={'door':(252,174),'pressure':(201,201),'plate':(426,59),'traction':(72,168),
         'switches':(364,78),'system':(311,194),'emergency':(142,34),
         'manual':(204,53),'ato':(261,134)}.get(name,(288,186))
    dark='#0b1e2a'
    ink='#d6f0ff'
    cyan='#78dbe5'
    amber='#ffbe4c'
    pale='#8ba9bd'
    im=Image.new('RGB',(w,h),dark)
    d=ImageDraw.Draw(im)
    def text(x,y,s,n,col=ink):
        if local:s=s.translate(str.maketrans('级减稳开关门车牵动鸣确认紧纵盖辆统图调应辅','級減穩開關門車牽動鳴確認緊縱蓋輛統圖調應輔'))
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
        text(w/2,17,'车门  /  DOORS',20)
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
        text(w/2,24,'人工操纵盖板',23)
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
    elif name=='ato':
        text(130,20,'应急操纵  /  ATO',19)
        for off,c in [(0,ink),(8,cyan)]:
            line([(42+off,100),(103+off//2,43)],c,3)
            line([(218-off,100),(157-off//2,43)],c,3)
        for y,r in [(56,15),(69,20),(86,27),(107,39)]:
            line([(130-r,y),(130+r,y)],amber,3)
        line([(13,117),(247,117)],pale,2)
    else:
        analog=name=='pressure'
        face='#14272d' if analog else '#0e2234'
        box(0,0,w-1,h-1,face)
        if not analog:
            for j in range(2,12):line([(22,j*13),(264,j*13)],'#11293c')
        x,y,r=(100,100,93) if analog else (144,108,101)
        def p(deg,d):return x+cos(radians(deg))*d,y+sin(radians(deg))*d
        if analog:
            d.ellipse((x-r,y-r,x+r,y+r),fill='#eff1dd',outline='#bbbfa7',width=2)
        for j in range(51):
            deg=144+j*5.04
            c=('#162327' if analog else ink) if j<42 else ('#c44233' if analog else amber)
            if j%5==0:
                v=j//5
                text(*p(deg,r-31),str(v if analog else v*(50 if name=='smt' else 20 if name=='mag' else 10)),14 if analog else 13,c)
            line([p(deg,r-5),p(deg,r-(18 if j%5==0 else 11))],c,3 if j%5==0 else 2)
            if j<50 and not analog:line([p(deg,r-1),p(deg+5.06,r-1)],amber if j>=40 else cyan,3)
        if analog:
            text(100,75,'制动',16,'#324444')
            text(100,134,'bar',14,'#24393a')
            line([p(144,77),p(324,18)],'#374e50',4)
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
        self.kind=u['kind']
        self.auto=self.kind=='sky' or key in ('wu1','wu2','byd','tpbr','tpyel')
        self.mag=self.kind in ('maglev','fast')
        self.mon=self.kind=='saddle' and not self.auto
        self.narrow=key in ('cq2','cq2n','cq3')
        self.k=.595 if self.narrow else 1.
        self.mid=-.492 if self.narrow else max(-.205,min(.205,x))
        self.base=1.616 if self.auto else 1.749
        self.half=.719 if self.auto else .831
        self.accent={'fast':'55c9db','maglev':'bacad1','saddle':'7c94a8','sky':'b9d6dd'}.get(self.kind,'98aeb6')
    def P(self,u,h,d):return self.mid-self.k*u,h,self.z+d
    def box(self,u,y,d,w,h,l,c,g=I):
        self.m.box(*self.P(u-w/2,y-h/2,d-l/2),*self.P(u+w/2,y+h/2,d+l/2),c,g)
    def rod(self,a,b,r,c,g=I,n=8):
        self.m.rod(self.P(*a),self.P(*b),r,c,g,n=n)
    def dial(self,u,d,r,H,c,g=I,n=9,y=None):
        h=self.base if y is None else y
        self.rod((u,h,d),(u,h+H,d),r*(.78 if self.narrow else 1.),c,g,n)
    def plate(self,name,coords,g=I,normal=(0,1,0)):
        key='workstation-v1/'+name
        atlas=self.m.atlas
        if key not in atlas.tiles:atlas.tile(key,_art(name,self.key in ('tpbr','tpyel','khlrt','dhlrt')))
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
        path=[(-a+.052,-.283),(a-.052,-.283),(a-.018,-.275),(a,-.244),(a,.111),
              (a-.021,.211),(a-.103,.254),(-a+.103,.254),(-a+.021,.211),(-a,.111),(-a,-.244),(-a+.018,-.275)]
        rings=[]
        for y,k,c in [(base-.108,.943,COVER),(base-.099,.977,PANEL),
                      (base-.061,1,self.accent),(base-.046,1,COVER),(base-.014,1,COVER),
                      (base,.985,PANEL)]:
            ring=[self.P(x*k,y,d*k) for x,d in path]
            if rings:
                for j in range(len(ring)):
                    self.m.face([rings[-1][j-1],ring[j-1],ring[j],rings[-1][j]],c,I,(ring[j][0]-self.mid,0,ring[j][2]-self.z))
            else:self.m.face(ring,COVER,I,(0,-1,0))
            rings.append(ring)
        self.m.face(rings[-1],PANEL,I,(0,1,0))
        self.rod((-a+.051,base-.019,-.279),(a-.051,base-.019,-.279),.018,VINYL,n=12)
        # Lateral grille and rack covers.
        for s in (-1,1):
            for i in range(5):
                b(s*(a-.068)+.016*i-.032,base+.002,.059,.008,.006,.123,GASKET)
        self.label('plate',0,base+.002,-.205,.412,.061)
    def monitor(self,name,u,w,h,center=None,rot=0):
        # A sloping, canted hood. Local u is driver-right, H is up the panel.
        y=self.base+.146 if center is None else center
        A=radians(47 if self.auto else 53)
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
        for dr,depth,c in [(0,-.048,GASKET),(.003,-.009,'293540'),(.008,0,'788895'),(.012,.005,COVER),(.025,.005,'1a2430'),(.029,.002,GASKET)]:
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
            # The dial remains round even on the half-width monorail desk.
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
            img=_art(name)
            key='workstation-v1/'+name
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
        if self.mag:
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
        b(U-.03,H+.027,d-.036,.134,.016,.024,ORANGE)
        for end in (-.114,.054):
            self.rod((U+end-.004,H,d-.032),(U+end+.004,H,d-.032),.028,'8b989e')
        self.rod((U-.124,H,d-.032),(U-.116,H,d-.032),.016,'be3429')
    def mushroom(self,u):
        d=-.092
        for y,h,r,c in [(0,.008,.085,GASKET),(.008,.009,.073,'eac741'),(.017,.037,.033,'7e2523'),
                         (.054,.031,.054,'b92221'),(.085,.009,.049,'ed473e'),(.094,.004,.043,'cd2824')]:
            self.dial(u,d,r,h,c,n=14,y=self.base+y)
        self.label('emergency',u,self.base+.004,-.222,.16,.041)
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
                self.box(t,base+.023,d,.034,.004,.006,'d3e4eb')
    def build(self):
        self.plinth()
        self.controller(-.505)
        self.mushroom(.49)
        self.switchbank()
        if self.auto:
            self.monitor('ato',-.162,.36,.208)
            self.monitor('door',.16,.261,.208)
            for s in (-1,1):
                self.box(s*.465,self.base+.012,.133,.186,.024,.158,'637784')
                self.label('manual',s*.465,self.base+.025,.131,.17,.048)
                self.rod((s*.415,self.base+.029,.183),(s*.515,self.base+.029,.183),.006,STEEL)
        else:
            self.monitor('smt' if self.kind=='fast' else 'mag' if self.mag else 'speed',0,.361,.254)
            self.monitor('pressure' if self.mon else 'system',-.348,.288,.231,rot=-.101)
            self.monitor('door',.348,.272,.231,rot=.101)
            if self.mon:
                # Direction selector is separate from the traction/brake handle.
                self.dial(.644,-.118,.045,.023,'1c2930')
                self.rod((.644,self.base+.023,-.118),(.644,self.base+.105,-.094),.011,STEEL)
                self.rod((.644,self.base+.095,-.097),(.644,self.base+.137,-.088),.026,VINYL)
            for s in (-1,1):
                t=.615*s
                self.box(t,self.base+.018,.106,.168,.036,.197,COVER)
                for j,c in enumerate(['e35f41','a5c7cc','5d908b']):
                    self.box(t-.044*s,self.base+.045,.043+j*.06,.041,.022,.038,c)
                    self.box(t-.044*s,self.base+.061,.043+j*.06,.028,.013,.009,'2a3742')
                self.dial(t+.032*s,.133,.037,.042,GASKET,n=12,y=self.base+.036)
                self.dial(t+.032*s,.133,.031,.009,STEEL,n=12,y=self.base+.078)
                self.box(t+.032*s,self.base+.091,.133,.012,.011,.034,'323f43')
                for j in range(3):self.box(t+.032*s,self.base+.038,.04+j*.013,.057,.005,.005,'19262e')

def controls(key,u,center,x):
    """Representative handle, brake knob and door panel centres for a cab preview."""
    if u['kind']=='heritage':
        hk=key.startswith('hkt')
        return {'drive':(.684,2.015,center-(.104 if hk else .148)),'brake':(-.672,2.016,center-(.131 if hk else .113)),'door':(.208,1.903,center+.038)}
    desk=Desk(None,key,u,center,x)
    return {'drive':desk.P(-.502,desk.base+.17,-.161),
            'brake':desk.P(.49,desk.base+.098,-.092),
            'door':desk.P(.16 if desk.auto else .348,desk.base+.147,.119)}

def furnish(m,key,u,center,x):
    """Place a complete desk without introducing surfaces into the driver aisle."""
    if u['kind']=='heritage':antique(m,key,u,center,x)
    else:Desk(m,key,u,center,x).build()

def antique(m,key,u,center,x):
    """British-pattern rotary master plus brake spindle and enamel instruments.
    Heritage adaptation, not an exact controls replica. Controller references:
    https://www.archimprint.com/journal-tram120-eng and HK Tramways car 120.
    Dalian two-hand drive/brake layout: https://dalian.runsky.com/2024-10/04/content_6247596.html
    UV artwork is viewed from the driver's side, looking towards +Z.
    """
    from math import pi,sin,cos
    from PIL import Image,ImageDraw,ImageFont
    from functools import lru_cache
    oak='7b4d2e@wood'
    hide='282828@leather'
    steel='a7acb0@metal'
    gold,bronze,trim='c39651','886030','f5cf88'
    ink='252a28'
    hk=key.startswith('hkt')
    enameled={'hkt':'224339','hkt2':'69212b','dlold':'27465a','ccold':'25443b'}[key]
    if key=='dlold':gold,bronze,trim='b0b1a4','746e5d','dfdeca'
    if key=='ccold':gold,bronze,trim='bf8944','874e2e','f7d387'
    stamp={'hkt':'香港電車','hkt2':'香港電車','ccold':'长春电车','dlold':'大连电车'}[key]+'    '+u['number']
    ivory='f7e5b0'
    def box(a,b,c,d,e,f,col):
        m.box(a,b,c+center,d,e,f+center,col,'interior')
    def rod(a,b,r,c,n=9,g='interior'):
        m.rod((a[0],a[1],a[2]+center),(b[0],b[1],b[2]+center),r,c,g,n=n)
    def boss(xx,z,y,h,r,col,n=18):
        rod((xx,y,z),(xx,y+h,z),r,col,n)
    @lru_cache(None)
    def font(sz,classic=False):
        face='NotoSerifCJK-Bold.ttc' if classic else 'NotoSansCJK-Bold.ttc'
        return ImageFont.truetype('/usr/share/fonts/opentype/noto/'+face,sz,index=2)
    def graphic(kind):
        # Manufacture common atlas tiles once per stock sheet.
        cache=('heritage cab',kind,hk)
        if cache in m.atlas.tiles:return m.atlas.tiles[cache]
        dial=kind=='gauge'
        if kind in ('gauge','selector'):
            im=Image.new('RGB',(256,256),'#f7eac4' if dial else '#222b27')
            d=ImageDraw.Draw(im)
            col='#38291c' if dial else '#ffe2aa'
            def polar(a,r):return (128+sin(a)*r,128-cos(a)*r)
            for j in range(2):
                d.ellipse((8+j*4,8+j*4,248-j*4,248-j*4),outline=col,width=2)
            if dial:
                d.arc((23,23,233,233),194,344,fill='#297256',width=7)
                d.arc((23,23,233,233),344,386,fill='#ae322a',width=7)
                for i in range(51):
                    a=(i-25)*pi/36
                    d.line([polar(a,99),polar(a,80 if i%5==0 else 91)],fill=col,width=3 if not i%5 else 2)
                for a in (-1.67,0,1.67):
                    d.ellipse([(q-3) for q in polar(a,70)]+[(q+3) for q in polar(a,70)],fill='#533426')
                d.text((128,171),'制  動' if hk else '制  动',font=font(23,True),fill=col,anchor='mm')
                d.text((128,201),'BRAKE',font=font(17),fill=col,anchor='mm')
                d.polygon([(121,126),(164,43),(136,132),(122,146)],fill='#922816')
                d.ellipse((116,116,140,140),fill='#201818',outline='#aa7539',width=3)
            else:
                for i in range(10):
                    a=(i-4.5)*pi/6.8
                    d.line((polar(a,111),polar(a,97)),fill=col,width=5)
                    d.text(polar(a,79), '0' if i==0 else str(i),font=font(20),fill=col,anchor='mm')
                d.text((128,211),'POWER',font=font(16),fill=col,anchor='mm')
        elif kind=='plate':
            im=Image.new('RGB',(464,66),'#d5b16c')
            d=ImageDraw.Draw(im)
            d.rounded_rectangle((3,3,460,62),radius=5,outline='#684527',width=2)
            for i,(cx,text) in enumerate([(80,'↑ 加一级'),(212,'↓ 减一级'),(366,'← 停稳开关门')]):
                if hk:text=text.translate(str.maketrans('级减稳开关门','級減穩開關門'))
                d.text((cx,30),text,font=font(25),anchor='mm',fill='#211d16')
            for col in (145,278):d.line((col,14,col,52),fill='#87653c',width=2)
            for cx in (13,451):
                d.ellipse((cx-4,29,cx+4,37),fill='#6f512c')
                d.line((cx-2,35,cx+2,31),fill='#ffde86',width=2)
        elif kind==stamp:
            im=Image.new('RGB',(220,50),'#191e1f')
            d=ImageDraw.Draw(im)
            d.rounded_rectangle((3,3,216,46),radius=5,outline='#d8b677',width=2)
            d.text((110,22),stamp,font=font(28,True),fill='#f6e1ad',anchor='mm')
        else:
            im=Image.new('RGB',(88,38),'#1d2a26')
            d=ImageDraw.Draw(im)
            d.text((44,18),kind,font=font(27,True),fill='#ffebc4',anchor='mm')
        return m.atlas.tile(cache,im)
    # Sloping panel basis; screen right is -X.
    def art(kind,xx,y,z,w,h,sl=.0,cs=1.):
        pts=[(xx-i*w/2,y+t*h*.5*sl,z+center+t*h*.5*cs) for i,t in ((-1,1),(-1,-1),(1,-1),(1,1))]
        m.face(pts,None,'interior',(0,cs,-sl),graphic(kind))
    # Raised and fielded cabinet, varnished cap, capping strip and beading.
    box(-.757,1.012,-.202,.757,1.645,.21,oak)
    box(-.775,1.012,-.219,.775,1.089,.221,ink)
    for s in [-1,1]:
        box(s*.722,1.104,-.215,s*.735,1.604,-.201,gold)
        box(s*.277,1.104,-.215,s*.287,1.604,-.201,gold)
        for y in (1.102,1.595):
            box(s*.28,y,-.218,s*.733,y+.013,-.202,bronze)
        box(s*.308,1.13,-.211,s*.704,1.576,-.201,enameled)
        for i in range(6):
            box(s*.377,1.21+.051*i,-.217,s*.638,1.24+.051*i,-.208,ink)
            box(s*.37,1.234+.051*i,-.224,s*.648,1.243+.051*i,-.209,bronze)
    box(-.193,1.408,-.216,.193,1.508,-.201,bronze)
    art(stamp,0.,1.458,-.217,.37,.085,1.,0.)
    for xx in (-.19,0,.19):
        box(xx-.005,1.104,-.208,xx+.005,1.386,-.201,'522d1c')
    box(-.804,1.625,-.241,.804,1.702,.226,oak)
    box(-.807,1.646,-.247,.807,1.657,.229,gold)
    rod((-.792,1.688,-.242),(.792,1.688,-.242),.021,hide,10)
    for xx in (-.779,.779):
        for zz in (-.203,.194):boss(xx,zz,1.701,.005,.009,gold,8)
    # Central clockwork gauge built into a sloped instrument cowl.
    sl,cs=.8,.6
    def point(xx,t,v):
        return xx,1.85+sl*t+cs*v,.045+cs*t-sl*v
    def face(pts,col,n):
        m.face([(a,b,c+center) for a,b,c in pts],col,'interior',n)
    for s in (-1,1):
        xx=.287*s
        face([point(xx,-.193,0),point(xx,.176,0),(xx,1.961,.21),(xx,1.7,.21),(xx,1.7,-.07)],oak,(s,0,0))
        rod(point(xx,-.19,.003),point(xx,.177,.003),.009,gold,7)
    face([point(-.287,-.193,0),point(.287,-.193,0),point(.287,.176,0),point(-.287,.176,0)],enameled,(0,cs,-sl))
    face([point(-.287,.176,0),point(.287,.176,0),(.287,1.961,.21),(-.287,1.961,.21)],oak,(0,1,0))
    box(-.287,1.696,.19,.287,1.96,.21,oak)
    # Circular brass bezel over a flat square tile. Corner pixels are masked
    # by cropping the dial radially into an inscribed 32-triangle fan.
    def circle(kind,P,R,sl,cs):
        U=graphic(kind)
        vt=[((U[0][j]+U[2][j])*.5,(U[2][j]-U[0][j])*.5) for j in range(2)]
        outline=[];uv=[]
        for j in range(32):
            a=2*pi*j/32
            i,t=cos(a),sin(a)
            outline.append((P[0]-i*R,P[1]+t*sl*R,center+P[2]+t*cs*R))
            uv.append((vt[0][0]+vt[0][1]*i,vt[1][0]-vt[1][1]*t))
        m.face(outline,None,'interior',(0,cs,-sl),uv=uv)
    for lo,hi,r,c in [(-.008,.009,.144,ink),(.008,.023,.14,bronze),(.023,.029,.136,trim),(.029,.034,.13,gold),(.034,.039,.122,ink)]:
        rod(point(0,0,lo),point(0,0,hi),r,c,24)
    circle('gauge',point(0,0,.04),.115,sl,cs)
    rod(point(0,0,.04),point(0,0,.047),.009,gold,10)
    # Independent luminous faces sit above unlit jewels. MTR toggles them.
    for s in (-1,1):
        xx=.208*s
        for lo,hi,r,c in ((-.005,.013,.046,bronze),(.013,.018,.043,trim),(.018,.023,.036,ink)):
            rod(point(xx,.038,lo),point(xx,.038,hi),r,c,14)
        for j in range(2):
            is_open=(s==1)
            c=('ff9c34' if is_open else '77f5ba') if j else ('623220' if is_open else '214c3a')
            rod(point(xx,.038,.023+j*.007),point(xx,.038,.03+j*.007),.03-j*.003,c,16,('cabopen' if is_open else 'cabclosed') if j else 'interior')
        art(('門開' if s==1 else '門閉') if hk else ('门开' if s==1 else '门闭'),*point(xx,-.055,.003),.112,.048,sl,cs)
        for t in (-.142,.126):
            rod(point(s*.252,t,0),point(s*.252,t,.008),.008,steel,8)
    # The driver's master controller sits on the left. The right spindle
    # takes an opposing brass hand lever, with a bakelite palm grip.
    for s in (-1,1):
        xx=.536*s
        for y,h,r,c in ((1.701,.023,.203,bronze),(1.724,.109,.193,enameled),(1.832,.018,.197,ink),
                        (1.85,.014,.194,gold),(1.864,.007,.187,trim)):
            boss(xx,0,y,h,r,c,28)
        if s==1:
            circle('selector',(xx,1.873,0),.178,0,1)
        else:
            boss(xx,0,1.871,.007,.173,ink,20)
            art('制動' if hk else '制动',xx,1.88,-.101,.09,.039)
            for j in range(9):
                a=(j-4)*.43
                boss(xx+sin(a)*.145,cos(a)*.145,1.878,.005,.012,gold,7)
        for y,h,r,c in ((1.874,.018,.062,bronze),(1.892,.012,.05,trim),(1.904,.038,.035,ink)):
            boss(xx,0,y,h,r,c)
        hx=xx+s*(.148 if s==1 else .136)
        hz=(-.104 if hk else -.148) if s==1 else (-.131 if hk else -.113)
        rod((xx,1.923,0),(hx,1.923,hz),.025,bronze,10)
        rod((xx,1.937,0),(hx,1.937,hz),.017,gold,8)
        boss(xx,0,1.942,.017,.026,gold,8)
        for y,h,r,c in ((1.89,.056,.034,gold),(1.946,.012,.038,bronze),(1.958,.087,.031,hide),
                        (2.045,.013,.036,'341f16' if s==1 else hide),(2.058,.009,.028,gold)):
            boss(hx,hz,y,h,r,c,12)
    box(-.331,1.701,-.212,.331,1.717,-.093,bronze)
    art('plate',0,1.718,-.152,.648,.095)
