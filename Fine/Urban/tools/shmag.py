"""Shanghai airport line. Station-section loft for the TR08-derived Transrapid SMT."""
from bisect import bisect_right
from math import sin,cos,pi
from coaches import side

WHITE='f1f3f1'
TEAL='0099a7'
TURQ='38bcc4'
BLUE='00748e'
OCHRE='f79033'
APRON='9caab2'
BAND='263743'
EDGE='19232e'
PANE='294255'
NOSE=7.65
MODELS={
 'smt':dict(city='上海',line='磁浮示范线',model='Transrapid SMT · TR08',number='SMT 01',
            kind='fast',accent='008e9e',head=27.2,mid=24.8,nose=NOSE,
            consist='HMMMT',doors=2,headDoors=2,doorwidth=1.12,
            bands=[(1.09,WHITE),(1.148,BLUE),(1.463,TEAL),(1.513,TURQ),
                   (1.549,WHITE),(1.642,OCHRE),(1.815,WHITE),(2.771,BAND),(3.09,WHITE)],
            door='bands',start='龙阳路',via=[],dest='浦东国际机场',
            seat='row',skirt=APRON,seatcolor='315d92',pole='97a8ae',noNumber=True,
            sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-535-T.html',
                     'https://www.ncsti.gov.cn/kcfw/jnr/202109/t20210922_41993.html',
                     'https://www.nepconasia.com/zh-cn/news-center/news/2025/9/23.html',
                     'https://www.maglev.net/transrapid-design-history'],
            note='采用德制五辆编组，弧面长车鼻和深色风挡下方配蓝绿、橙色腰线。龙阳路与浦东机场间直达。')
}

# Distance behind the extreme tip, maximum half-breadth, height of crown,
# shoulder drop, bottom line. Early stations have a wide-radius lower fillet.
SECTIONS=[
 (0,.0,1.093,0,1.093),
 (.022,.28,1.198,.107,.986),
 (.069,.501,1.291,.201,.899),
 (.155,.707,1.399,.303,.812),
 (.276,.883,1.493,.377,.742),
 (.441,1.017,1.577,.433,.681),
 (.645,1.124,1.65,.458,.623),
 (.894,1.209,1.732,.478,.58),
 (1.194,1.27,1.839,.49,.547),
 (1.534,1.313,1.978,.514,.528),
 (1.914,1.338,2.142,.53,.517),
 (2.375,1.361,2.352,.539,.505),
 (2.909,1.379,2.605,.549,.493),
 (3.401,1.394,2.84,.551,.486),
 (3.908,1.405,3.07,.548,.481),
 (4.359,1.41,3.252,.54,.477),
 (4.836,1.415,3.413,.534,.474),
 (5.32,1.418,3.527,.532,.47),
 (5.83,1.42,3.591,.528,.47),
 (6.35,1.42,3.613,.526,.47),
 (6.9,1.42,3.616,.526,.47),
 (NOSE,1.42,3.616,.526,.47)]
# Match the main car's roof rings to the millimetre at the aft end.
CROWN=[(0,0),(.51,.008),(.87,.034),(1.116,.076),(1.281,.162),
       (1.38,.294),(1.417,.441),(1.42,.526)]

def section(d,w,top,drop,base):
    # The sill broadens as the body clears the guideway. The livery fades into
    # the rolled sides of the white fairing, just short of the nose.
    crown=[(x*w/1.42,top-y*drop/.526) for x,y in CROWN]
    h=top-drop
    f=min(1,d/4.1)
    # The turquoise and orange bands taper to a common point on each cheek.
    first=base+(h-base)*.385*(1-f)+.62*f
    last=first+.552*max(0,min(1,(d-.894)/(4.1-.894)))
    lip=base+.44*f+(h-base)*.19*(1-f)
    bottom=base+(lip-base)*.837
    r=1-.118*max(0,1-d/2.5)**2
    # Only the lateral valances wrap down beside the beam. The smooth tray
    # between them must remain above the stator surface.
    skirt=base-.141*max(0,min(1,(d-2.375)/2.9))
    bevel=skirt-.025*max(0,min(1,(d-2.375)/2.9))
    def color(height):
        return first+(height-1.09)*(last-first)/.552
    fillet=max(0,1-d/1.83)**1.6
    flat=crown+[(w,h+(last-h)*.22),(w,h+(last-h)*.64),
                  (w,last+(h-last)*.12), (w,last),
                  (w,color(1.549)),(w,color(1.513)),(w,color(1.463)),(w,color(1.148)),
                  (w,first),(w,lip),(w*.996,bottom),
                  (w*.984,skirt+(lip-base)*.057),
                  (w*.963*r,bevel),(w*.936*r,base),
                  (.72*w*r,base),(.495*w*r,base),(.26*w*r,base),(0,base)]
    # Finish the advancing tip with a semi-elliptic chin to keep it from
    # acquiring the rectangular cross section of the constant-width car.
    arc=[.13,.24,.35,.46,.52,.55,.60,.653,.70,.765,.85,.94,1.036,1.145,1.239,1.35,1.462,pi/2]
    for i,angle in enumerate(arc,8):
        x,y=flat[i]
        flat[i]=(x*(1-fillet)+w*cos(angle)*fillet,
                 y*(1-fillet)+(h-(h-base)*sin(angle))*fillet)
    return flat

# Cubic sections are shape-preserving rather than circular fillets.  This
# matters at the lip of the bonnet and the tangent run-in to the roof.
def _spline(knots):
    x=[r[0] for r in knots]
    h=[b-a for a,b in zip(x,x[1:])]
    coeff=[]
    for f in list(zip(*knots))[1:]:
        D=[(b-a)/d for a,b,d in zip(f,f[1:],h)]
        M=[D[0]]
        for a,b,s,t in zip(D,D[1:],h,h[1:]):
            M.append(0 if a*b<=0 else (3*s+3*t)/((s+2*t)/a+(2*s+t)/b))
        M.append(D[-1])
        coeff.append((f,M))
    def evaluate(v):
        v=max(x[0],min(v,x[-1]))
        j=max(0,min(len(x)-2,bisect_right(x,v)-1))
        k=(v-x[j])/h[j]
        b=k*k*(3-2*k)
        return tuple(y[j]*(1-b)+y[j+1]*b+h[j]*k*(1-k)*((1-k)*m[j]-k*m[j+1]) for y,m in coeff)
    return evaluate

# A shared parameterization for the dark surround, windshields, quarter
# lights, lamps and wiper arms. Values across the profile are arc stations,
# not rectangular coordinates. Endpoints degenerate to closed rounded tips.
MASK=[(1.195,0),(1.21,.51),(1.25,1.04),(1.37,1.92),(1.58,2.59),
      (1.914,3.15),(2.375,3.73),(2.909,4.06),(3.401,4.29),
      (3.908,4.48),(4.359,4.52),(4.836,4.37),(5.035,4.14),
      (5.145,3.67),(5.219,2.94),(5.29,1.71),(5.315,0)]
SCREEN=[(1.873,.054),(1.89,.61),(1.929,1.35),(2.034,2.11),
        (2.211,2.61),(2.62,2.913),(3.401,3.31),(4.359,3.693),
        (4.687,3.775),(4.845,3.62),(4.99,3.03),(5.055,2.12),
        (5.084,.97),(5.095,.054)]
PILLAR=[(3.38,5.43,5.43),(3.76,5.231,7.45),(4.29,5.181,8.589),
        (4.841,5.239,8.988),(5.34,5.45,9.19),(5.94,5.78,9.32),
        (6.069,6.036,9.26),(6.142,6.456,9.086),(6.19,7.69,7.69)]
QUARTER=[(3.74,5.615,5.615),(4.28,5.481,8.2),(4.85,5.508,8.732),
         (5.372,5.681,8.981),(5.894,5.992,9.105),(5.966,6.406,9.154),
         (6.013,7.67,7.67)]
THREAD=_spline([(d**.5,w,t,h,k) for d,w,t,h,k in SECTIONS])
MASK_X,SCREEN_X,PILLAR_X,QUARTER_X=map(_spline,(MASK,SCREEN,PILLAR,QUARTER))
CROSS=_spline([(j,*p) for j,p in enumerate(CROWN)])

def desk(key):
    # Keep sightlines on the right of the centre post from the raised desk.
    return 2.86,.42

def front(m,key,b,tip):
    # At the coupler use the same stations as the last ring of the body.
    steps=sorted({d for d,*_ in SECTIONS+MASK+SCREEN+PILLAR+QUARTER} |
                 {.005,.041,.099,.201,.354,.537,.764,1.035,1.711,2.501,3.151,4.51,5.615})
    # Collapse close neighbours *only* if neither is a boundary of a cutout.
    stops=set([q[0][0] for q in (MASK,SCREEN,PILLAR,QUARTER)]+
              [q[-1][0] for q in (MASK,SCREEN,PILLAR,QUARTER)])
    stations=[]
    for d in steps:
        if stations and d-stations[-1]<.075 and 1.24<d<6.15:
            if d not in stops:continue
            if stations[-1] not in stops:stations.pop()
        stations.append(d)
    stations=sorted(set(stations+[1.83,4.1,5.275]))
    cache={}
    def section_at(d):
        if d not in cache:
            w,top,drop,base=THREAD(d**.5)
            cache[d]=(w,top,drop,section(d,w,top,drop,base))
        return cache[d]
    def point(s,d,t,off=0.0):
        w,top,drop,row=section_at(d)
        if t<=7:
            x,y=CROSS(t)
            x,y=x*w/1.42,top-y*drop/.526
        else:
            i=min(len(row)-2,int(t))
            f=t-i
            x,y=[p*(1-f)+q*f for p,q in zip(row[i],row[i+1])]
        angle=min(pi/2,max(0,(t-1.25)*.307))
        return (s*(x+sin(angle)*off),y+cos(angle)*off,tip-d+max(0,1-t/6)*off*.345)
    def zones(d):
        # One unbroken shell from centreline through shoulder down to waist.
        # Windshield glass *replaces* the shell. No white mesh behind it.
        upper=MASK_X(d)[0]
        post=min(.054,upper)
        edge=min(upper,SCREEN_X(d)[0])
        low,high=PILLAR_X(d)
        a,b=QUARTER_X(d)
        a=max(low,min(high,a))
        b=max(a,min(high,b))
        return [0,post,edge,upper,low,a,b,high,10]
    guide=[.52,1,1.5,2,2.5,3,3.46,4,4.5,5,5.5,6,6.5,7,8,9]
    def patch(s,d,e,U,V,c,glass,lined):
        # Zipper together ordered cross sections. Both sides of each boundary
        # have identical vertices, even where a glazing strip vanishes.
        def cuts(st,x,y):
            ts=[x]+[v for v in guide if x+1e-6<v<y-1e-6 and (st<NOSE or v==int(v))]+([y] if y-x>1e-6 else [])
            return [(t,point(s,st,t)) for t in ts]
        p=cuts(d,*U)
        q=cuts(e,*V)
        i=j=0
        stage='glass' if glass else 'body'
        while i+1<len(p) or j+1<len(q):
            if j+1==len(q) or (i+1<len(p) and p[i+1][0]<=q[j+1][0]):
                tri=[p[i][1],p[i+1][1],q[j][1]]
                i+=1
            else:
                tri=[p[i][1],q[j+1][1],q[j][1]]
                j+=1
            if s<0:tri.reverse()
            m.face(tri,c,stage)
            if lined:
                # Interior faces behind the exterior. Recess the inner ply
                # away from the paint to avoid coplanar layers at grazing view.
                inner=[(x*.994,y-.007,z-.012) for x,y,z in tri[::-1]]
                m.face(inner,'7d9aaf28' if glass else '3e4b59' if c!=WHITE else 'c2cbd1',
                       'glass' if glass else 'interior')
    for s in (-1,1):
        for d,e in zip(stations,stations[1:]):
            D,E=zones(d),zones(e)
            for j,c in enumerate(('1e2b37','223e5464' if d<4.51 else '1a2d46b6',
                                  '111b24',WHITE,EDGE,'22495c6c',EDGE,WHITE)):
                patch(s,d,e,D[j:j+2],E[j:j+2],c,j in (1,5),1.914<=d<6.19)
        # Underside and skirts. A constant breadth is reached progressively,
        # leaving full clearance for the guideway and the forward magnet pack.
        colors=[WHITE,OCHRE,WHITE,TURQ,TEAL,BLUE,WHITE,'d7dee0','8c989f',
                APRON,'909ca3']+['53616c']*4
        for d,e in zip(stations,stations[1:]):
            for i,c in enumerate(colors,10):
                if d<.894 and 11<=i<=15:c=WHITE
                if i>=18 and d<.894:c=APRON
                poly=[point(s,d,i),point(s,d,i+1),point(s,e,i+1),point(s,e,i)]
                m.face(poly if s>0 else poly[::-1],c)

    def panel(s,dv,c,off=.01,g='body'):
        m.face([point(s,d,v,off) for d,v in dv],c,g,(s,1,1))
    def line(s,knots,radius,c,off=.04):
        for (d,v),(e,w) in zip(knots,knots[1:]):
            m.rod(point(s,d,v,off),point(s,e,w,off),radius,c,n=6)
    for s in (-1,1):
        # Flexible metal trim follows the centre post and the sliding light.
        line(s,[(d,.051) for d in (1.873,2.37,2.91,3.401,3.91,4.3,4.61,4.85,5.095)],.008,'455767',.012)
        line(s,[(5.09,t) for t in (5.515,6,7,8,8.97)],.023,EDGE,.006)
        # Pantograph linkage, flexible blade, articulated centre bracket.
        for o in (0,.092):
            line(s,[(1.70,.35+o),(1.912,.575+o),(2.001,.884+o),
                    (2.126,1.211+o),(2.286,1.536+o)],.014,'121c25',.065)
        path=[(2.004,.32),(2.141,.893),(2.294,1.585),(2.398,1.98),
              (2.495,2.35),(2.679,2.77)]
        line(s,path,.017,'0c131b',.033)
        line(s,path[1:-1],.008,'53616a',.050)
        for d,t,r in ((1.70,.401,.053),(2.294,1.585,.031)):
            m.rod(point(s,d,t,.014),point(s,d,t,.078),r,'363f49',n=10)
            m.rod(point(s,d,t,.076),point(s,d,t,.088),r*.61,'8794a1',n=9)
        # Recessed elliptical light units. Separate bezel, reflector bowl,
        # dark gasket, emitter array and central projection lens.
        for d,v,dx,dv,rear in ((1.668,1.314,.196,.34,False),(1.803,1.946,.126,.213,True)):
            n=28 if not rear else 22
            def lens(r,offset):
                return [point(s,d+cos(i*2*pi/n)*dx*r,v+sin(i*2*pi/n)*dv*r,offset)
                        for i in range(n)]
            prev=lens(1.18,.009)
            for factor,z,col in [(1.099,.026,'657789'),(.938,.025,'0c131b'),
                                 (.851,.023,'a7acb0@metal'),(.667,.01,'687b88'),
                                 (.504,.027,'831a2a' if rear else 'd6e5ec')]:
                curr=lens(factor,z)
                for i in range(n):
                    m.face([prev[i-1],prev[i],curr[i],curr[i-1]],col,normal=(s*.13,1,.5))
                prev=curr
            for i in range(n):
                m.face([point(s,d,v,.032),prev[i-1],prev[i]],
                       'c31429' if rear else 'e9ebe5',normal=(s*.13,1,.5))
                if i%2==0:
                    # Radial fluting inside the polished projector ring.
                    a=i*2*pi/n
                    panel(s,[(d+cos(q)*r*dx,v+sin(q)*r*dv)
                             for q,r in ((a,.67),(a+.061,.67),(a+.061,.813),(a,.813))],
                          'cc687c' if rear else 'f2f7fa',.025)
            top=lens(.476,.041)
            for i in range(n):
                m.face([point(s,d,v,.062),top[i-1],top[i]],
                       'ff3043' if rear else 'fffbe6','taillight' if rear else 'headlight',
                       (s*.13,1,.5))
        # Equipment door and emergency latch.
        for off,hue in ((.011,'9ea8ad'),(.016,WHITE)):
            w=.43 if off<.015 else .407
            h=.918 if off<.015 else .893
            z=tip-6.827
            m.face(side(s,z,2.546,w*2,h,1.42+off),hue,normal=(s,0,0))
        z=tip-6.827
        m.face(side(s,z,2.38,.613,.342,1.441),EDGE,normal=(s,0,0))
        m.face(side(s,z,2.38,.526,.278,1.444),PANE,normal=(s,0,0))
        m.label(side(s,z,2.859,.696,.122,1.441),'SMT 01',BLUE,WHITE,font='din')
        m.label(side(s,tip-5.518,1.845,1.856,.153,1.427),'Shanghai Transrapid',BLUE,WHITE)
        # Retracting side handles carry a dark recess, brushed pull and hinge.
        for y in (2.247,2.823):
            m.box(s*1.438,y-.041,z-.409,s*1.448,y+.041,z-.386,'72808c')
        for w,y,c,D in ((.123,2.717,'647885',1.441),(.11,2.717,'2b3746',1.444),
                         (.103,2.717,'bfcad2',1.447)):
            m.face(side(s,z+.294,y,w,.017 if D>1.445 else .038,D),c)
        # Interior trim lining aft side of the driving module.
        m.box(s*1.348,1.005,b,s*1.373,3.086,b+1.48,'c6ced2','interior')
        m.box(s*1.324,1.012,b,s*1.348,1.187,b+1.48,'545c64','interior')
        m.box(s*1.337,2.16,z-.32,s*1.348,2.592,z+.32,'303b47','interior')
        m.box(s*1.331,2.19,z-.29,s*1.337,2.562,z+.29,'476372','interior')
        # A deep coaming spans the space between the instrument panel and
        # the base of the screen. It conceals the hollow end fairing below
        # the glazing and shades the windscreen from instrument reflections.
        shroud=[(1.87,.30,2.052),(2.057,1.013,2.041),
                (2.28,1.182,2.017),(2.56,1.282,1.991),(3.30,1.321,1.882),
                (4.21,1.365,1.794),(4.47,1.353,1.762)]
        for (d,x,y),(e,X,Y) in zip(shroud,shroud[1:]):
            m.face([(0,y,tip-d),(s*x,y,tip-d),(s*X,Y,tip-e),(0,Y,tip-e)],
                   '282828@leather','interior',(0,1,0))
            m.face([(s*x,y,tip-d),(s*X,Y,tip-e),(s*X,1.53,tip-e),(s*x,1.53,tip-d)],
                   '45515e','interior',(s,0,0))
            if d>=2.56:
                m.face([(s*x*.882,y+.007,tip-d),(s*x*.891,y+.007,tip-d),
                        (s*X*.891,Y+.007,tip-e),(s*X*.882,Y+.007,tip-e)],
                       'a7acb0@metal','interior',(0,1,0))
        m.box(1.347*s,1.032,b+1.47,1.375*s,1.914,b+3.753,'667685','interior')
        # Defroster vanes, spanning each half of the split windshield.
        for j in range(5):
            x=.123+j*.137
            m.face([(s*(x+u),1.89+v*.147,tip-3.30+v)
                    for u,v in ((0,0),(.108,0),(.108,.095),(0,.095))],
                   '171e26','interior',(0,1,0))
        # Narrow hatch seams follow the lower panels, including the folded chin.
        for d in (1.0,3.088,5.846):
            line(s,[(d,t) for t in range(17,22)],.008,'637682',.01)
        for j in range(6):
            z=tip-6.23-.194*j
            m.face(side(s,z,1.014,.139,.042,1.426),'87949b',normal=(s,0,0))

    # Cab lining, canopy header and flush ventilation slots.
    m.box(-1.329,3.109,b,1.329,3.16,b+1.787,'d4dada','interior')
    m.box(-1.139,3.098,b+1.726,1.139,3.166,b+2.184,'444e5d','interior')
    for x in (-.756,.756):
        m.box(x-.266,3.079,b+1.827,x+.266,3.108,b+2.072,'202b38','interior')
        for t in range(4):
            m.box(x-.248,3.070,b+1.855+t*.048,x+.248,3.081,b+1.870+t*.048,'596b79','interior')
    # Twin swept arcs over the SMT type, projected on the rolled nose.
    for side_sign in (-1,1):
        for j in range(17):
            a,b=j/17,(j+1)/17
            def band(t,r):
                x=t*.781
                d=1.075-.173*t*t+.052*side_sign*t
                return d-r*(.041+.022*(1-t)),x
            panel(side_sign,[band(a,0),band(b,0),band(b,1),band(a,1)],TEAL,.008)
            panel(side_sign,[band(a,1.33),band(b,1.33),band(b,2),band(a,2)],BLUE,.009)
    # Wrap the existing lettering tile around the rounded bonnet so the
    # label has no visibly floating corners, even in side view.
    uv=m.atlas.lettering('SMT',BLUE,WHITE,'din')
    def logo(u,v):
        t=(u-.5)*1.31
        return (point(-1 if t<0 else 1,.905-.343*v,abs(t),.008),
                (uv[0][0]+u*(uv[2][0]-uv[0][0]),uv[0][1]+v*(uv[2][1]-uv[0][1])))
    for i in range(4):
        for j in range(4):
            pts,coords=zip(*(logo((i+x)/4,(j+y)/4) for x,y in ((0,0),(0,1),(1,1),(1,0))))
            m.face(pts,None,uv=coords,normal=(0,1,1))


def decorate(m,key,s,lo,hi,cab):
    if hi-lo<4.2:return
    z=(lo+hi)/2
    m.label(side(s,z,1.295,1.69,.149,1.426),'上海磁浮   SMT','f8ffff',TEAL)
    for i in (-1,1):
        m.face(side(s,z+i*1.357,1.293,.765,.022,1.426),'b9e6ea',normal=(s,0,0))
