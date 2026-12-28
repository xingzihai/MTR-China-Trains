"""Two single-truck Hong Kong tramcars. Upper decks are visual interiors.
The deck and truck clearances are enlarged to suit MTR's platform geometry.
"""
from coaches import side, stripe
from vintage import _fillet, _mirror, _lens, GRAIN

GREEN='116042'
RED='a22630'
GILT='f5c467'
WHITE='fcf9e6'
INK='182326'
BRASS='c09b55'
DARK='303637'
STEEL='848a87'
OAK='865330'
CAR='f4e9c2'
GLASS='25465157'
HKT='https://www.hktramways.com/tc/'
TD='https://www.td.gov.hk/mini_site/atd/2026/tc/section5-12.html'
FLEET='https://hongkong.tramwayinfo.com/HongKongTrams.pdf#page=9'

def _tram(length,colour):
    red=colour==RED
    return dict(city='香港',kind='heritage',head=length,mid=length,doors=2,headDoors=2,
                nose=1.155,doorwidth=1.07,consist='R',accent=colour,door='bands',
                bands=[(1.044,colour),(1.067,GILT if red else 'a7c7aa'),(1.772,colour),
                       (1.814,GILT if red else 'bdd7bc'),(2.825,colour),
                       (2.846,GILT if red else '91ac91'),(3.09,colour)],
                seat='long',seatcolor='885331' if not red else '802727',
                pole=BRASS,noNumber=True)

MODELS={
    'hkt':dict(_tram(8.90,GREEN),line='港島電車',model='叮叮車 · 第五代 120 號',
          number='120',start='上環（西港城）',dest='筲箕灣',
          via=['畢打街','軍器廠街','杜老誌道','百德新街','炮台山','太古城道'],
          note='以 120 号保留的战后样式为原型。深绿双层车身，滚轴方向牌、阶梯车号与上层藤面木椅。游戏内仅下层可乘坐。',
          sources=[HKT+'our-story',TD,'https://hktramways.com/images/googleMap/HK-tram-route-map-EB.pdf',FLEET]),
    'hkt2':dict(_tram(9.14,RED),line='古典派對電車',model='半開篷雙層電車 128 號',
          number='128',start='屈地街電車廠',dest='屈地街',
          via=['上環','中環','灣仔','北角','跑馬地','銅鑼灣'],
          note='红金配色的包租电车，上层设半露天观景台、黄铜花栏及沙发。沿途地点为包车行程示意。游戏内仅下层可乘坐。',
          sources=[HKT+'book-your-party-tram',HKT+'our-story',TD,'https://v.china.com.cn/2022-07/01/content_78298593.htm'])
}

def _panel(s,z,x,y,w,h):
    return [(s*(x+v*w/2),y+t*h/2,s*z) for v,t in ((-1,1),(-1,-1),(1,-1),(1,1))]

def desk(key):
    return .54,0.

# Folded sheet corner with tangency to the side wall and flat wooden sashes.
def _curve(t,n=6):
    turn=[]
    for j in range(n+1):
        v=j/n
        u=1-v
        turn.append((1.42-.176*u*u,t-.322*u*u-.733*u*v-.607*v*v))
    right=[(.637,t-.168),*turn]
    return [(-x,z) for x,z in reversed(right)]+right

def _wrap(m,s,t,bot,top,c,amount=0,g='body'):
    p=_curve(t)
    d=-1 if g=='interior' else 1
    for (x,z),(X,Z) in zip(p,p[1:]):
        a,b=(s*(x+x*amount*.31),s*(z+amount)),(s*(X+X*amount*.31),s*(Z+amount))
        m.face([(a[0],bot,a[1]),(a[0],top,a[1]),(b[0],top,b[1]),(b[0],bot,b[1])],c,g,(s*d*(z-Z),0,s*d*(X-x)))

def _panes(m,s,t,y,Y,trim,upper=False):
    p=_curve(t)
    for j,((x,z),(X,Z)) in enumerate(zip(p,p[1:])):
        # Both surfaces are transparent so the upper seats are visible through the car.
        panel=[(s*x,y,s*z),(s*x,Y,s*z),(s*X,Y,s*Z),(s*X,y,s*Z)]
        normal=(s*(z-Z),0,s*(X-x))
        for d in (-1,1):
            pane=panel if d==1 else [(u*.997,v,w-.004*s) for u,v,w in panel]
            m.face(pane,GLASS if d==1 else '5c9da924','glass',tuple(d*i for i in normal))
        if upper:
            a=(s*x,Y-.204,s*z)
            b=(s*X,Y-.204,s*Z)
            m.rod(a,b,.022,trim,n=5)
    for x,z in _curve(t,2):
        m.rod((s*x,y-.018,s*z),(s*x,Y+.018,s*z),.039,trim,n=6)
    if upper:
        m.box(-.03,y,s*(t-.204),.03,Y,s*(t-.146),trim)

def _plate(m,s,t,red):
    """Roll-sign and carriage number on the belt between decks."""
    q=t-.15
    trim=BRASS if red else 'aec1aa'
    m.box(-.755,2.899,s*(q-.105),.755,3.304,s*(q+.019),trim)
    m.box(-.716,2.919,s*(q-.077),.716,3.284,s*(q+.04),INK)
    chinese,english=('私人包車','PRIVATE HIRE') if red else ('筲 箕 灣','SHAU KEI WAN')
    m.label(_panel(s,q+.045,0,3.165,.884,.198),chinese,WHITE,INK,'light','serif')
    m.label(_panel(s,q+.046,0,2.996,.91,.103),english,WHITE,INK,'light','din')
    for x in (-.655,.655):
        m.disc((x,3.10,s*(q+.047)),(0,0,s),.023,STEEL,n=6)
    m.label(_panel(s,t-.151,0,3.614,.804,.355),'128' if red else '120',
            GILT if red else WHITE,RED if red else GREEN,font='serif' if red else 'din')

def front(m,key,b,tip):
    red=key=='hkt2'
    colour=RED if red else GREEN
    trim=BRASS if red else '95ba98'
    glassrim='a17639' if red else '34473b'
    t=tip
    c=t-.607
    for sign in (-1,1):
        x=sign*1.42
        for y,Y,fill in ((.526,.836,INK),(.836,1.877,colour),(2.812,3.165,colour)):
            m.box(sign*1.37,y,b,x,Y,c,fill)
        m.face(side(sign,(b+c)/2,2.344,c-b,.942,1.414),GLASS,'glass')
        m.face(side(-sign,(b+c)/2,2.344,c-b,.942,-1.409),'86bada24','glass')
        # Leather-padded armrest and a little brass finger pull.
        m.box(sign*1.305,1.819,b+.012,sign*1.381,1.888,c,'282828@leather','interior')
        m.rod((sign*1.344,1.924,b+.158),(sign*1.344,1.924,b+.307),.012,BRASS,'interior',7)
        for zp in (.158,.307):
            m.rod((sign*1.344,1.924,b+zp),(sign*1.344,1.884,b+zp),.011,BRASS,'interior',6)
        m.box(sign*1.372,1.865,b,x,2.845,b+.06,glassrim)
        for y,Y in ((1.772,1.812),(2.82,2.849),(.884,.924)):
            stripe(m,sign,b,c,y,Y,trim,1.432)
    for y,Y,fill,off in ((.51,.829,'242826',-.013),(.829,1.874,colour,0),
                (2.815,3.165,colour,0),(.849,.923,DARK,.058),(.882,.9,'c9c4ae',.061),
                (1.769,1.813,trim,.012),(1.824,1.865,glassrim,.017),
                (2.78,2.821,glassrim,.013),(2.826,2.848,trim,.019)):
        _wrap(m,1,t,y,Y,fill,off)
    _panes(m,1,t,1.851,2.797,glassrim)
    # Varnished wainscot and thin brass edging continue around the driver's bay.
    for y,Y,finish,depth in [(1.,1.765,GRAIN,-.047),(1.765,1.801,BRASS,-.052),
                    (1.801,1.876,GRAIN,-.054),(2.801,2.869,'744728',-.046),
                    (2.869,3.15,'ceac75',-.04)]:
        _wrap(m,1,t,y,Y,finish,depth,'interior')
    for x,z in _curve(t,2):
        X=x*.982
        Z=z-.034
        m.rod((X,1.847,Z),(X,2.822,Z),.021,OAK,'interior',7)
        for h in (1.921,2.729):
            m.disc((X,h,Z-.022),(0,0,-1),.011,BRASS,'interior',7)
    # Handrails, rivets and recessed panel seams on the angled returns.
    for j in (-1,1):
        for x in (.659,1.176):
            z=t-.168-.254*(x-.637)
            m.rod((j*x,.925,z),(j*x,1.766,z),.007,glassrim,n=6)
            for h in (1.004,1.208,1.413,1.616,1.718):
                m.disc((j*x,h,z+.009),(j*.254,0,1),.014,trim,n=8)
        for x,X,y in ((.711,1.108,1.686),(.711,1.108,1.102)):
            def pos(k,h):
                return (j*k,h,t-.155-.254*(k-.637))
            m.rod(pos(x,y),pos(X,y),.012,trim,n=6)
            for k in (x,X):
                m.disc(pos(k,y),(j*.254,0,1),.028,trim,n=9)

    # Planked pilot, brake shoes, bumper rubbing strip.
    for j in range(3):
        _wrap(m,1,t,.51+j*.098,.544+j*.098,STEEL,.003)
    for x in (-.514,.514):
        m.box(x-.033,.52,t-.181,x+.033,.87,t-.151,DARK)
    m.box(-.342,.656,t-.156,.342,.926,t-.035,INK)
    m.box(-.161,.687,t-.033,.161,.811,t-.016,'727875')
    # Walkable floor and a softly lit timber ceiling. The shared driving desk
    # and hand wheel are placed independently at the centre of the bay.
    contour=[(-1.42,b),*_curve(t),(1.42,b)]
    for y,normal,finish in ((.997,1,GRAIN),(3.138,-1,'e3c899')):
        for (x,z),(X,Z) in zip(contour,contour[1:]):
            m.face([(0,y,b),(x,y,z),(X,y,Z)],finish,'interior',(0,normal,0))
    for j in (-1,1):
        m.rod((j*.942,3.135,b+.292),(j*.942,3.074,b+.292),.124,OAK,'interior',14)
        m.rod((j*.942,3.071,b+.292),(j*.942,3.049,b+.292),.102,'ffe7a4','light',14)
    # White central lamp, marker lamps, asymmetric wiper with a brass spindle.
    _lens(m,0,1.39,t-.17,.209,'headlight')
    m.rod((.287,1.865,t-.144),(-.262,2.444,t-.125),.012,INK,n=7)
    m.rod((-.232,2.104,t-.106),(-.318,2.668,t-.106),.018,INK,n=7)
    m.rod((.287,1.865,t-.165),(.287,1.865,t-.104),.04,glassrim,n=14)
    for x,y in ((.287,1.865),(-.279,2.444)):
        m.disc((x,y,t-.084),(0,0,1),.021,BRASS,n=9)
        m.disc((x,y,t-.081),(0,0,1),.01,INK,n=6)
    for j in (-1,1):
        _lens(m,j*.489,1.547,t-.17,.084,'taillight')
        m.rod((j*1.224,2.692,t-.333),(j*1.428,2.747,t-.283),.021,INK,n=6)
        m.rod((j*1.428,2.747,t-.283),(j*1.428,2.623,t-.286),.021,INK,n=6)
        _mirror(m,j,1.428,2.57,t-.286,red)
        m.disc((j*.439,1.195,t-.164),(0,0,1),.083,BRASS,n=18)
        m.disc((j*.439,1.195,t-.16),(0,0,1),.068,'fab440','light')
    if red:
        for y in (1.034,1.642):
            _wrap(m,1,t,y,y+.023,GILT,.009)

def decorate(m,key,s,lo,hi,cab):
    if hi-lo<1.527:return
    red=key=='hkt2'
    z=(lo+hi)*.5
    w=min(hi-lo-.22,2.674)
    if w<1:return
    for y in (1.11,1.711):
        stripe(m,s,lo+.075,hi-.075,y,y+.019,GILT if red else '659477',1.431)
    # A painted winged roundel on the lower deck complements the main nameboard.
    colour=RED if red else GREEN
    gold=GILT if red else CAR
    for k,col in enumerate((gold,colour,gold,colour)):
        m.disc((s*(1.426+.002*k),1.421,z),(s,0,0),(.254,.236,.211,.194)[k],col,n=20)
    m.label(side(s,z,1.421,.304,.144,1.434),MODELS[key]['number'],gold,colour,font='serif')
    for sn in (-1,1):
        for j in range(3):
            r=z+sn*(.286-.018*abs(1-j))
            q=z+sn*w*(.282+.036*j)
            y=1.329+j*.081
            stripe(m,s,min(r,q),max(r,q),y,y+.032,gold,1.43)
        m.disc((s*1.429,1.421,z+sn*w*.439),(s,0,0),.064,BRASS,n=8)
        m.disc((s*1.432,1.421,z+sn*w*.439),(s,0,0),.039,WHITE,n=8)
    # Removable wooden sash frames on lower deck.
    for j in range(1,round((hi-lo)/.755)):
        a=lo+j*(hi-lo)/round((hi-lo)/.755)
        m.box(1.416*s,1.874,a-.019,1.432*s,2.784,a+.019,BRASS if red else GREEN)
    stripe(m,s,lo+.096,hi-.096,2.465,2.498,BRASS if red else '7a9382',1.433)

def _roof(m,x,A,B,c):
    # Half ellipse crown, clerestory fascia and gutters.
    curve=[(-x,5.105),(-x+.034,5.188),(-x+.161,5.27),(-x+.468,5.341),
           (-.526,5.39),(0,5.41),(.526,5.39),(x-.468,5.341),(x-.161,5.27),(x-.034,5.188),(x,5.105)]
    curve=list(_fillet(curve,3))
    for (r,y),(s,Y) in zip(curve,curve[1:]):
        m.face([(r,y,A),(s,Y,A),(s,Y,B),(r,y,B)],c,'body',(0,1,0))
    for z,d in ((A,-1),(B,1)):
        m.face([(a,b,z) for a,b in curve],c,'body',(0,0,d))
    m.box(-x,5.064,A,x,5.11,B,'d7cbab')
    for s in (-1,1):
        m.box(s*(x-.036),5.024,A,s*(x+.016),5.123,B,'726756')
        m.box(s*.498,5.045,A+.147,s*.592,5.073,B-.147,'fff1c4','light')

def _seats(m,t):
    # Two seats on the nearside, a single seat on the offside.
    for j in range(-4,5):
        z=.746*j
        for x,X in ((-1.311,-.268),(.763,1.313)):
            m.box(x,3.663,z-.215,X,3.721,z+.233,OAK,'interior')
            m.box(x+.033,3.721,z-.182,X-.035,3.736,z+.208,'dfb774@fabric','interior')
            for k in range(3):
                y=3.767+.127*k
                m.box(x,y,z-.225,X,y+.095,z-.184,GRAIN,'interior')
            m.box(X-.048,3.346,z-.215,X,4.126,z-.17,'523b2b','interior')
            m.box(x,3.232,z-.215,x+.048,4.126,z-.17,'523b2b','interior')
            m.rod((X-.051,4.127,z-.194),(x+.047,4.127,z-.194),.025,BRASS,n=5)
    for s in (-1,1):
        m.box(-1.305,3.669,s*(t-.839),1.305,3.732,s*(t-.447),GRAIN,'interior')
        m.box(-1.24,3.724,s*(t-.48),1.24,4.029,s*(t-.427),'a8754d','interior')

def _balcony(m,t):
    # Open observation terrace and low lounge sofas.
    for z in (-2.714,2.716):
        m.rod((.0,3.244,z),(.0,3.876,z),.044,BRASS)
        m.rod((.0,3.844,z),(.0,3.912,z),.304,'834628',n=12)
    for s in (-1,1):
        m.box(1.285*s,3.269,-t+.642,.66*s,3.679,t-.66,'71342a','interior')
        m.box(1.288*s,3.638,-t+.647,.636*s,3.727,t-.66,'dbad6b','interior')
        m.box(1.286*s,3.696,-t+.666,1.145*s,4.007,t-.67,'ac6551@leather','interior')
        for k in range(-5,6):
            m.box(.664*s,3.711,.648*k-.306,1.139*s,3.754,.648*k+.306,'e8c995@leather','interior')
        # Side rail with diamond-shaped brass tracery.
        for end in (-1,1):
            inner=1.713
            outer=t-.607
            step=(outer-inner)/5
            m.rod((1.405*s,4.284,end*inner),(1.405*s,4.284,end*outer),.037,BRASS,n=6)
            for j in range(5):
                a=end*(inner+j*step)
                b=end*(inner+(j+1)*step)
                for h,H in ((3.899,4.257),(4.257,3.899)):
                    m.rod((1.405*s,h,a),(1.405*s,H,b),.018,GILT,n=5)
                m.rod((1.405*s,3.893,b),(1.405*s,4.276,b),.021,BRASS,n=5)
        p=_curve(t,2)
        for (x,z),(X,Z) in zip(p,p[1:]):
            m.rod((x,4.284,s*z),(X,4.284,s*Z),.039,BRASS,n=6)
            m.rod((x,3.873,s*z),(x,4.285,s*z),.032,GILT,n=6)
            for a,b in ((3.886,4.279),(4.279,3.886)):
                m.rod((x,a,s*z),(X,b,s*Z),.016,GILT,n=4)
        # Brass-framed glazed screen on each side of the covered saloon.
        m.box(-1.421,4.91,s*1.70,1.421,5.12,s*1.781,RED)
        for x in (-1.36,-.553,.553,1.36):
            m.box(x-.033,3.87,s*1.70,x+.033,5.08,s*1.777,BRASS)
        for x in (-1,1):
            m.box(.561*x,3.875,s*1.713,1.347*x,4.91,s*1.718,GLASS,'glass')
        for j in range(-4,5):
            m.disc((.286*j,5.016,s*1.786),(0,0,s),.047,'ffe7aa','light',n=6)

def upper(m,key,u,a,b,zs,dw):
    t=u['head']/2
    red=key=='hkt2'
    c=u['accent']
    edge=t-.607
    stop=1.713 if red else edge
    trim=BRASS if red else '98b8a0'
    m.box(-1.414,3.144,-edge,1.414,3.249,edge,'644637')
    for s in (-1,1):
        p=_curve(t)
        for y,d in ((3.144,-1),(3.249,1)):
            m.face([(x,y,s*z) for x,z in p],OAK,'interior',(0,d,0))
        # Upper sill and three-faced observation bay.
        m.box(s*1.36,3.09,-edge,s*1.42,3.886,edge,c)
        _wrap(m,s,t,3.165,3.886,c)
        _wrap(m,s,t,3.817,3.872,trim,.014)
        _plate(m,s,t,red)
        if not red:
            _panes(m,s,t,3.86,4.93,GREEN,True)
            _wrap(m,s,t,4.926,5.113,c)
            _wrap(m,s,t,5.007,5.046,'98b8a0',.009)
        else:
            _wrap(m,s,t,3.432,3.452,GILT,.009)
        m.box(s*1.36,4.921,-stop,s*1.42,5.111,stop,c)
        for y,Y in ((3.112,3.146),(3.8,3.849),(4.966,5.011)):
            k=stop if y>4 else edge
            stripe(m,s,-k,k,y,Y,trim,1.426)
        for i in range(3):
            z=s*(edge-.35-.254*i)
            m.label(side(s,z,3.652-i*.168,.211,.249,1.429),u['number'][i],GILT if red else WHITE,c,font='serif')
        m.label(side(s,0,3.549,2.17,.24,1.427),'香 港 電 車',GILT if red else WHITE,c,font='serif')
        m.label(side(s,0,3.263,3.446,.175,1.427),'ESTABLISHED IN 1904' if red else 'HONG KONG TRAMWAYS',CAR,c,font='serif')
        for z in (-2.092,2.092):
            m.disc((s*1.429,3.45,z),(s,0,0),.133,trim,n=10)
            m.disc((s*1.431,3.45,z),(s,0,0),.104,c,n=10)
            m.disc((s*1.433,3.45,z),(s,0,0),.063,CAR,n=6)
        count=4 if red else 10
        for j in range(count):
            lo=(2*j/count-1)*stop
            hi=(2*(j+1)/count-1)*stop
            m.box(s*1.358,3.851,lo-.032,s*1.417,4.945,lo+.032,BRASS if red else c)
            m.box(s*1.369,3.87,hi-.034,s*1.412,4.939,hi+.034,c)
            m.face(side(s,(lo+hi)/2,4.398,hi-lo-.038,1.046,1.402),GLASS,'glass')
            m.face(side(-s,(lo+hi)/2,4.398,hi-lo-.038,1.046,-1.389),'93b7b833','glass')
            m.box(s*1.375,4.667,lo,s*1.421,4.715,hi,trim)
            if red:
                m.disc((s*1.43,4.989,(lo+hi)/2),(s,0,0),.045,'fff0bd','light',n=6)
        if not red:
            m.rod((s*1.301,4.15,-edge),(s*1.301,4.15,edge),.021,BRASS,n=6)
    if red:
        _balcony(m,t)
        _roof(m,1.444,-1.823,1.823,'633c34')
    else:
        _seats(m,t)
        _roof(m,1.444,-t+.104,t-.104,'bcb8a3')
    # Roof-mounted fleet number, ventilator grille and sprung trolley pole.
    q=1.215 if red else t-.791
    for s in (-1,1):
        m.box(-.422,5.35,s*(q-.254),.422,5.733,s*(q+.234),INK)
        m.label(_panel(s,q+.239,0,5.557,.677,.286),u['number'],WHITE,INK,font='din')
        for x in (-1,1):
            m.label(side(x,s*q,5.55,.405,.231,.429),u['number'],WHITE,INK,font='din')
        m.box(-.32,5.376,s*.311,.32,5.426,s*.582,DARK)
        for i in range(4):
            m.box(-.302,5.422,s*(.32+i*.068),.302,5.461,s*(.36+i*.068),STEEL)
    m.box(-.297,5.375,-.283,.297,5.474,.323,DARK)
    m.rod((0,5.465,0),(0,5.613,0),.145,INK,n=10)
    m.rod((0,5.58,.115),(0,6.247,-4.13),.043,INK)
    m.rod((0,5.584,.093),(0,5.866,-1.711),.056,STEEL)
    for x in (-.155,.155):
        m.rod((x,5.476,.296),(0,5.755,-.996),.032,BRASS,n=6)
    m.rod((-.076,6.237,-4.13),(.076,6.237,-4.13),.073,DARK,n=10)
    m.rod((0,6.20,-4.121),(0,5.046,-t+.111),.012,'524832',n=5)
