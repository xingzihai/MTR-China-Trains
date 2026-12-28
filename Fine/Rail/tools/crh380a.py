"""CRH380A. The high silver shoulder flows around the lower white cheek
and down to a separate, rounded automatic-coupler cover."""
import math
from bisect import bisect_right
from mesh import add, mul, unit
from crh380d import _refine, _Skin, _liner

NOSE = 10.15
WHITE, BLUE, BELT, SILVER = 'e8edf0','125aa9','252b37','bbc4d0'
BANDS = [(1.495,WHITE),(1.645,BLUE),(1.805,WHITE),(2.883,BELT),(3.09,WHITE)]

# Longitudinal stations. Width, belly height, cheek ridge, lower and upper
# blue, lower and upper black, edge of silver, crown. Narrowing the cheek
# *above* the ridge produces the characteristic hollow along the flank.
SECTIONS = [
 (0,    1.42, .388,1.22,1.495,1.645,1.805,2.883,3.454,3.616),
 (.9,   1.42, .39, 1.22,1.495,1.645,1.805,2.883,3.429,3.616),
 (1.8,  1.42, .40, 1.22,1.495,1.645,1.805,2.883,3.346,3.616),
 (2.42, 1.42, .43, 1.22,1.495,1.645,1.805,2.866,3.216,3.604),
 (2.96, 1.42, .49, 1.22,1.495,1.645,1.805,2.787,3.044,3.558),
 (3.4,  1.42, .695,1.22,1.495,1.645,1.805,2.641,2.882,3.489),
 (3.94, 1.42, .717,1.22,1.495,1.645,1.805,2.42, 2.68, 3.334),
 (4.48, 1.42, .717,1.22,1.495,1.645,1.805,2.185,2.464,3.122),
 (5.02, 1.413,.717,1.218,1.495,1.645,1.805,1.941,2.269,2.886),
 (5.34, 1.406,.717,1.215,1.495,1.645,1.805,1.805,2.167,2.761),
 (5.84, 1.39, .717,1.206,1.493,1.631,1.713,1.755,2.02,2.605),
 (6.38, 1.366,.692,1.192,1.451,1.533,1.596,1.653,1.864,2.461),
 (6.78, 1.34, .52, 1.175,1.372,1.372,1.474,1.536,1.745,2.36),
 (7.2,  1.3,  .38, 1.153,1.271,1.316,1.379,1.448,1.62,2.255),
 (7.8,  1.227,.37, 1.106,1.196,1.224,1.259,1.29,1.435,2.104),
 (8.34, 1.133,.381,1.05,1.106,1.128,1.157,1.183,1.272,1.972),
 (8.8,  1.026,.422,.98,1.013,1.03,1.051,1.071,1.128,1.852),
 (9.16, .932, .50, .885,.906,.919,.927,.938,.997,1.744),
 (9.39, .847, .58, .772,.794,.808,.813,.826,.862,1.658),
 (9.55, .751, .632,.698,.707,.716,.722,.731,.749,1.587),
]
Z = [r[0] for r in SECTIONS]
ROOF = [(1.42,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),
        (1.116,3.54),(.993,3.561),(.87,3.582),(.51,3.608),(.255,3.612),(0,3.616)]

def mix(a,b,t):
    return add(mul(a,1-t),mul(b,t))

def section(row):
    z,w,b,h,bl,bu,wl,wu,edge,crown=row
    k=min(1,max(0,(z-1.8)/3.54))
    k=k*(2-k)
    r=max(0,(z-7.2)/2.35)
    # Rounded sill and a deeply cut bogie skirt.
    rim=min(.91,b+.65*(h-b))
    points=[(0,b),(.756*w,b),(.912*w,b+.18*(rim-b)),((1-.006*k)*w,rim),
            ((1-.002*k)*w,rim+.53*(h-rim)),(w,h)]
    tuck=k*(1-r)
    points += [(w*(1-.036*tuck),bl),(w*(1-.044*tuck),bu),
               (w*(1-.041*tuck),wl),(w*(1-.058*tuck),wu)]
    for i,(x,y) in enumerate([(.93,.19),(.916,.47),(.894,.77),(.872,1)]):
        points.append(mix(ROOF[i],(w*(x+.08*r),wu+(edge-wu)*y),k))
    # Cab bubble to narrow bonnet, broadening in the last two metres.
    for i,(x,y) in enumerate([(.79,.261),(.687,.507),(.559,.721),(.396,.89),(.202,.973),(0,1)]):
        t=max(0,min(1,(z-4.9)/2.9))
        a=x+.12*t*x*(1-x)
        d=y-.12*t*y*(1-y)
        points.append(mix(ROOF[i+4],(w*a,edge+(crown-edge)*d),k))
    if z>8.34:
        # Flatten the last station onto the oval hatch ring.
        for i,p in enumerate(points):
            theta=math.pi*[0,.16,.28,.39,.45,.49,.524,.558,.591,.633,.686,.742,.792,.852,1.035,1.234,1.43,1.625,1.82,2][i]/2
            q=(w*math.sin(theta),b+(crown-b)*(.5-.5*math.cos(theta)))
            points[i]=mix(p,q,((z-8.34)/1.21)**2)
    return points

def desk(key):
    return 3.685,0.


def front(m,root,end):
    assert abs(end-root-NOSE)<.001
    _liner(m,root,desk('crh380a')[0],5.662,1.028)
    # Cut all four laminated windows into the loft itself. The paired
    # peaked front masks come together on the centre meridian.
    bubble=[(2.632,18.533,19),(2.771,16.069,19),(3.063,14.652,19),
            (3.437,14.127,19),(3.954,14.033,19),(4.412,14.262,19),
            (5.203,14.949,19),(5.594,15.597,19),(5.792,16.188,19),
            (5.922,17.151,19),(5.965,18.518,19)]
    pane=[(3.187,18.213,19),(3.312,17.185,19),(3.697,16.331,19),
          (4.151,15.782,19),(4.587,15.506,19),(4.922,15.435,19),
          (5.242,15.547,19),(5.478,15.862,19),(5.672,16.526,19),
          (5.772,17.323,19),(5.807,18.22,19)]
    quarter=[(3.084,15.635,16.122),(3.297,14.989,16.467),
             (3.615,14.562,16.195),(3.942,14.446,15.809),
             (4.35,14.77,15.306),(4.572,15.02,15.028)]
    windows=[]
    for z,w,h in [(.14,.907,8.93),(1.273,.925,8.93),(3.225,1.019,8.865)]:
        for k,c in [(.061,'glass'),(.013,'111c24')]:
            a,b=z+k,z+w-k
            v,t=8.063+k,h-k
            windows.append((c,[(a,v+.103,t-.103),(a+.025,v+.035,t-.035),
                             (a+.06,v+.009,t-.009),(a+.093,v,t),(b-.093,v,t),
                             (b-.06,v+.009,t-.009),(b-.025,v+.035,t-.035),
                             (b,v+.103,t-.103)]))
    # Put the inscription directly in the bonnet UVs. Mapping the six central
    # facets into the same tile avoids floating decals across a compound curve.
    tl,bl,br,tr=m.atlas.lettering('和  谐  号','192838',SILVER,'serif')
    def bridge(a,b,colors,inscribed=False):
        for j,c in enumerate(colors):
            pts=[a[j],a[j+1],b[j+1],b[j]]
            if s<0:
                pts=[pts[0],pts[3],pts[2],pts[1]]
            if inscribed and j>=16:
                uv=[(tl[0]+(tr[0]-tl[0])*(.5+x/1.599),
                     tl[1]+(bl[1]-tl[1])*(z-root-6.88)/.624) for x,_,z in pts]
                m.face(pts,None,uv=uv)
            else:
                m.face(pts,c)

    for s in [-1,1]:
        raw=[]
        for z,row in zip(Z,SECTIONS):
            points=[]
            for j,(x,y) in enumerate(section(row)):
                # The bright ridge below the heavy glass remains high at
                # the side. Flatten just the dome where the wiper meets it.
                k=min(1.,max(0.,(j-12)/6))
                d=max(0.,1.-abs(z-5.295)/2.82)
                y-=k*(2-k)*.274*d*d*(3.-2.*d)
                points.append((s*x,y,z+root))
            raw.append(points)
        gridZ,grid=_refine(Z,raw,(6.88,7.504))
        skin=_Skin(m,s,[('glass',pane),('glass',quarter),('101821',bubble)]+windows,5.941,3.406)
        for z0,z1,a,b in zip(gridZ,gridZ[1:],grid,grid[1:]):
            i=bisect_right(Z,z0)-1
            colors=['465361','65717b','818d97','d6dde0','e1e6e9',WHITE,
                    BLUE if i<12 else WHITE,WHITE,BELT if i<9 else WHITE,
                    WHITE,WHITE,WHITE,WHITE,SILVER,SILVER,SILVER,SILVER,SILVER,SILVER]
            if i<2:
                colors[13:]=['cdd4da','bbc3cb','bbc3cb','b2bbc3','a6b0b9','a6b0b9']
            if i>=17:
                colors[:3]=['74808b','89929c','a5aeb6']
            if z0>=6.88 and z1<=7.504:
                bridge(a,b,colors,True)
            else:
                for j,col in enumerate(colors):
                    skin.panel(z0,z1,j,[a[j],a[j+1],b[j+1],b[j]],col)
        # Coupler door, its rubber surround, and the vertical split between leaves.
        ring=grid[-1]
        seam=[]
        for dz,u,v,c in [(.014,.995,.996,'243342'),(.04,.985,.983,SILVER),
                         (.218,.893,.88,SILVER),(.375,.766,.743,SILVER),
                         (.493,.581,.565,SILVER),(.565,.36,.339,SILVER),
                         (.593,.166,.155,SILVER),(.6,0,0,SILVER)]:
            cap=[(x*u,1.1095+(y-1.1095)*v+.053*dz,root+9.55+dz) for x,y,_ in grid[-1]]
            bridge(ring,cap,[c]*19)
            seam.append(cap)
            ring=cap
        if s>0:
            for k in [0,19]:
                for a,b in zip(seam,seam[1:]):
                    def lip(r,x):
                        return (x,r[k][1]+(.0018 if k else -.0018),min(end,r[k][2]+.0016))
                    m.face([lip(a,-.004),lip(a,.004),lip(b,.004),lip(b,-.004)],
                           '647384',normal=(0,1 if k else -1,.5))

        def on(z,j,lift=.009):
            # Sample on the exact triangle diagonal used in bridge().
            i=min(len(gridZ)-2,bisect_right(gridZ,z)-1)
            k=min(18,int(j))
            a=(z-gridZ[i])/(gridZ[i+1]-gridZ[i])
            b=j-k
            p,q=grid[i],grid[i+1]
            if a<b:
                xyz=add(add(mul(p[k],1-b),mul(p[k+1],b-a)),mul(q[k+1],a))
            else:
                xyz=add(add(mul(p[k],1-a),mul(q[k],a-b)),mul(q[k+1],b))
            n=unit((s*min(1,(19-j)*.234),min(1,max(-.34,(j-10)*.164)),max(0,.35*(z-2.1)/4)))
            return add(xyz,mul(n,lift))

        def patch(rows,color,lift=.01,group='body'):
            # Divide along grid lines so trim follows the continuous silver dome.
            for l,r in zip(rows,rows[1:]):
                zs=[l[0]]+[z for z in Z if l[0]<z<r[0]]+[r[0]]
                for z0,z1 in zip(zs,zs[1:]):
                    _,a,b=mix(l,r,(z0-l[0])/(r[0]-l[0]))
                    _,c,d=mix(l,r,(z1-l[0])/(r[0]-l[0]))
                    cuts=sorted({0,1}|{(j-x)/(y-x) for x,y in [(a,b),(c,d)] for j in range(20) if x<j<y})
                    def pair(t):
                        return on(z0,a+(b-a)*t,lift),on(z1,c+(d-c)*t,lift)
                    for f,t in zip(cuts,cuts[1:]):
                        p,q=pair(f)
                        u,v=pair(t)
                        m.face([p,u,v,q],color,group,(s,.75,.32))

        # Sliding quarter-light catch and the forward grab posts.
        for z in (1.134,3.103):
            m.rod(on(z,8.09,-.099),on(z,8.85,-.099),.018,'a7acb0@metal','interior',9)
            for j in (8.09,8.85):
                m.rod(on(z,j,-.104),on(z,j,-.006),.015,'68788a','interior',7)
        patch([(3.22,8.97,9.012),(4.119,8.963,9.019)],'697d8b',.008)
        m.label([on(z, j,.013) for z,j in ([(3.38,5.94),(3.38,5.22),(2.23,5.22),(2.23,5.94)]
                if s>0 else [(2.23,5.94),(2.23,5.22),(3.38,5.22),(3.38,5.94)])],
                'CRH380A-2885','111b25',WHITE,font='din')

        # Twin projector lamps within upswept, chrome-edged housings.
        patch([(4.414,13.269,13.273),(4.681,13.324,13.994),(5.14,13.697,14.817),
               (5.59,14.16,15.508),(6.033,14.643,16.129),(6.412,15.246,16.535),
               (6.62,16.167,16.793),(6.69,16.791,16.793)],'87929e',.012)
        patch([(4.565,13.412,13.415),(5.085,13.8,14.606),(5.59,14.27,15.351),
               (6.022,14.734,15.966),(6.383,15.352,16.379),(6.573,16.283,16.599),
               (6.605,16.581,16.604)],'16232f',.024)
        patch([(4.76,13.644,13.702),(5.17,14.084,14.638),(5.486,14.435,15.095)],
              'd0e6f0',.033)
        for j in range(5):
            a=4.893+j*.089
            patch([(a,13.717+j*.097,13.952+j*.138),
                   (a+.091,13.799+j*.097,14.071+j*.138)],'394d5b',.041)
        for z,j in [(5.698,14.932),(6.031,15.362),(6.315,15.764)]:
            for r,col,lift,g in [(1,'617181',.037,'body'),(.79,'a9c1cd',.044,'body'),
                                (.628,'ff3842' if z>6.3 else 'fffae3',.052,
                                 'taillight' if z>6.3 else 'headlight')]:
                patch([(z+.17*r*t,j+r*(.176*t-.437*math.sqrt(1-t*t)),j+r*(.176*t+.437*math.sqrt(1-t*t)))
                       for t in [math.sin(math.pi*i/10) for i in range(-5,6)]],col,lift,g)
        patch([(5.44,14.38,14.438),(5.973,14.958,15.115),(6.25,15.376,15.47),
               (6.462,15.961,15.99)],'edfaff',.054,'headlight')
        # Jointed wiper pivots low at the centre of the windshield.
        if s==1:
            # Parallel return arm and spring-loaded articulated blade.
            for stroke,r,c,h in [
                    ([(5.913,19),(5.493,17.771),(4.941,17.076),(4.475,16.445)],.016,'131e26',.037),
                    ([(5.899,18.728),(5.472,17.622),(4.921,16.941),(4.451,16.55)],.01,'324353',.031),
                    ([(3.791,16.685),(4.224,16.487),(4.475,16.445),(4.895,16.492),(5.257,16.687)],
                     .013,'0f1720',.048)]:
                for a,b in zip(stroke,stroke[1:]):
                    m.rod(on(*a,h),on(*b,h),r,c,n=7)
            for z,j,r in [(5.905,19,.066),(4.475,16.445,.026),(5.493,17.771,.023)]:
                m.rod(on(z,j,.003),on(z,j,.058),r,'233441',n=10)
                m.disc(on(z,j,.062),(0,1,.44),r*.52,'8193a0',n=9)
        # Narrow seams between removable equipment covers.
        for z in [1.11,2.632,6.885,7.977]:
            patch([(z,2.18,2.975),(z+.017,2.18,2.975)],'54606a',.01)
        for z in [.186,1.532,7.12]:
            for t in range(5):
                j=2.258+t*.136
                patch([(z,j,j+.066),(z+.576,j,j+.066)],'48545e',.015)

        # The front snowplough retreats under the coupler fairing.
        blade=[]
        for z,x,y in [(7.1,1.105,.37),(8.29,1.048,.343),(8.94,.944,.336),
                      (9.29,.739,.335),(9.494,.37,.342),(9.532,0,.348)]:
            blade.append([(s*u,v,root+z) for u,v in [(0,y),(.965*x,y),(x,y+.052),
                          (.939*x,.521),(.854*x,.718),(0,.748)]])
        for a,b in zip(blade,blade[1:]):
            bridge(a,b,['49545d','79858f','89949e','717d88','63717d'])
