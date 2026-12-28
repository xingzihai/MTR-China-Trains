"""China Railways HXD2 (one four-axle section) and HXD3C (dual cab)."""
import math
from PIL import Image, ImageDraw
from running import panto, coupler
from hxd import clipped, side_plate, wall_label

MODELS = {'hxd2': (18.975, 5.03), 'hxd3c': (20.846, 5.80)}
IRON, DARK, TYRE = '505963', '323940', '141d26'
RIM, PALE, METAL = 'a7b3ba', 'e2e8ec', '788491'
WINDOW, SKY = '243b50', '425e74'
RED = 'b41829'
# Cab sections at the top of each course, tapering into the high roof.
#    y     x side  z setback  x at front   front colour, side colour
BLUE2, BLUE3 = '265399', '193b79'
PRIMA = [
    (1.08, 1.32, .75, 1.10, DARK, DARK),
    (1.16, 1.42, .65, 1.13, IRON, IRON),
    (1.49, 1.42, .65, 1.13, DARK, BLUE2),
    (2.24, 1.42, .65, 1.13, PALE, BLUE2),
    (2.30, 1.42, .686, 1.125, PALE, BLUE2),
    (3.64, 1.42, 1.36, 1.04, '596979', BLUE2),
    (3.76, 1.34, 1.43, 1.00, '526273', '3663a0'),
    (4.04, 1.07, 1.68, .64, '687481', '38629e'),
    (4.08, .99, 1.73, .60, METAL, METAL)]
DALIAN = [
    (1.08, 1.32, .78, 1.15, DARK, DARK),
    (1.16, 1.42, .65, 1.16, IRON, IRON),
    (1.53, 1.42, .65, 1.16, DARK, IRON),
    (2.28, 1.42, .65, 1.16, 'd5dde1', BLUE3),
    (3.60, 1.42, .95, 1.12, '65717b', BLUE3),
    (3.71, 1.42, .98, 1.12, '4e5866', BLUE3),
    (3.94, 1.25, 1.06, 1.10, '59616a', '285394'),
    (4.07, 1.12, 1.17, 1.04, '626b76', '285394'),
    (4.10, 1.04, 1.23, .98, METAL, METAL)]


# Offsets are measured in model metres to preserve the coupling envelope.
def desk(key):
    end=MODELS[key][0]/2
    return ((end-1.59,.447,end-3.44,BLUE2) if key=='hxd2' else
            (end-1.65,.447,end-3.22,BLUE3))


def _fillet(rect,inset=0):
    a,y,b,Y,r=rect
    for i,(x,h) in enumerate(((b-r,Y-r),(a+r,Y-r),(a+r,y+r),(b-r,y+r))):
        for n in range(5):
            t=math.pi*.5*(i+n/4)
            yield x+(r-inset)*math.cos(t),h+(r-inset)*math.sin(t)


def _frames(end,twin):
    if twin:
        return (-1.021,2.333,1.021,3.555,.123),(end-2.872,2.348,end-1.955,3.477,.108)
    return (.019,2.321,1.082,3.547,.094),(end-2.627,2.354,end-1.45,3.491,.101)


def _window(m,rect,map3,n,side=False):
    # Deep reveals around the cut-out, but just one tinted laminate on each face.
    def ring(a,z):return [map3(x,y,z) for x,y in _fillet(rect,a)]
    last=ring(0,-.005)
    for offset,t,c,g in ((0,.012,TYRE,'body'),(.014,.021,'7f909e','body'),
                         (.022,.022,'acb8c0','body'),(.036,.019,TYRE,'body'),
                         (.047,.009,'263036','body'),(.047,-.061,'283139','interior'),
                         (.025,-.083,'414c55','interior'),(-.018,-.086,'939da2','interior'),
                         (-.033,-.079,'b4b9b9','interior')):
        nxt=ring(offset,t)
        for i in range(len(last)):
            poly=[last[i-1],last[i],nxt[i],nxt[i-1]]
            if offset==.047 and t<0:
                pos=map3((rect[0]+rect[2])/2,(rect[1]+rect[3])/2,0)
                outward=tuple(k-j for k,j in zip(pos,last[i]))
            else:
                outward=tuple(k*(1 if t>=0 else -1) for k in n)
            m.face(poly,c,g,outward)
        last=nxt
    m.face(ring(.046,.005),'26445763' if side else '23405557','glass',n)
    m.face(ring(.046,0),'819caf24','glass',tuple(-k for k in n))
    if not side:
        x,y,X,Y,_=rect
        m.face([map3(i,j,.008) for i,j in ((x+.062,Y-.154),(X-.062,Y-.154),
                (X-.093,Y-.049),(x+.093,Y-.049))],'1e46646e','glass',n)


def _course(rows):
    # Shape-preserving cubic transitions in the shoulder and roof. The
    # windscreen section and the pressed side panels remain planar.
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        yield a
        if b[0]<3.68:continue
        prev=rows[max(i-1,0)]
        nxt=rows[min(i+2,len(rows)-1)]
        def slope(x,y,k):
            return (y[k]-x[k])/(y[0]-x[0]) if y!=x else 0
        def tangent(x,y,z,k):
            u,v=slope(x,y,k),slope(y,z,k)
            return 2*u*v/(u+v) if u*v>0 else 0
        h=b[0]-a[0]
        for t in (1/3,2/3):
            xyz=[]
            for k in [1,2,3]:
                m=tangent(prev,a,b,k)
                n=tangent(a,b,nxt,k)
                xyz.append(a[k]+(b[k]-a[k])*t*t*(3-2*t)+h*t*(1-t)*((1-t)*m-t*n))
            yield (a[0]+h*t,*xyz,*b[4:])
    yield rows[-1]


def carbody(m, end, twin, bodyblue=None):
    import aperture
    rows=list(_course(PRIMA if twin else DALIAN))
    front_rect,side_rect=_frames(end,twin)
    # Clip in projection before lofting the glazing and moulded surrounds.
    def edges(rect):return aperture.planes(list(_fillet(rect,.026)))
    facecut=edges(front_rect)
    sidecut=edges(side_rect)
    for d in (1,-1):
        driver=not twin or d>0
        for s in (-1,1):
            def edge(row):
                y,w,setback,f=row[:4]
                z=end-setback if driver else end-.48
                if not driver:f=w-.105
                r=.31 if driver else .088
                pts=[(0,y,d*z)]
                for i in range(9):
                    q=math.pi*i/16
                    pts.append((s*(f+(w-f)*math.sin(q)),y,d*(z-r+r*math.cos(q))))
                return pts+[(s*w,y,0)]
            for r,t in zip(rows,rows[1:]):
                a,b=edge(r),edge(t)
                for j in range(10):
                    c=t[4] if j==0 and driver else t[5]
                    if c==BLUE3 and bodyblue:c=bodyblue
                    v=[a[j],a[j+1],b[j+1],b[j]]
                    if driver and r[0]<3.56 and t[0]>2.32 and j in (0,9):
                        if j==0:
                            pieces,_=aperture.split([(s*x,y,z) for x,y,z in v],facecut)
                            for p in pieces:m.face([(s*x,y,z) for x,y,z in p],c,normal=(0,0,d))
                        else:
                            pieces,_=aperture.split([(d*z,y,x) for x,y,z in v],sidecut)
                            for p in pieces:m.face([(x,y,d*z) for z,y,x in p],c,normal=(s,0,0))
                    else:
                        m.face(v,c,normal=(s,0,d))
            # Low cab floor, retaining a sealed skirt below the side steps.
            low=edge(rows[0])
            base=[(x,.906,z) for x,y,z in low]
            for i in range(1,len(low)):
                m.face([base[i-1],base[i],low[i],low[i-1]],DARK,normal=(s,0,d))
            m.face(base+[(0,.906,0)],DARK,normal=(0,-1,0))
            m.face(edge(rows[-1])+[(0,rows[-1][0],0)],'8a929a',normal=(0,1,0))
            if not driver:continue
            # Match the reverse side of the curved steel fascia. Cut both
            # interior layers at the identical XY and ZY coordinates.
            back=end-(4.098 if twin else 3.878)
            edge3=3.57 if twin else 3.575
            for r,t in zip(rows,rows[1:]):
                if r[0]>edge3:break
                a,b=edge(r),edge(t)
                for j in range(10):
                    v=[a[j],a[j+1],b[j+1],b[j]]
                    def trim(x,y,z):
                        q=max(0,min(1,(abs(x)-1.09)/.32))
                        return x-s*.076*q,y,d*max(back,d*z-.075*(1-q))
                    vv=[trim(*p) for p in v]
                    mat='394451' if t[0]<2.3 else '7a858e'
                    if j==0:
                        out,_=aperture.split([(s*x,y,z) for x,y,z in vv],facecut)
                        for p in out:m.face([(s*x,y,z) for x,y,z in p],mat,'interior',(0,0,-d))
                    elif j==9:
                        out,_=aperture.split([(d*z,y,x) for x,y,z in vv],sidecut)
                        for p in out:m.face([(x,y,d*z) for z,y,x in p],mat,'interior',(-s,0,0))
                    else:m.face(vv,mat,'interior',(-s,0,-d))
            side_pt=lambda z,y,h:(s*(1.42+h),y,d*z)
            _window(m,side_rect,side_pt,(s,0,0),True)
            z0,_,z1,y1,_=side_rect
            m.box(s*1.27,2.297,d*(z0-.034),s*1.349,2.344,d*(z1+.032),'455869','interior')
            m.box(s*1.308,2.617,d*(z0+.097),s*1.332,2.914,d*(z0+.138),'b3c1ca','interior')
            m.box(s*1.4,y1+.022,d*(z0-.046),s*1.47,y1+.047,d*(z1+.046),'a7acb0@metal')
            for z in [z0,z1]:
                m.disc((s*1.471,y1+.034,d*z),(s,0,0),.009,IRON,n=7)
            # Ceiling, warm reading lamp and recessed HVAC outlet above each seat.
            fore=end-(1.485 if twin else 1.1)
            m.box(s*.262,3.554,d*(back+.458),s*.792,3.575,d*(fore-.532),'39434f','interior')
            m.box(s*.29,3.548,d*(back+.497),s*.765,3.554,d*(fore-.565),'fff0c8','light')
            for j in range(6):
                z=fore-.408+.049*j
                m.box(s*.246,3.564,d*z,s*.799,3.576,d*(z+.022),'47515a','interior')
        if driver:
            m.box(-1.335,3.575,d*back,1.335,3.592,d*fore,'c8c9bf','interior')
            sill=end-(1.59 if twin else 1.65)
            _observer(m,d,sill)
            m.box(-1.29,.936,d*(sill+.265),1.29,.999,d*(end-.912),'4a5661@rubber','interior')
            # Hooded tray bridges the console to the base of the windscreen.
            m.box(-1.209,1.805,d*(sill+.295),1.209,2.154,d*(end-.929),'384350','interior')
            m.box(-1.215,2.154,d*(sill+.275),1.215,2.182,d*(end-.872),'282828@leather','interior')
            m.box(-1.121,2.181,d*(end-1.047),1.121,2.195,d*(end-.963),'141e28','interior')
            for i in range(-9,10):
                m.box(i*.117-.006,2.194,d*(end-1.047),i*.117+.006,2.197,d*(end-.963),'48515c','interior')
            m.box(-.91,3.431,d*(fore-.076),.91,3.519,d*(fore+.01),'3e4a54','interior')
            m.rod((-.93,3.41,d*fore),(.93,3.41,d*fore),.017,'97a3aa','interior',8)



def _observer(m,d,z):
    # Fold-down desk for the second crew member with map, clip and inspection light.
    def slab(x,w,y,h,a,b,c,g='interior'):
        m.box(d*x,y,d*(z+a),d*(x+w),y+h,d*(z+b),c,g)
    slab(-1.117,.963,1.667,.078,-.19,.257,'485561')
    slab(-1.113,.951,1.745,.012,-.183,.241,'282828@leather')
    slab(-1.09,.132,1.023,.65,.015,.211,'626c73')
    slab(-.302,.128,1.023,.65,.015,.211,'626c73')
    # Route report form under a spring-loaded strip.
    slab(-.906,.457,1.759,.008,-.133,.207,'937451')
    slab(-.877,.424,1.767,.004,-.125,.195,'f3f0da')
    slab(-.779,.203,1.772,.018,.156,.19,'a7acb0@metal')
    for i in range(6):
        w=.363 if i else .127
        slab(-.675-w/2,w,1.772,.001,.108-.039*i,.114-.039*i,'51707d')
    slab(-.392,.011,1.759,.012,-.113,.06,'b44c3c')
    slab(-.393,.013,1.758,.014,.055,.108,'c7bca6')
    slab(-1.063,.093,1.758,.041,.112,.205,'222a31')
    for a,b in (((-1.021,1.786,.158),(-1.021,1.946,.141)),
                ((-1.021,1.946,.141),(-.844,2.009,.086))):
        m.rod((d*a[0],a[1],d*(z+a[2])),(d*b[0],b[1],d*(z+b[2])),.009,'374351','interior',6)
    slab(-.853,.134,1.989,.041,.056,.11,'252c33')
    slab(-.842,.111,1.985,.005,.061,.104,'ffe4b2','light')


def sides(m, s, twin):
    blue = BLUE2 if twin else BLUE3
    def stripe(x, y, Y, z, Z, c):
        side_plate(m,s,x,[(z,y),(Z,y),(Z,Y),(z,Y)],c)
    if twin:
        # Pressed side panels. A slanted division between the paints
        # continues across each raised rib and around the filter frames.
        flutes = []
        def colour_row(x, X, y, Y, light, blueface):
            flutes.append((x,X,y,Y,light))
            def row(b):
                return [-8.52, -7.61+(b-1.49)*.61, 3.27-(b-1.49)*.52, 5.47]
            u,v = row(y),row(Y)
            for j,c in enumerate((blueface,light,blueface)):
                m.face([(s*x,y,u[j]),(s*x,y,u[j+1]),(s*X,Y,v[j+1]),
                        (s*X,Y,v[j])],c,normal=(s,0,0))
        prev = 1.49
        for i in range(9):
            y = 1.57+i*.231
            colour_row(1.423,1.423,prev,y,PALE,blue)
            colour_row(1.423,1.445,y,y+.041,'9fadb8','123878')
            colour_row(1.445,1.445,y+.041,y+.105,'d7dfe6','265595')
            colour_row(1.445,1.423,y+.105,y+.148,'f5f8f8','4c73ad')
            prev = y+.148
        colour_row(1.423,1.423,prev,3.64,PALE,blue)
        for z, w, y, Y, color in [(4.32,1.39,1.61,3.51,blue),
                                  (-5.52,1.26,1.64,3.51,PALE)]:
            m.box(s*1.42,y,z-w*.5,s*1.458,Y,z+w*.5,color)
            stripe(1.462,y+.09,Y-.09,z-w*.42,z+w*.42,DARK)
            for j in range(22):
                b = y+.118+j*(Y-y-.242)/22
                stripe(1.468,b,b+.034,z-w*.405,z+w*.405,'485b75' if z>0 else METAL)
        for z in (-8.3,-4.57,3.45,5.4):
            m.box(1.42*s,1.5,z,1.452*s,3.65,z+.025,blue if z>0 or z<-6 else RIM)
        # Rain gutter and bolted covers on the sloping cowl.
        m.box(s*1.414,3.595,-8.86,s*1.459,3.649,7.35,'1c4177')
        for i in range(15):
            z = -8.47+i*1.045
            m.face([(s*x,y,z+t) for x,y,t in ((1.343,3.76,0),(1.078,4.04,0),
                    (1.078,4.04,.025),(1.343,3.76,.025))],DARK,normal=(s,1,0))
        number = '太局湖段'
        # Split the lettering along each fold to follow the pressed steel.
        for z, y, w, h, text, font in ((-1+1.432*s,2.065,2.4,.935,'和谐','serif'),
                                       (-1-1.37*s,2.138,2.93,.415,'HXD2 2045','din')):
            for x,X,a,b,bg in flutes:
                lo, hi = max(a,y), min(b,y+h)
                if hi<=lo: continue
                (u,V),(_,v),(U,_),_ = m.atlas.lettering(text,RED,bg,font)
                points, uv = [], []
                for t,sign in ((hi,1),(lo,1),(lo,-1),(hi,-1)):
                    offset = x+(X-x)*(t-a)/(b-a)
                    points.append((s*(offset+.003),t,z+sign*s*w/2))
                    uv.append((u if sign==1 else U,v+(V-v)*(t-y)/h))
                m.face(points,None,uv=uv)
    else:
        side_plate(m,s,1.424,[(-4.40,1.53),(4.40,1.53),(3.24,3.71),(-3.24,3.71)],PALE)
        number = '京局京段'
        wall_label(m,s,1.56*s,2.065,2.58,.935,'和谐',RED,PALE,'serif',1.427)
        wall_label(m,s,-1.37*s,2.138,2.93,.415,'HXD3C 0204',RED,PALE,'din',1.427)
        # Sloping filters on the upper body of the six-axle machine.
        for i in range(10):
            z = (i-5)*1.446
            def vent(a, b, p, q, x, c):
                m.face([(s*(1.42-.74*h+x),3.71+h,z+r)
                        for h,r in [(a,p),(a,q),(b,q),(b,p)]],c,normal=(s,1,0))
            vent(.001,.354,.011,1.435,.018,'6c7d94')
            vent(.019,.332,.043,1.40,.027,TYRE)
            for n in range(6):
                vent(.027+.051*n,.058+.051*n,.055,1.39,.034,'576679')
            for r in (.07,1.30):
                vent(.019,.068,r,r+.058,.042,RIM)
        m.box(s*1.415,3.666,-7.25,s*1.443,3.71,7.25,'385784')
    wall_label(m,s,0,1.192,1.01,.184,number,PALE,IRON,'serif',1.424)
    for z in (-4.74,4.74):
        wall_label(m,s,z,1.251,1.09,.128,'120 km/h',PALE,IRON,'din',1.425)
    for z in (-5.68,-2.97,2.97,5.68):
        m.box(s*1.40,1.093,z-.175,s*1.445,1.326,z+.175,METAL)
        stripe(1.449,1.149,1.275,z-.129,z+.129,TYRE)
        for k in (-1,1):
            m.disc((s*1.45,1.232,z+.15*k),(s,0,0),.017,RIM,n=6)


def crew(m, s, d, end, twin, rear=False):
    blue = BLUE2 if twin else BLUE3
    z = end-(3.44 if twin else 3.22) if not rear else 7.93
    def panel(x, pts, c):
        side_plate(m,s,x,[(d*(z+i),y) for i,y in pts],c)
    # The rear equipment access flap stays static on the coupled section.
    if rear:
        for x,w,y,Y,r,c in ((1.463,.415,1.52,3.614,.101,'122a54'),
                            (1.471,.39,1.55,3.587,.085,blue),
                            (1.477,.251,2.712,3.455,.06,TYRE),
                            (1.482,.219,2.747,3.416,.045,WINDOW)):
            panel(x,clipped(-w,y,w,Y,r),c)
        panel(1.486,[(-.21,3.05),(.21,3.21),(.21,3.33),(-.21,3.33)],SKY)
        m.box(1.48*s,2.322,d*(z-.36),1.50*s,2.36,d*(z-.123),RIM)
    steps(m,s,d*z)
    if rear:return
    # Single sliding pane, drip rail and folding rear-view mirror.
    a = .998 if twin else 1.37
    b = d*(z+a+.335)
    m.rod((1.442*s,3.341,b),(1.511*s,3.37,b+d*.065),.028,IRON,n=6)
    m.box(s*1.474,2.987,b,s*1.537,3.376,b+d*.055,DARK)
    m.box(s*1.484,3.022,b,s*1.529,3.333,b-d*.012,RIM)
    wall_label(m,s,d*(z+a),2.159,1.069,.166,'HXD2 2045' if twin else 'HXD3C 0204',
               'cf454c',blue,'din',1.426)
    wall_label(m,s,d*(z+a),1.856,.68,.155,'太局湖段' if twin else '京局京段',
               'dc5963',blue,'serif',1.426)


def steps(m,s,z):
    # Two corrugated, recessed treads below the opening, clear of the plug leaf.
    for t in (-1,1):
        m.box(1.252*s,.435,z+.31*t,1.303*s,.961,z+.31*t+.031,DARK)
    for i in range(2):
        y=.453+.271*i
        m.box(1.255*s,y,z-.319,1.45*s,y+.036,z+.34,'a7acb0@metal')
        for j in range(3):
            m.box((1.337+.044*j)*s,y+.036,z-.305,(1.35+.044*j)*s,y+.041,z+.318,'495159')


def glazing(m,d,end,twin):
    y0,setback,slope=(2.30,.686,.674/1.34) if twin else (2.28,.65,.30/1.32)
    def pt(x,y,t):
        return x,y,d*(end-setback-(y-y0)*slope+t)
    rect,_=_frames(end,twin)
    for s in ((1,) if twin else (-1,1)):
        _window(m,rect,lambda x,y,z:pt(s*x,y,z),(0,slope,d))

    def wiper(ax,ay,bx,by,x,y,X,Y):
        # Pantograph wiper with separate elastomer edge, ferrule and pivot caps.
        for sign in [-1,1]:
            a=ax+sign*.043
            p=pt(a,ay,.028)
            q=pt(a,ay,.061)
            r=pt(bx+sign*.027,by,.086)
            m.rod(p,q,.028,'656b71',n=7)
            m.rod(q,r,.012,TYRE,n=6)
            m.disc(pt(a,ay,.064),(0,0,d),.014,RIM,n=7)
        m.rod(pt(bx-.041,by,.084),pt(bx+.041,by,.084),.017,'39424b',n=6)
        m.rod(pt(x,y,.027),pt(X,Y,.027),.009,'0d171f',n=5)
        m.rod(pt(x,y,.049),pt(X,Y,.049),.012,'1b2631',n=6)
        for k in (.13,.5,.87):
            a=x+(X-x)*k
            b=y+(Y-y)*k
            m.rod(pt(a,b,.024),pt(a,b,.059),.013,'29353f',n=5)
        m.rod(pt((x+X)/2,(y+Y)/2,.05),pt(bx,by,.084),.013,IRON,n=6)
    if twin:
        wiper(-.158,3.571,-.612,3.078,-.637,2.653,-.587,3.406)
        m.rod(pt(-.888,2.292,.046),pt(.888,2.292,.046),.016,'b1bcc6',n=8)
    else:
        for s in (-1,1):
            wiper(s*.816,2.29,s*.532,2.414,s*.166,2.388,s*.89,2.445)
            m.rod(pt(s*.715,2.264,-.027),pt(s*.715,2.264,.062),.018,IRON,n=6)
        m.rod(pt(-.715,2.264,.062),pt(.715,2.264,.062),.016,'a6b3bc',n=8)
    # Bolted rain gutter at the top of the cast front frame.
    for s in (-1,1):
        m.rod(pt(s*.32,3.578,.024),pt(s*.96,3.578,.024),.015,'a6b4be',n=8)


def lens(m,x,y,d,z,r,red,on):
    # Annular steel seat, bevel, coloured reflector, clear dome and lit core.
    n=16
    def rim(a,h):
        return [(x+a*r*math.cos(j*math.tau/n),y+a*r*math.sin(j*math.tau/n),d*(z+h)) for j in range(n)]
    prev=rim(1,-.072)
    for size,h,c in ((1.,-.006,TYRE),(.914,.003,'a7acb0@metal'),(.784,.005,'77828c'),
                     (.73,.001,'5b2027' if red else '364351')):
        nxt=rim(size,h)
        for i in range(n):
            outward=(prev[i][0]-x,prev[i][1]-y,d*.12)
            m.face([prev[i-1],prev[i],nxt[i],nxt[i-1]],c,normal=outward)
        prev=nxt
    m.face(prev,'932028' if red else '758992',normal=(0,0,d))
    m.disc((x,y,d*(z+.004)),(0,0,d),r*.546,'ce4550' if red else 'bbccd3',n=12)
    m.disc((x,y,d*(z+.007)),(0,0,d),r*.704,'ff182c' if red else 'ffdb8e',on,n=11)
    m.disc((x,y,d*(z+.011)),(0,0,d),r*.497,'ff6266' if red else 'fffce5',on,n=10)
    m.face(rim(.73,.014),'d5e8fc25','glass',(0,0,d))
    m.disc((x-r*.217,y+r*.30,d*(z+.016)),(0,0,d),r*.113,'e2e8ec',n=8)


def front(m, d, end, twin):
    forward, tail = ('headlight','taillight') if d==1 else ('taillight','headlight')
    normal = (0,0,d)
    z = end-.65
    def plate(coords, offset, c):
        m.face([(x,y,d*(z+offset)) for x,y in coords],c,normal=normal)
    def label(x,y,w,h,text,bg,font='serif'):
        m.label([(d*i,j,d*(z+.003)) for i,j in
                ((x-w,y+h),(x-w,y),(x+w,y),(x+w,y+h))],text,RED,bg,font=font)
    def lamp(x,y,t,r,red=False):
        lens(m,x,y,d,z+t,r,red,tail if red else forward)
    if twin:
        label(0,2.135,.266,.105,'和 谐',PALE)
        label(0,1.546,.565,.127,'HXD2   2045',PALE,'din')
        # Raised, tapered headlight fairing between the low air horns.
        dz = -.713
        m.box(-.354,3.628,d*(z-.995),.354,4.037,d*(z+dz),IRON)
        plate(clipped(-.34,3.699,.34,4.028,.061),dz+.006,TYRE)
        plate(clipped(-.321,3.719,.321,4.012,.059),dz+.011,SKY)
        m.box(-.391,4.036,d*(z-1.186),.391,4.074,d*(z+dz+.055),DARK)
        for s in (-1,1):
            lamp(s*.145,3.846,dz+.042,.105)
            lamp(s*1.004,1.806,.043,.119)
            lamp(s*.747,1.716,.043,.106,True)
            m.rod((s*.596,3.761,d*(z-.89)),(s*.596,3.761,d*(z-.697)),.061,METAL)
            m.disc((s*.596,3.761,d*(z-.695)),normal,.045,TYRE,n=8)
    else:
        for s in (-1,1):
            label(s*.41,2.054,.159,.174,'和' if s<0 else '谐','d5dde1')
            plate([(s*x,y) for x,y in clipped(.846,1.548,1.123,2.083,.019)],.005,RIM)
            plate([(s*x,y) for x,y in clipped(.867,1.562,1.102,2.067,.016)],.012,TYRE)
            lamp(s*.984,1.919,.055,.103)
            lamp(s*.984,1.691,.055,.092,True)
            for x in (.688,1.15):
                m.box(s*x,1.743,d*(z+.005),s*(x+.013),2.043,d*(z+.042),METAL)
        label(0,1.554,.54,.14,'HXD3C 0204','d5dde1','din')
        m.box(-.307,3.741,d*(z-.581),.307,3.968,d*(z-.319),IRON)
        plate([(-.347,3.725),(.347,3.725),(.241,3.994),(-.241,3.994)],-.306,TYRE)
        plate([(-.317,3.746),(.317,3.746),(.224,3.971),(-.224,3.971)],-.3,SKY)
        for s in (-1,1):
            lamp(s*.139,3.852,-.272,.094)
    # Punched metal panel, with a raised railway emblem over the joint.
    base = PALE if twin else 'd5dde1'
    tile = ('perforations',base)
    if tile not in m.atlas.tiles:
        im=Image.new('RGB',(100,60),'#'+base)
        dr=ImageDraw.Draw(im)
        for y in range(3,60,5):
            for x in range(3,100,5):
                dr.ellipse((x-1,y-1,x+1,y+1),fill='#465669')
        m.atlas.tile(tile,im)
    for s in (-1,1):
        m.face([(x*s,y,d*(z+.006)) for x,y in ((.078,1.712),(.603,1.712),(.603,2.022),(.078,2.022))],
               None,normal=normal,uv=m.atlas.tiles[tile])
    y0 = 1.925 if twin else 1.987
    for offset,r,c in ((.011,.202,RIM),(.016,.187,RED if twin else PALE)):
        m.disc((0,y0,d*(z+offset)),normal,r,c,n=20)
    col = PALE if twin else '919598'
    for i in range(18):
        plate([(r*math.cos(t),y0+r*math.sin(t)) for t,r in
               ((-.94+i*.279,.134),(-.94+(i+1)*.279,.134),(-.94+(i+1)*.279,.103),
                (-.94+i*.279,.103))],.021,col)
    plate([(-.023,y0-.116),(.023,y0-.116),(.023,y0+.044),(-.023,y0+.044)],.022,col)
    plate([(-.066,y0+.008),(.066,y0+.008),(.066,y0+.055),(-.066,y0+.055)],.023,col)
    plate([(-.11,y0-.138),(.11,y0-.138),(.074,y0-.10),(-.074,y0-.10)],.023,col)


def pilot(m,d,end,twin):
    z = end-.71
    m.box(-1.28,.697,d*(z-.879),1.28,1.218,d*z,DARK)
    m.box(-1.35,1.29,d*(z-.045),1.35,1.356,d*(z+.09),RIM if twin else IRON)
    for s in (-1,1):
        m.box(s*.26,.626,d*(z-.465),s*1.294,.895,d*(z+.012),DARK)
        m.box(s*1.265,.799,d*(z-1.40),s*1.379,1.16,d*(z-.274),IRON)
        m.box(s*.329,.422,d*(z-.317),s*1.121,.68,d*(z-.184),DARK)
        m.rod((s*.884,1.064,d*z),(s*.884,1.064,d*(z+.137)),.115,IRON,n=10)
        m.disc((s*.884,1.064,d*(z+.142)),(0,0,d),.089,'a72231' if not twin else TYRE,n=10)
        m.rod((s*.642,.826,d*z),(s*.669,.722,d*(z+.192)),.051,TYRE,n=6)
        m.rod((s*.669,.722,d*(z+.192)),(s*.618,.403,d*(z+.266)),.043,TYRE,n=6)
        m.rod((s*.618,.403,d*(z+.266)),(s*.548,.478,d*(z+.149)),.038,IRON,n=6)
        m.rod((s*.545,.838,d*(z+.137)),(s*.713,.762,d*(z+.137)),.02,RED,n=5)
        for j in range(2):
            m.box(s*1.036,.674+.277*j,d*(z+.02),s*1.262,.704+.277*j,d*(z+.198),METAL)
        # Each stripe follows the curved face of the snowplough.
        sections = [(.272,.162,0),(.333,.048,.072),(.482,-.02,.157),
                    (.592,.004,.183)] if not twin else [(.289,.117,0),(.51,.044,.168)]
        for (a,b,c),(x,y,k) in zip(sections,sections[1:]):
            width = .101 if twin else .135
            for i in range(-2,13):
                p,q = max(0,min(1.237,i*width+c)),max(0,min(1.237,(i+1)*width+c))
                u,v = max(0,min(1.237,i*width+k)),max(0,min(1.237,(i+1)*width+k))
                def point(r,h,t):
                    return (s*r,h,d*(z+t-.093*r))
                m.face([point(p,a,b),point(q,a,b),point(v,x,y),point(u,x,y)],
                       'e7a833' if i%2 else '232731',normal=(0,0,d))
        m.box(s*.031,.25,d*(z+.024),s*1.237,.279,d*(z+.128),IRON)


def underbody(m,twin):
    m.box(-1.07,.442,-2.57,1.07,1.106,2.57,DARK)
    m.box(-.952,.368,-2.147,.952,.455,2.147,IRON)
    for s in (-1,1):
        for d in (-1,1):
            m.box(s*1.076,.54,d*.145,s*1.145,1.071,d*1.542,TYRE)
            for n in range(15):
                z = .17+.091*n
                side_plate(m,s,1.15,[(d*z,.565),(d*z,1.037),
                                   (d*(z+.044),1.037),(d*(z+.044),.565)],IRON)
            m.box(s*1.067,.50,d*1.596,s*1.206,1.082,d*2.496,IRON)
            m.box(s*1.20,.877,d*1.905,s*1.237,.933,d*2.19,RIM)
            m.rod((s*.892,.823,d*2.564),(s*.892,.823,d*(3.112 if twin else 2.99)),.228,DARK)
            for z in (2.647,2.923):
                m.rod((s*.892,.823,d*z),(s*.892,.823,d*(z+.037)),.238,METAL)
        m.rod((s*1.154,.485,-2.324),(s*1.154,.485,2.324),.04,METAL,n=6)


def roof(m,twin,raised):
    h = 4.08 if twin else 4.10
    ends = (1,) if twin else (-1,1)
    for d in ends:
        panto(m,5.84*d,h,d,raised if twin else d<0)
        for s in (-1,1):
            m.box(s*.781,h-.026,d*4.746,s*.93,h+.02,d*7.016,IRON)
            m.box(s*.147,h-.026,d*7.2,s*.531,h+.084,d*7.67,METAL)
            m.rod((s*.269,h+.119,d*7.28),(s*.269,h+.119,d*7.69),.069,IRON)
            if not twin:
                m.rod((s*.269,h+.119,d*7.59),(s*.269,h+.119,d*7.76),.107,METAL)
                m.disc((s*.269,h+.119,d*7.764),(0,0,d),.087,TYRE,n=10)
    for z in (-7.12,-4.46,-2.24,.11,2.29,4.46,7.12):
        m.box(-.985,h-.01,z,.985,h+.029,z+.046,'5e6873')
    for z in ((-6.85,-4.25,2.12) if twin else (-4.26,2.152)):
        m.box(-.929,h-.013,z,.26,h+.158,z+2.033,IRON)
        m.box(-.858,h+.158,z+.077,.18,h+.179,z+1.947,DARK)
        for i in range(16):
            a = z+.122+i*.115
            m.face([(-.826,h+.188,a),(-.826,h+.188,a+.058),(.155,h+.188,a+.058),
                    (.155,h+.188,a)],METAL,normal=(0,1,0))
    last = (0,h+.211,5.272)
    for z in [4.282,2.307,1.09,-.854,-2.107,-4.345]+([-6.023,-7.58] if twin else []):
        x = .562
        m.box(x-.13,h-.019,z-.126,x+.13,h+.067,z+.126,METAL)
        m.rod((x,h+.062,z),(x,h+.484,z),.059,'743623',n=6)
        for i in range(5):
            y = h+.095+.069*i
            m.rod((x,y,z),(x,y+.031,z),.117,'a14b36',n=6)
        p = x,h+.483,z
        m.rod(last,p,.027,'bb875f',n=6)
        last=p
    m.rod(last,(0,h+.217,-8.56 if twin else -5.347),.027,'b17f61',n=6)
    m.box(-.773,h-.014,-.585,-.047,h+.228,.647,'c3cace')
    for d in (-1,1):
        x = -.365
        m.rod((x,h+.208,d*.421),(x,h+.661,d*.421),.079,'92472f',n=6)
        for i in range(4):
            y = h+.264+i*.078
            m.rod((x,y,d*.421),(x,y+.035,d*.421),.129,'b76751',n=6)
        m.rod((x,h+.631,d*.421),(.562,h+.488,d*(1.09 if d>0 else .854)),.027,METAL,n=6)
        m.rod((x,h+.631,d*.421),(x,h+.719,d*.046),.039,RIM,n=6)


def connection(m,end):
    # Section-to-section rubber bellows, jumper sockets and low-voltage cables.
    m.box(-.623,1.263,-end+.011,.623,3.542,-end+.503,TYRE)
    for i in range(5):
        z = -end+.042+.086*i
        m.box(-.679,1.265,z,.679,3.586,z+.046,DARK)
    for s in (-1,1):
        for y in (1.628,2.105,3.304):
            m.rod((s*.985,y,-end+.509),(s*.985,y,-end+.296),.117,METAL,n=8)
            m.rod((s*.985,y,-end+.296),(s*1.067,y-.171,-end+.163),.046,TYRE,n=6)
            m.rod((s*1.067,y-.171,-end+.163),(s*1.067,y-.171,-end),.046,TYRE,n=6)


def build(m,key,raised=True):
    length,_ = MODELS[key]
    end = length/2
    twin = key=='hxd2'
    carbody(m,end,twin)
    underbody(m,twin)
    roof(m,twin,raised)
    for s in (-1,1):
        sides(m,s,twin)
    for d in (1,-1):
        coupler(m,length,d)
        rear = twin and d<0
        for s in (-1,1):
            crew(m,s,d,end,twin,rear)
        if rear:
            connection(m,end)
            continue
        glazing(m,d,end,twin)
        front(m,d,end,twin)
        pilot(m,d,end,twin)
