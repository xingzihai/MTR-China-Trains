"""Hong Kong Light Rail. Sculpted cab and distinct non-driving ends.

The two-sided passenger door adaptation is for arbitrary MTR platforms.
Coordinates are in blocks, positive Z pointing toward the driving end.
"""
from math import sin,cos,pi
from coaches import side,stripe,rounded

O='ef651e'
P='795897'
G='8ac63f'
W='f3f3ed'
S='b5bdc0'
D='222832'
BLACK='121923'
GLASS='263d4c'
METAL='687885'
YELLOW='ffc02f'
RED='cf1344'

MODELS={
    'lr1':dict(city='香港',line='輕鐵610綫',model='Comeng 一期 · 35 周年',number='1066',
        kind='tram',accent='eb6427',head=20.2,mid=20.2,nose=2.18,consist='R',
        doors=3,headDoors=3,doorwidth=1.42,
        bands=[(1.069,S),(1.15,W),(1.602,O),(2.893,W),(3.09,O)],door=O,
        start='屯門碼頭',dest='元朗',via=['美樂','龍門','鳴琴','兆康','洪水橋','大棠路'],
        seatcolor='f27632',pole='ffca38',noNumber=True,
        sources=['https://www.mtr.com.hk/archive/corporate/en/press_release/PR-23-057-C.pdf#page=4',
                 'https://www.hkrail.net/hk/RollingStockLightRail/LR_P1_2/',
                 'https://www.publictransport.hk/lines/610',
                 'https://en.wikipedia.org/wiki/Light_Rail_(MTR)'],
        note='以 1066 号车的轻铁 35 周年橙白涂装为原型，配橙色座椅和凸出的路牌箱。保留单驾驶端，实车仅左侧开门，模型两侧均可乘降。'),
    'lr5':dict(city='香港',line='輕鐵751綫',model='PM110 五期 · 浦镇',number='1133',
        kind='tram',accent='785596',head=20.2,mid=20.2,nose=2.38,consist='R',
        doors=3,headDoors=3,doorwidth=1.42,
        bands=[(1.07,S),(1.315,W),(1.444,P),(1.473,W),(1.593,G),(2.897,D),(3.09,W)],
        door='bands',door_trim=G,seatcolor='9977b8',pole='ffcf28',noNumber=True,
        start='友愛',dest='天逸',via=['市中心','屯門','兆康','洪水橋','天水圍','銀座'],
        sources=['https://www.mtr.com.hk/archive/corporate/en/press_release/PR-18-110-C.pdf',
                 'https://www.dorts.ntpc.gov.tw/documentary/articleInfo/eoPZBXE12gVl?page=68',
                 'https://zh.wikipedia.org/wiki/輕鐵第五期列車',
                 'https://www.publictransport.hk/routes/751'],
        note='以 1133 号动力车作单车示例，配紫绿饰带、宽幅风挡和独立车尾。实车仅左侧开门，模型两侧均可乘降。')
}

# Section stations: rail height, front setback. The cab corners are
# folded on the older Comeng, and continuously rolled on the later LRV.
OLD=[(.49,.473),(.76,.393),(.98,.35),(1.22,.345),(1.55,.349),(1.755,.362),
     (1.839,.372),(2.111,.416),(2.7,.511),(2.863,.534),(3.04,.534),
     (3.175,.579),(3.322,.67),(3.454,.77),(3.54,.863),(3.582,.975),(3.608,1.085),(3.616,1.155)]
NEW=[(.49,.664),(.695,.457),(.98,.373),(1.21,.331),(1.39,.316),(1.578,.32),
     (1.764,.344),(2.12,.413),(2.52,.52),(2.843,.64),(3.09,.755),
     (3.175,.8),(3.322,.879),(3.454,.969),(3.54,1.079),(3.582,1.216),(3.608,1.34),(3.616,1.421)]
REAR=[(.49,.555),(.803,.415),(.98,.38),(1.45,.373),(2.78,.383),(3.09,.393),
      (3.175,.41),(3.322,.486),(3.454,.585),(3.54,.687),(3.582,.765),(3.608,.84),(3.616,.944)]
ROOF=[(.49,1.249),(.735,1.326),(.91,1.42),(3.09,1.42),(3.175,1.417),(3.322,1.38),
      (3.454,1.281),(3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
ROUND=[(0,0),(.395,.011),(.736,.049),(.929,.09),(1.092,.158),(1.195,.226),
       (1.298,.323),(1.356,.42),(1.399,.537),(1.42,.704)]
FOLD=[(0,0),(.453,.005),(.903,.024),(1.077,.035),(1.17,.099),
      (1.305,.216),(1.384,.307),(1.42,.397)]

def interpolate(stations,v):
    for (a,x),(b,y) in zip(stations,stations[1:]):
        if v<=b:return x+(y-x)*(v-a)/(b-a)
    return stations[-1][1]

def paint(u,h):
    return next((c for y,c in u['bands'] if h<y),W)

def desk(key):
    return (1.10 if key=='lr1' else 1.18,0.)

def rolled(points):
    """Bisect the rolled sections using slope-limited cubic interpolation."""
    sec=[(b-a)/(v-u) for (u,a),(v,b) in zip(points,points[1:])]
    grad=[sec[0]]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(sec,sec[1:])]+[sec[-1]]
    out=[]
    for i,((u,a),(v,b)) in enumerate(zip(points,points[1:])):
        out.extend([(u,a),((u+v)*.5,(a+b)*.5+(v-u)*(grad[i]-grad[i+1])/8)])
    return out+[points[-1]]

def side_window(key,b,tip,t=0):
    old=key=='lr1'
    low=1.79 if old else 1.66
    a=b+.094
    end=tip-(.926 if old else 1.563)
    return [(a+t,low+t),(end-1.2*t,low+t),(end-.195-.84*t,2.866-t),(a+t,2.866-t)]

def shell(m,key,b,tip,rear=False):
    from aperture import planes,split
    old=key=='lr1'
    curve=REAR if rear else rolled(OLD if old else NEW)
    edge=FOLD if old or rear else rolled(ROUND)
    model=MODELS[key]
    reveal=planes(side_window(key,b,tip))
    def across(x,y,d=.0):
        return (x,y,tip-interpolate(curve,y)-interpolate(edge,abs(x))+d)
    heights=sorted({v for v,_ in curve+ROOF+model['bands']}|{1.054,1.592,2.888,3.046})
    def strip(h):
        width=interpolate(ROOF,h)
        return [across(x*width/1.42,h) for x,_ in edge]+[(width,h,b)]
    for s in (1,-1):
        for lo,hi in zip(heights,heights[1:]):
            row,nxt=strip(lo),strip(hi)
            mid=(lo+hi)*.5
            for j in range(len(row)-1):
                color=paint(model,mid)
                if mid<.91:color='505662' if mid<.66 else '747e83'
                elif mid>3.09:color=W if mid<3.46 else 'd5dadc'
                elif j<len(edge)-1 and old and not rear:
                    color=O if mid>1.054 else W
                elif j<len(edge)-3 and not old and not rear:
                    color=W if mid<1.592 else BLACK if mid<3.046 else W
                pts=[(x*s,y,z) for x,y,z in (row[j],row[j+1],nxt[j+1],nxt[j])]
                if not rear and j==len(edge)-1 and hi>1.66 and lo<2.866:
                    pieces,_=split([(z,y,x) for x,y,z in pts],reveal)
                    for part in pieces:
                        m.face([(x,y,z) for z,y,x in part],color,normal=(s,0,0))
                else:
                    m.face(pts,color,normal=(s,0,1))
        row=strip(.49)
        m.face([(0,.49,b)]+[(x*s,y,z) for x,y,z in row],D,normal=(0,-1,0))
    return across

CHORD=(0,.18,.33,.48,.60,.71,.79,.86,.919,.963,1.)

def lay(m,at,profile,c,d,g='body',direction=1):
    # Adaptive chord strips keep the windscreen gasket flush to the wrap.
    for (y,w),(h,u) in zip(profile,profile[1:]):
        for s in (-1,1):
            for i,j in zip(CHORD,CHORD[1:]):
                m.face([at(s*w*i,y,d),at(s*w*j,y,d),at(s*u*j,h,d),at(s*u*i,h,d)],
                       c,g,(0,0,direction))

def windscreen(m,at,profile):
    # Cut glass with a continuous rubber return and a separate inner garnish.
    pane=[]
    for (y,w),(h,u) in zip(profile,profile[1:]):
        n=1+int((h-y)/.16)
        pane.extend((y+(h-y)*i/n,w+(u-w)*i/n) for i in range(n))
    pane.append(profile[-1])
    lay(m,at,pane,'22394b64',.018,'glass')
    lay(m,at,pane,'7597a827',.010,'glass',-1)
    path=[(w,y) for y,w in pane]
    y,w=pane[-1]
    path.extend((w*f,y) for f in reversed(CHORD[:-1]))
    path.extend((-w*f,y) for f in CHORD[1:-1])
    path.extend((-w,y) for y,w in reversed(pane))
    y,w=pane[0]
    path.extend((-w*f,y) for f in reversed(CHORD[:-1]))
    path.extend((w*f,y) for f in CHORD[1:-1])
    def ring(d,t):
        cy=(pane[0][0]+pane[-1][0])/2
        return [at(x*(1+t),y+(y-cy)*2*t,d) for x,y in path]
    face,lip,well,trim=ring(.026,.019),ring(.037,0),ring(-.058,0),ring(-.044,.052)
    for i in range(len(path)):
        x,y=path[i]
        a,b=path[i-1]
        for p,q,c,n in [(face,lip,'313a40',(0,0,1)),(lip,well,BLACK,(b-y,x-a,0)),
                        (well,trim,'59616b',(0,0,-1))]:
            m.face([p[i-1],p[i],q[i],q[i-1]],c,normal=n)

def label(m,at,x,y,w,h,text,fg,bg,d=.038,group='body',font='din'):
    m.label([at(x+w*i*.5,y+h*j*.5,d) for i,j in ((-1,1),(-1,-1),(1,-1),(1,1))],
            text,fg,bg,group,font)

def marking(m,point,r):
    # Red roundel and the two branching white tracks.
    def p(x,y,z=.0):return point(x*r,y*r,z)
    m.face([p(cos(j*pi/16),sin(j*pi/16)) for j in range(32)],RED)
    for sign in (-1,1):
        for side_ in (-1,1):
            seq=[(0,sign*.09),(.092*side_,sign*.241),(.241*side_,sign*.36),
                 (.492*side_,sign*.462)]
            for a,b in zip(seq,seq[1:]):
                m.rod(p(*a,.011),p(*b,.011),r*.073,W,n=5)
    m.rod(p(0,-.791,.01),p(0,.791,.01),r*.068,W,n=6)

def trailer_parts(m,key,at,b,tip,rear):
    old=key=='lr1'
    for s in (-1,1):
        # Extruded anti-climber ribs and skirt handles.
        z=tip-(.349 if rear else .268)
        for j in range(4):
            h=.755+.052*j
            m.box(.248*s,h,z-.41,1.102*s,h+.033,z,'69747a' if j<3 else S)
        m.box(s*1.365,.782,b+.141,s*1.38,.894,b+.447,D)
        for j in (0,1):
            zz=b+.178+j*.202
            m.box(s*1.37,.811,zz,s*1.401,.848,zz+.064,S)
        for j in (0,1):
            m.rod((.124*s,.656,tip-.45),(.444*s,.516+j*.038,tip-.395),.021,BLACK,n=5)
        if rear:continue
        # Side-view mirror housings.
        v=tip-(.986 if old else 1.341)
        m.box(s*1.416,2.692,v-.046,s*1.45,2.781,v+.043,BLACK)
        m.rod((1.432*s,2.735,v),(1.548*s,2.748,v+.168),.023,D,n=6)
        m.rod((1.548*s,2.748,v+.168),(1.548*s,2.51,v+.175),.023,D,n=6)
        m.rod((1.548*s,2.715,v+.168),(1.548*s,2.759,v+.168),.034,METAL)
        def rim(w,h,z):
            return [(x*s,y,v+z-.43*(x-1.548)) for x,y in rounded(1.548,2.471,w,h,.021)]
        rings=[rim(.09,.194,.092),rim(.118,.234,.085),rim(.118,.234,.157),rim(.082,.184,.204)]
        for a,r,c in zip(rings,rings[1:],(METAL,BLACK,D)):
            for j in range(len(a)):
                x,y,_=a[j]
                n=(0,0,-1) if a is rings[0] else (x-1.548*s,y-2.471,0)
                m.face([a[j-1],a[j],r[j],r[j-1]],c,normal=n)
        m.face(rings[0],'799398',normal=(0,0,-1))
        m.face(rings[-1],D,normal=(0,0,1))
    # Mechanical coupler with release linkage.
    m.box(-.27,.461,tip-.524,.27,.75,tip-.333,D)
    m.rod((0,.59,tip-.5),(0,.59,tip-.163),.085,BLACK)
    m.box(-.171,.512,tip-.2,.171,.717,tip-.058,METAL)
    m.box(-.168,.499,tip-.065,.17,.701,tip-.027,D)
    m.box(-.162,.469,tip-.134,.151,.508,tip-.059,YELLOW)
    for i in (-1,1):
        m.disc((.089*i,.614,tip-.024),(0,0,1),.054,S,n=10)
        m.disc((.089*i,.614,tip-.021),(0,0,1),.041,BLACK,n=10)

def flank(m,key,b,tip,rear=False):
    old=key=='lr1'
    a=b+.094
    end=tip-(.926 if old or rear else 1.563)
    for s in (-1,1):
        def polygon(points,x,c):
            m.face([(s*x,y,z) for z,y in points],c,normal=(s,0,0))
        if rear:
            for j in range(4):
                h=1.123+j*.04
                stripe(m,s,b+.235,b+.685,h,h+.022,METAL,1.429)
        low=1.79 if old else 1.66
        if rear:
            right=end-.031
            polygon([(a,low),(end,low),(right,2.866),(a,2.866)],1.425,BLACK)
            polygon([(a+.044,low+.05),(end-.06,low+.05),(right-.067,2.799),(a+.044,2.799)],1.431,GLASS)
            polygon([(a+.044,2.612),(right-.02,2.612),(right-.067,2.799),(a+.044,2.799)],1.435,'354f60')
            z=a+.432
            stripe(m,s,z-.019,z+.026,low+.03,2.82,D,1.439)
        else:
            def ring(x,t=.051):return [(s*x,y,z) for z,y in side_window(key,b,tip,t)]
            outer,edge,lip,well,inner=ring(1.42,0),ring(1.429,.029),ring(1.417),ring(1.355),ring(1.354,-.017)
            for i,n in enumerate(((0,0,1),(0,1,0),(0,-.17,-1),(0,-1,0))):
                for p,q,c,d in ((outer,edge,BLACK,(s,0,0)),(edge,lip,'394651',(s,0,0)),
                                (lip,well,BLACK,n),(well,inner,'68737a',(-s,0,0))):
                    m.face([p[i-1],p[i],q[i],q[i-1]],c,normal=d)
            m.face(ring(1.406),'22394b64','glass',(s,0,0))
            m.face(ring(1.398),'7597a827','glass',(-s,0,0))
            if old:
                z=a+.432
                m.box(s*1.358,low+.04,z-.018,s*1.433,2.824,z+.023,D)
                m.box(s*1.329,2.116,z-.012,s*1.36,2.209,z+.019,METAL)
            stripe(m,s,a-.046,a-.029,1.014,2.93,METAL,1.43)
            stripe(m,s,a+.036,a+.207,1.633,1.663,D,1.435)
        m.label(side(s,b+.379,1.214,.469,.117,1.447),MODELS[key]['number'],BLACK,W)

def lamp(m,at,x,y,r,tail,old):
    # Swept barrel and stepped reflector follow the cant of the lamp pod.
    count=16 if r<.075 else 20
    def circle(d,scale):
        return [at(x+r*scale*cos(2*pi*i/count),y+r*scale*sin(2*pi*i/count),d) for i in range(count)]
    last=circle(.002,1.085)
    for off,ratio,c in ((.053,1.053,D),(.064,.901,'a6b3b8'),(.052,.795,BLACK),
                        (.063,.672,'a42d39' if tail else 'dae4e3')):
        ring=circle(off,ratio)
        for i in range(count):
            m.face([last[i-1],last[i],ring[i],ring[i-1]],c,normal=(0,0,1))
        last=ring
    center=at(x,y,.076)
    for i in range(count):
        m.face([last[i-1],last[i],center],'ff3729' if tail else ('ffe5ac' if old else 'fffdeb'),
               'taillight' if tail else 'headlight',(0,0,1))

def front(m,key,b,tip):
    from aperture import cut
    old=key=='lr1'
    if old:
        mask=[(1.735,.947),(1.834,1.054),(2.849,1.073),(2.92,.99)]
        pane=[(1.848,.945),(1.907,.995),(2.788,1.004),(2.811,.979)]
    else:
        mask=[(1.442,.848),(1.517,1.033),(1.621,1.16),(2.11,1.219),
              (2.521,1.184),(3.095,1.065),(3.186,.943)]
        pane=[(1.694,.913),(1.792,1.032),(2.12,1.093),(2.52,1.069),(2.775,.997),(2.839,.915)]
    outline=[(w,y) for y,w in pane]+[(-w,y) for y,w in reversed(pane)]
    with cut(m,b,outline):
        at=shell(m,key,b,tip)
        lay(m,at,mask,BLACK,.013 if old else .019)
    windscreen(m,at,pane)
    flank(m,key,b,tip)
    trailer_parts(m,key,at,b,tip,False)
    if old:
        # Comeng's angular glazing is recessed below a raised sign box.
        z=tip-.288
        m.box(-1.106,2.849,z-.37,1.106,3.267,z,O)
        m.box(-1.043,2.873,z,1.043,3.228,z+.025,BLACK)
        m.box(-1.098,2.827,z-.06,1.098,2.852,z+.017,'803827')
        def sign(x,y,d):return x,y,z+d
        label(m,sign,-.339,3.101,.434,.174,'元 朗','ffb248',BLACK,.033,'light','bold')
        label(m,sign,-.338,2.956,.513,.082,'YUEN LONG','ffad47',BLACK,.033,'light')
        label(m,sign,.565,3.044,.535,.235,'610','ffae36',BLACK,.033,'light')
        label(m,at,.739,1.655,.413,.106,'1066',BLACK,O,.035)
        marking(m,lambda x,y,d:at(x,1.369+y,.032+d),.166)
        for s in (-1,1):
            # Amber turn indicator, outer red marker and an inset rectangular beam.
            m.face([at(s*x,y,.035) for x,y in rounded(.792,1.277,.607,.291,.026)],D,normal=(0,0,1))
            m.face([at(s*x,y,.040) for x,y in rounded(.701,1.277,.329,.206,.034)],METAL,normal=(0,0,1))
            m.face([at(s*x,y,.044) for x,y in rounded(.701,1.277,.298,.179,.019)],'f5ecd9',normal=(0,0,1))
            m.face([at(s*x,y,.052) for x,y in rounded(.697,1.276,.278,.155,.026)],'fff4c7','headlight',(0,0,1))
            for j in range(-4,5):
                x=.697+j*.027
                m.face([at(s*(x+dx),1.276+dy,.055) for dx,dy in
                       ((-.002,-.069),(.002,-.069),(.002,.069),(-.002,.069))],
                       'e5cc9d','headlight',(0,0,1))
            for x in (.516,1.056):
                for h in (1.16,1.393):
                    m.disc(at(s*x,h,.041),(0,0,1),.008,S,n=8)
            lamp(m,at,s*.973,1.216,.065,True,old)
            m.disc(at(s*.973,1.359,.056),(0,0,1),.061,METAL,n=16)
            m.disc(at(s*.973,1.359,.061),(0,0,1),.054,YELLOW,'light',n=10)
            for j in range(4):
                y=1.065+j*.044
                m.face([at(s*x,h,.013) for x,h in ((.182,y),(.427,y),(.427,y+.023),(.182,y+.023))],
                       '763523',normal=(0,0,1))
                m.face([at(s*x,h,d) for x,h,d in ((.182,y+.014,.029),(.427,y+.014,.029),
                         (.427,y+.026,.011),(.182,y+.026,.011))],'f78240',normal=(0,1,1))
        oy=1.781
    else:
        label(m,at,-.319,3.053,.431,.152,'天 逸','ffb958',BLACK,.047,'light','bold')
        label(m,at,-.32,2.922,.49,.083,'TIN YAT','ffac3d',BLACK,.046,'light')
        label(m,at,.481,3.004,.504,.208,'751','ffb44a',BLACK,.057,'light')
        label(m,at,.669,1.604,.339,.089,'1133',W,BLACK,.052)
        marking(m,lambda x,y,d:at(x,1.31+y,.034+d),.169)
        for s in (-1,1):
            def edge(points,c,d):
                # Follow the roll of the front corners, keeping each finish
                # above the substrate even at the outer end of the lamp.
                from aperture import split
                for x,_ in ROUND[2:5]:
                    pieces,points=split(points,[(1,0,-x)])
                    for piece in pieces:
                        m.face([at(x*s,y,d) for x,y in piece],c,normal=(0,0,1))
                m.face([at(x*s,y,d) for x,y in points],c,normal=(0,0,1))
            edge([(.51,1.114),(.585,1.385),(1.088,1.57),(1.182,1.508),(1.066,1.114)],D,.025)
            edge([(.564,1.15),(.618,1.324),(1.064,1.501),(1.122,1.435),(1.04,1.15)],BLACK,.036)
            edge([(.569,1.107),(1.053,1.106),(1.085,1.164),(.601,1.145)],P,.042)
            lamp(m,at,s*.701,1.235,.092,False,old)
            lamp(m,at,s*.909,1.293,.101,False,old)
            lamp(m,at,s*1.048,1.361,.057,True,old)
            for j in range(5):
                x=.672+j*.081
                y=1.371+(x-.672)*.339
                m.rod(at(s*x,y,.012),at(s*x,y,.048),.022,METAL,n=8)
                m.disc(at(s*x,y,.051),(0,0,1),.018,'e6fcff','headlight',n=10)
        oy=1.663
    # Twin parallelogram wiper arms, with slight rotation away from vertical.
    for i in (-1,1):
        a=.234*i
        xx=.679*i
        m.rod(at(a+.015,oy,.009),at(a+.015,oy,.049),.049,BLACK,n=12)
        for j in (0,1):
            m.rod(at(a+j*.03,oy,.041),at(a+j*.03,oy,.098),.014,METAL,n=8)
            m.rod(at(a+j*.03,oy,.099),at(xx+j*.028,oy+.53,.096),.01,BLACK,n=5)
        m.rod(at(a+.015,oy,.085),at(a+.015,oy,.104),.032,D,n=10)
        m.disc(at(a+.015,oy,.106),(0,0,1),.014,METAL,n=8)
        # Spring bows bridge the arm to a rubber blade that follows the glass.
        def blade(t,d):return at(xx-.026+.065*t,oy+.151+.732*t,d)
        for j in range(4):
            m.rod(blade(j/4,.035),blade((j+1)/4,.035),.011,BLACK,n=6)
        for j in (.17,.83):
            m.rod(blade(.5,.094),blade(j,.042),.011,D,n=6)
        m.rod(at(xx-.028,oy+.519,.093),at(xx+.044,oy+.523,.103),.028,BLACK,n=6)

def rear(m,key,b,tip):
    old=key=='lr1'
    at=shell(m,key,b,tip,True)
    flank(m,key,b,tip,True)
    trailer_parts(m,key,at,b,tip,True)
    lay(m,at,[(1.716,.969),(1.76,1.043),(2.828,1.046),(2.889,.978)],BLACK,.012)
    for s in (-1,1):
        z=.521*s
        m.face([at(x,y,.024) for x,y in rounded(z,2.293,.907,.975,.036)],GLASS,normal=(0,0,1))
        m.face([at(x,y,.03) for x,y in rounded(z,2.65,.888,.224,.023)],'365063',normal=(0,0,1))
        lamp(m,at,s*.898,1.248,.087,True,old)
        lamp(m,at,s*.687,1.248,.073,True,old)
        m.disc(at(s*1.064,1.248,.049),(0,0,1),.067,YELLOW,n=10)
    label(m,at,.587,2.582,.519,.173,'610' if old else '751','fbb24f',BLACK,.047,'light')
    label(m,at,0,1.218,.42,.116,MODELS[key]['number'],D,W,.04)
    for j in range(4):
        y=1.368+j*.065
        lay(m,at,[(y,.439),(y+.025,.439)],METAL,.021)

def decorate(m,key,s,lo,hi,cab):
    if hi-lo<1.2:return
    z=(lo+hi)/2
    old=key=='lr1'
    if z>=0:
        if old:
            m.label(side(s,z,1.336,1.633,.16,1.435),'輕鐵   35   周年',W,O,font='bold')
        else:
            marking(m,lambda x,y,d:(s*(1.434+d),1.186+y,z-s*x),.111)
    else:
        # Illuminated side route display on the upper cant rail.
        q='元朗  610' if old else '天逸  751'
        m.label(side(s,z,2.993,.882,.149,1.437),q,'ffbe56',BLACK,'light')
    stripe(m,s,lo+.029,lo+.047,1.063,1.59,'76878d',1.434)
    for p in (lo+.081,hi-.081):
        m.disc((s*1.441,1.55,p),(s,0,0),.028,'f9dd78',n=8)
