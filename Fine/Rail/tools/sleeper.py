"""CRH2E sleeper coaches. Z is longitudinal, Y=1 is the vestibule floor."""
from math import cos, sin, tau

from coaches import (end_wall, floor, passenger_door, roof, side, stripe,
                     underframe, wall, window, softcorners)
from crh2a import BANDS, WHITE, BLUE
from running import coupler
from classic import (METAL, WOOD, LINEN, MATTING, DARK_OAK, TWEED,
                     BLUE_SEAT, RUG, RUNNER, pillow, _carpet)

LENGTH = 25.
END = LENGTH/2 - .375
DOOR = END - 1.208
ROOM = 1.92
PITCH = 1.25
I = 'interior'
PANEL = 'e9e5d9'
STEEL = METAL
CLOTH = LINEN
SHEET = LINEN
INDIGO = BLUE_SEAT
DARK = '233342'
LAMP = 'fff4d2'
PEAR = WOOD
WALNUT = DARK_OAK


def box(m,*args):
    m.box(*args,I)


def plate(m,s,x,z,y,w,h,c,g=I):
    """Inward or outward facing YZ rectangle at absolute coordinate x."""
    m.face(side(s,z,y,w,h,s*x),c,g)


def number(m,s,x,z,y,n,h):
    # Two digits per plate. Reuse ten glyphs across all rooms and berths.
    plate(m,s,x,z,y,h*2.08,h*1.58,DARK)
    for j,ch in enumerate(f'{n:02d}'):
        m.label(side(s,z+s*(.5-j)*h*.76,y,h*.73,h,s*x+.002),ch,
                'fff7e6',DARK,I,'din')


def _port(m,s,z,y,w,h):
    """Recessed integrated gasket at each personal berth window.
    The cabin wall is already cut all the way through. A single blended
    splay saves a hidden layer of frames across sixty individual ports.
    """
    def rim(x,dr,r):
        return [(x*s,b,a) for a,b in softcorners(z,y,w-dr,h-dr,r)]
    outer=rim(1.42,0.,0.)
    seal=rim(1.428,0.,.106)
    interior=rim(1.326,.075,.079)
    liner=rim(1.326,0.,0.)
    glass=rim(1.407,.01545,.1004412)
    for ring,edge,ink,group,d in ((outer,seal,DARK,'body',s),
                                 (seal,interior,'192933',I,0),
                                 (interior,liner,'a1856a',I,-s)):
        for j,p in enumerate(ring):
            q=ring[j-1]
            n=(d,0,0) if d else (0,y-(p[1]+q[1])*.5,z-(p[2]+q[2])*.5)
            m.face([q,p,edge[j],edge[j-1]],ink,group,n)
    # Inward-facing liner, outer anti-glare glass and a small reveal for
    # a roller shade fixed above the pane.
    m.face(glass,'182f44ac','glass',(s,0,0))
    m.face(interior,'96b7c637','glass',(-s,0,0))
    stripe(m,s,z-w*.33,z+w*.33,y+h*.5-.066,y+h*.5-.047,'dbeef04d',1.409,'glass')
    stripe(m,-s,z-w*.46,z+w*.46,y+h*.5-.038,y+h*.5+.021,STEEL,-1.318,I)
    stripe(m,-s,z-.057,z+.057,y+h*.5-.058,y+h*.5-.017,DARK,-1.312,I)


def sidewall(m,s,pod):
    # Two genuine rows of individual lights for the longitudinal berths.
    # Shift the waist stripe below them and return to the cab line at both doors.
    for lo,hi in [(-END,-DOOR-.493),(DOOR+.493,END)]:
        y=.91
        for top,paint in BANDS:
            wall(m,s,lo,hi,y,top,paint)
            y=top
    limit=DOOR-.493
    if pod:
        span=9.63
        row=[(1.859,.526,.742),(2.701,.458,.742)]
        centers=[(j-7)*PITCH+.147 for j in range(15)]
        bands=[(.91,1.319,WHITE),(1.319,1.486,BLUE),(1.486,1.533,WHITE),
               (1.533,1.596,DARK),(2.122,2.181,DARK),(2.181,2.407,WHITE),
               (2.407,2.472,DARK),(2.93,2.994,DARK),(2.994,3.09,WHITE)]
        for d in [-1,1]:
            for a,b,c,e,color in [(.91,1.319,.91,BANDS[0][0],WHITE),
                                  (1.319,1.486,BANDS[0][0],BANDS[1][0],BLUE),
                                  (1.486,3.09,BANDS[1][0],3.09,WHITE)]:
                m.face([(s*1.42,a,d*span),(s*1.42,b,d*span),
                        (s*1.42,e,d*limit),(s*1.42,c,d*limit)],color,normal=(s,0,0))
            plate(m,-s,s*1.326,d*(span+limit)/2,2.,limit-span,2.18,PANEL)
    else:
        span=limit
        row=[(2.35,.866,1.24 if s<0 else 1.39)]
        centers=[(j-4.5)*ROOM for j in range(10)]
        bands=[(.91,BANDS[0][0],WHITE),(BANDS[0][0],BANDS[1][0],BLUE),
               (BANDS[1][0],1.917,WHITE),(2.783,BANDS[-1][0],WHITE)]
    for lo,hi,col in bands:
        wall(m,s,-span,span,lo,hi,col)
    for y,h,w in row:
        jamb=DARK if pod else WHITE
        prev=-span
        for z in centers:
            wall(m,s,prev,z-w/2,y-h/2,y+h/2,jamb)
            if pod:_port(m,s,z,y,w,h)
            else:window(m,s,z,y,w,h,True,frame=jamb,tint='172f44bd')
            prev=z+w/2
        wall(m,s,prev,span,y-h/2,y+h/2,jamb)
    for j,d in enumerate([-1,1]):
        z=d*DOOR
        index=('left_' if s<0 else 'right_')+str(j)
        passenger_door(m,s,z,True,index,-d,[(3.09,WHITE)])
        stripe(m,s,z-.493,z+.493,.91,.956,WHITE,1.42)
        stripe(m,s,z-.14,z+.14,3.103,3.169,'48535f',1.425)
        stripe(m,s,z-.095,z+.095,3.119,3.155,'ffb64c',1.427)
        for r,x,shade in [(.053,1.429,DARK),(.032,1.432,'70dc97')]:
            m.disc((s*x,1.715,z-d*.624),(s,0,0),r,shade,n=10)
        m.label(side(s,z+d*.828,2.404,.366,.192),'软卧',DARK,WHITE)
        m.label(side(s,z+d*.828,2.247,.465,.065),'SOFT SLEEPER',DARK,WHITE,font='din')
        m.label(side(s,z-d*.894,2.405,.394,.189),'CRH','f7f5ef',DARK,font='din')
        m.box(s*1.311,1.557,z+d*.641,s*1.325,1.793,z+d*.758,DARK,I)
        m.disc((s*1.309,1.683,z+d*.7),(-s,0,0),.043,'75b882',I,n=10)
        # Adhesive yellow strips mark the actual threshold.
        m.box(s*1.303,1.006,z-.456,s*1.431,1.009,z+.456,'eeb955',I)
    m.label(side(s,0,1.142 if pod else 1.26,1.413,.157),
            'CRH2E-2463' if pod else 'CRH2E-2121',DARK,WHITE,font='din')


def vestibules(m,pod):
    box(m,-1.332,.989,-END,1.332,1.,END,MATTING)
    m.box(-1.412,.861,-END,1.412,.989,END,'68727b')
    box(m,-1.338,3.122,-END,1.338,3.195,END,'f0ecde')
    # The shared roof starts at Y=3.09. A narrow headliner closes the reveal.
    for s in [-1,1]:
        box(m,s*1.301,3.082,-END,s*1.329,3.134,END,'c9c7bf')
    for d in [-1,1]:
        end_wall(m,d*END,d,True,paint=WHITE)
        coupler(m,LENGTH,d)
        floor(m,-1.158,d*9.525,1.158,d*11.85,'vest'+str(d+1))
        floor(m,-.533,d*11.657,.533,d*12.5,'end'+str(d+1))
        # Beside the communicating door and clear of both boarding paths.
        for s in [-1,1]:
            box(m,s*.657,1.017,d*11.813,s*1.308,3.11,d*12.075,'bab7ae')
            box(m,s*.697,1.105,d*11.793,s*1.276,2.984,d*11.811,PANEL)
            box(m,s*.744,1.792,d*11.767,s*.79,1.957,d*11.796,'505659')
            for k in range(4):
                y=1.237+k*.042
                m.face([(s*x,y+t,d*11.788) for x,t in
                        [(.77,0),(1.203,0),(1.203,.019),(.77,.019)]],
                       '81847f',I,(0,0,-d))
            m.box(s*.398,3.1,d*9.78,s*.556,3.12,d*11.693,LAMP,'light')
        # Linen cabinet at the closed side of the saloon entrance.
        box(m,-1.322,1,d*9.854,-.568,3.12,d*10.252,PEAR)
        box(m,-1.266,1.085,d*10.25,-.607,3.03,d*10.27,'d9bf9e')
        box(m,-.677,1.789,d*10.271,-.642,1.984,d*10.296,'6d635a')
        for q in [-1,1]:
            z=d*DOOR+q*.38
            box(m,-1.202,1.001,z,1.202,1.004,z+.023,'c8c8bc')
        if pod:
            box(m,.575,1,d*9.854,1.324,3.12,d*10.252,PANEL)
            box(m,.6,2.232,d*10.253,1.291,2.629,d*10.27,DARK)
            m.label([(.95+d*x,y,d*10.273) for x,y in
                     [(-.266,2.52),(-.266,2.35),(.266,2.35),(.266,2.52)]],
                    '请安静','fff4dc',DARK,I)


def ringlight(m,z,r):
    for j in range(12):
        def point(k,scale):
            a=tau*k/12
            return (r*scale*cos(a),3.113,z+r*scale*sin(a))
        m.face([point(j,.74),point(j,1),point(j+1,1),point(j+1,.74)],LAMP,'light',(0,-1,0))


def compartment(m,j):
    z=(j-4.5)*ROOM
    def part(x,y,u,X,Y,v,c):
        box(m,x,y,z+u,X,Y,z+v,c)
    # The doors stay pocketed so players can walk all the way into each room.
    floor(m,-.742,z-.305,.79,z+.305,'room'+str(j))
    part(-1.323,1,-.96,.386,3.122,-.92,PANEL)
    if j==9:
        part(-1.323,1,.921,.386,3.122,.96,PANEL)
    part(.305,2.939,-.92,.397,3.12,.96,PEAR)
    part(.204,2.97,-.923,.32,3.12,.923,'bba284')
    part(.177,2.949,-.36,.393,2.978,.36,'585654')
    m.box(-.903,3.093,z-.13,.109,3.121,z+.13,LAMP,'light')
    m.box(.744,3.094,z-.861,.943,3.121,z+.88,LAMP,'light')
    for d in [-1,1]:
        part(.309,1,d*.389,.387,2.939,d*.958,PEAR)
        part(.388,1.06,d*.433,.399,2.864,d*.913,TWEED)
        part(.299,1,d*.368,.415,2.969,d*.421,WALNUT)
        part(.403,1.65,d*.421,.45,1.935,d*.453,STEEL)
        part(.392,1,d*.417,.403,1.078,d*.957,WALNUT)
        # A padded headboard, berth light and a recessed screen at the foot.
        part(-1.285,1.01,d*.361,.254,1.319,d*.898,'908880')
        for y in [1.422,2.317]:
            part(-1.32,y-.137,d*.342,.282,y-.06,d*.915,INDIGO)
            part(-1.314,y-.06,d*.353,.277,y,d*.913,SHEET)
            part(-1.305,y,d*.868,.201,y+.218,d*.914,INDIGO)
            pillow(m,-1.081,z+d*.61,y,.321,.438)
            from detail import linen,club
            linen.blanket(m,-.678,-.22,y,z+d*.614,.228,'7185a2')
            linen.module(m,-.84,y+.336,z+d*.915,d)
            part(-.201,y,d*.394,.237,y+.103,d*.824,CLOTH)
            part(-.218,y+.048,d*.392,.224,y+.061,d*.826,'c5c4be')
            part(-.177,y+.103,d*.405,.217,y+.126,d*.508,CLOTH)
            part(-.169,y+.127,d*.424,.207,y+.13,d*.439,INDIGO)
            part(-1.319,y+.363,d*.733,-1.266,y+.484,d*.851,STEEL)
            m.disc((-1.26,y+.426,z+d*.793),(1,0,0),.041,LAMP,'light',n=8)
            plate(m,-1,.296,z+d*.629,y+.407,.421,.281,'555759')
            m.face(club.side(-1,z+d*.629,y+.407,.354,.216,.292),None,'light',
                   uv=club.tile(m,'salutation',club._welcome,'CRH2E'))
            # Bezel with three soft keys and stand-by telltale.
            for k in (-1,0,1):
                plate(m,-1,.291,z+d*.629+.045*k,y+.283,.027,.009,'adb8be')
            plate(m,-1,.291,z+d*.788,y+.283,.017,.01,'7abf98','light')
            # Bedside switch just below the reading light.
            plate(m,1,-1.252,z+d*.79,y+.285,.121,.081,DARK)
            plate(m,1,-1.247,z+d*.79,y+.285,.046,.044,'cabda4')
        for x in [-1.211,-.57]:
            part(x,2.217,d*.316,x+.034,2.558,d*.353,STEEL)
        part(-1.208,2.541,d*.314,-.537,2.575,d*.354,STEEL)
        # Tied-back drape beside the cabin window.
        for k,c in enumerate(['ad8e67',TWEED,'a18668']):
            u=d*(.553+k*.044)
            part(-1.321,1.813,u,-1.271-k%2*.016,2.894,u+d*.044,c)
        part(-1.277,2.16,d*.552,-1.239,2.216,d*.69,WALNUT)
    # Flip seat on the passage side. The brushed-metal handrail runs above it.
    part(1.213,1.204,-.282,1.321,1.64,.282,'b0aca4')
    part(1.189,1.249,-.24,1.214,1.609,.24,INDIGO)
    part(1.182,1.177,-.261,1.323,1.252,.261,STEEL)
    part(1.222,1.802,-.92,1.326,1.84,-.872,STEEL)
    number(m,1,.405,z+.675,2.472,j+1,.135)
    # Window table, cloth, and a stainless thermos.
    part(-1.318,1.696,-.261,-.819,1.758,.261,PEAR)
    part(-1.303,1.76,-.245,-.813,1.77,.245,TWEED)
    part(-.839,1.565,-.195,-.814,1.761,.195,'ddc9a7')
    part(-.84,1.59,-.193,-.809,1.614,.193,WALNUT)
    m.rod((-1.175,1.77,z),(-1.175,2.013,z),.062,STEEL,I,n=8)
    m.rod((-1.175,2.013,z),(-1.175,2.069,z),.067,DARK,I,n=8)
    part(-1.125,1.924,-.015,-1.057,1.975,.015,DARK)
    part(-1.079,1.848,-.016,-1.052,1.965,.016,DARK)
    # Two cantilevered steps mounted on the pocket-door jamb.
    part(.272,1.526,-.415,.318,1.984,-.365,'6e7679')
    for k in range(2):
        part(.104,1.599+.278*k,-.406,.289,1.642+.278*k,-.321,STEEL)


def curtain(m,s,z,y,width):
    # Deep pleats at the open end. A few curtains extend part-way.
    for k,col in enumerate(['a39a89',TWEED,'b5ab9e',LINEN,'b3aa9a',TWEED]):
        def end(j):
            return (s*(.448+.033*(j%2)),z-width*j/6)
        a,u=end(k)
        b,v=end(k+1)
        m.face([(a,y,u),(b,y,v),(b,y+.792,v),(a,y+.792,u)],col,I,(-s,0,0))


def nook(m,s,j,start=-7.5*PITCH):
    a=start+j*PITCH
    # A pod repeats sixty times. Emit only exposed facets of each fitting,
    # skipping backs next to partitions, undersides on beds and joined ends.
    def part(x,y,u,X,Y,v,col,facets):
        faces={'i':([(x,y,u),(x,y,v),(x,Y,v),(x,Y,u)],(-s,0,0)),
               'o':([(X,y,u),(X,y,v),(X,Y,v),(X,Y,u)],(s,0,0)),
               't':([(x,Y,u),(x,Y,v),(X,Y,v),(X,Y,u)],(0,1,0)),
               'b':([(x,y,u),(x,y,v),(X,y,v),(X,y,u)],(0,-1,0)),
               'f':([(x,y,v),(x,Y,v),(X,Y,v),(X,y,v)],(0,0,1)),
               'r':([(x,y,u),(x,Y,u),(X,Y,u),(X,y,u)],(0,0,-1))}
        for face in facets:
            q,n=faces[face]
            m.face([(s*i,h,a+z) for i,h,z in q],col,I,n)
    # The partition stops short of the window, letting the feet extend into
    # the otherwise unused pocket below the next passenger's writing desk.
    part(.446,1,-.02,.946,3.122,.02,'d2c8b9','orf')
    part(.952,1,.386,1.325,3.122,.412,PANEL,'irf')
    part(.423,1,-.042,.495,3.117,.042,'6e706e','irf')
    part(.39,1.082,.269,.434,2.82,.303,STEEL,'irfot')
    part(.397,1.082,.026,.429,2.82,.052,STEEL,'irft')
    for y in [1.274,1.562,1.85,2.138]:
        part(.367,y,.027,.451,y+.034,.3,'adb4b6','iotb')
    plate(m,-s,s*.447,a+.715,1.07,.73,.096,'454b51')
    for level,y in enumerate([1.277,2.214]):
        # Upholstered headrest, pillows, linen and folded edge of the cover.
        part(.489,y,.038,.896,y+.354,.095,BLUE_SEAT,'ifot')
        pillow(m,s*.719,a+.263,y,.404,.294)
        from detail import linen
        linen.blanket(m,*sorted([s*.484,s*1.297]),y,a+.958,.265,'d1cec0')
        linen.module(m,s*1.124,y+.51,a+.026,-1)
        part(.911,y+.332,.021,1.32,y+.381,.385,WOOD,'itbrf')
        part(.927,y,.023,.956,y+.332,.385,WALNUT,'iof')
        # Warm reading light above the cushion, dark electrical panel beside it.
        def panel(x,h,X,H,c,g=I):
            m.face([(s*q,r,a+.025) for q,r in [(x,h),(X,h),(X,H),(x,H)]],
                   c,g,(0,0,1))
        panel(.598,y+.652,.824,y+.7,LAMP,'light')
        panel(.544,y+.426,.781,y+.548,'757575')
        # A metallic reveal, reading switch and illuminated locator.
        m.face([(s*t,u,a+.028) for t,u in [(.73,y+.444),(.768,y+.444),(.768,y+.529),(.73,y+.529)]],
               STEEL,I,(0,0,1))
        m.face([(s*t,u,a+.029) for t,u in [(.741,y+.496),(.757,y+.496),(.757,y+.513),(.741,y+.513)]],
               '7adde0','light',(0,0,1))
        for x in [.595,.68]:
            m.disc((x*s,y+.484,a+.027),(0,0,1),.027,'313539',I,n=5)
        if level:
            part(.425,y-.107,.366,.455,y+.159,.864,'b3ac9e','irofb')
            part(.424,y+.152,.366,.466,y+.188,.876,STEEL,'iroft')
        else:
            part(.424,y-.199,.347,.452,y+.274,.673,'d3b38b','irof')
            part(.42,y+.27,.341,.459,y+.298,.684,STEEL,'iroft')
        n=4*j+2*(s>0)+level+1
        number(m,-s,s*.415,a+.497,y+.082,n,.084)
        width=.423 if n%13==0 else .159+(n%3)*.022
        curtain(m,s,a+1.218,y+.03,width)


def longitudinal(m):
    floor(m,-.353,-9.859,.353,9.859,'aisle')
    _carpet(m,-.473,.473,9.815,RUNNER)
    for s in [-1,1]:
        # The final pocket extends beyond the last visible berth.
        box(m,s*.446,1,-9.424,s*1.324,1.14,9.814,'626567')
        for y in [1.277,2.214]:
            box(m,s*.448,y-.122,-9.411,s*1.322,y-.048,9.814,INDIGO)
            box(m,s*.461,y-.047,-9.407,s*1.32,y,9.811,SHEET)
        box(m,s*.449,1,9.344,s*.969,3.122,9.825,PANEL)
        box(m,s*.969,1,9.778,s*1.321,3.122,9.825,PANEL)
        box(m,s*.954,1,-9.415,s*1.322,3.122,-9.357,PANEL)
        box(m,s*.439,3.072,-9.42,s*.506,3.122,9.777,STEEL)
        box(m,s*.357,1.006,-9.361,s*.372,1.009,9.361,'b3b1a1')
        for j in range(15):
            nook(m,s,j)
    for j in range(9):
        ringlight(m,(j-4)*2.17,.212)


def transverse(m):
    floor(m,.45,-9.783,1.175,9.783,'aisle')
    _carpet(m,.39,1.326,9.66,RUG)
    for x in [.451,1.142]:
        box(m,x,1.007,-9.562,x+.022,1.009,9.562,'bcaa82')
    box(m,1.207,1.821,-9.564,1.245,1.854,9.562,STEEL)
    for j in range(10):
        compartment(m,j)


def build(m,key):
    if key not in ('crh2e_sleep','crh2e_pod'):
        raise ValueError(key)
    pod=key=='crh2e_pod'
    for s in [-1,1]:
        sidewall(m,s,pod)
    roof(m,-END,END,True,[WHITE,WHITE,'d9dfe4','c3cbd2','b8c0c9','aebabf','a6b0b9'])
    underframe(m,-END,END,True,False,(-6.8,6.8))
    vestibules(m,pod)
    if pod:
        longitudinal(m)
    else:
        transverse(m)

def pod_section(m,lo,hi,count):
    """Shortened berth bank for the two 40-berth driving cars and the 20-berth buffet."""
    span=count*PITCH
    start=(lo+hi-span-.404)/2
    stop=start+span
    a,b=start-.058,stop+.045
    assert lo<a<b<hi
    bands=[(.91,1.319,WHITE),(1.319,1.486,BLUE),(1.486,1.533,WHITE),
           (1.533,1.596,DARK),(2.122,2.181,DARK),(2.181,2.407,WHITE),
           (2.407,2.472,DARK),(2.93,2.994,DARK),(2.994,3.09,WHITE)]
    for s in (-1,1):
        for near,far in [(a,lo),(b,hi)]:
            for l,h,y,Y,c in [(.91,1.319,.91,1.635,WHITE),
                              (1.319,1.486,1.635,1.802,BLUE),
                              (1.486,3.09,1.802,3.09,WHITE)]:
                m.face([(s*1.42,l,near),(s*1.42,h,near),
                        (s*1.42,Y,far),(s*1.42,y,far)],c,normal=(s,0,0))
            plate(m,-s,s*1.326,(near+far)/2,2.,abs(near-far),2.18,PANEL)
        for l,h,c in bands: wall(m,s,a,b,l,h,c)
        for y,h in [(1.859,.526),(2.701,.458)]:
            prev=a
            for j in range(count):
                z=start+(j+.5)*PITCH+.147
                wall(m,s,prev,z-.371,y-h/2,y+h/2,DARK)
                _port(m,s,z,y,.742,h)
                prev=z+.371
            wall(m,s,prev,b,y-h/2,y+h/2,DARK)
        box(m,s*.446,1,start-.045,s*1.324,1.14,stop+.409,'626567')
        for y in (1.277,2.214):
            box(m,s*.448,y-.122,start-.038,s*1.322,y-.048,stop+.404,INDIGO)
            box(m,s*.461,y-.047,start-.036,s*1.32,y,stop+.402,SHEET)
        box(m,s*.449,1,stop-.022,s*.969,3.122,stop+.411,PANEL)
        box(m,s*.969,1,stop+.376,s*1.321,3.122,stop+.411,PANEL)
        box(m,s*.954,1,start-.041,s*1.322,3.122,start+.02,PANEL)
        box(m,s*.439,3.072,start-.04,s*.506,3.122,stop+.379,STEEL)
        for j in range(count):
            nook(m,s,j,start)
