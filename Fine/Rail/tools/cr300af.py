"""CR300AF production cab. Cross sections run outwards from the saloon."""
from math import cos, sin, tau
from mesh import add, mul, sub, unit

BLUE = '91bef7'
RED = 'd51631'
DARK = '16212b'
NOSE = 8.18
BANDS = [(1.605, BLUE), (1.753, RED), (1.827, BLUE), (2.883, DARK), (3.09, BLUE)]

# z, chine half-width, floor, skirt top, lower chine, upper cheek, roof crown.
# The shoulder rolls in under the cab side glass. The lower chine continues
# on through the coupler doors while the upper one fades out at their seam.
SECTIONS = [
    (0,    1.420, .388, .910, 1.515, 2.883, 3.616),
    (.47,  1.420, .388, .910, 1.519, 2.875, 3.616),
    (1.17, 1.420, .695, .910, 1.534, 2.815, 3.611),
    (1.82, 1.420, .715, .910, 1.550, 2.654, 3.562),
    (2.35, 1.420, .715, .910, 1.563, 2.492, 3.464),
    (2.85, 1.420, .715, .910, 1.571, 2.354, 3.301),
    (3.36, 1.418, .715, .910, 1.560, 2.224, 3.079),
    (3.86, 1.412, .715, .910, 1.532, 2.102, 2.827),
    (4.36, 1.402, .715, .909, 1.490, 1.993, 2.576),
    (4.87, 1.381, .715, .905, 1.443, 1.894, 2.354),
    (5.28, 1.350, .693, .896, 1.402, 1.819, 2.207),
    (5.66, 1.308, .528, .876, 1.361, 1.755, 2.091),
    (6.06, 1.247, .461, .837, 1.315, 1.687, 1.985),
    (6.46, 1.170, .439, .783, 1.265, 1.619, 1.879),
    (6.83, 1.078, .439, .728, 1.214, 1.553, 1.778),
    (7.15,  .984, .460, .685, 1.166, 1.488, 1.682),
    (7.42,  .882, .533, .709, 1.124, 1.425, 1.629),
    (7.72,  .765, .626, .741, 1.081, 1.367, 1.537),
    (7.93,  .618, .711, .786, 1.047, 1.322, 1.435),
    (8.08,  .438, .817, .875, 1.029, 1.251, 1.315),
    (8.151, .246, .903, .936, 1.023, 1.154, 1.183),
    (8.176, .099, .965, .982, 1.021, 1.068, 1.081),
    (NOSE, 0,    1.02, 1.02, 1.02,  1.02, 1.02)
]


def _section(spec):
    t,w,base,rim,chine,brow,top = spec
    f = min(1, t/4.9)**2
    aft = [(1.42,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),
           (1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
    fore = [(.857,.25),(.802,.445),(.725,.609),(.631,.74),
            (.511,.853),(.365,.935),(.203,.982),(0,1)]
    span = top-brow
    # The underside is broad and flat over the truck, then rolls up to
    # an oval cross section ahead of the separate snowplough.
    k = max(0, min(1,(t-4.87)/2.55))
    # Close the recessed cheek ahead of the lamp to round the cover.
    recess = f*(1-.755*k)
    arc = [(0,base), (w*(.90-.54*k),base),
           (w*(.973-.307*k),base+.26*(rim-base)),
           (w*(.997-.156*k),rim), (w,chine),
           (w*(1-.108*recess),chine+.51*(brow-chine)),
           (w*(1-.085*recess),brow)]
    b = min(1,t/4.15)
    for (x,y),(u,v) in zip(aft,fore):
        arc.append((w*(x/1.42*(1-b)+u*b),
                    brow+span*((y-2.883)/.733*(1-b)+v*b)))
    return [(x,y,t) for x,y in arc]


def desk(key):
    # Coordinates relative to the end of the passenger compartment.
    return 3.14,0.


def _resample(rows):
    """Shape-preserving Hermite interpolation of the station table.

    Use distance along the shoulder rather than distance along the train.
    The last few millimetres of a retracting coupler fairing are nearly
    vertical in plan view, so z alone would give a badly pinched tip.
    """
    ds=[((q[0]-p[0])**2+(q[1]-p[1])**2+(q[-1]-p[-1])**2)**.5
        for p,q in zip(rows,rows[1:])]
    def slope(i,j):
        if i==0 or i==len(rows)-1:
            a=0 if i==0 else -2
            return (rows[a+1][j]-rows[a][j])/ds[0 if i==0 else -1]
        l=(rows[i][j]-rows[i-1][j])/ds[i-1]
        r=(rows[i+1][j]-rows[i][j])/ds[i]
        if l*r<=0:return 0
        u,v=2*ds[i]+ds[i-1],2*ds[i-1]+ds[i]
        return (u+v)/(u/l+v/r)
    for i,(p,q) in enumerate(zip(rows,rows[1:])):
        yield p
        if p[0]<.3 or (p[0]<1.1 and ds[i]<.36) or (4.3<p[0]<6.2 and ds[i]<.49):continue
        for f in ((1/3,2/3) if p[0]>7.5 else (.5,)):
            k=f*f*(3-2*f)
            yield tuple(a+(b-a)*k+ds[i]*f*(1-f)*(
                (1-f)*slope(i,j)-f*slope(i+1,j)) for j,(a,b) in enumerate(zip(p,q)))
    yield rows[-1]


class _Canopy:
    """Split the actual loft and its painted layers at the same glazing paths.

    The compound-curved windscreen is defined in plan; quarter lights and
    door vision panels use side elevation. Reusing the loft triangles for the
    panes preserves curvature, including where the pane meets the A-pillar.
    """
    def __init__(self,m,root,s,screen,quarter,port):
        from aperture import planes
        self.m,self.root,self.s=m,root,s
        self.windows=[]
        self.seals={}
        for axis,poly in [(0,screen),(1,quarter),(1,port)]:
            self.windows.append((axis,planes(poly),min(x for x,y in poly),
                max(x for x,y in poly),min(y for x,y in poly),max(y for x,y in poly)))
        self.lip=max(t for t,x in screen)

    @staticmethod
    def inward(p):
        x,y,z=p
        return (x*.987,2+(y-2)*.981,z)

    def reveal(self):
        # Cancel interior edges in the triangulated panes. Join just the
        # actual cut boundaries to the inset cabin liner with rubber seals.
        for a,b in self.seals.values():
            if max(abs(a[0]),abs(b[0]))<1e-6:continue
            i,j=self.inward(a),self.inward(b)
            self.m.face([a,b,j,i],'101820','body')
            self.m.face([i,j,b,a],'25303e','interior')

    def panel(self,points,c,g='body',normal=None,shell=False):
        from aperture import split
        m,s,root=self.m,self.s,self.root
        pts=list(points)
        z0=min(p[2] for p in pts)-root
        if z0>self.lip+.25 or max(p[1] for p in pts)<.93:
            return m.face(pts,c,g,normal)
        z1=max(p[2] for p in pts)-root
        inward=self.inward
        def opaque(poly):
            m.face(poly,c,g,normal)
            if shell and max(p[1] for p in poly)>.946:
                # Double skin, with a graphite surround to suppress reflections.
                m.face([inward(p) for p in poly[::-1]],'364453','interior')
        projected=[]
        for axis,edges,l,r,b,t in self.windows:
            if z0>=r or z1<=l: continue
            if axis==0 and max(p[1] for p in pts)<2.18:continue
            if axis==1 and max(abs(p[0]) for p in pts)<.86:continue
            val=[abs(p[axis]) for p in pts]
            if min(val)>=t or max(val)<=b:continue
            projected.append((axis,edges))
        if not projected:
            return opaque(pts)
        for i in range(1,len(pts)-1):
            remaining=[[pts[0],pts[i],pts[i+1]]]
            for axis,edges in projected:
                keep=[]
                for tri in remaining:
                    out,pane=split([(p[2]-root,abs(p[axis]),*p) for p in tri],edges)
                    keep.extend([[p[2:] for p in piece] for piece in out if len(piece)>2])
                    if shell and len(pane)>2:
                        glas=[p[2:] for p in pane]
                        for a,b in zip(glas,glas[1:]+glas[:1]):
                            key=tuple(sorted(tuple(round(v,6) for v in p) for p in (a,b)))
                            if key in self.seals:del self.seals[key]
                            else:self.seals[key]=a,b
                        m.face(glas,'203c545c' if axis==0 else '23445867','glass')
                        m.face([inward(p) for p in glas[::-1]],'7c9dac1e','glass')
                remaining=keep
            for poly in remaining:opaque(poly)


def _fit_cab(m,root,center,bottom,span):
    """Insulated service doors, recessed lighting and a padded demister shelf."""
    a,b=root+center+.25,root+bottom
    m.box(-.818,1.404,a,.818,1.748,b,'272e39','interior')
    m.box(-.727,1.021,b-.057,.727,2.195,b+.003,'263142','interior')
    # Central overhead lighting is recessed into an ivory service shroud.
    m.box(-.653,3.311,root+.025,.653,3.435,root+1.935,'9ca8b4','interior')
    for s in (-1,1):
        for z in (.388,1.23):
            m.box(s*1.342,1.004,root+z-.016,s*1.383,3.063,root+z+.016,'566370','interior')
        for y in (1.06,1.89,2.906):
            m.box(s*1.355,y,root+.396,s*1.392,y+.027,root+1.218,'465969','interior')
        m.rod((s*1.292,1.285,root+1.161),(s*1.292,1.801,root+1.161),.018,
              'adb9c2@metal','interior',10)
        for y in (1.29,1.8):
            m.rod((s*1.292,y,root+1.161),(s*1.411,y,root+1.161),.02,'697987','interior',9)
        for j in range(5):
            m.box(s*1.355,1.212+j*.051,root+.51,s*1.398,1.237+j*.051,root+.974,'48535f','interior')
        m.box(s*.27,3.278,root+.19,s*.39,3.318,root+1.825,'606d78','interior')
        m.box(s*.288,3.269,root+.24,s*.373,3.279,root+1.797,'eaf9ff','light')
        # Folded leather anti-glare pad on a stepped alloy subframe.
        m.face([(0,1.755,a),(s*.827,1.755,a),(s*span,2.182,b),(0,2.182,b)],
               '29323c@leather','interior',(0,1,-.3))
        for j in range(5):
            f=.825+.029*j
            y=1.755+(2.182-1.755)*f+.003
            z=a+(b-a)*f
            m.box(s*.067,y,z,s*.49,y+.008,z+.018,'101a23','interior')
        m.rod((0,2.185,b),(s*span,2.185,b),.023,'1d2734','interior',9)
        # The demister rail follows the rolled edge of the binnacle.
        # Each end flares down into a low access panel beside the desk.
        def rail(k):
            z=a+(b-a)*k
            x=.827+(span-.827)*k
            y=1.755+.427*k
            return [(s*(x+d),h,z) for d,h in
                    [(0,y),(.012,y+.019),(.037,y+.025),(.052,y+.011),
                     (.061,y-.015),(.068,1.697),(.282,1.682),(.316,1.658),(.343,1.376)]]
        r,t=rail(0),rail(1)
        for l,c in enumerate(['0b151e','627584','546674','324456','283341','202938','394958','293747']):
            m.face([r[l],r[l+1],t[l+1],t[l]],c,'interior',(-.31*s,1,0))
        m.face([*r,(s*.827,1.376,a)],'303f4e','interior',(0,0,-1))
        for z in (a+.21,a+.55):
            m.disc((s*.947,1.7,z),(0,1,.2),.017,'718894','interior',8)
        for l in range(6):
            z=a+.77+.051*l
            k=(z-a)/(b-a)
            x=.827+(span-.827)*k
            m.box(s*(x+.099),1.686,z,s*(x+.245),1.703,z+.018,'0c1827','interior')
        # A closed lining under the windscreen lip on both sides of the
        # shelf, following the tapered cowl before the outer skin rolls in.
        surround=[(.675,1.04),(1.158,1.1),(1.112,1.863),(.939,2.104),
                  (.803,2.225),(.675,2.219)]
        m.face([(s*x,y,b-.102) for x,y in surround],'2e3a48','interior',(0,0,-1))
        # Quarter-window latch.
        m.rod((s*1.335,1.952,root+1.453),(s*1.335,1.952,root+1.757),.022,
              '5b6d7e','interior',8)


def _clip(poly,axis,offset,slope=0,direction=1):
    """Clip in side or plan view while retaining exact 3D shell positions."""
    out = []
    if poly:
        a = poly[-1]
        da = direction*(a[axis]-offset-slope*a[2])
        for b in poly:
            db = direction*(b[axis]-offset-slope*b[2])
            if (da<0)!=(db<0):
                out.append(add(a,mul(sub(b,a),da/(da-db))))
            if db>=0: out.append(b)
            a,da = b,db
    return out


def front(m,root,end):
    assert abs(end-root-NOSE)<.001
    _fit_cab(m,root,desk(None)[0],4.91,.714)
    stations=list(_resample(SECTIONS))
    grid = [_section(spec) for spec in stations]
    seal_index=next(i for i,row in enumerate(stations) if row[0]==7.42)
    port=[(.591,2.103),(.65,2.041),(.99,2.041),(1.049,2.103),
          (1.049,2.7),(.99,2.767),(.65,2.767),(.591,2.7)]
    quarter=[(1.939,2.811),(2.082,2.783),(2.72,2.683),(2.954,2.654),
             (3.17,2.674),(3.325,2.713),(3.147,2.795),
             (2.66,2.967),(2.368,3.025),(2.169,3.002),(1.939,2.854)]
    def sweep(rows):
        return [(z+.49*max(0,min(1,(z-3.12)/1.275)),a,b) for z,a,b in rows]
    screen=[(2.337,0),(2.337,.144),(2.37,.45),(2.453,.665),(2.593,.769),
            (2.759,.768),(3.36,.702),(4.397,.57),(4.772,.518),
            (4.872,.451),(4.902,.319),(4.912,0)]
    for sign in (-1,1):
        cab=_Canopy(m,root,sign,screen,quarter,port)
        def world(p):
            return (sign*p[0], p[1], root+p[2])

        for i,(a,b) in enumerate(zip(grid,grid[1:])):
            for j in range(len(a)-1):
                shade = ['4a5460','818f9e','aebac5','83b0eb',
                         '80afe7','86b6f2',BLUE,BLUE,BLUE,BLUE,
                         '97c2f8','9ac5fb','9dc7fb','a1c9fa'][j]
                if j in (4,5) and stations[i][0]<1.82: shade = BLUE
                if j<3 and stations[i][0]>=5.66:
                    shade = ['678ab8','759ed2','7ba9e2'][j]
                q = [world(v) for v in (a[j],a[j+1],b[j+1],b[j])]
                cab.panel(q if sign>0 else (q[0],q[3],q[2],q[1]),shade,shell=True)

        # Sample the same two triangles as the shell. Side artwork is drawn
        # in (distance,height), windscreen artwork in (distance,half-width).
        def surface(t,v,lift=0,side=False):
            i = next(i for i,spec in enumerate(stations[1:]) if spec[0]>=t)
            a,b = grid[i:i+2]
            f = (t-a[0][2])/(b[0][2]-a[0][2])
            axis = int(side)
            start = 3 if side else 6
            for j in range(start,14):
                u = a[j][axis]*(1-f)+b[j][axis]*f
                h = a[j+1][axis]*(1-f)+b[j+1][axis]*f
                if min(u,h)-1e-8<=v<=max(u,h)+1e-8:
                    d = a[j][axis]*(1-f)+b[j+1][axis]*f
                    if min(u,d)<=v<=max(u,d) and d!=u:
                        l,r,p = (v-u)/(d-u)*f,1-f,a[j]
                        pt = add(mul(p,r),add(mul(b[j],f-l),mul(b[j+1],l)))
                    else:
                        l = (v-d)/(h-d)*(1-f) if h!=d else 0
                        pt = add(mul(b[j+1],f),add(mul(a[j],1-f-l),mul(a[j+1],l)))
                    return world(add(pt,(lift,0,0) if side else (0,lift,0)))
            raise ValueError((t,v,side))

        def paint(rows,c,lift=.012,side=False,g='body'):
            # Cut each marking at every intersected facet. This keeps even
            # the fine lamp and wiper details flush on the compound curves.
            if c in ('e22438','647481','0c1621'):rows=sweep(rows)
            axis = int(side)
            offset = (lift,0,0) if side else (0,lift,0)
            for (z1,a1,b1),(z2,a2,b2) in zip(rows,rows[1:]):
                lo,hi = (a2-a1)/(z2-z1), (b2-b1)/(z2-z1)
                for a,b in zip(grid,grid[1:]):
                    if a[0][2]>=z2 or b[0][2]<=z1: continue
                    for j in range(3 if side else 6,14):
                        q = (a[j],a[j+1],b[j+1],b[j])
                        if (min(p[axis] for p in q)>=max(b1,b2) or
                            max(p[axis] for p in q)<=min(a1,a2)): continue
                        for tri in (q[:3],(q[0],q[2],q[3])):
                            pts = _clip(_clip(tri,2,z1),2,z2,direction=-1)
                            pts = _clip(pts,axis,a1-z1*lo,lo)
                            pts = _clip(pts,axis,b1-z1*hi,hi,-1)
                            if len(pts)>2:
                                verts = [world(add(p,offset)) for p in pts]
                                cab.panel(verts if sign>0 else verts[::-1],c,g)

        # Side ribbon, lance-shaped cut-out and separate high side light.
        paint([(0,1.827,2.883),(1.17,1.827,2.883),(1.82,1.864,2.712),
               (2.35,1.918,2.46),(2.85,1.983,2.234),(3.36,2.014,2.038)],
              DARK,.008,True)
        paint([(0,1.605,1.753),(1.17,1.605,1.753),(1.82,1.635,1.782),
               (2.35,1.697,1.834),(2.85,1.764,1.880),(3.36,1.815,1.916),
               (3.61,1.826,1.978)],RED,.012,True)
        paint([(3.61,1.826,2.228),(3.86,1.832,2.138),(4.36,1.833,2.009),
               (4.87,1.820,1.914),(5.28,1.804,1.805)],RED,.012,True)
        paint([(1.45,2.879,2.880),(1.82,2.782,2.828),(2.35,2.547,2.661),
               (2.85,2.326,2.491),(3.36,2.097,2.319),(3.61,1.978,2.228)],RED,.012,True)
        def side_pane(rows,c,h):
            paint([(z-.19,lo-.109,hi-.109) for z,lo,hi in rows],c,h,True)
        side_pane([(2.03,2.889,2.923),(2.16,2.876,3.039),(2.35,2.838,3.158),
               (2.54,2.8,3.198),(2.85,2.737,3.136),(3.14,2.68,3.027),
               (3.36,2.731,2.938),(3.59,2.8,2.82)],'101b26',.009)
        # Plug service door. Narrow rain hood, gasket, high pane and step.
        for k in range(2):
            z=root+.417
            y=1.426+k*1.24
            m.rod((1.433*sign,y,z),(1.433*sign,y+.101,z),.018,'94a2b2@metal',n=8)
            for v in (0,.101):m.disc((1.446*sign,y+v,z),(sign,0,0),.012,'4d6276',n=7)
        for p in (.37,1.253):
            m.box(sign*1.416,1.077,root+p,sign*1.438,3.027,root+p+.019,'41536d')
        for h in (1.077,3.009):
            m.box(sign*1.414,h,root+.37,sign*1.436,h+.019,root+1.27,'41536d')
        m.box(sign*1.411,3.047,root+.311,sign*1.449,3.082,root+1.33,'779bc3')
        m.box(sign*1.417,1.432,root+.454,sign*1.461,1.475,root+.625,'73889d')
        m.box(sign*1.426,1.009,root+.57,sign*1.441,1.06,root+1.059,'263746')
        paint([(.552,2.079,2.705),(.64,2.003,2.793),(.998,2.003,2.793),
               (1.087,2.079,2.705)],'0b141f',.016,True)
        m.label([(sign*1.425,y,root+2.574-sign*x) for x,y in
                 ((-.517,1.405),(-.517,1.258),(.517,1.258),(.517,1.405))],
                'CR300AF-2004','102038',BLUE,font='din')
        m.box(sign*1.417,1.008,root+1.772,sign*1.427,1.064,root+1.935,'37485d')

        # Wraparound black nose mask and red U encircling the windscreen.
        paint([(.72,0,.542),(1.17,0,.944),(1.82,0,1.053),(2.85,0,1.041),(3.36,0,1.023),
               (3.86,0,1.098),(4.36,0,1.026),(4.87,0,.942),(5.28,0,.861),
               (5.66,0,.777),(5.91,0,.716),(6.09,0,.65),(6.201,0,.559),
               (6.252,0,.308),(6.278,0,0)],'182131',.009)
        paint([(1.17,.889,.897),(1.82,.956,1.002),(2.35,.939,.994),
               (2.85,.893,.954),(3.36,.834,.896),(3.86,.753,.819),
               (4.36,.686,.75),(4.55,.642,.716),(4.68,.51,.661),
               (4.742,0,.612),(4.792,0,.498),(4.865,0,0)],'e22438',.016)
        paint([(2.218,0,.148),(2.256,0,.51),(2.347,0,.704),(2.53,0,.838),
               (2.739,0,.842),(3.36,0,.746),(4.3,0,.608),(4.447,0,.555),
               (4.525,0,.462),(4.563,0,0)],'647481',.019)
        paint([(2.268,0,.16),(2.316,0,.493),(2.408,0,.699),(2.546,0,.798),
               (2.747,0,.797),(3.36,0,.702),(4.31,0,.564),(4.439,0,.489),
               (4.487,0,0)],'0c1621',.024)
        cab.reveal()

        # Dual high-beam unit atop the windshield.
        paint([(1.504,0,.162),(1.768,0,.23),(2.031,0,.238),
               (2.079,0,.187)],'0a131e',.036)
        paint([(1.759,0,.166),(1.837,0,.202),(2.008,0,.197)],'5e6871',.052)
        paint([(1.833,.028,.152),(1.986,.028,.159)],'fff8d6',.067,g='headlight')
        m.box(.014*sign,3.547,root+1.942,.176*sign,3.616,root+2.039,'535f6e')
        m.box(.031*sign,3.561,root+2.039,.157*sign,3.604,root+2.045,'fff7d8','headlight')

        # The tapered lamp clusters are much higher on the production cab
        # than on the prototype. Each contains two lenses and a forked LED.
        lamp = [(4.26,1.006,1.026),(4.445,.88,.984),(4.665,.799,.956),
                (4.87,.755,.918),(5.28,.692,.838),(5.66,.648,.757),
                (5.905,.615,.673),(5.98,.608,.617)]
        paint(lamp,'080f17',.019)
        paint([(4.445,.894,.964),(4.665,.812,.936),(4.87,.772,.9),
               (5.28,.702,.825),(5.66,.661,.734),(5.83,.641,.674)],
              '344351',.024)
        strip = [(4.296,.995,1.013),(4.445,.861,.912),(4.665,.783,.816),
                 (4.87,.744,.772),(5.28,.681,.704),(5.66,.631,.656),
                 (5.911,.6,.619)]
        fork = [(4.931,.79,.901),(4.949,.75,.91),(5.002,.727,.894),(5.035,.74,.788)]
        for shape in (strip,fork):
            paint(shape,'a45961',.032)
            paint(shape,'f1faff',.039,g='headlight')
            paint(shape,'ff2237',.045,g='taillight')
        for z,x in ((4.745,.868),(5.272,.763)):
            for d,r,c,l,g in ((.186,.064,'6c8092',.031,'body'),
                              (.164,.059,'acb6c1',.034,'body'),
                              (.147,.054,'1c2b39',.037,'body'),
                              (.114,.043,'fff6ce',.044,'headlight')):
                rows = []
                for a in range(11):
                    t = z-d*cos(tau*a/20)
                    mid = x-.165*(t-z)
                    rows.append((t,mid-r*sin(tau*a/20),mid+r*sin(tau*a/20)))
                paint(rows,c,l,g=g)
        for j in range(4):
            t,x = 5.47+.078*j,.734-.014*j
            paint([(t,x-.038,x+.036),(t+.029,x-.041,x+.03)],'97a4af',.034)

        # Bronze rail emblem on the black centre panel.
        brass = 'ce833e'
        for j in range(10):
            q=[]
            for k,r in ((j,1),(j+1,1),(j+1,.745),(j,.745)):
                angle = k*tau*.432/10
                q.append(surface(5.724-r*.312*cos(angle),.182*r*sin(angle),.025))
            m.face(q,brass,normal=(0,1,.3))
        for t,a,T,b in ((5.274,.082,5.338,.082),(5.338,.031,5.544,.031),
                        (5.544,.033,5.623,.074)):
            m.face([surface(z+.375,x,.024) for z,x in ((t,0),(t,a),(T,b),(T,0))],
                   brass,normal=(0,1,.3))

        # A broad, low blade below the fairing, swept back at both ends.
        blade = []
        for t,w,y in ((5.22,1.199,.772),(5.54,1.185,.615),(6.46,1.053,.622),
                      (7.15,.776,.631),(7.55,.408,.655),(7.66,0,.669)):
            blade.append([world((w*u,h,t)) for u,h in
                          ((0,.285),(.984,.285),(1,.32),(.95,.410),(.89,y),(0,y))])
        for a,b in zip(blade,blade[1:]):
            for j,c in enumerate(('394654','596978','8494a3','566776','3e4b56')):
                m.face([a[j],a[j+1],b[j+1],b[j]],c,normal=(sign,j-2,.4))
        m.face(blade[0],'3c4853',normal=(0,0,-1))

        # Faceted seal around the split automatic coupler cover.
        def seal(p):
            return world(add(p,mul(unit((p[0],p[1]-1.105,p[2]-6.6)),.006)))
        for p,q in zip(grid[seal_index],grid[seal_index][1:]):
            m.rod(seal(p),seal(q),.009,'516a80',n=4)
        if sign==1:
            curve = [row[-1] for row in grid[seal_index:]]+[row[0] for row in grid[-2:seal_index-1:-1]]
            for p,q in zip(curve,curve[1:]):
                m.face([(x,y,min(end,root+z+.004)) for x,y,z in
                        ((-.008,p[1],p[2]),(.008,p[1],p[2]),(.008,q[1],q[2]),(-.008,q[1],q[2]))],
                       '526981',normal=(0,0,1))
            # Single pantograph wiper, stowed diagonally towards the right.
            hub = surface(4.953,.148,.072)
            m.rod(surface(4.953,.148,.012),hub,.064,'111923')
            m.rod(hub,surface(4.953,.148,.096),.031,'6b7984',n=11)
            for dx in (0,.04):
                row = [surface(t,x+dx,.076) for t,x in
                       ((4.953,.126),(4.51,.306),(4.116,.383))]
                for a,b in zip(row,row[1:]): m.rod(a,b,.014,'0e161e',n=5)
            row = [surface(t,x,.074) for t,x in
                   ((3.184,.531),(3.56,.485),(4.116,.419),(4.45,.378),(4.713,.346))]
            for a,b in zip(row,row[1:]): m.rod(a,b,.019,'0a141d',n=8)
            m.rod(surface(4.116,.411,.066),surface(4.116,.411,.098),.031,'4d5964',n=9)
            for t,x in ((3.56,.485),(4.45,.378)):
                m.rod(surface(t,x,.024),surface(t,x,.078),.012,'2c3841',n=7)
