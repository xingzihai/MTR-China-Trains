"""Chongqing straddle monorails. Coordinates in metres, forward is +Z.

A flat QKZ9, rounded QKZ11, and swept CCD3007 have separate formers.
Each front mask is mapped onto the skin, including the off-centre escape
door. The bottom fairings are relieved over the concrete guideway.
"""
from math import pi,cos,sin,sqrt
from bisect import bisect_right
from coaches import side,rounded,stripe

MILK='f2f3ec'
SIL='e1e6e7'
EMERALD='149864'
LIME='60d34f'
INDIGO='1e52b2'
GRAPHITE='535e6a'
BLACK='141820'
GASKET='0a1018'
INOX='a6b0b7'
STOPS2=['大渡口','动物园','杨家坪','大坪','李子坝','牛角沱']
VIEWS='https://www.klwong.dev/trains/crt/monorail.html'
ROUTE2='https://china-emu.cn/UrbanRails/Line/500020/'
MODELS={
 'cq2':dict(city='重庆',line='2号线·六编组',model='QKZ9',number='020281',
     kind='saddle',accent=EMERALD,head=15.5,mid=14.6,nose=2.34,consist='HMMMMT',
     wheelbase=7.30,doors=2,headDoors=2,doorwidth=1.30,
     bands=[(1.048,EMERALD),(2.936,MILK),(3.033,EMERALD),(3.09,MILK)],
     door='bands',start='鱼洞',dest='较场口',via=STOPS2,seatcolor='b0b9ba',pole='658c83',
     sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-479-T.html',VIEWS,ROUTE2],
     note='以六辆编组的经典直面车为原型，分体式前窗下方有一对矩形灯箱。'),
 'cq2n':dict(city='重庆',line='2号线·八编组',model='CCD3007',number='020601',
     kind='saddle',accent='339f57',head=15.5,mid=14.6,nose=2.78,consist='HMMMMMMT',
     wheelbase=7.30,doors=2,headDoors=2,doorwidth=1.40,seatcolor='b4bec2',pole='4b9562',
     bands=[(1.354,'f0f3f0'),(1.485,LIME),(2.97,'f0f3f0'),(3.09,LIME)],
     door='bands',start='较场口',dest='鱼洞',via=STOPS2[::-1],
     sources=['https://china-emu.cn/Trains/UrbanRails/Model/M-872-T.html',
              'https://cq.cri.cn/2022-03-16/3f184fff-792c-b266-5350-647df9a88eb8.html',VIEWS,ROUTE2],
     note='2022 款八辆编组，浅绿色弧带、下探的黑色前脸与斜置灯组。门宽按新车的 1.4 米处理。'),
 'cq3':dict(city='重庆',line='3号线',model='QKZ11',number='030121',
     kind='saddle',accent=INDIGO,head=15.5,mid=14.6,nose=2.72,consist='HMMMMMMT',
     wheelbase=7.30,doors=2,headDoors=2,doorwidth=1.30,
     bands=[(1.033,INDIGO),(2.974,MILK),(3.09,INDIGO)],door='bands',
     start='江北机场T2航站楼',dest='鱼洞',via=['双龙','重庆北站南广场','观音桥','牛角沱','两路口','南坪'],
     seatcolor='a6b2ba',pole='567da9',
     sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-465-T.html',
              'https://www.crrcma.com/product/monorail-for-chongqing-china/',
              'https://2427junction.com/chinachongqingcarqkz11.html',
              'https://china-emu.cn/UrbanRails/Line/500030/'],
     note='蓝白车身，深色前窗两侧有蓝色弧带，圆形前灯配红色 LED 行先屏。采用扩编后的八辆编组。')
}

# Height, centreline setback from coupler and width of the black mask.
# A separate bevel wraps each mask around the shoulder of the respective cab.
PROFILES={
 'cq2':[(.91,.364,1.30),(.96,.364,1.31),(1.046,.364,1.318),(1.18,.364,1.32),
        (1.54,.365,1.32),(1.76,.368,1.32),(2.37,.391,1.32),(2.95,.42,1.32),
        (3.09,.429,1.31),(3.175,.44,1.285),(3.322,.49,1.188),(3.454,.603,1.046),
        (3.54,.784,.79),(3.582,.993,.54),(3.608,1.24,.318),(3.616,1.50,0)],
 'cq2n':[(.91,.312,.057),(.961,.31,.481),(1.036,.299,.743),(1.198,.286,.968),
         (1.414,.287,1.141),(1.612,.313,1.209),(1.77,.335,1.232),(2.12,.408,1.245),
         (2.51,.526,1.247),(2.81,.656,1.255),(2.97,.735,1.262),(3.09,.812,1.257),
         (3.175,.875,1.245),(3.322,.997,1.202),(3.454,1.164,1.133),
         (3.54,1.345,.969),(3.582,1.514,.711),(3.608,1.754,.45),(3.616,2.117,0)],
 'cq3':[(.91,.36,1.215),(1.01,.357,1.27),(1.128,.352,1.27),(1.56,.34,1.273),
        (1.81,.354,1.275),(2.14,.393,1.28),(2.46,.461,1.285),(2.794,.56,1.285),
        (2.974,.639,1.28),(3.09,.712,1.266),(3.175,.777,1.244),(3.322,.924,1.211),
        (3.454,1.115,1.123),(3.54,1.297,.946),(3.582,1.47,.734),
        (3.608,1.633,.43),(3.616,1.982,0)]}
ROOF={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}

def desk(key):
    """A clear view through the large pane beside the evacuation door."""
    return {'cq2':1.18,'cq2n':1.22,'cq3':1.25}[key],-.53

def _smooth(table,segment,f,col):
    # Shape-preserving Hermite spline. The nonuniform contour stations
    # are densest where the crown rolls down into the windscreen header.
    def slope(j):
        a,b=table[j:j+2]
        return (b[col]-a[col])/(b[0]-a[0])
    def tangent(j):
        if not j:return slope(0)
        if j==len(table)-1:return slope(j-1)
        a,b=slope(j-1),slope(j)
        return 2*a*b/(a+b) if a*b>0 else 0.
    a,b=table[segment:segment+2]
    return (a[col]+(b[col]-a[col])*f*f*(3-2*f)+
            (b[0]-a[0])*f*(1-f)*((1-f)*tangent(segment)-f*tangent(segment+1)))

def _sections(key):
    p=PROFILES[key]
    skin=[]
    for i,(a,b) in enumerate(zip(p,p[1:])):
        # Linear width at the crown meets the long body's matching eave.
        steps=1 if a[0]<1.54 and key=='cq2' else 2
        samples=[j/steps for j in range(steps)]
        samples.extend((y-a[0])/(b[0]-a[0]) for y in (1.80,2.78) if a[0]<y<b[0])
        for f in sorted(set(samples)):
            y=a[0]+f*(b[0]-a[0])
            if abs(y-1.8)<1e-8:y=1.8
            if abs(y-2.78)<1e-8:y=2.78
            setback=_smooth(p,i,f,1)
            x=ROOF.get(a[0],1.42)*(1-f)+ROOF.get(b[0],1.42)*f
            mask=min(_smooth(p,i,f,2),x-.008)
            skin.append((y,setback,mask,x))
    skin.append((*p[-1],0))
    return skin

def skin(m,key,b,tip):
    early=key=='cq2'
    blue=key=='cq3'
    paint=INDIGO if blue else EMERALD if early else LIME
    formers=_sections(key)
    rows=[]
    inner=(0,.16,.32,.473,.611,.744,.85,.925,1.)
    shoulder=(.085,.16,.235,.31,.405,.50,.606,.72,.81,.89,.952,1.)
    edge=len(inner)-1
    wall=edge+len(shoulder)
    for y,d,face,w in formers:
        bow=.047 if early else .158 if blue else .223
        r=[(face*t,tip-d-bow*t*t) for t in inner]
        arc=.225 if early else .427 if blue else .468
        for t in shoulder:
            r.append((face+(w-face)*sin(t*pi/2),tip-d-bow-arc*(1-cos(t*pi/2))))
        if key=='cq2n' and y<1.81:
            # Blend the narrow lower valance into the fully rounded brow.
            amount=min(1,max(0,(1.81-y)/.36))
            def lower(x):
                t=max(0,(x-1.197)/.223)
                return tip-d-.223*(x/1.209)**2-.387*(1-sqrt(max(0,1-t*t)))
            r=[(x,z+(lower(x)-z)*amount) for x,z in r]
        if y==3.616: r=[(0,max(b,z)) for _,z in r]
        r.append((w,b))
        rows.append(r)
    for s in (-1,1):
        for i in range(len(rows)-1):
            y,Y=formers[i][0],formers[i+1][0]
            for j in range(len(rows[i])-1):
                panel=BLACK
                if j>=edge:
                    if early:
                        panel=EMERALD if y<1.046 or (2.95<=y<3.09) else MILK
                    elif blue:
                        panel=MILK if j<edge+2 or (j==wall and 1.01<=y<2.974) or y>=3.322 else INDIGO
                    elif j<edge+2 or j==wall and 1.036<=y<2.97 or y<1.414 or y>=3.454:
                        panel='f0f3f0'
                    else:
                        panel=paint
                elif early:
                    panel=MILK if y<.96 or y>=3.454 else EMERALD if y<1.046 else '30343b' if y<1.54 else BLACK
                points=[(s*rows[a][k][0],formers[a][0],rows[a][k][1]) for a,k in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
                if j==wall and y>=1.80 and Y<=2.78:
                    # The driver's drop window and fixed quarter-light are
                    # through openings, bounded by a narrow vertical post.
                    for aa,bb,cc,dd in [(b,b+.232,b,b+.232),(b+.708,b+.996,b+.708,b+.996),
                                     (rows[i][j][1]-.085,rows[i][j][1],rows[i+1][j][1]-.085,rows[i+1][j][1])]:
                        m.face([(s*1.42,y,aa),(s*1.42,y,bb),(s*1.42,Y,dd),(s*1.42,Y,cc)],panel,normal=(s,0,0))
                    continue
                m.face(points,panel,normal=(s,1,1))
                if j<wall and y>=1.54 and y<3.09:
                    m.face([(x*.982,Y0,z-.032) for x,Y0,z in points],'35404b',normal=(-s,-1,-1))
    def point(x,y,o=.009):
        z=abs(x)
        i=max(0,min(len(rows)-2,bisect_right(formers,(y,100))-1))
        t=(y-formers[i][0])/(formers[i+1][0]-formers[i][0])
        def mix(j,k):return tuple(a+(b-a)*t for a,b in zip(rows[i][j],rows[i+1][k]))
        j=next(n for n in range(wall) if mix(n+1,n+1)[0]>=z-1.e-8)
        f=mix(j,j+1)
        (l,v),(h,w)=(mix(j,j),f) if z<f[0] and t>0 else (f,mix(j+1,j+1))
        return x,y,v+(w-v)*(z-l)/max(.000001,h-l)+o
    return point,rows[0],[(v[0],r[wall][1]) for v,r in zip(formers,rows) if 1.8<=v[0]<=2.78]

def apron(m,key,b,tip,sill):
    modern=key=='cq2n'
    blue=key=='cq3'
    # Angular cheeks either side of a recessed coupling box. The cheeks
    # straddle the guideway and turn back beneath the driving compartment.
    for s in (-1,1):
        prof=[(.09,.698,1.133,.747),(.184,.594,1.274,.632),
              (.355,.488,1.359,.52),(.539,.442,1.408,.409),
              (.754,.401,1.42,.362),(.91,.371,1.42,.318 if modern else .371)]
        def arch(line):
            y,x,X,d=line
            return [(s*a,y,tip-e) for a,e in [(x,d+.04),(x+.19,d+.054),
                (X*.83,d+.14),(X*.936,d+.229),(X*.98,d+.386),(X,d+.563),(X,tip-b)]]
        for row,nxt in zip(prof,prof[1:]):
            t,u=arch(row),arch(nxt)
            if nxt is prof[-1]:
                # Stitch the upper edge to the exact bottom of the nose shell.
                x0=nxt[1]
                i=next(i for i,(x,z) in enumerate(sill) if x>x0)
                x,z=sill[i-1]
                X,Z=sill[i]
                u=[(s*x0,.91,z+(Z-z)*(x0-x)/(X-x))]
                u.extend((s*x,.91,z) for x,z in sill[i:])
                j=0
                for k in range(len(u)-1):
                    while j<5 and s*t[j+1][0]<=s*u[k+1][0]:
                        m.face([t[j],t[j+1],u[k]],SIL if modern else GRAPHITE,normal=(s,-1,1))
                        j+=1
                    col=SIL if modern else INDIGO if blue and j>=4 else GRAPHITE
                    m.face([t[j],u[k+1],u[k]],col,normal=(s,-1,1))
                for k in range(j,6):
                    m.face([t[k],t[k+1],u[-1]],col,normal=(s,-1,1))
            else:
                for j in range(6):
                    m.face([t[j],t[j+1],u[j+1],u[j]],SIL if modern else GRAPHITE,normal=(s,-1,1))
            m.face([t[0],u[0],(u[0][0],u[0][1],tip-1.14),(t[0][0],t[0][1],tip-1.14)],'313942',normal=(-s,0,0))
        m.face(arch(prof[0])+[(s*.676,.09,b)],'343d4a',normal=(0,-1,0))
        m.box(s*.692,.083,b,s*1.104,.147,tip-1.093,GRAPHITE)
        m.box(.469*s,.31,b,1.247*s,.863,tip-1.116,GRAPHITE)
        for j in range(4):
            stripe(m,s,b+.214,b+.804,.461+.059*j,.484+.059*j,'36434c',1.421)
        m.box(.407*s,.481,tip-.703,.456*s,.846,tip-.461,'252c36')
        m.rod((s*.321,.54,tip-.712),(s*.333,.541,tip-.353),.044,'89929a',n=8)
    m.box(-.522,.311,tip-1.201,.522,.983,tip-.824,BLACK)
    m.box(-.547,.347,tip-.991,.547,.402,tip-.551,'3c4650')
    m.box(-1.22,.846,b,1.22,.919,tip-.483,GRAPHITE)
    m.box(-.434,.823,tip-.682,.434,.917,tip-.348 if modern else tip-.381,GRAPHITE)
    m.box(-1.249,.87,tip-.943,1.249,.914,tip-.579 if modern else tip-.499,SIL if modern else GRAPHITE)
    m.rod((0,.619,tip-.848),(0,.619,tip-.167),.136,GRAPHITE,n=10)
    m.box(-.212,.481,tip-.23,.212,.766,tip-.071,'485361')
    m.box(-.166,.496,tip-.118,.154,.722,tip-.04,INOX)
    m.disc((-.056,.604,tip-.036),(0,0,1),.093,BLACK)
    m.box(.072,.553,tip-.068,.134,.685,tip-.004,'646866')


def driver(m,key,b,sections):
    early=key=='cq2'
    new=key=='cq2n'
    color=LIME if new else INDIGO if not early else EMERALD
    for s in (-1,1):
        z=b+.47
        # Recessed latch and flush slab fitted around the glazed opening.
        for x,w,h,c in [(1.424,.815,1.955,'69727c'),(1.427,.787,1.930,MILK)]:
            for lo,hi in [(1.967-h/2,1.8),(2.78,1.967+h/2)]:
                stripe(m,s,z-w/2,z+w/2,lo,hi,c,x)
            for end in (-1,1):
                lo,hi=sorted([z+end*.238,z+end*w/2])
                stripe(m,s,lo,hi,1.8,2.78,c,x)
        for i,(a,c) in enumerate(((b+.232,b+.708),(b+.996,None))):
            def edges(j):
                y,limit=sections[j]
                return (a,c if c else limit-.085,y)
            for j in range(len(sections)-1):
                left,right,y=edges(j)
                L,R,Y=edges(j+1)
                for x,clr,d in ((1.404,'21465c69',s),(1.397,'6594ab28',-s)):
                    m.face([(x*s,y,left),(x*s,y,right),(x*s,Y,R),(x*s,Y,L)],clr,'glass',(d,0,0))
                for z1,z2,t in ((left,L,-1),(right,R,1)):
                    m.face([(1.394*s,y,z1),(1.439*s,y,z1),(1.439*s,Y,z2),(1.394*s,Y,z2)],'495864',normal=(0,0,-t))
                    m.face([(1.439*s,y,z1-.016*t),(1.439*s,y,z1+.038*t),
                            (1.439*s,Y,z2+.038*t),(1.439*s,Y,z2-.016*t)],GASKET,normal=(s,0,0))
                    m.face([(1.44*s,y,z1+.026*t),(1.44*s,y,z1+.039*t),
                            (1.44*s,Y,z2+.039*t),(1.44*s,Y,z2+.026*t)],INOX,normal=(s,0,0))
            for j in (0,-1):
                lo,hi,y=edges(j)
                m.box(s*1.391,y-.031,lo-.031,s*1.442,y+.032,hi+.031,GASKET)
                stripe(m,s,lo-.019,hi+.02,y-.022,y-.012,'778691',1.443)
        m.box(s*1.387,2.459,z-.236,s*1.441,2.49,z+.236,'929fa7')
        stripe(m,s,z-.366,z-.271,1.473,1.679,GRAPHITE,1.431)
        stripe(m,s,z-.355,z-.284,1.49,1.647,GASKET,1.435)
        m.rod((s*1.453,1.399,z-.317),(s*1.453,1.756,z-.317),.016,'8c969f',n=6)
        for y in (1.399,1.756):
            m.rod((s*1.427,y,z-.317),(s*1.459,y,z-.317),.031,'87939b')
        m.box(s*1.386,.907,z-.386,s*1.453,.932,z+.403,INOX)
        for j in range(2):
            stripe(m,s,b+.019,b+.082,1.34+j*1.313,1.471+j*1.313,INOX,1.439)
        if not early:
            for (y,edge),(Y,Edge) in zip(sections,sections[1:]):
                m.face([(s*1.428,y,edge-.056),(s*1.428,y,edge),
                        (s*1.428,Y,Edge),(s*1.428,Y,Edge-.056)],color,normal=(s,0,0))
        # Service camera shroud and a small lens, just aft of the A-pillar.
        m.box(s*1.415,2.916,b+.903,s*1.443,3.014,b+1.08,GRAPHITE)
        m.rod((s*1.432,2.953,b+1.011),(s*1.438,2.909,b+.916),.031,'3f4752',n=8)
        m.disc((s*1.438,2.908,b+.914),(.06*s,-.46,-1),.021,'132533')

def front(m,key,b,tip):
    from aperture import cut
    u=MODELS[key]
    early=key=='cq2'
    blue=key=='cq3'
    new=key=='cq2n'
    cx=.296 if not early else .37
    panes=[(-.694 if early else -.65,2.32,1.089 if early else 1.013,.998 if early else 1.041),
           (cx,2.238,.49 if new else .539,1.15),
           (1.034 if early else .964,2.29,.397 if early else .309,.944 if early else 1.03)]
    def quad(points,c,o=.016,g='body'):
        m.face([at(x,y,o) for x,y in points],c,g,(0,0,1))
    def panel(x,y,w,h,r,c,o=.016,g='body',slant=0):
        n=max(1,int(w/.158))
        r=min(r,.45*h)
        ys=[-h/2,-h/2+r,0,h/2-r,h/2]
        if h>.6:ys=sorted(ys+[-h*.25,h*.25])
        last=None
        for dy in ys:
            half=w/2-(r if abs(dy)==h/2 else 0)
            row=[(x+half*(2*i/n-1)+slant*dy,y+dy) for i in range(n+1)]
            if last:
                for i in range(n):quad([last[i],last[i+1],row[i+1],row[i]],c,o,g)
            last=row
    def label(x,y,w,h,txt,fg,bg,g='body',font='bold'):
        pts=[at(x+xx*w/2,y+yy*h/2,.046) for xx,yy in [(-1,1),(-1,-1),(1,-1),(1,1)]]
        m.label(pts,txt,fg,bg,g,font)
    def slant(i):
        return (.069,0,-.071)[i] if new else 0.
    def outline(i,gap,r):
        x,y,w,h=panes[i]
        points=[]
        for j,(s,t) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(4):
                a=(j+k/3)*pi/2
                dy=t*(h/2-r+gap)+r*sin(a)
                points.append((x+s*(w/2-r+gap)+r*cos(a)+slant(i)*dy,y+dy))
        return points
    # Cut all three apertures in the roll-formed nose and its inner lining.
    # Leave the door post intact so the driver's window is offset to one side.
    openings=[]
    for i,(x,y,w,h) in enumerate(panes):
        openings.append([(x+sx*(w/2+.004)+slant(i)*sy*h/2,y+sy*(h/2+.004))
                         for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    with cut(m,b,openings):
        at,sill,sections=skin(m,key,b,tip)
        panel(cx,2.11,.733,2.021,.07,'46505a',.016)
        panel(cx,2.11,.698,1.994,.065,'131a22',.023)
    apron(m,key,b,tip,sill)
    driver(m,key,b,sections)
    for i,(x,y,w,h) in enumerate(panes):
        # Recessed laminated windows, shaped gaskets and the inside reveal.
        last=None
        for gap,r,z,c in [(.034,.068,-.056,None),(.033,.067,.024,'272e38'),
                (.025,.062,.031,'53606a'),(.010,.048,.036,GASKET),
                (-.007,.044,.029,'19242b'),(-.007,.044,-.064,'34404d'),
                (.046,.069,-.061,'454d56')]:
            pts=[at(X,Y,z) for X,Y in outline(i,gap,r)]
            if last:
                for j,P in enumerate(pts):
                    m.face([last[j-1],last[j],P,pts[j-1]],c,'body' if z>0 else 'interior',
                           (0,0,1 if z>0 else -1))
            last=pts
        # The glass follows the formers independently of the gasket.
        n=max(3,round(w/.118))
        rise=[y-h/2]+[Y for Y,*_ in _sections(key) if y-h/2<Y<y+h/2]+[y+h/2]
        for Y,H in zip(rise,rise[1:]):
            for j in range(n):
                shape=[(x+(k/n-.5)*w+slant(i)*(A-y),A) for k,A in ((j,Y),(j+1,Y),(j+1,H),(j,H))]
                for z,c,s in ((.014,'223e5267',1),(.003,'8ab4c923',-1)):
                    m.face([at(X,T,z) for X,T in shape],c,'glass',(0,0,s))
        # Header shade in the upper frit band stays above the sightline.
        panel(x+slant(i)*(h/2-.039),y+h/2-.039,w-.05,.049,.007,'20394c',.019,slant=slant(i))
        panel(x+slant(i)*(h/2-.061),y+h/2-.061,w-.052,.006,.002,'74868b',.024,slant=slant(i))
    # Recessed emergency-release handle, pivot hinges and fasteners.
    for Y in (1.294,1.975,2.772):
        x=cx+.349
        m.rod(at(x,Y-.054,.036),at(x,Y+.054,.036),.017,'687582',n=7)
        for y in (Y-.038,Y+.038):
            m.disc(at(x,y,.057),(0,0,1),.011,'c6cbd3',n=8)
    panel(cx-.299,1.589,.072,.127,.021,'77828b',.036)
    panel(cx-.299,1.589,.048,.106,.014,GASKET,.044)
    m.rod(at(cx-.306,1.548,.061),at(cx-.306,1.622,.061),.009,'bac5cc',n=6)
    # Parallel wiper linkage, spindle and segmented elastomer blade.
    for off in (0,.038):
        m.rod(at(-.873+off,1.651,.079),at(-.438+off,2.126,.07),.012,'141a1e',n=6)
        m.rod(at(-.873+off,1.651,.035),at(-.873+off,1.651,.086),.023,'46515a',n=6)
    sweep=[(-.719,1.902),(-.552,2.108),(-.391,2.319),(-.23,2.534)]
    for (x,y),(X,Y) in zip(sweep,sweep[1:]):
        m.rod(at(x,y,.059),at(X,Y,.059),.012,GASKET,n=6)
        m.rod(at(x-.015,y,.062),at(X-.015,Y,.062),.005,'6d7882',n=5)
    m.rod(at(-.441,2.125,.069),at(-.505,2.176,.069),.018,'343c40',n=6)
    m.disc(at(-.865,1.648,.096),(0,0,1),.028,'949da4',n=8)
    m.disc(at(-.865,1.648,.101),(0,0,1),.017,'363c40',n=6)
    panel(-.66,2.978,.813,.195,.031,'070e12',.019)
    label(-.665,2.974,.17*len(u['dest']),.127,u['dest'],'ff5a48','100f16','light')
    # The white oval line badge sits immediately over the unit number.
    badge=cx if not early else -.071
    y=1.379 if early else 1.394
    pts=[(badge+.258*cos(j*pi/24),y+.085*sin(j*pi/24)) for j in range(48)]
    quad(pts,MILK,.036)
    label(badge,y,.344,.104,'CRT '+('3' if blue else '2'),'146497' if blue else '117556',MILK,font='din')
    label(badge,y-.173,.491,.109,u['number'],'f3f5ef','30343b' if early else '131a22',font='din')
    for s in (-1,1):
        if early:
            panel(s*.973,1.226,.462,.275,.043,'454d52',.01)
            panel(s*.973,1.226,.44,.253,.028,'141c22')
            panel(s*.973,1.221,.391,.197,.024,'72797b',.026)
            panel(s*.903,1.223,.195,.142,.014,'d6d6bf',.032)
            panel(s*.903,1.223,.176,.121,.014,'fff5ce',.04,'headlight')
            panel(s*1.086,1.225,.094,.116,.016,'79252d',.034)
            panel(s*1.086,1.225,.085,.098,.01,'ff3122',.042,'taillight')
            for step in range(-2,3):
                x=s*(.903+.03*step)
                quad([(x,1.162),(x+.004,1.162),(x+.004,1.28),(x,1.28)],'b5b4a4',.048)
            for x in (.792,1.158):
                for y in (1.142,1.301):
                    m.disc(at(s*x,y,.046),(0,0,1),.008,'dcdee5',n=6)
        elif blue:
            for x,r in ((.928,.113),(1.119,.07)):
                normal=(s*.19,0,1)
                m.rod(at(x*s,1.36,.004),at(x*s,1.36,.018),r+.022,'798791',n=22)
                m.rod(at(x*s,1.36,.017),at(x*s,1.36,.026),r,'313643',n=20)
                m.disc(at(x*s,1.36,.039),normal,r*.816,'e0dbce' if x<1 else '9f393f',n=20)
                m.disc(at(x*s,1.36,.046),normal,r*.756,'fff5da' if x<1 else 'fc3331','headlight' if x<1 else 'taillight',n=20)
                for t in (-1,1):
                    m.disc(at((x+t*r*.85)*s,1.36,.05),normal,.008,'bbc1c7',n=6)
        else:
            for d,c in ((0,INOX),(.027,'283442')):
                pts=[(s*x,Y) for x,Y in [(.827+d,1.254+d),(1.039-d,1.443),(1.091-d,1.746-d),(.937+d,1.673-d)]]
                quad(pts,c,.019+d)
            for x,Y,mode,col in ((.925,1.438,'taillight','ff3c32'),(.981,1.593,'headlight','fff6d7')):
                m.rod(at(x*s,Y,.026),at(x*s,Y,.053),.071,INOX,n=18)
                m.disc(at(x*s,Y,.066),(s*.168,0,1),.056,'a54049' if mode=='taillight' else 'dae1ec',n=12)
                m.disc(at(x*s,Y,.074),(s*.168,0,1),.052,col,mode,n=16)
    m.box(-.082,3.598,b+.143,.082,3.645,b+.271,GRAPHITE)
    m.rod((0,3.634,b+.209),(0,3.758,b+.209),.021,BLACK,n=6)

def decorate(m,key,s,lo,hi,cab):
    length=hi-lo
    if length<1.19:return
    # The first-generation six-car stock has a stepped green stripe
    # immediately below the windows. New stock has a tapering graphic.
    if key=='cq2':
        stripe(m,s,lo,hi,1.672,1.783,EMERALD,1.424)
        stripe(m,s,lo,hi,1.647,1.671,'70c3b4',1.424)
    elif key=='cq2n' and length>3:
        for i in range(16):
            def band(t,upper):
                return (s*1.427,1.483+.11*sin(2*pi*t)+upper*.132*sin(pi*t),lo+t*length)
            m.face([band(i/16,0),band((i+1)/16,0),band((i+1)/16,1),band(i/16,1)],'259260',normal=(s,0,0))
    for z in (lo+.084,hi-.084):
        stripe(m,s,z-.025,z+.025,1.102,1.129,'65707a',1.426)
    if length>4:
        z=(hi+lo)*.5
        m.label(side(s,z,1.228,1.234,.159,1.43),'重庆轨道交通','347595' if key=='cq3' else '16795a','f0f3f0' if key=='cq2n' else MILK)
