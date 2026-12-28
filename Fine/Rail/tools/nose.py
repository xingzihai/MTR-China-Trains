"""Loft the CR400AF cab over longitudinal profile sections, including its livery."""
from bisect import bisect_right
from functools import lru_cache
from math import sqrt, cos, sin, pi
from mesh import add,sub,unit,mul,cross
from coaches import SIL,RED,BAND

# Distance from shoulder, half width, belly, red stripe bottom and top,
# cab window sill, window crease and roof crown. The nose is symmetric in X.
STATIONS=[
 (0,    1.42,.388,1.565,1.803,1.803,2.883,3.616),
 (.51,  1.42,.54,1.565,1.803,1.803,2.883,3.616),
 (.82,  1.42,.62,1.569,1.808,1.947,2.926,3.610),
 (1.18, 1.42,.62,1.575,1.82, 2.046,2.944,3.592),
 (1.88, 1.42,.62,1.607,1.868,2.085,2.91, 3.533),
 (2.32, 1.418,.62,1.633,1.925,2.116,2.849,3.453),
 (2.92, 1.414,.62,1.656,1.987,2.127,2.709,3.254),
 (3.48, 1.408,.62,1.657,1.965,2.097,2.444,2.938),
 (4.04, 1.391,.591,1.626,1.883,2.029,2.215,2.592),
 (4.53, 1.366,.362,1.583,1.8, 1.946,2.067,2.338),
 (4.88, 1.342,.35,1.536,1.738,1.861,1.977,2.194),
 (5.32, 1.309,.339,1.478,1.661,1.757,1.88, 2.073),
 (5.85, 1.258,.326,1.389,1.568,1.659,1.762,1.96),
 (6.43, 1.17,.32,1.275,1.443,1.55,1.663,1.859),
 (6.96, 1.046,.343,1.147,1.317,1.453,1.564,1.76),
 (7.35, .922,.401,1.044,1.214,1.378,1.488,1.683),
 (7.64, .803,.48, .983,1.116,1.319,1.418,1.601),
 (7.915,.649,.60, .982,1.065,1.242,1.362,1.514),
 (8.16, .441,.766,1.025,1.027,1.176,1.266,1.397),
 (8.289,.226,.917,1.005,1.042,1.122,1.188,1.278),
 (8.337,0.,1.115,1.115,1.115,1.115,1.115,1.115)]

NOSE=8.3425
BANDS=[(1.565,SIL),(1.803,RED),(2.883,BAND),(3.09,SIL)]

def desk(key):
    # Midline console under the single-piece windscreen of the AF family.
    return 2.61,0.

def _spline(rows):
    """Shape-preserving Hermite splines through a sequence of design stations."""
    xs,*values=zip(*rows)
    ds=[b-a for a,b in zip(xs,xs[1:])]
    curves=[]
    for y in values:
        grad=[(b-a)/d for a,b,d in zip(y,y[1:],ds)]
        slopes=[grad[0]]
        for a,b,h,k in zip(grad,grad[1:],ds,ds[1:]):
            slopes.append(0 if a*b<=0 else (3*h+3*k)/((2*k+h)/a+(k+2*h)/b))
        curves.append((y,slopes+[grad[-1]]))
    def sample(x):
        x=min(xs[-1],max(xs[0],x))
        n=max(0,min(len(ds)-1,bisect_right(xs,x)-1))
        h=ds[n]; t=(x-xs[n])/h
        b=t*t*(3-2*t)
        return tuple(y[n]*(1-b)+y[n+1]*b+h*t*(1-t)*(g[n]*(1-t)-g[n+1]*t) for y,g in curves)
    return sample

def _ease(x):
    t=min(1.,max(0.,x))
    return t*t*(3-2*t)

# Use the square root of distance to turn the section smoothly round the tip.
TIP=STATIONS[-1][0]
_PROFILE=_spline([(sqrt(TIP-z),*row) for z,*row in STATIONS[::-1]])
# Section coordinates on the same surface as the silver paint. The contour
# fields terminate in points, so even the furthest corners have no gaps.
_BLACK=[(1.86,15),(1.89,12.9),(1.99,11.04),(2.2,9.72),(2.56,8.94),
        (2.90,8.56),(3.45,8.27),(3.94,8.47),(4.36,9.16),(4.74,10.47),
        (4.93,11.69),(5.017,13.17),(5.051,15)]
_GLASS=[(2.18,15),(2.2,13.62),(2.26,12.22),(2.4,10.97),(2.74,9.91),
        (3.15,9.47),(3.51,9.37),(3.83,9.59),(4.08,10.03),
        (4.44,10.96),(4.65,11.81),(4.778,13.01),(4.812,13.92),(4.826,15)]
_SIDE=[(.84,7.67,7.67),(.867,7.30,8.03),(.976,7.141,8.208),
       (1.265,7.128,8.41),(1.74,7.129,8.455),(2.11,7.145,8.27),
       (2.46,7.204,7.91),(2.71,7.296,7.614),(2.771,7.461,7.461)]
_BELT=[(0,7.,8.),(.64,7.,8.),(.951,7.,8.391),(1.294,7.,8.704),
       (1.943,7.,8.795),(2.445,7.,8.565),(2.916,7.,8.591),
       (3.404,7.,8.62),(3.915,7.024,8.73),(4.545,7.47,8.892),
       (4.766,7.819,8.763),(4.958,8.369,8.369)]
mask,screen,side,belt=map(_spline,(_BLACK,_GLASS,_SIDE,_BELT))

def _zone(d):
    a,h=belt(d)
    l,r=side(d)
    l=max(a,min(h,l));r=max(l,min(h,r))
    b=mask(d)[0]
    b=min(b,h) if 2.56<=d<=4.08 else b
    h=max(r,min(h,b))
    return [0,1,2,3,4,5,6,a,l,r,h,max(h,b),max(b,screen(d)[0]),15]

# Quarter-elliptic shoulder of the passenger shell, blended into the narrower
# windshield arch. First ring matches the neighbouring roof and wall.
_SQUARE=[(1,0),(1.417/1.42,.292/.733),(1.38/1.42,.439/.733),
         (1.281/1.42,.571/.733),(1.116/1.42,.657/.733),(.87/1.42,.699/.733),
         (.51/1.42,.725/.733),(0,1)]
_DOME=[(.968,0),(.926,.257),(.863,.488),(.79,.666),(.68,.813),
       (.504,.921),(.286,.981),(0,1)]

@lru_cache(maxsize=256)
def _loft(d):
    w,base,lo,hi,sill,brow,roof=_PROFILE(sqrt(max(0,TIP-d)))
    k=_ease(d/4.8)
    j=_ease((d-6.67)/1.67)
    u=max(0,1-abs(d-2.4)/2.5)
    rim=base+(lo-base)*(.305-.16*u)
    skirt=base+(lo-base)*(.452-.208*u)
    cap=[(x*(1-k)+a*k,y*(1-k)+b*k) for (x,y),(a,b) in zip(_SQUARE,_DOME)]
    lower=[(0,base),(.754*w,base),(.903*w,base+.048*(1-j)),
           (.984*w,rim),(.998*w,skirt),(w,lo),(w,hi),(w*(1-.006*k),sill)]
    row=lower+[(w*x,brow+(roof-brow)*y) for x,y in cap]
    if j>0:
        # Roll the chine into the elliptical leading fairing. End the red
        # sweep as a single point instead of wrapping it across the hatch.
        center=(base+roof)/2
        angle=[-90,-60,-45,-32,-24,-14,-8,7,18,29,42,51,59,68,79,90]
        for i,(x,y) in enumerate(row):
            th=angle[i]*pi/180
            row[i]=(x*(1-j)+j*w*cos(th),y*(1-j)+j*(center+sin(th)*(roof-base)*.5))
        y=row[5][1]
        f=1-_ease((d-7.5)/.55)
        row[6]=(row[5][0]+f*(row[6][0]-row[5][0]),y+f*(row[6][1]-y))
    return _spline([(i,*p) for i,p in enumerate(row)])

def front(m,root,end):
    assert abs(end-root-TIP) < .02
    dlist={z for z,*_ in STATIONS+_BLACK+_GLASS+_SIDE+_BELT}
    anchors={0,1.86,2.18,4.826,5.051,.84,2.771,4.958,TIP,2.56,4.08}
    samples=[]
    for d in sorted(dlist):
        if samples and d-samples[-1]<.101 and d<7:
            if d not in anchors: continue
            if samples[-1] not in anchors:samples.pop()
        samples.append(d)
    samples=sorted(set(samples+[.245,5.577,6.128,6.701,7.175,7.486,7.781,8.05,8.237,8.309,8.329]))
    def pt(d,t,lift=0):
        x,y=_loft(d)(t)
        if not lift:return (s*x,y,root+d)
        # Estimate the normal of the parametric shell at the attachment.
        xa,ya=_loft(d)(t-.002)
        xb,yb=_loft(d)(t+.002)
        z0=max(0,d-.002)
        z1=min(TIP,d+.002)
        x0,y0=_loft(z0)(t)
        x1,y1=_loft(z1)(t)
        n=unit(cross((xb-xa,yb-ya,0),(x1-x0,y1-y0,z1-z0)))
        return (s*(x+n[0]*lift),y+n[1]*lift,root+d+n[2]*lift)
    def lined(tri,c,layer,d):
        exterior='glass' if layer in (8,12) else 'body'
        if s<0:tri.reverse()
        m.face(tri,c,exterior)
        if d<4.96 and layer>=4:
            # The same seams and layer transitions as the exterior. Model
            # inner and outer faces separately for engines that cull backs.
            inner=[(x*.989,y-.011,max(root,z-.011)) for x,y,z in tri[::-1]]
            tint='799bad22' if exterior=='glass' else ('313f4a' if layer>=7 and c!=SIL else 'b7c2c8')
            m.face(inner,tint,'glass' if exterior=='glass' else 'interior')
    def strip(d,e,t0,t1,u0,u1,c,l):
        def seq(st,a,b):
            middle=[t for t in guides if a+.00001<t<b-.00001 and (st>.05 or t==int(t))]
            return [a]+middle+([b] if b-a>.00001 else [])
        a=seq(d,t0,t1)
        b=seq(e,u0,u1)
        x=[pt(d,t) for t in a]; y=[pt(e,t) for t in b]
        i=j=0
        while i+1<len(x) or j+1<len(y):
            if j+1==len(y) or i+1<len(x) and a[i+1]<=b[j+1]:
                tri=[x[i],x[i+1],y[j]];i+=1
            else:
                tri=[x[i],y[j+1],y[j]];j+=1
            lined(tri,c,l,d)
    guides=[1.5,2.5,6.5,7,7.5,8,8.5,9,9.5,10,10.5,11,11.5,12,12.5,13,13.5,14,14.5]
    for s in (-1,1):
        for d,e in zip(samples,samples[1:]):
            zone=_zone(d);nextzone=_zone(e)
            base='6f7e89' if d<6.7 else '939da5'
            colors=['4b5661',base,'96a2ac','b3bdc5',SIL,RED,SIL,BAND,'20405b68',BAND,
                    SIL,'101a24','23415b66' if d>2.4 else '20354e97']
            # A uniform silver moulding rounds over the coupler. Blend out
            # the darker underskirt before its edges converge at the tip.
            if d>6.43:
                fade=_ease((d-6.43)/1.445)
                for k in range(4):
                    colors[k]=bytes(round(a+(b-a)*fade) for a,b in zip(bytes.fromhex(colors[k]),bytes.fromhex(SIL))).hex()
            for k,c in enumerate(colors):
                strip(d,e,*zone[k:k+2],*nextzone[k:k+2],c,k)
        _trim(m,pt,s,root)
    _insides(m,root)
    _logo(m,root)

def _trim(m,pt,s,z):
    """Lens bezels, LED banks, glass seals, hatch hinges and articulated arms."""
    def patch(rows,paint,lift,g='body',slices=2,across=2):
        spline=_spline(rows)
        def row(d):
            a,b=spline(d)
            return [pt(d,a+(b-a)*j/across,lift) for j in range(across+1)]
        p=row(rows[0][0])
        for (d,*_),(e,*_) in zip(rows,rows[1:]):
            for i in range(1,slices+1):
                q=row(d+(e-d)*i/slices)
                for j in range(across):
                    m.face([p[j],p[j+1],q[j+1],q[j]],paint,g,(s,.5,.5))
                p=q
    def chase(path,c,width,lift):
        for (d,t),(e,r) in zip(path,path[1:]):
            m.rod(pt(d,t,lift),pt(e,r,lift),width,c,n=5)
    # Fine mouldings run around the two different apertures.
    trim=[(d,max(7.027,t-.049),t+.013) for d,t,h in _SIDE]
    patch(trim,'0d1319',.008,across=1)
    patch([(d,h-.014,h+.106) for d,t,h in _SIDE],'17222e',.008,across=1)
    patch([(d,t-.113,t) for d,t in _GLASS],'121c25',.011,across=1)
    patch([(d,t-.124,t-.095) for d,t in _GLASS],'425361',.013,across=1)
    # The thin silver reveal of the side window and the lower recess.
    patch([(1.084,7.081,7.099),(1.42,7.065,7.089),(2.067,7.076,7.095),(2.448,7.157,7.173)],
          '718592',.011,across=1)
    # Lower service hatch below the quarter light.
    patch([(.255,4.491,4.509),(1.336,4.482,4.5),(2.116,4.454,4.479)],
          '66737e',.004,across=1)
    for d in (.252,2.11):
        patch([(d,4.49,4.491),(d+.005,4.48,5.0),(d+.01,5.,5.001)],
              '748491',.004,slices=1,across=1)
    # Main glass is a single continuous span. Twin pantograph wipers rest
    # near the sill, below the driver's standing sightline.
    hinge=(4.808,12.431)
    root=pt(*hinge,.055)
    m.rod(pt(*hinge,.002),root,.048,'0f151b',n=10)
    m.rod(root,pt(*hinge,.069),.032,'52606b',n=8)
    m.rod(root,pt(4.529,12.745,.069),.015,'0c1219',n=6)
    m.rod(pt(4.812,12.68,.055),pt(4.525,12.915,.067),.008,'27323c',n=5)
    m.rod(pt(4.529,12.67,.068),pt(4.529,12.928,.067),.018,'111b20',n=6)
    wiper=[(4.38,11.223),(4.444,11.718),(4.492,12.238),(4.523,12.79),
           (4.55,13.382),(4.559,14.007),(4.567,14.692)]
    chase(wiper,'0a0e13',.013,.035)
    chase(wiper[1:-1],'19232d',.008,.054)
    m.rod(pt(4.529,12.791,.064),pt(4.565,14.004,.039),.009,'354352',n=5)
    m.rod(pt(4.529,12.791,.064),pt(4.444,11.71,.039),.009,'354352',n=5)
    # Lossless turned lamp surrounds. The inner blades are aimed forward
    # and follow the side profile at different offsets from the painted shell.
    lens=[(5.289,8.623,8.623),(5.535,8.127,9.063),(5.926,7.741,9.551),
          (6.417,7.42,9.946),(6.9,7.212,10.069),(7.193,7.13,10.03),
          (7.359,7.167,9.846),(7.471,7.453,9.32),(7.507,7.97,8.71),
          (7.519,8.283,8.283)]
    patch(lens,'101821',.011,slices=3,across=6)
    patch([(d,t+.038*(b-t),t+.058*(b-t)) for d,t,b in lens],'657580',.016,across=1)
    patch([(d,b-.043*(b-t),b-.018*(b-t)) for d,t,b in lens],'62707d',.017,across=1)
    patch([(5.525,8.649,8.649),(6.059,8.662,9.295),(6.633,8.872,9.772),
           (6.924,8.983,9.808),(7.275,9.172,9.404),(7.318,9.266,9.266)],
          '51606b',.021,across=3)
    # Swept lower daytime running lamp. The red rear light uses a separate
    # strip so each state can change without a coplanar texture or z-fight.
    led=[(5.714,8.263,8.263),(5.986,8.01,8.269),(6.429,7.698,8.088),
         (6.888,7.509,7.978),(7.221,7.449,7.936),(7.359,7.612,8.044),
         (7.403,7.888,8.085),(7.424,8.047,8.047)]
    patch(led,'6b859a',.021)
    patch([(d,a+.05*(b-a),b-.13*(b-a)) for d,a,b in led],'deefff',.026,'headlight')
    red=[(6.05,8.382,8.383),(6.62,8.202,8.536),(7.173,8.104,8.566),(7.351,8.348,8.394)]
    patch(red,'592936',.023)
    patch(red,'ff1f32',.029,'taillight')
    for d,e in ((6.458,6.936),(6.999,7.302)):
        n,sill=9.236,8.562
        row=[(d,sill+.12,n+.007),(d+.048,sill,n+.143),(e-.073,sill-.05,n+.107),
             (e,sill+.104,n-.082)]
        patch(row,'bbc2c6',.028,slices=2,across=3)
        patch([(u+.008 if i==0 else u-.008 if i==3 else u,l+.065,h-.084)
               for i,(u,l,h) in enumerate(row)],'fff4c8',.034,'headlight')
    # End cover seam. Split at the projecting red waist moulding.
    for t,u in [(3.05,4.),(4.,5.),(5.,6.),(6.,7.),(7.,7.5),(7.5,8.),(8.,8.5),
                (8.5,9.),(9.,9.5),(9.5,10.),(10.,10.5),(10.5,11.),(11.,11.5),
                (11.5,12.),(12.,12.5),(12.5,13.),(13.,13.5),(13.5,14.),(14.,14.5),(14.5,15.)]:
        def seam(j):return 7.635+.037*_ease((j-6.)/5.)
        m.face([pt(seam(i)+a,i,.009) for i,a in [(t,0),(u,0),(u,.012),(t,.012)]],
               '73808b','body',(s,.3,.5))
    patch([(4.581,3.909,3.931),(5.19,3.685,3.739),(6.19,3.584,3.66),
           (7.35,3.46,3.546),(7.71,3.386,3.468),(7.961,3.35,3.416)],
          '606e7c',.008,slices=4,across=1)
    for d in [5.18,5.54,5.9,6.26,6.62,6.98]:
        m.disc(pt(d,3.438,.01),(s,-.1,.27),.011,'596c7a',n=6)

def _insides(m,z):
    I='interior'
    # Anti-glare deck behind the windscreen and flexible joining surface
    # between the independent console model and the cab's long nose.
    m.box(-1.214,1.025,z+2.885,1.214,1.72,z+3.08,'384351',I)
    def rib(d):
        w,y=[(1.351,1.734),(1.32,1.812),(1.257,1.914),(1.113,1.99),(1.013,2.028)][d]
        key=[2.88,3.35,3.82,4.283,4.84][d]
        return [(x*w,y+.019*(1-abs(x)),z+key) for x in (-1.,-.64,0,.64,1.)]
    for j in range(4):
        l,r=rib(j),rib(j+1)
        for n in range(4):
            m.face([l[n],l[n+1],r[n+1],r[n]],'282828@leather',I,(0,1,-.2))
    m.box(-1.025,1.38,z+4.803,1.025,2.043,z+4.838,'232d35',I)
    for s in [-1,1]:
        for j in range(5):
            z0=z+3.928+j*.047
            y0=1.933+j*.008
            m.box(s*.398,y0,z0,s*.923,y0+.01,z0+.023,'131b24',I)
        m.rod((s*1.254,1.74,z+2.97),(s*.955,2.053,z+4.838),.021,'181f25',I,n=7)
        # Continuous fascia joins the narrow console to the cab lining.
        m.box(.745*s,1.049,z+2.411,1.341*s,1.722,z+2.917,'374453',I)
        m.box(.745*s,1.713,z+2.389,1.341*s,1.742,z+2.888,'282828@leather',I)
        m.box(.752*s,1.684,z+2.38,1.342*s,1.723,z+2.41,'293442',I)
        for i in range(5):
            m.box(.92*s,1.234+.064*i,z+2.402,1.243*s,1.253+.064*i,z+2.413,'202c39',I)
        # Insulated A-pillar and cab side armrest.
        m.rod((s*1.33,2.192,z+2.792),(s*1.325,2.861,z+2.562),.038,'3c4c59',I,n=9)
        m.box(s*1.255,1.934,z+.754,s*1.376,1.996,z+2.731,'181e22@rubber',I)
        m.box(s*1.317,1.006,z+.025,s*1.382,1.933,z+2.762,'c7d0d4',I)
        m.box(s*1.229,3.074,z+.223,s*1.344,3.146,z+1.417,'596775',I)
        m.box(s*.432,3.177,z+.457,s*.812,3.197,z+1.433,'dbefff','light')
        m.box(s*.063,3.143,z+1.779,s*.99,3.227,z+1.923,'2f3b46',I)
        m.rod((s*.065,3.135,z+1.908),(s*.972,3.135,z+1.908),.021,'1b2227',I,n=8)
    m.box(-1.231,3.20,z,1.231,3.278,z+1.987,'d5dcdf',I)

def _logo(m,z0):
    # Locate the lettering on the loft instead of approximating a tangent
    # plane. The chrome badge sits just clear of the curved bonnet.
    def mark(*points):
        def project(x,v):
            x+=.099*(v-.5)
            d=5.727-.564*v
            f=_loft(d)
            a,b=12.,15.
            for i in range(12):
                t=(a+b)/2
                if f(t)[0] > abs(x):a=t
                else:b=t
            return (x,f((a+b)/2)[1]+.011,z0+d)
        m.face([project(x,v) for x,v in points],'273945',normal=(0,1,.25))
    mark((-.31,.80),(-.199,1),(-.013,1),(-.013,.81),(-.19,.805))
    mark((-.307,.801),(-.19,.808),(-.225,.651),(-.344,.651))
    mark((-.344,.653),(-.225,.653),(-.225,.349),(-.344,.349))
    mark((-.344,.349),(-.225,.349),(-.189,.19),(-.312,.19))
    mark((-.311,.192),(-.013,.192),(-.013,0),(-.193,0))
    mark((.011,0),(.119,0),(.119,1),(.011,1))
    mark((.11,.81),(.238,.81),(.319,.891),(.243,1),(.11,1))
    mark((.238,.81),(.319,.891),(.346,.728),(.318,.539),(.238,.62))
    mark((.11,.622),(.238,.622),(.318,.539),(.251,.423),(.11,.423))
    mark((.135,.44),(.253,.44),(.362,0),(.242,0))
