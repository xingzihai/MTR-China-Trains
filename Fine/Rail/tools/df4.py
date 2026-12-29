"""Double-ended Dongfeng diesels. The radiator compartment is by cab II."""
import math
from running import coupler
from hxd import clipped, wall_label

MODELS = {'df4b': (21.1, 6.), 'df4d': (21.1, 6.)}
STEEL, SILVER, DARK, BLACK = '606e78', 'bec7ca', '333942', '141a21'
ROOF, PLATE, PILOT = '898e8e', '9e1520', 'cc2731'
GREEN, MINT = '116247', '52d7ae'
RED, CREAM, IVORY = 'af1c30', 'fceaba', 'fff7e1'
ENDS = (-1, 1)


BRUSHED = 'a7acb0@metal'
UPHOLSTERY = '282828@leather'
CAB_TOP = 3.625


def desk(key):
    return (9.39, .48, 7.79, RED if key=='df4d' else GREEN)


def _fillet(bounds, radius, n):
    """Quadratic corner blends give a continuous seal on the raked side panes."""
    ring=[]
    for j,p in enumerate(bounds):
        def toward(q):
            t=radius/math.dist(p,q)
            return (p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]))
        a=toward(bounds[j-1]); b=toward(bounds[(j+1)%4])
        for k in range(n+1):
            t=k/n; u=1-t
            ring.append(tuple(u*u*a[i]+2*t*u*p[i]+t*t*b[i] for i in (0,1)))
    return ring


def frame(m,point,hull,opening,radius,normal,color,front):
    """Rolled surround, steel retention strip, inset glass and a deep inner reveal."""
    n=5 if front else 4
    skin=[point(x,y,0) for x,y in hull for i in range(n+1)]
    reverse=tuple(-v for v in normal)
    border=[(0,0,color),(.010,.014,'616b6b'),(.018,.019,BRUSHED),(.028,.018,BLACK),
            (.045,.003,'202930'),(.046,-.022,'101c25')]
    for inset,z,c in border:
        rim=_fillet(opening(inset),radius-inset*.78,n)
        ring=[point(x,y,z) for x,y in rim]
        for j in range(len(ring)):
            m.face([skin[j-1],skin[j],ring[j],ring[j-1]],c,normal=normal)
        skin=ring
    m.face(skin,'24435859','glass',normal)
    inner=[point(x,y,-.027) for x,y in rim]
    m.face(inner,'799db528','glass',reverse)
    # Thick, dark returns, then padded light-grey cabin trim.
    for inset,z,c in ((.042,-.067,'303a3e'),(.019,-.083,'617074'),(-.002,-.084,'bac3bf')):
        ring=[point(x,y,z) for x,y in _fillet(opening(inset),radius-inset*.78,n)]
        for j in range(len(ring)):
            m.face([inner[j-1],inner[j],ring[j],ring[j-1]],c,'interior',reverse)
        inner=ring
    for j in range(len(inner)):
        k=(j-1)//(n+1); l=j//(n+1)
        m.face([inner[j-1],inner[j],point(*hull[l],-.084),point(*hull[k],-.084)],
               'a0b0ac','interior',reverse)


def windshield(m,s,d,end,top,width,color,y0=2.29):
    rise=(top-end)/(CAB_TOP-y0)
    def point(x,y,z=0):
        return (s*x,y,d*(end+rise*(y-y0)+z))
    def rim(a):
        return [(.049+a,y0+.035+a),(width-.034-a,y0+.035+a),
                (width-.034-a,3.565-a),(.049+a,3.565-a)]
    hull=[(0,y0),(width,y0),(width,CAB_TOP),(0,CAB_TOP)]
    frame(m,point,hull,rim,.127,(0,-rise,d),color,True)
    # Blue solar band and lighter fade along the top of the front glass.
    for a,b,c in [(3.332,3.395,'406c7a30'),(3.395,3.503,'29485571')]:
        m.face([point(x,y,-.016) for x,y in ((.102,a),(width-.087,a),
                (width-.087,b-.022),(.102,b-.022))],c,'glass',(0,-rise,d))
    # Pantograph wiper with separate spindle, links, pins and rubber blade.
    def rod(a,b,r,c,n=7):
        m.rod(point(*a),point(*b),r,c,n=n)
    rod((.784,3.594,-.01),(.784,3.594,.079),.042,BLACK,10)
    rod((.784,3.594,.079),(.784,3.594,.089),.023,BRUSHED,9)
    for dx in (0,.048):
        rod((.762+dx,3.585,.047),(.555+dx,3.107,.067),.010,BLACK)
        rod((.762+dx,3.585,.047),(.704+dx,3.449,.053),.014,STEEL)
    rod((.539,3.117,.061),(.628,3.097,.061),.019,DARK)
    for x,y in ((.761,3.586),(.813,3.586),(.555,3.108),(.606,3.108)):
        rod((x,y,.053),(x,y,.079),.014,BRUSHED)
    rod((.264,2.916,.005),(.895,3.297,.005),.015,BLACK)
    rod((.332,2.958,.028),(.814,3.248,.028),.009,DARK)
    rod((.573,3.103,.017),(.573,3.103,.076),.019,STEEL)
    for x,y in ((.345,2.963),(.81,3.245)):
        rod((x,y,.006),(x,y,.027),.011,STEEL)
    # Demister jets in the dash lip and small suspended sun shields.
    for i in range(8):
        x=.151+i*.116
        m.box(s*x,y0-.015,d*(end-.185),s*(x+.078),y0-.009,d*(end-.118),BLACK,'interior')
    m.rod(point(.124,3.561,-.122),point(width-.104,3.561,-.122),.024,STEEL,'interior',9)
    m.box(s*.118,3.451,d*(top-.134),s*(width-.097),3.554,d*(top-.112),
          '42565b','interior')


def side_window(m,s,d,hull,color,split):
    def point(z,y,t=0):
        return s*(1.42+t),y,d*z
    (start,y0),(bottom,_),(top,_),_=hull
    def rim(a):
        l=start+.064+a
        return [(l,y0+.079+a),(bottom-.116-a,y0+.079+a),
                (top-.055-a,3.551-a),(l,3.551-a)]
    frame(m,point,hull,rim,.119,(s,0,0),color,False)
    # Offset sliding sash and recess for the opening handle.
    m.box(1.348*s,y0+.101,split*d,1.443*s,3.523,d*(split+.042),STEEL)
    m.box(1.443*s,y0+.122,(split+.008)*d,1.448*s,3.491,(split+.025)*d,SILVER)
    m.box(1.334*s,2.734,d*(split-.019),1.352*s,2.832,d*(split+.052),DARK,'interior')
    m.box(1.412*s,y0+.017,d*(start+.043),1.464*s,y0+.058,d*(bottom-.061),BRUSHED)
    m.box(1.404*s,3.552,d*(start+.032),1.468*s,3.591,d*top,color)
    z=top-.066
    m.rod((1.416*s,3.39,d*z),(1.496*s,3.43,d*(z+.12)),.022,DARK,n=8)
    m.rod((1.416*s,3.31,d*z),(1.496*s,3.37,d*(z+.12)),.013,STEEL,n=7)
    m.box(s*1.448,3.106,d*(z+.085),s*1.529,3.446,d*(z+.15),DARK)
    m.box(s*1.455,3.124,d*(z+.078),s*1.523,3.428,d*(z+.085),BRUSHED)
    m.box(s*1.462,3.136,d*(z+.073),s*1.515,3.411,d*(z+.078),'90aab4')


def _shoulder(controls):
    """Cardinal spline through the brow stations, preserving roof seams."""
    out=[]
    for i,(p,q) in enumerate(zip(controls,controls[1:])):
        a=controls[max(0,i-1)]
        b=controls[min(len(controls)-1,i+2)]
        for j in range(3):
            t=j/3
            out.append((*[.5*(2*x+t*((y-u)+t*(2*u-5*x+4*y-v+t*(3*(x-y)+v-u))))
                          for u,x,y,v in zip(a,p,q,b)],ROOF))
    return [(y,min(1.42,x),min(z,controls[0][2]),c) for y,x,z,c in out]+[(*controls[-1],ROOF)]


def _skin(m,rows,width,corner,start,sill,window_color,split):
    """Loft a continuous quarter-ellipse around each of the four cab pillars."""
    n=9
    for d in ENDS:
        for s in ENDS:
            def row(level):
                y,w,z,_=level
                a=w-(1.42-width)
                return [(0,y,d*z)]+[(s*(a+(w-a)*math.sin(t)),y,d*(z-corner*(1-math.cos(t))))
                    for t in (math.pi*k/(2*n) for k in range(n+1))]+[(s*w,y,d*start),(s*w,y,0)]
            for lo,hi in zip(rows,rows[1:]):
                p,q=row(lo),row(hi)
                for j in range(len(p)-1):
                    if lo[0]==sill and j==0:
                        windshield(m,s,d,lo[2],hi[2],width,window_color,sill)
                    elif lo[0]==sill and j==n+1:
                        hull=[(d*z,y) for x,y,z in (p[j+1],p[j],q[j],q[j+1])]
                        side_window(m,s,d,hull,window_color,split)
                    else:
                        c=lo[3] if isinstance(lo[3],str) else lo[3][j!=0]
                        m.face([p[j],p[j+1],q[j+1],q[j]],c,normal=(s,1.0 if lo[0]>=3.625 else 0,d))
                        if lo[0]==sill and 1<=j<=n:
                            def inset(v):
                                x,y,z=v
                                t=(abs(x)-width)/(1.42-width)
                                return x-.084*s*t,y,z-.084*d*(1-t)
                            m.face([inset(v) for v in (p[j],p[j+1],q[j+1],q[j])],
                                   '849491','interior',(-s,0,-d))
            for level,up in ((rows[0],-1),(rows[-1],1)):
                m.face(row(level)+[(0,level[0],0)],level[3],normal=(0,up,0))


def shell(m,express,end,top):
    color=RED if express else GREEN
    high=CREAM if express else GREEN
    waist='8f1827' if express else MINT
    corner=.355 if express else .265
    width=1.105 if express else 1.165
    sill=2.29
    levels=[(.952,1.42,end-.142,DARK),(1.135,1.42,end,DARK),
            (1.205,1.42,end,(color,waist)),(1.408,1.42,end,color),
            (1.528,1.42,end,color),(sill,1.42,end,high)]
    crown=[(3.625,1.42,top),(3.675,1.42,top),(3.83,1.382,top-.018),
           (4.015,1.25,top-.104),(4.153,1.053,top-.235),(4.23,.83,top-.371)]
    _skin(m,levels+_shoulder(crown),width,corner,8.28,sill,high,8.955)
    for d in ENDS:
        for s in ENDS:
            for i in range(24):
                def edge(j,upper):
                    u=j/24
                    y=sill-.15-((.34 if express else .414)*(1-u)**(1.72 if express else 2.25))
                    if upper:y=sill if express else y+.15
                    return s*width*u,y,d*(end+.004)
                m.face([edge(i,0),edge(i+1,0),edge(i+1,1),edge(i,1)],
                       CREAM if express else MINT,normal=(0,0,d))
            if not express:
                # Carry the mint chevron through the curved shoulders to the body band.
                def belt(x,y,z):return s*x,y,d*z
                for j in range(9):
                    a=j*math.pi/18
                    b=(j+1)*math.pi/18
                    m.face([belt(width+(.004+1.42-width)*math.sin(t),y,end-corner+(.004+corner)*math.cos(t))
                            for t,y in ((a,2.14),(a,sill),(b,sill),(b,2.14))],MINT,normal=(s,0,d))
                m.box(1.42*s,2.14,0,1.423*s,sill,d*(end-corner),MINT)
            # Narrow grab rail aligned with the painted moulding below the screen.
            m.rod((s*.354,2.268,d*(end+.063)),(s*.975,2.268,d*(end+.063)),.015,DARK,n=6)
            for x in (.359,.965):
                m.rod((s*x,2.268,d*(end-.025)),(s*x,2.268,d*(end+.063)),.017,BRUSHED,n=6)


def badge(m,d,end,express):
    # Raised, segmented wheel enclosing the rail section.
    y = 2.055 if express else 2.027
    col = RED if express else IVORY
    def panel(points):
        m.face([(x*.795,y+h*.795,d*(end+.014)) for x,h in points],col,normal=(0,0,d))
    for i in range(40):
        def pt(k,r):
            a = math.radians(-57+k*294/40)
            return math.cos(a)*r,math.sin(a)*r
        panel([pt(i,.205),pt(i,.271),pt(i+1,.271),pt(i+1,.205)])
    for s in ENDS:
        panel([(0,-.258),(.066*s,-.226),(.123*s,-.161),(.063*s,-.148),(0,-.168)])
    panel([(-.05,-.236),(.05,-.236),(.05,.029),(-.05,.029)])
    panel(clipped(-.102,-.014,.102,.057,.016))
    panel([(-.193,-.274),(.193,-.274),(.158,-.222),(-.158,-.222)])
    panel([(-.052,.262),(.052,.262),(.042,.292),(-.042,.292)])


def facework(m,d,end,top,express):
    forward,back = ('headlight','taillight') if d==1 else ('taillight','headlight')
    normal = (0,0,d)
    color = RED if express else GREEN
    def text(y,z,w,h,t,fg,bg,font='bold',x=0):
        left,right = d*(x-w/2),d*(x+w/2)
        corners=[(left,y+h,d*z),(left,y,d*z),(right,y,d*z),(right,y+h,d*z)]
        if h>.1:m.raised(corners,t,fg,font=font)
        else:m.label(corners,t,fg,bg,font=font)
    # Single circular high beam in a rolled housing.
    m.rod((0,3.946,d*(top-.37)),(0,3.946,d*(top+.091)),.245,ROOF,n=16)
    m.rod((0,3.946,d*(top+.09)),(0,3.946,d*(top+.112)),.226,DARK,n=16)
    lamp(m,0,3.946,d,top+.146,.207,forward)
    m.box(-1.145,3.625,d*(top-.038),1.145,3.678,d*(top+.049),CREAM if express else GREEN)
    badge(m,d,end,express)
    # On the freight version the cast number plate sits on the lower moulding.
    m.box(-1.149,1.531,d*end,1.149,1.583,d*(end+.112),color)
    m.box(-1.134,1.559,d*(end+.112),1.134,1.576,d*(end+.116),STEEL)
    # Set the subscript as a separate numeral; Noto CJK omits U+2084.
    if express:
        text(1.607,end+.009,.267,.213,'DF',IVORY,RED,'din',-.408)
        text(1.607,end+.009,.113,.146,'4',IVORY,RED,'din',-.218)
        text(1.607,end+.009,.705,.213,'D 0488',IVORY,RED,'din',.193)
    else:
        for i in range(3):
            b = 1.306+i*.075
            m.box(-1.147,b,d*end,1.147,b+.074,d*(end+.035),MINT)
            m.box(-1.147,b,d*(end+.035),1.147,b+.016,d*(end+.043),'279f83')
        m.box(-.537,1.288,d*(end+.035),.537,1.539,d*(end+.054),IVORY)
        m.box(-.518,1.305,d*(end+.054),.518,1.521,d*(end+.058),PLATE)
        text(1.312,end+.061,.338,.2,'东风',IVORY,PLATE,'serif',-.335)
        text(1.315,end+.061,.098,.104,'4B',IVORY,PLATE,'din',-.115)
        text(1.315,end+.061,.547,.192,'7686',IVORY,PLATE,'din',.217)
    for s in ENDS:
        x = .89 if express else .936
        y = 2.055 if express else 2.044
        m.box(s*(x-.228),y-.126,d*(end-.022),s*(x+.228),y+.126,d*(end+.094),color)
        for a,c,depth in [(0,DARK,.1),(.012,SILVER,.105),(.028,'525457',.11)]:
            m.face([(s*u,v,d*(end+depth)) for u,v in clipped(x-.234+a,y-.13+a,x+.234-a,
                                                            y+.13-a,.025)],c,normal=normal)
        lamp(m,s*(x+.1),y,d,end+.131,.095,forward)
        lamp(m,s*(x-.1),y,d,end+.131,.089,back,True)
        text(1.771,end+.007,.316,.066,'接触网有电',IVORY,color,x=x*s)
        text(1.683,end+.007,.255,.066,'禁止攀登',IVORY,color,x=x*s)


def sides(m,s,express):
    color, belt, high, shade, edge = ((RED,RED,CREAM,'701c27','c14046') if express
        else (GREEN,MINT,GREEN,'123e35','377c61'))
    def panel(x,points,col):
        m.face([(s*x,y,z) for z,y in points],col,normal=(s,0,0))
    def strip(x,a,b,y,Y,col):
        panel(x,[(a,y),(b,y),(b,Y),(a,Y)],col)
    def vent(z,y,w,h,vertical=True):
        # Thin fins and recessed returns let each grille resolve at an angle.
        a,b = z-w/2,z+w/2
        panel(1.425,clipped(a,y,b,y+h,.028),shade)
        strip(1.429,a+.027,b-.027,y+.03,y+h-.03,'2a3031')
        if vertical:
            count = round(w/.075)
            step = (w-.06)/count
            for i in range(count):
                r = a+.033+i*step
                m.face([(s*x,v,u) for x,v,u in [(1.451,y+.033,r),(1.451,y+h-.03,r),
                       (1.435,y+h-.03,r+step*.57),(1.435,y+.033,r+step*.57)]],
                       edge if i%5==0 else color,normal=(s,0,0))
        else:
            count = round(h/.071)
            step = (h-.06)/count
            for i in range(count):
                r = y+.032+i*step
                m.face([(s*x,u,v) for x,u,v in [(1.455,r,a+.033),(1.455,r,b-.033),
                       (1.431,r+step*.62,b-.033),(1.431,r+step*.62,a+.033)]],edge,
                       normal=(s,0,0))
        strip(1.454,a,b,y+h-.026,y+h,edge)
        strip(1.454,z-.017,z+.017,y+.026,y+h-.024,color)
    def pane(z,w):
        for r,x,c in [(0,1.424,shade),(.016,1.428,STEEL),(.034,1.432,BLACK),
                      (.061,1.436,'233844')]:
            panel(x,clipped(z-w/2+r,2.666+r,z+w/2-r,3.486-r,.094-r*.65),c)
        strip(1.44,z-w/2+.065,z+w/2-.065,3.235,3.374,'3c515d')

    # Cooling shutters and filter boxes are concentrated at end II.
    m.box(1.415*s,3.615,-7.327,1.453*s,3.671,7.327,high)
    for i in range(4):
        z = -6.463+1.156*i
        vent(z,1.684,1.076,.807 if express else .635)
        if express:
            pane(z,.797)
        else:
            vent(z,2.651,1.018,.823)
    for i,z in enumerate((-1.996,-.92,.156,1.232,2.308,3.384,4.46,5.536,6.612)):
        if express:
            if i in (1,2): continue
            if i not in (4,7): pane(z,.726)
            if i in (0,3,4,6,8): vent(z,1.765,.758,.685,False)
        else:
            if i in (0,1): vent(z,1.782,.883,.499,False)
            if i>=3:
                pane(z,.847)
                vent(z,1.672,.851,.642,i>5)
    for z in (-7.162,-2.334,.69,4.998,7.164):
        strip(1.423,z,z+.015,1.548,2.351,shade)
        strip(1.423,z,z+.015,2.537,3.614,'cbb995' if express else shade)
    if express:
        # Machinery access door between the No. 1 cab and the coolers.
        z = -.404
        panel(1.428,clipped(z-.398,1.375,z+.398,3.529,.05),shade)
        strip(1.433,z-.367,z+.367,1.421,2.53,color)
        strip(1.433,z-.367,z+.367,2.53,3.49,high)
        panel(1.438,clipped(z-.242,2.726,z+.242,3.383,.096),BLACK)
        panel(1.442,clipped(z-.21,2.76,z+.21,3.35,.07),'243844')
        strip(1.444,z+.149,z+.331,2.165,2.205,SILVER)
    else:
        # Corrugated metal sill.
        for y in (1.408,1.46,1.511):
            strip(1.427,-7.315,7.315,y,y+.014,'268f78')
    for z in (-6.3,-2.9,2.9,6.3):
        m.box(1.416*s,1.119,z-.162,1.457*s,1.267,z+.162,DARK)
        strip(1.461,z-.128,z+.128,1.171,1.235,STEEL)
    strip(1.427,6.08,6.897,1.285,1.482,PLATE)
    wall_label(m,s,6.488,1.314,.706,.126,'大连机车车辆厂',IVORY,PLATE,x=1.435)
    wall_label(m,s,-1.814,1.257,1.687,.084,
               '最高速度 145 km/h' if express else '最高速度 100 km/h',IVORY,color,x=1.433)

    for d in ENDS:
        # The front and rear crew apertures receive operating door leaves.
        for z in (7.306,8.276):
            m.box(1.327*s,.415,(z-.021)*d,1.389*s,.986,(z+.021)*d,DARK)
        for i in range(3):
            y=.412+i*.256
            m.box(1.29*s,y,7.306*d,1.456*s,y+.041,8.276*d,STEEL)
            strip(1.46,7.306*d,8.276*d,y+.027,y+.042,SILVER)
        wall_label(m,s,8.997*d+.4*s,1.694,.394,.238,'东风',IVORY,color,'serif',x=1.43)
        wall_label(m,s,8.997*d+.129*s,1.694,.137,.117,'4D' if express else '4B',
                   IVORY,color,'din',x=1.43)
        wall_label(m,s,8.997*d-.264*s,1.694,.605,.223,'0488' if express else '7686',
                   IVORY,color,'din',x=1.43)
        wall_label(m,s,8.282*d,3.217,.11,.191,'Ⅰ' if d>0 else 'Ⅱ',
                   shade if express else IVORY,high,x=1.433)


def cooler(m,z):
    # Blades under a raised four-ring fan guard.
    m.rod((0,4.23,z),(0,4.285,z),.812,BRUSHED,n=30)
    m.disc((0,4.291,z),(0,1,0),.776,BLACK,n=28)
    for i in range(10):
        def polar(r,t):
            a = (i+t)*math.tau/10
            return (r*math.cos(a),4.296,z+r*math.sin(a))
        m.face([polar(.124,0),polar(.723,.15),polar(.748,.602),polar(.125,.909)],
               '535d64',normal=(0,1,0))
    m.rod((0,4.291,z),(0,4.337,z),.156,'848b8f',n=12)
    for radius in (.272,.427,.589,.752):
        for j in range(34):
            def point(r,i):
                u = math.tau*i/34
                return (r*math.cos(u),4.324,z+r*math.sin(u))
            m.face([point(radius,j),point(radius,j+1),point(radius+.017,j+1),
                    point(radius+.017,j)],STEEL,normal=(0,1,0))
    for i in range(4):
        a = math.pi*i/4
        x,w = .794*math.cos(a),.794*math.sin(a)
        m.rod((-x,4.328,z-w),(x,4.328,z+w),.016,SILVER,n=4)


def roof(m,express):
    for z in (-5.91,-3.809):
        cooler(m,z)
    for z in (-7.265,-4.865,-2.588,.125,2.627,4.797,7.265):
        for s in ENDS:
            pts = [(.02,4.243),(.835,4.243),(1.065,4.165),(1.263,4.024),(1.397,3.831)]
            for (x,y),(X,Y) in zip(pts,pts[1:]):
                m.face([(x*s,y,z-.028),(x*s,y,z+.028),(X*s,Y,z+.028),(X*s,Y,z-.028)],
                       STEEL,normal=(0,1,0))
    for s in ENDS:
        m.box(.784*s,4.229,-7.31,.834*s,4.259,7.31,STEEL)
        # Louver banks follow the curved shoulder over the engine.
        for i in range(7 if express else 5):
            z = -2.468+i*1.315
            def slot(t,u,c,delta):
                def v(k,r):
                    return (s*(1.382-.132*k+delta),3.83+.185*k,r)
                m.face([v(t,z),v(t,z+1.224),v(u,z+1.224),v(u,z)],c,normal=(s,1,0))
            slot(.03,.973,DARK,.006)
            for k in range(4):
                slot(.072+k*.236,.166+k*.236,'8c9292',.017)
    # Exhaust muffler, twin stacks, generator air intakes and roof hatch.
    m.box(-.716,4.23,-2.21,.716,4.285,3.474,'72797f')
    for z in (-1.35,2.491):
        m.box(-.54,4.285,z-.486,.54,4.353,z+.486,'555b62')
        m.box(-.445,4.353,z-.317,.445,4.413,z+.317,'303740')
        m.box(-.381,4.413,z-.242,.381,4.424,z+.242,'11181e')
        m.box(-.032,4.424,z-.24,.032,4.436,z+.24,STEEL)
    for z in (-.291,.09,.468,.846,1.224):
        m.box(-.702,4.285,z,.702,4.324,z+.051,'9aa3aa')
    for i in range(2 if express else 1):
        z = 4.053+i*1.465
        m.box(-.67,4.23,z-.503,.67,4.347,z+.503,STEEL)
        m.box(-.619,4.347,z-.435,.619,4.352,z+.435,DARK)
        for j in range(8):
            b = z-.419+.107*j
            m.box(-.605,4.352,b,.605,4.382,b+.061,ROOF)
    for d in ENDS:
        m.box(-.596,4.23,d*7.537,.596,4.28,d*8.686,'a0a4a2')
        m.box(-.262,4.23,d*8.876,.262,4.294,d*9.055,STEEL)
        for s in ENDS:
            x = s*.166
            m.rod((x,4.313,d*8.841),(x,4.349,d*9.156),.046,STEEL,n=6)
            m.rod((x,4.343,d*9.118),(x,4.359,d*9.24),.088,ROOF,n=8)
            m.disc((x,4.359,d*9.246),(0,0,d),.068,BLACK,n=8)


def underframe(m):
    # Suspended fuel tank between air reservoirs, with separate battery doors.
    m.box(-1.031,.377,-2.354,1.031,1.15,2.354,DARK)
    m.box(-.977,.338,-2.181,.977,.377,2.181,BLACK)
    for s in ENDS:
        m.box(1.031*s,.452,-2.273,1.212*s,1.123,2.273,'495058')
        for i in range(5):
            z = -1.798+i*.899
            m.box(1.212*s,.522,z-.427,1.233*s,1.071,z+.427,'687178')
            m.box(1.233*s,.909,z-.109,1.266*s,.946,z+.109,DARK)
            m.box(1.267*s,.933,z-.093,1.274*s,.944,z+.093,BRUSHED)
            for t in ENDS:
                m.box(1.233*s,.536,z+.284*t,1.253*s,.609,z+.348*t,SILVER)
        for d in ENDS:
            x = s*.894
            m.rod((x,.811,d*2.328),(x,.811,d*3.232),.303,STEEL,n=12)
            for z in (2.506,3.055):
                m.rod((x,.811,d*z),(x,.811,d*(z+.053)),.318,DARK,n=12)
            m.rod((x,.811,d*3.232),(x,.811,d*3.29),.174,DARK,n=8)
            m.rod((s*1.198,.774,d*2.91),(s*1.198,1.124,d*2.91),.034,STEEL,n=6)
        m.rod((s*1.184,.458,-2.363),(s*1.184,.458,2.363),.042,BLACK,n=6)


def pilot(m,d,end,express):
    color = '65737d' if express else 'a6ac9e'
    z = end-.215
    m.box(-1.205,.861,d*9.412,1.205,1.153,d*z,DARK)
    m.box(-1.325,.951,d*z,1.325,1.145,d*(end-.094),color)
    m.box(-.419,.503,d*z,.419,.97,d*(end-.087),BLACK)
    m.box(-.359,.283,d*z,.359,.516,d*(end-.073),PILOT)
    m.box(-.369,.866,d*(end-.087),.369,.929,d*(end-.022),STEEL)
    for s in ENDS:
        m.box(s*.336,.672,d*z,s*1.324,.968,d*(end-.094),color)
        m.box(s*.336,.284,d*z,s*1.291,.672,d*(end-.084),PILOT)
        # Side returns of the pilot clear the leading bogie.
        for y,Y,left,right,x,c in [(.284,.672,9.698,9.415,1.291,PILOT),
                                  (.672,1.145,9.415,9.085,1.324,color)]:
            m.face([(s*x,y,d*left),(s*x,y,d*z),(s*x,Y,d*z),(s*x,Y,d*right)],
                   c,normal=(s,0,0))
            m.face([(s*x,y,d*left),(s*x,Y,d*right),(s*.73,Y,d*right),(s*.73,y,d*left)],
                   c,normal=(0,0,-d))
        # Horizontal slots set back between three raked plough ribs.
        for k in range(3):
            y = .306+.126*k
            w = 1.139+k*.054
            m.face([(s*x,v,d*(end-.079)) for x,v in clipped(.279,y,w,y+.089,.032)],
                   BLACK,normal=(0,0,d))
        m.box(s*.341,.256,d*(end-.125),s*1.292,.288,d*(end+.075),PLATE)
        m.box(s*.232,.262,d*(end-.138),s*.337,.498,d*(end-.059),PILOT)
        for x in (.516,1.181):
            m.rod((s*x,.923,d*(end-.104)),(s*x,.923,d*(end-.009)),.061,DARK,n=8)
            m.disc((s*x,.923,d*(end-.004)),(0,0,d),.046,PLATE if x<1 else STEEL,n=6)
        m.rod((s*.51,.923,d*end),(s*.435,.7,d*(end+.038)),.025,BLACK,n=5)
        m.rod((s*.435,.7,d*(end+.038)),(s*.535,.395,d*(end+.035)),.025,BLACK,n=5)
        m.box(s*.513,.337,d*(end-.087),s*.557,.412,d*(end+.057),STEEL)
        m.rod((s*.228,1.043,d*(end-.029)),(s*1.157,1.043,d*(end-.029)),.017,STEEL,n=5)
        for x in (.23,1.156):
            m.rod((s*x,1.043,d*(end-.104)),(s*x,1.043,d*(end-.029)),.018,STEEL,n=5)


def lamp(m,x,y,d,z,r,group,tail=False):
    """Recessed reflector, spun bezel, lens and three faceplate fasteners."""
    n=24 if r>.15 else 16
    def circle(radius,depth):
        return [(x+r*radius*math.cos(math.tau*i/n),y+r*radius*math.sin(math.tau*i/n),
                 d*(z+depth*r)) for i in range(n)]
    prev=circle(.96,-.46)
    for diameter,depth,col in ((1,-.1,STEEL),(.94,.023,BRUSHED),(.815,.023,'343941'),
                               (.747,-.066,BLACK),(.591,-.112,'8f2031' if tail else 'a7a69a')):
        ring=circle(diameter,depth)
        for j in range(n):
            a=math.tau*j/n
            m.face([prev[j-1],prev[j],ring[j],ring[j-1]],col,
                   normal=(.16*math.cos(a),.16*math.sin(a),d))
        prev=ring
    m.face(prev,'76172a' if tail else 'c7d2c8',normal=(0,0,d))
    m.face(circle(.728,-.036),'ff2c29' if tail else 'ffeea8',group,(0,0,d))
    m.face(circle(.49,-.015),'ff8756' if tail else 'fffdf1',group,(0,0,d))
    for j in range(3):
        a=math.tau*j/3
        m.disc((x+r*.876*math.cos(a),y+r*.876*math.sin(a),d*(z+.034*r)),
               (0,0,d),r*.047,BLACK,n=6)
    # Shallow specular glint across the upper rim of the lens.
    for j in range(5):
        m.face([(x+rad*r*math.cos(u),y+rad*r*math.sin(u),d*(z+.032*r))
                for k,rad in ((j,.568),(j,.706),(j+1,.706),(j+1,.568))
                for u in [.927+.279*k]],'d2f2ff5f','glass',(0,0,d))


def cab(m,d,end,top,sill,z0,desk_z,corner,width,tint):
    """Continuous inner shell. Crew door, new deck and driving desk are added by the builder."""
    def box(x,y,z,X,Y,Z,c,g='interior'):
        m.box(x,y,d*z,X,Y,d*Z,c,g)
    # Trapezoidal deck with a continuous edge under the full width of the windscreen.
    # Recess the lower knee panels into the rollback of the anticlimber.
    box(-1.328,1.008,desk_z+.317,1.328,1.461,end-corner-.151,tint)
    box(-1.328,1.461,desk_z+.317,1.328,sill-.078,end-corner-.022,tint)
    box(-1.335,sill-.083,desk_z+.296,1.335,sill-.025,end-corner-.012,'334149')
    for s in ENDS:
        rim=[(0,desk_z+.288),(1.344,desk_z+.288),(1.344,end-corner)]
        for j in range(1,10):
            t=math.pi*j/18
            rim.append((width+(1.344-width)*math.cos(t),end-corner+(corner-.073)*math.sin(t)))
        rim.append((0,end-.073))
        m.face([(x*s,sill-.018,z*d) for x,z in rim],UPHOLSTERY,'interior',(0,1,0))
        for (x,z),(X,Z) in zip(rim,rim[1:]):
            m.face([(s*u,v,d*w) for u,w,v in [(x,z,sill-.018),(X,Z,sill-.018),
                    (X,Z,sill-.083),(x,z,sill-.083)]],'283638','interior',(0,0,-d))
    # Period mint-green console extension with a radio, numbered cautions and
    # adjustable defroster vents beside the main traction and pneumatic gauges.
    def front(x,y,w,h,delta,ink):
        m.face([(a*d,b,(desk_z+delta)*d) for a,b in
               [(x+w,y+h),(x+w,y),(x,y),(x,y+h)]],ink,'interior',(0,0,-d))
    def label(x,y,w,h,delta,text,ink,paper):
        m.label([(a*d,b,(desk_z+delta)*d) for a,b in
               [(x+w,y+h),(x+w,y),(x,y),(x,y+h)]],text,ink,paper,'interior')
    box(-1.311,1.771,desk_z+.303,1.311,sill-.088,desk_z+.317,'38534f')
    front(-1.305,1.826,2.61,sill-1.93,.302,'4b6761')
    y=sill-.202
    front(.209,y-.012,.559,.112,.298,'2c3c3c')
    label(.219,y,.538,.09,.295,'彻底瞭望    确认信号','ffd49d','303c39')
    for x in (-1.221,-.198,.892):
        front(x,y-.049,.325,.145,.299,'2b3a3e')
        for j in range(4):
            front(x+.011,y-.033+j*.029,.303,.013,.296,'899490')
        front(x+.135,y-.029,.025,.098,.294,'364548')
    x=-.856
    box(d*x,y-.215,desk_z+.248,d*(x+.598),y+.094,desk_z+.301,'2a3436')
    front(x+.026,y-.191,.546,.262,.245,'3d4a4f')
    front(x+.061,y-.053,.309,.094,.243,BLACK)
    label(x+.078,y-.041,.272,.07,.241,'列车无线调度','99eae0','142326')
    for i,c in enumerate(('e1784a','b6bdbb','b6bdbb','b6bdbb','a4b356')):
        front(x+.066+.065*i,y-.146,.048,.051,.242,c)
    for radius,dep,c in ((.081,.238,STEEL),(.067,.23,BLACK),(.047,.228,'41474b')):
        m.disc((d*(x+.465),y-.052,d*(desk_z+dep)),(0,0,-d),radius,c,'interior',13)
    front(x+.46,y-.052,.009,.041,.226,IVORY)
    # The removable demister grille and central opening handles.
    for i in range(6):
        box(-.107,1.30+.088*i,desk_z+.308,.107,1.339+.088*i,desk_z+.317,'667471')
    box(-.04,sill-.021,end-.15,.04,sill+.019,end-.078,'434e50')
    # Service rack and longitudinal lamp units in the headliner.
    box(-1.373,3.627,z0-.66,1.373,3.65,top-.217,'d6dcce')
    box(-1.21,3.626,top-.24,1.21,3.65,top-.066,'a9b4ac')
    box(-.147,3.582,z0-.608,.147,3.626,top-.235,'a2b0ac')
    for j in range(8):
        a=z0+.33+j*.068
        box(-.091,3.578,a,.091,3.582,a+.029,'485456')
    for s in ENDS:
        box(s*1.336,1.002,z0+.496,s*1.41,1.694,end-corner-.307,tint)
        box(s*1.336,1.694,z0+.496,s*1.41,sill-.041,end-corner-.011,tint)
        box(s*1.315,sill-.048,z0+.496,s*1.41,sill,end-corner-.011,'6f817f')
        box(s*1.32,3.601,z0+.493,s*1.406,3.672,top-corner+.014,'879999')
        box(s*.318,3.591,z0+.1,s*.478,3.625,top-.602,'85908e')
        box(s*.34,3.583,z0+.117,s*.455,3.592,top-.632,'fff4d7','light')
        for j in range(3):
            z=z0+.129+j*(top-z0-.786)*.5
            box(s*.334,3.579,z,s*.461,3.592,z+.018,'aeb4ad')
        # Safety grip, door jamb and a recessed equipment bin next to the driver's leg.
        x=s*1.252
        z=z0+.606
        m.rod((x,1.344,d*z),(x,2.133,d*z),.019,BRUSHED,'interior',7)
        for y in (1.362,2.118):
            m.rod((x,y,d*z),(s*1.362,y,d*z),.017,STEEL,'interior',6)
        box(s*1.25,1.107,desk_z-.467,s*1.34,1.441,desk_z+.26,'45514e')
        box(s*1.227,1.408,desk_z-.489,s*1.342,1.459,desk_z+.284,'75827b')
        for k in range(4):
            box(s*1.246,1.153+k*.056,desk_z-.366,s*1.251,1.179+k*.056,desk_z+.175,'283331')
    # Dielectric strip and headlight cabling along the central post.
    m.rod((0,sill+.02,d*(end-.144)),(0,3.61,d*(top-.144)),.017,DARK,'interior',8)


def build(m,key):
    length,_ = MODELS[key]
    express = key=='df4d'
    end,top = (10.33,9.909) if express else (10.245,10.048)
    shell(m,express,end,top)
    roof(m,express)
    underframe(m)
    for d in ENDS:
        sides(m,d,express)
        facework(m,d,end,top,express)
        cab(m,d,end,top,2.29,7.79,9.39,.355 if express else .265,
            1.105 if express else 1.165,'92a4a1' if express else '8c9f94')
        pilot(m,d,end,express)
        coupler(m,length,d)
