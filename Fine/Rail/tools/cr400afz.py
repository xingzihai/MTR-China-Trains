"""CR400AF-Z 瑞龙智行. The two halves use one unfolded paint layout.
u measures distance from the cab bulkhead, v follows the skin down from
the roof ridge. Lamp optics and wipers use the same coordinates as the paint.
"""
from bisect import bisect_right
from math import sin, cos, pi, ceil
from PIL import Image, ImageDraw
from mesh import add, mul, unit

NOSE=9.56
SIL='e0e5e7'
BLACK='16212b'
WINE='b41629'
RED='eb2930'
GOLD='ffac22'
BANDS=[(1.68,SIL),(1.80,WINE),(2.88,BLACK),(3.09,SIL)]

# Distance, half breadth, crown, bottom, rounded shoulder blend.
STATIONS=[
    (0,     1.42, 3.616,.38, 0),
    (.53,   1.42, 3.616,.38,.05),
    (1.12,  1.42, 3.613,.38,.084),
    (1.58,  1.42, 3.603,.42,.14),
    (2.05,  1.42, 3.578,.49,.21),
    (2.49,  1.42, 3.533,.63,.30),
    (2.91,  1.42, 3.462,.64,.42),
    (3.32,  1.42, 3.353,.64,.55),
    (3.75,  1.42, 3.204,.64,.68),
    (4.16, 1.416, 3.033,.64,.80),
    (4.57, 1.408, 2.842,.64,.90),
    (4.98, 1.398, 2.637,.64,.97),
    (5.39, 1.387, 2.437,.63,1),
    (5.80, 1.369, 2.259,.58,1),
    (6.12, 1.347, 2.135,.48,1),
    (6.47, 1.313, 2.021,.355,1),
    (6.81, 1.277, 1.929,.32,1),
    (7.12, 1.231, 1.846,.32,1),
    (7.43, 1.176, 1.765,.326,1),
    (7.78, 1.095, 1.676,.36,1),
    (8.11, 1.002, 1.590,.398,1),
    (8.42,  .892, 1.51, .45,1),
    (8.74,  .758, 1.462,.516,1),
    (8.98,  .636, 1.407,.572,1),
    (9.18,  .514, 1.353,.626,1),
    (9.33,  .397, 1.302,.682,1),
    (9.445, .282, 1.246,.758,1),
    (9.522, .163, 1.183,.851,1),
    (NOSE,     0, 1.033,1.033,1)]
# v, root x/y, dimensionless x and drop from the top of the bonnet.
SECTION=[
    (0,      0,3.616,    0,   0),
    (.51,  .51,3.608, .305,.021),
    (.87,  .87,3.582, .517,.065),
    (1.12,1.116,3.54, .661,.113),
    (1.30,1.281,3.454,.743,.164),
    (1.46,1.380,3.322,.796,.210),
    (1.61,1.417,3.175,.835,.255),
    (1.70,1.42,3.090, .855,.282),
    (1.91,1.42,2.880, .882,.344),
    (2.46,1.42,2.330, .951,.472),
    (2.99,1.42,1.800, .990,.589),
    (3.11,1.42,1.680, .996,.622),
    (3.48,1.42,1.310, 1.00,.702),
    (3.88,1.42, .910, .979,.813),
    (4.11,1.40, .680, .948,.902),
    (4.31,1.33, .480, .877,.971),
    (4.44,1.18, .380, .768,1),
    (4.53,   0, .380,    0,1)]
# The final sections turn through the bottom of the shroud instead of
# leaving a flat dark wedge under the coupling hatch.
RETURN={2.99:(.988,.648),3.11:(.976,.702),3.48:(.828,.819),
        3.88:(.598,.918),4.11:(.408,.963),4.31:(.257,.986),
        4.44:(.126,.997),4.53:(0.,1.)}
U=[s[0] for s in STATIONS]
V=[s[0] for s in SECTION]

def _profile(root,s):
    grid=[]
    for z,w,h,f,k in STATIONS:
        ring=[]
        for v,x,y,r,d in SECTION:
            # Near the coupler the lower valance curls beneath the hatch.
            wrap=min(1.,max(0.,(z-7.19)/2.091))
            wrap=wrap*wrap*(3-2*wrap)
            if v in RETURN:
                r+=(RETURN[v][0]-r)*wrap
                d+=(RETURN[v][1]-d)*wrap
            # The top panes roll over the curved quarters of the roof.
            if 0<v<1.61:
                reach=min(z/.95,1, max(0,(4.46-z)/1.62))
                upper={.51:(.926,3.529),.87:(1.225,3.381),1.12:(1.314,3.232),
                       1.30:(1.367,3.211),1.46:(1.397,3.194)}
                X,Y=upper[v]
                x,y=x+reach*(X-x),y+reach*(Y-y)
            r=(1-k)*x/1.42+k*r
            d=(1-k)*(3.616-y)/(3.616-.38)+k*d
            # Set in the crew window and waist light, leaving room inside
            # the original loading gauge for the extruded gasket and latch.
            recess=min(1,z/.48,max(0,(3.55-z)/1.35))
            weatherguard=min(1,max(0,(v-1.7)/.20),max(0,(3.89-v)/.39))
            ring.append((s*(w*r-.019*recess*weatherguard),h-(h-f)*d,root+z-.004*max(0.,(z-9.18)/.38)))
        grid.append(ring)
    return grid

def _curve(points,n=10):
    answer=[points[0]]
    extra=[points[0],*points,points[-1]]
    for a,b,c,d in zip(extra,extra[1:],extra[2:],extra[3:]):
        for j in range(1,n+1):
            t=j/n
            answer.append(tuple(y+t*.5*(z-x+t*(2*x-5*y+4*z-w+t*(3*(y-z)+w-x)))
                                for x,y,z,w in zip(a,b,c,d)))
    return answer

# Tubes follow the edges of the two swept-back, five-bar light clusters.
LEDS=[[(5.63,1.183),(6.11,.897),(6.23,.863),(6.67,.774),(7.13,.672)],
      [(5.73,1.164),(6.02,.941)],[(5.84,1.145),(6.08,.938)],
      [(5.94,1.128),(6.14,.904)],[(6.59,1.073),(6.73,.756)]]
PROJECTORS=[(6.32,1.027),(6.86,.871)]

def _paint(atlas):
    key='AFZ-stripes'
    if key in atlas.tiles: return atlas.tiles[key]
    w,h=1320,504
    aa=3
    im=Image.new('RGBA',(w*aa,h*aa),'#'+SIL)
    pen=ImageDraw.Draw(im)
    def xy(u,v):
        return (round(aa*(1+u*(w-2)/NOSE)),round(aa*(1+v*(h-2)/V[-1])))
    def poly(seq,color):
        pen.polygon([xy(*q) for q in seq],'#'+color)
    def line(seq,color,width):
        pen.line([xy(*q) for q in seq],'#'+color,width=max(1,round(aa*width*118)),joint='curve')
    def oval(u,v,rx,ry,color):
        pen.ellipse([xy(u-rx,v-ry),xy(u+rx,v+ry)],'#'+color)
    def stripe(rows,col):
        curve=_curve(rows)
        poly([(x,y) for x,y,_ in curve]+[(x,z) for x,_,z in reversed(curve)],col)

    # Lower unpainted skirt and the fold in the pearl-grey fairing.
    for rows,col in [
        ([(-.2,3.88),(.4,3.88),(2.44,3.79),(4.86,3.59),(6.92,3.26),(8.12,2.77),
          (8.83,2.16),(9.43,1.43),(9.63,1.16)],'c4ced4'),
        ([(-.2,3.92),(.65,3.92),(2.12,3.9),(4.91,3.9),(6.79,3.81),(8.25,3.75),
          (9.30,3.646),(9.64,3.62)],'abb7bf'),
        ([(-.2,4.04),(.46,4.08),(2.08,4.212),(5.95,4.225),(7.48,4.17),(8.59,4.255),(9.63,4.42)],'85939c'),
        ([(-.2,4.31),(1.542,4.33),(5.6,4.365),(7.75,4.348),(9.62,4.44)],'53606a')]:
        poly(_curve(rows)+[(9.66,4.6),(-.2,4.6)],col)
    # Fade the exposed apron into the painted knuckle cover before
    # adding the insignia and hinge lines. No spoke-shaped dark stripes.
    fade=Image.new('L',(aa*w,aa*h),0)
    brush=ImageDraw.Draw(fade)
    for j in range(xy(7.02,0)[0],aa*w):
        a=min(1.,max(0.,(j/(aa*w)*NOSE-7.02)/1.6))
        brush.line((j,0,j,aa*h),round(255*a*a*(3.-2.*a)))
    im.paste('#'+SIL,(0,0,aa*w,aa*h),fade)
    # Rearward-pointing black side panel, ending below the three large ribbons.
    stripe([(-.2,1.91,2.99),(.63,1.928,2.99),(1.72,2.063,2.978),(2.95,2.274,2.954),
            (4.04,2.547,2.906),(4.96,2.86,2.86)],BLACK)
    stripe([(-.2,2.99,3.11),(.63,2.99,3.11),(1.72,2.978,3.103),(2.95,2.954,3.089),
            (4.04,2.906,3.064),(4.96,2.86,3.01),(5.35,3.0,3.0)],WINE)
    line([(0,3.111),(1.72,3.104),(2.95,3.092),(4.04,3.068),(4.96,3.013),(5.35,3.0)],'fff8f0',.017)
    # Broad, interlaced gold, scarlet and lacquer-red bands over the shoulders.
    ribbon=_curve([(-.08,1.79,1.94),(.73,1.637,1.891),(1.82,1.482,1.923),
                   (2.94,1.482,2.031),(4.03,1.586,2.152),(5.24,1.768,2.262),
                   (6.21,1.918,2.314),(6.88,2.041,2.311),(7.54,2.264,2.264)])
    for p,q,col in [(0,1,WINE),(.33,1,RED),(.71,1,GOLD)]:
        strip=[]
        for u,a,b in ribbon:
            width=b-a
            t=p if p==0 else p+.25*max(0,min(1,(u-5.15)/2.36))
            strip.append((u,a+t*width,a+q*width))
        poly([(x,y) for x,y,_ in strip]+[(x,z) for x,_,z in reversed(strip)],col)
    # Silver-grey face with a narrow folded red/yellow pinstripe around the chin.
    edge=_curve([(-.1,1.106),(1.24,1.132),(2.55,1.197),(3.79,1.338),(5.48,1.472),
                 (6.35,1.427),(6.95,1.218),(7.29,.84),(7.385,.435),(7.388,-.05)])
    poly([(-.1,-.1)]+edge,'5c626e')
    for offset,width,color in [(.068,.047,GOLD),(.012,.071,RED),(-.04,.026,'767982')]:
        def rim(u,v):
            s=min(1,max(0,(u-6.71)/.68))
            t=max(0,min(1,(u-2.22)/2.65))
            return (u+offset*s*t,v+offset*(1-s)*t)
        line([rim(u,v) for u,v in edge if u>2.24],color,width)
    # Sidelights and the single panoramic, rounded trapezoid windscreen.
    stripe([(.47,.768,.81),(.55,.595,1.001),(.71,.536,1.046),(1.414,.574,1.062),
            (1.516,.681,1.013),(1.558,.813,.87)],'272f37')
    stripe([(.584,.793,.841),(.663,.628,.978),(1.32,.631,.988),(1.423,.705,.943),(1.45,.823,.85)],'314455')
    stripe([(1.599,.818,.837),(1.663,.615,1.054),(1.83,.551,1.113),(2.45,.589,1.14),
            (2.86,.764,1.153),(3.26,1.089,1.101)],'17232c')
    stripe([(1.717,.828,.867),(1.796,.656,1.029),(2.41,.69,1.073),(2.754,.817,1.071),
            (3.09,1.039,1.042)],'304252')
    line(_curve([(.68,.645),(1.26,.644),(1.353,.672)]),'698393',.038)
    line(_curve([(1.82,.705),(2.364,.721),(2.674,.82)]),'5d778a',.048)
    for start,stop,width,color in [(2.14,5.884,1.220,'868d95'),(2.189,5.847,1.188,'141f2a'),
                                   (2.371,5.041,1.070,'263847'),(2.874,4.984,1.03,'374f5e')]:
        span=stop-start
        arc=_curve([(start,-.03),(start+.02*span,.45*width),(start+.076*span,.642*width),
                    (start+.273*span,.932*width),(start+.446*span,width),(start+.547*span,.977*width),
                    (start+.777*span,.741*width),(stop-.095*span,.512*width),
                    (stop-.016*span,.232*width),(stop,-.03)])
        poly(arc,color)
    stripe([(3.029,.138,.287),(3.18,.419,.624),(3.44,.704,.907),(3.792,.815,.983),
            (4.066,.785,.870),(4.47,.639,.643)],'4f6877')
    line(_curve([(4.321,.668),(4.651,.519),(4.856,.291),(4.923,-.02)]),'7f97a2',.016)
    # Matte housings, chrome edges and projector wells beneath the light guides.
    housing=_curve([(5.498,1.215),(5.963,.888),(6.161,.796),(6.77,.671),
                    (7.163,.604),(7.229,.636),(7.146,.796),(6.86,1.039),(6.451,1.184),
                    (5.759,1.271),(5.54,1.26),(5.498,1.215)])
    poly(housing,'17202a')
    line(housing,'91979e',.026)
    stripe([(5.902,1.209,1.221),(6.328,1.152,1.17),(6.763,1.045,1.074),(7.104,.864,.864)],'707e89')
    for u,v in PROJECTORS:
        for r,col in [(.113,'46505b'),(.084,'9dadb4'),(.073,'182532'),(.049,'506879')]:
            oval(u,v,r*1.15,r*.94,col)
    for j,seq in enumerate(LEDS):
        line(seq,'b4c6cd',.071 if j==0 else .036)
    # Flip-up coupler hatch with central split, mounting points and skirt locks.
    seam=_curve([(8.355,-.1),(8.355,.63),(8.372,1.143),(8.424,1.636),
                 (8.511,2.111),(8.556,2.757),(8.523,3.189),(8.375,3.773),(8.274,4.44)])
    line(seam,'727f87',.034)
    line([(u+.023,v) for u,v in seam],'e9eeee',.016)
    for z,v in [(1.054,3.598),(3.983,3.55),(6.35,3.222)]:
        for r,col in [(.16,'79868f'),(.14,'cbd4db')]:
            pen.rounded_rectangle([xy(z-r,v-r),xy(z+r,v+r)],radius=aa*3,fill='#'+col)
        oval(z,v,.039,.052,'46515c')
    # Driver's side access door cut through the swept window panel.
    for u in (.583,1.477):
        line([(u,1.567),(u,3.79)],'56606a',.016)
    for v in (1.567,3.789):
        line([(.583,v),(1.477,v)],'65717c',.016)
    for x,y,c in [(.272,.334,'070f19'),(.245,.304,'405462'),(.212,.282,'263d4d')]:
        pen.rounded_rectangle([xy(1.036-x,2.459-y),xy(1.036+x,2.459+y)],radius=aa*8,fill='#'+c)
    line([(.855,2.25),(1.196,2.25)],'587182',.037)
    line([(.681,3.327),(.837,3.327)],'66737d',.055)
    line([(.681,3.314),(.837,3.314)],'f1f6fa',.02)
    import numpy as np
    from detail.enamel import wrapped
    img=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS),float)[:,:,:3]
    shell,uu,vv=_refined(_profile(0,1),U,V,{0,2,3,12,13,14,15})
    def section(x,y):return _surface(shell,uu,vv,x,y)[:2]
    return atlas.tile(key,wrapped(img,NOSE,V[-1],0.,section))

def desk(key):
    return (3.62,0.)

def _hermite(coords, values, subdiv):
    """Limited non-uniform Hermite interpolation of half-sections."""
    rows=[]
    for vals in zip(*values):
        d=[(y-x)/(b-a) for a,b,x,y in zip(coords,coords[1:],vals,vals[1:])]
        der=[d[0]]+[0. if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d,d[1:])]+[d[-1]]
        row=[]
        for i,step in enumerate(subdiv):
            row.append(vals[i])
            if step==2:
                row.append(.5*(vals[i]+vals[i+1])+.125*(coords[i+1]-coords[i])*(der[i]-der[i+1]))
        row.append(vals[-1])
        rows.append(row)
    return list(zip(*rows))

def _refined(grid,dist,section,extra):
    def knots(c,sub):
        return [x+(y-x)*t/n for x,y,n in zip(c,c[1:],sub) for t in range(n)]+[c[-1]]
    du=[2 if (b-a>.16 and b>2.15) or b>dist[-1]-.5 else 1 for a,b in zip(dist,dist[1:])]
    dv=[2 if j in extra else 1 for j in range(len(section)-1)]
    c=[_hermite(dist,axis,du) for axis in zip(*grid)]
    # End cap tangent is radial, not conical, at the last station.
    for row in c:
        tip,near=row[-1],row[-3]
        row[-2]=(near[0]*.707107,tip[1]+(near[1]-tip[1])*.707107,row[-2][2])
    return [_hermite(section,row,dv) for row in zip(*c)],knots(dist,du),knots(section,dv)

def _surface(grid,us,vs,t,v):
    i=min(len(us)-2,max(0,bisect_right(us,t)-1))
    j=min(len(vs)-2,max(0,bisect_right(vs,v)-1))
    a=(t-us[i])/(us[i+1]-us[i])
    b=(v-vs[j])/(vs[j+1]-vs[j])
    p,q=grid[i][j],grid[i+1][j+1]
    r=grid[i+1][j] if a>b else grid[i][j+1]
    return add(add(mul(p,1-max(a,b)),mul(q,min(a,b))),mul(r,abs(a-b)))

def _hull(points):
    """Convert the stamped window outline into its convex clipping planes."""
    from aperture import planes
    def chain(ps):
        out=[]
        for p in ps:
            while len(out)>1:
                a,b=out[-2:]
                if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]):break
                out.pop()
            out.append(p)
        return out[:-1]
    ps=sorted(points)
    path=chain(ps)+chain(reversed(ps))
    x,y=zip(*path)
    return (min(x),min(y),max(x),max(y),planes(path),path)

def _shrink(p,k=.963):
    x,y,z=p
    return (max(-1.42,min(1.42,x*k)),1.55+(y-1.55)*k,z)

def _skin(m,windows,quad,col,uv=None,lining='2f3b48'):
    """Split in the skin's own UV space. Each triangle carries its actual XYZ
    coordinates, so the cut follows the curved crown without a planar decal."""
    from aperture import split
    p0,p1,p2,p3=quad
    lo=min(p0[0],p2[0]); hi=max(p0[0],p2[0])
    l=min(p0[1],p2[1]); r=max(p0[1],p2[1])
    cuts=[q for q in windows if hi>q[0] and r>q[1] and lo<q[2] and l<q[3]]
    inner=lo<6.15 and max(p[3] for p in quad)>1.018
    def opaque(p):
        xyz=[a[2:5] for a in p]
        m.face(xyz,col,uv=[a[5:] for a in p] if uv else None)
        if inner:
            m.face([_shrink(a) for a in reversed(xyz)],lining,'interior')
    if not cuts:
        return opaque(quad)
    for tri in ([p0,p1,p2],[p0,p2,p3]):
        pieces=[tri]
        for _,_,_,_,edges,_ in cuts:
            remaining=[]
            for polygon in pieces:
                out,pane=split(polygon,edges)
                remaining.extend(p for p in out if len(p)>=3)
                if len(pane)>=3:
                    xyz=[a[2:5] for a in pane]
                    m.face(xyz,'203c506c','glass')
                    m.face([_shrink(a,.992) for a in reversed(xyz)],'82aaba23','glass')
            pieces=remaining
        for p in pieces:opaque(p)

def _seals(m,win,surface,axis,side):
    """Injected rubber perimeter, sealing bead and driver-side aperture return."""
    *_,path=win
    main=any(v==axis for _,v in path)
    ux=sum(p[0] for p in path)/len(path)
    vx=axis if main else sum(p[1] for p in path)/len(path)
    for a,b in zip(path,path[1:]+path[:1]):
        if a[1]==b[1]==axis:continue
        n=max(1,ceil((abs(a[0]-b[0])+.39*abs(a[1]-b[1]))/.22))
        last=None
        for j in range(n+1):
            u,v=[p+(q-p)*j/n for p,q in zip(a,b)]
            points=[]
            for f,k in [(1,.963),(.998,1.002),(1.014 if main else 1.036,1.011),(1.058 if main else 1.116,1.005)]:
                U,V=ux+(u-ux)*f,vx+(v-vx)*f
                points.append(_shrink(surface(U,V),k))
            if last:
                for i,col in enumerate(['1a2630','65747d','101b23']):
                    q=[last[i],points[i],points[i+1],last[i+1]]
                    if i==0:
                        m.face(q,col,'interior')
                        m.face(q[::-1],col,'interior')
                    else:
                        m.face(q,col,normal=(side*.58,1,.38))
            last=points

def _cowl(m,grid,us):
    # Close the portion between the forward edge of the glare shield
    # and the bonded glass, following the exact inner hull boundary.
    near=grid[bisect_right(us,6.0)]
    z=near[0][2]
    for a,b in zip(near,near[1:]):
        m.face([(0,1.365,z),_shrink(a),_shrink(b)],'25313e','interior',(0,0,-1))

def _deck(m,root,t,light):
    """Finish the broad glare shield, inner footwells, vents and sill lighting."""
    g='interior'
    base=root+t
    m.box(-1.262,.954,root,1.262,.996,base+.178,'4a5661@rubber',g)
    m.box(-1.128,.995,base+.216,1.128,1.694,base+.238,'485662',g)
    for s in (-1,1):
        m.box(.81*s,1.004,base-.172,1.11*s,1.663,base+.216,'536170',g)
        for j in range(4):
            m.box(.854*s,1.222+j*.047,base-.179,1.05*s,1.245+j*.047,base-.172,'1f2a37',g)
        m.box(.62*s,3.208,root+.23,.79*s,3.225,root+1.535,'aebbc6',g)
        m.box(.643*s,3.201,root+.251,.767*s,3.208,root+1.514,light,'light')
        for a in (0,1):
            z=root+.246+1.269*a
            m.box(.636*s,3.223,z,.776*s,3.409,z+.042,'596573',g)
        for z in (root+.38,root+1.407):
            m.rod((1.288*s,1.264,z),(1.288*s,2.003,z),.019,'a7acb0@metal',g)
            for h in (1.267,1.996):
                m.rod((1.288*s,h,z),(1.378*s,h,z),.022,'64737c',g)
    for s in (-1,1):
        panel=[(.0,1.74,.248),(1.131,1.74,.248),(.967,1.84,1.14),(.0,1.84,1.14)]
        end=[(.0,1.84,1.14),(.967,1.84,1.14),(.713,1.912,2.23),(.0,1.912,2.23)]
        def slab(corners):
            m.face([(s*x,y,base+d) for x,y,d in corners],'282828@leather',g,(0,1,0))
        slab(panel);slab(end)
        m.box(.103*s,1.795,base+.849,.722*s,1.832,base+1.002,'161d26',g)
        for i in range(5):
            z=base+.855+.031*i
            m.box(.123*s,1.831,z,.7*s,1.842,z+.013,'46525f',g)
        # Demister grille near the foot of the windshield and its soft seam.
        for j in range(3):
            d=1.845+j*.033
            y=1.84+.072*(d-1.14)/1.09
            m.box(.093*s,y-.002,base+d,.539*s,y+.005,base+d+.018,'141f2a',g)
        m.box(.028*s,1.838,base+1.133,.959*s,1.844,base+1.151,'182432',g)
    m.box(-1.128,1.655,base+.209,1.128,1.74,base+.249,'24303e',g)

def _optics(m,grid,s,us,vs):
    def at(u,v,lift=.016):
        point=_surface(grid,us,vs,u,v)
        return add(point,mul(unit((s*v*.75,1,max(.05,.47-abs(u-5)*.087))),lift))
    def tube(curve,width,color,group,lift):
        for (a,b),(c,d) in zip(curve,curve[1:]):
            length=((c-a)**2+(d-b)**2)**.5
            n=max(1,ceil(length/.119))
            du,dv=width*(d-b)/length,width*(a-c)/length
            def corner(k,t):
                return at(a+(c-a)*k/n+t*du,b+(d-b)*k/n+t*dv,lift)
            for j in range(n):
                m.face([corner(j,1),corner(j,-1),corner(j+1,-1),corner(j+1,1)],color,group,(s*.64,1,.45))
    for j,path in enumerate(LEDS):
        width=.025 if not j else .012
        tube(path,width,'e8fbff','headlight',.016)
        tube(path,width,'ff283e','taillight',.018)
    for u,v in PROJECTORS:
        for r,h,c,g in [(.084,.011,'889ba9','body'),(.071,.014,'1a242d','body'),
                          (.062,.018,'d7e1df','body'),(.051,.024,'8eabba','body'),
                          (.042,.030,'fff6d5','headlight')]:
            m.face([at(u+r*1.07*cos(pi*i/11),v+r*.95*sin(pi*i/11),h) for i in range(22)],c,g,(s*.6,1,.42))
    if s<0:
        def bar(p,q,r,col):
            m.rod(at(*p),at(*q),r,col,n=6)
        # One double link pantograph driving a blade on the driver's side.
        bar((5.844,.299,.016),(5.844,.299,.095),.058,'1a232d')
        bar((5.844,.299,.088),(5.844,.299,.119),.029,'758593')
        for d in (0,.051):
            path=[(5.844,.299+d,.094),(5.263,.553+d,.112),(4.787,.648+d,.113),(4.361,.759+d,.081)]
            for a,b in zip(path,path[1:]):bar(a,b,.018 if not d else .011,'111820')
        bar((4.361,.736,.088),(4.361,.86,.099),.034,'242a31')
        blade=_curve([(5.141,.518,.045),(4.816,.653,.049),(4.364,.792,.055),
                      (3.896,.918,.054),(3.601,.959,.048)],2)
        for p,q in zip(blade,blade[1:]):
            bar(p,q,.020,'111a20')
            bar((*p[:2],p[2]+.016),(*q[:2],q[2]+.016),.008,'56616d')
    # Gold rail emblem across the bonnet centre. Its two sides join at v = 0.
    arc=[(6.477-.313*cos(i*pi/12),.252*sin(i*pi/12)) for i in range(11)]
    tube(arc,.027,'f5b544','body',.012)
    for path,size in [([(6.463,0),(6.463,.129)],.043),
                      ([(6.478,.019),(6.762,.019)],.021),
                      ([(6.759,0),(6.759,.152)],.035)]:
        tube(path,size,'f5b544','body',.013)

def front(m,root,end):
    assert abs(end-root-NOSE)<.01
    (u0,v0),_,(u1,v1),_=_paint(m.atlas)
    windows=[
        _hull([(2.403,0.),(2.49,.442),(2.644,.664),(3.115,.947),(3.687,1.044),
               (4.091,1.032),(4.655,.886),(5.274,.59),(5.604,.376),(5.709,.222),(5.742,0.)]),
        _hull([(.809,2.184),(1.269,2.184),(1.302,2.214),(1.302,2.704),(1.269,2.743),
               (.807,2.743),(.77,2.697),(.77,2.223)]),
        _hull([(1.734,2.166),(1.83,2.136),(2.63,2.217),(3.476,2.429),(3.619,2.548),
               (3.551,2.634),(1.852,2.748),(1.738,2.684)]),
        _hull([(.597,.814),(.667,.654),(1.305,.658),(1.408,.718),(1.419,.846),
               (1.32,.972),(.721,.965)]),
        _hull([(1.74,.832),(1.837,.683),(2.402,.71),(2.689,.821),(2.958,1.012),
               (1.866,1.026)])]
    for s in (-1,1):
        grid,us,vs=_refined(_profile(root,s),U,V,{0,2,3,12,13,14,15})
        for i,(p,q) in enumerate(zip(grid,grid[1:])):
            for j in range(len(vs)-1):
                ij=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                if s<0: ij=[ij[0],*reversed(ij[1:])]
                quad=[(us[a],vs[b],*grid[a][b],u0+(u1-u0)*us[a]/NOSE,v0+(v1-v0)*vs[b]/V[-1]) for a,b in ij]
                lining='303b49' if vs[j]<1.81 else ('566775' if vs[j]<2.95 else '36424d')
                _skin(m,windows,quad,None,True,lining)
        def surf(u,v):return _surface(grid,us,vs,u,v)
        if s>0:
            from detail.loft import split_seal
            path=[surf(8.35,0.)]+[p[0] for z,p in zip(us,grid) if z>8.35]
            path.extend(p[-1] for z,p in zip(us[::-1],grid[::-1]) if 8.274<z<NOSE)
            split_seal(m,path,end,'647681',.0048,.0038)
        for w in windows:_seals(m,w,surf,0.,s)
        _optics(m,grid,s,us,vs)
        _cowl(m,grid,us)
        m.rod(surf(.659,3.313),surf(.856,3.313),.016,'a7acb0@metal')
        for u in (1.04,3.992,6.354):
            v=3.589 if u<5 else 3.222
            a=surf(u,v)
            if abs(a[0])<1.411:m.disc((a[0]+s*.008,a[1],a[2]),(s,0,0),.038,'465461')

    _deck(m,root,desk(None)[0],'fff9e9')

def decorate(m,a,b,cab,role):
    """The ribbons disappear behind the window strip on either side.
    Clip the coloured sections to each panel so the plug doors move freely.
    """
    if b-a<1.5: return
    # Middle cars use a nearly sinusoidal weave. The head end rises to meet
    # the painted shoulders, leaving the middle lettering on a silver field.
    if cab:
        path=[(0,1.33,.01),(.16,1.12,.06),(.38,1.31,.15),(.50,1.74,.15),
              (.687,2.64,.17),(.86,2.70,.14),(1,2.918,.079)]
    else:
        path=[(0,2.45,.18),(.18,2.915,.162),(.31,2.83,.176),(.49,2.20,.24),
              (.69,1.31,.179),(.79,1.29,.18),(1,2.455,.16)]
    curve=_curve(path,n=12)
    for s in (-1,1):
        for bottom,top in [(.939,1.653),(2.882,3.086)]:
            for low,hi,c in [(-1,-.34,WINE),(-.34,.41,RED),(.41,1,GOLD)]:
                def corner(pt,k):
                    t,y,w=pt
                    if cab and bottom>2.8: k=-k
                    return (s*1.423,min(top,max(bottom,y+k*w)),a+min(1,max(0,t))*(b-a))
                for u,v in zip(curve,curve[1:]):
                    p=[corner(u,low),corner(u,hi),corner(v,hi),corner(v,low)]
                    if p[0]!=p[1] or p[2]!=p[3]: m.face(p,c,normal=(s,0,0))
