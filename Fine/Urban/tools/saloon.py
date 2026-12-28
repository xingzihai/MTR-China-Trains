"""Saloon fittings for trams, monorails and maglev vehicles. One unit is one block, floor Y=1.

Fixed fittings attach to the side bays between adjacent sliding doors. Keep
the central 0.86 m strip clear, including the crosswise and airport seats.
"""
from math import sin, cos, tau
from mesh import add, sub, unit, norm
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

I = 'interior'
STEEL, CHROME, JOINT = 'afbabe', 'd1dade', '78858f'
PALE, PLINTH, NAVY = 'e4e7e5', 'c6cdd0', '2b4658'
ALERT, ORANGE = 'd93447', 'faad34'
BRUSH='afbbc3@metal'
DARKSTEEL='778791@metal'
WOOD_TOP='9e6339@wood'
WOOD_DARK='70442b@wood'
LEATHER_BLUE='283e56@leather'


@lru_cache(None)
def marking(tag):
    """Reusable high-resolution screen prints. Downsample small glyphs for thin strokes."""
    local=tag.startswith('tw_')
    if local:tag=tag[3:]
    w,h,bg={
        'reader':(136,64,'102d37'), 'taps':(112,84,'203343'),
        'priority':(224,64,'f5f1e9'),'hkpriority':(224,64,'f5f1e9'),
        'wheel':(106,106,'1b6398'), 'sos':(104,160,'dbdfe0'),
        'tray':(158,64,'bac2c5'),'grille':(136,40,'7f8a94')
    }[tag]
    img=Image.new('RGB',(w*2,h*2),'#'+bg)
    d=ImageDraw.Draw(img)
    def scale(coords):return tuple(round(v*2) for v in coords)
    def line(seq,ink,width=3):
        d.line(scale(seq),fill='#'+ink,width=width*2,joint='curve')
    def dot(x,y,r,ink):
        d.ellipse(scale((x-r,y-r,x+r,y+r)),fill='#'+ink)
    def label(x,y,size,word,c):
        font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size*2,index=2)
        if local:word={'请刷卡':'請刷卡','感应区':'感應區','爱心专座':'優先席','紧急通话':'緊急通話'}.get(word,word)
        d.text(scale((x,y)),word,font=font,anchor='mm',fill='#'+c)
    def box(x,y,X,Y,r,ink):
        d.rounded_rectangle(scale((x,y,X,Y)),r*2,fill='#'+ink)
    ivory='fffaf1'
    if tag=='wheel':
        dot(38,19,9,ivory)
        d.arc(scale((14,39,69,94)),336,647,fill='#'+ivory,width=12)
        line((39,31,44,57,69,57,81,80,91,75),ivory,7)
        line((42,43,64,43),ivory,6)
    if tag in ('priority','hkpriority'):
        hk=tag=='hkpriority'
        ink='c83346' if hk else 'd45621'
        box(3,3,97,61,6,ink)
        for x in (25,52,77):
            dot(x,14,5,ivory)
            line((x,22,x-3,37,x+6,40,x+8,52),ivory,4)
            line((x-9,27,x-9,44,x+1,44),ivory,2)
        line((24,24,30,29,35,29,35,52),ivory,2)
        dot(56,30,6,ivory)
        dot(86,26,4,ivory)
        line((76,30,84,36,86,30),ivory,3)
        label(159,21,26,'關愛座' if hk else '爱心专座',ink)
        label(159,46,14,'PRIORITY SEAT','444d59')
    if tag=='reader':
        line((0,2,136,2),'3abb95',3)
        dot(18,26,10,'57d895')
        line((12,26,17,31,24,22),'122936',2)
        label(79,23,20,'请刷卡','c1fae6')
        label(68,47,12,'TAP YOUR CARD','97ccc0')
    if tag=='taps':
        for j in range(4):
            r=8+j*6
            d.arc(scale((51-r,32-r,51+r,32+r)),-56,56,fill='#e2f6f6',width=6)
        line((47,25,31,25,31,41,47,41,47,25),'e2f6f6',3)
        label(56,65,14,'感应区','b8deea')
    if tag=='sos':
        box(0,0,w,50,3,'b6332d')
        label(52,14,18,'紧急通话',ivory)
        label(52,36,13,'INTERCOM',ivory)
        for j in range(4):
            for k in range(11):
                dot(12+k*8,60+j*7,2,'354355')
        dot(52,120,28,'6c7a7c')
        dot(52,120,24,'fcca44')
        dot(52,120,18,'c0392c')
        label(52,118,13,'SOS',ivory)
    if tag=='grille':
        for j in range(5):
            for k in range(18):
                x=6+7*k+3*(j%2)
                y=6+7*j
                dot(x,y+1,2,'c6ced1')
                dot(x,y,2,'35404a')
    if tag=='tray':
        box(0,0,w,h,5,'ecf1ef')
        line((12,16,21,41,43,41,54,55),'285069',4)
        line((25,11,25,35,55,35),'285069',3)
        line((57,24,57,10,45,10),'285069',3)
        line((51,3,44,10,51,17),'285069',3)
        label(107,20,18,'用后收起','285069')
        label(107,43,12,'STOW TRAY','285069')
    return img.resize((w,h),Image.Resampling.LANCZOS)


def printmark(m,tag,points):
    if getattr(m,'local_tw',False):tag='tw_'+tag
    name=('saloon_print',tag)
    if name not in m.atlas.tiles:m.atlas.tile(name,marking(tag))
    m.face(points,None,I,uv=m.atlas.tiles[name])


def tube(m, a, b, r=.023, color=STEEL, n=6):
    """Closed by adjacent fittings, so skip caps on the round rails."""
    axis=sub(b,a)
    if norm(axis)<1e-5: return
    rear=m._ring(a,unit(axis),r,n)
    tip=[add(p,axis) for p in rear]
    if color==STEEL and norm(axis)>.41:color=BRUSH
    for j in range(n):
        m.face([rear[j-1],rear[j],tip[j],tip[j-1]],color,I)


def screen(m,s,z,bar,paint,high,key):
    # Divider panel with ceramic frit, upper sloping edge and grab stanchion.
    h=2.555 if high else 2.244
    outline=[(.695,1.414),(1.312,1.414),(1.312,h),(.85,h),(.695,h-.157)]
    for d in (-1,1):
        m.face([(s*x,y,z+d*.004) for x,y in outline],
               '93b4c461','glass',(0,0,d))
        for y,t,color in [(1.463,.104,PLINTH),(1.577,.038,paint),(1.996,.022,PALE)]:
            m.face([(s*x,k,z+d*.008) for x,k in
                    [(.697,y),(1.31,y),(1.31,y+t),(.697,y+t)]],color,I,(0,0,d))
    for a,b in ((outline[2],outline[3]),(outline[3],outline[4])):
        tube(m,(s*a[0],a[1],z),(s*b[0],b[1],z),.014,CHROME,4)
    x=s*.673
    tube(m,(x,1.,z),(x,2.622,z),.025,bar,6)
    tube(m,(x,2.61,z),(.595*s,2.79,z),.025,bar)
    tube(m,(x,1.,z),(x,1.04,z),.057,JOINT,6)
    tube(m,(x,1.407,z),(x,1.477,z),.033,STEEL)
    # Laser-marked ceramic dots along the divider, over a clear lower edge.
    for d in (-1,1):
        for k in range(7):
            pos=.782+k*.077
            m.face([(s*j,y,z+d*.009) for j,y in [(pos,1.965),(pos+.029,1.965),
                    (pos+.029,1.977),(pos,1.977)]],PALE,I,(0,0,d))


def bench(m,s,a,b,seat,priority,steel):
    # Pressed seat pans share the seam between adjacent passengers. Each
    # centre drops below its edge and pushes back into the lumbar support.
    count=max(1,round((b-a)/.463))
    pitch=(b-a)/count
    edge=[(.785,1.358),(.754,1.427),(.767,1.457),(.799,1.473),(1.139,1.457),
          (1.205,1.502),(1.254,1.801),(1.309,1.843)]
    centre=[(.785,1.358),(.754,1.415),(.767,1.438),(.799,1.453),(1.162,1.427),
            (1.227,1.503),(1.266,1.788),(1.309,1.843)]
    def ring(z,profile):
        return [(s*x,y,z) for x,y in profile]
    for j in range(count):
        z=a+j*pitch
        color=priority if j<2 and priority else seat
        e=ring(z,edge)
        c=ring(z+.50*pitch,centre)
        f=ring(z+pitch,edge)
        for r,t in [(e,c),(c,f)]:
            for k in range(len(r)-1):
                shade=color
                if k==0: shade=PLINTH if steel else JOINT
                elif k==6: shade=BRUSH if steel else color
                elif k in (3,5) and steel and color not in (ALERT,'ec7833'):
                    shade=color+'@metal'
                m.face([r[k],r[k+1],t[k+1],t[k]],shade,I,(-s,1,0))
        # A slim mould line distinguishes otherwise identical seat colours.
        if j:
            m.face([(s*x,y,z+dz) for x,y,dz in
                   [(.813,1.476,-.004),(1.126,1.461,-.004),
                    (1.126,1.461,.004),(.813,1.476,.004)]],JOINT,I,(0,1,0))
    # Close the seat ends without covering the recessed lower ventilation slots.
    for z,d in [(a,-1),(b,1)]:
        m.face(ring(z,edge[:6]+[(1.302,1.368)]),PLINTH,I,(0,0,d))
        m.face(ring(z,edge[5:]+[(1.302,1.368)]),PLINTH,I,(0,0,d))
    m.box(s*.841,1.142,a,s*1.312,1.372,b,BRUSH,I)
    m.box(s*1.077,1.002,a+.13,s*1.315,1.141,b-.13,DARKSTEEL,I)
    for j in range(count):
        mid=a+(j+.5)*pitch
        w=.412*pitch
        printmark(m,'grille',[(s*.838,y,mid+s*t) for t,y in
                   [(-w,1.317),(-w,1.196),(w,1.196),(w,1.317)]])
    if priority and count>=2:
        mid=a+pitch
        printmark(m,'hkpriority' if priority==ALERT else 'priority',
            [(s*(1.217+(y-1.635)*.154),y,mid+s*t) for t,y in [(-.202,1.739),
             (-.202,1.623),(.202,1.623),(.202,1.739)]])


def bay(m,s,lo,hi,col,hk):
    # Wheelchair bay, padded leaning rest, low horizontal rail and call button.
    a,b=lo+.18,hi-.18
    z=(a+b)*.5
    m.box(1.31*s,1.23,a,1.321*s,1.84,b,BRUSH,I)
    m.box(1.233*s,1.477,a+.13,1.305*s,1.785,b-.13,LEATHER_BLUE,I)
    m.box(1.229*s,1.506,a+.135,1.234*s,1.536,b-.135,col,I)
    tube(m,(s*1.129,1.856,a),(s*1.129,1.856,b),.026,STEEL)
    for t in (a,b):
        tube(m,(s*1.129,1.856,t),(s*1.326,1.856,t),.027,JOINT)
    p=b-.233
    m.box(1.208*s,1.535,p-.079,1.235*s,1.779,p+.079,'52606f',I)
    printmark(m,'sos',[(s*1.204,y,p+s*t) for t,y in
                       [(-.073,1.77),(-.073,1.544),(.073,1.544),(.073,1.77)]])
    m.label([(s*1.23,y,z+s*t-.111) for t,y in [(-.231,1.71),(-.231,1.594),(.231,1.594),(.231,1.71)]],
            '輪椅專區' if hk or m.local_tw else '轮椅专区','ffffff','226aa0',I)
    # Orient the ground symbol towards passengers entering the bay.
    printmark(m,'wheel',[(s*x,1.009,z+s*t) for x,t in
                         [(1.19,-.263),(.664,-.263),(.664,.263),(1.19,.263)]])


def airport_rack(m,s,a,b):
    a+=.1
    b-=.1
    for z in (a,b):
        tube(m,(.767*s,1,z),(.767*s,2.38,z),.03,STEEL)
        tube(m,(.767*s,2.38,z),(1.317*s,2.38,z),.029,STEEL)
    for y in (1.066,1.689,2.284):
        m.box(.756*s,y,a,1.309*s,y+.052,b,DARKSTEEL,I)
        m.box(.745*s,y-.002,a,.757*s,y+.082,b,BRUSH,I)
        for i in range(4):
            x=.809+i*.13
            m.face([(s*j,y+.055,t) for j,t in [(x,a+.022),(x,b-.022),
                   (x+.074,b-.022),(x+.074,a+.022)]],'34424b@rubber',I,(0,1,0))
    z=(a+b)*.5
    m.label([(.743*s,y,z+s*t) for t,y in [(-.125,2.365),(-.125,2.287),
                   (.125,2.287),(.125,2.365)]],'行李架','ffffff',NAVY,I)


BRASS,LEATHER,WOOD = 'ce9843','74402b',WOOD_TOP


def strap(m,s,x,z,grip,variant):
    """Hollow handle with bevel, clamp, webbing, and highlighted contact bar."""
    y=2.555
    if variant=='round':
        contour=[(.099*cos(tau*j/14),.108*sin(tau*j/14)+.096) for j in range(14)]
    elif variant=='quad':
        contour=[(-.073,0),(.073,0),(.101,.035),(.064,.171),(-.064,.171),(-.101,.035)]
    else:
        contour=[(-.082,0),(.082,0),(.102,.031),(.019,.168),(-.019,.168),(-.102,.031)]
    old=variant=='round'
    m.box(x-.017,2.738 if old else 2.707,z-.023,x+.017,2.803,z+.023,LEATHER+'@leather' if old else '444f57@fabric',I)
    m.face([(x-s*.019,h,z+s*t) for t,h in
            [(-.012,2.762),(-.012,2.748),(.012,2.748),(.012,2.762)]],BRASS if old else CHROME,I)
    tube(m,(x,2.798,z-.035),(x,2.798,z+.035),.036,BRASS if old else STEEL)
    def point(p,t):
        a,b=p
        return x+s*.64*a+.77*t,y+b,z+.77*a-s*.64*t
    outer=contour
    inner=[(.72*a,.71*b+.027) for a,b in contour]
    for j,b in enumerate(outer):
        a=outer[j-1]
        c,d=inner[j-1],inner[j]
        for t in (-.013,.013):
            m.face([point(p,t) for p in (a,b,d,c)],grip,I,(t,0,-s*.8*t))
        for p,q in ((a,b),(d,c)):
            m.face([point(p,-.013),point(q,-.013),point(q,.013),point(p,.013)],
                   grip,I,((q[1]-p[1])*.64*s,p[0]-q[0],(q[1]-p[1])*.77))


def overhead(m,s,a,b,bar,grip,variant='tri',handles=True):
    x=s*(.656 if variant=='round' else .595)
    a+=.083
    b-=.083
    tube(m,(x,2.798,a),(x,2.798,b),.025,bar,6)
    spans=max(1,round((b-a)/2.25))
    for j in range(spans+1):
        z=a+(b-a)*j/spans
        tube(m,(x,2.798,z),(x,3.143,z),.023,bar)
        tube(m,(x,3.104,z),(x,3.143,z),.052,JOINT,6)
        tube(m,(x,2.765,z),(x,2.834,z),.034,bar)
    if handles:
        count=max(1,round((b-a)/(.58 if variant=='round' else .502)))
        for j in range(count):
            strap(m,s,x,a+(j+.5)*(b-a)/count,grip,variant)


def wooden(m,s,a,b,hk,bar):
    """Rolled ends, open underframe, slatted backrest and brass trim."""
    a+=.112
    b-=.112
    length=b-a
    support=max(1,round(length/1.33))
    varnish=(WOOD_TOP,'bb7a45@wood',WOOD_TOP,'905332@wood') if not hk else (WOOD_DARK,'905332@wood',WOOD_TOP,WOOD_DARK)
    for j in range(support+1):
        z=a+.038+(length-.076)*j/support
        m.box(.825*s,1.004,z-.025,.88*s,1.374,z+.025,'493734',I)
        m.box(.779*s,1.325,z-.028,1.325*s,1.401,z+.028,'553932',I)
        m.box(1.282*s,1.35,z-.021,1.311*s,1.835,z+.021,'493734',I)
        m.disc((s*.81,1.453,z),(0,1,0),.011,BRASS,I,n=8)
        m.disc((s*1.183,1.433,z),(0,1,0),.011,BRASS,I,n=8)
    for j in range(6):
        x=.777+j*.075
        m.box(s*x,1.391,a,s*(x+.069),1.451-.004*j,b,varnish[j%4],I)
    for j in range(5):
        y=1.443+j*.075
        x=1.204+.013*j
        m.box(s*x,y,a,s*1.288,y+.068,b,varnish[(j+1)%4],I)
    m.box(s*.774,1.373,a,s*.813,1.397,b,'562f24',I)
    m.box(s*1.203,1.816,a,s*1.324,1.855,b,WOOD,I)
    m.box(s*1.294,1.249,a,s*1.323,1.736,b,WOOD,I)
    m.box(.955*s,1.282,a,1.301*s,1.324,b,WOOD,I)
    for z in (a-.033,b+.033):
        profile=[(1.266,1.752),(1.134,1.685),(.813,1.685),(.742,1.616),(.742,1.413),(.839,1.352)]
        for (x,y),(X,Y) in zip(profile,profile[1:]):
            tube(m,(s*x,y,z),(s*X,Y,z),.022,bar)
        tube(m,(s*.656,1.01,z),(s*.656,2.798,z),.024,bar,6)
        tube(m,(s*.656,1.014,z),(s*.656,1.078,z),.052,'73512c',6)
        tube(m,(s*.656,1.514,z),(s*.749,1.514,z),.03,BRASS)
        for h in [1.507,2.708]:
            tube(m,(s*.656,h,z),(s*.656,h+.049,z),.033,'915e2b')
    # Lacquered overhead moulding. The lower portion remains clear of the window.
    # Hong Kong carries a printed safety panel in the lower lintel.
    m.box(s*1.221,3.069 if hk else 2.933,a-.053,s*1.301,3.127,b+.053,WOOD,I)
    if not hk:
        m.box(s*1.213,2.945,a-.054,s*1.223,2.966,b+.054,BRASS,I)
    m.box(s*1.213,3.076,a-.054,s*1.223,3.092,b+.054,BRASS,I)
    overhead(m,s,a-.083,b+.083,bar,'fff3cb' if hk else LEATHER,'round')


def lounge(m,s,a,b,seat,bar):
    """Paired club seats and reading tables aligned with the 54 tram lamps."""
    center=(a+b)*.5
    length=b-a
    for direction in (-1,1):
        z=center+direction*(length+.18)*.26
        m.box(s*.739,1.786,z-.158,s*1.315,1.854,z+.158,WOOD,I)
        m.box(s*.735,1.809,z-.157,s*.741,1.824,z+.157,BRASS,I)
        tube(m,(s*.886,1.015,z),(s*.886,1.802,z),.044,'684230',6)
        m.rod((s*.886,1.007,z),(s*.886,1.046,z),.12,'9f7840',I,8)
        for t in (-1,1):
            loc=z+t*min(.72,.154*length)
            seat_row(m,s,loc,-t,seat,False,False,True,club=True)
            m.box(s*.728,1.703,loc+t*.245,s*1.301,1.743,loc+t*.27,bar,I)
        for zz in (z-.168,z+.168):
            m.box(s*.759,1.856,zz-.014,s*1.304,1.864,zz+.014,bar,I)
    if length>6.4:
        for z in (a+.282,center,b-.282):
            tube(m,(s*.651,1.02,z),(s*.651,3.135,z),.023,bar,6)
            tube(m,(s*.651,1.01,z),(s*.651,1.068,z),.052,'73512c',6)
    m.box(s*1.247,2.93,a,s*1.307,3.105,b,WOOD_DARK,I)
    m.box(s*1.222,2.952,a,s*1.249,2.974,b,bar,I)


def validator(m,s,z,bar):
    """Contactless fare unit on the door-facing side of a grab pole."""
    def block(x,y,d,X,Y,D,c):
        m.box(s*x,y,z+s*d,s*X,Y,z+s*D,c,I)
    tube(m,(s*.67,1.80,z),(s*.861,1.80,z),.035,bar)
    block(.756,1.652,-.057,1.002,1.998,.018,'263746')
    block(.763,1.672,-.064,.996,1.975,-.045,'ffaf30')
    block(.785,1.856,-.071,.976,1.954,-.062,'142b43')
    printmark(m,'reader',[(s*(.881-t),y,z-s*.076) for t,y in
             [(-.074,1.941),(-.074,1.871),(.074,1.871),(.074,1.941)]])
    block(.792,1.69,-.071,.971,1.826,-.064,'253b4d')
    block(.849,1.815,-.075,.911,1.824,-.071,'57dd89')
    printmark(m,'taps',[(s*(.881-t),y,z-s*.078) for t,y in
             [(-.081,1.814),(-.081,1.693),(.081,1.693),(.081,1.814)]])


def seat_row(m,s,z,d,color,fast,first,one,club=False):
    """Seat shell curves and folded backrest trays. Local +t faces the next row."""
    n=1 if one else 2
    color+='@leather' if first or club else '@fabric'
    low=.721 if one else .467
    width=(1.302-low)/n
    middle=low+n*width/2
    def box(x,y,t,X,Y,T,c):
        m.box(s*x,y,z+t*d,s*X,Y,z+T*d,c,I)
    def strip(x,X,p,q,color,normal):
        a,b=p
        c,e=q
        m.face([(s*x,a,z+d*b),(s*X,a,z+d*b),(s*X,c,z+d*e),(s*x,c,z+d*e)],color,I,normal)
    box(middle-.058,1.002,-.101,middle+.058,1.341,.112,JOINT)
    box(middle-.133,1.009,-.17,middle+.133,1.043,.151,STEEL)
    box(low+.032,1.317,-.117,1.26,1.372,.157,JOINT)
    top=2.221 if first else 2.154 if fast else 2.005
    profile=[(1.364,-.149),(1.364,.211),(1.437,.253),(1.467,.223),
             (1.443,-.058),(1.501,-.093),(top-.068,-.186),(top,-.229),
             (top,-.271),(top-.06,-.294),(1.44,-.197)]
    # Profile is wound around the seat: one orthogonal extrusion and two caps.
    for i in range(n):
        x=low+i*width+.011
        X=x+width-.022
        for j,q in enumerate(profile):
            p=profile[j-1]
            tone=PLINTH if j in (0,1,9,10) and not (first or club) else color
            strip(x,X,p,q,tone,(0,p[1]-q[1],d*(q[0]-p[0])))
        for tx,sg in ((x,-s),(X,s)):
            for section in ([0,1,2,3,4,5,10],[5,6,7,8,9,10]):
                m.face([(s*tx,profile[j][0],z+d*profile[j][1]) for j in section],color,I,(sg,0,0))
        for a in (x+.031,X-.035):
            strip(a,a+.004,(1.506,-.089),(top-.093,-.176),
                  'cdab84' if (first or club) else '8ca6b7',(0,0,d))
        if fast or first:
            trim='f3ddb3' if first else 'd4e3ea'
            piping='c7945a' if first else '789bb7'
            box(x+.024,top-.179,-.302,X-.024,top+.01,-.133,trim+'@fabric')
            for j in range(3):
                a=x+.069+j*(X-x-.138)/2
                strip(a-.003,a+.003,(top-.148,-.131),(top-.034,-.131),piping,(0,0,d))
            # Hinged tray and quarter-turn latch, mounted to the back of the shell.
            box(x+.039,1.58,-.273,X-.039,1.861,-.185,JOINT)
            box(x+.047,1.588,-.278,X-.047,1.853,-.272,'bbc2c4')
            c=(x+X)/2
            box(c-.029,1.826,-.286,c+.029,1.869,-.262,'596773')
            printmark(m,'tray',[(s*c-d*t,y,z-d*.281) for t,y in
                     [(-.094,1.768),(-.094,1.692),(.094,1.692),(.094,1.768)]])
            strip(x+.027,X-.027,(1.625,-.122),(1.646,-.125),piping,(0,0,d))
        else:
            box(x+.043,top-.031,-.251,X-.043,top+.028,-.181,WOOD if club else CHROME)
    for j in range(n+1):
        p=low+j*width
        box(p-.014,1.442,-.149,p+.014,1.66,-.109,BRASS if club else JOINT)
        box(p-.02,1.64,-.133,p+.02,1.683,.138,WOOD if club else NAVY if fast else STEEL)


def luggage(m,s,a,b):
    # Ceiling-hung shelf, transparent acrylic insert and anodized handrail.
    m.box(s*.722,2.674,a,s*1.317,2.697,b,'7399aa78','glass')
    m.box(s*.705,2.647,a,s*.764,2.733,b,BRUSH,I)
    m.box(s*1.272,2.67,a,s*1.322,2.726,b,STEEL,I)
    n=max(1,round((b-a)/1.734))
    for j in range(n+1):
        z=a+.024+j*(b-a-.048)/n
        tube(m,(s*.738,2.699,z),(s*.849,3.116,z),.022,STEEL)
        tube(m,(s*.736,2.664,z),(s*1.314,2.664,z),.02,STEEL)


def facing_window(m,s,a,b,seat):
    """Outward-facing stools and a continuous low viewing ledge on the sky train."""
    m.box(s*1.123,1.627,a,s*1.322,1.664,b,'c9dbe4',I)
    m.box(s*1.115,1.634,a,s*1.126,1.669,b,'69849d',I)
    n=max(1,round((b-a)/.673))
    for i in range(n):
        z=a+(b-a)*(i+.5)/n
        m.rod((s*.805,1.01,z),(s*.805,1.052,z),.141,'6e8599',I,8)
        tube(m,(s*.805,1.032,z),(s*.805,1.483,z),.056,STEEL,7)
        m.rod((s*.805,1.466,z),(s*.805,1.519,z),.193,CHROME,I,12)
        m.rod((s*.805,1.518,z),(s*.805,1.583,z),.193,seat+'@fabric',I,12)
        m.box(s*.619,1.526,z-.143,s*.646,1.701,z+.143,STEEL,I)
        m.box(s*.603,1.625,z-.161,s*.678,1.769,z+.161,seat+'@fabric',I)


def sky_lights(m,gaps):
    from PIL import Image,ImageDraw
    tile='whsky_cloud_light'
    if tile not in m.atlas.tiles:
        im=Image.new('RGB',(120,194))
        draw=ImageDraw.Draw(im)
        for j in range(194):
            p=j/193
            draw.line((0,j,119,j),fill=(91+int(48*p),177+int(32*p),223+int(20*p)))
        for x,y,k in [(33,69,1),(84,32,.46),(76,132,1.29),(22,159,.41)]:
            for dx,dy,r in [(-20,0,9),(-9,-5,13),(4,-2,10),(14,0,7),(21,0,5)]:
                draw.ellipse((x+(dx-r)*k,y+(dy-r)*k,x+(dx+r)*k,y+(dy+r)*k),fill='#fffdf2')
            draw.rectangle((x-21*k,y,x+20*k,y+8*k),fill='#fffdf2')
        m.atlas.tile(tile,im)
    for a,b in gaps:
        if b-a<.74: continue
        for lo,hi in [(a,min(-.086,b)),(max(.086,a),b)]:
            if hi-lo<.72: continue
            count=max(1,round((hi-lo)/1.62))
            for j in range(count):
                z=lo+(hi-lo)*j/count
                Z=lo+(hi-lo)*(j+1)/count-.033
                m.face([(-.485,3.12,z),(-.485,3.12,Z),(.485,3.12,Z),(.485,3.12,z)],
                       None,'light',(0,-1,0),m.atlas.tiles[tile])


def furnish(m,key,u,gaps,style='long'):
    """Fit seating and hardware inside the supplied clear intervals only."""
    spans=[(a+.018,b-.018) for a,b in gaps if b-a>.785]
    if not spans:return
    kind=u['kind']
    hk=key.startswith(('hk','lr'))
    m.local_tw=key in ('tpbr','tpyel','khlrt','dhlrt')
    classic=kind=='heritage'
    fast=kind=='fast'
    first=style=='business'
    accent=u['accent']
    seat=u.get('seatcolor') or {'tram':'397eab','heritage':'347883','saddle':'87b2ca',
                               'sky':'277cb5','maglev':'387aab','fast':'315681'}[kind]
    if first and fast:seat=u.get('business_seat','784443')
    bar=u.get('pole') or ('d94732' if hk else 'f3af39' if kind=='tram' else STEEL)
    grip='fdbb35' if hk else accent
    variant='quad' if kind in ('saddle','sky') or hk else 'tri'
    longest=max(range(len(spans)),key=lambda j:spans[j][1]-spans[j][0])
    if key=='whsky':sky_lights(m,spans)
    for i,(a,b) in enumerate(spans):
        span=b-a
        for s in (-1,1):
            if classic:
                if key=='ccold' and span>4.16:
                    lounge(m,s,a,b,seat,bar)
                else:
                    wooden(m,s,a,b,hk,bar)
                continue
            if key=='whsky' and i==longest and s==1 and span>=1.04:
                facing_window(m,s,a+.08,b-.08,seat)
                continue
            rows=fast or first or style=='row'
            if rows and span>.85:
                start=a
                if (fast or key=='csm') and i==longest and s==1 and span>2.34:
                    airport_rack(m,s,a,a+.895)
                    start+=.97
                if kind=='tram' and i==longest and span>1.55:
                    if s==1:
                        bay(m,s,a,min(a+1.42,b),accent,hk)
                        overhead(m,s,a,min(a+1.42,b),bar,grip,variant)
                        start=a+1.49
                        if b-start<.85: continue
                    elif u.get('nd',1):
                        tube(m,(s*.67,1.013,b-.085),(s*.67,2.802,b-.085),.024,bar)
                        tube(m,(s*.67,2.798,b-.085),(s*.595,2.798,b-.085),.024,bar)
                        validator(m,s,b-.085,bar)
                if fast:
                    luggage(m,s,start+.034,b-.034)
                else:
                    overhead(m,s,start,b,bar,grip,variant,handles=kind=='tram')
                count=max(1,int((b-start)/(.99 if first else .863 if fast else .825)))
                for j in range(count):
                    d=1 if j<count/2 else -1
                    p=start+(j+.5)*(b-start)/count
                    seat_row(m,s,p,d,seat,fast,first,kind in ('tram','sky') and not first)
                continue
            if i==longest and s==1 and span>1.64 and key!='whsky' and not rows:
                end=min(a+1.571,b)
                if b-end<1.006:end=b
                bay(m,s,a,end,accent,hk)
                if end<b:
                    bench(m,s,end+.091,b-.112,seat,None,False)
                    screen(m,s,b-.09,bar,accent,True,key)
            else:
                priority=(ALERT if hk else 'ec7833') if i==longest and s<0 and span>1.24 and key!='whsky' else None
                if m.local_tw and priority:priority='174175'
                bench(m,s,a+.113,b-.113,seat,priority,kind=='saddle')
                for z in (a+.09,b-.09):
                    screen(m,s,z,bar,accent,kind not in ('tram','sky'),key)
                if kind=='tram' and key not in ('tpbr','tpyel') and not hk and u.get('nd',1) and i==longest and s==-1 and span>=1.09:
                    validator(m,s,b-.09,bar)
            if key!='whsky':
                overhead(m,s,a,b,bar,grip,variant)
            else:
                overhead(m,s,a,b,bar,grip,variant,handles=False)
