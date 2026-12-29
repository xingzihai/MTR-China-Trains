"""Formed foam, bolsters, removable linen, folding tables and woven pockets.

The cloth in each upholstery panel comes from the fabric/leather scans in
Fine/assets. Texel details are reused across the rows, while the shells,
tables and head supports remain solid even at grazing angles.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from .parts import I, SILVER, rgb, shade, tile, material, uvpoint, relief, screws, label, bend


@lru_cache(None)
def _facing(paint,leather):
    w,h=128,206
    im=material(paint,'leather' if leather else 'fabric',w,h,.44 if leather else .54)
    a=np.asarray(im,dtype='f')
    v,x=np.mgrid[0:h,0:w]
    u=abs((x+.5)/w-.5)*2
    t=(v+.5)/h
    # Rolled seam at the junction of the bolster, light welt and quilt.
    seam=u-(.59+.05*np.cos(t*6.283))
    lamp=1.04-.12*(u**4)+.105*np.exp(-((u-.8)*7)**2)
    lamp-=.29*np.exp(-(seam*38)**2)+.17*t**5+.15*(1-t)**6
    lamp+=.15*np.exp(-((seam-.041)*54)**2)
    if leather:
        lamp-=.13*np.exp(-((u-.266)*55)**2)
    else:
        index=(np.mod(x+v*.58,11)<1.)&(np.mod(v,9)<4)
        lamp+=.106*index
    im=Image.fromarray((a*lamp[:,:,None]).clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    for j in range(7,h,6):
        for i in (-1,1):
            x=64+i*(34+round(3*np.cos(j*6.283/h)))
            d.line((x,j,x,j+2),fill='#'+shade(paint,1.36,22))
    return im


@lru_cache(None)
def _wrap(accent,first):
    w,h=152,88
    im=material('eee8da' if first else 'eeeef0','fabric',w,h,.26)
    u=np.abs(np.arange(w)/w-.5)*2
    light=1.025-.08*u**4-.11*np.exp(-((u-.85)*32)**2)+.034*np.cos(19*u)
    im=Image.fromarray((np.asarray(im)*light[None,:,None]).clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    for y in (4,81):
        d.line((4,y,147,y),'#b4b3ae')
        for x in range(5,148,4):d.line((x,y+1,x+2,y+1),'#ffffff')
    # Woven twin rails, small enough to read as a silk tag from the aisle.
    d.polygon([(49,68),(70,62),(94,62),(86,65),(70,65)],'#'+accent)
    d.polygon([(62,70),(75,66),(100,66),(93,69)],'#'+accent)
    return im


@lru_cache(None)
def _tray(first):
    w,h=200,154
    fg='d7c2a2' if first else 'd8dad9'
    ink='#7c6e5b' if first else '#646e73'
    im=material(fg,'leather',w,h,.085)
    d=ImageDraw.Draw(im)
    for x,c,r in [(0,'#42444a',9),(2,'#8b8f91',9),(5,'#fffef9',7),(7,'#b5b3aa',6),(12,'#f9f5ec',5)]:
        d.rounded_rectangle((x,x,w-1-x,h-1-x),r,outline=c,width=2)
    d.rounded_rectangle((22,26,178,36),5,fill='#f7f3ea')
    d.rounded_rectangle((22,24,178,33),5,fill=ink)
    d.line((29,28,170,28),'#373b3c',2)
    d.rounded_rectangle((72,0,128,16),6,fill='#303a46')
    d.ellipse((93,2,107,14),fill='#a5aebb',outline='#111b21',width=2)
    d.line((97,8,103,8),fill=ink,width=1)
    label(d,100,117,'请收起小桌板',13,ink,144,bold=False)
    for x in (14,174):
        d.rounded_rectangle((x,133,x+12,153),3,fill='#8a9099')
        d.line((x+2,135,x+2,151),'#eeeeec',2)
        screws(d,[(x+7,140)],2)
    return im


@lru_cache(None)
def _pocket(first,leaflet):
    im=Image.new('RGB',(178,88),'#4c4139' if first else '#243140')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((22,3,147,74),4,'#e3dcca')
    d.polygon([(24,23),(147,10),(147,55),(25,55)],'#6e94a6')
    d.polygon([(24,33),(146,18),(146,47),(27,53)],'#345574')
    d.line((30,9,95,9),'#945245',3)
    d.line((30,14,79,14),'#894334')
    d.rounded_rectangle((61,8,154,67),2,'#ede4d3')
    label(d,107,17,'安全须知',12,'#5c504a',80)
    d.rectangle((63,26,152,67),'#7d5348' if first else '#495968')
    if not leaflet:d.rectangle((0,0,177,87),'#4b3d38' if first else '#28343f')
    for k in range(-90,181,8):
        for a,b in [(k,k+62),(k+62,k)]:
            d.line((a,25,b,87),'#181c20',3)
            d.line((a,25,b,87),'#777475' if first else '#627080')
    d.rectangle((0,21,177,26),'#1f252b')
    d.line((3,22,175,22),'#9aa0a2',2)
    d.rectangle((0,84,177,87),'#111a23')
    return im


@lru_cache(None)
def _rear(paint,first):
    # Shaped recess near the upper back. The horizontal handle and stop
    # are independent of the folding table.
    w,h=144,224
    im=material(shade(paint,.86,5),'leather' if first else 'fabric',w,h,.37)
    d=ImageDraw.Draw(im)
    for x in (22,121):
        d.line((x,8,x,219),'#'+shade(paint,.64),3)
        d.line((x+1,8,x+1,219),'#'+shade(paint,.9,11),1)
    d.rounded_rectangle((24,7,119,51),8,'#b3a48b' if first else '#bfc5c7',outline='#78808a',width=2)
    d.rounded_rectangle((26,8,117,48),6,outline='#f4f3e9',width=2)
    d.rounded_rectangle((31,25,112,41),7,'#34383d',outline='#878780',width=1)
    d.line((33,37,110,37),'#828388',2)
    d.rounded_rectangle((21,64,122,163),7,'#'+shade(paint,.64,4))
    return im


@lru_cache(None)
def _gore(paint,accent,first):
    """Fabric continues from the front over the two shaped ends. The white
    sanitary cover is attached along its upper hem, free at the lower edge."""
    w,h=252,122
    im=material(paint,'leather' if first else 'fabric',w,h,.6)
    y,x=np.mgrid[0:h,0:w]
    u=np.abs((x+.5)/w-.5)*2
    v=(y+.5)/h
    valley=u-(.784+.025*np.cos(5.8*v))
    light=1.03-.33*(u**6)-.15*v**7
    light+=.16*np.exp(-((u-.73)*19)**2)-.23*np.exp(-(valley*55)**2)
    light+=.021*np.sin(u*83+v*9)*np.sin(v*25)
    im=Image.fromarray((np.asarray(im)*light[:,:,None]).clip(0,255).astype('uint8'))
    band=_wrap(accent,first).resize((146,116),Image.Resampling.LANCZOS)
    dr=ImageDraw.Draw(im)
    dr.rounded_rectangle((50,1,201,121),8,fill='#'+shade(paint,.58,7))
    mask=Image.new('L',band.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,145,115),6,fill=255)
    im.paste(band,(53,1),mask)
    for y in range(5,114,5):
        p=round(.105*w-3*np.cos((y/h)*5.8))
        for x in (p,w-1-p):
            dr.line((x,y,x,y+2),'#'+shade(paint,1.14,19))
    return im


def _loft(m,P,stations,cloth,cap,front=None,back=None,rounded=False):
    """A backrest section has a slightly concave face and a convex rear.
    Successive sections keep identical arc stations for continuous UVs."""
    y0,y1=stations[0][0],stations[-1][0]
    if rounded:
        contour=[(-1,.43),(-.976,.217),(-.914,.071),(-.811,0),(-.616,.054),
                 (.616,.054),(.811,0),(.914,.071),(.976,.217),(1,.43),
                 (.983,.745),(.894,.945),(.766,1),(-.766,1),(-.894,.945),(-.983,.745)]
        facing,reverse=9,11
    else:
        contour=[(-1,.34),(-.85,0),(-.61,.07),(.61,.07),(.85,0),
                 (1,.34),(.97,.76),(.77,1),(-.77,1),(-.97,.76)]
        facing,reverse=5,7
    last=None
    for j,(y,w,f,b) in enumerate(stations):
        ring=[P(x*w,y,f+(b-f)*q) for x,q in contour]
        if last is not None:
            v0=(y1-stations[j-1][0])/(y1-y0)
            v1=(y1-y)/(y1-y0)
            for i in range(len(ring)):
                tex=None
                art=front if 1<=i<=facing else back if i>=reverse else None
                if art:
                    sign=-1 if i<=facing else 1
                    u1=(1+sign*contour[i-1][0])*.5
                    u2=(1+sign*contour[i][0])*.5
                    tex=[uvpoint(art,u1,v0),uvpoint(art,u1,v1),uvpoint(art,u2,v1),uvpoint(art,u2,v0)]
                m.face([last[i-1],ring[i-1],ring[i],last[i]],cloth,I,uv=tex)
        else:
            m.face(ring,cap,I,(0,-1,0))
        last=ring
    m.face(ring,cap,I,(0,1,0))


def headrest(m,P,width,paint,accent,first,top=2.205,depth=.25):
    """Independent neck pad with rolled sides and a gently curved crown."""
    w=width*.416
    base=depth-.126
    facing=tile(m,'linen and gusset',_gore,paint,accent,first)
    edge=shade(paint,.75,8)
    # Offset from crown, half-width factor, front offset and back offset.
    sections=[(-.182,.748,.049,.095),(-.177,.866,.028,.111),
              (-.162,.952,.011,.122),(-.135,.994,-.001,.133),
              (-.085,1.,-.006,.137),(-.043,.984,-.002,.133),
              (-.018,.923,.01,.124),(-.003,.815,.031,.11),
              (.002,.682,.055,.094)]
    # Reserve the outer edges for the gusset, then turn towards the rear.
    outline=[(-1.,.5),(-.982,.262),(-.92,.104),(-.798,.011),(-.594,0),
             (0.,.022),(.594,0),(.798,.011),(.92,.104),(.982,.262),(1.,.5),
             (.939,.849),(.795,1.),(-.795,1.),(-.939,.849)]
    def uv(i,j):
        x=outline[i][0]
        return uvpoint(facing,(1-x)*.5,(.002-sections[j][0])/.184)
    last=None
    for j,(dy,k,f,b) in enumerate(sections):
        ring=[P(k*w*x,top+dy+.004*x*x,base+f+(b-f)*v) for x,v in outline]
        if last:
            for i in range(len(ring)):
                art=[uv(i-1,j-1),uv(i-1,j),uv(i,j),uv(i,j-1)] if 1<=i<=10 else None
                m.face([last[i-1],ring[i-1],ring[i],last[i]],edge,I,uv=art)
        else:
            m.face(ring,edge,I,(0,-1,0))
        last=ring
    m.face(ring,paint,I,(0,1,0))


def backrest(m,x,z,d,width,paint,first=False,compact=False,top=None,tray=True,aisle=False):
    """d points towards the seat back, regardless of vehicle reversal."""
    paint=paint.split('@')[0]
    top=top or (2.235 if first else 2.184)
    accent=m.profile.get('accent','2a5981')
    if sum(rgb(accent))>603:accent='405e74'
    w=width*.5
    def P(u,y,t):return (x+d*u,y,z+d*t)
    core=shade(paint,.81,5)
    shell='ac9c89' if first else 'a4acb0' if tray else core
    cover=tile(m,'stitch',_facing,paint,first)
    stations=[(1.379,w*.89,.117,.239),(1.603,w,.094,.267),
              (top-.21,w*.981,.167,.331),(top-.089,w*.952,.197,.346),
              (top-.058,w*.911,.206,.341),(top-.036,w*.827,.219,.325),
              (top-.029,w*.718,.231,.303)]
    if compact:
        stations=[(1.361,w*.91,.112,.193),(1.496,w,.068,.213),
                  (top-.152,w*.965,.139,.284),(top-.046,w*.91,.179,.287),
                  (top,w*.765,.21,.261)]
    rear=tile(m,'rear',_rear,paint,first) if tray else cover
    _loft(m,P,stations,core,core,cover,rear,not compact)
    if not compact:
        headrest(m,P,width,paint,accent,first,top,.248)
    elif first:
        headrest(m,P,width,paint,accent,first,top+.016,.212)
    # Split rear shell: dark gasket, recessed table, net and lock.
    def at(y):
        if compact:return .221+(y-1.49)*.131
        return .251+(y-1.4)*.158
    W=width*.82
    if tray:
        face=tile(m,'table',_tray,first)
        cy=1.756 if compact else 1.779
        h=.223 if compact else .255
        def place(u,v,l):
            return P(u,cy+v,at(cy+v)-.013+l)
        relief(m,place,W,h,min(.023,W*.10),.038,shell,'434852',art=face,segments=3)
        for sg in (-1,1):
            q=P(sg*W*.382,cy-h*.5+.006,at(cy-h*.5+.006)+.017)
            m.box(q[0]-.008,q[1]-.019,q[2]-.013,q[0]+.008,q[1]+.015,q[2]+.013,SILVER,I)
        def patch(y1,y2,w,c,offset,uv=None):
            pts=[P(u,y,at(y)+offset) for u,y in ((-w,y2),(-w,y1),(w,y1),(w,y2))]
            m.face(pts,c,I,(0,0,d),uv)
        patch(1.427,1.609,W*.481,core,.015,tile(m,'net',_pocket,first,int(abs(x*49+z*151))%3==0))
        patch(1.547,1.561,W*.495,shade(paint,.55,4),.027)
        patch(1.561,1.566,W*.486,SILVER,.028)
        # Narrow safety catch over the tilted face and an aisle grip.
        patch(cy+h*.5-.009,cy+h*.5+.014,W*.108,'35414a',.028)
        if not compact:
            width=W*.309
            for k in (-1,1):
                q=P(k*width,top-.121,.339)
                m.box(q[0]-.009,q[1]-.008,q[2]-.018,q[0]+.009,q[1]+.009,q[2]+.031,'868f96',I)
            m.box(x-width-.009,top-.127,z+d*.363,x+width+.009,top-.105,z+d*.377,SILVER,I)
    if aisle and not compact:
        pos=-1 if x*d>0 else 1
        if first:
            path=[(w*.28,.061,.235),(w*.32,.012,.243),(w*.4,-.003,.243),
                  (w*.769,-.003,.243),(w*.85,.009,.243),(w*.907,.035,.243),(w*.917,.108,.243)]
            bend(m,[P(pos*l,top-dy,u) for l,dy,u in path],.014,'e1d8c2',n=7)
        else:
            # Clear, curved gap for a hand at the top of the aisle seat.
            path=[(.46,.042,.257),(.478,.01,.258),(.531,-.003,.261),(.61,-.008,.264),
                  (.783,-.008,.266),(.881,-.001,.267),(.97,.015,.267),
                  (1.031,.037,.265),(1.049,.062,.26),(1.045,.088,.252),
                  (1.008,.114,.243),(.923,.134,.241)]
            bend(m,[P(pos*l*w,top-dy,u) for l,dy,u in path],.012,'d4d5cc',n=8)


def armrest(m,x,z,d,color,wide=False):
    """Moulded cap and a narrow aluminium escutcheon at the seat pivot."""
    w=.027 if wide else .021
    def P(u,y,t):return (x+u,y,z+d*t)
    path=[(1.594,.193),(1.594,-.166),(1.605,-.193),(1.629,-.205),
          (1.658,-.197),(1.674,-.177),(1.677,-.15),(1.676,.15),(1.655,.193)]
    rings=[[P(s*w,y,t) for y,t in path] for s in (-1,1)]
    for ring,s in zip(rings,(-1,1)):m.face(ring,'485361',I,(s,0,0))
    for j in range(len(path)):
        y,t=path[j];Y,T=path[j-1]
        m.face([rings[0][j-1],rings[0][j],rings[1][j],rings[1][j-1]],
               color if j>2 else '79818a',I,(0,t-T,d*(Y-y)))
    if wide:
        m.face([P(u,1.678,t) for u,t in ((-w*.66,.11),(-w*.66,-.121),(w*.66,-.121),(w*.66,.11))],
               'b9946d',I,(0,1,0))


def cushion(m,x,z,d,width,paint,first=False,depth=.514,seat_y=1.492):
    """One sculpted cushion per passenger. d points to the backrest.

    The central seam, outside bolster and rolled leading edge share the
    backrest's upholstery. This also keeps the nap continuous over the front.
    """
    ink=paint.split('@')[0]
    art=tile(m,'stitch',_facing,ink,first)
    # Sections of the front return, knees, lumbar end, and seat pan.
    profile=[(-.425,-.103,.903),(-.497,-.067,.962),(-.487,-.026,.978),
             (-.438,.002,1.),(-.23,.001,1.),(.10,-.012,1.),
             (.365,-.006,.94),(.484,-.035,.906),(.444,-.11,.872)]
    widths=(-1.,-.844,-.572,.572,.844,1.)
    heights=(-.019,.005,.0,.0,.005,-.019)
    rows=[]
    for i,(t,y,g) in enumerate(profile):
        rows.append([(x+d*u*g*width*.5,seat_y+y+(h if 2<=i<=7 else 0.),z+d*(t*depth-.015))
                     for u,h in zip(widths,heights)])
    dark=shade(ink,.75,3)
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(len(widths)-1):
            uv=[uvpoint(art,(1+widths[k])*.5,1-l*.125)
                for l,k in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            m.face([a[j],b[j],b[j+1],a[j+1]],ink,I,uv=uv)
    for j,sign in ((0,-1),(-1,1)):
        m.face([r[j] for r in rows],dark,I,(d*sign,0,0))
    for j in range(len(widths)-1):
        a,b=rows[0],rows[-1]
        m.face([a[j],a[j+1],b[j+1],b[j]],dark,I,(0,-1,0))


def transverse(m,s,z,d,seat,first,one=False,top=2.04,fast=False):
    count=1 if one else 2
    low=.744 if one else .465
    w=(1.294-low)/count
    mid=low+w*count*.5
    ink=seat.split('@')[0]
    # The transverse seat pan rides on two pressed webs. The feet are
    # recessed behind the aisle end, with a narrow track for fore/aft bolts.
    m.box(s*(mid-.098),1.002,z-.169,s*(mid+.098),1.026,z+.169,'4b5964',I)
    m.box(s*low,1.346,z-.166,s*1.295,1.419,z+.174,'63717b@metal',I)
    m.box(s*(low+.014),1.402,z-.174,s*1.287,1.418,z+.181,'a1aaaf',I)
    for k in (-1,1):
        x=s*(mid+k*.066)
        for h in (-1,1):
            m.disc((x,1.027,z+h*.141),(0,1,0),.011,'9cabb7',I,6)
        top_x=x+s*k*w*.14
        outline=[(x,1.026,z-.103),(top_x,1.346,z-.152),
                 (top_x,1.346,z+.152),(x,1.026,z+.103)]
        for h in (-1,1):
            m.face([(u+h*.023,y,t) for u,y,t in outline],'85919e',I,(h,0,0))
            m.face([(x-.023,1.026,z+h*.103),(x+.023,1.026,z+h*.103),
                    (top_x+.023,1.346,z+h*.152),(top_x-.023,1.346,z+h*.152)],
                   '4d5a65',I,(0,0,h))
    for j in range(count):
        x=low+w*(j+.5)
        cushion(m,s*x,z,-d,w*.946,ink,first,.425,1.475)
        # Return the armrest support into the seat pan, clear of the aisle.
        u=s*(x-w*.472)
        m.box(u-.013,1.403,z-d*.114,u+.013,1.628,z-d*.028,'667683',I)
        m.disc((u-s*.014,1.56,z-d*.068),(-s,0,0),.014,'929da6',I,7)
        backrest(m,s*x,z,-d,w-.017,ink,first,True,top,first or fast)
        armrest(m,s*(x-w*.472),z,-d,shade(ink,.67,16),first)


@lru_cache(None)
def _press(col,material_id):
    """Fine brushed or stippled shell and the rolled lip of each seat pan."""
    w,h=134,228
    metal=material_id=='metal'
    im=material(col,material_id,w,h,.6 if metal else .36)
    data=np.asarray(im,dtype='f')
    v,x=np.mgrid[0:h,0:w]
    q=abs((x+.5)/w-.5)*2
    t=(v+.5)/h
    k=1.033-.09*q**2
    # The clear coat follows the change of radius under the knees.
    if metal:
        k+=.151*np.exp(-((t-.12)*13)**2)+.158*np.exp(-((q-.825)*11)**2)
        k-=.18*np.exp(-((t-.39)*14)**2)
        k+=.185*np.exp(-((t-.9)*19)**2)
        k+=.034*np.sin(x*3.1)
    else:
        k+=.094*np.exp(-((q-.832)*12.)**2)-.092*np.exp(-((q-.95)*51.)**2)
        k+=.064*np.exp(-((t-.79)*14)**2)
        if material_id=='fabric':
            k+=.069*((v%12<3)&((x+v)%12<4))
    k-=.243*np.exp(-((t-.47)*12)**2)
    k+=.085*np.exp(-((t-.33)*11)**2)
    k-=.138*(t<.055)+.2*(t>.931)+.14*q**16
    return Image.fromarray((data*k[:,:,None]).clip(0,255).astype('uint8'))


def pressed(m,s,a,b,count,seat,priority,steel,local=False):
    """One continuous formed skin per sitting place with a rounded waterfall
    front, dished centre, sloping lumbar pad and a rolled return at the top.
    """
    pitch=(b-a)/count
    boost=.073 if local else 0.
    edge=[(.84,1.354),(.786,1.369),(.756,1.405),(.755,1.435),(.77,1.459),
          (.814,1.478),(.996,1.462),(1.116,1.462),(1.162,1.472),(1.186,1.502),
          (1.201,1.553),(1.225,1.702),(1.242,1.773+boost),(1.262,1.817+boost),
          (1.292,1.839+boost),(1.313,1.835+boost)]
    dent=[(0,0),(0,.004),(0,.009),(0,.014),(0,.021),(0,.019),(0,.037),
          (.018,.042),(.026,.033),(.028,.019),(.021,.005),(.018,.009),
          (.016,.013),(.014,.007),(.006,.002),(0,0)]
    distance=[0,.05,.091,.121,.148,.192,.353,.46,.505,.54,.59,.73,.812,.87,.91,.93]
    def section(z,r):
        return [(s*(x+t*r),y-h*r,z) for (x,y),(t,h) in zip(edge,dent)]
    for j in range(count):
        paint=(priority if priority and j<2 else seat).split('@')[0]
        kind='metal' if steel and not (priority and j<2) else 'fabric' if local else 'leather'
        art=tile(m,'bucket',_press,paint,kind)
        z=a+j*pitch
        last=None
        for u,depth in ((0.,0.),(.089,.148),(.273,.802),(.5,1.),(.727,.802),(.911,.148),(1.,0.)):
            ring=section(z+u*pitch,depth)
            if last:
                for k,((x,y),(X,Y)) in enumerate(zip(edge,edge[1:])):
                    if k==0:
                        col='8d9598'
                        tex=None
                    else:
                        col=None
                        v,V=1-distance[k]/.93,1-distance[k+1]/.93
                        tex=[uvpoint(art,r,t) for r,t in ((prev,v),(prev,V),(u,V),(u,v))]
                    m.face([last[k],last[k+1],ring[k+1],ring[k]],col,I,(-s*(Y-y),X-x,0),tex)
            last=ring
            prev=u
    # Recessed metal kick board, shadow line, and two seam returns.
    m.box(s*.851,1.327,a+.006,s*1.301,1.36,b-.006,'58636c',I)
    m.box(s*.779,1.339,a+.003,s*.865,1.373,b-.003,'8f9b9f',I)
    m.rod((s*.79,1.351,a),(s*.79,1.351,b),.013,'c4cdd0',I)
    for z,d in ((a,-1),(b,1)):
        p=section(z,0)
        for i in range(len(p)-1):
            q=(s*1.309,1.354,z)
            m.face([p[i],p[i+1],q],'a8b3b9',I,(0,0,d))
        m.rod((s*.803,1.214,z-d*.024),(s*.803,1.355,z-d*.024),.015,'929d9e',I)
        m.box(s*.804,1.21,z,s*.861,1.234,z-d*.034,'919da3',I)
    if count>=3:
        for i in range(1,count):
            t=a+i*pitch
            m.face([(s*x,y+.0025,t+dz) for x,y,dz in
                    [(.823,1.478,-.002),(.994,1.463,-.002),(.994,1.463,.002),(.823,1.478,.002)]],
                   shade(seat,.65),I,(0,1,0))
