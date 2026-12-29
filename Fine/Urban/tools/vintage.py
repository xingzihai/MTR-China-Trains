"""Two hand-built, double-ended northeastern streetcars. Artwork in the local vehicle axes."""
from math import cos, sin, hypot, pi
from coaches import side, stripe

GREEN='176440'
YELLOW='f7c03d'
FIR='114737'
PATINA='133730'
CREAM='f6e2ab'
GOLD='dbaa52'
BRASS='c79449'
IRON='353c3c'
WOOD='76442e'
OAK='a2693b'
RIM='241f1c'
GRAIN='7b4d2e@wood'
CHROME='a7acb0@metal'
STEEL='96958b'
ROOF='757977'

MODELS={
 'dlold':dict(city='大连',line='201路',kind='heritage',model='DL3000 百年电车',number='3001',
        accent=GREEN,head=13.8,mid=13.8,nose=1.47,consist='R',doors=2,headDoors=2,doorwidth=1.12,
        bands=[(1.003,'144733'),(1.758,GREEN),(1.795,'104932'),(3.09,YELLOW)],
        door='bands',seat='long',seatcolor='a06234',pole='b58a55',noNumber=True,
        start='兴工街',dest='华乐广场',via=['五一广场','东关街','大连火车站','民主广场','三八广场','寺儿沟'],
        note='取材于黄绿相间的 3001 号老电车。三片式木框风挡、单圆灯和弧形防护栅，配兴工街至华乐广场方向牌。',
        sources=['https://china-emu.cn/Trains/UrbanRails/Model/M-161-T.html',
                 'https://finance.cnr.cn/jjgd/20260220/t20260220_527531485.shtml',
                 'https://zhrail.huijiwiki.com/wiki/大连有轨电车201路']),
 'ccold':dict(city='长春',line='54路',kind='heritage',model='文旅复古专列',number='54',
        accent='285d48',head=16.,mid=16.,nose=1.68,consist='R',doors=2,headDoors=2,doorwidth=1.20,
        bands=[(1.048,PATINA),(1.082,GOLD),(1.682,FIR),(1.719,GOLD),(1.83,FIR),(2.863,CREAM),
               (2.96,FIR),(2.987,GOLD),(3.09,FIR)],
        door='bands',seat='row',seatcolor='8f4136',pole='b38644',noNumber=True,
        start='长影',dest='西安大路',via=['湖西路','宽平大桥','创业大街','南阳路','景阳大路'],
        note='以 54 路文旅专列的复古绿皮车为原型，配金色双腰线、酒红窗帘与暖光小台灯。站名取自沿线。',
        sources=['https://www.thepaper.cn/newsDetail_forward_32807952',
                 'https://www.chinabuses.com/keyun/2026/0507/article_118941.html',
                 'https://ccbus.huijiwiki.com/wiki/54路'])
}

def desk(key):
    # 54 has a split windshield. Offset the driving position to its right.
    return (.948,.302) if key=='ccold' else (.853,0.)

def _roundrect(w,h,r,n=4):
    for i,(x,y) in enumerate(((w-r,h-r),(-w+r,h-r),(-w+r,-h+r),(w-r,-h+r))):
        for j in range(n+1):
            a=(i+j/n)*pi*.5
            yield x+r*cos(a),y+r*sin(a)

def _fillet(points,steps=3):
    """Cubic interpolant. Stops remain at the actual section survey points."""
    for i,(p,q) in enumerate(zip(points,points[1:])):
        a=points[i-1] if i else p
        b=points[i+2] if i+2<len(points) else q
        for j in range(steps):
            t=j/steps
            h=t*t*(3-2*t)
            yield tuple((1-h)*x+h*y+.5*t*(1-t)*((1-t)*(y-w)-t*(z-x))
                        for w,x,y,z in zip(a,p,q,b))
    yield points[-1]

def _mirror(m,s,x,y,z,brass=False):
    """An angled backing, inset silvered glass and a rounded cast edge."""
    def P(u,v,d):
        return (s*(x+u*.82+d*.572),y+v,z-u*.572+d*.82)
    w=.083
    h=.139
    trim='967848' if brass else '626966'
    front=[P(u,v,.032) for u,v in _roundrect(w-.007,h-.007,.029)]
    back=[P(u,v,-.024) for u,v in _roundrect(w,h,.029)]
    lip=[P(u,v,-.026) for u,v in _roundrect(w-.014,h-.014,.019)]
    glass=[P(u,v,-.021) for u,v in _roundrect(w-.019,h-.019,.015)]
    m.face(front,IRON,normal=(s*.572,0,.82))
    m.face(glass,CHROME,normal=(-s*.572,0,-.82))
    for a,b,c in [(front,back,IRON),(back,lip,trim),(lip,glass,RIM)]:
        for i in range(len(a)):
            n=(s*(a[i][0]*s-x),a[i][1]-y,a[i][2]-z) if a is front else (-s*.572,0,-.82)
            m.face([a[i-1],a[i],b[i],b[i-1]],c,normal=n)
    m.disc(P(0,.087,.034),(s*.572,0,.82),.018,trim,n=8)

def _windshield(m,p,q,low,high,cc,transom):
    """Glazed opening in its own local frame with inset mullions and bottom rail."""
    x,z=p
    dx,dz=q[0]-x,q[1]-z
    length=hypot(dx,dz)
    dx/=length
    dz/=length
    normal=(-dz,0,dx)
    def pos(u,y,d):
        return (x+u*dx-d*dz,y,z+u*dz+d*dx)
    def rim(inset,depth,r):
        return [pos(u+length*.5,y+(low+high)*.5,depth) for u,y in _roundrect(length*.5-inset,(high-low)*.5-inset,r,3)]
    def trim(a,b,c):
        for i in range(len(a)):
            m.face((a[i-1],a[i],b[i],b[i-1]),c,normal=normal)
    frame=FIR if cc else YELLOW
    a=rim(0,0,0)
    b=rim(.028,.019,.037)
    c=rim(.045,.017,.044)
    d=rim(.062,.008,.042)
    e=rim(.068,-.01,.041)
    trim(a,b,frame)
    trim(b,c,BRASS if cc else 'd99335')
    trim(c,d,GRAIN)
    trim(d,e,RIM)
    # Recessed varnished mullion on the driver's side of each window.
    k=rim(.048,-.046,.046)
    o=rim(.0,-.047,.0)
    for i in range(len(a)):
        m.face([e[i-1],e[i],k[i],k[i-1]],'997148','interior',(dz,0,-dx))
        m.face([k[i-1],k[i],o[i],o[i-1]],GRAIN,'interior',(dz,0,-dx))
    m.face(e,'24445057','glass',normal)
    m.face(rim(.068,-.012,.041),'8fb5c31b','glass',(dz,0,-dx))
    if transom:
        for y,dy,c in [(high-.156,.03,WOOD),(high-.125,.013,OAK)]:
            m.face([pos(u,v,.009) for u,v in [(.053,y),(length-.053,y),(length-.053,y+dy),(.053,y+dy)]],c,normal=normal)
    m.face([pos(u,v,-.004) for u,v in [(.081,high-.095),(length-.081,high-.095),
                   (length-.081,high-.133),(.081,high-.133)]],'bfe2ea4c','glass',normal)
    m.rod(pos(.05,low+.025,.023),pos(length-.05,low+.025,.023),.019,WOOD,n=7)
    # Brass sash lock, screw heads and a finger lift.
    for u in (.033,length-.033):
        for y in (low+.104,high-.105):
            m.disc(pos(u,y,.022),normal,.009,'f8ce89' if cc else 'd5c18f',n=6)
    if length>.44:
        middle=length*.5
        m.rod(pos(middle-.073,low+.044,-.056),pos(middle+.073,low+.044,-.056),.012,BRASS,'interior',6)
        for sign in (-1,1):
            u=middle+.073*sign
            m.disc(pos(u,low+.044,-.058),(dz,0,-dx),.021,GOLD,'interior',n=8)


def _sign(m,x,y,z,w,h,txt,fg,bg,font='bold',group='body'):
    m.label([(x+i*w/2,y+j*h/2,z) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],txt,fg,bg,group,font)

def _lens(m,x,y,z,r,group):
    """Cast housing, rolled bronze rim, retaining screws and ribbed lens."""
    big=group=='headlight'
    n=24 if big else 14
    # Ranges along Z from -.046 to .118. Curvature is independent of lamp diameter.
    rings=[(-.046,.935,IRON),(.068,1.,IRON),(.085,.981,BRASS if big else STEEL),
           (.103,.917,'f9d795' if big else 'bbb9ac'),(.107,.839,'655038'),
           (.099,.791,RIM),(.106,.72,'eee3bd' if big else '781511')]
    def pt(j,d,k):
        a=2*pi*j/n
        return (x+r*k*cos(a),y+r*k*sin(a),z+d)
    for j in range(n):
        for ((d,k,_),(D,K,c)) in zip(rings,rings[1:]):
            m.face([pt(j,d,k),pt(j+1,d,k),pt(j+1,D,K),pt(j,D,K)],c)
    m.disc((x,y,z+.107),(0,0,1),r*.721,'bbad89' if big else '861828',n=n)
    m.disc((x,y,z+.111),(0,0,1),r*.713,'fff6d8' if big else 'ff3022',group,n=n)
    # Prismatic ribs don't cover the whole lens when lit.
    for j in range(-3,4):
        X=x+j*r*.184
        v=r*(.676**2-(j*.184)**2)**.5
        m.face([(X-r*.012,y-v,z+.115),(X+r*.012,y-v,z+.115),
                (X+r*.012,y+v,z+.115),(X-r*.012,y+v,z+.115)],
               'efe0ad' if big else 'e35532',normal=(0,0,1))
    if big:
        for i in range(0,n,4):
            m.disc(pt(i,.109,.883),(0,0,1),r*.038,'5b584a',n=7)
    m.disc((x-r*.248,y+r*.262,z+.118),(0,0,1),r*.142,'fffef2' if big else 'ff9971',n=9)

def _hood(m,z,cc):
    central=.68 if cc else .428
    low,high=(2.856,3.18) if cc else (2.896,3.259)
    m.box(-central-.022,low-.016,z-.24,central+.022,high+.018,z+.04,IRON)
    m.box(-central,low,z+.037,central,high,z+.061,BRASS if cc else 'f6b42b')
    m.box(-central+.032,low+.031,z+.062,central-.032,high-.027,z+.066,'202927')
    m.box(-central-.034,high+.013,z-.22,central+.034,high+.041,z+.105,PATINA if cc else '595f5e')
    for side in (-1,1):
        for y in (low+.055,high-.053):
            m.disc((side*(central-.051),y,z+.067),(0,0,1),.014,STEEL,n=6)
        m.rod((side*(central+.014),low-.069,z-.164),(side*(central+.014),high-.084,z-.049),.021,IRON, n=6)
    if cc:
        _sign(m,0,(low+high)/2,z+.069,1.15,.199,'54  文旅专列','ffe0a1','202927','bold','light')
    else:
        _sign(m,0,(low+high)/2,z+.069,.60,.254,'201','fff7d8','202927','din','light')

def _wiper(m,z,x,h,tip,low,direction):
    """A sprung arm with a separate shoe, parked close to the glazing edge."""
    from detail.parts import turned,bend
    def p(u,v,d):return (direction*u,v,z+d)
    turned(m,p(x,h,.001),(0,0,1),[(0,.037,IRON),(.026,.038,IRON),
           (.031,.032,BRASS),(.051,.022,RIM),(.06,.015,BRASS)],'body',13)
    # A small link connects the sprung blade to the offset motor shaft.
    bend(m,[p(x,h,.048),p(x+(tip-x)*.42,h-(h-low)*.27,.057),
            p(x+(tip-x)*.87,low+.113,.061),p(tip,low,.048)],.011,IRON,'body',7)
    a,b=p(tip-.061,low+.218,.028),p(tip+.053,low-.19,.026)
    m.rod(a,b,.013,'191e1e',n=7)
    bend(m,[p(tip-.051,low+.179,.035),p(tip-.014,low+.069,.049),
            p(tip+.013,low-.047,.048),p(tip+.039,low-.141,.034)],.008,RIM,'body',6)
    m.rod(p(tip,low,.019),p(tip,low,.066),.018,IRON,n=9)
    m.disc(p(tip,low,.068),(0,0,1),.009,BRASS,n=6)


def _guard(m,z,cc):
    """Sweep bars and a bowed, braced steel bumper."""
    for s in (-1,1):
        m.box(.74*s,.574,z-.638,.833*s,.987,z-.148,IRON)
        for y,d,r in [(.411,.189,.034),(.535,.15,.024),(.72,.116,.03)]:
            p=(0,y,z+d)
            for k in range(1,10):
                t=k/9
                q=(1.217*t*s,y,z+d-.264*t*t)
                m.rod(p,q,r,IRON,n=5)
                p=q
        for u in (.253,.871,1.183):
            a=(s*u,.444,z+.185-.264*(u/1.217)**2)
            b=(s*u,.757,z+.167-.169*u*u)
            m.rod(a,b,.02,IRON,n=7)
            m.rod(b,(s*u,.912,z-.312),.038,IRON,n=6)
        for i in range(7):
            t=(i+.5)/7
            def part(y,d): return (1.206*s*t,y,z+d-.264*t*t)
            m.rod(part(.412,.179),part(.748,.112),.018,'464748',n=5)
        for k in range(12):
            x,X=k*.10375,(k+1)*.10375
            zz=lambda x:z+.172-.169*x*x
            for bottom,top,color in [(.713,.756,RIM),(.756,.885,'666c6d' if cc else '394147'),(.885,.915,CHROME)]:
                m.face([(s*x,bottom,zz(x)),(s*X,bottom,zz(X)),(s*X,top,zz(X)),(s*x,top,zz(x))],color,normal=(.2*s,0,1))
                if bottom==.756 and k%2:
                    m.disc((s*(X+x)/2,.816,zz((x+X)/2)+.003),(0,0,1),.022,'b8aa91',n=6)
            m.face([(s*x,.914,zz(x)),(s*x,.914,zz(x)-.22),(s*X,.914,zz(X)-.22),(s*X,.914,zz(X))],IRON,normal=(0,1,0))

def front(m,key,b,tip):
    u=MODELS[key]
    cc=key=='ccold'
    z=tip-(.252 if cc else .247)
    # Successive panels, measured from the centre of the windscreen.
    if cc:
        right=[(.675,z),(1.146,z-.239),(1.301,z-.409),(1.42,z-.662),(1.42,b)]
    else:
        right=[(.482,z),(1.181,z-.135),(1.323,z-.239),(1.42,z-.491),(1.42,b)]
    # Curved corner returns bound the deliberately flat wooden front sashes.
    turn=list(_fillet(right[1:4],3))
    right=right[:1]+turn+right[-1:]
    ring=[(-x,r) for x,r in right[::-1]]+right
    if cc:
        ring.insert(len(right),(0,z))
    n=len(right)
    glass={0,len(ring)-2,*range(n-2,n+2 if cc else n+1)}
    sill=1.829 if cc else 1.8
    lintel=2.853 if cc else 2.876
    # Track the same continuous bands all the way around the face.
    for index,(p,q) in enumerate(zip(ring,ring[1:])):
        x,z1=p
        X,z2=q
        normal=(z1-z2,0,X-x)
        low=.908
        for top,paint in u['bands']:
            def piece(y,Y):
                if Y>y:
                    m.face([(x,y,z1),(X,y,z2),(X,Y,z2),(x,Y,z1)],paint,normal=normal)
            if index in glass:
                piece(low,min(sill,top))
                piece(max(lintel,low),top)
            else:
                piece(low,top)
            low=top
        # Continuous dark inner lining, seams and bronze kick rail under the glass.
        for y,Y,c in ((1.,sill-.102,GRAIN),(sill-.102,sill,'bb8548'),(lintel,3.086,GRAIN)):
            m.face([(x*.992,y,z1-.008),(X*.992,y,z2-.008),(X*.992,Y,z2-.008),(x*.992,Y,z1-.008)],
                   c,'interior',(-normal[0],0,-normal[2]))
        if index not in glass:
            m.face([(x*.992,sill,z1-.008),(X*.992,sill,z2-.008),(X*.992,lintel,z2-.008),(x*.992,lintel,z1-.008)],
                   GRAIN,'interior',(-normal[0],0,-normal[2]))
        if index in glass:
            _windshield(m,p,q,sill,lintel,cc,index in (0,len(ring)-2) or cc)
        for y,r,c in [(sill-.015,.025,'ce9d38' if cc else 'd49530'),(3.082,.036,'494f4f')]:
            m.rod((x,y,z1),(X,y,z2),r,c,n=7)
        m.face([(0,.91,b),(x,.91,z1),(X,.91,z2)],IRON,normal=(0,-1,0))
        m.face([(0,.997,b),(x,.997,z1),(X,.997,z2)],GRAIN,'interior',(0,1,0))
        if index in glass and X-x>.324:
            for t in (.11,.89):
                for y in (1.115,1.656):
                    m.disc((x+(X-x)*t,y,z1+(z2-z1)*t+.006),normal,.012,'e5bc6a' if cc else '77a583',n=6)
    # Traditional metal roof rolled over the perimeter. At b the transverse
    # profile matches the main car roof, allowing a seamless double-ended car.
    profile=[(1.42,3.09,0),(1.417,3.175,.035),(1.38,3.322,.111),(1.281,3.454,.244),
             (1.116,3.54,.436),(.87,3.582,.641),(.51,3.608,.888),(0,3.616,1)]
    prev=None
    for j,(w,y,pull) in enumerate(_fillet(profile,2)):
        row=[(x*w/1.42,y,Z-pull*(Z-b)*.77) for x,Z in ring]
        if prev:
            for a,c,d,e in zip(prev,prev[1:],row[1:],row):
                m.face([a,c,d,e],ROOF if j>2 else ('596262' if cc else '575e60'),normal=(a[0],1,1))
            m.face([(0,y,b),row[0],row[-1]],ROOF,normal=(0,1,0))
        prev=row
    # Recessed wood lining, roof and instrument panel.
    m.face([(0,3.086,b)]+[(x,3.086,Z) for x,Z in ring],'73533e','interior',(0,-1,0))
    # Driver's side canopy moulding and overhead opal utility lamp. The common
    # cab assembler owns the vehicle controls, pedals and walkable floor.
    for sign in (-1,1):
        m.box(1.236*sign,2.926,b+.015,1.279*sign,3.08,z-.596,GRAIN,'interior')
        m.box(1.18*sign,2.994,b+.008,1.235*sign,3.066,z-.603,OAK,'interior')
    m.rod((0,3.076,b+.358),(0,3.039,b+.358),.146,BRASS,'interior',18)
    m.rod((0,3.038,b+.358),(0,3.008,b+.358),.127,'ffdfa1','light',18)
    _guard(m,z,cc)
    _hood(m,z,cc)
    if cc:
        # Symmetric chrome lenses and a circular central route plate.
        for s in (-1,1):
            _lens(m,s*.574,1.315,z,.137,'headlight')
            _lens(m,s*.895,1.301,z-.101,.072,'taillight')
            _wiper(m,z,.468,2.691,.549,2.133,s)
        # Acknowledgement grille and bolted, enamel number medallion.
        for i in range(4):
            y=1.073+.026*i
            m.box(-.294,y,z+.002,.294,y+.018,z+.01,'162d24')
            m.box(-.295,y+.017,z+.012,.295,y+.024,z+.019,BRASS)
        m.rod((0,1.392,z),(0,1.392,z+.049),.23,GOLD,n=32)
        m.disc((0,1.392,z+.052),(0,0,1),.212,PATINA,n=32)
        _sign(m,0,1.397,z+.057,.302,.209,'54',CREAM,PATINA,'din')
    else:
        _lens(m,0,1.356,z,.202,'headlight')
        for s in (-1,1):
            _lens(m,s*.846,1.286,z-.066,.079,'taillight')
            for j in range(3):
                x=s*(.71+j*.11)
                m.disc((x,1.706,z-.192*(abs(x)-.482)+.006),(0,0,1),.014,'9ca482',n=6)
        _sign(m,0,1.665,z+.008,.566,.148,'3001','fff8da',GREEN,'din')
        _wiper(m,z,.026,2.85,.413,2.184,-1)
        m.box(.541,1.908,z-.169,1.108,2.086,z+.011,WOOD)
        for x in (.562,1.084):
            m.rod((x,1.91,z-.04),(x,1.787,z-.061),.011,BRASS,n=5)
            m.disc((x,1.99,z+.022),(0,0,1),.01,BRASS,n=7)
        _sign(m,.824,1.999,z+.019,.512,.14,'华乐广场','a72318','ffedc4','serif')
        # Gong on a cast bracket under the roofline.
        m.rod((.811,3.226,z-.251),(.811,3.226,z-.014),.025,IRON,n=6)
        m.rod((.811,3.189,z-.014),(.811,3.247,z-.014),.086,BRASS,n=9)
        m.rod((.811,3.16,z-.014),(.811,3.193,z-.014),.109,GOLD,n=9)
        m.rod((.811,3.105,z-.014),(.811,3.16,z-.014),.017,IRON,n=6)
    for s in (-1,1):
        m.rod((1.323*s,2.87,z-.465),(1.433*s,2.98,z-.392),.019,IRON,n=6)
        m.rod((1.433*s,2.98,z-.392),(1.429*s,2.623,z-.365),.019,IRON,n=6)
        _mirror(m,s,1.429,2.573,z-.369,cc)
        m.box(1.161*s,.731,b,1.4*s,.907,z-.571,IRON)

def decorate(m,key,s,lo,hi,cab):
    length=hi-lo
    if length<.065:return
    c=(lo+hi)*.5
    cc=key=='ccold'
    main=FIR if cc else GREEN
    stripe(m,s,lo,hi,3.047,3.086,'5c6561',1.428)
    stripe(m,s,lo,hi,1.791,1.819,BRASS if cc else '19492d',1.431)
    stripe(m,s,lo,hi,1.842,1.863,WOOD,1.431)
    if length<2.49:return
    n=max(2,round(length/1.12))
    for j in range(1,n):
        z=lo+length*j/n
        for y in (1.103,1.63):
            m.disc((1.428*s,y,z),(s,0,0),.014,'ae9667' if cc else '638359',n=6)
    if cc:
        m.label(side(s,c,1.447,min(2.36,length-.26),.24,1.432),'长春文旅专列',CREAM,FIR,font='serif')
        m.label(side(s,c,1.218,min(2.20,length-.23),.088,1.432),'CULTURAL TOURISM SPECIAL TRAM',GOLD,FIR,font='din')
        for t in (-1,1):
            z=c+t*(length*.5-.232)
            # A pair of pleated curtains at each end of the saloon.
            for j in range(4):
                x=s*(1.299-.023*(j%2))
                y=z-.106+j*.067
                m.face([(x,1.904,y),(x,1.904,y+.071),(x,2.807,y+.099),(x,2.807,y-.025)],
                       '92372d' if j%2 else '6e291e',normal=(s,0,0))
                m.face([(x,1.904,y),(x,1.904,y+.071),(x,2.807,y+.099),(x,2.807,y-.025)],
                       '9c4733' if j%2 else '6e291e','interior',(-s,0,0))
            m.box(1.263*s,2.189,z-.118,1.32*s,2.232,z+.184,GOLD,'interior')
        for z in (c-length*.26,c+length*.26):
            m.box(1.152*s,1.856,z-.177,1.332*s,1.881,z+.177,WOOD,'interior')
            x=1.224*s
            for low,high,r,col,g in [(1.88,1.914,.072,BRASS,'interior'),(1.914,2.073,.014,GOLD,'interior'),
                    (2.071,2.085,.101,GOLD,'interior'),(2.084,2.14,.098,'ffe19f','light'),
                    (2.14,2.177,.079,'ffdda0','light'),(2.178,2.19,.063,GOLD,'interior')]:
                m.rod((x,low,z),(x,high,z),r,col,g,8)
    else:
        m.label(side(s,c,1.391,1.668,.217,1.433),'大 连 公 交','fff2c2',main,font='serif')
        for p in (-1,1):
            z=c+p*(length*.5-.616)
            m.label(side(s,z,1.378,.632,.169,1.433),'3001','fff2c2',main,font='din')
        m.box(s*1.423,2.801,c-1.114,s*1.442,3.059,c+1.114,IRON)
        m.label(side(s,c,2.932,2.162,.201,1.446),'兴工街   201   华乐广场','292721','fae9bd',font='bold')
