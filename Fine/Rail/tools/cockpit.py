"""Chinese mainline workstations. Driver's view is +Z, local U is right.

Designed for Minecraft standing eye height and MTR's shared brake/traction
notches. Do not use these diagrams to operate actual railway equipment.
Only the door indicators switch in the MTR pack. The web preview adds speed,
tractive effort and animation to a separately projected instrument surface.

Design references for the swept armrest and digital displays of CR sets,
and the pneumatic instruments and dual-needle meter of the SS family:
https://www.thepaper.cn/newsDetail_forward_10347895
https://www.nra.gov.cn/xxgk/gkml/ztjg/gfzd/gfxw/bumen/other/201804/P020220629534619047815.pdf
All artwork is drawn here, with CC0 surface maps sampled through finishes.py.
"""
from functools import lru_cache
from math import sin,cos,radians,pi
from PIL import Image,ImageDraw,ImageFont

COVER='222d39'
GASKET='10191f'
STEEL='a7acb0@metal'
VINYL='282828@leather'
RUBBER='181e22@rubber'
WHITE='e9f3f4'
ORANGE='f49628'
I='interior'
TYPE='/usr/share/fonts/opentype/noto/NotoSansCJK-'

@lru_cache(None)
def _font(n):
    return ImageFont.truetype(TYPE+'Bold.ttc',n,index=2)

@lru_cache(None)
def _art(name):
    """Shared high-resolution gauge faces, display glass and key legends."""
    w,h={'door':(252,174),'pressure':(201,201),'plate':(426,59),'traction':(72,168),
         'switches':(364,78),'system':(311,194),'emergency':(142,34),
         'cir':(132,189),'dials':(156,276),'dialsDF':(156,276)}.get(name,(288,186))
    dark='#0b1e2a'
    ink='#d6f0ff'
    cyan='#78dbe5'
    amber='#ffbe4c'
    pale='#8ba9bd'
    im=Image.new('RGB',(w,h),dark)
    d=ImageDraw.Draw(im)
    def text(x,y,s,n,col=ink):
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
    elif name=='cir':
        # Radio console with numeric keypad, two high-contrast call keys.
        box(0,0,w-1,h-1,'#212d3b','#8299a6',3,8)
        box(9,10,121,66,'#091c29','#355467',2,4)
        text(35,27,'CIR',19,cyan)
        for j in range(5):box(82+6*j,29-j*3,85+6*j,34,cyan)
        text(65,48,'列车无线',17)
        for i,c in enumerate(('123','456','789','*0#')):
            for j,n in enumerate(c):
                x,y=11+j*38,70+23*i
                box(x,y,x+32,y+19,'#415867','#688090',1,3)
                text(x+16,y+8,n,14)
        for j,c in enumerate(('#3fa888','#a74643')):
            x=11+j*57
            box(x,163,x+51,181,c,None,1,3)
            text(x+26,171,('呼叫','结束')[j],13)
    elif name in ('dials','dialsDF'):
        # Two independent panel instruments. A chrome cuff is drawn around each.
        box(0,0,w-1,h-1,'#162b30')
        for j,title in enumerate(('转速' if name=='dialsDF' else '电流','总风')):
            x,y=78,68+j*139
            for r,color in ((66,'#0b1119'),(61,'#9faba6'),(58,'#24282b'),(54,'#efe9cf')):
                d.ellipse((x-r,y-r,x+r,y+r),fill=color)
            def loc(deg,dist):
                return x+cos(radians(deg))*dist,y+sin(radians(deg))*dist
            for i in range(21):
                a=150+i*12
                c='#ab3425' if i>=17 else '#1f2623'
                line([loc(a,50),loc(a,38 if i%4==0 else 43)],c,3 if i%4==0 else 2)
            line([loc(195+104*j,44),loc(15+104*j,11)],'#861d13',4)
            d.ellipse((x-6,y-6,x+6,y+6),fill='#222d2d')
            text(x,y+25,title,18,'#252f2e')
    else:
        analog=name=='pressure'
        warm=name in ('dc200','diesel200')
        face='#14272d' if analog else '#172b29' if warm else '#0e2234'
        if warm:ink,cyan,amber='#f6eec8','#dddda1','#e98d56'
        span=200 if analog else int(name[-3:])
        box(0,0,w-1,h-1,face)
        if not analog:
            for j in range(2,12):line([(22,j*13),(264,j*13)],'#243631' if warm else '#11293c')
        x,y,r=(100,100,93) if analog else (144,108,101)
        def p(deg,d):return x+cos(radians(deg))*d,y+sin(radians(deg))*d
        if analog:
            d.ellipse((x-r,y-r,x+r,y+r),fill='#eff1dd',outline='#bbbfa7',width=2)
        for j in range(51):
            deg=144+j*5.04
            c=('#162327' if analog else ink) if j<42 else ('#c44233' if analog else amber)
            if j%5==0:
                v=j//5
                text(*p(deg,r-31),str(v if analog else v*span//10),14 if analog else 13,c)
            line([p(deg,r-5),p(deg,r-(18 if j%5==0 else 11))],c,3 if j%5==0 else 2)
            if j<50 and not analog:line([p(deg,r-1),p(deg+5.06,r-1)],amber if j>=40 else cyan,3)
        if analog:
            text(100,75,'列车管',16,'#324444')
            text(100,134,'×100 kPa',13,'#24393a')
            line([p(243,69),p(63,11)],'#ac3423',3)
            line([p(144,77),p(324,18)],'#374e50',4)
            d.ellipse((94,94,106,106),fill='#922b19')
        else:
            text(144,92,'速度',18,'#ebf7fc')
            text(144,115,'km/h',13,cyan)
            text(144,160,'LKJ' if name.startswith(('diesel','dc','hxd')) else 'ATP',16,amber)
            for s in [-1,1]:
                for j in range(12):
                    xx=25 if s<0 else w-39
                    box(xx,26+j*10,xx+13,32+j*10,'#315064')
                text(32 if s<0 else w-32,161,'牵引' if s<0 else '制动',13,pale)
    return im

def scale(key,u):
    """Terminal scale on the simulated speed dial, not the service speed."""
    if key.startswith(('temu','emu')):return 200
    if key.startswith(('cr200j','df','hxd','ss')) or u['kind']=='loco':return 200
    if key.startswith(('cr4','crh380','crh3c')):return 400
    return 300

class Desk:
    def __init__(self,m,key,u,z,x):
        self.m=m
        self.key=key
        self.legend=key.upper().replace('_POWER','').replace('TW700T','700T').replace('CRH2ENG','CRH2E').replace('CR400AFZ','CR400AF-Z').replace('CR400BFC','CR400BF-C')
        if self.legend in ('CR400AFA','CR400AFB','CR400BFA','CR400BFB'):
            self.legend=self.legend[:-1]+'-'+self.legend[-1]
        self.z=z
        self.diesel=key.startswith('df')
        self.vintage=self.diesel or key.startswith('ss')
        self.power=self.vintage or key.startswith(('hxd','cr200j')) or u['kind']=='loco'
        self.crh=key.startswith('crh')
        self.fox=not self.power and not self.crh
        self.panel='3e615a' if self.diesel else '507079' if self.vintage else '485663' if self.power else '495b68' if self.crh else '35485d'
        if key in ('tw700t','emu800','emu900','emu3000','temu1000','temu2000'):
            self.panel={'tw700t':'536071','emu800':'4c626b','emu900':'454e55','emu3000':'393b42','temu1000':'536364','temu2000':'493f47'}[key]
        self.rail='865738@wood' if self.vintage else VINYL
        self.cap='b83a33' if self.vintage else '30768e' if self.power else ORANGE
        prefix='diesel' if self.diesel else 'dc' if self.vintage else 'hxd' if self.power else 'cr'
        self.screen=prefix+str(scale(key,u))
        self.narrow=abs(x)>.22
        self.k=.625 if self.narrow else 1.
        self.mid=x
        self.base=1.749
        self.half=.754
        self.accent=u.get('accent') or '678293'
    def P(self,u,h,d):return self.mid-self.k*u,h,self.z+d
    def box(self,u,y,d,w,h,l,c,g=I):
        self.m.box(*self.P(u-w/2,y-h/2,d-l/2),*self.P(u+w/2,y+h/2,d+l/2),c,g)
    def rod(self,a,b,r,c,g=I,n=8):
        self.m.rod(self.P(*a),self.P(*b),r,c,g,n=n)
    def dial(self,u,d,r,H,c,g=I,n=9,y=None):
        h=self.base if y is None else y
        self.rod((u,h,d),(u,h+H,d),r*(.78 if self.narrow else 1.),c,g,n)
    def plate(self,name,coords,g=I,normal=(0,1,0)):
        key='cr-workstation-v1/'+name
        atlas=self.m.atlas
        if key not in atlas.tiles:atlas.tile(key,_art(name))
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
            b(.17*s,1.114,-.031,.085,.067,.17,'26303c')
            b(.17*s,1.153,-.064,.134,.026,.155,RUBBER)
            for i in range(3):b(.17*s,1.167,-.099+.034*i,.126,.005,.012,'5b6571')
        # Raised padding with a softened edge, formed from successively inset rings.
        path=[(-a+.052,-.283),(a-.052,-.283),(a-.018,-.275),(a,-.244),(a,.111),
              (a-.021,.211),(a-.103,.254),(-a+.103,.254),(-a+.021,.211),(-a,.111),(-a,-.244),(-a+.018,-.275)]
        rings=[]
        for y,k,c in [(base-.108,.943,COVER),(base-.099,.977,self.panel),
                      (base-.061,1,self.accent),(base-.046,1,COVER),(base-.014,1,COVER),
                      (base,.985,self.panel)]:
            ring=[self.P(x*k,y,d*k) for x,d in path]
            if rings:
                for j in range(len(ring)):
                    self.m.face([rings[-1][j-1],ring[j-1],ring[j],rings[-1][j]],c,I,(ring[j][0]-self.mid,0,ring[j][2]-self.z))
            else:self.m.face(ring,COVER,I,(0,-1,0))
            rings.append(ring)
        self.m.face(rings[-1],self.panel,I,(0,1,0))
        self.rod((-a+.051,base-.019,-.270),(a-.051,base-.019,-.270),.018,self.rail,n=12)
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
        for dr,depth,c in [(0,-.036,GASKET),(.003,-.009,'293540'),(.008,0,'788895'),(.012,.005,COVER),(.025,.005,'1a2430'),(.029,.002,GASKET)]:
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
            # The dial remains round even on the half-width locomotive desk.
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
            key='cr-workstation-v1/'+name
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
        if self.fox and name==self.screen:
            for j in range(6):
                self.m.face([pt((j-2.5)*.029+i*.011,-b+.014+t*.004,.006) for i,t in [(-1,1),(-1,-1),(1,-1),(1,1)]],'707f89',I,N)
        if name==self.screen:
            self.m.face([pt((a-.031)*i,b-.007,d) for i,d in [(-1,0),(-1,.019),(1,.019),(1,0)]],COVER,I,(0,1,0))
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
        self.rod((U-.114,H,d-.032),(U+.051,H,d-.032),.029,VINYL,n=14)
        b(U-.03,H+.027,d-.036,.134,.016,.024,self.cap)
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
    def brake_handle(self):
        """Pneumatic brake stand with a separate enamel selector and handle."""
        u,d=.647,-.121
        b=self.base
        self.dial(u,d,.061,.011,GASKET,y=b,n=12)
        self.dial(u,d,.053,.017,'899296',y=b+.011,n=12)
        self.dial(u,d,.036,.075,'262929',y=b+.028,n=10)
        self.dial(u,d,.041,.014,'b89563' if self.vintage else '788697',y=b+.103,n=9)
        self.rod((u,b+.117,d),(u,b+.124,d-.092),.014,STEEL,n=8)
        self.rod((u,b+.124,d-.064),(u,b+.126,d-.105),.021,'86372b' if self.vintage else '313942',n=8)
        self.box(u,b+.118,d,.029,.004,.011,WHITE)
        for i in range(6):
            ang=(i-2.5)*.419
            self.box(u+.041*cos(ang),b+.029,d+.041*sin(ang),.006,.003,.006,'b62f21' if i==0 else 'e7d7ae')
    def footwell(self):
        # Fasteners and ventilation channels beneath the cantilevered shelf.
        b=self.base
        for s in (-1,1):
            self.box(s*.673,b-.056,-.212,.034,.036,.019,STEEL)
            self.box(s*.673,b-.056,-.224,.011,.011,.005,GASKET)
            self.box(s*.665,b+.004,-.010,.043,.007,.034,GASKET)
        for i in range(5):
            self.box(0,b-.153-.039*i,.084,.315,.013,.011,'263545')
    def annunciators(self):
        """Recessed bank of independent jewel indicators and master switches."""
        u=.600
        b=self.base
        self.box(u,b+.042,.097,.178,.084,.161,'273747')
        self.box(u,b+.088,.097,.167,.012,.149,'899697')
        self.box(u,b+.096,.097,.162,.005,.142,'2d3840')
        for j,c in enumerate(('e9c570','a8c4ae','7f8e91','6c8086')):
            for i in (-1,1):
                self.box(u+i*.038,b+.104,.151-.036*j,.066,.009,.029,c if i==1 else '4c6066')
                self.box(u+i*.038,b+.109,.151-.036*j,.035,.002,.006,'24313c')
        self.dial(u+.025,-.035,.024,.024,GASKET,y=b,n=8)
        self.dial(u+.025,-.035,.021,.014,ORANGE,y=b+.024,n=8)
    def coaming(self):
        """Sweep a shallow glare hood around the canted instruments."""
        # The tubular rim on the diesel/SS units terminates at the
        # annunciator box. Newer desks have a continuous sloping housing.
        a=self.base
        stop=.50 if self.vintage or self.fox else .708
        rr=.016 if self.vintage else .025 if self.crh else .038
        uprights=[-.708,-.677,-.602,-.50,-.345,-.20,-.13,0,.13,.20,.345,.50,.602,.677,.708]
        uprights=[u for u in uprights if u<=stop]
        last=None
        for i,u in enumerate(uprights):
            d=.188-rr*(u/.707)**2
            y=a+.284-.018*min(1.,abs(u)/.68)**1.3
            y-=.012 if abs(u)>=.701 else 0.
            if self.vintage:y-=.003
            line=[(.248,a+.018,GASKET),(.252,y-.022,self.panel),(.241,y-.009,self.panel),
                  (.222,y-.001,self.panel),(d,y,COVER),(d-.012,y-.001,'879196' if self.crh else '36444a'),
                  (d-.016,y-.006,self.accent if self.fox else '313838'),
                  (d-.012,y-.012,GASKET),(.229,y-.023,GASKET),(.231,a+.018,'172332')]
            ring=[self.P(u,Y,D) for D,Y,c in line]
            if last is not None:
                for j in range(len(ring)):
                    # Light is evaluated on both sides of the returning lip.
                    d0,y0,_=line[j-1]
                    d1,y1,col=line[j]
                    self.m.face([last[j-1],last[j],ring[j],ring[j-1]],col,I,(0,d0-d1,y1-y0))
            if i==0 or i==len(uprights)-1:
                for lo,hi in ((0,1),(1,2),(2,3),(3,4),(4,5),(5,6)):
                    back=9-lo if lo==0 else 8
                    self.m.face([ring[lo],ring[hi],ring[back]],self.panel,I,(1 if i==0 else -1,0,0))
                self.m.face([ring[1],ring[8],ring[9]],self.panel,I,(1 if i==0 else -1,0,0))
                self.m.face([ring[6],ring[7],ring[8]],GASKET,I,(1 if i==0 else -1,0,0))
            last=ring
        # Machined sill, with the type identifier stamped into a shared plate.
        self.box(0,a+.013,.035,.920,.026,.044,COVER)
        self.box(0,a+.022,.013,.925,.006,.012,'8996a0')
        tag=('nameplate',self.legend)
        atlas=self.m.atlas
        if tag not in atlas.tiles:
            im=Image.new('RGB',(140,27),'#cbd6d7')
            d=ImageDraw.Draw(im)
            d.rounded_rectangle((1,1,138,25),3,fill='#263941')
            f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',18)
            d.text((70,13),self.legend,font=f,fill='#f1f2ec',anchor='mm')
            atlas.tile(tag,im)
        self.m.face([self.P(.102*i,a+.027,.035+.018*j) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],None,I,(0,1,0),uv=atlas.tiles[tag])
        for s in (-1,1):
            for j in range(11):
                self.m.face([self.P(s*(.117+j*.028+i*.007),a+.0265,.035+k*.012) for i,k in [(-1,1),(-1,-1),(1,-1),(1,1)]],GASKET,I,(0,1,0))
            for j,c in enumerate(('a6ead8','f9c778','49605d')):
                self.box(s*(.420+.014*j),a+.027,.035,.009,.003,.017,c,'light' if not j else I)
    def auxiliary(self):
        """Separate left cab wall controls and a bent-stem talkback microphone."""
        b=self.base
        side=1 if self.fox else -1
        u=side*.704
        self.dial(u,.082,.031,.018,'1b292e',y=b+.029,n=8)
        self.rod((u,b,.082),(u,b+.152,.071),.011,'3c4747',n=8)
        self.rod((u,b+.152,.071),(u-side*.043,b+.202,.012),.011,'1e262a',n=8)
        self.rod((u-side*.043,b+.202,.012),(u-side*.085,b+.227,-.040),.016,'596064',n=8)
        self.rod((u-side*.080,b+.224,-.034),(u-side*.095,b+.231,-.050),.024,GASKET,n=10)
        if self.vintage:
            # Route code lamp tower with rotating selector under the dials.
            self.box(-.653,b+.022,-.119,.065,.044,.175,'1f3935')
            for j,c in enumerate(('efc479','83ac98','ab4932')):
                self.box(-.653,b+.046,-.059-j*.060,.043,.008,.034,c)
                self.box(-.653,b+.051,-.059-j*.060,.022,.003,.005,GASKET)
    def build(self):
        self.plinth()
        self.footwell()
        self.coaming()
        if self.fox or self.vintage:self.auxiliary()
        self.controller(-.505)
        self.mushroom(.49)
        self.switchbank()
        self.monitor(self.screen,0,.361,.254)
        self.monitor('pressure' if self.power else 'system',-.345,.283,.231,rot=-.125)
        self.monitor('door',.348,.272,.231,rot=.125)
        if self.power:
            self.monitor('dialsDF' if self.diesel else 'dials',-.593,.185,.246,rot=-.221)
            self.brake_handle()
            if self.vintage:
                self.annunciators()
            else:
                self.monitor('cir',.593,.174,.214,rot=.214)
        else:
            self.monitor('cir',-.593,.174,.214,rot=-.221)
            if self.crh:
                self.monitor('dials',.594,.18,.236,rot=.214)
                self.brake_handle()
            else:
                self.annunciators()
                self.box(-.654,self.base+.019,-.117,.067,.038,.202,'192c3b')
                for j,c in enumerate(('e9e4d7','87b49a','b0463b')):
                    self.box(-.654,self.base+.046,-.058-j*.059,.047,.016,.037,c)
                    self.box(-.654,self.base+.055,-.058-j*.059,.024,.003,.005,'24313c')

def controls(key,u,center,x):
    """Return world-space control centres for the offline pointer projection."""
    desk=Desk(None,key,u,center,x)
    return {'drive':desk.P(-.502,desk.base+.17,-.161),
            'brake':desk.P(.49,desk.base+.098,-.092),
            'door':desk.P(.348,desk.base+.147,.119)}

def furnish(m,key,u,center,x):
    Desk(m,key,u,center,x).build()
