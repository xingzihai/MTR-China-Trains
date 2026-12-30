"""North and south high-capacity networks, 750 V DC third rail.
Original sculpted noses in metres, using the project's own cab fittings.
"""
from coaches import side, stripe
from shanghai import (_cutouts, _gasket, _side_glass, _fitout, _corners,
                      at, ROOF, patch, slab, lettering, coupling, wiper)

SIL='c3ccd0'
BLUE='1551a4'
GRN='10a16c'
INK='111d28'
DARK='23313c'
STEEL='7d8d99'
LIME='88c142'
WHITE='eff2f2'
MAP='https://web.metro.taipei/QRCode/TaipeiMetroGuides/TaipeiMetroGuide_Readability.pdf'
MODELS={
 'tp301':dict(city='台北',line='淡水信义',model='C301',train='高运量',doors=4,
   head=23.5,mid=23.5,wheelbase=16.5,nose=2.78,doorwidth=1.4,
   bands=[(1.487,SIL),(1.737,BLUE),(3.09,SIL)],door='bands',accent='cf243b',seat='38abb0',
   number='1019',dest='淡水',start='象山',via=['台北101/世貿','大安','台北車站','士林','北投','紅樹林'],
   consist='HMMMMT',note='三折面银色车头、蓝色单腰带与中央疏散门',
   sources=[MAP,'https://2427junction.com/taiwantaipeic301.html','https://docs.rhsu.cc/zh/cool-stuff/taipei-metro/heavy/c301']),
 'tp381':dict(city='台北',line='松山新店',model='C381',train='高运量',doors=4,
   head=23.71,mid=23.5,wheelbase=16.5,nose=3.125,doorwidth=1.4,
   bands=[(1.385,SIL),(1.439,BLUE),(1.489,SIL),(1.748,BLUE),(3.09,SIL)],
   door='bands',accent='008755',seat='4eaabd',number='1535',dest='新店',start='松山',
   via=['台北小巨蛋','南京復興','中山','西門','中正紀念堂','公館','大坪林'],consist='HMMMMT',
   note='蓝色宽窄双带、曲面风挡与绿色眉灯',
   sources=[MAP,'https://2427junction.com/taiwantaipeic381.html','https://zh.wikipedia.org/wiki/台北捷運381型電聯車']),
 'khred':dict(city='高雄',line='红',model='西门子 Siemens',train='高运量',doors=4,
   head=21.9,mid=21.6,wheelbase=14.7,nose=2.86,doorwidth=1.4,
   bands=[(1.382,SIL),(1.434,LIME),(1.745,GRN),(2.91,SIL),(3.004,GRN),(3.09,SIL)],
   door='bands',accent='dc233a',seat='85b454',number='1101',dest='小港',start='岡山車站',
   via=['橋頭火車站','世運','左營','高雄車站','美麗島','高雄國際機場'],consist='HMT',
   note='绿白色系、弧面灯舱与三节编组',
   sources=['https://www.krtc.com.tw/Service/faq_more?id=3431e868fa1c4bd08433b1a2749dfb5c',
            'https://www.travel-taiwan-rail.idv.tw/MRT/train/02KRT_train.htm',
            'https://www.krtc.com.tw/Guide/station_info?n=RK1'])
}
def desk(key):
    return (1.29 if key=='tp301' else 1.39, -.631)

def decorate(m,key,s,lo,hi,cab):
    center=(lo+hi)/2
    # Raised longitudinal steel returns below the side band.
    for j in range(4):
        stripe(m,s,lo+.008,hi-.008,1.022+.05*j,1.035+.05*j,'9daab0',1.422)
        stripe(m,s,lo+.008,hi-.008,1.035+.05*j,1.042+.05*j,'d2dbde',1.422)
    if abs(center)<3.25:
        line='高雄捷運' if key=='khred' else '臺北捷運'
        m.label(side(s,center,1.278,.705,.123,1.428),line,'304c5e',SIL)
        m.label(side(-s,center,2.979,1.49,.137,-1.293),'請勿倚靠車門','224565','eeeeed','interior')
    if center>2.7:
        m.label(side(s,center+.83*s,2.966,.692,.129,1.428),{'tp301':'C301','tp381':'C381','khred':'KRTC'}[key],'ff7751',INK,'light')

def door_art(m,key,s,center,h,x,g):
    m.face(side(s,center,1.303,.167,.047,x),'a3afb4',g)

def profile(key,end):
    shape={
        'tp301':[(.66,.524),(.99,.522),(1.64,.522),(3.11,.571),(3.34,.60),(3.525,.75),(3.616,1.12)],
        'tp381':[(.41,.61),(.87,.47),(1.35,.416),(1.78,.445),(2.94,.69),(3.22,.78),(3.46,1.035),(3.616,1.52)],
        'khred':[(.58,.631),(.83,.542),(1.22,.448),(1.663,.453),(2.976,.589),(3.28,.693),(3.478,.895),(3.616,1.22)]
    }[key]
    def f(x,y,d=0):
        v=abs(x)
        if key=='tp301':bow=.126*max(0,v-.393)+max(0,v-1.30)**2*6
        elif key=='tp381':bow=.076*v*v+.206*(v/1.42)**6+.13*max(0,(v-1.245)/.175)**2
        else:bow=.036*v*v+.184*(v/1.42)**8+.107*max(0,(v-1.25)/.17)**2
        return x,y,end-at(shape,y)-bow+d
    return f

def shell(m,key,root,f):
    u=MODELS[key]
    deep=key=='tp381'
    low=.39 if deep else .56 if key=='khred' else .653
    bands=u['bands']
    ys=sorted(set([low,.787,.91,1.,1.19,1.29,1.366,1.63,1.79,1.95,2.18,2.45,2.67,2.89,3.08,3.24,3.392,3.50,3.562,3.599,3.613]+[y for y,w in ROOF]+[y for y,c in bands]))
    cols=[0,.203,.348,.393,.542,.721,.944,1.066,1.137,1.21,1.248,1.278,1.30,1.324,1.35,1.37,1.387,1.405,1.42]
    for s in (-1,1):
        for y,Y in zip(ys,ys[1:]):
            w,W=at(ROOF,y),at(ROOF,Y)
            sidecol=next((c for h,c in bands if h>=Y),SIL)
            if y<.91:sidecol='97a4a9' if deep else DARK
            for x,X in zip(cols,cols[1:]):
                if x>=w:break
                if Y<=.787 and X<=.721:continue
                facecol=SIL if y>=.91 else sidecol
                if deep and y>=1.19 and Y<=3.392 and X<=1.248:facecol=INK
                if key=='khred':
                    facecol=GRN if .91<=y and Y<=3.392 else sidecol
                    if 1.79<=y and Y<=3.24 and X<=1.21:facecol=INK
                points=[(s*min(x,w),y),(s*min(X,w),y),(s*min(X,W),Y),(s*min(x,W),Y)]
                patch(m,f,points,0,facecol)
                if 1<=y<3.175:m.face([f(x0,h,-.073) for x0,h in points],'4c606c' if y>=1.79 else 'adbbc6','interior',(0,0,-1))
            p,q=f(s*w,y),f(s*W,Y)
            rear=lambda h: root+max(0,min(1,(.91-h)/.28))*1.27
            m.face([p,q,(s*W,Y,rear(Y)),(s*w,y,rear(y))],sidecol,normal=(s,1,0))
            if 1<=y<3.175:m.face([(p[0]-.073*s,y,p[2]-.02),(q[0]-.073*s,Y,q[2]-.02),(s*(W-.073),Y,root),(s*(w-.073),y,root)],'8494a1','interior',(-s,0,0))
            if Y<=.787:
                m.face([f(.721*s,y),f(.721*s,Y),(.721*s,Y,root+1.27),(.721*s,y,root+1.27)],DARK,normal=(-s,0,0))
        m.face([f(s*.721,low),f(s*1.42,low),(s*1.42,low,root+1.27),(s*.721,low,root+1.27)],DARK,normal=(0,-1,0))

def sides(m,key,root,s):
    z=root+.897
    m.box(1.416*s,1.0,z-.52,1.427*s,3.046,z+.52,INK)
    m.box(1.426*s,1.018,z-.502,1.431*s,3.025,z+.502,SIL)
    y=.91
    for h,c in MODELS[key]['bands']:
        if c!=SIL:stripe(m,s,z-.502,z+.502,y,h,c,1.434)
        y=h
    m.box(1.429*s,1.206,z-.41,1.445*s,1.355,z-.345,'29363d')
    m.box(1.434*s,1.227,z-.42,1.454*s,1.257,z-.234,STEEL)
    m.box(1.421*s,.884,z-.531,1.449*s,.953,z+.548,STEEL)
    for y in (1.159,1.864,2.868):
        m.rod((1.445*s,y,z+.518),(1.445*s,y+.091,z+.518),.014,'8a9499@metal',n=6)
    if key=='khred':
        m.face([(s*1.423,h,root+i) for i,h in [(1.43,1.434),(1.43,1.745),(1.902,2.91),(1.902,1.434)]],GRN,normal=(s,0,0))

def lamp(m,f,s,x,y,r,kind):
    n=(s*.204,.08,1.)
    for rad,tint,d,g in [(1.24,'384247',.043,'body'),(1.13,'aab8c4',.051,'body'),(.98,'10141a',.054,'body'),(.8,'e33838' if kind=='taillight' else 'e3e5da',.058,'body'),(.69,'fa1f29' if kind=='taillight' else 'fff9ce',.063,kind)]:
        m.disc(f(s*x,y,d),n,r*rad,tint,g,n=14)

def facade(m,key,f,s):
    # Widen the dark band at the cheeks on the later series and fit separate lamp cups.
    if key=='tp301':
        slab(m,f,s*.811,2.38,.91,1.19,.01,INK,r=.072)
        slab(m,f,s*.862,1.407,.691,.319,.026,DARK,r=.046)
        slab(m,f,s*.862,1.407,.659,.282,.032,INK,r=.04)
        lamp(m,f,s,.963,1.411,.103,'headlight')
        lamp(m,f,s,.701,1.411,.06,'taillight')
        for j in range(3):slab(m,f,s*.897,1.138-j*.043,.522,.026,.02,STEEL,r=.009)
        slab(m,f,s*.79,3.15,.164,.133,.014,STEEL)
        slab(m,f,s*.79,3.15,.131,.093,.021,'496764')
    elif key=='tp381':
        X=[.33,.54,.73,.85,.94,1.055,1.16,1.217,1.252]
        Y=[1.187,1.189,1.196,1.212,1.245,1.306,1.407,1.55,1.729]
        for x,y,U,V in zip(X,Y,X[1:],Y[1:]):
            patch(m,f,[(s*x,1.17),(s*U,1.17),(s*U,V),(s*x,y)],.013,SIL)
            patch(m,f,[(s*x,y),(s*U,V),(s*U,V+.047),(s*x,y+.047)],.018,BLUE)
        slab(m,f,s*.825,1.557,.67,.395,.021,'283748',r=.112)
        lamp(m,f,s,.933,1.56,.116,'headlight')
        lamp(m,f,s,.682,1.523,.067,'taillight')
        slab(m,f,s*.841,3.144,.373,.067,.037,'71f081','light',r=.025)
        for j in range(4):slab(m,f,s*.997,.55+j*.053,.39,.026,.037,DARK)
        for j in range(3):slab(m,f,s*1.04,1.488+j*.058,.09,.017,.082,'e4e9ef','headlight')
    else:
        for x,X in zip([.32,.52,.69,.86,1.,1.11,1.19,1.26,1.31],[.52,.69,.86,1.,1.11,1.19,1.26,1.31,1.37]):
            y=lambda t:1.13+.44*(t/1.37)**4
            for j in range(4):
                edge=lambda t,n:.91+(y(t)-.91)*n/4
                patch(m,f,[(s*x,edge(x,j)),(s*X,edge(X,j)),(s*X,edge(X,j+1)),(s*x,edge(x,j+1))],.028,WHITE)
            patch(m,f,[(s*x,y(x)),(s*X,y(X)),(s*X,y(X)+.063),(s*x,y(x)+.063)],.032,LIME)
        slab(m,f,s*.931,1.552,.553,.353,.025,'ecf3f1',r=.135)
        slab(m,f,s*.931,1.552,.507,.304,.032,INK,r=.124)
        lamp(m,f,s,.842,1.546,.095,'headlight')
        lamp(m,f,s,1.052,1.556,.066,'taillight')
        for j in range(4):slab(m,f,s*.991,.711+j*.046,.34,.017,.04,INK)
    # Distinct vertical edge trim on the front emergency exit.
    for x,c in [(.341,'14222a'),(.357,STEEL)]:
        Y=[1.02,1.242,1.415,1.794,2.13,2.44,2.75,2.964]
        for y,U in zip(Y,Y[1:]):
            patch(m,f,[(s*x,y),(s*(x+.013),y),(s*(x+.013),U),(s*x,U)],.028,c)
    for y in (1.231,2.013,2.769):
        m.rod(f(.349*s,y-.063,.048),f(.349*s,y+.063,.048),.014,STEEL,n=6)

def front(m,key,root,end):
    f=profile(key,end)
    sidewindow=(.897,2.393,.746,.95,.079)
    wind={'tp301':(.816,2.382,.797,1.044,.068),'tp381':(.798,2.392,.808,1.13,.109),'khred':(.79,2.362,.773,1.009,.08)}[key]
    with _cutouts(m,root,sidewindow,wind):
        shell(m,key,root,f)
        for s in [-1,1]:
            sides(m,key,root,s)
            facade(m,key,f,s)
    for s in (-1,1):
        _gasket(m,lambda x,y,d:f(x*s,y,d),(s*.165,0,1),wind)
        wiper(m,f,s,.726,1.784)
    _side_glass(m,root,sidewindow)
    _fitout(m,root,f,desk(key)[0])
    m.box(-1.328,3.116,root,1.328,3.166,root+1.392,'b2c1c8','interior')
    coupling(m,'sh2' if key=='tp381' else 'sh1',end)
    slab(m,f,0,3.146,1.195,.299,.035,INK,r=.057)
    lettering(m,f,.095 if key!='tp381' else 0,3.15,.519,.171,.058,MODELS[key]['dest'],'ff8a39',INK,True,'bold')
    if key!='tp381':
        slab(m,f,-.297,3.15,.196,.187,.054,'d32242','light')
        lettering(m,f,-.297,3.15,.146,.153,.061,'R','fff4eb','d32242',True)
    if key=='tp381':
        slab(m,f,0,2.416,.53,.87,.025,'2a485b',r=.055)
        slab(m,f,0,2.677,.483,.045,.038,'44637b')
        slab(m,f,0,1.586,.656,.553,.05,SIL,r=.03)
    elif key=='khred':
        slab(m,f,0,2.378,.484,.813,.029,'253d4b',r=.07)
        slab(m,f,0,1.73,.61,.172,.041,'f0f2ef')
        lettering(m,f,0,1.732,.485,.137,.052,'KRTC','09735d','f0f2ef',False)
    else:
        slab(m,f,0,2.002,.641,1.861,.025,'b4c0c5',r=.015)
        for i in range(8):slab(m,f,0,1.183+i*.052,.459,.022,.035,'657681')
    if key!='khred':
        lettering(m,f,0,1.601 if key=='tp381' else 1.767,.504,.14,.069,'METRO',BLUE,SIL)
    lettering(m,f,.599,2.002,.265,.129,.067,{'tp301':'110','tp381':'138','khred':'101'}[key],'ff7639',INK,True)
