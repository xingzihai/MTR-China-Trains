"""CRH3C. A short Velaro cab, with a horn grille and projecting guide pin."""
import math
from mesh import add, mul, unit

NOSE = 6.34
WHITE = 'edf0f1'
BLUE = '1754a4'
BLACK = '16212b'
BANDS = [(1.55, WHITE), (1.655, BLUE), (1.754, WHITE), (2.79, BLACK), (3.09, WHITE)]

def desk(key):
    return (4.02,0.)


def sample(rows,t):
    """Slope-limited Hermite interpolation. Profiles are in station coordinates."""
    i=min(max(int(t),0),len(rows)-2)
    u=t-i
    if u==0:return rows[i]
    if u==1:return rows[i+1]
    prev,p,q,nxt=rows[max(0,i-1)],rows[i],rows[i+1],rows[min(i+2,len(rows)-1)]
    def slope(a,b):
        return 2*a*b/(a+b) if a*b>0 else 0.
    return tuple(x+(y-x)*u*u*(3-2*u)+u*(1-u)*((1-u)*slope(x-w,y-x)-u*slope(y-x,z-y))
                 for w,x,y,z in zip(prev,p,q,nxt))


def profile(grid,t):
    return [sample(column,t) for column in grid]


def interpolate(knots,t):
    """C1 interpolation over nonuniform knots, with no overshoot at extrema."""
    if t<=knots[0][0]:return knots[0][1]
    if t>=knots[-1][0]:return knots[-1][1]
    k=next(i for i in range(len(knots)-1) if t<=knots[i+1][0])
    x,y=knots[k];a,b=knots[k+1]
    u=(t-x)/(a-x)
    def slope(i):
        if i==0 or i==len(knots)-1:return 0.
        j,e=knots[i-1];p,q=knots[i];h,r=knots[i+1]
        d=(q-e)/(p-j);f=(r-q)/(h-p)
        return 2*d*f/(d+f) if d*f>0 else 0.
    return y+(b-y)*u*u*(3-2*u)+(a-x)*u*(1-u)*((1-u)*slope(k)-u*slope(k+1))


def panel(m,s,root,p,q,r,t,col,up,liner=True):
    """Outer skin plus the corresponding inward surface. Glazing replaces both."""
    poly=[p,q,r,t]
    normal=(s,up,.94)
    if col.startswith('#'):
        glass=col[1:]
        m.face(poly,glass,'glass',normal)
        # The optical layers sit on parallel sections of the same loft.
        m.face([(x*.996,y-.006,max(root,z-.005)) for x,y,z in poly],
               '567d9150' if glass.endswith('93') else '88a8be24','glass',(-s,-up,-.94))
        return
    m.face(poly,col,normal=normal)
    if liner and max(pt[1] for pt in poly)>1:
        frame=col in ('141d25','111820','19232e','151e27')
        shade='27313b' if frame else '313e4c' if up>.6 else '475765'
        m.face([(x*.996,y-.006,max(root,z-.005)) for x,y,z in poly],shade,'interior',(-s,-up,-.94))


def binnacle(m,root,desk_z,tip,ymax):
    # An upholstered crash pad closes the area in front of the instrument bridge.
    z=root+desk_z
    rings=[(z+.255,.96,1.586),(z+.39,.967,1.806),
           (root+tip-.16,.797,ymax-.045),(root+tip,.703,ymax)]
    for (a,w,y),(b,W,Y) in zip(rings,rings[1:]):
        m.face([(-w,y,a),(w,y,a),(W,Y,b),(-W,Y,b)],'29333f@leather','interior',(0,1,-.2))
        for f in (-1,1):
            m.face([(f*w,y,a),(f*W,Y,b),(f*W,1,b),(f*w,1,a)],'303a43','interior',(f,0,0))
    m.box(-.974,1,z+.24,.974,1.58,z+.263,'333d48','interior')
    for f in (-1,1):
        # Flush demister outlets, with a bevel on either side of the diffuser.
        def point(x,t,lift=.007):
            (_,_,a),(B,_,b)=rings[1:3]
            return (x*f,a+lift+(b-a)*t,z+.39+(B-z-.39)*t)
        for t,u,c in [(.675,.758,'53616d'),(.682,.751,'121a20')]:
            m.face([point(x,v,.005 if t==.675 else .006) for x,v in ((.22,t),(.708,t),(.708,u),(.22,u))],c,'interior',(0,1,-.2))
        for i in range(15):
            x=.24+i*.031
            m.rod(point(x,.681),point(x,.753),.004,'52616c','interior',n=4)
        # Recessed cab strip lights and the driver-side handhold.
        m.box(.572*f,3.146,root+.191,.749*f,3.168,root+1.166,'b9c3cc','interior')
        m.box(.599*f,3.138,root+.215,.716*f,3.15,root+1.134,'f8efde','light')
        m.rod((f*1.288,1.39,root+.331),(f*1.288,2.38,root+.331),.018,'a7acb0@metal','interior')
        for y in (1.39,2.38):
            m.rod((f*1.288,y,root+.331),(f*1.399,y,root+.331),.018,'64717b','interior')
        # Narrow safety orange snap lock and a rounded bead at the panel edge.
        m.rod((.705*f,1.818,z+.391),(.202*f,1.818,z+.391),.012,'49565f','interior',n=6)
        m.box(f*.747,1.814,z+.406,f*.783,1.842,z+.433,'e5965b','interior')
    m.box(-1.26,3.17,root,1.26,3.233,root+1.271,'b4bec5','interior')
    m.box(-1.029,.99,z+.245,1.029,1,root+tip,'3e4b53','interior')


def mix(a,b,f):
    return add(mul(a,1-f),mul(b,f))


def dress(m,sections,s):
    grid=list(zip(*sections))
    def point(i,j,h):
        p=sample(profile(grid,i),j)
        tilt=min(1,max(0,(j-8)/6))
        return add(p,mul(unit((s*(1-tilt),tilt,max(0,(i-4)/12))),h))

    def patch(rows,c,h=.012,g='body',n=1):
        for a,b in zip(rows,rows[1:]):
            steps=max(1,math.ceil((b[0]-a[0])*1.75))
            for k in range(steps+1):
                i,j,t=mix(a,b,k/steps)
                row=[point(i,j+(t-j)*l/n,h) for l in range(n+1)]
                if k:
                    for l in range(n):
                        m.face([prev[l],prev[l+1],row[l+1],row[l]],c,g,(s,1,1))
                prev=row

    # The side mask ends at a sloping white A-pillar above the blue arrow.
    patch([(9.73,6.88,6.92),(11.45,5.494,6.145),(12.0,4.79,5.82),
           (12.709,4,4)],BLUE,.012,n=2)
    patch([(11.951,4,5),(12.709,4,4)],BLUE,.009)
    # Articulated, parked wiper. The blade follows the curvature of the
    # windscreen while staying clear of the driver's sight line.
    if s==1:
        def blade(t):
            return point(9.82+3.89*t,12.62+1.035*t,.042)
        for k in range(8):
            m.rod(blade(k/8),blade((k+1)/8),.016,'0b1015',n=5)
        a=point(14.185,14.04,.055)
        b=point(13.39,13.74,.121)
        c=add(blade(.53),(0,.027,.012))
        m.rod(point(14.185,14.04,.012),a,.041,'222e34',n=10)
        m.rod(a,b,.021,'28333e')
        m.rod(b,c,.014,'151c22')
        m.rod(add(b,(.034,0,0)),add(c,(.034,0,0)),.009,'364047',n=5)
        m.rod(blade(.53),c,.026,'2f3b40')
    # Vertical light units set into the steep part of the nose. Each one
    # contains an outer lamp strip and seven slats over the horn aperture.
    def lamp(rows,*args,**kwargs):
        # Compensate for the shrinking section towards the tip. In a head-on
        # view the long edges of the lights should be nearly vertical.
        patch([(i,a+.414*(16.73-i),b+.332*(16.73-i))
              for i,a,b in rows],*args,**kwargs)
    lamp([(14.742,7.74,9.712),(14.924,7.572,10.227),(16.38,7.346,10.545),
           (17.276,7.577,10.626),(17.415,7.932,10.605)],'4d5c63',.014,n=5)
    lamp([(14.86,7.804,9.722),(15.016,7.758,10.13),(16.374,7.524,10.43),
           (17.312,7.748,10.51)],'b7c5c9',.027,n=5)
    for k in range(7):
        i=15.056+k*.31
        j=8.96+.064*k
        lamp([(i,j,j+1.089),(i+.177,j+.038,j+1.105)],'263646',.047,n=2)
    lamp([(14.957,7.93,8.212),(15.224,7.827,8.759),
           (16.456,7.69,8.998),(17.212,7.879,9.142)],'899faa',.043,n=2)
    lamp([(15.131,7.942,8.254),(15.36,7.975,8.583),(16.433,7.86,8.846),
           (17.137,8.032,8.962)],'fff7db',.057,'headlight',2)
    lamp([(16.224,7.818,8.812),(17.128,7.973,9.001)],'fa2e22',.069,'taillight',2)
    patch([(14.087,14.543,15),(14.321,14.248,15),(14.949,14.274,15),
           (15.123,14.561,15)],'63717d',.029,n=2)
    patch([(14.237,14.745,15),(14.436,14.444,15),(14.853,14.454,15),
           (15.011,14.793,15)],'fff7de',.047,'headlight',2)

    # Fluted lens edges and a real stainless periphery on the pilot lamps.
    for i in (15.621,15.958,16.302,16.652):
        lamp([(i,7.878,8.745),(i+.032,7.882,8.744)],'a0afb8',.061)
    # Split lettering at the centreline and interpolate UVs over the curved skin.
    uv=m.atlas.lettering('和谐号','1b2530',WHITE,'serif')
    for row in range(6):
        for col in range(8):
            pts=[]
            corners=[]
            for u,v in ((col,row),(col+1,row),(col+1,row+1),(col,row+1)):
                x,y=u/8,v/6
                pts.append(point(15.345+1.022*y-.477*x*x,15-x*(3.481+.34*y),.005))
                corners.append(mix(mix(uv[0],uv[3],.5+s*x/2),mix(uv[1],uv[2],.5+s*x/2),y))
            m.face(pts,None,normal=(0,1,1),uv=corners)
    # Fairing perimeter, centre seam and removable skirt.
    patch([(13.925,2.807,3.05),(14.37,1.952,2.035),(15.007,1.258,1.353),
           (17.36,1.016,1.123),(18.87,1.02,1.103)],'7e8992',.011)
    patch([(13.925,2.807,3.05),(14.263,4.127,4.361),(15.517,5.425,5.605),
           (17.434,6.598,6.803)],'7e8992',.013)
    patch([(17.385,6.567,6.988),(17.672,8.51,8.799),
           (17.959,11.523,11.878),(18.007,13.633,14.289),(18.084,14.868,15)],'64727d',.013)
    patch([(18.01,13.94,15),(18.071,13.94,15)],'64727d',.016)
    patch([(1,2.907,2.975),(8,2.907,2.975),(13.975,2.907,2.975)],'7e8992',.011)
    for i in (7.748,8.563,9.38,10.183,11.023,11.839):
        patch([(i,2.534,2.712),(i+.13,2.534,2.712)],'555e65',.012)
# Longitudinal sections from the driver's partition towards the pin.
# z, half-width, base, sill, stripe lower/upper, cab window sill,
# side window header, shoulder and centre height.
SECTIONS = [
 (0,    1.420, .388, .91, 1.55, 1.655,1.754, 2.79,  3.09, 3.616),
 (.37,  1.420, .615, .91, 1.55, 1.655,1.754, 2.79,  3.09, 3.616),
 (.79,  1.420, .67,  .91, 1.55, 1.655,1.754, 2.79,  3.09, 3.616),
 (1.18, 1.420, .68,  .91, 1.55, 1.655,1.754, 2.79,  3.09, 3.613),
 (1.63, 1.420, .68,  .91, 1.55, 1.655,1.754, 2.776, 3.08, 3.604),
 (2.04, 1.419, .68,  .91, 1.546,1.651,1.75,  2.748, 3.05, 3.589),
 (2.46, 1.416, .68,  .91, 1.532,1.637,1.736, 2.701, 3.01, 3.564),
 (2.88, 1.405, .68,  .91, 1.506,1.611,1.71,  2.629, 2.935,3.52),
 (3.24, 1.391, .59,  .91, 1.464,1.569,1.668, 2.515, 2.83, 3.466),
 (3.61, 1.367, .469, .91, 1.404,1.509,1.608, 2.37,  2.69, 3.365),
 (4.00, 1.334, .461, .91, 1.338,1.443,1.542, 2.194, 2.513,3.228),
 (4.33, 1.295, .461, .91, 1.28, 1.385,1.487, 2.023, 2.316,3.067),
 (4.65, 1.242, .462, .91, 1.216,1.321,1.412, 1.861, 2.124,2.868),
 (4.95, 1.177, .465, .91, 1.172,1.265,1.354, 1.692, 1.931,2.658),
 (5.21, 1.098, .468, .91, 1.134,1.23, 1.318, 1.536, 1.742,2.445),
 (5.48,  .995, .476, .91, 1.096,1.189,1.266, 1.424, 1.579,2.179),
 (5.71,  .876, .489, .91, 1.041,1.132,1.203, 1.31,  1.421,1.925),
 (5.88,  .757, .513, .90, .972, 1.063,1.116, 1.214, 1.308,1.711),
 (6.00,  .632, .557, .86, .935, 1.019,1.058, 1.141, 1.235,1.514),
 (6.09,  .484, .636, .85, .912, .973, 1.006, 1.078, 1.167,1.322),
 (6.15,  .333, .724, .87, .925, .966, .987,  1.031, 1.079,1.178),
 (6.19,  .135, .838, .91, .942, .964, .979,  1.003, 1.02, 1.057),
]

def front(m,root,end):
    assert abs(end-root-NOSE)<.02
    # Ease the constant-section roof into a continuously curved brow.
    roof=[(1.42,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),
          (1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
    rounded=[(.908,0),(.849,.205),(.757,.426),(.646,.621),
             (.503,.799),(.342,.921),(.171,.979),(0,1)]
    for s in (-1,1):
        sections=[]
        for z,w,y,r,l,h,a,b,d,c in SECTIONS:
            t=min(1,max(0,(z-1.5)/2.66))
            k=min(1,max(0,(z-3)/2.55))
            side=[(0,y),((.798-.324*k)*w,y),((.955-.142*k)*w,y+.274*(r-y)),
                  ((1-.046*k)*w,r),(w,l),((1-.01*t)*w,h),
                  ((1-.022*t)*w,a),((1-.065*t)*w,b)]
            for (x,v),(u,q) in zip(roof,rounded):
                side.append((w*((1-t)*x/1.42+t*u),d+(c-d)*((1-t)*(v-3.09)/.526+t*q)))
            sections.append([(s*x,v,root+z) for x,v in side])
        grid=list(zip(*sections))
        # Separate upper and lower limits for each seal and glass band. By
        # letting the strips taper to zero there is no hidden cap behind glass.
        stations=sorted({i*.5 for i in range(43)}|{2.86,3.08,6.29,6.41,7.21,7.66,8.79,13.81,14.04,14.28,14.79})
        prev=None
        for i in stations:
            row=profile(grid,i)
            def edge(keys):
                return min(15,max(8,interpolate(keys,i)))
            apron=edge([(8.5,15),(9.1,10.5),(11,8.93),(12.7,9.57),(13.8,10.59),
                        (14.49,12.13),(14.78,13.91),(14.88,15)])
            seal=edge([(7.21,15),(7.5,11.07),(8.5,9.68),(9.46,9.19),(10.47,9.13),
                       (11.61,9.62),(12.7,10.31),(13.64,11.51),(14.04,12.54),(14.28,15)])
            pane=edge([(7.66,15),(8,11.98),(8.47,10.5),(9.5,9.72),(10.47,9.575),
                       (11.28,9.95),(12.52,10.85),(13.31,11.93),(13.81,13.22),(14.04,15)])
            seal=min(seal,pane)
            apron=min(apron,seal)
            lo=interpolate([(2.86,6.54),(3.08,6.125),(6.18,6.093),(8.04,6.134),(8.79,6.829)],i)
            hi=interpolate([(2.86,6.54),(3.08,6.864),(6.18,6.911),(8.04,6.873),(8.79,6.829)],i)
            # Line up every boundary across both sides of each successive ring.
            runs=[0,.5,1,1.5,2,2.5,3,4,5,6,lo,hi,7,8]
            for target,n in [(apron,7),(seal,1),(pane,1),(15,6)]:
                initial=runs[-1]
                runs.extend(initial+(target-initial)*k/n for k in range(1,n+1))
            ring=[sample(row,j) for j in runs]
            if prev:
                mid=(i+last)/2
                side_win=2.86<mid<8.79 and not 6.29<mid<6.41
                colors=(['879397','879397','ced4d7','ced4d7','e1e5e6','e1e5e6'] if i<=14 else [WHITE]*6)
                side_trim=BLACK if mid<=8.79 else WHITE
                glass='#233d5193' if mid<=10.7 else '#2c506872'
                colors += [WHITE,BLUE if mid<12 else WHITE,WHITE,side_trim,
                           '#263f5467' if side_win else '141d25' if mid<=8.79 else WHITE,
                           side_trim,WHITE]+[WHITE]*7+['bac3ca','141d25']+[glass]*6
                for k,col in enumerate(colors):
                    panel(m,s,root,prev[k],prev[k+1],ring[k+1],ring[k],col,
                          -1 if k<4 else 0 if k<13 else 1,liner=mid<14.5)
            prev=ring
            last=i
        m.face(sections[-1],WHITE,normal=(0,0,1))
        dress(m,sections,s)
    binnacle(m,root,desk('crh3c')[0],5.153,1.98)
    # Guide pin and recessed skirt lip below the coupler cover.
    for radius,z,d,c in [(.081,6.075,6.179,'45515c'),(.052,6.15,6.334,'596068@metal')]:
        m.rod((0,.898,root+z),(0,.898,root+d),radius,c,n=10)
    m.disc((0,.898,root+6.335),(0,0,1),.036,'25303b')
    for s in (-1,1):
        for a,b in ((0,.52),(.52,.83)):
            m.face([(s*x,y,root+5.493-x*.594) for x,y in
                    ((a,.281),(a,.53),(b,.53),(b,.281))],
                   'd5dbdb',normal=(s,0,1))
        m.rod((0,.281,root+5.493),(s*.83,.281,root+5),.031,'8c989c',n=6)
