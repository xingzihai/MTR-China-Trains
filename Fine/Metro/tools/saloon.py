"""City-specific, walkable metro saloons. One unit is one block, floor Y=1.

Fixed fittings attach to the side bays between adjacent sliding doors. Keep
the central 0.86 m strip clear, including the crosswise and airport seats.
"""
from mesh import add, sub, unit, norm
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

I = 'interior'
STEEL, CHROME, JOINT = 'afbabe', 'd1dade', '78858f'
PALE, PLINTH, NAVY = 'e4e7e5', 'c6cdd0', '2b4658'
ALERT, ORANGE = 'd93447', 'faad34'
BRUSH='afbbc3@metal'
DARKSTEEL='778791@metal'
LEATHER_BLUE='283e56@leather'


@lru_cache(None)
def marking(tag):
    """Reusable high-resolution screen prints. Downsample small glyphs for thin strokes."""
    w,h,bg={
        'priority':(224,64,'f5f1e9'),'hkpriority':(224,64,'f5f1e9'),
        'wheel':(106,106,'1b6398'), 'sos':(104,160,'dbdfe0'),'hksos':(104,160,'dbdfe0'),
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
    if tag in ('sos','hksos'):
        box(0,0,w,50,3,'b6332d')
        label(52,14,18,'緊急通話' if tag=='hksos' else '紧急通话',ivory)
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


def panda(m,x,z,s):
    # A single reusable enamel tile on the bamboo-line handles. The transparent
    # boundary follows the ears and muzzle, with two faces for both directions.
    from PIL import Image,ImageDraw
    key='cd3 panda grips'
    if key not in m.atlas.tiles:
        im=Image.new('RGBA',(112,96))
        d=ImageDraw.Draw(im)
        ink='#1c2225'
        d.ellipse((3,4,36,38),fill=ink)
        d.ellipse((76,4,109,38),fill=ink)
        d.ellipse((9,13,103,92),fill='#faf8e9',outline=ink,width=3)
        for e in (-1,1):
            u=56+e*22
            d.ellipse((u-12,35,u+12,63),fill=ink)
            d.ellipse((u-6-2*e,41,u+1-2*e,48),fill='white')
            d.ellipse((u+7*e-7,62,u+7*e+7,67),fill='#eba181')
        d.ellipse((49,54,63,61),fill=ink)
        d.arc((47,59,65,72),0,180,fill=ink,width=3)
        m.atlas.tile(key,im)
    for k in (-1,1):
        points=[(x-s*u,y,z+k*.002-u) for u,y in
                 [(-.061,2.756),(-.061,2.615),(.061,2.615),(.061,2.756)]]
        m.face(points,None,'glass',(-s*k,0,k),m.atlas.tiles[key])



def strap(m,s,z,color,wide,tilt,panda_car=False):
    """Webbing folded over the support and a bevelled, hollow moulded grip."""
    x=.595*s
    collar=2.713 if not panda_car else 2.73
    m.box(x-.018,collar,z-.026,x+.018,2.813,z+.026,'444f57@fabric',I)
    tube(m,(x,2.798,z-.035),(x,2.798,z+.035),.036,CHROME,5)
    m.face([(x-s*.019,y,z+s*t) for t,y in
           [(-.011,2.755),(-.011,2.741),(.011,2.741),(.011,2.755)]],CHROME,I)
    if wide:
        outer=[(-.074,0),(.074,0),(.098,.023),(.063,.202),(-.063,.202),(-.098,.023)]
    elif panda_car:
        outer=[(-.08,0),(.08,0),(.105,.023),(0,.126),(-.105,.023)]
    else:
        outer=[(-.074,0),(.074,0),(.104,.032),(.016,.205),(-.016,.205),(-.104,.032)]
    inner=[(.704*u,.68*y+.026) for u,y in outer]
    def point(p,t):
        u,h=p
        return x+u*tilt+t,2.52+h,z+u-t*tilt
    for j,q in enumerate(outer):
        p=outer[j-1]
        a,b=inner[j-1],inner[j]
        for t in (-.012,.012):
            m.face([point(r,t) for r in (p,q,b,a)],color,I,(t,0,-t*tilt))
        for c,d in ((p,q),(b,a)):
            m.face([point(c,-.012),point(d,-.012),point(d,.012),point(c,.012)],color,
                   I,((d[1]-c[1])*tilt,c[0]-d[0],d[1]-c[1]))


def overhead(m,s,lo,hi,paint,wide,key,handles=True):
    x=.595*s
    a,b=lo+.09,hi-.09
    tube(m,(x,2.798,a),(x,2.798,b),.027,STEEL,9)
    for z in (a,b):
        tube(m,(x,2.798,z),(x,3.143,z),.024,STEEL)
        tube(m,(x,3.116,z),(x,3.143,z),.055,JOINT,6)
        tube(m,(x,2.75,z),(x,2.838,z),.037,JOINT)
    if handles:
        count=max(2,min(5,round((b-a)/.56)))
        for j in range(count):
            z=a+(j+.5)*(b-a)/count
            strap(m,s,z,paint,wide,s*(.99 if key=='cd3' or j%2==0 else .732),key=='cd3')
            if key=='cd3':
                panda(m,x,z,s)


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
    tube(m,(x,1.,z),(x,2.622,z),.025,bar,9)
    tube(m,(x,2.61,z),(.595*s,2.79,z),.025,bar)
    tube(m,(x,1.,z),(x,1.04,z),.057,JOINT,6)
    tube(m,(x,1.407,z),(x,1.477,z),.033,STEEL)
    for d in (-1,1):
        # Ceramic flecks under the glass safety stripe.
        for j in range(5):
            u=.754+j*.112
            m.face([(s*k,y,z+d*.009) for k,y in [(u,1.953),(u+.044,1.953),
                    (u+.044,1.967),(u,1.967)]],PALE,I,(0,0,d))
    if key=='hkq':
        curve=[(.673,1.579),(.565,1.643),(.491,1.832),(.473,2.06),
               (.491,2.291),(.565,2.463),(.673,2.532)]
        for (p,y),(q,h) in zip(curve,curve[1:]):
            tube(m,(s*p,y,z),(s*q,h,z),.018,bar,5)
    elif key=='cd3':
        for y in (1.213,1.794,2.137,2.484):
            tube(m,(x,y,z),(x,y+.025,z),.031,'56994a',5)


def bench(m,s,a,b,seat,priority,steel):
    # Pressed seat pans share the seam between adjacent passengers. Each
    # centre drops below its edge and pushes back into the lumbar support.
    count=max(3,min(6,round((b-a)/.448)))
    pitch=(b-a)/count
    edge=[(.785,1.358),(.754,1.427),(.767,1.457),(.799,1.473),(.970,1.463),
          (1.139,1.457),(1.185,1.471),(1.205,1.502),(1.239,1.684),(1.254,1.801),(1.273,1.833),(1.309,1.843)]
    centre=[(.785,1.358),(.754,1.415),(.767,1.438),(.799,1.453),(.971,1.428),
            (1.162,1.427),(1.205,1.443),(1.227,1.503),(1.242,1.673),(1.266,1.788),(1.279,1.826),(1.309,1.843)]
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
                elif k==10: shade=BRUSH if steel else color
                elif k>=2 and color not in (ALERT,'ec7833'):
                    shade=color+('@metal' if steel else '@leather')
                m.face([r[k],r[k+1],t[k+1],t[k]],shade,I,(-s,1,0))
        # A slim mould line distinguishes otherwise identical seat colours.
        if j:
            m.face([(s*x,y,z+dz) for x,y,dz in
                   [(.813,1.474,-.003),(1.126,1.46,-.003),
                    (1.126,1.46,.003),(.813,1.474,.003)]],JOINT,I,(0,1,0))
    # Close the seat ends without covering the recessed lower ventilation slots.
    for z,d in [(a,-1),(b,1)]:
        m.face(ring(z,edge[:8]+[(1.302,1.368)]),PLINTH,I,(0,0,d))
        m.face(ring(z,edge[7:]+[(1.302,1.368)]),PLINTH,I,(0,0,d))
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
    printmark(m,'hksos' if hk else 'sos',[(s*1.204,y,p+s*t) for t,y in
                       [(-.073,1.77),(-.073,1.544),(.073,1.544),(.073,1.77)]])
    m.label([(s*1.23,y,z+s*t-.111) for t,y in [(-.231,1.71),(-.231,1.594),(.231,1.594),(.231,1.71)]],
            '輪椅專區' if hk else '轮椅专区','ffffff','226aa0',I)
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


def pair(m,s,z,d,seat,soft,single=False):
    """Seat shell curves and folded backrest trays. Local +t faces the next row."""
    n=1 if single else 2
    color=seat+('@leather' if soft else '@fabric')
    low=.738 if single else .461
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
    top=2.174 if soft else 2.005
    profile=[(1.364,-.149),(1.364,.211),(1.437,.253),(1.467,.223),
             (1.443,-.058),(1.501,-.093),(top-.068,-.186),(top,-.229),
             (top,-.271),(top-.06,-.294),(1.44,-.197)]
    # Profile is wound around the seat: one orthogonal extrusion and two caps.
    for i in range(n):
        x=low+i*width+.011
        X=x+width-.022
        for j,q in enumerate(profile):
            p=profile[j-1]
            tone=PLINTH if j in (0,1,9,10) and not soft else color
            strip(x,X,p,q,tone,(0,p[1]-q[1],d*(q[0]-p[0])))
        for tx,sg in ((x,-s),(X,s)):
            for section in ([0,1,2,3,4,5,10],[5,6,7,8,9,10]):
                m.face([(s*tx,profile[j][0],z+d*profile[j][1]) for j in section],color,I,(sg,0,0))
        for a in (x+.031,X-.035):
            strip(a,a+.004,(1.506,-.089),(top-.093,-.176),
                  'cdab84' if soft else '8ca6b7',(0,0,d))
        if soft:
            trim='f3ddb3'
            piping='c7945a'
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
            box(x+.043,top-.031,-.251,X-.043,top+.028,-.181,CHROME)
    for j in range(n+1):
        p=low+j*width
        box(p-.014,1.442,-.149,p+.014,1.66,-.109,JOINT)
        box(p-.02,1.64,-.133,p+.02,1.683,.138,NAVY if soft else STEEL)


    if not soft:
        x=(low+.045)*s
        tube(m,(x,1.945,z-.22*d),(x,2.09,z-.22*d),.017,STEEL,5)
        tube(m,(x,2.09,z-.22*d),(x,2.09,z-.014*d),.017,STEEL,5)
        tube(m,(x,2.09,z-.014*d),(x,1.939,z-.133*d),.017,STEEL,5)


def city_strip(m,s,a,b,key,u,style):
    """Original backlit civic prints above the glass, clear of station maps."""
    city=u['city']
    hk=city=='香港'
    middle=(a+b)/2
    if hk:
        # Existing safety instruction occupies the middle 1.25 m.
        z=middle+s*((b-a)*.25+.3125)
        width=(b-a-1.25)*.5-.156
    else:
        z=middle
        width=min(1.364,b-a-.28)
    if width<.56: return
    cache=('city strip',key,style=='business')
    if cache not in m.atlas.tiles:
        import random
        rng=random.Random(city)
        ink='#20374b'
        blue='#416e8a'
        accent='#'+u['accent']
        light='#fdfff6'
        panel=Image.new('RGB',(640,120),'#e9f6f9')
        draw=ImageDraw.Draw(panel)
        def color(c):return tuple(round((p+255)*.50) for p in bytes.fromhex(c))
        def rect(x,y,w,h,c):draw.rectangle((2*x,2*y,2*(x+w),2*(y+h)),fill=c)
        def line(x,y,X,Y,c,w=1):draw.line((2*x,2*y,2*X,2*Y),fill=c,width=2*w)
        def disk(x,y,r,c):draw.ellipse((2*(x-r),2*(y-r),2*(x+r),2*(y+r)),fill=c)
        def poly(pts,c):draw.polygon([(2*x,2*y) for x,y in pts],fill=c)
        def text(x,y,n,words,c):
            font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',2*n,index=2)
            draw.text((2*x,2*y),words,font=font,fill=c,anchor='mm')
        disk(280,19,14,'#ffc560')
        for i in range(6):
            x=165+i*31
            poly([(x-23,51),(x+8,rng.randint(11,33)),(x+42,51)],color(u['accent']))
        for i in range(18):
            x=159+i*10
            h=rng.randint(8,27)
            c=rng.choice((blue,'#90aebe','#6792a6'))
            rect(x,49-h,8,h,c)
            for j in range(0,h-4,5):
                rect(x+2,51+j-h,1,1,light)
                if i%2:rect(x+5,51+j-h,1,1,light)
        x=254
        if city=='上海':
            for sign in (-1,1):
                line(x+sign*12,49,x,25,ink,3)
            line(x,44,x,1,ink,2)
            for y,r in [(32,9),(12,5)]:
                disk(x,y,r,ink)
                disk(x,y,r-2,accent)
            poly([(286,48),(287,10),(301,6),(297,48)],ink)
            poly([(290,12),(298,10),(296,16),(291,16)],light)
        elif city=='广州':
            poly([(238,49),(247,24),(246,11),(260,6),(256,24),(261,49)],ink)
            for y in range(14,45,6):line(249, y,255,y-3,light,1)
            line(254,11,256,1,ink,2)
        elif hk:
            poly([(224,48),(224,19),(232,6),(242,16),(245,48)],ink)
            line(224,20,242,41,light)
            line(242,19,224,39,light)
            rect(275,10,15,38,ink)
            disk(282,11,7,ink)
            for i in range(6):line(277,16+i*5,288,16+i*5,light)
        elif city in ('北京','西安','南京','武汉','洛阳','苏州','杭州','太原','福州','成都','长沙','济南','沈阳','绍兴'):
            for i in range(3):
                y=38-i*12
                w=(27 if city in ('北京','西安') else 19)-i*4
                rect(x-w+7,y,2*w-14,9,ink)
                for j in range(-1,2):rect(x+j*4,y+2,1,6,light)
                poly([(x,y-10),(x-w+5,y-2),(x-w-2,y-4),
                      (x-w+4,y+2),(x+w-4,y+2),(x+w+2,y-4),(x+w-5,y-2)],ink)
                line(x-w+4,y,x+w-4,y,accent,1)
            line(x,3,x,11,ink,2)
        else:
            # Layered viaduct and river below a distant skyline.
            for x in (215,286):
                rect(x-2,14,4,35,ink)
                for j in (-3,-2,-1,1,2,3):
                    line(x,17,x+j*10,41,ink)
            rect(169,41,153,5,ink)
        rect(160,49,160,12,blue)
        for x in range(171,315,7):rect(x,51+rng.randint(0,5),rng.randint(2,6),1,light)
        rect(0,0,170,60,light)
        rect(0,0,46,60,accent)
        poly([(169,0),(188,0),(170,60)],light)
        line_name=str(u['line'])
        text(23,26,25 if len(line_name)==1 else 21 if len(line_name)==2 else 13,line_name,ink if sum(bytes.fromhex(u['accent']))>430 else light)
        text(23,47,9,'LINE',ink if sum(bytes.fromhex(u['accent']))>430 else light)
        text(109,18,22,city,ink)
        text(109,43,14,'請緊握扶手' if hk or city in ('台北','台中','桃园','高雄') else ('商务车厢' if key=='sz11' and style=='business' else '请握好扶手'),blue)
        rect(46,57,123,3,accent)
        m.atlas.tile(cache,panel.resize((320,60),Image.Resampling.LANCZOS))
    h=min(.236,width*.1875)
    m.box(1.264*s,2.966-h/2-.011,z-width/2-.011,1.308*s,2.966+h/2+.011,z+width/2+.011,'43515d',I)
    pts=[(1.262*s,2.966+y*h,z+t*s*width) for t,y in
         [(-.5,.5),(-.5,-.5),(.5,-.5),(.5,.5)]]
    m.face(pts,None,'light',(-s,0,0),m.atlas.tiles[cache])


def furnish(m,key,u,gaps,style='metro'):
    """Populate the space between doors. The same method serves both cab and middle cars."""
    if style=='luggage':
        from bags import stow
        return stow(m,u,gaps)
    hk=key in ('hkq','hkm')
    satin=key in ('hkq','hkm','gz1','gz3','sz1','gz18','fs2','dg2')
    seat='adb8bd' if hk else '78848e' if key=='gz18' else u['seat']
    accent=u['accent']
    red_bar=key in ('hkm','hkq')
    bar='c7323f' if red_bar else 'e4a126' if key in ('gz1','gz3','sh1') else STEEL
    if key=='cd3': bar='a4ce57'
    wide=key in ('sh1','sh2','gz1','hkm','bj1','bj2','sz1','dl2')
    grip=ALERT if key=='hkm' else 'ffe443' if hk else ORANGE if wide else accent
    if key=='cd3': grip='8eb940'
    priority=ALERT if hk else {'tcgreen':'f380a0','tp301':'205684','tp381':'1c5390','khred':'dc6e78','tyloc':'154b95','tyexp':'584e8d'}.get(key,'ec7833')
    soft=style=='business'
    single=style=='cross' and key=='bj19'
    for i,(lo,hi) in enumerate(gaps):
        if hi-lo<1.1: continue
        cross=style=='cross' and (single or (i%2==0 if key=='gz18' else i==len(gaps)//2))
        for s in (-1,1):
            if i%2==0 or len(gaps)==2:city_strip(m,s,lo,hi,key,u,style)
            if key=='tyexp' and style=='accessible' and i==0 and s==1:
                bay(m,s,lo,hi,accent,False)
                overhead(m,s,lo,hi,grip,wide,key)
                continue
            if soft or cross or key=='tyexp':
                span=hi-lo
                storage=key=='tyexp' and s==-1 or soft and i==0 and s==1 and span>=2.12 and 'CCD5085' not in u.get('model','')
                a=lo
                if storage:
                    airport_rack(m,s,lo,lo+.875)
                    a+=.915
                if not soft:
                    overhead(m,s,lo,hi,grip,wide,key,handles=False)
                cols=3 if single else min(3 if soft else 4,max(1,int((hi-a)/(.89 if soft else .835))))
                pitch=(hi-a)/cols
                for k in range(cols):
                    z=a+pitch*(k+.5)
                    direction=(1 if i<len(gaps)/2 else -1) if soft else (1 if k<cols/2 else -1)
                    pair(m,s,z,direction,u.get('business_seat','35547c') if soft else seat,soft,single)
            else:
                if key in ('hz19','tyloc') and i==len(gaps)-1 and s==-1 and hi-lo>2.24:
                    airport_rack(m,s,lo,lo+.952)
                    a=lo+.965
                else:
                    a=lo
                if i==0 and s==1:
                    bay(m,s,a,hi,accent,hk)
                else:
                    bench(m,s,a+.12,hi-.12,['6cd6c0','5bbcae','73caae','80c66e'][i%4] if key=='tcgreen' else seat,priority if i==0 else None,satin)
                    for edge in (a+.09,hi-.09):
                        screen(m,s,edge,bar,accent,not wide,key)
                overhead(m,s,a,hi,grip,wide,key)
