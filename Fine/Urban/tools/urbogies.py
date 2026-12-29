"""Mode-specific pivot meshes, guide shoes, suspension hangers and fairings.

Coordinates in blocks. Rail contacts are matched to railstyles, independently
of the lateral scale of the saloon. MTR rotates these bogies at the pivots.
"""
from math import ceil, sin, cos, pi
from mesh import Mesh
from coaches import side
from detail.running import coil
from detail.parts import bend,turned

RUBBER='1c2025'
HUB='6e7980'
STEEL='4c5963'
EDGE='a6b0b1'
IRON='323943'
BLACK='242a30'
OXIDE='a27143'
WITNESS='d2ac61'
# Common finishes shared with current collectors.  Keep fine features such as
# bolt heads and edge returns untiled to avoid aliasing on the smaller facets.
CAST='323943@metal'
PLATE='4c5963@metal'
BRIGHT='8f9899@metal'
MACHINED='6e7980@metal'
TYRE='1c2025@rubber'

# Maximum longitudinal extent either side of each MTR pivot.
REACH=dict(val=1.09,yellow=1.35,tram=.53,tram_twin=1.01,heritage=1.075,saddle=1.35,sky=1.10,skyMag=1.10,maglev=1.68,fast=2.35)


from detail import service

def _stud(m,s,x,y,z,r=.023):
    m.disc((x*s,y,z),(s,0,0),r,EDGE,n=6)

def _tire(m,p,q,r,n=16):
    """Round the load-bearing shoulders without changing the contact patch.

    All tires are parallel to either X or Y. Cardinal samples are important:
    they keep the tangent point exactly on the beam, even on small rollers.
    """
    axis=tuple(b-a for a,b in zip(p,q))
    # Two drainage channels in the tread. In every case the lands still
    # project to exactly the prescribed bearing radius.
    length=max(map(abs,axis))
    outline=((0,.823,RUBBER),(.044,.946,'353940'),(.106,1.,'242b31'),
             (.299,1.,TYRE),(.315,.972,'171c1f'),(.351,.972,'171b1f'),(.366,1.,'34383c'),
             (.632,1.,TYRE),(.647,.972,'171c1f'),(.681,.972,'181c21'),(.697,1.,'35383d'),
             (.896,1.,TYRE),(.956,.946,'23292d'),(1.,.823,RUBBER))
    turned(m,p,axis,[(a*length,v*r,c) for a,v,c in outline],
           'body',max(n,24 if r>.2 else 16))


def _helix(m,s,x,y,z):
    coil(m,x*s,y,z,.093,.222,.014)


def _flex(m,s,path,ink='3e352b',radius=.012):
    bend(m,[(s*x,y,z) for x,y,z in path],radius,ink,'body',6)


def _datum(m,s,x,y,z,length=.047,height=.014):
    """Gold torque witness across a joint or its inspection fastener."""
    m.face(side(s,z,y,length,height,x),WITNESS)


def _wheel(m,s,z,r,old):
    # Tread on the grooved rail, inner flange in the slot, exposed outer hub.
    h=.26428+r
    # Integer multiples of four retain the bottom tangent of the rail.
    turned(m,(s*.684,h,z),(s,0,0),
           [(0,r+.009,IRON),(.009,r+.024,HUB),(.022,r+.024,'77848a'),(.034,r,EDGE),
            (.124,r,BRIGHT),(.135,r-.012,'919fa4'),(.135,r-.027,STEEL)],'body',32)
    m.disc((s*.821,h,z),(s,0,0),r-.028,CAST,n=16)
    m.rod((s*.822,h,z),(s*.862,h,z),r*.53,HUB,n=12)
    m.rod((s*.862,h,z),(s*1.133,h,z),r*.28,BLACK)
    for j in range(6):
        theta=pi*(j+.5)/3
        _stud(m,s,.823,h+r*.708*sin(theta),z+r*.708*cos(theta),.014)
    if old:
        # Oil box with cover, segmented spring hangers and the brake shoe.
        m.box(s*.92,h-.11,z-.115,s*1.101,h+.12,z+.115,IRON)
        m.box(s*1.101,h-.071,z-.103,s*1.15,h+.071,z+.103,MACHINED)
        m.box(s*1.14,h+.04,z-.11,s*1.17,h+.102,z+.11,STEEL)
        for e in (-1,1):
            m.box(s*.919,h-.136,z+e*.112,s*1.126,h+.184,z+e*.164,BLACK)
            _stud(m,s,1.151,h-.031,z+.061*e,.018)
        _datum(m,s,1.172,h+.072,z,.113,.017)
        m.box(s*1.078,h-.041,z-.051,s*1.164,h+.021,z+.051,'594835')
        m.disc((1.165*s,h-.008,z),(s,0,0),.024,'cc9e53',n=8)
        m.disc((1.167*s,h-.008,z),(s,0,0),.017,'a27241',n=6)
        _flex(m,s,[(1.133,h+.084,z-.084),(1.167,h+.11,z-.09),
                   (1.186,h+.115,z),(1.166,h+.11,z+.09),(1.131,h+.083,z+.09)],
              'ad9e80',.008)
        t=1 if z>0 else -1
        m.box(s*.706,h-.124,z+t*(r+.01),s*.848,h+.11,z+t*(r+.089),IRON)
        m.rod((s*.78,h+.064,z+t*(r+.046)),(s*.965,.749,z+t*.205),.032,STEEL,n=6)
    else:
        m.box(.89*s,h-.139,z-.175,1.114*s,h+.142,z+.175,PLATE)
        m.rod((s*1.114,h,z),(s*1.16,h,z),r*.42,HUB,n=10)
        m.disc((s*1.162,h,z),(s,0,0),r*.31,IRON,n=10)
        m.disc((s*1.163,h,z),(s,0,0),r*.112,HUB,n=8)
        for j in range(6):
            _stud(m,s,1.164,h+.054*sin(pi*j/3),z+.054*cos(pi*j/3),.012)
        _datum(m,s,1.167,h,z+.08,.055,.012)
        k=1 if z<=0 else -1
        _flex(m,s,[(1.158,h,z),(1.19,h,z),(1.199,h+.012,z-.029*k),
                   (1.174,h+.098,z-.087*k),(1.131,h+.157,z-.096*k),
                   (1.083,h+.183,z-.101*k)],'21252b',.009)
        m.rod((1.162*s,h,z),(1.186*s,h,z),.02,'9b6e44',n=7)


def _street(m,kind):
    old=kind=='heritage'
    twin=kind=='tram_twin'
    r=.276 if old else .241
    axles=(-.69,.69) if old else (-.632,.632) if twin else (0,)
    if old:
        # Classic steel bolster truck: continuous axle and laminated springs.
        m.box(-1.064,.52,-.197,1.064,.746,.197,IRON)
        m.rod((0,.724,0),(0,.866,0),.23,BLACK,n=10)
        for z in axles:
            m.rod((-.72,.26428+r,z),(.72,.26428+r,z),.081,STEEL)
        for s in (-1,1):
            m.box(.901*s,.687,-.96,1.131*s,.816,.96,CAST)
            m.box(1.129*s,.73,-.959,1.151*s,.779,.959,STEEL)
            m.box(1.005*s,.818,-.294,1.089*s,.861,.294,HUB)
            for t in (-1,1):
                m.box(.912*s,.42,.399*t,1.119*s,.685,.472*t,IRON)
                m.rod((1.115*s,.462,.451*t),(1.114*s,.763,.913*t),.031,HUB,n=6)
                _helix(m,s,1.008,.46,.259*t)
                _stud(m,s,1.152,.748,t*.829)
                _stud(m,s,1.152,.748,t*.479)
            for n in range(4):
                span=.491-n*.067
                m.box(.958*s,.378+.033*n,-span,1.116*s,.402+.033*n,span,STEEL if n%2 else HUB)
            m.box(.934*s,.365,-.082,1.144*s,.574,.082,BLACK)
    else:
        # Short articulated modules use opposed independent wheels so the
        # centre aisle can pass over the recessed bridge between the motors.
        reach=.941 if twin else .518
        m.box(-.693,.404,-.151,.693,.543,.151,IRON)
        if twin:
            for z in (-.368,.368):
                m.box(-.569,.429,z-.045,.569,.54,z+.045,STEEL)
        for s in (-1,1):
            m.box(.47*s,.587,-reach,.627*s,.783,reach,BLACK)
            # Two transverse cradles tie the outboard suspension pockets
            # into the recessed bridge, clearing each wheel on both sides.
            for t in (-1,1):
                z=t*(.216 if twin else .36)
                m.box(.417*s,.617,z-.074,1.039*s,.696,z+.074,HUB)
                m.box(.459*s,.427,z-.104,.574*s,.687,z+.104,STEEL)
                m.rod((s*.495,.476,z),(s*.499,.467,.053*t),.036,STEEL,n=6)
            m.box(.914*s,.648,-reach,1.115*s,.824,reach,CAST)
            m.face(side(s,0,.727,2*reach-.023,.025,1.117),HUB)
            for z in axles:
                m.rod((s*.448,.26428+r,z),(s*.695,.26428+r,z),.084,STEEL)
                m.box(s*.426,.487,z-.186,s*.607,.699,z+.186,HUB)
            for t in (-1,1):
                z=(.227 if twin else .346)*t
                m.box(s*.927,.781,z-.081,s*1.147,.862,z+.081,STEEL)
                for j in range(3):
                    y=.451+.082*j
                    m.box(s*.948,y,z-.082,1.132*s,y+.05,z+.082,HUB)
                # Piston enters the wider, dark outer damper body.
                m.rod((s*1.137,.489,z+.119*t),(s*1.136,.791,z-.074*t),.021,'abb7be',n=6)
                m.rod((s*1.137,.489,z+.119*t),(s*1.1365,.66,z+.0097*t),.037,STEEL,n=6)
                _stud(m,s,1.154,.787,z-.073*t,.024)
            if twin:
                m.rod((s*.97,.479,-.288),(s*.97,.479,.288),.151,IRON)
                m.box(.676*s,.297,-.329,.825*s,.356,.329,HUB)
                m.box(.693*s,.353,-.303,.81*s,.575,.303,BLACK)
    for z in axles:
        for s in (-1,1):
            _wheel(m,s,z,r,old)


def _saddle(m):
    # Four load tires on the crown of the beam, four horizontal guide tires
    # near its top corners, and two stabilizers well below the centreline.
    for z in (-.669,.669):
        m.rod((-.848,.532,z),(.848,.532,z),.085,STEEL)
        for s in (-1,1):
            _tire(m,(s*.034,.532,z),(s*.367,.532,z),.282)
            m.disc((s*.371,.532,z),(s,0,0),.179,STEEL,n=12)
            m.rod((s*.371,.532,z),(s*.509,.532,z),.131,HUB,n=8)
            m.box(s*.538,.415,z-.164,s*.918,.629,z+.164,BLACK)
    m.box(-.793,.589,-.242,.793,.759,.242,STEEL)
    for s in (-1,1):
        m.box(.498*s,.33,-1.221,.949*s,.485,1.221,CAST)
        m.box(.652*s,.641,-1.11,.884*s,.777,1.11,PLATE)
        m.box(.851*s,.411,-.51,1.037*s,.614,.51,MACHINED)
        # Secondary springs and two dampers connect the frame to the body.
        for t in (-1,1):
            for j in range(3):
                y=.647+j*.073
                m.rod((s*.845,y,.348*t),(s*.845,y+.068,.348*t),.202,BLACK if j==1 else IRON)
            m.rod((s*1.029,.392,.602*t),(s*1.054,.803,.288*t),.051,STEEL)
            z=t*1.005
            m.box(.575*s,.178,z-.166,.901*s,.463,z+.166,STEEL)
            m.rod((s*.718,-.174,z),(s*.718,.296,z),.112,HUB,n=6)
            _tire(m,(s*.718,-.086,z),(s*.718,.137,z),.298,n=12)
            m.rod((s*.718,-.113,z),(s*.718,-.087,z),.193,STEEL,n=7)
            m.rod((s*.718,.138,z),(s*.718,.168,z),.191,STEEL,n=7)
            m.box(s*.936,.205,z-.144,s*1.04,.431,z+.144,BLACK)
            for d in (-1,1):
                _stud(m,s,1.042,.251,z+.086*d)
                _stud(m,s,1.042,.384,z+.086*d)
            _datum(m,s,1.045,.251,z+.066)
            # Hanger and diagonal struts carry the stabilizing wheel.
            m.rod((s*.845,.347,.592*t),(s*.836,-.731,.104*t),.075,STEEL,n=6)
        m.box(.713*s,-.716,-.111,.935*s,.38,.111,CAST)
        m.box(.564*s,-.793,-.152,.896*s,-.713,.152,MACHINED)
        m.face(side(s,0,-.216,.088,.844,.937),BLACK)
        m.face(side(s,0,-.216,.027,.819,.939),HUB)
        for y in (-.651,.213):
            _stud(m,s,.941,y,0,.034)
            _datum(m,s,.944,y,.033)
        m.rod((s*.702,-1.105,0),(s*.702,-.753,0),.117,HUB)
        _tire(m,(s*.702,-1.069,0),(s*.702,-.842,0),.282,n=12)
        m.rod((s*.702,-1.085,0),(s*.702,-1.07,0),.185,STEEL)
        # Paired insulated current shoes on opposite sides of the hanger.
        for t,y in ((1,-.615),(-1,-.355)):
            m.box(.695*s,y-.043,-.055,.807*s,y+.043,t*.539,BLACK)
            m.rod((s*.58,y,.461*t),(s*.798,y,.461*t),.082,OXIDE,n=6)
            m.box(.524*s,y-.038,.341*t,.59*s,y+.038,.587*t,MACHINED)
            # Copper shunt and insulated terminal on the outer shoe holder.
            m.disc((s*.801,y,.461*t),(s,0,0),.061,'bd8655',n=8)
            _stud(m,s,.803,y,.461*t,.034)
            _flex(m,s,[(.788,y,.444*t),(.829,y-.044,.411*t),(.865,y-.06,.388*t),
                       (.915,y-.067,.226*t),(.931,y-.019,.128*t),(.894,y+.07,.051*t)],
                  '7c553c',.014)
        # Protective shroud and stabilizer attachment to the lateral web.
        m.rod((.718*s,-.789,0),(.718*s,-.814,0),.155,STEEL)
        m.rod((.718*s,-.815,0),(.718*s,-.84,0),.137,BLACK)
        for t in (-1,1):
            _flex(m,s,[(.747,.246,1.004*t),(.819,.243,.839*t),(.938,.159,.701*t),
                       (.973,.168,.609*t),(.988,.29,.46*t),(.939,.394,.452*t)],
                  '26272a',.019)


def _sky(m,permanent=False):
    # Rubber tires ride inside the slotted overhead box. The hanger throat is
    # deliberately narrower than its .44 opening to allow rolling on curves.
    m.box(-.296,4.288,-.906,.296,4.603,.906,CAST)
    if permanent:
        # Xingguo experimental train: permanent-magnet strips replace
        # the load tires. The lateral rollers still keep it centred.
        m.box(-.343,4.596,-.885,.343,4.982,.885,PLATE)
        m.box(-.317,4.98,-.838,.317,5.077,.838,MACHINED)
        for s in (-1,1):
            m.box(.254*s,4.317,-.996,.708*s,4.443,.996,BLACK)
            for i in range(8):
                z=.249*i-.983
                m.box(.308*s,4.163,z,.661*s,4.338,z+.233,PLATE)
                m.box(.323*s,4.14,z,.649*s,4.164,z+.233,EDGE)
                m.box(.664*s,4.201,z+.015,.679*s,4.262,z+.218,OXIDE)
                for d in (.045,.188):
                    _stud(m,s,.681,4.231,z+d,.017)
                m.face(side(s,z+.116,4.177,.16,.012,.663),BLACK)
    for t in (-1,1):
        z=t*.593
        if not permanent:
            m.rod((-.724,4.392,z),(.724,4.392,z),.082,HUB)
        for s in (-1,1):
            if not permanent:
                _tire(m,(.344*s,4.392,z),(.669*s,4.392,z),.292,n=12)
                m.disc((.672*s,4.392,z),(s,0,0),.172,STEEL,n=12)
                m.rod((.668*s,4.392,z),(.73*s,4.392,z),.094,EDGE)
                m.disc((.732*s,4.392,z),(s,0,0),.073,IRON,n=8)
                _stud(m,s,.734,4.392,z,.044)
                _datum(m,s,.736,4.392,z+.046)
            m.box(.164*s,4.636,z-.12,.674*s,4.74,z+.12,STEEL)
            m.rod((.626*s,4.692,z),(.626*s,4.945,z),.062,HUB)
            _tire(m,(.626*s,4.772,z),(.626*s,4.904,z),.184,n=16)
        m.box(-.173,3.829,z-.127,.173,4.354,z+.127,PLATE)
        m.box(-.245,3.788,z-.187,.245,3.96,z+.187,CAST)
        for s in (-1,1):
            m.rod((s*.233,3.865,z),(s*.289,3.865,z),.081,HUB)
            _stud(m,s,.291,3.865,z,.042)
            _datum(m,s,.293,3.865,z+.045,.068)
            for d in (-1,1):
                _stud(m,s,.247,3.927,z+d*.132,.019)
            m.rod((s*.244,3.842,z),(s*.638,3.631,z-.228*t),.043,STEEL)
            _flex(m,s,[(.232,3.927,z-.09*t),(.327,3.935,z-.099*t),
                       (.372,3.893,z-.141*t),(.387,3.796,z-.239*t),
                       (.431,3.735,z-.278*t),(.498,3.71,z-.288*t),(.543,3.63,z-.275*t)],
                  '313437',.016)
            m.rod((.298*s,3.816,z-.031*t),(.485*s,3.719,z-.14*t),.052,'747c7f',n=9)
            m.rod((s*.142,4.005,z-.125),(.142*s,4.005,z+.125),.014,EDGE)
    m.box(-.309,3.723,-1.01,.309,3.802,1.01,BLACK)
    for s in (-1,1):
        m.box(s*.245,3.637,-1.084,s*.423,3.759,1.084,PLATE)
        m.box(s*.422,3.676,-.848,s*.436,3.715,.848,EDGE)
        for t in (-1,1):
            m.box(.184*s,3.592,.331*t,.68*s,3.657,.87*t,IRON)
            m.box(.651*s,3.463,.368*t,.73*s,3.669,.827*t,HUB)
            for z in (.457,.751):
                _stud(m,s,.732,3.626,z*t,.021)


def _levitate(m,fast):
    # The two magnetic systems have different clearances and shoe topology.
    # Maglev: a short-stator motor over two F rails with opposed pole faces.
    # Fast: guidance plates outside a T beam, lift packs under its shoulders.
    length=2.336 if fast else 1.664
    count=6 if fast else 4
    for t in (-1,1):
        z=t*(length-.453)
        m.box(-1.183,.57,z-.098,1.183,.652,z+.098,STEEL)
        for s in (-1,1):
            m.rod((s*.713,.653,z),(s*.713,.86,z),.168,IRON,n=8)
            m.rod((s*.713,.703,z),(s*.713,.766,z),.178,BLACK,n=8)
            m.rod((s*.946,.626,z-.261*t),(s*.948,.822,z+.211*t),.045,HUB,n=6)
    for s in (-1,1):
        if fast:
            m.box(1.065*s,.526,-length,1.274*s,.708,length,BLACK)
            m.box(1.241*s,.025,-length,1.318*s,.666,length,PLATE)
            m.box(.748*s,.011,-length,1.285*s,.092,length,CAST)
        else:
            m.box(.642*s,.464,-length,1.235*s,.608,length,CAST)
            m.box(1.145*s,.136,-length,1.258*s,.553,length,PLATE)
            m.box(.618*s,.136,-length,.717*s,.576,length,MACHINED)
            m.box(.661*s,.65,-length,1.02*s,.745,length,BLACK)
        for j in range(count):
            lo=-length+2*length*j/count+.021
            hi=-length+2*length*(j+1)/count-.021
            mid=(lo+hi)/2
            if fast:
                m.box(.823*s,.094,lo,1.198*s,.159,hi,MACHINED)
                m.box(1.213*s,.216,lo,1.25*s,.418,hi,IRON)
                m.box(1.319*s,.137,lo,1.338*s,.514,hi,BLACK)
                m.box(1.337*s,.218,lo+.028,1.341*s,.502,hi-.028,PLATE)
                m.box(1.34*s,.261,lo+.054,1.346*s,.284,hi-.054,HUB)
                for t in (-1,1):
                    _stud(m,s,1.344,.471,mid+.27*t,.016)
            else:
                m.box(.768*s,.384,lo,1.093*s,.471,hi,MACHINED)
                m.box(.618*s,.133,lo,.855*s,.198,hi,IRON)
                m.box(1.006*s,.133,lo,1.237*s,.198,hi,IRON)
                m.box(.777*s,.197,lo,.856*s,.204,hi,EDGE)
                m.box(1.008*s,.197,lo,1.089*s,.204,hi,EDGE)
                m.box(1.259*s,.175,lo,1.286*s,.493,hi,BLACK)
                m.box(1.282*s,.221,lo+.033,1.292*s,.47,hi-.033,PLATE)
                m.box(1.291*s,.235,lo+.053,1.298*s,.272,hi-.053,HUB)
                for t in (-1,1):
                    _stud(m,s,1.294,.428,mid+.28*t,.02)
            # Recessed inspection slot, polished sill, exposed coil carrier
            # and two lower captive screws. All sit outside the air gap.
            x,y=(1.344,.387) if fast else (1.295,.366)
            m.face(side(s,mid,y,.384,.101,x),BLACK)
            m.face(side(s,mid,y-.046,.38,.011,x+.0015),EDGE)
            for k in range(3):
                m.face(side(s,mid+.11*(k-1),y,.094,.059,x+.002),HUB)
            for t in (-1,1):
                _stud(m,s,x,.307,mid+.27*t,.015)
            _datum(m,s,x+.003,.307,mid-.248)
            # Lift-module loom. Loop shallow enough to stay outside the
            # air gap and clear of the unit alongside it on tight curves.
            _flex(m,s,[(x-.036,y-.03,mid+.146),(x+.021,y-.039,mid+.159),
                       (x+.024,y-.084,mid+.204),(x+.022,y-.159,mid+.176),
                       (x+.011,y-.176,mid+.123),(x-.047,y-.177,mid+.103)],
                  '312f2b',.0095)
            m.rod(((x-.023)*s,y,mid-.153),((x+.009)*s,y,mid-.153),.022,OXIDE)
            _stud(m,s,x+.012,y,mid-.153,.014)
            for k in range(6):
                c=mid+.025*(k-2.5)
                m.face(side(s,c,y,.011,.06,x+.004),'2f3940')
            # Laminated back iron, behind the guidance surface.
            depth=.741 if fast else .62
            for k in (-1,1):
                m.box((depth+.021)*s,.055 if fast else .234,mid+.23*k,
                      (depth-.002)*s,.082 if fast else .367,mid+.23*k+.043,'596268')


def _medium(m,val):
    """Independent rubber running/steering wheels or a third-rail steel truck."""
    # Center strips on the paving take the load of the VAL running tires.
    # The steel vehicle retains the same flange clearance as a streetcar.
    m.box(-.552,.615,-.187,.552,.817,.187,CAST)
    m.rod((0,.735,0),(0,.877,0),.281,STEEL,n=16)
    if val:
        m.rod((-1.11,.53,0),(1.11,.53,0),.095,PLATE,n=12)
        m.box(-.434,.413,-.328,.434,.659,.328,IRON)
    else:
        for z in [-.94,.94]:
            m.rod((-.732,.54128,z),(.732,.54128,z),.072,CAST,n=12)
            for s in [-1,1]:
                _wheel(m,s,z,.277,False)
                m.box(.376*s,.46,z-.116,.591*s,.639,z+.116,BLACK)
    for s in (-1,1):
        if val:
            _tire(m,(.772*s,.53,0),(1.059*s,.53,0),.28,24)
            for x,rad,c in [(1.061,.204,STEEL),(1.069,.178,IRON),(1.078,.153,EDGE),(1.084,.122,STEEL),(1.111,.084,CAST)]:
                m.disc((x*s,.53,0),(s,0,0),rad,c,n=20)
            for j in range(8):
                _stud(m,s,1.089,.53+.103*sin(pi*j/4),.103*cos(pi*j/4),.012)
            for t in (-1,1):
                # Vertical-axis pneumatic guide rollers, welded carriers, buffers.
                z=.786*t
                _tire(m,(s*1.077,.459,z),(s*1.077,.64,z),.182,16)
                m.rod((s*1.077,.436,z),(s*1.077,.726,z),.094,STEEL,n=10)
                m.box(s*.512,.644,z-.115,s*1.191,.714,z+.115,PLATE)
                m.rod((s*.693,.602,0),(s*.925,.666,z),.046,CAST,n=6)
                _helix(m,s,.822,.553,t*.421)
                m.box(s*.649,.753,.287*t,s*.991,.843,.723*t,PLATE)
                m.box(s*1.095,.461,z-.086,s*1.145,.483,z+.086,WITNESS)
            m.box(s*.483,.542,-.997,s*.681,.711,.997,CAST)
        else:
            m.box(s*.904,.673,-1.24,s*1.115,.799,1.24,CAST)
            m.box(s*.951,.791,-.632,s*1.116,.853,.632,BLACK)
            m.box(s*1.117,.744,-1.235,s*1.126,.785,1.235,HUB)
            for t in (-1,1):
                _helix(m,s,1.007,.433,t*.419)
                m.box(s*.927,.416,t*.245,s*1.123,.459,t*.561,CAST)
                m.rod((s*.863,.542,t*.813),(s*1.108,.707,t*.401),.029,BRIGHT,n=8)
                _stud(m,s,1.137,.748,t*1.141)
                _stud(m,s,1.137,.748,t*.623)
            m.box(s*.944,.357,-.213,s*1.095,.652,.213,PLATE)
            m.box(s*1.096,.442,-.091,s*1.247,.498,.091,BLACK)
            m.box(s*1.208,.439,-.303,s*1.245,.516,.303,OXIDE)
            m.box(s*1.243,.442,-.285,s*1.252,.486,.285,BRIGHT)
        _datum(m,s,1.129,.74,0,.105,.018)

def bogie(atlas,kind):
    m=Mesh(atlas)
    m.profile={}
    if kind in ('tram','tram_twin','heritage'):
        _street(m,kind)
    elif kind in ('val','yellow'):
        _medium(m,kind=='val')
    elif kind=='saddle':
        _saddle(m)
    elif kind in ('sky','skyMag'):
        _sky(m,kind=='skyMag')
    elif kind in ('maglev','fast'):
        _levitate(m,kind=='fast')
    else:
        raise ValueError('Unknown running gear: '+kind)
    assert max(abs(z) for x,y,z in m.v)<=REACH[kind],kind
    return m


def _lip(m,s,a,b,profile):
    """Extrude the rounded lower return of an equipment door or belly pan."""
    for (x,y,c),(u,v,_) in zip(profile,profile[1:]):
        m.face([(s*x,y,a),(s*u,v,a),(s*u,v,b),(s*x,y,b)],c,normal=(s,-1,0))
    for z,t in ((a,-1),(b,1)):
        m.face([(s*profile[-1][0],profile[0][1],z)]+[(s*x,y,z) for x,y,_ in profile],
               profile[0][2],normal=(0,0,t))


def _hatches(m,s,lo,hi,top,base,x,paint,step,vents):
    # Dark recess behind separate service hatches, with flush latches.
    if hi-lo<.28:return
    n=max(1,ceil((hi-lo)/step))
    span=(hi-lo)/n
    y=(base+top)/2
    height=top-base
    m.box((x-.046)*s,base,lo,(x-.011)*s,top,hi,CAST)
    for j in range(n):
        z=lo+span*(j+.5)
        m.box((x-.014)*s,base+.014,z-span/2+.012,x*s,top-.01,z+span/2-.012,paint)
        m.face(side(s,z,base+.022,span-.026,.012,x+.002),HUB)
        service.bay(m,s,x+.001,z,y,span-.03,height-.031,j,
                    vents and j%4==1 and span>.77,True,j==n//2)


def _antique(m,s,a,b,p,q):
    # Traditional tram: exposed girder frame, triangular cross-braces,
    # reservoir on the west side and a resistance grid on the other.
    m.box(s*1.171,.787,a,s*1.364,.913,b,BLACK)
    m.box(1.365*s,.804,a,1.385*s,.839,b,HUB)
    m.box(.44*s,.784,a,.638*s,.87,b,IRON)
    for j in range(max(1,int((b-a)/.56))):
        _stud(m,s,1.366,.869,a+.172+j*.56,.016)
    lo=-q+1.159
    hi=-p-1.159
    if hi-lo<.64:return
    mid=(hi+lo)/2
    for t in (-1,1):
        m.rod((1.123*s,.782,mid+t*(hi-lo)*.499),(1.123*s,.49,mid+t*(hi-lo)*.167),.036,STEEL,n=6)
        m.box(s*.803,.447,mid+t*(hi-lo)*.166-.052,s*1.123,.82,mid+t*(hi-lo)*.166+.052,IRON)
    m.rod((1.122*s,.49,mid-(hi-lo)*.167),(1.122*s,.49,mid+(hi-lo)*.167),.036,STEEL,n=6)
    if s<0:
        m.rod((.8*s,.598,lo),(.8*s,.598,hi),.181,MACHINED,n=12)
        for t in (-1,1):
            z=mid+t*(hi-lo)*.296
            m.rod((.8*s,.598,z-.032),(.8*s,.598,z+.032),.197,IRON,n=12)
            m.box(.982*s,.554,z-.053,1.016*s,.643,z+.053,STEEL)
            _stud(m,s,1.018,.598,z)
    else:
        m.box(.298,.414,lo,.906,.833,hi,BLACK)
        for k in (-1,1):
            service.louvre(m,1,.911,mid+k*(hi-lo)*.238,.614,(hi-lo)*.448,.318,5)


def under(m,key,u,a,b,p,q):
    """Fit the body-mounted equipment to the cabin extent and bogie offsets."""
    kind=u['kind']
    lower=next(col for end,col in u['bands'] if end>.91)
    paint=u.get('skirt',lower)
    for s in (-1,1):
        if kind=='heritage':
            _antique(m,s,a,b,p,q)
            continue
        if kind in ('val','yellow'):
            # Raised service valances, separate compressor and traction cabinets.
            _lip(m,s,a,b,[(1.419,.911,lower),(1.409,.769,paint),(1.362,.729,STEEL),(1.198,.729,None)])
            m.box(s*1.12,.716,a,s*1.283,.858,b,CAST)
            inset=REACH[kind]+.142
            lo,hi=-q+inset,-p-inset
            if hi>lo:
                m.box(s*.162,.361,lo,s*1.063,.811,hi,IRON)
                _hatches(m,s,lo,hi,.733,.399,1.152,PLATE,1.32,True)
                m.box(s*1.076,.353,lo,s*1.149,.398,hi,BLACK)
                for z in [lo+.119,hi-.119]:
                    m.box(s*1.125,.472,z-.085,s*1.158,.529,z+.085,WITNESS)
        elif kind in ('tram','tram_twin'):
            # A full valance follows the bottom of the low-floor door sills.
            _lip(m,s,a,b,[(1.419,.911,lower),(1.409,.818,paint),
                          (1.385,.584,STEEL),(1.319,.502,BLACK),(1.245,.502,None)])
            _hatches(m,s,a,b,.821,.558,1.417,paint,1.64,True)
            m.box(s*1.246,.492,a,s*1.338,.527,b,IRON)
            m.box(s*1.189,.68,a,s*1.278,.862,b,STEEL)
        elif kind=='saddle':
            # High skirt shoulders keep the horizontal tire sets observable.
            _lip(m,s,a,b,[(1.419,.911,lower),(1.407,.691,paint),
                          (1.378,.231,STEEL),(1.326,.138,IRON),(1.212,.138,None)])
            m.box(s*1.167,.314,a,s*1.24,.877,b,IRON)
            _hatches(m,s,a,b,.689,.204,1.416,paint,1.71,True)
            lo=-q+1.414
            hi=-p-1.414
            if hi-lo>.55:
                m.box(s*.684,-.208,lo,s*1.222,.839,hi,BLACK)
                _hatches(m,s,lo,hi,.162,-.224,1.269,PLATE,1.42,True)
                m.box(s*1.165,-.251,lo,s*1.221,-.215,hi,HUB)
        elif kind in ('sky','skyMag'):
            # No exposed machinery below a suspended saloon: the floor has
            # a smooth, rounded return with service plates on the underside.
            _lip(m,s,a,b,[(1.419,.911,lower),(1.419,.817,paint),
                          (1.389,.708,paint),(1.307,.637,STEEL),
                          (1.173,.583,'64717c'),(1.044,.583,None)])
            m.box(s*.533 if key=='whsky' else 0,.602,a,s*1.134,.86,b,'697884')
            n=ceil((b-a)/1.835)
            dz=(b-a)/n
            for i in range(n):
                z=a+i*dz
                m.box(s*(.548 if key=='whsky' else .134),.583,z+.016,s*.985,.606,z+dz-.016,BRIGHT)
                m.box(s*.786,.577,z+.102,s*.915,.59,z+.155,IRON)
                for t in (.102,dz-.102):
                    m.disc((s*.961,.581,z+t),(0,-1,0),.016,IRON,n=6)
                m.box(s*.816,.575,z+.118,s*.885,.578,z+.142,EDGE)
            for z in (-p,-q):
                m.box(s*.04,3.559,z-.984,s*.58,3.628,z+.984,STEEL)
                m.box(s*.557,3.467,z-1.031,s*.785,3.57,z+1.031,IRON)
        elif kind in ('maglev','fast'):
            fast=kind=='fast'
            lo=-q+(2.385 if fast else 1.714)
            hi=-p-(2.385 if fast else 1.714)
            x=1.398 if fast else 1.357
            base=.329 if fast else .423
            _lip(m,s,a,b,[(1.419,.911,lower),(1.410,.756,paint),
                          (x,base,STEEL),(x-.03,base-.025,IRON),(x-.059,base-.025,None)])
            m.box(.283*s,.749,a,1.379*s,.863,b,BLACK)
            _hatches(m,s,a,b,.772,base,1.418,paint,2.113,not fast)
            # Continue the visual train of magnet packs between the two MTR
            # pivots. These are body-fixed and have extra clearance on bends.
            if hi-lo>.44:
                m.box(s*.673,.536,lo,s*1.277,.788,hi,IRON)
                m.box(s*(1.269 if fast else 1.182),.143 if fast else .201,lo,
                      s*(1.321 if fast else 1.248),.624,hi,BLACK)
                _hatches(m,s,lo,hi,base-.03,.109 if fast else .171,
                         1.342 if fast else 1.267,PLATE,1.031,False)
        else:
            raise ValueError('Unknown underframe: '+kind)
