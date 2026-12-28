"""CRH380D. The side glass and light clusters share one swept black recess."""
from bisect import bisect_right
from math import cos, sin, pi, copysign
from mesh import add, mul, unit
from coaches import SIL, BAND

NOSE = 7.85
BLUE = '174b94'
BANDS = [(1.355,SIL),(1.465,BLUE),(1.803,SIL),(2.883,BAND),(3.09,SIL)]
MASK = '151f29'
TRIM = '72869a'

# Distance from saloon bulkhead, half beam, underside, blue line bottom and top,
# X/Y of the two edges of the black wing, roof crown. The cab is almost full
# width at the lamp housings. The rounded coupling doors pull in much faster.
SECTIONS = [
    (0,   1.420,.388,1.355,1.465,1.420,2.883,1.420,3.090,3.616),
    (.32, 1.420,.388,1.355,1.465,1.420,2.59, 1.419,3.09, 3.616),
    (.73, 1.420,.389,1.355,1.465,1.420,2.23, 1.407,3.049,3.613),
    (1.05,1.420,.436,1.355,1.465,1.420,2.304,1.372,3.106,3.602),
    (1.4, 1.420,.699,1.355,1.465,1.420,2.397,1.322,3.16, 3.574),
    (1.91,1.420,.706,1.354,1.464,1.416,2.462,1.249,3.136,3.494),
    (2.28,1.420,.706,1.344,1.454,1.410,2.457,1.203,3.06, 3.392),
    (2.68,1.420,.706,1.318,1.428,1.394,2.412,1.151,2.948,3.266),
    (3.13,1.418,.706,1.268,1.375,1.368,2.341,1.100,2.801,3.109),
    (3.59,1.414,.706,1.215,1.316,1.334,2.248,1.042,2.644,2.937),
    (4.04,1.402,.706,1.165,1.259,1.293,2.138, .976,2.48, 2.758),
    (4.44,1.383,.704,1.123,1.208,1.236,2.035, .906,2.334,2.596),
    (4.76,1.360,.573,1.09, 1.165,1.177,1.945, .847,2.214,2.462),
    (5.13,1.325,.382,1.056,1.114,1.087,1.843, .777,2.076,2.304),
    (5.5, 1.276,.321,1.026,1.065, .968,1.747, .700,1.931,2.146),
    (5.72,1.240,.313,1.009,1.036, .876,1.703, .648,1.850,2.050),
    (5.95,1.196,.306,.993, 1.006, .760,1.659, .597,1.766,1.947),
    (6.16,1.148,.305,.98,  .981,  .574,1.675, .548,1.682,1.852),
    (6.42,1.079,.317,.975, .978,  .658,1.49,  .510,1.581,1.73),
    (6.68, .997,.349,.972, .976,  .665,1.341, .484,1.444,1.602),
    (6.93, .915,.382,.975, .98,   .649,1.262, .467,1.374,1.488),
    (7.2,  .837,.422,.974, .98,   .611,1.191, .430,1.295,1.363),
    (7.43, .742,.463,.963, .97,   .586,1.112, .443,1.205,1.253),
    (7.62, .610,.506,.956, .96,   .482,1.048, .343,1.108,1.158),
    (7.75, .456,.566,.934, .94,   .352, .983, .235,1.024,1.061),
    (7.82, .258,.669,.886, .89,   .218, .912, .160, .936, .974),
    (7.844,.045,.807,.836, .837,  .036, .848, .025, .852, .857)]
DIST = [p[0] for p in SECTIONS]

def _section(d,w,b,lo,hi,x,y,u,v,h):
    j = min(1,max(0,(d-4.44)/2.49))
    depth = lo-b
    # The chamfer disappears as the two fairing leaves round off at the tip.
    chine = min(.91,b+.76*depth)
    chine += j*(b+.49*depth-chine)
    shoulder = [(0,b),(w*(.80-.37*j),b),(w*(.94-.18*j),b+.10*depth),
                (w*(.973-.087*j),b+.25*depth),(w*(1-.036*j),chine),
                (w,lo),(w,hi),(.72*w+.28*x,(y+hi)*.5),(x,y),(u,v)]
    if d>=5.95:
        shoulder[7]=(shoulder[7][0]+(d-5.95)*.25,shoulder[7][1])
    if d <= .73:
        shoulder[7]=(w,1.803+(d/.73)*.391)
    if d == 0:
        return shoulder + [(1.417,3.175),(1.38,3.322),(1.281,3.454),
                           (1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
    # Pinch the dark canopy within its metallic reveal. Parameterize all
    # subsequent arcs from the reveal edge to keep the shoulder continuous.
    a = .055 if d>=2.68 else .025
    edge = {.32:.046,.73:.066,1.05:.59,1.4:.315,1.91:.208,
            5.5:.243,5.72:.357,5.95:.406}.get(d,.178)
    curve = [a] + [edge+(1-edge)*q for q in (0,.115,.269,.462,.706,1)]
    # A near-rectangular cross section at the coupling covers.
    if d>=6.42:
        profile=[]
        center=(h+b)*.5-.14*max(0,(7.75-d)/1.33)
        for t in (0,.38,.728,1.02,1.28,1.48,1.68,1.88,2.07,2.24,
                  2.385,2.513,2.64,2.765,2.89,3.015,pi):
            width=w*sin(t)**(.84 if t>1.5 else .75)
            y=center-copysign(abs(cos(t))**.84,cos(t))*(h-center if t>1.57 else center-b)
            fillet=max(0,(7.4-d)/.98)*min(1,max(0,(len(profile)-6)/4))
            profile.append((width*(1-.24*fillet),y))
        return profile
    return shoulder+[(u*(1-t), v+(h-v)*(1-(1-t)**2.20)) for t in curve]

def _refine(stations,rings,extras=()):
    """Shape-preserving longitudinal Hermite loft for both 380-series bodies."""
    def slope(t,i,axis,j):
        def sec(k):
            return (rings[k+1][j][axis]-rings[k][j][axis])/(t[k+1]-t[k])
        if i==0:return sec(0)
        if i==len(t)-1:return sec(i-1)
        a,b=sec(i-1),sec(i)
        if a*b<=0:return 0.
        f=(t[i]-t[i-1])/(t[i+1]-t[i-1])
        return 3*a*b/((1+f)*a+(2-f)*b)
    slopes=[[[slope(stations,i,k,j) for k in range(3)] for j in range(len(r))] for i,r in enumerate(rings)]
    x=[];g=[]
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        steps=2 if b-a>.12 else 1
        for z in sorted({a+(b-a)*j/steps for j in range(steps)}|{z for z in extras if a<z<b}):
            x.append(z)
            t=(z-a)/(b-a)
            f=t*t*(3-2*t)
            g.append([tuple(p*(1-f)+q*f+(b-a)*t*(1-t)*((1-t)*slopes[i][j][k]-t*slopes[i+1][j][k])
                        for k,(p,q) in enumerate(zip(A,B))) for j,(A,B) in enumerate(zip(rings[i],rings[i+1]))])
    return x+[stations[-1]],g+[rings[-1]]


class _Skin:
    """Trim the actual loft triangles in (longitudinal station, girth) space.
    Do not leave opaque shell or livery geometry behind any glazing. A/B
    pillars and inside surfaces share the outer windscreen's exact cut line.
    """
    def __init__(self,m,s,rows,limit,threshold):
        from aperture import planes
        self.m=m
        self.s=s
        self.limit=limit
        self.threshold=threshold
        self.layers=[]
        for color,strip in rows:
            p=[(z,a) for z,a,b in strip]+[(z,b) for z,a,b in reversed(strip)]
            self.layers.append((min(v[0] for v in p),max(v[0] for v in p),
                        min(v[1] for v in p),max(v[1] for v in p),planes(p),color))
    def panel(self,a,b,j,q,base):
        from aperture import split
        layers=[(cut,c) for x,X,y,Y,cut,c in self.layers if x<b and a<X and j<Y and y<j+1]
        def draw(ps,c):
            points=[p[2:] for p in ps]
            if self.s<0:points.reverse()
            if c=='glass':
                solar=a<self.threshold and j>10
                self.m.face(points,'18334e9c' if solar else '193c5260','glass')
                self.m.face([(x*.997,y-.004,z-.003) for x,y,z in reversed(points)],
                            '36567847' if solar else '7facc323','glass')
            else:
                self.m.face(points,c)
                if a<self.limit and j>=6:
                    coat='222d39' if j>=9 and a>self.threshold-.091 or c in ('101821','111c24',MASK,TRIM) else (
                        '364456' if j<8 else 'c9d1d7' if j<11 else '455261')
                    self.m.face([(x*.997,y-.004,z-.003) for x,y,z in reversed(points)],
                                coat,'interior')
        poly=[(x,y)+v for (x,y),v in zip(((a,j),(a,j+1),(b,j+1),(b,j)),q)]
        if not layers:
            draw(poly,base)
            return
        for tri in [poly[:3],[poly[0],*poly[2:]]]:
            parts=[tri]
            for edges,c in layers:
                todo=[]
                for p in parts:
                    outside,inside=split(p,edges)
                    if len(inside)>=3:draw(inside,c)
                    todo.extend(q for q in outside if len(q)>=3)
                parts=todo
            for p in parts:draw(p,base)


def _liner(m,r,z,front,w):
    # Glare shield and demister plenum follow the sill towards the windscreen.
    I='interior'
    for s in (-1,1):
        a=r+z+.245
        b=r+front
        m.face([(0,1.718,a),(s*1.154,1.718,a),(s*w,2.054,b),(0,2.054,b)],
               '282828@leather',I,(0,1,0))
        m.face([(s*1.154,1.718,a),(s*1.224,1.354,a),(s*w,1.363,b),(s*w,2.054,b)],
               '253242',I,(-s,0,0))
        m.box(.84*s,.992,r+.026,1.32*s,1.706,a,'374555',I)
        m.box(.842*s,1.704,r+.026,1.32*s,1.718,a,'596574',I)
        m.rod((s*1.188,1.734,r+.145),(s*1.188,1.734,a-.04),.018,'a7acb0@metal',I,9)
        # A raised black surround and five vanes over the plenum.
        for x in (.119,.73):
            m.rod((s*x,1.944,a+(b-a)*.656),(s*x,2.,a+(b-a)*.826),.009,'4a5660',I,7)
        for n in range(5):
            u=.68+.028*n
            y=1.718+.336*u+.003
            m.box(s*.138,y,a+(b-a)*u,s*.709,y+.006,a+(b-a)*u+.017,'0f161e',I)
        for x in (.24,.54):
            m.rod((s*x,3.295,r+.289),(s*x,3.295,r+.878),.016,'627381',I,7)
        m.box(s*.705,3.258,r+.21,s*1.069,3.365,r+1.02,'334353',I)
        m.box(s*.774,3.248,r+.247,s*.988,3.261,r+.984,'f9f3cc','light')
        m.box(s*.635,3.255,r+.189,s*.694,3.314,r+1.088,'b8c2ca',I)
        # Recessed auxiliary switch bank on the elbow ledge.
        m.box(s*.882,1.716,a-.604,s*1.091,1.738,a-.193,'1c2731',I)
        for i,col in enumerate(('458488','43638b','e5a533','bcd4dc')):
            oz=a-.547+i*.09
            m.box(s*.912,1.735,oz,s*.978,1.756,oz+.049,'475663',I)
            m.box(s*.923,1.753,oz+.008,s*.967,1.761,oz+.037,col,I)
            m.box(s*1.019,1.736,oz,s*1.052,1.741,oz+.053,'879999',I)
    m.box(-1.11,3.302,r+.007,1.11,3.425,r+1.248,'a3afb7',I)
    m.box(-.48,3.243,r+.39,.48,3.312,r+.95,'3d4c5b',I)
    for i in range(8):
        m.box(-.39,3.238,r+.477+.049*i,.39,3.244,r+.499+.049*i,'1e2d40',I)


def desk(key):
    return 2.455,0.


def front(m,root,end):
    assert abs(end-root-NOSE)<.0001
    _liner(m,root,desk('crh380d')[0],4.48,.855)
    # Swept glass tapers towards the black wing. Its belt is lowered to give
    # a standing player sight of the route over the bonnet.
    canopy=[(2.337,12.307,16),(2.425,11.879,16),(2.698,11.71,16),
            (3.113,11.761,16),(3.736,12.015,16),(4.153,12.291,16),
            (4.418,12.872,16),(4.511,13.67,16),(4.53,14.59,16)]
    rim=[(2.242,12.191,16),(2.335,11.664,16),(2.678,11.45,16),
         (3.173,11.512,16),(3.827,11.787,16),(4.246,12.081,16),
         (4.498,12.697,16),(4.579,13.68,16),(4.607,14.71,16)]
    quarter=[(.875,8.431,8.826),(1.075,8.121,8.923),(1.42,8.07,8.94),
             (1.922,8.073,8.936),(2.381,8.121,8.896),(2.502,8.198,8.801)]
    for s in (-1,1):
        sections=[]
        for d,*args in SECTIONS:
            row=[]
            for i,(x,y) in enumerate(_section(d,*args)):
                # Round the leading edge of the two-tone canopy in plan view.
                q=max(0,min(1,(i-9)/6)) * max(0,1-abs(d-5.95)/.74)
                # Retain the blue bodyside stripes and the silver waist while
                # fairing the canopy into the two lamp housings.
                t=max(0.,min(1.,(i-7)/4))
                drop=.163*t*(1+cos(pi*min(1,abs(d-4.12)/1.88)))*.5
                row.append((s*x,y-.088*q-drop,root+d+.20*q))
            sections.append(row)
        dist,sections=_refine(DIST,sections)
        slab=_Skin(m,s,[('glass',canopy),('101821',rim),
             ('111c24',[(1.588,8,9),(1.649,8,9)]),('glass',quarter)],4.77,2.667)
        for d,e,A,B in zip(dist,dist[1:],sections,sections[1:]):
            colors = ['4b5661','626f79','929fa9','bdc6ce',SIL,BLUE,SIL,SIL,SIL,SIL,
                      'dce2e6','d7dfe3','cdd4da','bbc3cb','b2bbc3','a6b0b9']
            if d>=4.76:
                colors[:4]=['89959e','afb9bf','cdd5da','dae0e3']
            if d>=6.16:
                colors[5]=SIL
            if d<.73:
                colors[7]=BAND
            if 1.05<=d<6.16:
                colors[8]=MASK
            if .73<=d<6.16:
                colors[10:]=[TRIM]+[MASK if 1.05<=d<5.72 else TRIM]*5
            if d>=6.16:
                colors[10:]=['e2e7e9']*6
            for i,c in enumerate(colors):
                q=[A[i],A[i+1],B[i+1],B[i]]
                slab.panel(d,e,i,q,c)
        m.face(sections[-1],SIL,normal=(0,0,1))

        # Interpolate on the same diagonal as the shell so borders also fit
        # where two adjacent profiles have different slopes.
        def pt(d,j,lift=.012):
            i=min(len(dist)-2,bisect_right(dist,d)-1)
            r=(d-dist[i])/(dist[i+1]-dist[i])
            k=min(15,int(j))
            t=j-k
            a,b=sections[i:i+2]
            p=add(mul(a[k],1-max(r,t)),mul(b[k+1],min(r,t)))
            p=add(p,mul(a[k+1] if t>r else b[k],abs(t-r)))
            side=min(1,max(0,(16-j)/6))
            up=min(1,max(-.95,(j-6.7)/4.3))
            return add(p,mul(unit((s*side,up,max(0,(d-2)*.158))),lift))

        def paint(rows,col,lift=.012,group='body',n=1):
            def pick(row,t):
                d,j,k=row
                return pt(d,j+(k-j)*t,lift)
            for a,b in zip(rows,rows[1:]):
                for i in range(n):
                    m.face([pick(row,t/n) for row,t in [(a,i),(a,i+1),(b,i+1),(b,i)]],
                           col,group,(s,.7,.5))

        # Tapered glazing behind the driving position, with a window post.
        paint([(.37,8.69,8.77),(.73,8.41,8.934),(1.05,8,9)],MASK)
        # Thin bead delineates the inside edge of the lateral window post.
        paint([(1.599,8.02,8.981),(1.613,8.02,8.981)],'364450',.009)
        for z in (1.597,1.641):
            m.rod(pt(z,8.08,-.024),pt(z,8.926,-.024),.009,'617589','interior',7)
        # Paired wiper arms and a slim blade on each half of the windscreen.
        def stroke(points,r,c,lift=.062):
            for a,b in zip(points,points[1:]):
                m.rod(pt(*a,lift),pt(*b,lift),r,c,n=5)
        stroke([(4.62,15.37),(4.184,14.31),(3.819,13.626)],.015,'121a22',.034)
        stroke([(4.62,15.16),(4.162,14.12),(3.828,13.646)],.009,'3e4f5f',.029)
        stroke([(4.313,14.41),(3.819,13.626),(3.349,12.993),(2.855,12.492)],.013,'090f16',.052)
        for d,j,r in [(4.623,15.37,.057),(3.818,13.62,.026)]:
            m.rod(pt(d,j,.008),pt(d,j,.057),r,'151b24',n=9)
            m.disc(pt(d,j,.059),(0,1,.4),r*.47,'6c808d',n=9)
        # High beam above the windscreen, lower projector and marker array.
        paint([(1.56,14.204,16),(1.63,13.532,16),(1.91,13.662,16),(2.032,13.95,16)],'080f15',.02,n=3)
        high=[(1.64,14.133,15.91),(1.71,13.903,15.91),(1.91,14.003,15.91),(1.962,14.196,15.91)]
        paint(high,'758a95',.032,n=3)
        paint(high,'fff5db',.045,'headlight',n=3)
        projector=[(3.688,8.201,8.263),(3.917,8.107,8.756),(4.04,8.091,8.852),
                   (4.44,8.114,8.851),(4.639,8.117,8.844)]
        paint(projector,'758b99',.016,n=2)
        paint([(3.969,8.553,8.66),(4.106,8.676,8.76),(4.548,8.674,8.726)],'afc1ca',.029)
        focus=unit((s*.67,.65,.53))
        for h,r,c,g in [(.042,.102,'263643','body'),(.047,.083,'bccdd3','body'),
                        (.054,.067,'476372','body'),(.063,.062,'fffbdc','headlight')]:
            m.disc(pt(4.059,8.422,h),focus,r,c,g,n=18)
        for n in range(8):
            a=.11+n*.043
            paint([(3.961+a,8.203,8.227),(3.983+a,8.207,8.232)],'f0faff',.036,'headlight')
        for n in range(4):
            t=pi*.5*n
            m.disc(pt(4.06+.134*cos(t),8.414+.23*sin(t),.042),focus,.013,'7b95aa',n=7)
        bar=[(4.827,8.117,8.858),(5.13,8.145,8.84),(5.482,8.435,8.781)]
        paint(bar,'657682',.013)
        for i in range(6):
            d=4.841+i*.102
            def segment(z):
                return (z,8.195+max(0,z-5.13)*.93,8.756)
            for group,c in [('headlight','e5f7ff'),('taillight','ff283e')]:
                paint([segment(d),segment(d+.072)],c,.024,group)
        for j in (8.25,8.47,8.69):
            paint([(5.53,j,j+.078),(5.72,j,j+.075),(5.954,j,j+.063)],'3a4954')
        # Maintenance hatch, fasteners and side type number.
        def seam(path,r,col):
            # A continuous fine line with welded segment ends.
            prev=None
            for i,point in enumerate(path):
                a=pt(*path[max(i-1,0)],.005)
                b=pt(*path[min(i+1,len(path)-1)],.005)
                p=pt(*point,.005)
                ring=m._ring(p,tuple(v-u for u,v in zip(a,b)),r,5)
                if prev:
                    for j in range(5):
                        m.face([prev[j-1],prev[j],ring[j],ring[j-1]],col)
                prev=ring

        hatch=[(5.13,6.105),(5.014,6.105),(4.982,6.173),(4.982,7),(4.982,7.167),
               (4.998,7.23),(5.04,7.267),(5.13,7.267),(5.50,7.254),(5.564,7.226),
               (5.603,7.142),(5.603,7),(5.603,6.197),(5.58,6.109),(5.13,6.105)]
        seam(hatch,.008,'536374')
        for d in (5.102,5.488):
            m.disc(pt(d,7.069,.046),(s,.3,.3),.022,'505e69',n=8)
        m.label([(s*1.422,y,root+1.844-s*x) for x,y in
                 [(-.561,1.267),(-.561,1.119),(.561,1.119),(.561,1.267)]],
                 'CRH380D-1517','223243',SIL,font='din')
        # Short transverse joint between the light clusters and the two
        # leaves of the nose cone. Continue the split below the fairing.
        seam([(4.707,j) for j in range(3,17)],.009,'697985')
        seam([(6.868,16),(6.854,15),(6.86,14),(6.896,13),(6.968,12),
              (7.05,11),(7.134,10),(7.225,9),(7.298,8),(7.355,7),
              (7.389,6),(7.401,5),(7.392,4),(7.364,3),(7.314,2),
              (7.27,1),(7.265,0)],.011,'4b5865')
        if s==1:
            # Each segment of the centerline lies on the X=0 meridian.
            path=[(6.868,1.517)]
            path.extend((d,h) for d,*_,h in SECTIONS if d>=6.93)
            path.extend((d,b) for d,_,b,*_ in reversed(SECTIONS) if d>=7.43)
            path.append((7.265,.434))
            for (d,y),(D,Y) in zip(path,path[1:]):
                def edge(z,h,side):
                    x=.007*side
                    height=h+.005*max(-1,min(1,(h-.832)*7))
                    return (x,height,root+z+.005)
                m.face([edge(d,y,-1),edge(d,y,1),edge(D,Y,1),edge(D,Y,-1)],
                       '657685',normal=(0,(y-.832)*8,1))

        # Drape the three characters symmetrically over the compound curve.
        uv=m.atlas.lettering('和 谐 号','fafbfa',MASK,'bold')
        def decal(t,f):
            d=4.866+f*.381
            j=16-t*(2.21+.16*f)
            u=(1+s*t)*.5
            return pt(d,j,.014), (uv[0][0]*(1-u)+uv[2][0]*u,uv[0][1]*(1-f)+uv[1][1]*f)
        for i in range(4):
            p,v=zip(*(decal(t/4,f) for t,f in [(i,0),(i,1),(i+1,1),(i+1,0)]))
            m.face(p,None,normal=(0,1,.41),uv=v)
