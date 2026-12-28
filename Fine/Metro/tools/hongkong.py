"""Hong Kong urban line cabs. Separate rebuilt Metro-Cammell and Q profiles.

The length convention is the nominal HKRail vehicle envelope. The cab-end
clearance, platform height and half-width are scaled to the pack gauge.
"""
from math import cos, sin, pi, sqrt
from coaches import side
from mesh import add, mul
from aperture import planes, split

STEEL, BRIGHT, SHADOW = 'bec3c6','e1e4e4','8b959d'
GRAPHITE, BLACK, RUBBER = '303841','111820','090e13'
RED = 'c92035'
WINDOW, LED = '253947','fff8db'
PLAIN = 'c9cdd0'
MODELS = {
    'hkq':dict(city='香港',line='觀塘',model='Q-Train',train='A',doors=5,
               head=23.23,mid=22.,nose=2.84,
               bands=[(1.022,SHADOW),(1.617,STEEL),(1.687,RED),(1.751,STEEL),
                      (2.907,'2b333c'),(3.09,STEEL)],door='bands',
               accent='00a040',seat='9ca8af',number='A753',
               start='黃埔',via=['何文田','旺角','九龍塘','彩虹','觀塘','油塘'],dest='調景嶺',
               consist='HPMMPMPT',
               sources=['https://www.mtr.com.hk/ch/corporate/projects/projects_ops_improve_train.html',
                        'https://www.hkrail.net/hk/RollingStockMTR/MTR_URL_Q-Train/',
                        'https://www.mtr.com.hk/archive/corporate/en/press_release/PR-22-071-C.pdf'],
               note='市区线愿景列车。弧面黑色车头、红色饰边及分列式灯组。'),
    'hkm':dict(city='香港',line='荃灣',model='M-Train',train='A',doors=5,
               head=23.08,mid=22.,nose=2.26,
               bands=[(.987,SHADOW),(1.595,PLAIN),(1.667,RED),(2.958,PLAIN),
                      (3.016,RED),(3.09,PLAIN)],door=PLAIN,
               accent='ed1b2f',seat='aeb8c1',number='A214',
               start='荃灣',via=['葵芳','美孚','深水埗','旺角','尖沙咀','金鐘'],dest='中環',
               consist='HPMMPMPT',
               sources=['https://www.hkrail.net/hk/RollingStockMTR/MTR_URL_M-Train/',
                        'https://stationrailvoyageinfo.mtr.com.hk/tc/years-on-the-rail',
                        'https://en.wikipedia.org/wiki/MTR_Metro_Cammell_EMU_%28DC%29'],
               note='都城嘉慕现代化列车。银灰平头、中央逃生门及双侧分体风挡。')
}
ARCH=[(.91,1.42),(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
      (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
# (height, centre-line setback from coupling plane, body's material below)
Q=[(.50,.625,GRAPHITE),(.659,.47,GRAPHITE),(.76,.387,'515965'),(.883,.306,SHADOW),
   (.91,.286,STEEL),(1.022,.238,STEEL),(1.191,.194,BRIGHT),(1.33,.178,STEEL),
   (1.59,.173,BLACK),(1.617,.173,BLACK),(1.687,.175,BLACK),(1.751,.178,BLACK),
   (2.05,.20,BLACK),(2.61,.285,BLACK),(2.907,.355,BLACK),(3.09,.408,BLACK),
   (3.175,.44,BLACK),(3.322,.51,RED),(3.454,.606,RED),(3.54,.758,RED),
   (3.582,.915,STEEL),(3.608,1.12,STEEL),(3.616,1.4,SHADOW)]
M=[(.523,.71,GRAPHITE),(.653,.621,GRAPHITE),(.738,.522,SHADOW),(.823,.404,SHADOW),
   (.91,.347,STEEL),(.987,.318,PLAIN),(1.122,.288,PLAIN),(1.444,.275,PLAIN),
   (1.595,.281,BLACK),(1.667,.285,BLACK),(2.443,.338,BLACK),
   (2.958,.377,BLACK),(3.016,.387,BLACK),(3.09,.410,BLACK),(3.175,.436,BLACK),
   (3.322,.51,PLAIN),(3.454,.601,PLAIN),(3.54,.734,STEEL),
   (3.582,.861,STEEL),(3.608,1.04,STEEL),(3.616,1.28,SHADOW)]


def interp(table,h):
    if h<=table[0][0]: return table[0][1]
    for a,b in zip(table,table[1:]):
        if h<=b[0]:
            return a[1]+(b[1]-a[1])*(h-a[0])/(b[0]-a[0])
    return table[-1][1]


def corners(a,b,c,d,r):
    return [(a+r,b),(c-r,b),(c,b+r),(c,d-r),(c-r,d),(a+r,d),(a,d-r),(a,b+r)]


def badge(m,center,r,normal):
    # Enamelled central emblem, with a pair of flared white tracks.
    m.disc(center,normal,r,RED,n=28)
    nx,_,nz=normal
    def pt(x,y):
        return add(add(add(center,mul(normal,.004)),mul((nz,0,-nx),r*x)),(0,r*y,0))
    m.face([pt(-.094,-.842),pt(.094,-.842),pt(.094,.842),pt(-.094,.842)],'ffffff',normal=normal)
    path=[(0,.073),(.224,.122),(.408,.236),(.529,.414),(.576,.599)]
    for s in [-1,1]:
        for d in [-1,1]:
            for (x,y),(a,b) in zip(path,path[1:]):
                m.face([pt(u*s,v*d) for u,v in ((x,y-.089),(a,b-.089),(a,b+.089),(x,y+.089))],
                       'ffffff',normal=normal)


def coupler(m,end,q):
    # BSI automatic coupler, recessed under the gangway rescue door.
    def box(x,y,z,X,Y,Z,t):
        m.box(x,y,end-z,X,Y,end-Z,t)
    box(-.336,.515,1.25,.336,.851,.448,GRAPHITE)
    box(-.226,.572,.938,.226,.769,.162,'505a64')
    box(-.245,.504,.386,.245,.807,.195,'313942')
    box(-.215,.557,.193,.215,.75,.046,'515960')
    box(-.231,.71,.161,.231,.812,.022,'414850')
    box(-.178,.728,.028,.178,.787,.018,BLACK)
    box(-.224,.465,.288,.224,.532,.11,'30373b')
    for d in (-1,1):
        for j in range(3):
            box(d*(.045+j*.043),.735,.017,d*(.07+j*.043),.785,.014,'6e7067')
        m.rod((d*.114,.621,end-.054),(d*.114,.621,end-.022),.065,SHADOW,n=9)
        m.disc((d*.114,.621,end-.018),(0,0,1),.046,BLACK,n=9)
        m.rod((d*.308,.54,end-.68),(d*.615,.45,end-.874),.037,BLACK,n=6)
        box(d*.587,.397,.833,d*.668,.559,1.3,'4b5461')
        box(.79*d,.457,1.376,1.01*d,.772,1.93,'393e46')
    box(-1.134,.388,1.145,1.134,.474,.859,GRAPHITE)
    if not q:
        box(-.742,.437,1.19,.742,.532,1.122,RED)



def desk(key):
    # Cab to the right of the central emergency exit, looking towards +Z.
    return (1.47 if key=='hkq' else 1.13),-.53


def _profile(table,stations):
    """Hermite fairing sections through the original longitudinal stations."""
    def slope(j):
        a,b=table[j:j+2]
        return (b[1]-a[1])/(b[0]-a[0])
    def tangent(j):
        if j==0:return slope(j)
        if j==len(table)-1:return slope(j-1)
        a,b=slope(j-1),slope(j)
        return 2*a*b/(a+b) if a*b>0 else 0.
    rows=[table[0]]
    for i,(a,b) in enumerate(zip(table,table[1:])):
        span=b[0]-a[0]
        steps=1 if span<.08 else 2 if span<.25 else 3 if span<.42 else 4
        levels=set(a[0]+span*j/steps for j in range(1,steps))
        levels.update(y for y in stations if a[0]<y<b[0])
        for y in sorted(levels):
            t=(y-a[0])/span
            z=a[1]+(b[1]-a[1])*t*t*(3-2*t)+span*t*(1-t)*((1-t)*tangent(i)-t*tangent(i+1))
            rows.append((y,z,b[2]))
        rows.append(b)
    return rows


def _pane(m,point,rect,normal,r=.071,sweep=0):
    """Jamb, rolled trim, rubber seals, moulded recess and two-sided glass."""
    x,y,X,Y=rect
    size=X-x
    s=normal
    rev=tuple(-v for v in s)
    def spans(t):
        return max(0,t-.15)**2*sweep
    def row(h,a):
        t=(h-y)/(Y-y)
        u=min(h-y,Y-h)
        # The return radius is faired into the aperture, keeping the sill straight.
        fillet=r-sqrt(max(0,r*r-(max(0,r-u))**2))
        return x+a+fillet*.44,X-a-fillet-spans(t)
    levels=[y,y+.018,y+.043,y+r,y+(Y-y)*.31,y+(Y-y)*.53,y+(Y-y)*.78,Y-r,Y-.043,Y-.018,Y]
    levels=sorted(set(levels))
    def span(l,r,h,d,count=1):
        return [point(l+(r-l)*i/count,h,d) for i in range(count+1)]
    def join(A,B,c,g='body',n=None):
        for i in range(1,len(A)):
            m.face([A[i-1],A[i],B[i],B[i-1]],c,g,s if n is None else n)
    count=5 if s[2] and size>.6 else 2 if s[2] else 1
    for j,(a,b) in enumerate(zip(levels,levels[1:])):
        def section(h):
            l,u=row(h,0.)
            def rail(edge,sign,outer):
                return [point(v,h,d) for v,d in [
                    (outer,0),(edge+sign*.009,.005),(edge+sign*.018,.017),
                    (edge+sign*.027,.015),(edge+sign*.045,.011),
                    (edge+sign*.045,-.047),(edge+sign*.014,-.081),(outer,-.078)]]
            return [rail(l,1,x),rail(u,-1,X)]
        for low,high in zip(section(a),section(b)):
            for t,c in enumerate(('28333f','64717c','111a22',RUBBER,'24303a','4b5964','374651')):
                g='interior' if t>=5 else 'body'
                n=s if t<4 else rev if t>=5 else None
                m.face([low[t],low[t+1],high[t+1],high[t]],c,g,n)
        A=row(a,.045); B=row(b,.045)
        if j<2 or j>=len(levels)-3:
            c='596774' if j in (0,len(levels)-2) else RUBBER
            join(span(*A,a,.011,count),span(*B,b,.011,count),c)
            join(span(*A,a,-.053,count),span(*B,b,-.053,count),'374651','interior',rev)
        else:
            join(span(*A,a,.004,count),span(*B,b,.004,count),'19384f69','glass')
            join(span(*A,a,-.004,count),span(*B,b,-.004,count),'7596b12c','glass',rev)
        if j in (2,len(levels)-3):
            join(span(*A,a,.011,count),span(*A,a,-.053,count),'202e39','interior',(0,1 if j==2 else -1,0))


def _slots(q):
    # Axes of the crew door and separate sliding window on each side.
    return [(.226,.831 if q else .793,1.853,2.864),
            (1.03 if q else .992,1.796 if q else 1.416,1.925,2.858)]


def _sideface(m,s,root,pts,c,q):
    # Trim all side panels through to the cab, including the crew-door skins.
    coords=[(z-root,y,x) for x,y,z in pts]
    pieces=[coords]
    for a,b,lo,hi in _slots(q):
        if min(v[1] for v in coords)>=hi or max(v[1] for v in coords)<=lo:continue
        halfspaces=planes([(a,lo),(b,lo),(b,hi),(a,hi)])
        pieces=[out for poly in pieces for out in split(poly,halfspaces)[0] if len(out)>2]
    for piece in pieces:
        m.face([(x,y,root+z) for z,y,x in piece],c,normal=(s,0,0))


def _liner(m,root,end,q):
    reach=1.87 if q else 1.53
    m.box(-1.327,3.143,root,1.327,3.194,root+reach,'c5cacc','interior')
    m.box(-1.335,.866,root,1.335,.995,root+reach,'475561','interior')
    for s in (-1,1):
        for lo,hi,c in [(1,1.698,'707b85'),(1.698,1.77,'455764'),(1.77,1.85,'b1bbbe'),
                        (2.878,3.034,'6b7783'),(3.034,3.17,'c3c9cd')]:
            m.box((1.345 if lo in (1.698,3.034) else 1.354)*s,lo,root,1.409*s,hi,root+reach,c,'interior')
        for a,b,lo,hi in _slots(q):
            if lo>1.86:m.box(s*1.35,1.84,root+a,s*1.406,lo,root+b,'4b5662','interior')
            for z in (a,b):
                m.box(s*1.353,lo,root+z-.014,s*1.406,hi,root+z+.014,'3a4754','interior')
        for a,b in [(0,.224),(.831 if q else .793,1.03 if q else .992),(1.796 if q else 1.416,reach)]:
            m.box(s*1.361,1.85,root+a,s*1.407,2.88,root+b,'42515f','interior')
        m.box(s*.59,3.118,root+.144,s*.636,3.144,root+reach-.094,'fff4d9','light')
        for j in range(4):
            x=.847+j*.041
            m.box(s*x,3.136,root+.31,s*(x+.019),3.144,root+reach-.191,'4e5965','interior')
    # Folded rescue door and roller blind header.
    stop=end-(.5 if q else .47)
    for s in (-1,1):
        # Moulded return below the windscreens and raised anti-slip vestibule.
        m.box(s*.321,1.0,stop-.064,s*1.129,1.692,stop-.017,'495863','interior')
        m.box(s*.319,1.686,stop-.154,s*1.137,1.706,stop-.017,'26313b','interior')
        m.box(s*.266,1.707,stop,s*.315,2.995,stop+.047,'445462','interior')
        m.rod((s*.296,1.291,stop-.071),(s*.296,1.877,stop-.071),.018,'a7acb0@metal','interior')
        for h in (1.291,1.877):
            m.rod((s*.296,h,stop-.071),(s*.296,h,stop+.02),.017,'788893','interior')
        m.box(.335*s,2.865,stop-.141,1.12*s,3.108,stop-.086,'2b3745','interior')
        m.rod((s*.379,2.898,stop-.155),(s*1.086,2.898,stop-.155),.024,'58626a','interior')
    floor_z=root+desk('hkq' if q else 'hkm')[0]+.18
    m.box(-1.127,.968,floor_z,1.127,.999,stop,'4a5661@rubber','interior')
    m.box(-.323,1.002,stop,.323,1.788,stop+.062,'53616e','interior')
    m.label([(.209,1.657,stop-.008),(.209,1.574,stop-.008),(-.209,1.574,stop-.008),(-.209,1.657,stop-.008)],'緊急出口','f6f8f8','29755e','interior')

def front(m,key,root,end):
    spec=MODELS[key]
    q=key=='hkq'
    outer=1.19 if q else 1.23
    ylow=1.77 if q else 1.814
    cy=1.848 if q else 2.118
    cY=2.779 if q else 2.74
    rows=_profile(Q if q else M,[ylow,2.814,cy,cY])
    def pt(x,y,k=0):
        # The Q fascia is bowed in two axes. The M cab is just slightly raked.
        w=interp(ARCH,y)
        f=x/max(.01,w)
        fall=(.147*f*f+.085*f**6) if q else .061*f*f
        z=end-interp(rows,y)-fall
        return x,y,z+k
    # Straight deck, roof arch and front curve. Each side joins the nose along
    # the outboard edge of the windscreen panels.
    def ring(i,s):
        y=rows[i][0]
        w=interp(ARCH,y)
        b=outer/1.42
        face=[pt(s*w*u,y) for u in (0,.256/1.42,.348/1.42,.319,.435,.551,.663,.765,b)]
        x0,_,z0=face[-1]
        roll=.41 if q else .254
        for t in (.12,.25,.38,.51,.64,.77,.9,1):
            u=t*pi/2
            face.append((s*(abs(x0)+(w-abs(x0))*sin(u)),y,z0-roll*(1-cos(u))))
        face.append((s*w,y,root if y>=.91 else root+(.91-y)*2.31))
        return face
    for s in (-1,1):
        for i in range(1,len(rows)):
            a,b=ring(i-1,s),ring(i,s)
            y,_,c=rows[i]
            h=(rows[i-1][0]+y)*.5
            flank_color=next((col for hi,col in spec['bands'] if h<=hi),STEEL)
            for j in range(1,len(a)):
                paint=c
                # Leave precise apertures for the two front windscreens and centre pane.
                if 3<=j<=8 and ylow<h<2.814:continue
                if j==1 and cy<h<cY:continue
                if j==17:
                    paint=flank_color if .91<h<=3.09 else STEEL if h>3.09 else GRAPHITE
                elif h>1.18 and h<=3.322:
                    if q and j>=15:
                        paint=RED
                    elif not q and j>=13:
                        paint=PLAIN
                if h>3.54: paint=STEEL
                n=(s*(.1 if j<9 else .98),1 if h>3.19 else -.7 if h<.91 else 0,
                   .04 if j==17 else 1)
                plate=[a[j-1],a[j],b[j],b[j-1]]
                if j==17:
                    _sideface(m,s,root,plate,paint,q)
                else:
                    m.face(plate,paint,normal=n)
                    if 1.35<h<3.147 and 9<=j<=16:
                        m.face([(x-s*.043,v,z-.034) for x,v,z in plate],
                               '374653' if h>1.7 else '737d85','interior',(-s,0,-1))
        m.face(ring(0,s)+[(0,rows[0][0],root+.96)],GRAPHITE,normal=(0,-1,0))
        # Short skirt return around the forward axle recess.
        for i in range(1,len(rows)-1):
            if rows[i][0]>.91: break
            a=ring(i-1,s)[-1]
            b=ring(i,s)[-1]
            m.face([a,b,(s*1.23,b[1],b[2]),(s*1.23,a[1],a[2])],GRAPHITE,normal=(0,-1,-1))
            m.face([(s*1.23,a[1],a[2]),(s*1.23,b[1],b[2]),
                    (s*1.233,b[1],end-1.93),(s*1.233,a[1],end-1.93)],BLACK,normal=(-s,0,0))
    def patch(points,c,k,g='body'):
        m.face([pt(x,y,k) for x,y in points],c,g,(0,0,1))
    def strip(path,c,k,width=.019,g='body'):
        for (x,y),(X,Y) in zip(path,path[1:]):
            dx,dy=X-x,Y-y
            t=width*.5/sqrt(dx*dx+dy*dy)
            patch([(x-t*dy,y+t*dx),(x+t*dy,y-t*dx),
                   (X+t*dy,Y-t*dx),(X-t*dy,Y+t*dx)],c,k,g)
    def display(x,y,w,h,txt,color,bg,font='bold',k=.055):
        m.label([pt(x+w*u,y+h*v,k) for u,v in [(-.5,.5),(-.5,-.5),(.5,-.5),(.5,.5)]],
                txt,color,bg,'light',font)
    # Windshield frame, rubber join and a separate amber running number.
    for s in (-1,1):
        def p(x,y): return s*x,y
        _pane(m,lambda x,y,d:pt(s*x,y,d),(.348,ylow,outer,2.814),(0,0,1),
              .093 if q else .075,.106 if q else .016)
        # Upper glass with dot matrix panel. A dark mullion surrounds the
        # folding emergency exit rather than covering up the main windscreens.
        patch([p(x,y) for x,y in corners(.365,2.802,1.153,3.15,.056)],RUBBER,.026)
        if s<0:
            display(-.759,3.021,.537 if q else .36,.144,spec['dest'],'fff9de',RUBBER,k=.054)
            display(-.759,2.888,.6 if q else .433,.078,'Tiu Keng Leng' if q else 'Central',
                    'fff6ca',RUBBER,'din',.052)
        else:
            display(.793,2.976,.438,.179,'012' if q else '031',
                    'fffad5' if q else 'efaf58',RUBBER,'din',.058)
        # Two blades on each wiper arm, pivot castings at the window base.
        w=[(.645,1.799),(.755,1.973),(.902,2.315)] if q else [(.67,1.842),(.752,1.917),(.839,2.335)]
        for d in [-.014,.014]:
            for a,b in zip(w,w[1:]):
                m.rod(pt(s*(a[0]+d),a[1],.047),pt(s*(b[0]+d),b[1],.047),.007,'181f25',n=6)
        m.rod(pt(s*w[0][0],w[0][1],.017),pt(s*w[0][0],w[0][1],.049),.041,'485761',n=8)
        path=[p(.705,2.096),p(1.099,2.534)] if q else [p(.636,2.1),p(1.042,2.57)]
        strip(path,RUBBER,.051,.026)
        m.rod(pt(*path[0],.054),pt(*path[1],.054),.007,'323d46',n=6)
        for x,y in ((.442,1.765),(.472,1.765)):
            m.disc(pt(s*x,y,.054),(0,0,1),.009,SHADOW,n=6)
        m.disc(pt(*p(*w[0]),.044),(0,0,1),.036,BLACK,n=8)
        m.disc(pt(*p(*w[0]),.049),(0,0,1),.019,SHADOW,n=8)
        m.disc(pt(*p(*w[-1]),.056),(0,0,1),.019,GRAPHITE,n=7)
        for y,k in [(1.285,.018),(1.233,.019)]:
            strip([p(.385,y),p(.834,y+.012),p(1.096,y+.079)],SHADOW,k,.012)
        if q:
            _qlight(m,s,pt,patch,strip)
        else:
            _mlight(m,s,pt,patch,strip)
    # Centre emergency door extends to the lower step with inset rubber seals.
    width=.328
    for y,Y in [(1.066,1.328),(1.328,1.682),(1.682,2.062),(2.062,2.46),
                (2.46,2.916),(2.916,3.145)]:
        for t,col,k in [(width+.016,RUBBER,.017),(width-.003,'262e38',.021),
                        (width-.027,BLACK,.026)]:
            for a,b in zip([y]+[h for h in (cy,cY) if y<h<Y],[h for h in (cy,cY) if y<h<Y]+[Y]):
                if cy<=(a+b)/2<=cY:
                    for s in (-1,1):patch([(s*.256,a),(s*t,a),(s*t,b),(s*.256,b)],col,k)
                else:patch([(-t,a),(t,a),(t,b),(-t,b)],col,k)
    _pane(m,lambda x,y,d:pt(x,y,.035+d),(-.256,cy,.256,cY),(0,0,1),.073 if q else .06)
    if not q:
        for t in (-1,1):
            for y in [1.358,2.135,2.905]:
                patch([(x*t,h) for x,h in corners(.299,y,.349,y+.087,.007)],GRAPHITE,.042)
    for h in [1.11,1.158]:
        strip([(-.273,h),(.273,h)],SHADOW,.038,.024)
    badge(m,pt(0,1.592,.069),.212 if q else .221,(0,0,1))
    coupler(m,end,q)
    _liner(m,root,end,q)
    for s in (-1,1):
        flank(m,s,root,end,q,spec['number'])


def _qlight(m,s,pt,patch,strip):
    # Curved blade housing and two-tier LED lights, the outer edge rises
    # into the return of the side moulding.
    p=lambda x,y:(s*x,y)
    for d,c,k in [(0,STEEL,.024),(.029,RUBBER,.036),(.052,'202730',.048)]:
        path=[(.44+d,1.50+d),(.655,1.396+d),(.892,1.419+d),
              (1.111-d,1.54+d), (1.178-d,1.805-d),(.98,1.735-d),(.604,1.661-d)]
        patch([p(x,y) for x,y in path],c,k)
    for i in range(7):
        x=.624+i*.072
        y=1.663+.085*(i/6)**2
        strip([p(x,y),p(x+.054,y+.007)],'f7f7da',.069,.028,'headlight')
    for x,y,rad,group,col in [(.758,1.542,.081,'headlight','fffbe4'),
                               (.944,1.587,.063,'taillight','ff3541')]:
        n=(s*.156,-.02,.98755)
        for r,k,c,g in [(rad+.018,.057,SHADOW,'body'),(rad,.065,RUBBER,'body'),
                        (rad*.85,.074,'394755' if group=='headlight' else '681c25','body'),
                        (rad*.725,.077,col,group)]:
            m.disc(pt(s*x,y,k),n,r,c,g,n=18)
        m.rod(pt(s*x,y,.032),pt(s*x,y,.056),rad+.016,'313d4b',n=14)
        m.disc(pt(s*x,y,.08),n,rad*.38,'ffeccb' if group=='headlight' else 'ed233e',group,n=12)
    path=[(.407,1.298),(.621,1.265),(.943,1.315),(1.12,1.376),(1.196,1.441)]
    strip([p(x,y) for x,y in path],RED,.043,.036)


def _mlight(m,s,pt,patch,strip):
    for d,c,k in [(0,'545b64',.011),(.022,RUBBER,.021),(.039,GRAPHITE,.027)]:
        patch([(s*x,y) for x,y in corners(.563+d,1.293+d,1.2-d,1.682-d,.091-d)],c,k)
    for x,group,col in [(.757,'headlight',LED),(1.009,'taillight','f63736')]:
        n=(.072*s,-.019,.997)
        for r,k,c,g in [(.122,.035,RUBBER,'body'),(.104,.041,SHADOW,'body'),
                        (.093,.045,'591d25' if 'tail' in group else '525b62','body'),
                        (.083,.05,col,group)]:
            m.disc(pt(s*x,1.487,k),n,r,c,g,n=18)
        m.rod(pt(s*x,1.487,.013),pt(s*x,1.487,.034),.12,'212731',n=16)
        for t in (-1,1):
            m.disc(pt(s*x,1.487+t*.135,.043),n,.011,'83939f',n=6)
    for i in range(6):
        x=.56+i*.104
        strip([(s*x,1.137),(s*(x+.077),1.141)],GRAPHITE,.009,.017)
    strip([(s*.409,1.75),(s*1.2,1.75)],'374451',.015,.018)


def flank(m,s,root,end,q,number):
    def poly(points,col,x=1.426):
        _sideface(m,s,root,[(s*x,y,root+z) for z,y in points],col,q)
    def panel(a,b,y,Y,paint,x=1.426):
        poly([(a,y),(b,y),(b,Y),(a,Y)],paint,x)
    def window(a,b,y,Y,x):
        _pane(m,lambda z,y,d:(s*(x+d),y,root+z),(a,y,b,Y),(s,0,0),.086)
    w=.693 if q else .655
    a=.182
    panel(a-.047,a+w+.045,1.013,3.038,RUBBER)
    panel(a-.026,a+w+.023,1.034,3.021,STEEL,1.43)
    panel(a-.007,a+w+.008,1.064,2.975,GRAPHITE if q else PLAIN,1.434)
    panel(a+.017,a+w-.017,1.105,1.742,STEEL,1.437)
    window(a+.044,a+w-.044,1.853,2.864,1.443)
    for z in [a-.051,a+w+.053]:
        m.rod((s*1.457,1.23,root+z),(s*1.457,2.084,root+z),.018,STEEL,n=6)
        for h in (1.241,2.071):
            m.box(s*1.417,h-.018,root+z-.018,s*1.466,h+.018,root+z+.018,GRAPHITE)
    panel(a+.063,a+.12,1.431,1.568,RUBBER,1.448)
    panel(a+.086,a+.098,1.443,1.562,BRIGHT,1.449)
    panel(a+.066,a+.197,1.495,1.527,BRIGHT,1.45)
    for y in (1.153,1.519,2.629,2.911):
        panel(a+w-.019,a+w+.019,y,y+.092,SHADOW,1.45)
    b=(1.796 if q else 1.416)
    z=a+w+.155
    if q:
        poly([(b-.067,2.953),(b+.142,2.811),(b+.271,1.703),
              (b+.147,1.666),(b-.082,2.829)],RED,1.424)
        panel(b-.287,b+.245,1.545,1.687,STEEL,1.426)
        panel(z-.1,b-.287,1.617,1.687,RED,1.432)
        poly([(b-.287,1.617),(b+.235,1.738),(b+.235,1.856),
              (b-.287,1.687)],RED,1.434)
        panel(z-.038,b-.012,1.807,2.926,BLACK,1.437)
        for j in range(4):
            panel(z+.064,b-.044,1.036+j*.032,1.051+j*.032,SHADOW,1.428)
    else:
        panel(z-.078,b+.114,1.706,2.906,PLAIN)
    window(z,b,1.925,2.858,1.445)
    m.label(side(s,root+(z+b)*.5,1.294,.355,.108,1.448),number,GRAPHITE,
            STEEL if q else PLAIN,font='din')
    if q: panel(a+.018,a+w-.018,1.617,1.687,RED,1.441)
    for k in range(4):
        panel(.301,.73,1.161+k*.041,1.182+k*.041,SHADOW,1.446)
    m.box(s*1.373,.88,root+a-.052,s*1.485,.941,root+a+w+.034,GRAPHITE)
    m.box(s*1.378,.709,root+a-.04,s*1.439,.74,root+a+w+.033,SHADOW)
    for t in (-1,1):
        m.box(s*1.411,.674,root+a+w*.5+t*.264,s*1.461,.934,root+a+w*.5+t*.264+.027,GRAPHITE)


def decorate(m,key,s,lo,hi,cab):
    """Rolled stainless-steel side stiffening and toe seam."""
    a,b=lo+.058,hi-.058
    if b-a<.45:return
    for k in range(3 if key=='hkm' else 1):
        y=1.094+k*.086
        for h,t,c in [(y,.012,SHADOW),(y+.012,.012,BRIGHT)]:
            m.face(side(s,(a+b)/2,h,b-a,t,1.428),c,normal=(s,0,0))
