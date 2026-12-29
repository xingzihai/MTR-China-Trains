"""Fitted cab equipment. The MTR destination field is rendered by the game."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import cos,sin,pi,ceil
from functools import lru_cache
from PIL import Image, ImageDraw
import numpy as np
from .parts import (I,L,SILVER,DARK,turned,relief,label,shade,material,bend,
                    tile,end,flat,side,screws,uvpoint)
from . import upholstery


@lru_cache(None)
def _route(old,traditional,station):
    im=Image.new('RGB',(116,126),'#342c21' if old else '#101921')
    d=ImageDraw.Draw(im)
    color='#fae2a7' if old else '#b3e9eb'
    label(d,56,43,'下站' if station else '終點' if traditional else '终点',44,color,109)
    label(d,56,85,'NEXT' if station else 'DEST',29,'#edf2ed',97)
    return im


@lru_cache(None)
def _case(old,compact):
    """Vent slots and an engraved legend on the back of the route display."""
    w,h=(378,148) if compact else (448,220)
    ink='#2f251a' if old else '#101921'
    rim='#937046' if old else '#516470'
    im=material('775033' if old else '2c3842','metal',w,h,.43)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,w-2,h-2),9,outline=ink,width=3)
    d.rounded_rectangle((6,6,w-7,h-7),5,outline=rim,width=1)
    screws(d,[(x,y) for x in (15,w//2,w-15) for y in (16,h-16)],3)
    for i in range(27,w-27,10):
        d.rounded_rectangle((i,24,i+5,h//3+9),2,fill=rim)
        d.rounded_rectangle((i,22,i+5,h//3+7),2,fill=ink)
    for x in (28,w-100):
        for i in range(3 if compact else 5):
            y=h-27-i*8
            d.rounded_rectangle((x,y,x+70,y+5),2,fill=rim)
            d.rounded_rectangle((x,y-1,x+70,y+3),1,fill=ink)
    if not compact:
        d.rounded_rectangle((w-125,101,w-23,145),2,fill='#ad955f' if old else '#98aab0')
        label(d,w-74,112,'DMI   02',15,ink,92)
        for i in range(25):
            x=w-117+i*3.54
            d.line((x,126,x,139),ink,width=1+(i%7 in (1,3,4,5)))
    return im


def _mount(m,x,z,y,upper,hw,trim,brass,compact,old):
    w,h=hw*2-.096,upper-y+.023
    m.face(end(1,z+.0692,upper-.016-h*.5,w,h,x),None,I,uv=tile(m,'housing',_case,old,compact))
    # The bracket and cable are inside the depth of the instrument console.
    for s in (-1,1):
        a=x+.096*s
        m.rod((a,y-.047,z+.066),(a,y-.047,z+.093),.022,brass,I,10)
        m.disc((a,y-.047,z+.094),(0,0,1),.012,SILVER,I,6)
        for offset in (0,.022):
            u=a+s*offset
            m.box(u-.004,y-.268,z+.104,u+.004,y-.128,z+.111,brass,I)
    for i,r in enumerate((.008,.005)):
        px=x-(hw-.085-i*.038)
        m.rod((px,y-.016,z+.065),(px,y-.016,z+.102),.015,brass,I)
        bend(m,[(px,y-.016,z+.099),(px,y-.023,z+.109),
                (px,y-.073,z+.109),(px+.022,y-.112-i*.017,z+.096),
                (x-.139,y-.156-i*.031,z+.09)],r,'161e23',n=6)
    m.box(x-.117,y-.124,z+.104,x+.117,y-.099,z+.109,trim,I)
    m.box(x-.145,y-.28,z+.104,x+.145,y-.262,z+.109,brass,I)


def terminal(m,key,z,x,y,old=False,compact=False):
    """Fit a bracketed secondary route unit without covering the instruments."""
    compact=old or compact
    m.compact_screen=compact
    brass='a9854c' if old else '5a686f'
    edge='5c4231' if old else '1f2a32'
    trim='7d5d33' if old else '2a3740'
    trad=key in ('hkm','hkq','hkt2','hkt','lr5','lr1','emu3000','emu900','emu800','tw700t',
                 'temu1000','temu2000','tp301','tp381','khred','tcgreen','tpbr','tpyel','khlrt','dhlrt')
    # Both rows and the state strip are above the instruments, below the
    # standing sight line. A framed bracket attaches to the console shell.
    m.box(x-.147,y-.321,z+.063,x+.147,y-.063,z+.104,trim,I)
    m.box(x-.166,y-.122,z+.013,x+.166,y-.053,z+.082,trim,I)
    for s in (-1,1):
        m.box(x+s*.113,y-.216,z+.052,x+s*.132,y-.064,z+.066,brass,I)
        m.rod((x+s*.115,y-.083,z+.038),(x+s*.179,y-.083,z+.038),.022,brass,I,n=8)
    width=.552 if compact else .695
    height=.219 if compact else .365
    pitch=.078125 if compact else .140625
    label_x=.206 if compact else .263
    pad=.053 if compact else .055
    centre_y=y+(.053 if compact else .088)
    upper=centre_y+.5*height
    hw=width/2
    m.box(x-hw+.046,y-.044,z+.015,x+hw-.046,upper-.015,z+.068,trim,I)
    _mount(m,x,z,y,upper,hw,trim,brass,compact,old)
    def frame(u,v,t):return (x-u,centre_y+v,z+.047-t)
    relief(m,frame,width,height,.021,.044,brass,edge,segments=4,seal=True)
    relief(m,frame,width-.033,height-.031,.009,.046,'121e23' if not old else '1e211f',trim,segments=3)
    # A shallow sun hood and corner fasteners. Keep the pitch exact in
    # sixteenths of a metre as the foreground is MTR-rendered text.
    m.box(x-hw+.012,upper-.012,z-.014,x+hw-.012,upper,z+.046,edge,I)
    m.box(x-hw+.023,upper-.005,z-.016,x+hw-.023,upper,z+.043,brass,I)
    for j in (0,1):
        row=y+j*pitch
        m.face(end(-1,z-.0003,row,.08 if compact else .113,.067 if compact else .126,x+label_x),
               None,L,uv=tile(m,'destination',_route,old,trad,j))
        m.face(end(-1,z-.0004,row,.003,pitch-.022,x+label_x-(.048 if compact else .061)),brass,I)
    for s in (-1,1):
        for t in (-1,1):
            px=x+s*(hw-.0105)
            py=centre_y+t*(.5*height-.024)
            m.disc((px,py,z+.001),(0,0,-1),.0055,'deb474' if old else 'b1bec5',I,9)
            m.face(end(-1,z-.0003,py,.007,.0019,px),'283234',I)
    m.face(end(-1,z-.0002,y+pitch*.5,width-.061,.002,x),brass,I)
    span=.163 if compact else .21
    scale=.81 if compact else 1.
    top=upper-(.031 if compact else .039)
    # Direction follows the local end. No synthetic speed input.
    for i,mode,title,col in ((1,'cabforward','前行   FWD','8df7c8'),
                             (0,'cabdepot','車庫   DEP' if trad else '车库   DEP','ffd692'),
                             (-1,'cabreverse','反向   REV','92caff')):
        centre=x+span*i
        m.label(end(-1,z-.0004,top,.138*scale,.032*scale,centre-.012*scale),title,
                'c4b288' if old else 'a4b8bf','1e211f' if old else '121e23',I)
        m.disc((centre+.076*scale,top,z-.001),(0,0,-1),.014*scale,'856e48' if old else '445158',I,10)
        m.disc((centre+.076*scale,top,z-.002),(0,0,-1),.011*scale,col,mode,10)
    m.terminals.append((x-pad,y,z,-1))


def complete(desk,u,x):
    m,key,z=desk.m,desk.key,desk.z
    terminal(m,key,z+.163,desk.mid,desk.base+.375,compact=desk.narrow or getattr(desk,'auto',False))
    wings(desk)
    from . import cabtrim
    cabtrim.install(desk,x)
    if m.profile.get('series')=='express' and not desk.narrow and key!='cr200j':
        extension(desk)
    depth=m.profile.get('cabDepth',1.78)
    if not getattr(desk,'auto',False) and depth>=1.105:
        chair(m,x,z,key,depth<1.38 or desk.narrow)
    else:
        jumpseat(m,key,x,z)


def skirt(m,start,finish,half,wood=False):
    """Continue the cab floor out to the taper of the real side sheets.
    The existing collision polygon remains exactly the same size. Sample
    the outside panels along X to avoid a squared-off extension through
    a curved nose. A narrow shadow return hides the edge under the lining.
    """
    if finish<=start+.04:return
    y=.997
    tris=np.asarray(list(m.v),dtype='f')[np.asarray(m.groups['body'],dtype='i')[:,:,0]-1]
    hits=tris[(tris[:,:,1].min(axis=1)<=y)&(tris[:,:,1].max(axis=1)>=y)&
              (tris[:,:,2].max(axis=1)>start)&(tris[:,:,2].min(axis=1)<finish)]
    line=[]
    for i in range(3):
        j=(i+1)%3
        p,q=hits[:,i],hits[:,j]
        sel=(p[:,1]<y)!=(q[:,1]<y)
        p,q=p[sel],q[sel]
        line.extend((p+(q-p)*((y-p[:,1])/(q[:,1]-p[:,1]))[:,None]).tolist())
    count=max(3,ceil((finish-start)*9.))
    paint='694226' if wood else '35424c'
    for s in (-1,1):
        pts=[(z,x*s) for x,h,z in line if .95<x*s<1.49]
        seq=np.asarray(sorted(pts))
        prev=None
        for j in range(count+1):
            z=start+(finish-start)*j/count
            width=1.298
            if len(seq)>=2:
                width=np.interp(z,seq[:,0],seq[:,1])-.019
            x=max(half-.006,min(width,1.366))
            cur=[(s*(half-.075),y,z),(s*x,y,z),(s*x,1.038,z),
                 (s*(x-.029),1.038,z),(s*(x-.048),1.008,z)]
            if prev:
                for i,(col,n) in enumerate(((paint,(0,1,0)),(paint,(-s,0,0)),
                                             ('74818a' if not wood else '976f46',(0,1,0)),
                                             (paint,(-s,1,0)))):
                    m.face([prev[i],cur[i],cur[i+1],prev[i+1]],col,I,n)
            prev=cur


@lru_cache(None)
def _seatpad(col):
    im=material(col,'fabric',154,146,.48)
    y,x=np.mgrid[0:146,0:154]
    k=1.06-.24*((x-77)/77)**6-.095*((y-73)/73)**6
    k-=.178*np.exp(-((abs(x-77)-53)*.62)**2)
    im=Image.fromarray((np.asarray(im)*k[:,:,None]).clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    for i in range(7,140,4):
        for j in (22,131):
            d.line((j,i,j,i+1),'#'+shade(col,1.43,12))
    return im


def neck(m,P,top,ink,cap):
    """Upholstered driver head restraint with stitched returns.

    Ten transverse sections round over the two supports. Each half uses
    the full cover UV. The horizontal seam rides the moulded perimeter.
    """
    skin=tile(m,'driver cushion',_seatpad,ink)
    profile=((.045,.095,.208,.284),(.049,.128,.185,.307),
             (.061,.149,.162,.321),(.081,.159,.151,.328),
             (.104,.162,.15,.329),(.159,.161,.156,.327),
             (.184,.154,.166,.321),(.205,.141,.181,.31),
             (.216,.117,.198,.3),(.221,.086,.211,.281))
    last=[]
    paths=[[],[]]
    for j,(h,w,f,b) in enumerate(profile):
        mid=.5*(f+b)
        shape=[(-1,0.),(-.94,-.55),(-.8,-.865),(-.58,-1),
               (0.,-.941),(.58,-1),(.8,-.865),(.94,-.55),
               (1,0.),(.934,.562),(.7,.947),(.35,1),(-.35,1),(-.7,.947),(-.934,.562)]
        ring=[P(w*x,top+h,mid+(b-mid)*z) for x,z in shape]
        for k in (0,1):paths[k].append(ring[8*k])
        if j:
            for i in range(len(shape)):
                def sample(r,q):
                    u=shape[r][0]*(1 if i==0 or i>8 else -1)
                    v=(profile[-1][0]-profile[q][0])/.176
                    return uvpoint(skin,.5+.5*u,v)
                uv=[sample(i-1,j-1),sample(i-1,j),sample(i,j),sample(i,j-1)]
                m.face([last[i-1],ring[i-1],ring[i],last[i]],None,I,uv=uv)
        else:m.face(ring,ink,I,(0,-1,0))
        last=ring
    m.face(last,ink,I,(0,1,0))
    for edge in paths:bend(m,edge,.0021,shade(cap,.72),I,5)
    for d in (-1,1):
        ax=P(.087*d,top-.006,.251)
        turned(m,ax,(0,1,0),[(0,.023,'202629'),(.011,.023,'555a5d'),
                (.017,.014,'979ba1')],I,9)


def chair(m,x,z,key,small=False,assist=False):
    """Scaled independent suspension, sculpted foam and an adjustable headrest.
    The highest point in the front hemisphere below the driver's eye is
    the armrest. A separate mesh behind the eye carries the shoulder pad.
    """
    old=key.startswith(('ss','df')) or key in ('bj1','bj2','hkm','tj1')
    f=.85 if small else 1.
    ink='563e32' if old else '653538' if key.startswith('cr4') else '36475c' if not assist else '414d52'
    shell='3e4341' if old else '29303a'
    cap='be925c' if old or key.startswith('cr4') else '6b8894'
    y0=1.008
    pivot=z-.667
    def P(u,y,b):return (x-u*f,y,pivot-f*b)
    for t in (-1,1):
        m.box(*P(t*.118,y0,-.179),*P(t*.168,y0+.041,.173),'292f32',I)
        m.box(*P(t*.129,y0+.041,-.171),*P(t*.156,y0+.056,.163),'7e8d91',I)
    m.box(*P(-.17,1.054,-.11),*P(.17,1.08,.11),shell,I)
    turned(m,(x,1.083,pivot),(0,1,0),[(0,.139,'363e48'),(.04,.139,shell),(.063,.111,'68707a'),
           (.194,.089,'39414d'),(.206,.079,SILVER),(.267,.076,'9babb2'),(.274,.145,DARK)],I,12)
    for i in range(4):
        h=1.151+i*.029
        turned(m,(x,h,pivot),(0,1,0),[(0,.101,DARK),(.008,.119,'4d585f'),(.024,.112,DARK)],I,9)
    m.box(*P(-.196,1.345,-.18),*P(.196,1.408,.166),shell,I)
    relief(m,lambda u,v,h:P(-u,1.396+h,-v-.029),.493,.513,.069,.092,ink,
           shade(ink,.76),I,tile(m,'driver cushion',_seatpad,ink),segments=4,seal=True)
    top=(2.091 if assist else 2.161)
    upholstery._loft(m,P,[(1.389,.188,.129,.274),(1.541,.218,.095,.252),
           (1.76,.229,.116,.257),(1.939,.215,.166,.301),(top-.041,.196,.188,.304),
           (top,.143,.213,.28)],shell,shell,tile(m,'stitch',upholstery._facing,ink,old),None)
    for d in (-1,1):
        # Hinge, injection moulded arm pad and lumbar adjuster.
        m.rod(P(.185*d,1.531,.177),P(.259*d,1.531,.177),.043,'485261',I,10)
        m.rod(P(.259*d,1.531,.177),P(.266*d,1.531,.177),.024,cap,I,10)
        bend(m,[P(.235*d,h,b) for h,b in ((1.526,.171),(1.642,.171),(1.688,.141),(1.689,-.084))],
             .016,'60686b',n=7)
        relief(m,lambda u,v,h:P(d*.235+u,1.682+h,v+.031),
               .07,.317,.031,.043,'282830@leather',shell,I,segments=3,seal=True)
        m.rod(P(.087*d,top-.032,.251),P(.087*d,top+.09,.256),.012,SILVER,I,7)
    neck(m,P,top,ink,cap)
    pockets(m,x,pivot,f,ink,cap)
    m.box(*P(-.102,1.391,-.16),*P(.122,1.406,-.132),DARK,I)
    bend(m,[P(-.154,1.394,-.135),P(-.243,1.357,-.18),P(-.254,1.367,-.238)],.009,SILVER,n=6)
    m.rod(P(-.254,1.367,-.203),P(-.254,1.367,-.267),.019,cap,I)


def jumpseat(m,key,x,z):
    """Tip-up cushion to the side on the shortest or unattended vehicles."""
    s=1 if x<0 else -1
    paint='55657b' if key!='cdsky' else '426b83'
    z-=.751
    x=s*.955
    m.box(x-.128,1.004,z-.117,x+.128,1.056,z+.118,'3f5057',I)
    m.box(x-.099,1.052,z-.067,x+.099,1.574,z+.062,'89989d',I)
    relief(m,lambda u,v,t:(x-u,1.711+v,z-t),.374,.573,.057,.124,paint,'435568',I,
           tile(m,'driver cushion',_seatpad,paint),4,True)
    for d in (-1,1):
        m.rod((x+d*.12,1.398,z-.109),(x+d*.12,1.398,z+.093),.036,'637378',I)
        m.rod((x+d*.12,1.398,z-.122),(x+d*.12,1.398,z-.109),.023,SILVER,I)


@lru_cache(None)
def _keypad(warm):
    im=Image.new('RGB',(144,186),'#19242b')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,142,184),8,outline='#626967',width=2)
    amber='#f6d695' if warm else '#a3ebe0'
    d.rounded_rectangle((10,9,133,45),3,'#08191d')
    label(d,72,25,'调度通信',22,amber,113)
    for i,ch in enumerate('123456789*0#'):
        x,y=12+(i%3)*41,52+(i//3)*31
        d.rounded_rectangle((x+1,y+1,x+37,y+29),4,'#080c10')
        d.rounded_rectangle((x,y,x+36,y+26),4,'#56636c',outline='#97a4aa',width=1)
        label(d,x+18,y+12,ch,16,'#f2f4f3')
    screws(d,[(8,7),(135,7),(8,178),(135,178)],2)
    return im


@lru_cache(None)
def _cabmeter(vintage):
    im=Image.new('RGB',(172,172),'#1e2c32')
    d=ImageDraw.Draw(im)
    ink='#474238' if vintage else '#ecf5f7'
    cyan='#7e6846' if vintage else '#99c3d5'
    for r,c in ((85,'#84959b'),(81,'#2c3236'),(78,'#11181a'),(74,'#ddd6b4' if vintage else '#102031')):
        d.ellipse((86-r,86-r,86+r,86+r),c)
    def point(i,r):
        a=(i/60-.5)*1.5*pi
        return (86+r*sin(a),86-r*cos(a))
    for i in range(61):
        d.line((point(i,64),point(i,54 if i%10==0 else 59)),'#df674a' if i>50 else ink,2)
        if i%10==0:label(d,*point(i,44),str(i//10),14,ink)
    label(d,86,128,'kV',16,cyan)
    d.line((point(0,0),point(0,59)),'#e64c38',4)
    d.ellipse((79,79,93,93),'#909591',outline='#353638',width=2)
    return im


@lru_cache(None)
def _relays(vintage):
    im=material('49504d' if vintage else '323e49','metal',192,184,.29)
    d=ImageDraw.Draw(im)
    for row,titles in enumerate((('照明','通风','广播'),('前照','仪表','备用'))):
        for j,title in enumerate(titles):
            x=32+j*64
            y=60+row*85
            d.rounded_rectangle((x-27,y-53,x+27,y+28),4,outline='#7b868c',width=1)
            label(d,x,y-40,title,16,'#f9e4b4' if vintage else '#ebf3f5')
            d.ellipse((x-22,y-23,x+22,y+22),'#202627',outline='#71787f',width=2)
    return im


def _phone(m,s,x,z,y,width,vintage):
    """Radio handset with a cradle, a bevelled PTT key and wound lead."""
    dark='282624' if vintage else '212935'
    # Absolute lateral distance from the edge of the centre console.
    t=x+s*width*.28
    m.box(t-.046,y,z-.155,t+.046,y+.029,z+.149,'131b20',I)
    for d in (-1,1):
        p=z+.119*d
        m.box(t-.041,y+.026,p-.029,t+.041,y+.073,p+.029,'525a5a',I)
        turned(m,(t,y+.069,p),(0,1,0),[(0,.046,'151e22'),(.011,.051,'1b222a'),(.029,.05,dark),
               (.039,.046,'313947'),(.048,.032,dark)],I,11)
        for j in (-1,0,1):
            m.face(flat(p+j*.011,t,.036,.005,y+.119),'101518',I)
    bend(m,[(t,y+h,z+d) for h,d in ((.087,-.139),(.101,-.095),(.122,-.07),
           (.129,-.047),(.129,.047),(.122,.07),(.101,.095),(.087,.139))],.024,dark,n=9)
    m.box(t+s*.021,y+.119,z-.042,t+s*.029,y+.14,z+.03,'8e5b39' if vintage else 'bc5344',I)
    # A helical lead lies on the deck, then bends up under the transmitter.
    r=t+s*.072
    path=[(t,y+.091,z-.153),(t,y+.073,z-.192),(t+s*.02,y+.047,z-.209),
          (r,y+.029,z-.206),(r,y+.026,z-.179)]
    path.extend((r+.014*sin(a*.93),y+.024+.014*cos(a*.93),z-.161+a*.0041)
                for a in range(46))
    path.extend(((r,y+.027,z+.053),(r,y+.017,z+.062),(r,y+.004,z+.066)))
    bend(m,path,.0044,'111922',n=5)
    if width>.251:
        x0=x+s*(.74*width)
        w=min(.145,width*.437)
        m.box(x0-w/2,y,z+.035,x0+w/2,y+.021,z+.224,'35414a',I)
        # Reorient toward the player who looks down the positive Z axis.
        art=tile(m,'radio',_keypad,vintage)
        m.face(flat(z+.13,x0,w,.185,y+.022),None,I,uv=art[2:]+art[:2])
        for i in range(3):
            mx=x0+(i-1)*w*.288+s*.011
            m.box(mx-.014,y,z-.097,mx+.014,y+.014,z-.023,'728489',I)
            m.box(mx-.011,y+.013,z-.091,mx+.011,y+.02,z-.026,
                  ('498878','485265','ae5b47')[i],I)


def _breakers(m,s,x,z,y,w,old):
    c=x+s*w*.512
    a=min(w*.885,.254)
    m.box(c-a/2,y,z-.193,c+a/2,y+.013,z+.017,'657379',I)
    art=tile(m,'relays',_relays,old)
    m.face(flat(z-.091,c,a,.198,y+.015),None,I,uv=art[2:]+art[:2])
    for j in range(3):
        v=c+(1-j)*a/3
        for k in range(2):
            t=z-.056-k*.0915
            m.rod((v,y+.015,t),(v,y+.025,t),.018,'151e23',I)
            m.rod((v,y+.026,t),(v,y+.053,t+.011),.009,SILVER,I)
            m.rod((v,y+.04,t+.007),(v,y+.067,t+.015),.013,
                  'ce6134' if k==0 and j==1 else '30383f',I)
    m.box(c-a/2,y,z+.049,c+a/2,y+.15,z+.167,'293238',I)
    m.box(c-a*.47,y+.01,z+.042,c+a*.47,y+.141,z+.054,'1c2a33',I)
    q=min(.138,a*.89)
    m.face(end(-1,z+.039,y+.076,q,q,c),None,I,uv=tile(m,'volts',_cabmeter,old))
    m.rod((c,y+.076,z+.038),(c,y+.076,z+.031),.009,'737e82',I)


def wings(desk):
    m,key,z,x,k=desk.m,desk.key,desk.z,desk.mid,desk.k
    old=getattr(desk,'vintage',False)
    compact=desk.narrow
    op=1 if not compact or x<0 else -1
    # Keep inward controls in reach on offset cabins and leave the emergency
    # screen door unobstructed. Side desks use the same edge as the centre.
    for s in (op,-op):
        edge=x+s*(desk.half*k-.009)
        space=1.093-edge*s
        if space<.201:continue
        extent=min(.383,space,.294 if compact else .383)
        a=desk.base+.026
        rim='4a504c' if old else '344451'
        accent='956940' if old else '778795'
        # Rounded front turn merges into the dark knee panel.
        path=[(-.013,-.201),(.027,-.218),(.109,-.264),(.628,-.292),
              (.816,-.291),(.921,-.275),(.983,-.241),(1.,-.196),(1.,.14),
              (.967,.185),(.868,.214),(.779,.229),(-.008,.229)]
        prev=None
        for h,f,col in ((-.117,.943,'243244'),(-.082,.994,rim),(-.052,1.,accent),
                        (-.018,1.,'212b35'),(-.006,.98,rim),(0,.954,rim)):
            ring=[(edge+s*t*extent*f,a+h,z+d*f) for t,d in path]
            if prev:
                for i in range(len(ring)):
                    p,q=path[i-1],path[i]
                    m.face([prev[i-1],prev[i],ring[i],ring[i-1]],col,I,
                           (s*(q[1]-p[1]),0,(p[0]-q[0])*extent))
            else:m.face(ring,'272e34',I,(0,-1,0))
            prev=ring
        m.face(prev,rim,I,(0,1,0))
        m.box(edge-s*.047,1.141,z-.184,edge+s*extent*.868,a-.104,z+.128,'475662',I)
        m.box(edge+s*.01,1.14,z-.196,edge+s*extent*.84,1.192,z-.18,'1c2631',I)
        for i in range(6):
            y=1.238+i*.036
            m.face(end(-1,z-.189,y,.65*extent,.015,edge+s*extent*.442),'24313a',I)
        if s==op:_phone(m,s,edge,z,a,extent,old)
        else:_breakers(m,s,edge,z,a,extent,old)


@lru_cache(None)
def _back(c,cap):
    im=material(c,'leather',168,202,.36)
    d=ImageDraw.Draw(im)
    for j,col in [(2,'#0f151c'),(5,'#'+cap),(7,'#'+shade(c,.87))]:
        d.rounded_rectangle((j,j,167-j,201-j),26,outline=col,width=2)
    for y in range(21,184,6):
        for x in (12,155):
            d.line((x,y,x,y+3),'#'+shade(cap,.88))
    d.rounded_rectangle((48,22,120,46),8,'#202832',outline='#'+cap,width=2)
    d.line((60,35,108,35),'#'+cap,2)
    for j in range(4):
        d.rounded_rectangle((42,72+7*j,126,76+7*j),2,'#172029')
    return im


def pockets(m,x,z,f,ink,cap):
    """Concave back pad and a raised lower map pocket with a rolled welt."""
    def rear(u,h,d):
        return (x-u,h+1.814,z-f*(.246+.134*(h+.204))-d)
    art=tile(m,'cab cushion',_back,ink,cap)
    relief(m,rear,.348*f,.429,.048,.026,ink,'242b33',I,art,4)
    relief(m,lambda i,j,t:rear(i,j-.125,t+.026),.294*f,.173,.022,.038,
           '202832@leather','1a2327',I,segments=3)
    bend(m,[rear(i*f,-.049+.009*abs(i)/.146,h) for i,h in
            ((-.149,.02),(-.146,.058),(-.119,.066),(-.032,.069),
             (.046,.069),(.131,.065),(.145,.059),(.149,.02))],.006,cap,n=6)


@lru_cache(None)
def _checklist():
    im=Image.new('RGB',(296,198),'#0f1e27')
    d=ImageDraw.Draw(im)
    d.rectangle((2,2,293,35),'#245067')
    label(d,14,18,'出乘检查',20,'#e2f4ee',150,anchor='lm')
    label(d,243,18,'CHECK',17,'#9bdadd',84)
    for j,(title,en) in enumerate((('制动','BRAKE'),('车门','DOORS'),('信号','SIGNAL'))):
        y=60+38*j
        d.rounded_rectangle((10,y-16,284,y+16),3,'#1c303a')
        d.rectangle((20,y-7,34,y+7),outline='#9edfd4',width=2)
        label(d,71,y,title,18,'#edf4f2')
        label(d,174,y,en,15,'#9cbac6')
        d.line((251,y,268,y),'#ffb87a',2)
    for i in range(6):
        d.rounded_rectangle((8+47*i,161,49+47*i,191),3,'#314855')
        label(d,30+47*i,174,'F'+str(i+1),14,'#cbdeda')
    return im


def extension(desk):
    """Side-mounted service terminal on larger, unenclosed driving desks."""
    x=desk.mid
    z=desk.z+.247
    h=desk.base+.166
    m=desk.m
    y0=desk.base+.022
    u=x+desk.half*desk.k+.16
    # Cant the edge nearest the side glass towards the driver.
    def P(a,b,t):return (u-a*.938-t*.346,h+b,z+a*.346-t*.938)
    m.box(u-.071,y0-.039,z-.073,u+.067,y0+.074,z+.006,'243142',I)
    relief(m,P,.331,.254,.023,.038,'303947','161e29',I,segments=4,seal=True)
    m.face([P(a,b,.041) for a,b in ((-.144,.104),(-.144,-.089),(.144,-.089),(.144,.104))],
           None,L,(0,0,-1),tile(m,'checklist',_checklist))
    for i in range(-3,4):
        x0=i*.038
        m.face([P(x0+a,-.106+b,.04) for a,b in ((-.011,.006),(-.011,-.006),(.011,-.006),(.011,.006))],
               '7cc599' if i==3 else '69788b',I,(0,0,-1))
    for t in (-1,1):
        q=P(.151*t,.114,.04)
        m.disc(q,(-.346,0,-.938),.005,SILVER,I,8)


def hood(m,b,z,key):
    """Driver-side fixtures high in the biggest conventional train cabs."""
    if z-b<2.17:return
    from .cabin import _speaker
    t=b+min(1.02,(z-b)*.398)
    clr='cccabc' if key.startswith('crh') else 'c9d0d3'
    for s in (-1,1):
        m.box(.182*s,3.077,t-.492,.326*s,3.293,t+.487,clr,I)
        m.box(s*.202,3.068,t-.462,s*.306,3.079,t+.458,'4c5661',I)
        m.box(s*.218,3.064,t-.44,s*.291,3.073,t+.436,'ffefd0',L)
        for u in (-1,1):
            p=t+u*.315
            m.box(s*.342,3.101,p-.119,s*.581,3.245,p+.119,clr,I)
            m.face(flat(p,.461*s,.172,.172,3.099,-1),None,I,uv=tile(m,'PA speaker',_speaker,False))
    # A moulded access hatch unites the pair of diffusers.
    m.box(-.173,3.105,t-.483,.173,3.285,t+.481,'697984',I)
    m.box(-.153,3.094,t-.461,.153,3.122,t+.466,'b9c2c6',I)
    for q in range(5):
        m.face(flat(t-.174+.062*q,0,.202,.023,3.091,-1),'3e5259',I)
