"""Changchun-built cold-weather metro cars in Harbin and Changchun."""
from math import sin, cos, tau
from coaches import side, rounded
from dongbei import _rows,_openings,_lining,_glass,_pchip

ICE='d7e9ee'
MILK='eff1ed'
ORANGE='efa022'
INK='121a22'
RUBBER='0c1015'
PANE='263c4c'
BLUE='115687'
RED='ce2038'
ALLOY='a3adb4'
SILL='677680'

MODELS={
    'heb1':dict(city='哈尔滨',line='1',model='DKZ46',train='B',doors=4,
        head=20.5,mid=19.52,nose=2.65,
        bands=[(1.00,'b8cdd5'),(3.09,ICE)],door=ORANGE,accent='be2034',
        seat='ba3640',number='0106',start='哈尔滨东站',dest='新疆大街',
        via=['太平桥','博物馆','铁路局','和兴路','医大二院','哈尔滨南站'],
        consist='HPMMPT',note='冰蓝车身、橙黄色车门与点阵雪花，平面前窗中嵌有疏散门。',
        sources=['https://www.trainnets.com/archives/11834',
                 'https://m.fx361.com/news/2016/0315/8750807.html',
                 'https://www.china-emu.cn/Trains/UrbanRails/Model/M-489-T.html',
                 'https://ifdesign.com/en/winner-ranking/project/metro-harbin/107632']),
    'cc1':dict(city='长春',line='1',model='DKZ60',train='B',doors=4,
        head=20.5,mid=19.52,nose=2.68,doorwidth=1.4,
        bands=[(1.0,'ccd2d2'),(1.5,MILK),(1.775,RED),(3.09,MILK)],door='bands',
        accent=RED,seat='eb6244',number='0110',start='兴启路',dest='北环城路',
        via=['红嘴子','卫星广场','工农广场','东北师大','人民广场','长春站'],
        consist='HPMMPT',note='雪白车体搭配红色腰带，司机室侧门带有双 C 图案，客室采用橘红色座椅。',
        sources=['https://ccbus.huijiwiki.com/wiki/DKZ60',
                 'https://mt.sohu.com/20160803/n462333329.shtml',
                 'https://zh.wikipedia.org/wiki/长春轨道交通1号线',
                 'https://www.china-emu.cn/UrbanRails/Line/220101/'])
}

# Cross sections of the nose, from underframe to roof.
# y, half width, fore/aft setback, black mask half width. At each row the
# centre stays planar. The glass surround rolls back around the cab corners.
HARBIN=[
    (.770,1.270,.662,0),(.845,1.360,.546,0),(.91,1.42,.471,0),
    (1.000,1.42,.427,0),(1.040,1.42,.405,.836),
    (1.079,1.42,.396,1.009),(1.165,1.42,.396,1.122),
    (1.300,1.42,.396,1.185),(1.50,1.42,.396,1.209),
    (1.775,1.42,.396,1.217),(2.100,1.42,.396,1.218),
    (2.74,1.42,.396,1.205),(3.09,1.42,.396,1.178),
    (3.175,1.417,.408,1.160),(3.322,1.38,.459,1.098),
    (3.454,1.281,.545,.916),(3.540,1.116,.701,.553),
    (3.582,.87,.875,.000),(3.608,.51,1.075,0),(3.616,0,1.322,0)]
CHANGCHUN=[
    (.770,1.277,.693,0),(.845,1.369,.519,0),(.91,1.42,.425,0),
    (1.000,1.42,.381,0),(1.177,1.42,.348,.000),
    (1.288,1.42,.339,.660),(1.360,1.42,.330,.890),
    (1.500,1.42,.325,1.081),(1.775,1.42,.356,1.157),
    (2.110,1.42,.411,1.194),(2.690,1.42,.506,1.154),
    (3.090,1.42,.572,1.110),(3.175,1.417,.588,1.079),
    (3.322,1.38,.633,1.014),(3.454,1.281,.732,.913),
    (3.540,1.116,.844,.735),(3.582,.87,.980,.422),
    (3.608,.51,1.096,0),(3.616,0,1.326,0)]

def desk(key):
    # Centre emergency exit. The controller is on the driver's right.
    return (1.383 if key=='heb1' else 1.322,-.53)

def _windows(h):
    sill=1.873 if h else 1.977
    top=2.964 if h else 2.960
    door=_rows(-.321,.321,sill+.038,top-.044,.061)
    pane=_rows(.402,1.049,sill+.031,top-.039,.088,.021)
    # The outer sill rises slightly into the forward quarter post.
    noselights=[door,pane,[(y,-r,-l) for y,l,r in pane]]
    mid=.791 if h else .664
    half=.269 if h else .293
    sidepanes=[_rows(mid-half,mid+half,1.965,2.861,.072)]
    if h:
        sidepanes.append(_rows(1.332,1.694,1.986,2.938,.049))
    else:
        sidepanes.append(_rows(1.222,1.721,2.021,2.884,.055,.174))
    return noselights,sidepanes

def _shell(m,root,end,h):
    rows=HARBIN if h else CHANGCHUN
    # Sample both the vertical curve and the folded mask corners. The
    # middle of the DKZ46 remains planar as on the prototype.
    control=rows
    levels=set(v[0] for v in rows)
    for a,b in zip(rows,rows[1:]):
        if b[0]-a[0]>.113 or a[0]>=3.09 or a[0]<.91:
            levels.add((a[0]+b[0])/2)
    rows=[(y,*(_pchip(control,y,k) for k in (1,2,3))) for y in sorted(levels)]
    paint=ICE if h else MILK
    def section(row,s):
        y,w,d,f=row
        z=end-d
        # Side edge of the radiused shoulders.
        f=min(f,w*.862)
        rim=min(w*.900,f+(.052 if h else .034))
        lip=max(rim,w*.839)
        # Fade the thickness of the folded rim at the crown to keep one apex.
        taper=min(1,w/.45)
        return [(s*x,y,z+(Z-z)*taper if Z!=root else Z) for x,Z in [
           (0,z),(f,z),(rim,z-.004),(lip,z-.008),
           ((lip+w*.927)/2,z-.027),(w*.927,z-.069),
           (w*.955,z-.111),(w*.975,z-.161),(w*.987,z-.22),(w*.995,z-.292),
           (w*.999,z-.375),(w,z-.461),(w,root)]]
    for s in (-1,1):
        for a,b in zip(rows,rows[1:]):
            lo,hi=section(a,s),section(b,s)
            y=a[0]
            stripe=not h and 1.50<=y<1.775
            coat=RED if stripe else paint
            shades=[coat]*12
            if y<.91:
                shades=[SILL if y<.845 else '9da9ae']*12
            if a[3] or b[3]:
                shades[0]='151d26' if y<1.775 else INK
                shades[1]='7baaba' if h else RUBBER
            if 3.322<=y:
                shades[-2:]=['ced5d8','c1c9cf']
            if .91<=y<1: shades[-1]='b8cdd5' if h else 'ccd2d2'
            for j,col in enumerate(shades):
                normal=(s if j>2 else 0, .74 if y>3.09 else 0, 1 if j<11 else 0)
                m.face([lo[j],lo[j+1],hi[j+1],hi[j]],col,normal=normal)
        m.face(section(rows[0],s)+[(0,rows[0][0],root)],'29303b',normal=(0,-1,0))
    return lambda x,y,offset=0:(x,y,end-_pchip(control,y,2)+offset)

def _cab_side(m,s,root,h):
    # Access door with inset vision panel, rubber gasket and grab irons.
    z=root+(.791 if h else .664)
    w=.780 if h else .821
    paint=ICE if h else MILK
    def panel(zz,y,wid,hei,r,c,x):
        m.face([(s*x,v,u) for u,v in rounded(zz,y,wid,hei,r)],c,normal=(s,0,0))
    panel(z,2.005,w+.045,2.092,.061,SILL,1.424)
    panel(z,2.005,w,2.069,.048,paint,1.427)
    if not h:
        panel(z,1.6375,w,.275,0,RED,1.430)
        m.label(side(s,z,1.6375,.273,.177,1.435),'CC',MILK,RED,font='din')
    panel(z-.22,1.848,.152,.081,.015,SILL,1.438)
    panel(z-.22,1.853,.125,.024,.009,MILK,1.44)
    # Grab rails are raised from the sidewall, with a split tread.
    for d in (-1,1):
        t=z+(w/2+.056)*d
        for y in (1.052,1.929):
            m.rod((s*1.423,y,t),(s*1.477,y,t),.017,ALLOY,n=5)
        m.rod((s*1.477,1.052,t),(s*1.477,1.929,t),.018,'c5cbcb',n=6)
        m.box(s*1.303,.551,z+.307*d,s*1.33,.853,z+.283*d,SILL)
        for y in (1.276,2.209,2.753):
            if d>0:
                panel(z+w*.481,y,.034,.065,.01,ALLOY,1.444)
    for y in (.55,.828):
        m.box(s*1.309,y,z-.355,s*1.481,y+.035,z+.355,ALLOY)
        m.box(s*1.455,y+.035,z-.344,s*1.474,y+.041,z+.344,'e4b05c')
    # Recessed blade receiver, inner handle and the exit jamb.
    for i in (-1,1):
        t=z+(w/2-.022)*i
        m.box(s*1.314,1.02,t-.011,s*1.342,3.045,t+.011,'576977','interior')
    m.box(1.313*s,1.736,z-.282,1.342*s,1.821,z-.073,INK,'interior')
    m.rod((1.286*s,1.777,z-.249),(1.286*s,1.777,z-.09),.013,ALLOY,'interior',8)
    m.box(1.415*s,3.054,z-w*.56,1.466*s,3.088,z+w*.56,SILL)
    m.box(1.444*s,3.076,z-w*.55,1.467*s,3.092,z+w*.55,ALLOY)
    # Compact external side camera with a separate lens and sun shield.
    zc=root+(1.465 if h else 1.376)
    m.box(1.416*s,2.991,zc-.091,1.478*s,3.069,zc+.105,INK)
    m.box(1.408*s,3.057,zc-.105,1.484*s,3.079,zc+.11,paint)
    m.rod((1.446*s,3.021,zc-.095),(1.446*s,3.021,zc-.122),.027,SILL,n=9)
    m.disc((1.446*s,3.021,zc-.124),(0,0,-1),.023,'182837',n=12)
    m.disc((1.439*s,3.029,zc-.126),(0,0,-1),.008,'a4c0cb',n=8)
    if h:
        # Reuse one horizontal CJK lettering tile, laying its five square
        # glyphs down the pillar without reserving a tall row in the atlas.
        uv=m.atlas.lettering('哈尔滨地铁',BLUE,ICE,'bold')
        x,yt=uv[0]
        dx=(uv[2][0]-x)/5
        yb=uv[1][1]
        for j in range(5):
            l,r=x+j*dx,x+(j+1)*dx
            m.face(side(s,root+.199,2.676-j*.194,.164,.175,1.431),None,
                   uv=[(l,yt),(l,yb),(r,yb),(r,yt)])
        # English legend oriented vertically opposite the matching Chinese type.
        pts=side(s,root+.079,2.298,.056,.871,1.432)
        m.label(pts[1:]+pts[:1],'HARBIN METRO',BLUE,ICE,font='din')
        m.disc((1.427*s,2.979,root+.171),(s,0,0),.132,BLUE,n=16)
        m.label(side(s,root+.171,2.979,.168,.138,1.431),'M',MILK,BLUE,font='din')
    else:
        m.label(side(s,root+1.399,1.6375,.474,.114,1.429),'长春轨道交通',MILK,RED)
        for j in range(4):
            panel(root+1.466,1.148+.065*j,.398,.029,.003,'a1acb1',1.426)

def _coupling(m,end,h):
    # Recessed coupler pocket, buffing gear and plough.
    m.box(-1.046,.564,end-1.742,1.046,.802,end-.671,'2a3239')
    m.box(-.357,.498,end-.674,.357,.775,end-.56,RUBBER)
    m.rod((0,.657,end-.78),(0,.657,end-.188),.091,SILL,n=10)
    m.box(-.262,.514,end-.284,.262,.81,end-.131,'343e48')
    m.box(-.222,.604,end-.132,.222,.788,end-.114,'a7acb0@metal')
    m.box(-.216,.617,end-.114,.216,.775,end-.104,'444e55')
    m.box(-.164,.524,end-.14,.164,.598,end-.076,'8d9699')
    m.rod((.111,.698,end-.110),(.111,.698,end-.017),.047,'818a8f',n=10)
    m.disc((-.094,.697,end-.101),(0,0,1),.057,RUBBER,n=10)
    for s in (-1,1):
        for x in (.062,.118):
            m.disc((x*s,.56,end-.071),(0,0,1),.015,'282e32',n=6)
        m.box(.41*s,.602,end-.922,1.16*s,.785,end-.484,INK)
        for j in range(4):
            y=.612+.045*j
            m.box(.431*s,y,end-.488,1.148*s,y+.022,end-.432,SILL)
        # Creased snow deflector, with a bright vertical edge on the assembly.
        def blade(y):
            return [(s*x,y,end-z-(.02 if y<.33 else 0))
                    for x,z in [(0,.397),(.368,.432),(1.132,.691),(1.254,.864)]]
        for y,Y,c in [(.264,.299,'222c34'),(.299,.424,'626f79'),(.424,.458,ALLOY)]:
            p,q=blade(y),blade(Y)
            for j in range(3):
                m.face([p[j],p[j+1],q[j+1],q[j]],c,normal=(s,.1,1))
        for x in (.511,.95):
            m.rod((s*x,.404,end-.487-(x-.51)*.339),(s*x,.639,end-.86),.032,INK,n=6)
        m.rod((s*.356,.542,end-.63),(s*.286,.426,end-.435),.026,RUBBER,n=6)
        if not h:
            m.box(s*.789,.766,end-.811,s*1.208,.83,end-.518,'c4cbd0')

def _glazing(m,P,h):
    # Emergency ramp passes through the front glazing. Articulate it with a
    # recessed perimeter seam, separate upper gasket, and threshold hardware.
    def pane(x,y,w,H,r,c,d):
        m.face([P(a,b,d) for a,b in rounded(x,y,w,H,r)],c,normal=(0,.04,1))
    sill=1.873 if h else 1.977
    top=2.964 if h else 2.960
    y=(top+sill)/2
    bottom=1.119 if h else 1.311
    levels=[bottom,bottom+.03,1.50,1.775,2.1,2.69,2.986,3.018]
    for j,(a,b) in enumerate(zip(levels,levels[1:])):
        width=.395 if j else .356
        for s in (-1,1):
            m.face([P(x*s,Y,.018) for x,Y in
                   [(width,a),(.405 if j else .359,a),(.405,b),(.395,b)]],
                   '51626e',normal=(0,0,1))
            m.face([P(x*s,Y,.021) for x,Y in
                   [(.379,a),(width,a),(.395,b),(.379,b)]],RUBBER,normal=(0,0,1))
    for v in (bottom,3.018):
        pane(0,v,.746,.016,.005,'48545c',.024)
    for s in (-1,1):
        pane(s*.317,bottom+.102,.105,.033,.008,'687279',.024)
        pane(s*.314,bottom+.112,.069,.014,.005,'36434a',.029)
        # Pivot, pantograph arm, and rubber blade with angled rest.
        mount=s*(.911 if h else .976)
        m.rod(P(mount,sill-.058,.026),P(mount,sill-.058,.059),.037,RUBBER,n=9)
        q=.852 if h else .869
        m.disc(P(mount,sill-.058,.066),(0,0,1),.029,ALLOY,n=9)
        m.disc(P(mount,sill-.058,.069),(0,0,1),.018,SILL,n=6)
        m.disc(P(s*.61,sill-.039,.044),(0,0,1),.024,SILL,n=9)
        m.disc(P(s*.61,sill-.039,.047),(0,0,1),.01,INK,n=7)
        for dx in (-.019,.019):
            m.rod(P(mount+dx,sill-.05,.046),P(q*s+dx,y-.072,.048),.010,'10171c',n=6)
        m.rod(P((q+.088)*s,sill+.086,.061),P((q-.128)*s,top-.158,.062),
              .016,'0f171d',n=5)
        m.rod(P((q+.065)*s,sill+.158,.083),P((q-.083)*s,top-.289,.087),.007,SILL,n=6)
        m.rod(P(q*s,y-.084,.073),P(q*s,y-.024,.076),.021,INK,n=6)
        m.rod(P(q*s,y-.072,.045),P(q*s,y-.072,.086),.017,SILL,n=8)


def _lamp(m,P,x,y,r,tail,h):
    slope=0 if h else .095
    axis=(0,slope,1)
    m.rod(P(x,y,.023),P(x,y,.063),r,'26303a',n=14)
    for d,k,c,g in [(.064,.923,'9aa4a8','body'),(.068,.815,'151d24','body'),
                     (.071,.728,'601725' if tail else '4c5964','body'),
                     (.073,.646,'ff3036' if tail else 'fff6db','taillight' if tail else 'headlight')]:
        m.disc(P(x,y,d),axis,r*k,c,g,n=14)
    # Curved clear cap, pressed aluminium rim and two projector centres.
    m.disc(P(x,y,.084),axis,.788*r,'99afbf35','glass',n=16)
    for q in (-1,1):
        m.disc(P(x+q*r*.838,y,.077),axis,.052*r,'40515f',n=8)
    if not tail:
        for v in (-.155,.155):
            m.disc(P(x+v*r,y,.074),axis,r*.155,'fffef9','headlight',n=7)


def _harbin(m,P):
    # Capsule lamp bezels in the lower corners of the dark glass panel.
    for s in (-1,1):
        for j,col in enumerate(['53656d',RUBBER]):
            m.face([P(s*u,v,.010+.006*j) for u,v in
                    rounded(.872,1.493,.413-.018*j,.266-.018*j,.101)],
                    col,normal=(0,0,1))
        _lamp(m,P,s*.937,1.493,.112,False,True)
        _lamp(m,P,s*.771,1.493,.063,True,True)
        for j in range(3):
            m.disc(P(s*(.956-.052*j),1.299,.016),(0,0,1),.014,'d6d6c6',n=6)
    m.label([P(x,y,.019) for x,y in [(-.184,1.664),(-.184,1.540),(.184,1.540),(.184,1.664)]],
             '0106','e3eaed','151d26',font='din')
    # Blue dot under the vehicle number.
    m.disc(P(0,1.376,.018),(0,0,1),.092,'76afcf',n=16)
    m.label([P(x,y,.021) for x,y in [(-.059,1.417),(-.059,1.335),(.059,1.335),(.059,1.417)]],
            'M',INK,'76afcf',font='din')


def _changchun(m,P):
    # Brushed-aluminium inlays follow the rising outer tips of the lamp cluster.
    for s in (-1,1):
        for j,col in enumerate(['9ba9b0',RUBBER]):
            poly=[(.512+j*.031,1.556),(.591,1.504+j*.017),(.858,1.521+j*.017),
                  (1.015-j*.01,1.619), (1.088-j*.022,1.794-j*.02),
                  (.761,1.732-j*.012),(.557+j*.012,1.646)]
            for a,b in zip(poly,poly[1:]+poly[:1]):
                m.face([P(s*.768,1.630,.013+j*.012),P(s*a[0],a[1],.013+j*.012),
                        P(s*b[0],b[1],.013+j*.012)],col,normal=(0,0,1))
        _lamp(m,P,s*.745,1.618,.094,False,False)
        _lamp(m,P,s*.910,1.669,.073,True,False)
        # Reflective marker set into the upper corner of each cluster.
        m.face([P(s*x,y,.032) for x,y in [(1.023,1.722),(1.04,1.761),(.962,1.744)]],
               'f3e8d2',normal=(0,0,1))
    m.label([P(x,y,.025) for x,y in [(-.211,1.746),(-.211,1.608),(.211,1.608),(.211,1.746)]],
             '0110','f3f4ef','151d26',font='din')
    m.label([P(x,y,.031) for x,y in [(-.156,1.505),(-.156,1.421),(.156,1.421),(.156,1.505)]],
             'CC','e5ece9','151d26',font='din')


def _display(m,P,h,dest):
    # Display housing is divided into strips to follow the roof roll.
    for a,b in [(3.036,3.09),(3.09,3.175),(3.175,3.303)]:
        m.face([P(x,y,.017) for x,y in [(-.815,a),(.815,a),(.815,b),(-.815,b)]],
               RUBBER,normal=(0,0,1))
    c='ffa848' if h else 'fb6339'
    def sign(x,y,w,height,text,font='bold'):
        m.label([P(x+i*w/2,y+j*height/2,.032) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                text,c,RUBBER,'light',font=font)
    sign(-.658,3.161,.114,.184,'1','din')
    sign(.062,3.212,.761,.127,dest)
    sign(.062,3.093,.821,.053,'HARBIN METRO' if h else 'CHANGCHUN RAIL TRANSIT','din')


def front(m,key,root,end):
    h=key=='heb1'
    apertures,sidepanes=_windows(h)
    with _openings(m,root,apertures,sidepanes):
        P=_shell(m,root,end,h)
        for s in (-1,1):
            _cab_side(m,s,root,h)
        _lining(m,P,root,1.759 if h else 1.762,0,desk(key)[1])
    for spec in apertures:
        _glass(m,spec,P,(0,0,1),planar=True)
    for s in (-1,1):
        def panel(z,y,d):return (s*(1.431+d),y,root+z)
        for window in sidepanes:
            _glass(m,window,panel,(s,0,0),side=True)
    _coupling(m,end,h)
    _glazing(m,P,h)
    if h: _harbin(m,P)
    else: _changchun(m,P)
    _display(m,P,h,MODELS[key]['dest'])


def door_art(m,key,s,z,width,x,g):
    if key=='cc1':
        m.label(side(s,z,1.64,min(.198,width*.77),.194,x+.003),'C',MILK,RED,g,font='din')


def decorate(m,key,s,lo,hi,cab):
    if key!='heb1' or hi-lo<1.24: return
    # Dot-patterned snow crystal printed below the glazing on the Harbin stock.
    z=(lo+hi)/2+.224*(hi-lo)
    y=1.493
    m.disc((s*1.425,y,z),(s,0,0),.042,ORANGE,n=8)
    for j in range(6):
        a=tau*j/6
        for dx,dy,r in [(.085,0,.028),(.15,0,.019),(.225,0,.028),
                        (.269,.065,.015),(.269,-.065,.015)]:
            m.disc((s*1.425,y+dx*cos(a)-dy*sin(a),z+dx*sin(a)+dy*cos(a)),
                   (s,0,0),r,ORANGE,n=7)
    for j in range(6):
        b=tau*j/6
        m.disc((s*1.425,y+.074*cos(b)-.208,z+.074*sin(b)-.536),
                (s,0,0),.021,'edb548',n=7)
