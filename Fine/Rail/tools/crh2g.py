"""CRH2G production cab, also used on the longitudinal-berth CRH2E."""
from math import sin, tau
from coaches import rounded, side
from mesh import add, mul, unit

WHITE, BLUE = 'e9edef', '1246a3'
RUBBER, TINT = '101924', '233b4a'
NOSE = 8.40
BANDS = [(1.635,WHITE), (1.802,BLUE), (3.09,WHITE)]


from crh2a import _Canopy, _projector, _pantograph, _liner, _spine


# Measured along the car from the inner cab wall. The high shoulder bends
# into the nose faster than the lower waist line, leaving a hollow cheek.
# Station, beam, bottom, sill, waist, stripe width, shoulder, crown.
LOFT = [
 (0,    1.42, .392, .91, 1.635, .167, 2.331,3.616),
 (.86,  1.42, .392, .91, 1.635, .167, 2.365,3.616),
 (1.34, 1.42, .40,  .91, 1.66,  .166, 2.415,3.61),
 (1.62, 1.42, .691, .91, 1.685, .164, 2.454,3.592),
 (1.99, 1.42, .691, .91, 1.708, .161, 2.476,3.554),
 (2.4,  1.418,.691, .91, 1.727, .157, 2.475,3.487),
 (2.85, 1.412,.691, .91, 1.735, .152, 2.433,3.391),
 (3.25, 1.401,.691, .91, 1.728, .146, 2.378,3.276),
 (3.65, 1.389,.691, .91, 1.708, .14,  2.308,3.132),
 (4.03, 1.371,.691, .91, 1.679, .13,  2.238,2.964),
 (4.45, 1.345,.691, .91, 1.634, .12,  2.145,2.764),
 (4.87, 1.311,.688, .91, 1.58,  .107, 2.047,2.572),
 (5.28, 1.273,.682, .9,  1.518, .095, 1.943,2.389),
 (5.74, 1.217,.639, .886,1.442, .081, 1.828,2.216),
 (6.21, 1.143,.56,  .855,1.358, .063, 1.702,2.046),
 (6.66, 1.045,.513, .816,1.266, .046, 1.575,1.886),
 (7.07, .936, .5,   .766,1.17,  .029, 1.449,1.737),
 (7.43, .83,  .514, .728,1.075, .013, 1.337,1.61),
 (7.69, .751, .539, .706,1.015, .009, 1.257,1.494),
 (7.92, .67,  .572, .686,.964,  .008, 1.191,1.374),
 (8.09, .574, .609, .679,.931,  .007, 1.13, 1.265),
 (8.22, .459, .65,  .684,.91,   .006, 1.064,1.163),
 (8.32, .334, .712, .735,.898,  .005, 1.003,1.068),
 (8.38, .19,  .791, .81, .893,  .004, .951,.991),
 (NOSE, .037, .866, .87, .89,   .003, .902,.914)]
Z = [r[0] for r in LOFT]


def mix(a,b,t):
    return add(mul(a,1-t),mul(b,t))


def profile(row):
    z,w,b,l,y,d,h,t=row
    # Underframe, bottom knuckle, waist stripe, hollow and crease.
    p=[(0,b),(.72*w,b),(.91*w,b+.109*(l-b)),(.972*w,b+.68*(l-b)),(w,l),
       (w,l+.194*(y-l)),(.994*w,y),(.989*w,y+d),(.992*w,(h+y+d)*.5),(w,h)]
    # The windshield rests on the raised central spine.
    r=[(.955,.133),(.892,.309),(.822,.463),(.743,.599),(.644,.746),
       (.525,.864),(.38,.94),(.199,.986),(0,1)]
    p += [(w*x,h+(t-h)*f) for x,f in r]
    if z<2.85:
        k=max(0,(z-.86)/1.99)
        body=[(1.42,y),(1.42,y+d),(1.42,(h+y+d)*.5),(1.42,h),
              (1.42,(3.09+h)*.5),(1.42,3.09),(1.417,3.175),(1.38,3.322),
              (1.281,3.454),(1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
        p[6:]=[mix(a,b,k*k*(3-2*k)) for a,b in zip(body,p[6:])]
    if z>6.66:
        cap=[(0,0),(.38,.027),(.691,.105),(.862,.205),(.949,.304),
             (.992,.396),(1,.49),(.999,.515),(.992,.584),(.962,.651),
             (.913,.72),(.855,.78),(.793,.825),(.716,.867),(.617,.907),
             (.493,.944),(.35,.973),(.182,.993),(0,1)]
        p=[mix(a,(w*x,b+f*(t-b)),min(1,(z-6.66)/1.32)**2) for a,(x,f) in zip(p,cap)]
    return p


BELT='17232f'
G_BANDS = BANDS[:2]+[(1.855,WHITE),(2.85,BELT),(3.09,WHITE)]


def snowshield(m,root):
    # Tapered snowplough recessed behind the automatic coupling cover.
    for s in (-1,1):
        prev=None
        for x,z in [(0,7.912),(.38,7.805),(.684,7.593),(.854,7.275),
                    (.97,6.91),(1.063,6.439),(1.13,6.023),(1.159,5.869)]:
            lo=.299+.424*max(0,6.36-z)
            p=[(s*x,lo,root+z),(s*x*.994,lo+.062,root+z-.023),
               (s*x*.921,.557+.21*max(0,6.36-z),root+z-.145),
               (s*x*.941,.745,root+z-.1)]
            if prev:
                for i,c in enumerate(['616e79','c2cbd2','99a6b0']):
                    m.face([p[i],prev[i],prev[i+1],p[i+1]],c,normal=(s,0,1))
                m.face([(0,lo,root+z),p[0],prev[0],(0,*prev[0][1:])],'56646e',normal=(0,-1,0))
            prev=p
        for i in range(4):
            x=.102+.068*i
            m.disc((s*x,.402,root+7.876-.28*x),(s*.28,.3,1),.015,'505e6b',n=6)
        for i in range(2):
            m.box(s*1.378,.48+i*.118,root+.24,s*1.419,.539+i*.118,root+1.14,'485561')
        m.box(s*.89,3.51,root,s*.94,3.61,root+.806,'88939c')


def desk(key):
    return 3.52,0.


def front(m,root,end,serial='CRH2G-0001'):
    assert abs(end-root-NOSE)<.001
    g=serial.startswith('CRH2G')
    snowshield(m,root)
    # The painted spear, black ceramic edge and transparent aperture meet
    # directly along the contour of the high central spine.
    paint=[
        ('29313c',[(.414,17.96,18),(.656,15.21,18),(.86,14.02,18),(1.34,13.22,18),
                    (1.99,12.86,18),(2.85,12.78,18),(3.65,12.67,18),(4.45,12.54,18),
                    (5.28,12.57,18),(5.74,12.77,18),(6.21,13.1,18),(6.66,13.58,18),
                    (7.07,14.23,18),(7.43,15.12,18),(7.69,16.3,18),(7.782,17.88,18)]),
        (RUBBER,[(3.066,15.21,18),(3.25,13.77,18),(3.65,13.06,18),
                 (4.45,12.81,18),(5.15,12.91,18),(5.39,13.28,18),(5.52,14.33,18),
                 (5.614,17.14,18)]),
        ('*20385070',[(3.26,15.76,18),(3.43,13.98,18),(3.65,13.59,18),(4.45,13.17,18),
                       (5.056,13.21,18),(5.21,13.42,18),(5.34,14.89,18),(5.37,17.43,18)]),
        ('*29466594',[(3.26,15.76,18),(3.43,13.98,18),(3.58,13.83,18),(3.73,13.64,14.77),
                       (4.31,13.35,13.45)]),
        (RUBBER,[(2.407,9.197,9.234),(2.976,9.095,11.376),(3.71,8.98,11.029),
                 (3.945,9.1,10.948),(4.47,10.369,10.414)]),
        ('*233b5092',[(2.536,9.341,9.39),(3.014,9.236,11.108),(3.723,9.152,10.816),
                       (3.891,9.215,10.713),(4.32,10.334,10.396)]),
        ('405461',[(5.404,13.935,14.928),(5.58,13.514,15.02),(6.094,13.877,15.017),
                   (6.299,14.504,14.961)])
    ]
    def color(i,j):
        if j<4:return ('636f79','808d99','97a4af','a2aeb9')[j] if i<19 else 'ced6db'
        if j==6 and i<17:return BLUE
        if i==0 and j>=11:return ('e0e5e7','dde2e5','d6dbdf','cdd4da','bbc3cb','b2bbc3','a6b0b9')[j-11]
        return 'e5eaec' if i>=19 else WHITE
    shell=_Canopy(m,root,LOFT,profile,paint,color)
    _liner(m,root,desk(None)[0],5.49,shell)
    for s in (-1,1):
        def on(z,h,d=.009):return shell.point(z,h,s,d)
        def patch(rows,col,d=.01,n=1):
            for a,b in zip(rows,rows[1:]):
                steps=max(1,round((b[0]-a[0])/(.121 if col==BELT else .18)))
                def pt(i,j):
                    z,l,u=mix(a,b,i/steps)
                    return on(z,l+(u-l)*j/n,d)
                for i in range(steps):
                    for j in range(n):
                        m.face([pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j)],col,normal=(s,.9,.61))

        if g:
            patch([(0,7.20,10.368),(.86,7.19,10.337),(1.34,7.21,10.271),
                   (1.92,9.50,9.531)],BELT,.015,4)
            # Three progressively shorter, backward-raked bars.
            for a,b,u,v,top in [(1.48,1.79,2.045,2.377,9.236),
                                (1.911,2.176,2.55,2.895,8.804),
                                (2.297,2.364,3.007,3.326,8.601)]:
                patch([(a,7.29,7.307),(b,7.334,7.29+(top-7.29)*(b-a)/(u-a)),
                       (u,7.334+(top-7.334)*(u-b)/(v-b),top),(v,top-.118,top-.097)],
                      BELT,.025,4)
        else:
            patch([(.057,8.205,8.213),(.29,7.65,9.15),(.83,7.338,9.7),(1.34,7.34,9.72),
                   (1.72,7.586,9.372),(2.308,9.153,9.185)],BELT,.008,3)
        # Slightly inclined CRH monogram.
        z=root+.775
        def mark(u,v):
            return (s*1.439,2.122+.314*v,z-s*(u+.059*v))
        m.label([mark(x,y) for x,y in [(-.397,1),(-.397,0),(.342,0),(.342,1)]],
                'CRH',WHITE,BELT,font='din')
        for j in range(4):
            last=None
            for k in range(7):
                t=k/6
                x=.351+.046*j+.17*sin(2.8*t)-.016*j*t
                y=1.151-.053*j-(.55+.205*j)*t
                edge=[mark(x+dx*t,y) for dx in [0,.048]]
                if last: m.face([*last,*edge[::-1]],WHITE,normal=(s,0,0))
                last=edge
        m.label(side(s,root+1.57,1.263,1.023,.147,1.427),serial,'26333e',WHITE,font='din')
        for z in (2.219,2.554):
            patch([(z,4.438,4.838),(z+.208,4.438,4.838)],'55626f')
        # Low-profile dual arm, resting at the outer edge of the glass.
        _pantograph(m,on(5.574,14.62,.068),on(4.651,13.854,.057),
                     [on(z,h,.04) for z,h in [(5.112,13.626),(4.87,13.739),
                                               (4.651,13.854),(4.22,14.005),(3.744,14.155)]])
        for k,(t,h) in enumerate([(5.607,14.274),(5.858,14.389),(6.103,14.601)]):
            _projector(m,on(t,h,.046),unit((s*.41,.78,.82)),k==0)
        # Satin edge on the windscreen surround.
        line=[(3.31,14.787),(3.655,13.38),(4.45,12.992),(4.87,12.97),(5.107,13.075)]
        for (a,b),(c,d) in zip(line,line[1:]):
            m.rod(on(a,b,.012),on(c,d,.012),.009,'5a6771',n=7)
        # Bonnet lettering follows the curvature of the two sides.
        uv=m.atlas.lettering('和谐号','f4f6f6','29313c','serif')
        for a,b in [(6.377,6.435),(6.435,6.66),(6.66,6.865),(6.865,6.936)]:
            for j in (15,15.5,16,16.5,17,17.5):
                points=[(a,j),(a,j+.5),(b,j+.5),(b,j)]
                m.face([on(t,h,.005) for t,h in points],None,normal=(s,1,.62),
                       uv=[(uv[0][0]+(uv[3][0]-uv[0][0])*(.5+s*(18-h)/6),
                            uv[0][1]+(uv[1][1]-uv[0][1])*(t-6.377)/.559) for t,h in points])

        # Retractable shroud and centre seam.
        for j in range(1,18):
            z1=7.902-.201*sin(j*tau/36)
            z2=7.902-.201*sin((j+1)*tau/36)
            m.face([on(z1,j),on(z2,j+1),on(z2+.018,j+1),on(z1+.018,j)],
                   '6e7b85',normal=(s,.38,1))
    _spine(m,shell,[7.902]+Z[19:-1],18)
