"""CRH380CL series production cab. The central hatch and spoiler are separate lofts."""
from math import ceil, cos, sin, tau, atan2
from crh380b import _curve, _skin, _ribbon, _liner
from mesh import add, mul, unit, sub, cross as vector_cross, dot
from detail.parts import turned

NOSE = 8.30
WHITE, BLUE, INK = 'eef1f2', '154597', '16212b'
BANDS = [(1.615, WHITE), (1.723, BLUE), (1.808, WHITE), (2.855, INK), (3.09, WHITE)]

# Longitudinal section, half-width, skirt, blue belt, side glazing bottom,
# shoulder height, roof. The belt dies out before the coupler fairing.
_PROFILE = [
    (0,    1.42, .388, 1.615,1.723,1.808,3.090,3.616),
    (.58,  1.42, .437, 1.615,1.723,1.808,3.090,3.616),
    (.96,  1.42, .710, 1.615,1.723,1.808,3.085,3.616),
    (1.62, 1.42, .710, 1.615,1.723,1.808,3.064,3.611),
    (2.18, 1.42, .710, 1.614,1.722,1.807,3.032,3.592),
    (2.72, 1.42, .710, 1.609,1.717,1.802,2.970,3.538),
    (3.15, 1.417,.710, 1.595,1.703,1.788,2.891,3.450),
    (3.55, 1.412,.710, 1.571,1.679,1.764,2.774,3.329),
    (3.93, 1.404,.710, 1.540,1.646,1.731,2.633,3.177),
    (4.30, 1.392,.710, 1.502,1.604,1.689,2.480,3.009),
    (4.65, 1.377,.710, 1.456,1.550,1.638,2.320,2.836),
    (5.00, 1.353,.710, 1.403,1.485,1.572,2.159,2.656),
    (5.32, 1.329,.676, 1.352,1.421,1.511,2.011,2.501),
    (5.64, 1.301,.598, 1.300,1.354,1.445,1.875,2.357),
    (5.96, 1.264,.530, 1.245,1.280,1.389,1.757,2.229),
    (6.25, 1.223,.509, 1.194,1.207,1.337,1.672,2.123),
    (6.47, 1.185,.507, 1.155,1.159,1.302,1.616,2.048),
    (6.71, 1.139,.513, 1.117,1.149,1.269,1.560,1.978),
    (6.98, 1.081,.526, 1.080,1.132,1.238,1.505,1.903),
    (7.23, 1.020,.547, 1.050,1.118,1.220,1.458,1.824),
    (7.47, .955, .575, 1.020,1.106,1.204,1.417,1.733),
    (7.68, .872, .610, 1.002,1.100,1.192,1.373,1.647),
    (7.84, .794, .653,  .987,1.091,1.177,1.331,1.568),
]
_ROOF = [(1.42,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),
         (1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
_DOME = [(.944,0),(.908,.25),(.857,.475),(.78,.67),(.68,.825),
         (.53,.927),(.305,.987),(0,1)]
_SHADES = ['535e67','6d7982','99a4ac','c1cbd0',WHITE,BLUE,WHITE,WHITE,
           WHITE,'edf0f1','e9edef','e6ebed','e8edef','ebeff0','edf1f2']

def _mix(a,b,t):
    return add(mul(a,1-t),mul(b,t))

def _sections(s,root):
    for z,w,base,lo,hi,sill,brow,roof in _PROFILE:
        r=min(1,z/5)
        k=min(1,max(0,(z-5.3)/2.54))
        skirt=.91-.008*k
        p=[(0,base), ((.80-.29*k)*w,base),
           ((.961-.186*k)*w,base+(skirt-base)*.184),
           ((.987-.087*k)*w,base+(skirt-base)*.518),
           ((1-.045*k)*w,skirt),((1-.004*k)*w,lo),
           (w,hi),((1-.009*r)*w,sill)]
        for (x,y),(u,v) in zip(_ROOF,_DOME):
            p.append(_mix((x*w/1.42,brow+(roof-brow)*(y-3.09)/.526),
                          (u*w,brow+(roof-brow)*v),r))
        yield [(s*x,y,root+z) for x,y in p]

def _hatch(m,s,last,end):
    # A rounded rectangular split hatch with a rolled edge, inset seal and
    # creased centre, closed by concentric rings instead of a pointed cone.
    profile = [(0,-.385),(.40,-.382),(.54,-.369),(.633,-.327),(.702,-.236),
               (.746,-.13),(.757,0),(.749,.105),(.718,.205),(.686,.266),
               (.643,.320),(.606,.357),(.569,.380),(.490,.387),(.267,.389),(0,.39)]
    prev=last
    for scale,depth,c in [(1.0,.356,'e6eaec'),(.994,.343,'394552'),(.978,.334,'475564'),
                          (.954,.287,'d4dadd'),(.853,.176,'edf0f2'),(.699,.099,WHITE),
                          (.51,.05,WHITE),(.27,.013,WHITE),(0,0,WHITE)]:
        # The outside shut line is squarish, but the centre of the panel
        # is continuously crowned. Fade to elliptical inner sections.
        q=[]
        for x,dy in profile:
            t=atan2(dy/.39,x/.757)
            a=min(1.,max(0.,(1-scale)*1.66))
            a=a*a*(3.-2.*a)
            X=x+(.757*cos(t)-x)*a
            Y=dy+(.39*sin(t)-dy)*a
            q.append((s*X*scale,1.095+Y*scale,end-depth-.003))
        for j in range(len(q)-1):
            m.face([prev[j],prev[j+1],q[j+1],q[j]],c,normal=(s*.22,(q[j][1]-1.095),1))
        for j in (0,-1):
            a,b=prev[j],q[j]
            if scale<=.978:
                v=(s*.006,0,.003)
                m.face([a,b,add(b,v),add(a,v)],'77848d',normal=(0,0,1))
        prev=q

def _spoiler(m,s,root):
    # The lower lip remains broad beneath the narrowed nose.
    a=None
    for z,w,y,h,d in [(4.76,1.31,.704,.772,.36),(5.18,1.322,.477,.752,.42),
                       (5.57,1.337,.322,.702,.49),(5.92,1.327,.294,.637,.56),
                       (6.54,1.24,.293,.543,.69),(7.03,1.116,.295,.482,.85),
                       (7.49,.926,.321,.431,.97),(7.75,.703,.343,.409,1),
                       (7.87,.471,.367,.401,1),(7.933,.027,.382,.394,1)]:
        # Swept, upward-hooked tip on each side.
        ring=[(0,y),(.65*w,y+.018),(.88*w,y+.053*(1-.6*d)),
              (.981*w,y+(h-y)*.49),(w,h),(.927*w,h+.012),
              (.85*w,h-.035),(.60*w, .65),(0,.692)]
        b=[(s*x,v,root+z) for x,v in ring]
        if a:
            for j,c in enumerate(['5d6b77','7e8d99','bcc6cd','dde3e8',WHITE,'c1ccd5','77848d','56646e']):
                pts=[a[j],a[j+1],b[j+1],b[j]]
                m.face(pts if s>0 else pts[::-1],c)
        a=b
    m.face(a,'b7c1cb',normal=(0,0,1))

def desk(key):
    return 3.74,0.

# Coordinates are station and radial contour index. The outer trim and glass
# share edge vertices on both sides of the cab so all openings are real.
_PANEL=_curve([
 (0,7.41,7.41,7.41,7.41),(.55,7.41,7.41,7.41,7.41),
 (.6,7.39,7.41,7.41,7.42),(.646,7.23,7.34,7.47,7.56),
 (.725,7.11,7.17,7.64,7.69),(.84,7.066,7.1,7.71,7.746),
 (.99,7.087,7.119,7.704,7.735),(1.13,7.156,7.22,7.6,7.68),
 (1.222,7.277,7.41,7.41,7.525),(1.274,7.41,7.41,7.41,7.41),
 (2.33,7.41,7.41,7.41,7.41),(2.38,7.031,7.41,7.41,7.774),
 (2.485,7.,7.145,7.664,7.808),(2.58,7.,7.056,7.765,7.817),
 (3,7.,7.054,7.765,7.817),(5,7.,7.052,7.823,7.881),
 (7,7.,7.058,7.837,7.915),(9,7.,7.06,7.739,7.801),
 (10.31,7.,7.085,7.626,7.72),(10.48,7.01,7.39,7.39,7.705),
 (10.62,7.22,7.39,7.39,7.50),(10.72,7.39,7.39,7.39,7.39),
 (10.83,7.054,7.39,7.39,7.619),(11.07,7.,7.113,7.603,7.69),
 (11.9,7.,7.075,7.48,7.533),(12.18,7.136,7.36,7.36,7.502),
 (12.29,7.36,7.36,7.36,7.36)])
_SHIELD=_curve([
 (5.99,15,15),(6.13,14,15),(6.54,13.24,14.86),(7,12.76,13.83),
 (7.46,12.43,13.02),(8,12.17,12.65),(9,11.87,12.224),
 (10,11.75,12.087),(11,11.81,12.18),(12,11.97,12.622),
 (12.57,12.12,13.215),(12.93,12.17,14.07),(13.03,12.186,15.),
 (14,12.52,15),(15,13.28,15),(15.44,14.14,15),(15.55,15,15)])

def _loft(m,s,root):
    original=list(_sections(s,root))
    curves=[_curve([(i,*p) for i,p in enumerate(col)]) for col in zip(*original)]
    def ring(i):
        return [f(i) for f in curves]
    # Additional radial and longitudinal stations at the rolled shoulder and
    # pilot windows. Dense sampling at window ends keeps reveals rounded.
    steps=sorted(set(list(range(23))+[.55,.60,.622,.646,.725,.84,.932,1.13,1.19,1.222,1.274,
         2.33,2.38,2.413,2.485,2.58,3.51,4.50,5.48,6.13,6.54,7.46,8.53,9.5,10.31,10.421,
         10.48,10.62,10.72,10.83,11.07,11.90,12.18,12.29,12.57,12.93,13.03,
         13.52,14.51,15.44,15.55,16.51,17.51,18.51,19.51,20.51,21.51]))
    pa=last=None
    for i in steps:
        r=ring(i)
        cross=_curve([(j,*p) for j,p in enumerate(r)])
        indexes,bands=_ribbon(7,_PANEL(i),_SHIELD(i),15)
        pb=[cross(j) for j in indexes]
        if pa is not None:
            for j,c in enumerate(_SHADES[:7]):
                if i>16 and j==5:c=WHITE
                if i>12 and j<4:c=['697985','9fabb5','bfc8ce','d5dde1'][j]
                pts=[last[j],last[j+1],r[j+1],r[j]]
                m.face(pts if s>0 else [pts[k] for k in (0,3,2,1)],c)
            _skin(m,pa,pb,bands,WHITE,'152333',INK,i<9,i<=14)
        pa,last=pb,r
    # Original tip outline shared by the rolled hatch, without a step.
    return original,ring

def front(m,root,end):
    assert abs(end-root-NOSE)<.001
    _liner(m,root,desk("crh380cl")[0],5.70)
    for s in (-1,1):
        rows,ring=_loft(m,s,root)
        _hatch(m,s,rows[-1],end)
        _spoiler(m,s,root)

        from functools import lru_cache
        @lru_cache(None)
        def cross(i):
            return _curve([(k,*p) for k,p in enumerate(ring(i))])

        # Surface coordinates are fractional station and profile indices.
        def on(i,j,d=.01):
            p=cross(i)(j)
            n=(s*min(1,(15-j)/4.6),max(-.8,min(1,(j-7)/5)),max(0,min(1,(i-5)/9)))
            return add(p,mul(unit(n),d))

        def patch(path,c,d=.010,group='body',detail=1):
            for a,b in zip(path,path[1:]):
                n=max(1,ceil((b[0]-a[0])*detail))
                h=max(1,ceil(max(a[2]-a[1],b[2]-b[1])*detail))
                for i in range(n):
                    u,v=_mix(a,b,i/n),_mix(a,b,(i+1)/n)
                    for j in range(h):
                        pts=[on(r[0],r[1]+(r[2]-r[1])*t/h,d) for r,t in
                             [(u,j),(u,j+1),(v,j+1),(v,j)]]
                        m.face(pts,c,group,(s,.48,.45))

        # Fixed crew door behind the driving position. The oval observation
        # pane and a recessed latch are independent of the MTR passenger doors.
        def door(a,b,y,h,c,x):
            m.face([(s*x,v,root+z) for z,v in [(a,y),(a,h),(b,h),(b,y)]],c,normal=(s,0,0))
        # Crew door seals surround the glazed oval. Short vertical
        # mouldings keep the blue stripe continuous above the equipment bay.
        for d in (.096,.902):
            door(d,d+.016,1.06,3.074,'3f505d',1.423)
            door(d+.016,d+.021,1.06,3.074,'b6c4cb',1.424)
        for h in (1.06,3.052):door(.096,.918,h,h+.016,'42525c',1.424)
        door(.666,.848,1.692,1.798,'738899',1.425)
        door(.681,.835,1.706,1.785,'213646',1.427)
        m.rod((s*1.427,1.751,root+.690),(s*1.427,1.751,root+.824),.009,'a7acb0@metal',n=6)
        patch([(3.48,7.054,7.77),(3.61,7.054,7.77)],'111e29',.019,detail=3)
        patch([(3.53,7.054,7.77),(3.56,7.054,7.77)],'8996a1',.022,detail=3)
        m.label([(s*1.424,y,root+1.965-s*x) for x,y in
                 [(-.72,1.383),(-.72,1.207),(.72,1.207),(.72,1.383)]],
                'CRH380CL-5617','26323c',WHITE,font='din')

        # Ribbed silver trim below the windshield is specific to the CL.
        patch([(12.49,12.20,12.26),(13,12.39,12.82),(13.32,12.51,13.71),
               (13.39,12.55,15),(14,12.82,15),(14.66,13.35,15),
               (15.04,13.99,15),(15.33,14.91,15)],'c0cbd3',.029)
        for k in range(16):
            t=k/16
            i=13.42-.39*t**4
            j=14.97-2.069*t
            a=15.23-1.21*t**2
            patch([(i,j-.043,j),(a,j-.029,j+.025)],'718594',.042,detail=.8)

        # Swept twin-pod lamp with a separate marker below the main beam.
        lamp=[(11.25,9.54,9.61),(11.63,9.17,9.71),(13,8.91,10.24),
              (14,8.81,10.65),(14.68,9.04,10.93),(15.14,9.83,11.09),
              (15.96,9.88,11.31),(16.83,10.35,11.52),(17.08,11.2,11.55)]
        patch(lamp,'2a3741',.019,detail=1.68)
        patch([(11.83,9.48,9.55),(13,9.17,9.95),(14,9.02,10.39),(14.59,9.34,10.67),
               (15.08,10.11,10.91),(15.97,10.11,11.05),(16.67,10.61,11.26)],
              '9fb3be',.029,detail=1.4)
        for i,j,r in [(14.03,9.95,.110),(16.08,10.72,.073)]:
            # Orient the cylinder to the compound curvature of each side,
            # allowing the black skirt to seat into the surrounding pocket.
            u=sub(on(i+.04,j,0),on(i-.04,j,0))
            v=sub(on(i,j+.04,0),on(i,j-.04,0))
            direction=unit(vector_cross(u,v))
            if dot(direction,(s,1,1))<0:direction=mul(direction,-1)
            # The optic still points down the railway, not radially out.
            direction=unit(add(mul(direction,.176),(s*.422,.353,.749)))
            p=on(i,j,.056)
            turned(m,p,direction,[(-.077,r*.904,'273642'),(-.023,r*1.094,'202e3b'),
                   (-.013,r*1.081,'344559'),(-.006,r*1.058,'577285'),
                   (0,r,'a7b3b8')],group='body',segments=22)
            for radius,depth,c,g in [(.982,.002,'a7acb0@metal','body'),(.88,.005,'e1eef1','body'),
                                    (.736,.011,'738c9c','body'),(.643,.016,'fff3cb' if r>.1 else 'e2fbff','headlight')]:
                m.disc(add(p,mul(direction,depth)),direction,r*radius,c,g,16)
            if r<.1:
                m.disc(add(p,mul(direction,.019)),direction,r*.698,'ff3035','taillight',12)

        # Narrow lower service-panel shadow, with two small lifting covers.
        patch([(0,3.934,4.004),(12,3.93,4.016),(16,3.936,4.02),
               (19.83,3.94,4.04)],'859099',.006,detail=.55)
        for i in (15.32,16.69):
            patch([(i,3.05,3.74),(i+.64,3.05,3.74)],'89949c')
            patch([(i+.082,3.15,3.65),(i+.57,3.15,3.65)],'ccd5db',.017)
            patch([(i+.234,3.42,3.57),(i+.45,3.42,3.57)],'44515a',.025)
        # The single wiper parks on the right.
        if s>0:
            a=on(13.12,15,.067)
            b=on(12.38,13.58,.069)
            c=on(11.99,13.26,.079)
            m.rod(a,b,.021,'121a21',n=6)
            m.rod(b,c,.016,'121a21',n=6)
            m.rod(on(12.75,13.39,.085),on(10.84,12.80,.08),.016,'151d23',n=6)
            m.rod(on(13.12,15,.038),a,.056,'17232c',n=12)
            m.rod(on(13.176,14.92,.078),on(12.481,13.59,.08),.009,'41535e',n=6)
            m.rod(on(12.481,13.59,.08),on(12.034,13.29,.09),.009,'41535e',n=6)
            m.rod(on(12.75,13.39,.069),on(10.84,12.80,.066),.009,'10181c',n=6)
            for i,j in ((13.12,15),(11.99,13.26)):
                m.rod(on(i,j,.074),on(i,j,.103),.027,'3d4b55',n=9)
                m.disc(on(i,j,.104),(0,1,.61),.014,'a7acb0@metal',n=8)
            for x,ch in [(-.386,'和'),(0,'谐'),(.386,'号')]:
                # Project each separate glyph onto the sloping bonnet.
                def letter(u,v):
                    i=18.84+1.79*v
                    j=15-abs(u)/(.336-.025*v)
                    p=on(i,j,.007)
                    return (p[0] if u>=0 else -p[0],p[1],p[2])
                m.label([letter(x+q*.128,v) for q,v in [(-1,0),(-1,1),(1,1),(1,0)]],
                        ch,'17222d',WHITE,font='serif')
