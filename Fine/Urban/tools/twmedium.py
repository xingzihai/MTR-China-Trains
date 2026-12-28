"""Medium-capacity automated sets of the Taipei basin.
Original lofts use Y for rail height and +Z for the leading end. Vehicle lengths
follow the two engineering sheets. The common pack body envelope, cab controls
and walk-through articulation are gameplay accommodations.
"""
from math import sin,cos,pi,sqrt,asin
from coaches import side, stripe, softcorners
from aperture import cut

BLUE='1469aa'
NAVY='174773'
ICE='e3ecee'
SKY='5ebed9'
WHITE='f6f6ef'
YELLOW='ffcd09'
GOLD='f4a607'
INK='12202c'
STEEL='737f8c'
BLACK='0c131a'
SEAL='303842'
WIN='1a344875'
MODELS={
 'tpbr':dict(city='台北',line='捷运文湖线',model='Matra VAL 256',number='47',
    kind='tram',mapCode='BR',accent='af7445',head=13.78,mid=13.78,nose=2.39,
    consist='HMMT',panorama=True,doors=2,doorwidth=2.13,seatcolor='70b7bd',pole='b3c3c6',
    bands=[(1.017,NAVY),(1.123,BLUE),(1.361,ICE),(1.458,SKY),(1.642,BLUE),
           (2.883,INK),(2.969,BLUE),(3.09,ICE)],
    door='bands',door_trim='e8eeee',start='動物園',dest='南港展覽館',
    via=['萬芳醫院','大安','忠孝復興','松山機場','劍南路','大湖公園'],
    sources=['https://ebook.dorts.gov.taipei/JRTST/ebook/no48/files/basic-html/page138.html',
             'https://ebook.dorts.gov.taipei/ebook/no21/files/basic-html/page121.html',
             'https://www.2427junction.com/taiwantaipeival256.html',
             'https://www.2427junction.com/taiwantaipeiwh.html',
             'https://www.metro.taipei/News_Content.aspx?n=30CCEFD2A45592BF&s=2A13FFBA1807C6E8'],
    note='马特拉 VAL 256，蓝白车身、宽双扇门与胶轮。实车由两对车联挂，无人驾驶，车厢间不贯通。模型匹配分隔车厢，保留 MTR 前端操作台，按电车轨面适配。'),
 'tpyel':dict(city='新北',line='捷运环状线',model='Hitachi Rail Italy · 一期',number='A114',
    kind='tram',mapCode='Y',accent='f7bc0d',head=17.455,mid=16.76,nose=2.765,
    consist='HMMT',panorama=True,doors=3,doorwidth=1.60,seatcolor='fbc748',pole='f8b42a',
    bands=[(1.143,GOLD),(1.623,YELLOW),(2.913,BLACK),(3.09,YELLOW)],
    door='bands',door_trim=YELLOW,start='大坪林',dest='新北產業園區',
    via=['十四張','秀朗橋','景安','中和','板橋','頭前庄','幸福'],
    sources=['https://eip.ntmetro.com.tw/basic/?mode=detail&node=611',
             'https://data.taipei/api/dataset/87acd4f4-4786-4f26-8fa8-c09a073a46ef/resource/acffbc5b-0cca-46a0-990a-fa8d782114ef/download#page=3',
             'https://www.ntpc.gov.tw/ch/home.jsp?dataserno=201612120014&id=28&mcustomize=news_view.jsp&mserno=201309100001&parentpath=0%2C6%2C27',
             'https://www.cna.com.tw/news/ahel/201612120238.aspx'],
    note='环状线一期钢轮列车，黄色涂装配白色方格、斜面风挡和三对侧门。实车为无人驾驶，前端设手动操控面板。模型开放驾驶操作并适配 MTR 电车轨面。')
}

def desk(key):
    return (1.23 if key=='tpbr' else 1.185,0.)

# Vertical stationing of the front mould. The circular line has a continuous
# swept 20-degree field under the brow, VAL an upright two-radius nose.
FORMS={
 'tpbr':[(.445,.661),(.56,.515),(.745,.411),(.973,.371),(1.216,.354),
         (1.423,.362),(1.649,.402),(2.0,.452),(2.866,.57),(3.046,.61),
         (3.175,.676),(3.322,.783),(3.454,.914),(3.54,1.08),(3.582,1.252),(3.608,1.43),(3.616,1.63)],
 'tpyel':[(.445,.772),(.57,.548),(.759,.376),(.952,.306),(1.108,.307),
          (1.361,.375),(1.72,.496),(2.5,.78),(3.09,.999),(3.175,1.042),
          (3.322,1.125),(3.454,1.249),(3.54,1.387),(3.582,1.528),(3.608,1.708),(3.616,1.96)]
}
EAVES=[(.445,1.192),(.56,1.317),(.776,1.385),(.915,1.42),(3.09,1.42),(3.175,1.417),
       (3.322,1.38),(3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0.)]

def _curve(pts,y,linear=False):
    slopes=[(B-A)/(b-a) for (a,A),(b,B) in zip(pts,pts[1:])]
    def gradient(i):
        a,b=slopes[max(0,i-1)],slopes[min(i,len(slopes)-1)]
        return 2*a*b/(a+b) if a*b>0 else 0
    for i,((a,A),(b,B)) in enumerate(zip(pts,pts[1:])):
        if y<=b:
            t=max(0,(y-a)/(b-a))
            if linear:return A+t*(B-A)
            return A+(B-A)*(3-2*t)*t*t+(b-a)*t*(1-t)*(gradient(i)*(1-t)-gradient(i+1)*t)
    return pts[-1][1]

def front(m,key,b,tip):
    val=key=='tpbr'
    spec=MODELS[key]
    section=FORMS[key]
    ink=BLUE if val else YELLOW
    bow=.071 if val else .142
    radius=.22 if val else .285
    shoulder=.314 if val else .382
    # Relative axial displacement of a point on a convex front panel.
    def at(x,y,d=0.):
        w=max(.001,_curve(EAVES,y,True))
        r=min(radius,.38*w)
        t=abs(x)/w
        f=max(0,(abs(x)-(w-r))/r)
        setback=_curve(section,y)+bow*t*t+shoulder*(1-sqrt(max(0,1.-f*f)))
        return x,y,tip-setback+d
    def patch(x,y,w,h,c,off=.012,layer='body'):
        N=max(1,round(w/.119))
        for j in range(N):
            a=x+w*(j/N-.5)
            z=a+w/N
            m.face([at(a,y-h*.5,off),at(z,y-h*.5,off),at(z,y+h*.5,off),at(a,y+h*.5,off)],c,layer,(0,0,1))
    def label(x,y,w,h,value,fg,bg,off=.04):
        m.label([at(x+u*w/2,y+v*h/2,off) for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                value,fg,bg,'body','din' if value.isascii() else 'bold')
    cuts=[.914,1.015,1.096,1.342,1.45,1.585,1.649,1.66,2.84,2.899,2.995,3.09]
    levels=sorted(set([a for a,_ in section+EAVES+spec['bands']]+cuts))
    ys=sorted(set(levels+[(a+c)/2 for a,c in zip(levels,levels[1:]) if c-a>.062]))
    def fore(y):
        w=_curve(EAVES,y,True)
        r=min(radius,.38*w)
        # Separate front and corner segments for the two-tone cheeks.
        front=[(w-r)*i/11 for i in range(12)]
        front.extend(w-r*(1-sin(i*pi/20)) for i in range(1,11))
        if y==3.616:return [(0,y,tip-1.85 if val else tip-2.11)]*(len(front)+(0 if val else 1))
        # Insert the black mask boundary as a shared vertex, including the
        # continuous turn around the lamp shroud and the rounded header.
        if not val:
            boundary=_curve([(1.342,.989),(1.414,1.156),(1.585,1.266),
                             (1.714,1.304),(2.913,1.322),(3.09,1.286),
                             (3.175,1.168),(3.322,.901)],y)
            limit=min(w-.001,boundary)
            mid=w-r
            mark=mid+r*asin((limit-mid)/r) if limit>mid else limit
            stop=mid+r*pi/2
            lengths=[mark*i/16 for i in range(17)]+[mark+(stop-mark)*i/6 for i in range(1,7)]
            front=[v if v<=mid else mid+r*sin((v-mid)/r) for v in lengths]
        return [at(x,y) for x in front]
    rows={y:fore(y) for y in ys}
    windowsill=1.714 if val else 1.636
    windowtop=2.927 if val else 2.982
    def half(y):
        t=(y-windowsill)/(windowtop-windowsill)
        return 1.12-.045*t if val else 1.07+.073*t
    aperture=[(s*half(y),y) for y,s in ((windowsill,-1),(windowsill,1),(windowtop,1),(windowtop,-1))]
    with cut(m,b,aperture):
        for s in (-1,1):
            for y,Y in zip(ys,ys[1:]):
                for i in range(len(rows[y])-1):
                    j=i+1
                    pts=[(s*rows[h][n][0],h,rows[h][n][2]) for h,n in ((y,i),(y,j),(Y,j),(Y,i))]
                    if val:
                        col=STEEL if y<.745 else NAVY if y<.914 else BLUE if y<1.096 else ICE
                        if 1.342<=y<1.45:col=SKY
                        if 1.45<=y<1.649:col=BLUE
                        if y>=1.649 and y<3.09 and i<16:col=INK
                        if y>=2.899 and y<2.995 and i>=16:col=BLUE
                    else:
                        col=SEAL if y<.57 else GOLD if y<.914 else YELLOW
                        # A swept black surround pinches in below the windscreen.
                        if 1.342<=y<3.322 and i<16:col=BLACK
                    m.face(pts,col,normal=(s*.44,0,1))
                    if .91<=y<3.322:
                        m.face([(x*.982,h,z-.054) for x,h,z in pts],'354451' if y>=1.585 else 'c7cdd1',normal=(-s,0,-1))
    # Triangulated glass spans the opening instead of a painted windshield.
    panes=14
    def glasspt(k,y,d):return at((k/panes*2-1)*half(y),y,d)
    rises=[windowsill]+[h for h in ys if windowsill<h<windowtop]+[windowtop]
    for y,Y in zip(rises,rises[1:]):
        for k in range(panes):
            for d,sgn,col in ((-.013,1,WIN),(-.041,-1,'7aa4b037')):
                m.face([glasspt(j,h,d) for j,h in ((k,y),(k+1,y),(k+1,Y),(k,Y))],col,'glass',(0,0,sgn))
    # Segmented gasket rings follow the glass curvature continuously.
    def rim(scale,depth):
        low=windowsill-scale; high=windowtop+scale
        def p(k,h):return at((half(h)+scale)*(2*k/panes-1),h,depth)
        return ([p(k,low) for k in range(panes+1)]+[p(panes,h) for h in rises[1:-1]]
                +[p(k,high) for k in range(panes,-1,-1)]+[p(0,h) for h in rises[-2:0:-1]])
    previous=rim(.047,-.076)
    for size,d,col in ((.047,.006,'252c34'),(.034,.017,'687884'),(.013,.024,'1e2930'),
                       (-.013,.014,'080f18'),(-.013,-.062,'36454d'),(.047,-.076,'77828b')):
        row=rim(size,d)
        for j,p in enumerate(row):
            m.face([previous[j-1],previous[j],p,row[j-1]],col,'interior' if d<0 else 'body',(0,0,1 if d>0 else -1))
        previous=row
    # Side lights slope with the A-pillar. Window glass is a distinct material.
    for s in (-1,1):
        for y,Y in zip(ys,ys[1:]):
            x,_,z=rows[y][-1];X,_,Z=rows[Y][-1]
            panel=next((col for h,col in spec['bands'] if y<h),ICE if val else YELLOW)
            if y<.914:panel=STEEL if val else GOLD
            def rib(r,t,R,T,c,p=0,g='body',n=1):
                m.face([(s*(x+p),y,r),(s*(x+p),y,t),(s*(X+p),Y,T),(s*(X+p),Y,R)],c,g,(s*n,0,0))
            if y>=1.66 and Y<=2.84:
                rib(b,b+.103,b,b+.103,INK)
                rib(z-.118,z,Z-.118,Z,ICE if val else YELLOW)
                for p,c,n in ((-.012,'20394888',1),(-.044,'8bafc140',-1)):
                    rib(b+.103,z-.118,b+.103,Z-.118,c,p,'glass',n)
                for a,q in ((b+.103,b+.103),(z-.118,Z-.118)):
                    rib(a-.035,a+.035,q-.035,q+.035,BLACK,.006)
                    rib(a-.024,a+.024,q-.024,q+.024,STEEL,-.057,'interior',-1)
                    m.face([(s*1.427,y,a),(s*1.341,y,a),(s*1.341,Y,q),(s*1.427,Y,q)],SEAL,normal=(0,0,1 if a==b+.103 else -1))
            else:
                rib(b,z,b,Z,panel)
                if .914<=y<3.09:rib(b,z-.035,b,Z-.035,'d2d8d8',-.066,'interior',-1)
        for y in (1.66,2.84):
            end=rows[y][-1][2]-.084
            m.box(s*1.337,y-.024,b+.057,s*1.425,y+.024,end,BLACK)
        # Service access cover and amber side repeater
        stripe(m,s,b+.092,b+.429,1.121,1.32,STEEL,1.423)
        stripe(m,s,b+.101,b+.42,1.133,1.311,ICE if val else YELLOW,1.428)
        for t in (0,1):
            stripe(m,s,b+.148,b+.367,1.226+t*.033,1.24+t*.033,SEAL,1.431)
        m.box(s*1.402,2.922,b+.126,s*1.446,2.99,b+.285,SEAL)
        m.box(s*1.447,2.938,b+.14,s*1.45,2.974,b+.277,'ffb531','light')
        # Coupler recess guards and anti-climbers
        m.box(.332*s,.455,tip-.734,1.003*s,.627,tip-.468,SEAL)
        for j in range(4):
            m.box(.365*s,.451+j*.043,tip-.497,.988*s,.469+j*.043,tip-.395,STEEL)
    m.box(-1.204,.798,b,1.204,.947,tip-.614,'404850')
    m.box(-1.078,.482,b-.007,1.078,.795,tip-.714,SEAL)
    m.box(-.348,.446,tip-.622,.348,.803,tip-.341,BLACK)
    m.rod((0,.598,tip-.424),(0,.598,tip-.154),.112,'767c82',n=13)
    m.box(-.199,.474,tip-.209,.199,.708,tip-.062,STEEL)
    m.box(.041,.517,tip-.065,.184,.659,tip-.026,'454e54')
    m.disc((-.076,.594,tip-.049),(0,0,1),.071,BLACK,n=12)
    # Small front service ID and original typographic operator badge.
    if val:
        label(.91,1.207,.265,.178,spec['number'],NAVY,ICE)
        label(0,1.207,.608,.117,'臺北捷運',NAVY,ICE)
    else:
        label(0,1.492,.41,.13,spec['number'],WHITE,BLACK)
        label(0,1.131,.61,.115,'新北捷運',INK,YELLOW)
    for s in (-1,1):
        if val:
            patch(s*.939,1.47,.416,.226,INK,.015)
            lamps=[(.858,1.474,.088), (1.046,1.474,.063)]
        else:
            for offset,col in ((.002,'747f80'),(.021,BLACK)):
                m.face([at(s*x,y,offset) for x,y in ((.794,1.23),(1.102,1.298),(1.158,1.56),(.873,1.529))],col,normal=(0,0,1))
            lamps=[(.934,1.376,.088),(1.072,1.468,.057)]
        for j,(x,y,r) in enumerate(lamps):
            norm=(s*.11,.108 if val else .346,1)
            m.rod(at(s*x,y,.028),at(s*x,y,.061),r+.014,'bcc4c7',n=15)
            m.rod(at(s*x,y,.062),at(s*x,y,.071),r,INK,n=15)
            m.disc(at(s*x,y,.082),norm,r*.78,'ac3841' if j else 'f0e8dd',n=18)
            m.disc(at(s*x,y,.085),norm,r*.659,'ff3644' if j else 'fff8d6','taillight' if j else 'headlight',n=18)
    for s in (-1,1):
        x=.805*s
        m.rod(at(x,windowsill-.056,.028),at(x,windowsill-.056,.081),.034,STEEL,n=7)
        for t in (0,.03):
            m.rod(at(x+t,windowsill-.056,.084),at(s*.51+t,2.026,.071),.012,'232a32',n=6)
        for j in range(4):
            m.rod(at(s*(.64-.13*j),1.894+.127*j,.058),at(s*(.51-.13*j),2.021+.127*j,.058),.015,BLACK,n=6)
    # A recessed dark sunshield above the sight line.
    patch(0,windowtop-.05,1.982,.047,'182633',.006)

def decorate(m,key,s,lo,hi,cab):
    L=hi-lo
    z=(lo+hi)/2
    if L<.4:return
    if key=='tpyel':
        # White stepped motif crossing the yellow belt below the glass.
        for j in range(int((L-.14)/.11)):
            for i in range(4):
                if (j+3*i+2*int(L*8))%11 in (0,1,3,5) and (j//4+i)%3:
                    a=lo+.071+.11*j
                    stripe(m,s,a,a+.095,1.168+.109*i,1.264+.109*i,WHITE,1.425)
        if L>2.9:
            m.label(side(s,z,1.084,1.03,.115,1.43),'環狀線    Y',INK,GOLD)
    else:
        stripe(m,s,lo,hi,1.064,1.078,'98c4da',1.424)
        if L>2.8:
            m.label(side(s,z,1.242,.99,.156,1.43),'臺北捷運',NAVY,ICE)

def upper(m,key,u,a,b,zs,dw):
    val=key=='tpbr'
    for s in (-1,1):
        for (y,x),(Y,X) in zip(EAVES[4:],EAVES[5:]):
            paint=(ICE if val else YELLOW) if y<3.323 else 'bec6cc'
            m.face([(s*x,y,a),(s*X,Y,a),(s*X,Y,b),(s*x,y,b)],paint,'body',(s,1,0))
        for end,n in ((a,-1),(b,1)):
            m.face([(x*s,y,end) for y,x in EAVES[4:]]+[(0,3.09,end)],'afb6bb','body',(0,0,n))
        for i in range(3):
            m.box(s*1.386,3.12+i*.043,a+.014,s*1.428,3.139+i*.043,b-.013,STEEL if val else GOLD)
        m.box(s*1.17,3.41,a+.148,s*1.194,3.509,b-.143,'a0aab5')
    # Paired roof fan units, louvres and protective rails; no pantograph.
    for z in (a+2.235,b-2.235):
        m.box(-.972,3.487,z-1.516,.972,3.688,z+1.516,'8997a2')
        m.box(-.939,3.681,z-1.482,.939,3.733,z+1.482,'c9d0d2')
        for sign in (-1,1):
            center=z+sign*.667
            m.rod((0,3.731,center),(0,3.75,center),.529,'36424c',n=22)
            for j in range(-5,6):
                w=sqrt(.523**2-(j*.095)**2)
                m.box(-w,3.749,center+j*.095-.02,w,3.774,center+j*.095+.02,'adb9c2')
            for j in range(6):
                m.box(.736*sign,3.727,z-1.369+j*.45,.816*sign,3.74,z-1.112+j*.45,'657582')
