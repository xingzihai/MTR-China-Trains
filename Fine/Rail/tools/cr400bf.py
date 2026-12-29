"""CR400BF-5001 • 金凤凰. A swept canopy and separate teardrop side lights."""
from bisect import bisect_right
from math import cos, sin, pi

from mesh import add, mul, sub, unit, cross
from functools import lru_cache

NOSE = 9.75
WHITE, GOLD, INK = 'f0f1ed', 'd69d37', '161f27'
BANDS = [(1.521, WHITE), (1.568, GOLD), (1.617, WHITE), (1.812, GOLD),
         (2.886, INK), (3.09, WHITE)]

# Distance from passenger saloon, beam/2, underside, skirt rail, waist, roof.
# The low blunt end of the coupling cover and the broad, almost flat-sided
# cheeks are characteristic of the first production BF sets.
STATIONS = [
    (0,    1.420, .388, .910, 1.812, 3.616),
    (.98,  1.420, .388, .910, 1.812, 3.616),
    (1.92, 1.420, .388, .910, 1.812, 3.612),
    (2.53, 1.420, .411, .910, 1.812, 3.584),
    (2.81, 1.420, .580, .910, 1.812, 3.564),
    (3.43, 1.419, .674, .910, 1.812, 3.503),
    (4.05, 1.417, .674, .910, 1.812, 3.397),
    (4.68, 1.414, .674, .910, 1.812, 3.238),
    (5.27, 1.410, .674, .910, 1.801, 3.052),
    (5.86, 1.397, .673, .910, 1.765, 2.831),
    (6.38, 1.376, .656, .910, 1.712, 2.620),
    (6.73, 1.354, .559, .910, 1.654, 2.467),
    (6.99, 1.335, .363, .910, 1.597, 2.352),
    (7.41, 1.290, .328, .910, 1.498, 2.171),
    (7.91, 1.208, .323, .910, 1.375, 1.965),
    (8.39, 1.081, .324, .905, 1.248, 1.761),
    (8.82,  .917, .331, .881, 1.129, 1.559),
    (9.16,  .741, .342, .828, 1.017, 1.381),
    (9.42,  .578, .365, .760,  .909, 1.195),
    (9.58,  .437, .398, .692,  .811, 1.025),
    (9.68,  .305, .447, .650,  .729,  .878),
    (9.73,  .171, .511, .627,  .664,  .767),
    (NOSE,  .018, .589, .616,  .630,  .654),
]
ZS = [p[0] for p in STATIONS]

# Curves above the waist, morphed from the common roof into a low oval.
SALOON = [(1.42, 2.349), (1.42, 2.886), (1.42, 3.09), (1.417, 3.175),
          (1.38, 3.322), (1.281, 3.454), (1.116, 3.54), (.87, 3.582),
          (.51, 3.608), (0, 3.616)]
HOOD = [(.987, .221), (.958, .404), (.922, .523), (.876, .624),
        (.808, .722), (.712, .818), (.589, .904), (.425, .963),
        (.235, .990), (0, 1)]


def ramp(x, a, b):
    return max(0, min(1, (x-a)/(b-a)))


def section(row):
    z,w,floor,skirt,waist,roof = row
    t = ramp(z,2,7.5)
    u = ramp(z,7.4,9.75)
    # Ease the squared skirt back to an ellipse around the coupling cover.
    r = ramp(z,8.4,9.65)
    h = skirt-floor
    p = [(0,floor), ((.797-.439*r)*w, floor+.066*r*h),
         ((.917-.256*r)*w, floor+(.087+.163*r)*h),
         ((.973-.110*r)*w, floor+(.39+.11*r)*h),
         ((.995-.024*r)*w, floor+.779*h), (w,skirt),
         (w*(1-.022*u), skirt+.677*(waist-skirt)), (w*(1-.059*u),waist)]
    for (a,b),(x,y) in zip(SALOON, HOOD):
        x = (1-t)*a/1.42 + t*x
        y = (1-t)*(b-1.812)/1.804 + t*y
        p.append((w*x*(1-.059*u), waist+(roof-waist)*y))
    return [(x,y,z) for x,y in p]


def desk(key):
    """For the standard BF, 16 car BF-A and 17 car BF-B."""
    return 5.38, 0.


# Keep the waist and crown tangent continuous between survey sections.
# A harmonic mean of the slopes prevents ripples beside coupling hatches.
def _curve(t,xs,ys):
    i=max(0,min(len(xs)-2,bisect_right(xs,t)-1))
    def gradient(k):
        return (ys[k+1]-ys[k])/(xs[k+1]-xs[k])
    def velocity(k):
        if not k or k==len(xs)-1:return gradient(i)
        p,q=gradient(k-1),gradient(k)
        if p*q<=0:return 0
        a,b=xs[k]-xs[k-1],xs[k+1]-xs[k]
        return 3*(a+b)/((a+2*b)/p+(2*a+b)/q)
    h=xs[i+1]-xs[i]
    f=(t-xs[i])/h
    return ys[i]+(ys[i+1]-ys[i])*f*f*(3-2*f)+h*f*(1-f)*((1-f)*velocity(i)-f*velocity(i+1))


@lru_cache(maxsize=400)
def _section(z):
    row=[z]+[_curve(z,ZS,x) for x in list(zip(*STATIONS))[1:]]
    return tuple(zip(*section(row)))[:2]


# Full wrap about the nose. All four real glazed apertures are bounded in
# panel coordinates, so no buried painted or interior layer spans a window.
# The first two panes serve the vestibule to the rear of the driving desk.
_SIDE=[[ (.374,95.4,125.6),(.422,92.2,128.8),(1.772,92.2,128.8),(1.816,95.4,125.6)],
       [ (2.034,95.4,125.6),(2.082,92.2,128.8),(3.432,92.2,128.8),(3.476,95.4,125.6)],
       [ (4.48,132.,139.),(4.52,124.,144.),(4.61,116.,146.),(4.78,108.,145.),
         (5.04,99.,143.),(5.4,95.,139.),(5.64,96.,136.5),(5.98,101.,133.),
         (6.22,106.,129.4),(6.43,111.,125.4),(6.55,115.,121.),(6.575,117.,119.5)]]
_SCREEN=[(4.423,271.),(4.45,250.),(4.52,235.),(4.61,226.),(4.78,218.),
         (5.04,211.),(5.4,208.),(5.86,207.),(6.22,209.),(6.55,214.),
         (6.855,220.),(7.1,227.),(7.33,237.),(7.48,247.),(7.57,258.),(7.61,271.)]
def _at(samples,z):
    a,*columns=zip(*samples)
    return [_curve(z,a,c) for c in columns]


def _shell(m,root,uv):
    # The duplicated zero of the unfolded underside is disambiguated here.
    vv=[-36,-14]+V[2:]
    @lru_cache(maxsize=4096)
    def half(z,v):
        xx,yy=_section(z)
        return (_curve(v,vv,xx),_curve(v,vv,yy),z+root)
    def pos(s,z,v):
        x,y,w=half(z,v)
        return x*s,y,w
    def out(s,z,v,h=.008):
        p=pos(s,z,v)
        a=sub(pos(s,z,min(279,v+.1)),pos(s,z,v-.1))
        b=sub(pos(s,z+.001,v),pos(s,z-.001,v))
        n=mul(unit(cross(a,b)),s)
        return add(p,mul(n,h))
    zs=sorted(set(ZS+[q[0] for pane in _SIDE+[_SCREEN] for q in pane]+
                  [2.27,2.67,2.97,3.78,4.236,6.015,7.75,8.15,
                   8.61,8.99,9.3,9.51,9.64,9.71,9.742]))
    def stations(z):
        # Preserve full cross-sectional resolution at joints, with a
        # dedicated row following each window rubber.
        lo,hi=92.,129.
        for pane in _SIDE:
            if pane[0][0]<=z<=pane[-1][0]:
                lo,hi=_at(pane,z)
                break
        else:
            if 3.476<z<4.48:
                f=ramp(z,3.476,4.48)
                lo,hi=95.4+36.6*f,125.6+13.4*f
            elif z>6.575:
                f=ramp(z,6.575,7.58)
                lo,hi=117-25*f,119.5+9.5*f
        v=222.
        if 4.423<=z<=7.61:v=_at(_SCREEN,z)[0]
        elif 3.43<z<4.423:v=222+49*ramp(z,3.43,4.423)
        elif 7.61<z<8.82:v=271-49*ramp(z,7.61,8.82)
        values=[-36,-14,1,7.5,14,19.,24,30,66,84,lo,(lo+hi)*.5,hi,
                150,160,172,185,193,201,(201+v)*.5,v,v+(279-v)*.38,v+(279-v)*.72,279]
        return [(z,f) for f in values]
    edges=zs
    zs=[a+(b-a)*i/count for a,b in zip(edges,edges[1:])
        for count in [1+int((b-a)/(.07 if a>8.6 else .138))] for i in range(count)]+[edges[-1]]
    rows=list(map(stations,zs))
    for s in (-1,1):
        def liner(z,v):
            x,y,w=pos(s,z,v)
            # Keep the padded reveals just inside the fairing.
            return (x*.942,y-(.014+.041*ramp(v,120,201)),w-.024*ramp(z,4.4,7.6))
        def P(p):return pos(s,*p)
        def D(p):return liner(*p)
        def G(p):
            f=.18
            return add(mul(P(p),1-f),mul(D(p),f))
        for a,b in zip(rows,rows[1:]):
            z0,z1=a[0][0],b[0][0]
            side=next((pane for pane in _SIDE if pane[0][0]<=z0 and z1<=pane[-1][0]),None)
            canopy=_SCREEN[0][0]<=z0 and z1<=_SCREEN[-1][0]
            for k in range(len(a)-1):
                st=[a[k],a[k+1],b[k+1],b[k]]
                if s<0:st=[st[0],st[3],st[2],st[1]]
                g=side if 10<=k<12 else (_SCREEN if canopy and k>=20 else None)
                if g:
                    # Continuous laminated pane with a slight tint on the
                    # cabin-facing layer. Its perimeter joins the cowl.
                    m.face(list(map(G,st)),'1d385463' if k>=20 else '233d526b','glass')
                    m.face([add(mul(P(p),.73),mul(D(p),.27)) for p in st[::-1]],'93b6c523','glass')
                    edges=[]
                    if k in (10,20): edges.append((a[k],b[k]))
                    if k==11:edges.append((a[k+1],b[k+1]))
                    if z0==g[0][0]:edges.append((a[k],a[k+1]))
                    if z1==g[-1][0]:edges.append((b[k+1],b[k]))
                    for p,q in edges:
                        for pts,c,mode in [([P(p),G(p),G(q),P(q)],'0c1720','body'),
                                           ([G(p),D(p),D(q),G(q)],'2a3843','interior')]:
                            # Both right and left reveals face into the opening.
                            mid=tuple((a+b)*.5 for a,b in zip(G(p),G(q)))
                            inward=sub(mul(add(G(a[k]),G(b[k+1])),.5),mid)
                            m.face(pts,c,mode,inward)
                else:
                    pts=list(map(P,st))
                    m.face(pts,None,uv=[uv(z,v) for z,v in st])
                    if z0<7.75 and k>=7:
                        col=('525e69' if k<9 else 'aab4be' if k<13 else 'c6cfd2') if z0<4.236 else (
                             '36434d' if k<=8 else '505e6b' if k<13 else '33424d')
                        m.face(list(map(D,st[::-1])),col,'interior')
        m.face(list(map(P,rows[-1])),WHITE,normal=(0,0,1))
        # Interior extruded sealing flange along the side glass and the two
        # halves of the continuous windshield, following the actual aperture.
        for a,b in zip(rows,rows[1:]):
            z0,z1=a[0][0],b[0][0]
            for pane,k,direction in [(_SIDE[-1],10,-1),(_SIDE[-1],12,1),(_SCREEN,20,-1)]:
                if pane[0][0]<=z0 and z1<=pane[-1][0]:
                    piece=[]
                    for row,j in ((a,0),(a,1),(b,1),(b,0)):
                        z,v=row[k]
                        x,y,w=liner(z,v+j*direction*(2.4 if k==20 else 3.18))
                        piece.append((x*.997,y-.004,w-.001))
                    m.face(piece,'1c2631','interior',(-s,-1,-.5))
    return out


def _trim(m,root):
    I='interior'
    # Aero demister deck and a soft top pad. The centre console supplied by
    # the common equipment model occupies the 0.54 m in front of the driver.
    def deck(x,d):
        a=ramp(d,5.65,7.63)
        return x,1.747+.269*a-.042*x*x,root+d
    # Outer points follow the taper behind the windscreen. Close the gaps
    # down into the return, not through the narrowing glass or golden tip.
    for z,Z,w,W in [(5.65,6.4,1.29,1.273),(6.4,7.1,1.273,1.175),
                    (7.1,7.37,1.175,1.044),(7.37,7.63,1.044,.722)]:
        for s in (-1,1):
            for x,X,r,R in [(0,.666,0,.666),(.666,w,.666,W)]:
                m.face([deck(s*a,b) for a,b in [(x,z),(X,z),(R,Z),(r,Z)]],
                       '333d47@leather',I,(0,1,0))
            m.face([deck(w*s,z),deck(W*s,Z),(W*s,1.35,root+Z),(w*s,1.35,root+z)],'2b3843',I,(s,0,0))
    for s in (-1,1):
        # Perforated demister rail, cabinet sweep and padded crew shelf.
        for z,Z,c in ((6.96,7.086,'151f27'),(7.099,7.128,'818a8d')):
            m.face([add(deck(s*x,w),(0,.006,0)) for x,w in [(.056,z),(.661,z),(.661,Z),(.056,Z)]],c,I,(0,1,0))
        for j in range(12):
            x=.079+j*.047
            m.face([add(deck(s*a,w),(0,.009,0)) for a,w in [(x,6.964),(x+.009,6.964),(x+.009,7.082),(x,7.082)]],'58626a',I,(0,1,0))
        m.box(.765*s,.987,root+4.63,1.33*s,1.66,root+5.73,'3e4750',I)
        m.box(.766*s,1.661,root+4.622,1.33*s,1.706,root+5.749,'282828@leather',I)
        m.box(.763*s,1.58,root+4.62,.769*s,1.608,root+5.69,'a3acb2',I)
        for z in (1.09,2.75):
            m.box(1.257*s,1.723,root+z-.775,1.365*s,1.782,root+z+.775,'9ca7ae',I)
            m.box(1.253*s,1.782,root+z-.777,1.367*s,1.801,root+z+.777,'d9dedf',I)
            m.box(.993*s,1.003,root+z-.62,1.324*s,1.585,root+z+.62,'74818b',I)
            m.box(.981*s,1.586,root+z-.625,1.328*s,1.622,root+z+.625,'282828@leather',I)
            for dz in (-.295,.295):
                m.box(.982*s,1.078,root+z+dz-.275,.995*s,1.543,root+z+dz+.275,'a9b5b9',I)
                m.box(.969*s,1.411,root+z+dz-.089,.983*s,1.444,root+z+dz+.089,'344654',I)
        # Ceiling rails and low-glare wash lights.
        m.box(.54*s,3.302,root+.05,.758*s,3.344,root+3.74,'65747d',I)
        m.box(.573*s,3.296,root+.22,.722*s,3.299,root+3.61,'fff8e6','light')
        m.rod((1.224*s,1.354,root+3.802),(1.224*s,2.865,root+3.802),.024,'a7acb0@metal',I)
        for y in (1.356,2.862):
            m.rod((1.224*s,y,root+3.802),(1.343*s,y,root+3.802),.022,'4e5e68',I)
        # Enamel white console edge and a recessed grille beside the controls.
        m.box(s*.85,1.706,root+4.758,s*1.158,1.712,root+4.968,'151b20',I)
        for i in range(8):
            t=root+4.765+i*.026
            m.face([(s*x,1.714,w) for x,w in ((.852,t),(1.156,t),(1.156,t+.007),(.852,t+.007))],
                   '545e68',I,(0,1,0))
        m.box(.784*s,1.658,root+4.615,1.302*s,1.67,root+4.621,'b7c3c8',I)


# One half-wrap is shared between port and starboard. Horizontal coordinates
# are metres from the bulkhead, verticals are measured along the shell.
V = [0, 0, 1, 14, 24, 30, 66, 84, 110, 137, 150, 160, 172, 185, 201, 222, 247, 279]
W, H = 768, 280


def livery(atlas):
    from PIL import Image, ImageDraw
    key = 'CR400BF-5001 phoenix'
    if key in atlas.tiles:
        return atlas.tiles[key]
    scale = 4
    im = Image.new('RGBA', (W*scale,H*scale), '#'+WHITE)
    pen = ImageDraw.Draw(im)

    def xy(p):
        z,v = p
        return (round((1+z*(W-2)/NOSE)*scale), round((H-1-v*(H-2)/279)*scale))

    def path(points,c,thick=0):
        """Line segments and cubic Bezier curves on the unfolded shell."""
        out = [points[0]]
        for p in points[1:]:
            if len(p)==2:
                out.append(p)
            else:
                a,b = out[-1]
                x,y,u,v,j,k = p
                for i in range(1,21):
                    f = i/20
                    e = 1-f
                    out.append((e**3*a+3*e*e*f*x+3*e*f*f*u+f**3*j,
                                e**3*b+3*e*e*f*y+3*e*f*f*v+f**3*k))
        pts = list(map(xy,out))
        if thick:
            pen.line(pts, '#'+c, width=round(thick*scale), joint='curve')
        else:
            pen.polygon(pts, '#'+c)

    def rect(a,b,x,y,r,c):
        pen.rounded_rectangle([xy((a,y)),xy((x,b))], radius=r*scale, fill='#'+c)

    # Skirt seam, recesses, quarter-turn catches, equipment doors and vents.
    path([(-.1,-2),(-.1,30),(7.74,30),(7.92,30,8,23,8,-2)],'d3d9da')
    path([(-.1,-2),(-.1,14),(7.97,14),(8,-2)],'b4bdc1')
    path([(-.1,30),(7.7,30)],'616d75',1.25)
    path([(-.1,28.5),(7.68,28.5)],'f9fbfa',.9)
    for z in (.06,.96,2.55,3.82,5.01,6.6,7.78):
        path([(z,30),(z+.065,1)],'8d979b',.85)
        for x in (z+.103,z-.09):
            rect(x-.015,24,x+.015,26.8,1,'929ca1')
            rect(x-.009,24.5,x+.009,25.8,.6,'f7fbfa')
    for z in (1.48,6.97,7.32):
        rect(z,10,z+.218,24,1.4,'858e94')
        rect(z+.012,10.9,z+.205,23.2,1,'c4cbce')
        rect(z+.079,13.5,z+.14,15.5,.5,'5a636c')
    for j in range(14):
        z = 1.885+.03*j
        path([(z,6),(z,21)],'8c9a9f',1)
    # The two gold rules end at different points under the observation windows.
    path([(-.1,66),(-.1,69.4),(4.1,69.4),
          (5.5,67,6.6,77,7.53,97),(6.5,72,5.7,63,4.1,66)],GOLD)
    path([(-.1,73),(-.1,84),(4.43,84),(4.53,73)],GOLD)
    path([(-.1,137),(3.215,137),(3.57,137,3.71,135,3.88,124),
          (4.43,84),(-.1,84)],INK)
    for a in (.33,1.99):
        rect(a,89,a+1.53,132,5.8,'0a1117')
    # The phoenix feather curls back around a separate, dark cab side window.
    path([(3.41,165),(4.36,153,5.33,152,6.32,140),
          (6.84,134,7.11,122,7.59,107),(6.64,115,6.21,82,5.25,85),
          (4.31,88,4.46,136,3.41,165)],GOLD)
    path([(3.41,165),(4.36,153,5.33,152,6.32,140),
          (6.84,134,7.11,122,7.59,107),(7.19,120,6.89,130,6.31,137),
          (5.17,151,4.32,151,3.41,165)],'f2bf61')
    path([(4.37,134),(4.32,146,4.37,151,4.57,151),
          (5.61,145,6.61,135,6.76,119),(6.88,107,5.86,88,5.4,90),
          (4.8,92,4.47,114,4.37,134)],'0c141b')
    # Gold canopy surround, adhesive bed and lower fairing.
    path([(2.58,287),(2.52,205,3.54,174,5.58,173),
          (7.24,172,8.98,188,8.93,287)],GOLD)
    path([(2.66,287),(2.6,210,3.62,182,5.58,181),
          (7.26,180,8.91,196,8.86,287)],'19232d')
    path([(2.76,287),(2.7,216,3.72,188,5.29,186),
          (4.68,199,4.46,235,4.32,287)],'293947')
    path([(4.19,287),(4.25,218,4.8,201,5.83,202),
          (6.87,203,7.8,222,7.83,287)],'0b131b')
    path([(7.27,210),(7.76,227,7.98,250,8.01,287)],'65747d',1.05)
    # Swept combined light housings. The actual illuminated parts are mesh groups.
    path([(4.07,199),(4.41,193,5.14,184,5.83,185),
          (6.33,184,6.72,189,7.18,198),(6.49,199,6.29,203,5.85,198),
          (5.36,194,4.76,198,4.07,199)],'0c151e')
    path([(4.27,197),(4.88,191,5.14,186,5.85,187),
          (6.33,186,6.78,192,7.12,197),(6.43,196,6.24,201,5.85,196),
          (5.36,192,4.76,196,4.27,197)],'76848d')
    path([(4.29,197),(4.94,190,5.31,186,5.84,187),
          (5.65,193,5.14,193,4.29,197)],'753744')
    path([(5.81,187),(6.34,187,6.75,193,7.1,197),
          (6.5,196,6.2,201,5.81,187)],'d3dce0')
    # Crew access hatches and coupling-cover gasket.
    for shift,c in [(0,'7d8586'),(.02,'fcfdfd')]:
        path([(8.87+shift,-5),(9.01+shift,12,9.01+shift,60,9.03+shift,137),
              (9.05+shift,178,9.16+shift,194,9.169+shift,223),
              (9.18+shift,250,9.18+shift,260,9.18+shift,287)],c,1.35)
    path([(9.18,279),(9.8,279)],'a4acac',1.1)
    for z in (3.99,6.16):
        rect(z,34,z+.027,39,.5,'677078')
        rect(z-.015,34,z+.042,35,.3,'353b44')
    # Map the underside into the same atlas tile, so the colours either
    # side of the inspection band meet on the fairing instead of splitting
    # into a bright side and a grey polygon at the coupling cover.
    import numpy as np
    from detail.enamel import wrapped
    w,h=1152,420
    ink=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS),dtype=float)[:,:,:3]
    v=np.linspace(0.,-36.,54)[:,None,None]
    z=np.linspace(0.,NOSE,w)[None,:,None]
    fade=np.clip((z-6.96)/1.88,0.,1.)
    fade=fade*fade*(3.-2.*fade)
    neutral=np.array([75.,87.,98.])
    body=np.array(list(bytes.fromhex(WHITE)))
    paint=neutral*(1.-fade)+body*fade
    extra=ink[-1:] + np.clip(-v/29.,0.,1.)*(paint-ink[-1:])
    def point(d,v):
        xx,yy=_section(d)
        vv=[-36,-14]+V[2:]
        return _curve(v,vv,xx),_curve(v,vv,yy)
    return atlas.tile(key,wrapped(np.concatenate((ink,extra)),NOSE,-36.,279.,point))


def front(m,root,end,serial='CR400BF-5001'):
    assert abs(end-root-NOSE)<.001
    _trim(m,root)
    # Cabin air intake with a recessed fan and paired transverse grilles.
    m.box(-.678,3.57,root+.14,.678,3.63,root+1.815,'bfc9ce')
    m.box(-.648,3.63,root+.16,.648,3.643,root+1.78,'e4e9eb')
    m.disc((0,3.646,root+.738),(0,1,0),.48,'61707a',n=20)
    m.disc((0,3.65,root+.738),(0,1,0),.415,'28333f',n=20)
    for j in range(12):
        a = pi*j/6
        m.face([(r*cos(a+t),3.655,root+.738+r*sin(a+t)) for r,t in
                [(.067,0),(.397,.184),(.397,.376),(.067,.367)]],
               '869299',normal=(0,1,0))
    m.disc((0,3.662,root+.738),(0,1,0),.1,'c6cfd2')
    for s in (-1,1):
        m.box(.055*s,3.643,root+1.28,.589*s,3.647,root+1.695,'35414a')
        for j in range(7):
            z = root+1.297+j*.058
            m.box(.06*s,3.647,z,.584*s,3.662,z+.024,'859098')
    (_,top),(left,bottom),(right,_),_ = livery(m.atlas)

    def uv(z,v):
        return left+(right-left)*z/NOSE, bottom+(top-bottom)*(v+36)/315

    on=_shell(m,root,uv)
    for s in (-1,1):
        # Recesses and the crew's identification mark on the vertical side.
        x,z = 1.424*s,root+1.897
        m.label([(x,y,z-s*d) for d,y in [(-.547,1.397),(-.547,1.263),
                                         (.547,1.263),(.547,1.397)]],
                serial,INK,WHITE,font='din')

        def strip(points,c,g='body',h=.011):
            for a,b in zip(points,points[1:]):
                q = [on(s,z,v,h) for z,v in [(a[0],a[1]),(a[0],a[2]),
                                             (b[0],b[2]),(b[0],b[1])]]
                m.face(q,c,g,(s,1,.5))

        strip([(4.28,196.1,197.1),(4.68,191.7,194.1),(5.27,186.9,192.3),
               (5.63,186.2,192.8),(5.86,186.7,191.4),(6.04,188,188.7)],
              'ff253c','taillight',.014)
        strip([(5.82,187,187.5),(6.04,187,189.4),(6.38,189.3,191.1),
               (6.73,192.8,194.3),(7.08,196.9,197.4)],'f2ffff','headlight',.014)
        # Recessed dark seat, bright retaining rim and projector core. Build
        # the ring as one continuous contoured part so the seating reflects
        # light even with the headlamps switched off.
        for z,v,d in [(6.125,192.4,.163),(6.476,194.8,.134)]:
            last=None
            for size,h,c in [(1.05,.006,'182536'),(.985,.016,'2e3c48'),(.84,.019,'a9bcc5'),(.77,.014,'324452')]:
                ring=[on(s,z+size*d*cos(pi*j/8),v+4.5*size*sin(pi*j/8),h) for j in range(16)]
                if last is not None:
                    for i in range(16):
                        m.face([last[i-1],last[i],ring[i],ring[i-1]],c,normal=(s,1,.5))
                last=ring
            m.face(ring,'6d8192',normal=(s,1,.5))
            m.face([on(s,z+.765*d*cos(pi*j/8),v+3.44*sin(pi*j/8),.017) for j in range(16)],
                   'f5ffff','headlight',(s,1,.5))

        # Articulated paired wipers with a rubber blade following the glass.
        pivot = on(s,7.739,265,.044)
        m.rod(on(s,7.739,265,.008),pivot,.047,'10171c')
        m.rod(pivot,on(s,7.739,265,.057),.027,'87919a',n=6)
        m.rod(on(s,6.714,236,.042),on(s,6.714,236,.075),.026,'354353',n=7)
        m.rod(pivot,on(s,6.714,236,.059),.018,'131c24',n=6)
        m.rod(on(s,7.67,266,.038),on(s,6.735,239,.058),.009,'33424d',n=5)
        blade = [(6.063,217),(6.38,225.4),(6.73,236.1),(7.086,248.7),(7.39,261.4)]
        for a,b in zip(blade,blade[1:]):
            m.rod(on(s,*a,.033),on(s,*b,.033),.016,'0c1319',n=5)
        m.rod(on(s,6.48,228.6,.036),on(s,6.735,236,.055),.013,'1d262c',n=5)
        m.rod(on(s,6.735,236,.055),on(s,6.95,244,.036),.013,'1d262c',n=5)

        # Golden Chinese railway insignia, drawn across the fairing centreline.
        def badge(x,y):
            z = 8.39-y*1.24
            width = _section(z)[0][16]
            return on(s,z,279-32*x/width,.015)

        def gold(*pts):
            m.face([badge(x,y) for x,y in pts],'e7ac4d',normal=(0,1,.45))

        def arc(a,r):
            return r*sin(a),.024+r*cos(a)
        for j in range(16):
            a,b = j*.168,(j+1)*.168
            gold(arc(a,.220),arc(a,.173),arc(b,.173),arc(b,.220))
        gold((0,.072),(.076,.072),(.082,.025),(.022,.002),(0,.002))
        gold((0,.002),(.022,.002),(.022,-.156),(0,-.156))
        gold((0,-.154),(.022,-.154),(.105,-.208),(.105,-.232),(0,-.232))

        # Return the lower lip into the underside rather than ending it
        # abruptly at the start of the round coupling cover.
        lip = [(6.984,1.26,.342),(7.41,1.226,.309),(7.91,1.139,.305),
               (8.39,.997,.309),(8.82,.779,.319),(9.16,.468,.339),
               (9.29,.275,.351),(9.37,0,.367)]
        for a,b in zip(lip,lip[1:]):
            for r1,r2,y1,y2,c in [(1,1,0,.072,'919da4'),(1,.76,.072,.159,'bbc4c9')]:
                m.face([(x*s*r,y+dy,root+z) for (z,x,y),r,dy in
                        [(a,r1,y1),(a,r2,y2),(b,r2,y2),(b,r1,y1)]],c,normal=(s,0,.3))
            m.face([(x*s*r,y,root+z) for (z,x,y),r in
                    [(a,1),(a,0),(b,0),(b,1)]],'56626c',normal=(0,-1,0))
