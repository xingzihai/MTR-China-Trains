"""Street railways of Liaoning and Jilin, three folded/rolled cab sections."""
from math import pi, cos, sin
from bisect import bisect_right
from coaches import side

PEARL='eef1ef'
INK='131c25'
SEAL='0c131a'
STEEL='9daab2'
TEAL='008d94'
ICE='48c5c0'
AZURE='0982ca'
ROYAL='125891'
RED='c92635'
SKIRT='323e49'

MODELS={
 'dl202':dict(city='大连',line='202路',model='DL6WA',number='7-2241',kind='tram',accent=TEAL,
      head=10.60,mid=4.00,nose=2.23,consist='HPT',doors=0,headDoors=2,doorwidth=1.24,
      bands=[(1.318,TEAL),(1.432,ICE),(1.62,PEARL),(2.865,'273941'),(3.09,PEARL)],
      door='bands',door_trim='dfeae9',seat='row',seatcolor='419998',pole='c5cdcb',
      start='小平岛前',dest='兴工街',via=['海事大学','黑石礁','星海公园','星海广场','和平广场','解放广场'],
      sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-162-T.html',
               'https://www.china-emu.cn/UrbanRails/Line/210292/',
               'https://4travel.jp/travelogue/10688182',
               'https://bkso.baidu.com/item/大连有轨电车/5998795'],
      note='海绿色与白色相间的“大连人”电车。两端长车体设客门，短中间节带受电弓。'),
 'sy':dict(city='沈阳',line='浑南5号线',model='长客 70% 低地板',number='001',kind='tram',accent=AZURE,
      head=11.81,mid=5.18,nose=2.75,consist='HPT',doors=0,headDoors=2,doorwidth=1.30,
      bands=[(1.058,ROYAL),(1.648,AZURE),(2.874,'1a3041'),(3.09,AZURE)],door='202d3b',
      door_trim='4a98cc',seat='row',seatcolor='429ed1',pole='ffc447',
      start='奥体中心',dest='李石寨',via=['沈阳海关','浑南图书馆','建筑大学','杨官','伯官','沈抚新城'],
      sources=['https://www.crrcgc.cc/cccl/2017-11/08/article_8ED47160404947F9B456C9FE18C67AFF.html',
               'https://www.sohu.com/a/343828313_492547',
               'https://www.lnhyd.cn/wx/jcjt/youguidianche.html',
               'https://zh.wikipedia.org/wiki/沈阳有轨电车'],
      note='浑南首批三模块蓝色电车。鼓形车头，黑色全景风挡，车身侧面绘有白鹤。'),
 'cc54':dict(city='长春',line='G54路',model='SY-YG16-B/D · 900型',number='915',kind='tram',accent=RED,
      head=15.85,mid=15.85,nose=1.87,consist='R',doors=2,headDoors=2,doorwidth=1.24,
      bands=[(1.51,RED),(1.56,'9c2530'),(1.63,PEARL),(2.876,'232f3d'),(3.09,PEARL)],
      door='bands',door_trim='eeeeea',seat='row',seatcolor='b82632',pole='d5dbe0',
      start='工农大路',dest='西安大路',via=['电影厂','湖西路','宽平大桥','东风大街','南阳路','景阳大路'],
      sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-610-T.html',
               'https://www.china-emu.cn/UrbanRails/Line/220154/',
               'https://zh.wikipedia.org/wiki/长春有轨电车'],
      note='取材于新阳光红白相间的 900 型高地板电车。单节双端驾驶，平直窗带收进圆弧前脸。')
}

# Each loft ring is defined by the height above datum, longitudinal
# setback of the centreline and corner radius along the travel axis.
_SECTIONS={
 'dl202':[(.48,.305,.52),(.59,.221,.52),(.74,.162,.52),(.90,.153,.526),
          (1.04,.154,.53),(1.31,.169,.545),(1.56,.199,.55),(1.92,.252,.55),
          (2.29,.341,.56),(2.66,.464,.567),(2.87,.562,.579),(3.09,.68,.58),
          (3.175,.74,.58),(3.322,.88,.59),(3.454,1.05,.63),(3.54,1.205,.65),
          (3.582,1.32,.66),(3.608,1.45,.64),(3.616,1.58,.49)],
 'sy':[(.48,.396,.76),(.586,.251,.802),(.72,.177,.81),(.96,.141,.828),
       (1.16,.145,.844),(1.42,.201,.848),(1.65,.291,.855),(1.89,.401,.852),
       (2.14,.536,.849),(2.49,.749,.845),(2.78,.943,.84),(3.09,1.184,.812),
       (3.175,1.257,.812),(3.322,1.402,.80),(3.454,1.559,.782),
       (3.54,1.697,.745),(3.582,1.789,.717),(3.608,1.908,.644),(3.616,2.105,.515)],
 'cc54':[(.516,.30,.435),(.604,.255,.433),(.74,.187,.428),(.82,.154,.43),
         (.91,.153,.439),(1.12,.153,.435),(1.32,.154,.44),(1.56,.159,.442),
         (1.82,.165,.446),(2.2,.196,.449),(2.54,.243,.45),(2.86,.296,.45),
         (3.09,.341,.451),(3.175,.373,.45),(3.322,.446,.446),(3.454,.559,.449),
         (3.54,.68,.463),(3.582,.796,.462),(3.608,.959,.46),(3.616,1.091,.43)]}
_WIDTH={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}
_X=[0,.22,.424,.594,.718,.806,.874,.928,.966,.992,1]
_ROLL={'dl202':[0,.006,.028,.061,.115,.165,.25,.372,.524,.735,1],
       'sy':[0,.019,.068,.132,.205,.298,.387,.494,.623,.795,1],
       'cc54':[0,.002,.008,.019,.041,.081,.143,.244,.421,.671,1]}

def desk(key):
    # Console measured forward from the rear cab bulkhead. All three have
    # single-piece windscreens and clear, centrally placed sight-lines.
    return {'dl202':(1.31,0.),'sy':(1.34,0.),'cc54':(1.168,0.)}[key]


def _curve(rows,q):
    """Monotone rational tangents: no overshoot at the bumper or roof seam."""
    n=len(rows)
    i=max(0,min(n-2,bisect_right(rows,(q,1e4))-1))
    width=rows[i+1][0]-rows[i][0]
    t=(q-rows[i][0])/width
    def get(j):
        def slope(l):
            return (rows[l+1][j]-rows[l][j])/(rows[l+1][0]-rows[l][0])
        def tangent(k):
            if k==0:return slope(0)
            if k==n-1:return slope(k-1)
            a,b=slope(k-1),slope(k)
            return 0 if a*b<=0 else 2*a*b/(a+b)
        return ((1+2*t)*(1-t)**2*rows[i][j]+t*t*(3-2*t)*rows[i+1][j]+
                width*t*(1-t)*((1-t)*tangent(i)-t*tangent(i+1)))
    return tuple(get(j) for j in range(1,len(rows[0])))


def _loft(m,key,b,tip):
    # Project trim, lights and glazing on a single smooth, sampled shell.
    seq=_SECTIONS[key]
    vertices=list(zip(_X,_ROLL[key]))
    xs=sorted(_X+[.5*(x+X) for x,X in zip(_X,_X[1:])])
    turns=[(x,_curve(vertices,x)[0]) for x in xs]
    sidebase=1.684 if key=='sy' else 1.791
    # The cutout edges are shared by the lateral lining, glass and body shell.
    sideprofile=[(sidebase-.052,.18,.214),(sidebase-.033,.13,.135),(sidebase,.106,.093),
                 (sidebase+.059,.098,.071),(2.69,.098,.071),(2.776,.107,.079),
                 (2.812,.134,.103),(2.826,.184,.156)]
    ys=sorted({p[0] for p in seq}|{(y+h)*.5 for (y,*_),(h,*_) in zip(seq,seq[1:]) if y<3.09}|
              {row[0] for row in sideprofile}|{.56,.72,sidebase-.128,2.875})
    rows=[]
    for y in ys:
        width=_WIDTH.get(y,1.42)
        d,r=_curve(seq,y)
        row=[(x*width,y,tip-d-r*l) for x,l in turns]
        row.append((width,y,b))
        rows.append(row)
    for s in (-1,1):
        def sideface(points,col,dist,group='body'):
            m.face([(s*dist,y,z) for y,z in points],col,group,(-s if dist<1.39 else s,0,0))
        for low,high in zip(rows,rows[1:]):
            y,Y=low[0][1],high[0][1]
            paint=(TEAL if y<1.31 else PEARL) if key=='dl202' else (
                ROYAL if y<.72 else AZURE) if key=='sy' else (RED if y<1.56 else PEARL)
            if y<.56:paint=SKIRT
            for j in range(len(xs)-1):
                pts=[(s*x,h,z) for x,h,z in (low[j],low[j+1],high[j+1],high[j])]
                # Both rings meet at x=0 on the crown. Omit the zero-width
                # strip on the symmetry plane shared by the two half shells.
                if j==0 and high[1][0]==0:pts.pop()
                m.face(pts,paint,normal=(s,1 if y>=1 else -1,1))
            if y>=sideprofile[0][0] and Y<=sideprofile[-1][0]:
                l,r=_curve(sideprofile,y)
                L,R=_curve(sideprofile,Y)
                lo,hi=b+l,low[-2][2]-r
                a,c=b+L,high[-2][2]-R
                for left,right,LEFT,RIGHT in ((b,lo,b,a),(hi,low[-2][2],c,high[-2][2])):
                    points=[(y,left),(y,right),(Y,RIGHT),(Y,LEFT)]
                    sideface(points,INK,1.42)
                    sideface(points,'3f505d',1.354,'interior')
                glass=[(y,lo),(y,hi),(Y,c),(Y,a)]
                sideface(glass,'233c4e68',1.401,'glass')
                sideface(glass,'83a6b421',1.388,'glass')
                for z,Z,sg in [(lo,a,1),(hi,c,-1)]:
                    pts=[(s*x,h,v) for x,h,v in [(1.354,y,z),(1.42,y,z),(1.42,Y,Z),(1.354,Y,Z)]]
                    m.face(pts,SEAL,normal=(0,0,sg))
                    sideface([(y,z),(y,z+.019*sg),(Y,Z+.019*sg),(Y,Z)],'15232c',1.424)
                for h,z,Z in [(y,lo,hi),(Y,a,c)]:
                    if h in (sideprofile[0][0],sideprofile[-1][0]):
                        m.box(s*1.353,h-.016,z,s*1.425,h+.016,Z,SEAL)
            else:
                pts=[(s*x,h,z) for x,h,z in (low[-2],low[-1],high[-1],high[-2])]
                m.face(pts,INK if y>=sidebase-.128 and y<2.875 else paint,normal=(s,1 if y>=1 else -1,1))
        m.face([(s*x,y,z) for x,y,z in rows[0]]+[(0,rows[0][0][1],b)],SKIRT,normal=(0,-1,0))
    def at(x,y,d=.008):
        k=max(0,min(len(rows)-2,bisect_right(ys,y)-1))
        lo,hi=rows[k:k+2]
        t=(y-lo[0][1])/(hi[0][1]-lo[0][1])
        def blend(i,j):
            return [lo[i][k]*(1-t)+hi[j][k]*t for k in (0,2)]
        u=abs(x)
        j=next(i for i in range(len(xs)-1) if blend(i+1,i+1)[0]>=u-1e-6)
        mid=blend(j,j+1)
        a,c=(blend(j,j),mid) if t and u<mid[0] else (mid,blend(j+1,j+1))
        depth=a[1]+(c[1]-a[1])*(u-a[0])/(c[0]-a[0]) if c[0]>a[0] else a[1]
        return x,y,depth+d
    return at

def _face(m,key,p,draw_trim=False):
    dl=key=='dl202'
    sy=key=='sy'
    def poly(v,c,d,g='body'):
        m.face([p(x,y,d) for x,y in v],c,g,(0,0,1))
    def text(x,y,w,h,label,fg,bg,d,g='body',font='bold'):
        m.label([p(x+i*w/2,y+j*h/2,d) for i,j in ((-1,1),(-1,-1),(1,-1),(1,1))],label,fg,bg,g,font)
    def coat(markers,color,depth):
        rows=[]
        for (a,w),(b,v) in zip(markers,markers[1:]):
            rows.append((a,w))
            for h,_,_ in _SECTIONS[key]:
                if a<h<b:rows.append((h,w+(v-w)*(h-a)/(b-a)))
        rows.append(markers[-1])
        for s in (-1,1):
            for (a,w),(b,v) in zip(rows,rows[1:]):
                for k,l in zip(_X,_X[1:]):
                    poly([(s*w*k,a),(s*w*l,a),(s*v*l,b),(s*v*k,b)],color,depth)
    def ribbon(shape,col,d,g='body'):
        # Split long stripes at each shoulder facet so the wrap stays on
        # top of the nose, especially on the curved ends of the bumper.
        for (x,a,b),(X,c,e) in zip(shape,shape[1:]):
            split=[x]+[q*1.42 for q in _X if x<q*1.42<X]+[X]
            def point(s,z,y,Y):return (s*z,y+(Y-y)*(z-x)/(X-x))
            for i,j in zip(split,split[1:]):
                for s in (-1,1):
                    poly([point(s,i,a,c),point(s,j,a,c),point(s,j,b,e),point(s,i,b,e)],col,d,g)
    y0,y1,w0,w1=_WINDSCREEN[key]
    if not draw_trim:
        if sy:
            coat([(1.195,.59),(1.23,.78),(1.37,1.006),(1.566,1.16),(2.175,1.227),
                  (2.935,1.188),(3.164,1.101),(3.276,.966),(3.351,.708)],INK,.015)
            ribbon([(0,.719,.804),(.357,.739,.836),(.62,.781,.893),(.817,.837,.965),
                    (1.018,.922,1.057),(1.174,1.049,1.165),(1.286,1.221,1.265)],'1f3e59',.021)
            ribbon([(0,.759,.78),(.427,.79,.813),(.717,.854,.876),(.986,.947,.97),
                    (1.14,1.047,1.075)],'77c3eb',.036)
        elif dl:
            coat([(1.439,.655),(1.491,1.097),(1.654,1.24),(2.34,1.235),(2.952,1.166),
                  (3.149,1.086),(3.229,.92)],INK,.018)
            ribbon([(0,1.114,1.159),(.361,1.124,1.173),(.69,1.153,1.228),
                    (.931,1.177,1.275),(1.172,1.228,1.335),(1.321,1.272,1.402),(1.394,1.299,1.429),(1.42,1.308,1.432)],ICE,.023)
            ribbon([(0,1.159,1.328),(.361,1.173,1.328),(.69,1.228,1.328),
                    (.931,1.275,1.328),(1.172,1.335,1.336)],PEARL,.03)
        else:
            coat([(1.584,.938),(1.61,1.071),(1.691,1.18),(2.896,1.179),
                  (3.092,1.096),(3.12,.944)],'18212b',.013)
            ribbon([(0,1.258,1.315),(.231,1.266,1.318),(.541,1.309,1.363),(.811,1.367,1.419),
                    (1.127,1.447,1.496),(1.27,1.505,1.549),(1.389,1.551,1.579)],PEARL,.021)
            ribbon([(0,.749,.896),(.534,.749,.895),(.769,.749,.884),(1.139,.765,.898),(1.284,.787,.898)],SKIRT,.019)
        # Rolled glass, gasket and lightly tinted visor.
        for dd,c,z in [(.048,SEAL,.026),(0,'284355' if sy else '2c4452',.034)]:
            coat([(y0-dd,w0-.139+dd),(y0-dd+.04,w0-.046+dd),(y0+.103-dd,w0+dd),
                  (2.23,(w0+w1)/2+dd),(y1-.069+dd,w1+dd),
                  (y1-.011+dd,w1-.046+dd),(y1+dd,w1-.103+dd)],c,z)
        return
    # LED sign and wiper assemblies.
    dest={'dl202':'202  兴工街','cc54':'G54  西安大路','sy':'5  李石寨'}[key]
    y=y1+.188
    coat([(y-.121,.636),(y-.084,.671),(y+.088,.671),(y+.119,.631)],SEAL,.034)
    text(0,y,1.114,.168,dest,'ffdf82' if sy else 'ff764e',SEAL,.132 if sy else .087,'light')
    for s in ((-1,1) if not sy else (1,)):
        x0=.098 if sy else .369
        x1=.625 if sy else .795
        a=p(x0*s,y0-.066,.078)
        b=p(x1*s,y0+.607,.092)
        m.rod(p(x0*s,y0-.066,.02),a,.037,'687988')
        m.rod(a,b,.016,SEAL,n=6)
        # Pivot cap and recessed support behind each rubber sweep.
        m.rod(a,p(x0*s,y0-.066,.095),.042,'394750')
        m.disc(p(x0*s,y0-.066,.099),(0,0,1),.022,'94a3ad',n=8)
        m.rod(p((x1+.016)*s,y0+.553,.092),p((x1+.016)*s,y0+.652,.092),.029,'3a424d',n=7)
        m.rod(p((x0+.068)*s,y0-.063,.075),p((x1+.029)*s,y0+.607,.098),.011,SEAL,n=5)
        for j in range(4):
            h=y0+.14+.214*j
            m.rod(p(x1*s,h,.092),p(x1*s,h+.214,.092),.018,SEAL,n=6)
    u=MODELS[key]
    numy=1.354 if sy else 1.032 if dl else 1.144
    text(0,numy,.298 if not dl else .539,.118,u['number'],PEARL,INK if sy else TEAL if dl else RED,.046,font='din')
    # Lenses are concentric rings seated on the actual curved fairing.
    for s in (-1,1):
        if sy:
            shape=[(.725,1.087,1.159),(.813,1.063,1.218),(.957,1.084,1.271),
                   (1.109,1.145,1.37),(1.209,1.251,1.441),(1.236,1.363,1.464)]
            bulbs=[(.868,1.157,.077),(1.035,1.212,.069),(1.148,1.304,.055)]
        elif dl:
            shape=[(.698,.868,1.091),(.767,.845,1.117),(.989,.846,1.132),
                   (1.187,.882,1.153),(1.283,.923,1.15)]
            bulbs=[(.83,.984,.098),(1.03,.992,.08),(1.186,1.013,.054)]
        else:
            shape=[(.757,.999,1.193),(.856,.976,1.246),(1.089,.991,1.28),
                   (1.234,1.03,1.296),(1.259,1.132,1.273)]
            bulbs=[(.891,1.109,.101),(1.092,1.143,.072),(1.192,1.189,.038)]
        for z,c,d in [(0,STEEL,.035),(.017,INK,.049)]:
            for (x,a,h),(X,A,H) in zip(shape,shape[1:]):
                poly([(s*x,a+z),(s*X,A+z),(s*X,H-z),(s*x,h-z)],c,d)
        for j,(x,y,r) in enumerate(bulbs):
            g='headlight' if j==0 else 'taillight' if j==1 else 'light'
            for q,c,depth,group in [(1.078,'525e65',.057,'body'),(1.011,'d5dce1',.063,'body'),
                   (.897,'434b53',.068,'body'),(.789,['93a1a2','a12e33','ad722d'][j],.074,'body'),
                   (.706,['fffde7','fb2938','ffae28'][j],.081,g)]:
                poly([(s*(x+r*q*cos(k*pi/10)),y+r*q*sin(k*pi/10)) for k in range(20)],c,depth,group)
            # Lens catchlights are behind the active directional lamps.
            if j<2:
                poly([(s*(x+r*t),y+r*h) for t,h in [(-.56,.13),(-.46,.42),
                      (-.246,.53),(-.082,.536),(-.403,.198)]],'d6dee3',.078)
    if not sy:
        y=.72 if dl else .817
        for h in (y-.044,y,y+.044):
            coat([(h-.012,.527),(h+.012,.527)],'1b2532',.031)
    if dl:
        text(0,1.306,.519,.115,'大连人',TEAL,PEARL,.047)
    elif not sy:
        text(0,1.457,.585,.105,'长春公交','fcf7ec',RED,.043)
    else:
        # Local sweep in the centre of the raised cyan nose.
        ribbon([(0,1.054,1.079),(.15,1.084,1.113),(.253,1.146,1.149)],PEARL,.042)

def _side_windows(m,key,b,tip):
    u=MODELS[key]
    sy=key=='sy'
    dl=key=='dl202'
    length=tip-b
    for s in (-1,1):
        def tile(points,c,x=1.426):
            m.face([(x*s,y,b+z) for z,y in points],c,normal=(s,0,0))
        def rect(z,Z,y,Y,c,x=1.427):
            tile([(z,y),(Z,y),(Z,Y),(z,Y)],c,x)
        low=1.54 if sy else 1.653
        end=length-(1.235 if sy else .835 if dl else .661)
        top=end-(.676 if sy else .325 if dl else .13)
        # Sliding pane mullion and weather strip on each side of real glass.
        rect(.085,.134,low+.064,2.813,'37434a',1.429)
        rect(.156,top-.159,2.558,2.601,'52697a',1.43)
        rect(.478,.505,low+.108,2.852,SEAL,1.431)
        m.box(s*1.355,low+.115,b+.475,s*1.413,2.844,b+.501,'28333d','interior')
        m.box(s*1.32,low+.24,b+.453,s*1.36,low+.377,b+.498,'bec9ce','interior')
        m.box(s*1.291,low+.068,b+.096,s*1.41,low+.096,b+end-.044,'4f616e','interior')
        rect(.013,.034,.953,3.074,'6f8691')
        if dl:
            rect(.002,1.546,1.308,1.432,ICE)
        if sy:
            tile([(.02,1.057),(.938,1.057),(1.404,1.192),(.873,1.141),(.02,1.114)],'45b1d6')
        rect(.085,.197,1.223,1.272,'27393f',1.431)
        rect(.097,.187,1.241,1.264,'bac6c8',1.433)
        # Mirrors, cantilever brackets and amber side repeaters.
        z=b+top-.022
        y=2.58 if sy else 2.746
        m.rod((s*1.392,y,z),(s*1.489,y-.03,z+.102),.023,SKIRT,n=6)
        m.rod((s*1.489,y-.03,z+.102),(s*1.495,y-.224,z+.134),.018,INK,n=6)
        m.box(s*1.428,y-.426,z+.081,s*1.533,y-.172,z+.174,INK)
        m.box(s*1.44,y-.406,z+.074,s*1.525,y-.187,z+.084,'77909d')
        m.box(s*1.449,y-.398,z+.07,s*1.51,y-.269,z+.074,'a5b5bb')
        m.box(s*1.46,y-.331,z+.174,s*1.51,y-.309,z+.179,'e9ae43','light')
        for yy in (y-.253,y-.372):
            m.disc((s*1.536,yy,z+.125),(s,0,0),.012,'a4aeb5',n=8)
        rect(end-.256,end-.112,1.271,1.326,'ee9531',1.431)
        if dl:
            for j in range(3):
                rect(.109,.556,.679+j*.047,.702+j*.047,'195765',1.435)

def decorate(m,key,s,lo,hi,cab):
    length=hi-lo
    z=(lo+hi)/2
    if length<.69:return
    if key=='sy':
        # Crane in flight. Each white fan of feathers is built separately.
        w=min(length*.82,2.098)
        def paint(coords,c,x=1.428):
            m.face([(s*x,1.313+y,z-s*t*w) for t,y in coords],c,normal=(s,0,0))
        paint([(-.455,-.059),(-.098,-.031),(.046,-.031),(.125,.021),(.025,.037)],'f8fffb')
        paint([(.041,-.029),(.324,.043),(.402,.076),(.332,.079),(.135,.018)],'e8fcff')
        paint([(.351,.069),(.406,.085),(.477,.059),(.406,.066)],PEARL,1.43)
        paint([(-.034,.01),(-.299,.205),(-.184,.17),(.094,.005)],'cbf2fc',1.433)
        for j in range(5):
            paint([(-.115+j*.038,.003),(.006+j*.059,.137+j*.018),
                   (.078+j*.034,.135+j*.024),(.075,.019)],'e8fafe' if j%2 else 'fcffff',1.435+j*.001)
        paint([(.047,.008),(-.133,-.223),(-.08,-.157),(.115,.028)],PEARL,1.436)
    elif key=='dl202' and length>1.4:
        m.label(side(s,z,1.143,1.094,.143,1.428),'大连公交',PEARL,TEAL)
    elif key=='cc54' and length>1.4:
        m.label(side(s,z,1.268,1.187,.146,1.428),'长春公交',PEARL,RED)
        for sign in (-1,1):
            start=.67
            span=length*.47
            if span>start:
                m.face([(s*1.429,y,z+u*sign) for y,u in [(1.224,start),(1.255,span),(1.283,span),(1.321,start)]],
                       PEARL,normal=(s,0,0))

_WINDSCREEN={'dl202':(1.616,2.86,1.119,1.058),'sy':(1.544,2.874,1.011,1.04),
         'cc54':(1.719,2.797,1.076,1.054)}

def _laminate(m,p,profile):
    # The glass is offset from the underlying skin. Closed rubber returns
    # bridge the outer mask and the inner lining around the whole opening.
    cy=(max(y for x,y in profile)+min(y for x,y in profile))/2
    for (x,y),(X,Y) in zip(profile,profile[1:]+profile[:1]):
        steps=int(max(abs(x-X)/.114,abs(y-Y)/.12))+1
        def ring(i):
            u,v=x+(X-x)*i/steps,y+(Y-y)*i/steps
            return [p(u,v,.032),p(u,v,-.011),
                    p(u*1.029,cy+1.053*(v-cy),-.014),
                    p(u*1.038,cy+1.069*(v-cy),-.013)]
        for i in range(steps):
            a,c=ring(i),ring(i+1)
            for j,colour in enumerate((SEAL,'222d35','475663')):
                normal=(y-Y,X-x,0) if j==0 else (0,0,-1)
                m.face([a[j],c[j],c[j+1],a[j+1]],colour,'interior',normal)


def front(m,key,b,tip):
    from aperture import cut
    low,high,left,right=_WINDSCREEN[key]
    # A convex aperture removes the overlapping fairing and windscreen mask.
    # Preserve a black frit band around the laminated glazing and sun visor.
    levels=[(low+.048,left-.158),(low+.092,left-.064),(low+.15,left-.032),
            (high-.196,right-.03),(high-.133,right-.083),(high-.117,right-.167)]
    profile=[(x,y) for y,x in levels]+[(-x,y) for y,x in reversed(levels)]
    with cut(m,b,profile,glaze=['284355' if key=='sy' else '2c4452']):
        at=_loft(m,key,b,tip)
        _face(m,key,at)
    # Keep wipers, fixed badge and active lamps outside the cut.
    _laminate(m,at,profile)
    _face(m,key,at,True)
    _side_windows(m,key,b,tip)
