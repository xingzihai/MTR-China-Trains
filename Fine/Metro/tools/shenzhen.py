"""Shenzhen metro. Long red stripe on the early Bombardier cars,
bougainvillea cab and folded ribbon on the CRRC Changchun airport sets.
Distances along a cab side are measured forward from the cab partition.
"""

from math import sin,cos,pi
from guangzhou import _curve, _cut_cab, _skin, _glazing, _lining

WHITE='eceef1'
RED='f63b30'
RUBBER='0d1118'
DARK='161620'
STEEL='828e96'
METAL='c2c8ca'
GARNET='741643'
VIOLET='4e122f'
FUCHSIA='b51b61'
BLOOM='d72d7c'
GREEN='0fc559'
INK='1c2330'
LENS='223344'
MODELS={
    'sz1':dict(city='深圳',line='1',model='01A2206庞',train='A',doors=5,
        head=24.4,mid=22.8,nose=2.78,
        bands=[(1.438,WHITE),(1.632,RED),(3.09,WHITE)],door='bands',
        accent='00a94f',seat='75adad',number='114',dest='机场东',start='罗湖',
        via=['老街','会展中心','车公庙','世界之窗','前海湾','后瑞'],
        consist='HPMMPT',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-800-T.html',
                 'https://www.szmc.net/szmc_m/styles/index/zdWeb/luohu.html',
                 'https://www.sohu.com/a/841642123_121384256'],
        note='早期庞巴迪列车，白车身配朱红腰线，车头两侧各有三枚圆灯。'),
    'sz11':dict(city='深圳',line='11',model='11A4008长 · CCD5085',train='A',doors=5,
        head=24.4,mid=22.8,nose=3.06,
        bands=[(1.489,WHITE),(1.575,VIOLET),(1.67,GARNET),(1.74,FUCHSIA),
               (1.785,BLOOM),(1.843,WHITE),(2.989,DARK),(3.09,WHITE)],door='bands',
        accent='7e244a',seat='635989',number='1140',dest='碧头',start='红岭南',
        via=['岗厦北','福田','后海','前海湾','机场','松岗'],consist='HPMMMMPT',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-862-T.html',
                 'https://www.china-emu.cn/UrbanRails/Line/440311/',
                 'https://www.sznews.com/news/content/mb/2024-05/08/content_30925311.htm',
                 'https://news.sznews.com/pic/2026-05/27/32067257_22e2244e-b807-458b-a5b0-619a8e3b790b.jpg'],
        note='机场快线增购车，驾驶室侧面为三角梅花瓣图案，第 7、8 车是商务车厢。')
}

# Positive values move the shell inwards from the coupler plane.
FACES={
 'sz1':[(.89,.457),(1.08,.457),(1.75,.436),(2.32,.478),(2.85,.531),
        (3.09,.569),(3.175,.588),(3.322,.653),(3.454,.758),(3.54,.878),
        (3.582,.96),(3.608,1.053),(3.616,1.142)],
 'sz11':[(.89,.485),(1.12,.414),(1.46,.37),(1.78,.37),(2.117,.411),
         (2.65,.514),(3.09,.642),(3.175,.677),(3.322,.745),(3.454,.887),
         (3.54,1.002),(3.582,1.125),(3.608,1.251),(3.616,1.342)]}
EDGE=[(.89,1.42),(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
      (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]


def desk(key):
    # Central egress hatch. The driver looks through the right-hand wing.
    return (1.525 if key=='sz11' else 1.39,-.525)


def cuts(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def cab_side(m,root,s,express):
    def patch(points,c,dist=0):
        m.face([(s*(1.421+dist),y,root+t) for t,y in points],c,normal=(s,0,0))
    def box(a,b,u,v,c,d):
        patch([(a,b),(u,b),(u,v),(a,v)],c,d)
    def outline(a,b,u,v,c,d,w):
        for l,r in [(a,a+w),(u-w,u)]:box(l,b,r,v,c,d)
        for l,r in [(b,b+w),(v-w,v)]:box(a+w,l,u-w,r,c,d)
    def chamfer(a,b,u,v,k,c,d):
        patch([(a,b+k),(a+k,b),(u-k,b),(u,b+k),(u,v-k),(u-k,v),(a+k,v),(a,v-k)],c,d)
    if express:
        # The folded lower ribbon rises along the rear edge of the flower.
        for hi,lo,c in [(1.785,1.74,BLOOM),(1.74,1.67,FUCHSIA),(1.67,1.575,GARNET),
                        (1.575,1.489,VIOLET)]:
            patch([(0,lo),(0,hi),(.32-(1.785-hi)*.90,hi),(.32-(1.785-lo)*.90,lo)],c)
        patch([(0,1.843),(.37,1.843),(1.124,1.246),(1.715,1.28),(2.063,1.783),
               (2.006,2.51),(1.927,2.762),(1.81,2.906),(1.655,2.978),(0,2.989)],DARK)
        # Three sectors, with contrasting facets and two visible dark veins.
        patch([(.504,1.828),(1.088,1.377),(1.606,1.396),(1.875,1.828)],VIOLET,.002)
        patch([(.504,1.828),(1.041,1.533),(1.712,1.536),(1.875,1.828)],GARNET,.003)
        patch([(.504,1.828),(1.342,1.828),(.992,1.566)],'93204d',.004)
        patch([(.524,1.901),(1.044,2.251),(1.802,2.686),(1.906,2.648),
               (1.981,2.25),(1.973,1.981),(1.928,1.907)],FUCHSIA,.002)
        patch([(.524,1.901),(1.476,2.481),(1.74,1.901)],BLOOM,.003)
        patch([(1.764,1.904),(1.96,2.12),(1.907,2.626),(1.641,2.478)],'c52668',.004)
        patch([(.524,1.956),(1.048,2.321),(1.879,2.761),(1.784,2.853),
               (1.644,2.905),(1.447,2.912),(1.302,2.891),(1.191,2.826)],'ae1b5b',.002)
        patch([(1.075,2.356),(1.878,2.761),(1.776,2.848),(1.604,2.91),(1.423,2.898)],
              'd93082',.003)
        a,b=.98,1.843
        lo,hi=1.966,2.858
    else:
        box(0,1.438,1.137,1.632,RED,.001)
        patch([(1.137,1.438),(1.137,1.632),(1.294,1.614),(1.593,1.404),
               (1.857,1.194)],RED,.001)
        a,b=.492,1.275
        lo,hi=1.895,2.838
    outline(a,1.043,b,3.042,'36404a',.007,.012)
    x=(a+b)/2
    chamfer(x-.232,lo,x+.232,hi,.048,RUBBER,.008)
    chamfer(x-.192,lo+.035,x+.192,hi-.035,.042,'586978',.009)

    box(a+.038,1.356,a+.126,1.538,'47525a',.011)
    box(a+.05,1.362,a+.115,1.409,'808995',.012)
    box(a+.066,1.413,a+.103,1.518,METAL,.012)
    for y in [1.222,2.908]:
        box(b-.023,y,b+.02,y+.051,'778591',.013)
    for k in [0,1]:
        box(.211+k*.154,1.331,.31+k*.154,1.404,'842631',.003)
        box(.229+k*.154,1.342,.295+k*.154,1.392,'f09533',.004)


def logo(m,surface,y,c):
    # Six converging strokes of the Shenzhen rail symbol.
    for s in [-1,1]:
        for d in [-1,1]:
            q=[(.12,.158),(.107,.101),(.077,.061),(.034,.038),(.015,.005)]
            r=[(.079,.158),(.072,.118),(.052,.093),(.019,.07),(.012,.061)]
            for i in range(len(q)-1):
                m.face([surface(s*x,y+d*h,.025) for x,h in [q[i],q[i+1],r[i+1],r[i]]],
                       c,normal=(0,0,1))
    for lo,hi in [(-.154,0),(0,.154)]:
        m.face([surface(x,y+h,.023) for x,h in [(-.018,lo),(.018,lo),
                (.018,hi),(-.018,hi)]],c,normal=(0,0,1))


def skirt(m,s,e,root,express):
    x0=.416 if express else .515
    col=RUBBER if express else WHITE
    # Lower fairing flares outward, leaving bogie and coupler space.
    def rim(y,t,w):
        return [(s*x,y,e-z) for x,z in [(t,.464),(1.069,.506),(w-.163,.535),
                  (w-.05,.677),(w,.861),(w,1.489)]]
    rings=[rim(.505,x0+.255,1.312),rim(.583,x0+.202,1.368),rim(.91,x0,1.42)]
    for a,b in zip(rings,rings[1:]):
        for i in range(5):
            m.face([a[i],a[i+1],b[i+1],b[i]],col if i<3 else WHITE,
                   normal=(s*i/4,0,1-i/4))
        m.face([a[0],b[0],(b[0][0],b[0][1],e-1.234),(a[0][0],a[0][1],e-1.234)],
              '4a525a',normal=(-s,0,0))
    m.face(rings[0]+[(s*x0,.505,e-1.489)],'272a32',normal=(0,-1,0))
    m.face([p[-1] for p in rings]+[(s*.63,.91,e-1.489),(s*.63,.505,e-1.489)],
           '383e49',normal=(0,0,-1))
    # Overlap the transition behind the lower edge of the composite nose.
    for a,b in zip(rings[-1][:-1], rings[-1][1:]):
        m.face([a,b,(b[0],.956,b[2]-.096),(a[0],.956,a[2]-.096)],
               col if abs(b[0])<1.29 else WHITE,normal=(s*.5,1,.7))
    m.box(s*.504,.508,e-1.455,s*1.168,1.042,e-.594,'182025')
    m.box(s*1.238,.744,root,s*1.396,.914,e-1.372,'717a84')
    if express:
        for k in range(4):
            h=.827+k*.046
            m.box(s*.765,h,e-.509,s*1.092,h+.015,e-.461,'48515d')
    else:
        m.box(s*.54,.886,e-.488,s*1.255,1.016,e-.41,RUBBER)
        for k in [0,1]:
            z=e-.4
            y=.918+.053*k
            m.box(s*.561,y,z-.02,s*1.242,y+.014,z,'636a70')
    for k in [0,1]:
        h=.578+k*.133
        x=1.374+k*.021
        m.face([(s*x,h,e-1.426),(s*x,h,e-.946),(s*(x+.022),h+.108,e-.963),
               (s*(x+.022),h+.108,e-1.426)],DARK,normal=(s,0,0))
        m.box(s*(x+.010),h+.045,e-1.425,s*(x+.015),h+.057,e-.962,'495560')
    if express and s<0: return
    text=('11401' if express else ('01A2206庞' if s<0 else '1141'))
    def pos(x,y):return (s*x,y,e-.466-(x-.85)*.075)
    l,r=(.784,1.101) if text!='01A2206庞' else (.784,1.14)
    if s<0:l,r=r,l
    m.label([pos(l,.698),pos(l,.594),pos(r,.594),pos(r,.698)],
           text,WHITE if express else INK,col,font='din' if text.isdigit() else 'bold')


def coupler(m,e):
    m.box(-.673,.51,e-.84,.673,.979,e-.532,RUBBER)
    m.rod((0,.709,e-.593),(0,.709,e-.126),.139,STEEL,n=10)
    m.box(-.229,.575,e-.237,.229,.846,e-.084,'383e42')
    m.box(-.22,.586,e-.088,.22,.842,e-.065,'9fa7ac')
    for s in [-1,1]:
        m.rod((.103*s,.719,e-.068),(.103*s,.719,e-.037),.088,INK,n=10)
        m.disc((.103*s,.719,e-.036),(0,0,1),.069,RUBBER,n=10)
        if s==1:
            m.rod((.103,.719,e-.043),(.103,.719,e-.006),.041,STEEL,n=7)
        m.box(.194*s,.633,e-.213,.273*s,.713,e-.125,'4b5a5e')
        m.rod((.117*s,.763,e-.485),(.403*s,.439,e-.265),.022,RUBBER,n=5)
        m.rod((.403*s,.439,e-.265),(.62*s,.575,e-.604),.022,RUBBER,n=5)
        m.disc((.176*s,.803,e-.063),(0,0,1),.014,'37434b',n=6)
    m.box(-.111,.501,e-.331,.111,.596,e-.18,'34404a')
    m.box(-.091,.516,e-.184,.091,.564,e-.171,'697881')


def _build(m,key,root,end):
    spec=MODELS[key]
    express=key=='sz11'
    face=FACES[key]
    def pt(x,y,d=0):
        w=_curve(EDGE,y)
        a=abs(x)
        u=max(0,a-.775*w)/.318
        return (x,y,end-_curve(face,y)-(.048 if express else .032)*x*x-.29*u*u*u+d)

    # The rounded mask narrows to a U on the airport trains. The older
    # sets have flat white cheeks and a pronounced black rooftop cap.
    def patch(rows,c,delta,n=4,g='body'):
        for (y,l,r),(Y,L,R) in zip(rows,rows[1:]):
            v=cuts(l,r,n)
            V=cuts(L,R,n)
            for j in range(n):
                m.face([pt(v[j],y,delta),pt(v[j+1],y,delta),pt(V[j+1],Y,delta),pt(V[j],Y,delta)],
                       c,g,(0,0,1))

    def rect(x,X,y,Y,c,d,n=2,g='body'):
        patch([(y,x,X),(Y,x,X)],c,d,n,g)

    def lamp(x,y,r,group):
        red=group=='taillight'
        axis=(x*.16,.06,1)
        # Machined silver seat, rubber seal, lens, projector and rim highlights.
        m.rod(pt(x,y,.034),pt(x,y,.058),r,'a7acb0@metal',n=12)
        m.rod(pt(x,y,.058),pt(x,y,.064),r*.92,'283039',n=10)
        for d,R,color,g in [
            (.068,.85,'582025' if red else '5e6e80','body'),
            (.071,.716,'ff3539' if red else 'ffefc8',group),
            (.074,.46,'ff6260' if red else 'fffce1',group)]:
            m.disc(pt(x,y,d),axis,r*R,color,g,n=12)
        if r>.036:
            for j in range(6):
                a=pi*j/3
                m.disc(pt(x+r*.57*cos(a),y+r*.57*sin(a),.079),axis,.009,'ff9692' if red else 'ffffff',group,n=6)
        m.disc(pt(x-.011,y+.013,.077),axis,r*.208,'ffd7ca' if red else 'ffffff',group,n=8)

    # Lower crossmembers, cab shells, sloping faces and roof.
    levels=sorted({v for v,x in face}|{.91,1.045,1.254,1.631,1.967,2.407,2.952,3.255,3.391,3.516,3.569,3.597,3.613})
    for s in (-1,1):
        for y,Y in zip(levels,levels[1:]):
            x,X=s*_curve(EDGE,y),s*_curve(EDGE,Y)
            def profile(x,y):
                row=[pt(x*t,y) for t in (0,.143,.285,.428,.57,.69,.75,.775,.804,.832,.86,.887,.909,.931,.951,.97,.986,1.)]
                row.append((x,y,root))
                return row
            a=profile(x,y)
            b=profile(X,Y)
            for i,(p,q) in enumerate(zip(a,a[1:])):
                col=WHITE
                if y>=3.54 and i>=9: col='d2d8dc'
                _skin(m,[p,q,b[i+1],b[i]],col,(s*.2,.45 if y>3.09 else 0,.7),root)
        skirt(m,s,end,root,express)
        cab_side(m,root,s,express)
    coupler(m,end)

    # Side profile of the two different face frames.
    for s in (-1,1):
        if express:
            profiles=[(1.081,0.),(1.105,.286),(1.161,.513),(1.254,.705),(1.356,.838),
                      (1.542,.949),(1.764,1.003),(2.018,1.029),(2.31,1.057),
                      (2.65,1.087),(3.09,1.113),(3.175,1.116),(3.322,1.111),(3.454,1.034),
                      (3.54,.872),(3.582,.64),(3.608,.341),(3.616,0)]
            patch([(y,0,s*w) for y,w in profiles],GARNET,.009,8)
            mask=[(1.165,0),(1.187,.263),(1.237,.477),(1.316,.648),(1.426,.795),
                  (1.568,.893),(1.773,.969),(2.018,1.001),(2.31,1.033),
                  (2.65,1.062),(3.09,1.096),(3.175,1.099),(3.322,1.094),(3.454,1.016),
                  (3.54,.851),(3.582,.625),(3.608,.329),(3.616,0)]
            patch([(y,0,s*w) for y,w in mask],DARK,.016,8)
            trim=[(.91,0,1.283),(1.01,0,1.277),(1.036,0,1.263),(1.069,.3,1.253),
                  (1.123,.544,1.242),(1.217,.754,1.233),(1.364,.901,1.231),(1.475,.973,1.184)]
            patch([(y,s*u,s*v) for y,u,v in trim],RUBBER,.02,7)
            for j in range(4):
                h=.931+.047*j
                rect(.739*s,1.097*s,h,h+.014,'51585f',.027)
            # Bevelled headlamp with an independent upper red strip.
            patch([(1.209,.871*s,1.217*s),(1.42,.996*s,1.164*s)],'5c6574',.025)
            patch([(1.228,.911*s,1.197*s),(1.405,.999*s,1.151*s)],'192331',.03)
            patch([(1.252,.944*s,1.178*s),(1.349,1.002*s,1.155*s)],'edf5ff',.038,g='headlight')
            rect(1.011*s,1.148*s,1.365,1.395,'ff3c30',.042,g='taillight')
            for k in range(3):
                lamp((1.003+k*.067)*s,1.297,.028,'headlight')
            sill=2.021
            top=3.09
        else:
            patch([(1.953,0,1.022*s),(2.33,0,1.061*s),(2.85,0,1.102*s),(3.09,0,1.112*s),
                   (3.175,0,1.113*s),(3.322,0,1.11*s),(3.454,0,1.041*s),
                   (3.54,0,.875*s),(3.582,0,.636*s),(3.608,0,.342*s),(3.616,0,0)],'111922',.011,8)
            for color,d,pad in [('494b50',.013,0),(RUBBER,.024,.016)]:
                m.face([pt(s*u,v,d) for u,v in [(.432+pad,1.135+pad),
                    (.94-pad,1.17+pad),(.967-pad,1.41-pad),(.432+pad,1.374-pad)]],
                    color,normal=(0,0,1))
            lamp(.539*s,1.268,.071,'taillight')
            lamp(.688*s,1.272,.074,'headlight')
            lamp(.842*s,1.281,.065,'headlight')
            sill=1.997
            top=3.116
        # The narrow pillar between the quarter light and the front window.
        patch([(sill-.017,.384*s,1.028*s),(2.367,.384*s,1.042*s),
               (2.725,.384*s,1.057*s),(top-.033,.388*s,1.064*s),
               (top,.389*s,1.037*s)],RUBBER,.026,5)
        # Upper running lights, side lamps and visor.
        lamp(.901*s,3.218,.068,'headlight')
        patch([(1.237 if express else 1.067,s*.358,s*.372),(1.46,s*.358,s*.372),
               (1.78,s*.358,s*.372),(1.98,s*.358,s*.372)],'090c10',.024,1)
        rect(.367*s,.382*s,1.955,2.65,'080c12',.03)
        rect(.367*s,.382*s,2.65,3.273,'080c12',.03)
    # Central emergency door. Its smaller pane is set deeper than the screen wings.
    y0=1.985 if express else 1.938
    outer=[(y0,-.272,.272),(y0+.054,-.317,.317),(2.363,-.317,.317),
           (2.65,-.317,.317),(3.044,-.312,.312),(3.092,-.274,.274)]
    patch(outer,'485363' if express else '17222d',.022,4)
    patch([(y,-r+.024,r-.024) for y,l,r in outer],RUBBER,.029,4)
    # Over-door destination panel, printed on a luminous group.
    rect(-.657,.657,3.114,3.307,'0e1115',.031,6)
    m.label([pt(x,y,.046) for x,y in [(-.453,3.287),(-.453,3.138),(.453,3.138),(.453,3.287)]],
            spec['line']+'  '+spec['dest'],'ffbc5a','10151b','light')
    if not express:
        rect(-.399,.399,1.038,1.061,'657078',.028)
        rect(-.379,.379,1.062,1.121,'dde1e5',.024)
        rect(-.372,.372,1.761,1.774,'a7b5bb',.028)
    logo(m,pt,1.591 if express else 1.579,GREEN if express else '008646')
    return pt


def _blade(m,pt,express):
    # Parallel-motion pantograph arm with pivot bushes and sprung guide.
    def bar(p,q,r,c,d):
        m.rod(pt(*p,d),pt(*q,d),r,c,n=6)
    for dx in [0,.048]:
        hub=(-.712+dx,1.877 if express else 1.844)
        m.rod(pt(*hub,.048),pt(*hub,.097),.025,RUBBER,n=7)
        m.disc(pt(*hub,.099),(0,0,1),.017,STEEL,n=8)
        bar(hub,(-.909+dx,2.347),.012,RUBBER,.093)
        bar((-.909+dx,2.347),(-.948,2.479),.011,RUBBER,.098)
        m.rod(pt(-.909+dx,2.347,.086),pt(-.909+dx,2.347,.113),.017,'2b3541',n=7)
        m.disc(pt(-.909+dx,2.347,.114),(0,0,1),.009,METAL,n=6)
    bar((-.979,2.145),(-.927,2.812),.015,'0d1015',.105)
    bar((-.969,2.189),(-.926,2.656),.008,'626869',.121)
    m.rod(pt(-.948,2.479,.092),pt(-.948,2.479,.122),.024,'222b32',n=8)
    m.disc(pt(-.948,2.479,.124),(0,0,1),.011,STEEL,n=6)


def front(m,key,root,end):
    express=key=='sz11'
    bottom=2.018 if express else 1.996
    door=(.980,1.843) if express else (.492,1.275)
    mid=(door[0]+door[1])/2
    center=(-.294,.294,bottom-.016 if express else bottom-.042,3.062)
    outside=[(-1.034,-.386,bottom,3.053),(.386,1.034,bottom,3.053)]
    side=[(mid-.208,mid+.208,1.988 if express else 1.919,2.831 if express else 2.813)]
    with _cut_cab(m,root,outside+[center],side):
        f=_build(m,key,root,end)
    for wing in outside:_glazing(m,f,wing,r=.056,depth=.046,n=4,tint='253f575e')
    _glazing(m,f,center,r=.053,depth=.041,n=3,tint='1f3b506a')
    for s in (-1,1):
        def lateral(z,y,d):return (s*(1.42+d),y,root+z)
        _glazing(m,lateral,side[0],side=s,depth=.016,n=1,r=.038)
        # Covered handgrips, drip rail and an over-centre door catch.
        z=root+door[0]+.061
        m.rod((1.423*s,1.544,z),(1.423*s,1.937,z),.013,STEEL,n=7)
        for y in (1.544,1.938):
            m.rod((1.398*s,y,z),(1.427*s,y,z),.017,'394650',n=7)
        m.box(s*1.417,3.054,root+door[0]-.045,s*1.439,3.081,root+door[1]+.052,'80909d')
        for y in (1.226,1.841,2.983):
            x=.361*s
            m.rod(f(x,y-.047,.039),f(x,y+.047,.039),.009,'343f49',n=6)
        for i in range(2):
            m.rod(f(.24*s,1.867+i*.034,.021),f(.308*s,1.867+i*.034,.021),.006,'a7acb0@metal',n=6)
    _lining(m,root,end,3.093,door,1.924 if express else 1.758,False)
    _blade(m,f,express)
