"""Taoyuan Airport line. Shared stainless steel shell and two different nose fascias."""
from coaches import side, stripe
from xinan import Glazing, symmetrical, quarter, fair, optics, overhead, footwell, interp

METAL='c3cbd1'
RIM='89959e'
TRIM='162030'
BLACK='121922'
SILVER='d5dbe0'
WHITE='ecf4fa'
PURPLE='813ea1'
BLUE='087cbc'
UPPER='8246a8'
GUIDE='https://www.tymetro.com.tw/tymetro-new/tw/_pages/travel-guide/introduce.html'
MODEL='https://2427junction.com/taiwantaoyuancar'
COMMON=dict(city='桃园',line='机场',train='A',head=20.78,mid=20.25,doors=3,
            nose=3.18,pitch=6.34,doorwidth=1.4,wheelbase=13.8,
            start='台北車站',door='bands')
def stripes(ink):
    return [(1.12,METAL),(1.389,ink),(1.422,SILVER),(1.465,ink),
            (2.858,METAL),(2.932,UPPER),(3.09,METAL)]

MODELS={
  'tyexp':dict(**COMMON,model='2000型 直达车',number='201',consist='HMMMT',
       bands=stripes(PURPLE),accent=PURPLE,seat='553775',dest='機場第二航廈',
       via=['新北產業園區','長庚醫院','機場第一航廈'],
       sources=[GUIDE,MODEL+'2000.html','https://www.tymetro.com.tw/tymetro-new/tw/_pages/checkin/'],
       note='紫色直达车，4 节旅客车配 1 节专用行李车。示例走台北车站至第二航厦。'),
  'tyloc':dict(**COMMON,model='1000型 普通车',number='101',consist='HMMT',
       bands=stripes(BLUE),accent=BLUE,seat='476eb1',dest='老街溪',
       via=['三重','新北產業園區','林口','機場第一航廈','機場第二航廈','高鐵桃園站','環北'],
       sources=[GUIDE,MODEL+'1000.html','https://www.tymetro.com.tw/tymetro-new/tw/_pages/service/FAQ.php?v=2'],
       note='蓝色普通车采用纵排客座和蓝紫双色带，途经机场的两个运营航站楼。')
}

def desk(key):return 1.48,0.

def decorate(m,key,s,a,b,cab):
    """Small bilingual service plaque, raised trim and lower steel pressings."""
    ex=key=='tyexp'
    mid=(a+b)/2
    band=PURPLE if ex else BLUE
    m.label(side(s,mid,1.264,1.53,.18,1.432),
            '直達車   EXPRESS' if ex else '普通車   COMMUTER',WHITE,band)
    for i in range(3):
        x=s*(.98+i*.1)
        y=1.246
        m.face([(s*1.435,y+v,mid-x-s*u) for u,v in
                [(-.114,.065),(-.052,.065),(.015,0),(-.052,-.065),(-.114,-.065),(-.048,0)]],WHITE,normal=(s,0,0))
    for h in [1.011,1.068,1.521,1.56]:
        stripe(m,s,a+.06,b-.06,h,h+.012,RIM,1.424)
        stripe(m,s,a+.06,b-.06,h+.012,h+.021,SILVER,1.425)
    for sign in (-1,1):
        z=mid+sign*.36
        stripe(m,s,z-.002,z+.002,1.575,1.868,RIM,1.426)
    m.label(side(s,mid,1.724,1.07,.14,1.429),'桃園捷運',TRIM,METAL)
    if b>0:
        m.label(side(s,mid-.97,1.718,.64,.10,1.429),'Taoyuan Metro',TRIM,METAL,font='din')

# The front panel is a doubly curved surface extended into the longitudinal
# body. t measures the developed half-girth of the cab, starting at the centre.
SIDE=fair([(0.,0.,0.),(.38,.38,.007),(.73,.73,.033),(.97,.97,.087),
            (1.10,1.092,.143),(1.22,1.202,.225),(1.36,1.30,.350),
            (1.49,1.365,.52),(1.63,1.397,.72),(1.825,1.416,.957),
            (2.,1.42,1.173),(2.31,1.42,1.56),(2.68,1.42,2.041),
            (3.03,1.42,2.49),(3.5,1.42,3.018)])
WIDTH=[(0.7,1.34),(.84,1.4),(.91,1.42),(3.09,1.42),(3.175,1.417),
       (3.322,1.38),(3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0.)]
RACK=fair([(.7,.197),(.91,.088),(1.21,.024),(1.46,0.),(1.72,.008),
           (1.88,.031),(2.22,.122),(2.65,.259),(2.943,.37),
           (3.09,.464),(3.23,.573),(3.36,.731),(3.54,1.047),(3.616,1.29)])
WIDTHS=[(t,w) for t,w,d in SIDE]
Z=[(t,d) for t,w,d in SIDE]

def front(m,key,root,end):
    ex=key=='tyexp'
    c=PURPLE if ex else BLUE
    u=MODELS[key]
    def pos(t,y,d=0):
        r=abs(t)
        w=interp(WIDTHS,r)*interp(WIDTH,y)/1.42
        z=interp(Z,r)
        rake=interp(RACK,y)
        z+=rake*max(0,1-(z/3.018)**.85)
        wrap=max(0,min(1,(r-.89)/.92))
        return ((w+d*wrap)*(-1 if t<0 else 1),y,end-.162-z+d*(1-wrap))
    frontwind=[(1.832,.71),(1.853,.854),(1.91,.94),(2.02,.989),
               (2.29,1.013),(2.64,1.031),(2.757,.994),(2.791,.945),(2.808,.86)]
    wind=Glazing(m,pos,[symmetrical(frontwind)],depth=.028,n=11)
    stations=[t for t,w,z in SIDE if t<1.801]+[1.83,2.01,2.21,2.53,2.72,3.06,3.5]
    levels=[.70,.814,.91,1.12,1.27,1.389,1.422,1.465,1.66,1.818,2.15,2.34,2.68,2.858,2.932,3.09,3.175,3.322,3.454,3.54,3.582,3.608,3.616]
    for s in [-1,1]:
        def surface(x,y,d):return pos(s*x,y,d)
        shield=Glazing(m,surface,[
            [(1.954,1.594,2.197),(2.012,1.52,2.304),(2.57,1.67,2.304),
             (2.716,1.755,2.284),(2.766,1.841,2.219)],
             quarter(2.935,2.343,.582,.87,.083)],normal=(s,0,.12),depth=.019,n=4)
        def facet(poly,tone,d=0,lined=False):
            lining='384856' if lined else None
            if min(x for x,y in poly)>=1.38:
                shield.plate(poly,tone,d,lining)
            else:
                wind.plate([(s*x,y) for x,y in poly],tone,d,lining)
        def ribbon(rows,tone,d,n=4):
            for (a,l,r),(b,j,k) in zip(rows,rows[1:]):
                for i in range(n):
                    facet([(l+(r-l)*i/n,a),(l+(r-l)*(i+1)/n,a),
                           (j+(k-j)*(i+1)/n,b),(j+(k-j)*i/n,b)],tone,d)
        for a,b in zip(stations,stations[1:]):
            for lo,hi in zip(levels,levels[1:]):
                mid=(lo+hi)*.5
                if mid<.91: tone='707983' if mid<.814 else '333e4a'
                elif mid>3.09: tone=c if a<1.80 and mid<3.45 else METAL if mid<3.54 else '9da9b4'
                elif a<1.63:tone=c
                else:tone=next(paint for top,paint in u['bands'] if top>=mid)
                poly=[(a,lo),(b,lo),(b,hi),(a,hi)]
                if lo>=3.09:
                    m.face([surface(x,y,0) for x,y in poly],tone,normal=(s*.44,.8,.44))
                else:facet(poly,tone,0,mid>=1.03)
        # Contrasting mask with restrained reveal around the heated glass.
        ribbon([(1.718,0,.69),(1.749,0,.894),(1.809,0,1.016),
                (1.932,0,1.119),(2.262,0,1.173),(2.663,0,1.191),
                (2.934,0,1.15),(3.04,0,1.092),(3.118,0,.94)],BLACK,.011,8)
        ribbon([(1.84,1.028,1.075),(1.951,1.122,1.17),
                (2.276,1.181,1.212),(2.625,1.189,1.201)],RIM,.025,1)
        ribbon([(1.818,1.39,1.89),(1.908,1.39,2.247),(2.035,1.39,2.367),
                (2.677,1.39,2.367),(2.823,1.39,2.30)],BLACK,.013,6)
        ribbon([(1.806,1.39,1.65),(1.94,1.36,1.66),(2.41,1.33,1.75),
                (2.758,1.35,1.91),(2.85,1.39,1.91)],c,.016,4)
        # Blue or violet fairing wrapping into the belt.
        ribbon([(1.121,1.44,2.294),(1.462,1.44,2.278),
                (1.723,1.44,2.029),(1.861,1.44,1.779)],c,.018)
        # Service livery differs at the headlight surround, as well as the belt.
        bezel=BLACK if ex else 'd9e4e7'
        ribbon([(1.165,.699,.872),(1.205,.625,1.055),(1.303,.618,1.138),
                (1.451,.664,1.187),(1.557,.794,1.184),(1.597,1.017,1.137)],bezel,.026)
        ribbon([(1.209,.737,.876),(1.251,.695,1.038),(1.315,.693,1.108),
                (1.436,.73,1.147),(1.521,.843,1.141),(1.559,1.024,1.094)],'243141',.035)
        optics(m,pos,s*.823,1.352,.112,.075)
        optics(m,pos,s*1.031,1.423,.068,.079,True)
        # Black window moulding and separate side cab door.
        ribbon([(1.825,2.66,3.246),(1.922,2.589,3.29),(2.727,2.589,3.29),
                (2.864,2.682,3.214)],TRIM,.013,3)
        for t in (2.483,3.382):
            m.rod(surface(t,.938,.011),surface(t,2.973,.011),.012,'434b50',n=6)
        for y in (.94,2.97):
            m.rod(surface(2.483,y,.011),surface(3.382,y,.011),.012,'434b50',n=6)
        m.box(s*1.420,1.549,root+.224,s*1.446,1.764,root+.322,'697685')
        m.box(s*1.449,1.656,root+.224,s*1.466,1.695,root+.395,SILVER+'@metal')
        m.label(side(s,root+.659,1.715,.401,.113,1.432),u['number'],TRIM,METAL,font='din')
        # Dual projecting windshield arms park below the driver's sightline.
        def blade(t1,y1,t2,y2,w,d):
            pts=[surface(t1+(t2-t1)*i/4,y1+(y2-y1)*i/4,d) for i in range(5)]
            for p,q in zip(pts,pts[1:]):m.rod(p,q,w,'131c28',n=6)
        blade(.792,1.745,.419,2.167,.011,.066)
        blade(.733,1.752,.392,2.143,.010,.065)
        blade(.601,1.953,.243,2.418,.018,.094)
        m.rod(surface(.399,2.182,.053),surface(.399,2.182,.091),.021,'303b42')
        m.rod(surface(.792,1.746,.025),surface(.792,1.746,.078),.026,'49575e')
        # Side camera, stainless tread and embossed under-nose vents.
        m.box(s*1.41,2.808,root+.453,s*1.462,2.912,root+.615,'303b42')
        m.disc((s*1.437,2.857,root+.616),(0,0,1),.024,BLACK)
        m.disc((s*1.437,2.857,root+.618),(0,0,1),.015,'7dabc8')
        m.box(s*1.258,.69,root+.122,s*1.452,.73,root+1.14,'83929f@metal')
        for j in range(4):
            h=.949+.037*j
            ribbon([(h,.69,1.138),(h+.018,.69,1.138)],'213445',.014)
        m.box(.346*s,.419,end-1.012,s*1.204,.811,end-.493,'3f4b52')
        m.box(.394*s,.452,end-.495,s*1.13,.706,end-.473,'202930')
        for j in range(9):
            x=.413+j*.08
            m.box(x*s,.453,end-.476,(x+.029)*s,.71,end-.453,'73818c')
        # Driver's console deck returns to the glazing.
        for i in range(8):
            x=i*.135;X=x+.135
            m.face([(x*s,1.641,root+1.788),(X*s,1.641,root+1.788),surface(X,1.721,-.048),surface(x,1.721,-.048)],
                   '2c3844@leather','interior',(0,1,0))
            m.face([(x*s,3.146,root+1.84),(X*s,3.146,root+1.84),surface(X,3.1,-.048),surface(x,3.1,-.048)],
                   '596676','interior',(0,-1,0))
        for i in range(4):
            z=root+2.543+.041*i
            m.box(s*.225,1.723,z,s*.767,1.738,z+.02,BLACK,'interior')
    overhead(m,root,1.84,c)
    footwell(m,root,root+1.789,1.08,1.642)
    def badge(x,y,w,h,txt,col,bg,depth,g='body',font='bold'):
        m.label([pos(x+a*w/2,y+b*h/2,depth) for a,b in [(-1,1),(-1,-1),(1,-1),(1,1)]],txt,col,bg,g,font)
    badge(0,2.948,1.262,.191,'直達車   EXPRESS' if ex else '普通車   COMMUTER','ffd45f',BLACK,.067,'light')
    badge(.0,1.474,.795,.171,'桃園捷運',WHITE,c,.035)
    badge(.0,1.299,.662,.089,'Taoyuan Metro',WHITE,c,.032,font='din')
    badge(-.827,2.958,.302,.126,u['number'],'ee6147',TRIM,.034,'light','din')
    # Pilot, central automatic coupler and capped air connectors.
    m.box(-.711,.526,end-1.38,.711,.916,end-.855,TRIM)
    m.box(-.476,.486,end-.856,.476,.811,end-.549,'425461')
    m.rod((0,.603,end-1.16),(0,.603,end-.183),.116,'67757d',n=12)
    m.box(-.269,.497,end-.291,.269,.741,end-.038,'27323c')
    m.box(-.151,.735,end-.181,.151,.782,end-.056,RIM)
    for s in (-1,1):
        m.disc((.114*s,.61,end-.034),(0,0,1),.078,'9eacb2')
        m.disc((.114*s,.61,end-.026),(0,0,1),.051,BLACK)
        m.rod((.437*s,.666,end-.535),(.265*s,.557,end-.241),.031,'56616c')
