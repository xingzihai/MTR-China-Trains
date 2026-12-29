"""CRH380B cab. Distances measured back from the centre of the coupler doors."""
from math import cos,sin,tau
from functools import lru_cache
from mesh import mul,add

NOSE=7.6
WHITE='eef1f0'
BLUE='224c9e'
MASK='16212b'
BANDS=[(1.565,WHITE),(1.665,BLUE),(1.755,WHITE),(2.865,MASK),(3.09,WHITE)]

# Setback, half breadth, lower lip, spring of upper arc, crown height.
# The cutout in the lower return exposes the leading bogie.
SECTIONS=[
 (7.60,1.420,.388,1.430,3.616),
 (6.95,1.420,.388,1.430,3.616),
 (6.76,1.420,.487,1.430,3.616),
 (6.45,1.419,.633,1.430,3.613),
 (6.05,1.417,.678,1.430,3.601),
 (5.44,1.414,.705,1.430,3.562),
 (4.90,1.408,.708,1.425,3.483),
 (4.38,1.400,.704,1.416,3.362),
 (3.90,1.387,.702,1.391,3.222),
 (3.37,1.368,.671,1.357,3.046),
 (3.03,1.350,.566,1.328,2.925),
 (2.83,1.338,.371,1.306,2.850),
 (2.47,1.311,.369,1.273,2.706),
 (1.98,1.271,.372,1.230,2.490),
 (1.58,1.219,.388,1.194,2.296),
 (1.22,1.162,.425,1.151,2.101),
 ( .92,1.098,.472,1.114,1.931),
 ( .67,1.026,.528,1.090,1.766),
 ( .47, .947,.588,1.069,1.626),
 ( .30, .856,.650,1.054,1.500),
 ( .17, .737,.715,1.045,1.390),
 ( .086,.572,.806,1.035,1.284),
 ( .034,.344,.904,1.030,1.176),
 ( .016,.133,.983,1.026,1.072),
 ( .012,.000,1.025,1.025,1.025)]  # clearance for the centre shut line

def interp(a,b,t):
    return add(mul(a,1-t),mul(b,t))

def section(d,w,base,waist,top):
    # Three very different sections: the coach roof, the dome of the
    # driving cab and the rounded blunt coupling hatch.
    coach=[(1.42,1.565),(1.42,1.665),(1.42,1.755),(1.42,2.865),
           (1.42,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),
           (1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
    coach=[(x/1.42,(y-1.43)/2.186) for x,y in coach]
    dome=[(.999,.091),(.994,.16),(.987,.229),(.957,.41),(.92,.537),
          (.861,.654),(.789,.764),(.702,.846),(.599,.907),
          (.456,.962),(.252,.990),(0,1)]
    snub=[(.996,.125),(.984,.241),(.963,.358),(.927,.50),(.879,.618),
          (.817,.731),(.732,.829),(.632,.894),(.518,.939),(.372,.972),
          (.195,.993),(0,1)]
    shell=[(0,0),(.813,0),(.925,.086),(.985,.318),(.998,.533),(1,1)]
    snout=[(0,0),(.49,.058),(.735,.182),(.895,.399),(.977,.702),(1,1)]
    a=max(0,min(1,(7.6-d)/4.55))
    b=max(0,min(1,(2.55-d)/2.55))
    low=[interp(p,q,b) for p,q in zip(shell,snout)]
    high=[interp(interp(p,q,a),r,b) for p,q,r in zip(coach,dome,snub)]
    return ([(x*w,base+t*(waist-base),d) for x,t in low]+
            [(x*w,waist+t*(top-waist),d) for x,t in high])

def projection(triangles,axis):
    # Orthographic intersection with the actual rendered triangles. Decals
    # remain in contact even on the fast-changing radius around the headlights.
    axes=[i for i in range(3) if i!=axis]
    u,v=axes
    maps={}
    # Grid-indexed reprojection keeps trim lookup local on the denser loft.
    for a,b,c in triangles:
        x,y=b[u]-a[u],b[v]-a[v]
        p,q=c[u]-a[u],c[v]-a[v]
        det=x*q-p*y
        if abs(det)<1e-10: continue
        qmap=(min(a[u],b[u],c[u]),max(a[u],b[u],c[u]),
                     min(a[v],b[v],c[v]),max(a[v],b[v],c[v]),a[u],a[v],
                     q/det,-p/det,-y/det,x/det,a[axis],b[axis]-a[axis],c[axis]-a[axis])
        for i in range(int(qmap[0]*6),int(qmap[1]*6)+1):
            for j in range(int(qmap[2]*6),int(qmap[3]*6)+1):
                maps.setdefault((i,j),[]).append(qmap)
    @lru_cache(None)
    def depth(s,t):
        z=[]
        for lo,hi,bot,top,x,y,a,b,c,d,f,g,h in maps.get((int(s*6),int(t*6)),()):
            if lo-1e-7<=s<=hi+1e-7 and bot-1e-7<=t<=top+1e-7:
                i=(s-x)*a+(t-y)*b
                j=(s-x)*c+(t-y)*d
                if i>=-1e-6 and j>=-1e-6 and i+j<=1.000001:
                    z.append(f+g*i+h*j)
        if not z: raise ValueError(('Outside cab',axis,s,t))
        return min(z) if axis==2 else max(z)
    return depth

def _curve(points):
    """Monotonic cubic Hermite spline, preserving flat and reversing tangents."""
    from bisect import bisect_right
    x=[p[0] for p in points]
    h=[b-a for a,b in zip(x,x[1:])]
    slopes=[]
    for v in list(zip(*points))[1:]:
        deltas=[(b-a)/d for a,b,d in zip(v,v[1:],h)]
        m=[deltas[0]]
        for a,b,t,u in zip(deltas,deltas[1:],h,h[1:]):
            m.append(0 if a*b<=0 else 3*(t+u)/((t+2*u)/a+(u+2*t)/b))
        m.append(deltas[-1])
        slopes.append((v,m))
    def at(k):
        t=max(x[0],min(x[-1],k))
        j=min(len(h)-1,bisect_right(x,t)-1)
        a=(t-x[j])/h[j]
        s=a*a*(3-2*a)
        return tuple(v[j]*(1-s)+v[j+1]*s+h[j]*a*(1-a)*((1-a)*m[j]-a*m[j+1]) for v,m in slopes)
    return at

def _ribbon(start,side,top,tip):
    """Fixed correspondence of steel, rubber and glazing on successive shells.
    Zero-width strips at both rounded ends of a window close the surrounding
    frame without a backing panel or an overlapping decal behind the glass.
    """
    outer,bottom,upper,brow=side
    mask,window=top
    # An opening pinches to one contact line between neighbouring panes.
    if upper<bottom:upper=bottom=(upper+bottom)*.5
    # A UV-stable rubber reveal against the two pieces of laminated glass.
    rim=min(.068,.22*(upper-bottom))
    rim2=min(.078,.17*(tip-window))
    layers=[(outer,2,'paint'),(bottom,1,'mask'),(bottom+rim,1,'gasket'),
            (upper-rim,3,'side'),(upper,1,'gasket'),(brow,1,'mask'),
            (mask,6,'paint'),(window,3,'visor'),(window+rim2,1,'gasket'),
            (tip,6,'wind')]
    indexes=[start]
    bands=[]
    for target,count,kind in layers:
        lo=indexes[-1]
        assert target+1.e-6>=lo,(side,top,lo,target)
        indexes.extend(lo+(target-lo)*(i+1)/count for i in range(count))
        bands.extend([kind]*count)
    return indexes,bands

def _skin(m,pa,pb,bands,white,visor,mask,header=False,lined=True):
    """Paired opaque panels and glazing. pa/pb coordinates are world xyz."""
    def inside(p):
        x,y,z=p
        return x*.981,y-.021,z
    for k,band in enumerate(bands):
        corners=[pa[k],pa[k+1],pb[k+1],pb[k]]
        if max(abs(q[0]) for q in corners)<1e-7: continue
        if corners[0]==corners[1] and corners[2]==corners[3]: continue
        s=-1 if sum(p[0] for p in corners)<0 else 1
        if s<0:corners=[corners[i] for i in (0,3,2,1)]
        clear=band in ('wind','side')
        dark=header and band=='wind'
        if clear:
            m.face(corners,'1b344b9c' if dark else ('2440576b' if band=='wind' else '25435776'),'glass')
        else:
            m.face(corners,{'paint':white,'visor':visor,'mask':mask,'gasket':'0e1922'}[band])
        if lined:
            lining={'paint':'a5b3bf','mask':'394957','visor':'273543','gasket':'141b23'}
            m.face([inside(p) for p in corners[::-1]],('789cbd50' if dark else '84abc620') if clear else lining[band],
                   'glass' if clear else 'interior')

def _liner(m,root,depth,span):
    """Padded instrument shelf, defogger plenum and wall skirts inside the cab."""
    g='interior'
    z=root+depth
    for s in (-1,1):
        # Keep all equipment clear of the walking line and control levers.
        m.box(s*.991,1.0,root+.014,s*1.233,1.346,z+.14,'465765',g)
        m.box(s*.971,1.339,root+.019,s*1.218,1.39,z+.17,'768590',g)
        for i in range(6):
            m.box(s*.987,1.128+i*.023,z-.864,s*.991,1.139+i*.023,z-.298,'1f2c35',g)
        m.rod((s*.957,1.09,root+.334),(s*.957,1.806,root+.334),.022,'a7acb0@metal',g,8)
        for h in (1.09,1.806):
            m.rod((s*.957,h,root+.334),(s*1.26,h,root+.334),.017,'7c8c96',g,7)
        # A pair of recessed luminaires behind the curved headliner.
        m.box(s*.334,3.124,root+.28,s*.539,3.169,root+1.264,'7d8a96',g)
        m.box(s*.355,3.116,root+.31,s*.518,3.124,root+1.235,'f1f1dd','light')
    m.box(-.764,3.162,root,.764,3.303,root+1.49,'cad0ce',g)
    # Service hood rises to meet the glass sill. The cowl hides the coupler
    # from the cab, but remains below the forward view in a standing pose.
    start=z+.256
    end=root+span
    width=.904 if depth>4 else 1.078
    for x,X in zip((-1,-.53,0,.53),(-.53,0,.53,1)):
        # Use four separately mapped pads across the width.
        m.face([(x*1.218,1.676,start),(X*1.218,1.676,start),
                (X*width,2.102,end),(x*width,2.102,end)],'282828@leather',g,(0,1,-1))
    m.box(-1.206,.991,start,1.206,1.675,start+.047,'2b3944',g)
    for s in (-1,1):
        for j in range(4):
            t=.638+.044*j
            Z=start+(end-start)*t
            h=1.68+.426*t
            m.rod((s*.251,h,Z),(s*.775,h,Z),.011,'0f1d29',g,6)

def desk(key):
    return 4.22,0.

# Outlines in radial profile coordinates. Positive setback points aft.
_SIDE=_curve([
 (2.875,9.89,9.89,9.89,9.89),(2.956,9.29,9.51,9.51,10.17),
 (3.08,8.14,8.84,10.16,10.6),(3.28,7.42,7.87,10.47,10.81),
 (3.79,7.17,7.66,10.58,10.98),(4.37,7.07,7.56,10.22,10.57),
 (4.53,7.04,7.56,10.13,10.49),(4.59,7.08,8.78,8.78,10.47),
 (4.69,7.08,8.78,8.78,10.43),(4.77,7.08,7.79,10.,10.4),
 (5.45,7.25,7.98,9.55,9.97),(6.02,7.47,8.02,9.31,9.7),
 (6.10,7.52,8.07,9.23,9.64),(6.16,7.57,8.70,8.70,9.61),
 (6.53,7.65,8.70,8.70,9.49),(6.60,7.68,8.11,9.06,9.47),
 (6.95,7.76,8.09,8.99,9.33),(7.47,7.94,8.08,8.923,9.08),
 (7.53,7.98,8.51,8.51,9.031),(7.60,8.,8.51,8.51,9.)])
_WIND=_curve([
 (1.68,17,17),(1.706,15.85,17),(1.74,15.24,17),
 (1.78,14.81,16.03),(1.81,14.55,15.56),(1.9,13.94,14.73),
 (2.04,13.37,14.02),(2.21,13.03,13.56),(2.45,12.57,13.13),
 (2.63,12.31,13.05),(2.77,12.14,13.23),(2.898,12.03,13.69),
 (3.012,11.99,14.49),(3.11,12.,15.46),(3.135,12.015,16.14),
 (3.15,12.02,17),(3.34,12.29,17),(3.57,13.4,17),(3.78,14.8,17),
 (3.835,16.01,17),(3.862,17,17)])
_PROFILE_B=_curve([((d-.012)**.5,*params) for d,*params in reversed(SECTIONS)])

def _loft(m,end):
    steps=sorted(set([d for d,*rest in SECTIONS]+[
         7.53,7.50,7.47,6.60,6.562,6.53,6.16,6.10,4.77,4.735,4.69,4.59,4.56,4.53,4.19,
         3.862,3.835,3.78,3.57,3.28,3.15,3.135,3.11,3.08,2.956,2.875,2.78,2.63,2.21,
         1.90,1.81,1.78,1.74,1.706,1.68,1.39,1.059,.78,.56,.375,.226,
         .123,.055,.022,.013,.0123]),reverse=True)
    old=None
    triangles=[]
    for d in steps:
        base=section(d,*_PROFILE_B((d-.012)**.5))
        # Fair both the shoulder and the lip independently of the radii
        # on the coupling cover. Do not round away the flat carriage seam.
        cross=_curve([(i,x,y) for i,(x,y,_) in enumerate(base)])
        side=_SIDE(d)
        indexes,bands=_ribbon(5,side,_WIND(d),17.)
        # The underside turns through a right angle in the last half metre.
        # Keep the same edge samples for decal projection and the visible skin.
        inner=[j/3 for j in range(15)]
        row=[(*cross(j),d) for j in inner+indexes]
        if old:
            for j in range(len(row)-1):
                pts=[old[j],old[j+1],row[j+1],row[j]]
                triangles.extend(([pts[0],pts[1],pts[2]],[pts[0],pts[2],pts[3]]))
            for s in (-1,1):
                pa=[(s*x,y,end-k) for x,y,k in old]
                pb=[(s*x,y,end-k) for x,y,k in row]
                lower=['576472','83909a','acb8c1','c6cfd4','e0e6e8']
                for j,k in enumerate(inner):
                    c=lower[int(k)] if d>=1.58 else WHITE
                    pts=[pa[j],pa[j+1],pb[j+1],pb[j]]
                    m.face(pts if s>0 else [pts[k] for k in (0,3,2,1)],c)
                _skin(m,pa[len(inner):],pb[len(inner):],bands,WHITE,'0e1d36',MASK,d>=2.78,d>=1.68)
        old=row
    return triangles


def front(m,root,end):
    assert abs(end-root-NOSE)<.001
    _liner(m,root,desk('crh380b')[0],5.828)
    triangles=_loft(m,end)
    xs,ys,ds=[projection(triangles,k) for k in range(3)]
    def top(x,d,h):
        return x,ys(abs(x),d)+h,end-d
    def face(x,y,h):
        return x,y,end-ds(abs(x),y)+h
    def paint(project,rows,col,lift,n=2,group='body',normal=(0,1,1)):
        # The first ordinate of each strip is the longitudinal or vertical
        # station. The remaining pair defines the two lateral limits.
        previous=None
        for station,lo,hi in rows:
            ring=[project(lo+(hi-lo)*j/n,station,lift) for j in range(n+1)]
            if previous:
                for j in range(n):
                    m.face([previous[j],previous[j+1],ring[j+1],ring[j]],col,group,normal)
            previous=ring

    def lamp(x,y,r,c,h,group='body',n=20):
        m.face([face(x+r*cos(tau*j/n),y+r*sin(tau*j/n),h) for j in range(n)],
               c,group,(0,.5,1))

    for s in [-1,1]:
        def side(y,d,h):
            return s*(xs(y,d)+h),y,end-d
        def panel(rows,col,lift,n=1):
            paint(side,rows,col,lift,n,normal=(s,.35,.45))
        def hood(rows,col,lift,n=5):
            paint(top,[(d,0,s*x) for d,x in rows],col,lift,n)

        # Long swept blue check and tapering side glass, both independent
        # from the broad white pillars around the front window.
        panel([(7.60,1.565,1.665),(6.42,1.565,1.665),(5.43,1.552,1.652),
               (4.73,1.526,1.619),(4.02,1.483,1.572),(3.38,1.422,1.504),
               (2.84,1.36,1.439),(2.4,1.305,1.374),(1.93,1.247,1.308),
               (1.65,1.214,1.27),(1.40,1.18,1.183)],BLUE,.009)
        panel([(1.40,1.18,1.183),(1.64,1.224,1.375),(1.83,1.249,1.505),
               (2.07,1.48,1.654),(2.36,1.696,1.805),(2.61,1.868,1.919),
               (2.77,1.987,1.992)],BLUE,.012,2)
        # Sliding side-window divider and fixed grab moulding.
        panel([(3.857,1.726,2.546),(3.895,1.728,2.561)],'172630',.012,6)
        panel([(3.868,1.752,2.515),(3.878,1.752,2.523)],'758390',.016,6)
        # Side access covers below the pilot's window.
        panel([(7.59,.981,1.002),(6.3,.981,1.002),(5.44,.981,1.002),
               (4.9,.981,1.002),(4.38,.981,1.002),(3.9,.981,1.002),
               (3.37,.981,1.002),(2.84,.981,1.002),(2.48,.981,1.002),
               (1.97,.981,1.002)],'84929c',.012)
        for d in (2.03,2.64,3.95,5.46,6.46,7.45):
            lo=.755 if 2.7<d<6.55 else .52
            panel([(d-.007,lo,.985),(d+.007,lo,.985)],'8d999f',.018,5)
            m.disc(side(.918,d+.072,.024),(s,0,0),.022,'596878',n=6)
        for j in range(7):
            d=7.04+.045*j
            panel([(d,.52,.869),(d+.03,.52,.869)],'465662',.022,4)
        m.label([side(y,6.944+s*u,.013) for u,y in
                 [(-.583,1.433),(-.583,1.267),(.583,1.267),(.583,1.433)]],
                 'CRH380B-5678','253249',WHITE,font='din')

        # Silver cheek, midnight-blue upper mask, one-piece panoramic screen.
        hood([(1.11,.045),(1.15,.369),(1.24,.604),(1.38,.757),
              (1.58,.866),(1.678,.902)],'a3b2c1',.013,9)
        paint(top,[(d,s*j,s*k) for d,j,k in
                   [(1.676,.005,.902),(1.71,.404,.91),(1.747,.565,.916),
                    (1.8,.663,.924),(1.9,.786,.942),(2.04,.877,.937),(2.13,.928,.931)]],
              'a3b2c1',.013,3)
        hood([(1.12,.152),(1.25,.16),(1.58,.186),(1.68,.19)],'8093a3',.032,2)
        # Front vertically nested high beam and marker in a swept socket.
        def recess(rows,c,h):
            paint(face,[(y,s*u,s*v) for y,u,v in rows],c,h,3)
        recess([(1.403,.368,.593),(1.536,.402,.669),(1.66,.448,.746),
                (1.79,.509,.815),(1.828,.561,.811),(1.842,.704,.792)],'586d7b',.012)
        recess([(1.425,.398,.586),(1.535,.427,.647),(1.664,.475,.723),
                (1.787,.525,.783),(1.808,.55,.788)],'9caeb7',.025)
        for x,y,r,tail in [(.633,1.715,.086,False),(.521,1.52,.084,True)]:
            lamp(s*x,y,r+.023,'253847',.040)
            lamp(s*x,y,r+.017,'506071',.044)
            lamp(s*x,y,r+.01,'a7acb0@metal',.049)
            lamp(s*x,y,r+.003,'dfe9eb',.055)
            lamp(s*x,y,r-.011,'587382' if tail else 'fff0c3',.064,'body' if tail else 'headlight')
            if tail:
                for k in (-1,0,1):
                    half=.041 if k else .056
                    mid=y+k*.032
                    recess([(mid-.006,x-half,x+half),(mid+.006,x-half,x+half)],'c9d9dd',.071)
                lamp(s*x,y,r-.017,'ff2e39',.082,'taillight')
        # Coupler cover, pressed shut line with a rounded corner.
        hatch=[(0,.657),(.16,.657),(.32,.661),(.48,.682),(.64,.748),
               (.751,.824),(.812,.91),(.843,1.017),(.837,1.127),(.795,1.23),
               (.702,1.316),(.583,1.351),(.424,1.37),(.216,1.379),(0,1.38)]
        from detail.loft import rounded
        from detail.parts import bend
        outline=rounded(hatch,[4]*(len(hatch)-1),flat=(1,))
        bend(m,[face(s*x,y,.0065) for x,y in outline],.0056,'758492',g='body',n=6)
    lamp(0,2.159,.123,'263745',.066)
    lamp(0,2.159,.114,'4c6271',.072)
    lamp(0,2.159,.103,'a7acb0@metal',.079)
    lamp(0,2.159,.094,'d7e1e2',.082)
    lamp(0,2.159,.079,'fff3cd',.092,'headlight')
    # Sample the actual tangent through the crown of the centre gasket.
    lip=[.661+i*.0092 for i in range(79)]
    paint(face,[(a,-.005,.005) for a in lip],'75818a',.008,1)
    for x,letter in zip((-.48,0,.48),'和谐号'):
        m.label([face(x+u,y,.021) for u,y in
                 [(-.096,2.006),(-.096,1.853),(.096,1.853),(.096,2.006)]],
                letter,'26394a',WHITE,font='serif')
    # Single centred pantograph wiper, articulated along the curved glass.
    def arm(path,r,col,h):
        for a,b in zip(path,path[1:]):
            m.rod(top(*a,h),top(*b,h),r,col,n=5)
    arm([(-.065,1.68),(.256,1.851),(.544,2.061),(.645,2.223)],.016,'101c23',.054)
    arm([(.756,1.984),(.698,2.126),(.601,2.28),(.464,2.466),(.38,2.584)],.021,'101a20',.033)
    m.rod(top(0,1.715,.014),top(0,1.715,.069),.057,'263342')
    arm([(-.046,1.658),(.274,1.823),(.569,2.035),(.661,2.203)],.009,'394656',.058)
    for x,d in ((-.065,1.68),(.645,2.223)):
        p=top(x,d,.035)
        m.rod(p,top(x,d,.081),.029,'34424f',n=9)
        m.disc(top(x,d,.083),(0,1,0),.017,'a7acb0@metal',n=9)
    # Thin white pilot below the fixed front skirt.
    edge=[(0,.62),(.46,.692),(.779,.86),(1.009,1.181),(1.123,1.692),(1.16,2.782)]
    for s in (-1,1):
        for (x,d),(u,f) in zip(edge,edge[1:]):
            lip=[(s*x,.315,end-d),(s*u,.315,end-f),
                 (s*u*.95,.58,end-f-.135),(s*x*.95,.58,end-d-.135)]
            m.face(lip,'bcc9d0',normal=(s,0,1))
            m.face(lip[:2]+[(v,.296,z) for v,y,z in lip[1::-1]],'758795',normal=(s,0,1))
            m.face(lip[:2]+[(0,.315,end-f),(0,.315,end-d)],'606f7a',normal=(0,-1,0))
