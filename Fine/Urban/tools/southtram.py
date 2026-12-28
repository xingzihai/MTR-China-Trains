"""Four-module, stored-energy trams in the Pearl River Delta.

Lengths refer to the complete train. Articulation stations and door centres
are adapted to the MTR passenger space. The Guangzhou liveries evoke the
two original flower themes. The Shenzhen car depicts the earlier batch.
"""
from math import pi, cos, sin, sqrt
from bisect import bisect_right
from coaches import side

WHITE='f4f5f3'
GREY='dce1e3'
RED='d02230'
ROSE='e73a39'
WINE='ab1429'
GOLD='c0a16b'
HONEY='dbc397'
INK='121b23'
DARK='222e36'
IRON='76818b'
PANE='253e5162'
SILVER='b2c1c6'
MODELS={
    'gzh':dict(city='广州',line='海珠有轨电车1号线',model='CNDDB 红木棉',number='001',kind='tram',
        accent=RED,head=10.274,mid=8.0,nose=2.81,consist='HMMT',doors=1,headDoors=1,
        doorwidth=1.30,doorsList=[1,1,2,1],
        bands=[(1.026,RED),(1.615,WHITE),(2.897,DARK),(3.09,WHITE)],
        door='bands',seat='row',seatcolor='3479ae',pole='b9c7ca',
        start='万胜围',via=['琶洲塔','琶洲大桥南','会展中','南风','琶醍','猎德大桥南'],dest='广州塔',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-176-T.html',
            'https://www.china-emu.cn/UrbanRails/Line/440161/',
            'https://news.sina.com.cn/c/2014-10-16/063930996533.shtml',
            'https://news.sina.com.cn/o/2014-12-31/154231349316.shtml'],
        note='选用开通时的白底红木棉涂装。半子弹头车鼻、蓝色独立座椅，四模块超级电容储能车。'),
    'gzhp':dict(city='广州',line='黄埔有轨电车1号线',model='THP1 岭南红梅',number='108',kind='tram',
        accent='b51e31',head=10.25,mid=8.0,nose=2.71,consist='HMMT',doors=1,headDoors=1,
        doorwidth=1.30,doorsList=[1,2,1,1],
        bands=[(1.073,WINE),(1.19,RED),(1.604,GREY),(2.886,'202932'),(3.09,RED)],
        door='bands',door_trim=RED,seat='row',seatcolor='d63433',pole='efbe45',
        start='地铁香雪',via=['市民广场','地铁水西','地铁长平','岭头','岭头东','贤江公园'],dest='新丰路',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-175-T.html',
            'https://www.china-emu.cn/UrbanRails/Line/440171/',
            'https://www.hp.gov.cn/gzhpcg/attachment/7/7851/7851436/10370155.pdf#page=10',
            'https://huacheng.gz-cmc.com/pages/2020/09/27/b9cc9eb4beca4282a44cb4a7ed1d1e24.html'],
        note='正红色车头与浅灰色侧墙，车窗下绘有岭南梅花。采用超级电容与钛酸锂电池混合储能。'),
    'szlh':dict(city='深圳',line='龙华有轨电车1路',model='株机 微笑海豚',number='LH105',kind='tram',
        accent='ad854e',head=10.295,mid=8.0,nose=2.88,consist='HMMT',doors=1,headDoors=1,
        doorwidth=1.30,doorsList=[1,2,1,1],
        bands=[(.995,'86693f'),(1.244,GOLD),(1.585,WHITE),(2.904,'1c2831'),(3.09,HONEY)],
        door='bands',door_trim='dcc48e',seat='row',seatcolor='397196',pole='f0c542',
        start='清湖',via=['清龙','梅龙北','大和','世纪广场','观城','河东'],dest='新澜',
        sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-807-T.html',
            'https://www.china-emu.cn/UrbanRails/Line/440351/',
            'https://www.shifengnews.cn/content/2017/01/22/6400626.html',
            'https://www.bilibili.com/opus/376510804702631997'],
        note='以首批白金配色的龙华电车为原型，车头轮廓取自微笑的海豚。客门按游戏中的双侧站台对称布置。')
}

# Sections of each fairing, measured backwards from the furthest extremity.
# The Haizhu cab projects beneath the glazing; the Huangpu treatment is
# more upright. Longhua has a rounded upper forehead and projecting jaw.
SECTIONS={
 'gzh':[(.52,.365),(.67,.236),(.784,.191),(.91,.155),(1.09,.133),(1.208,.128),
    (1.35,.153),(1.48,.188),(1.63,.24),(1.8,.313),(2.0,.409),(2.29,.567),
    (2.6,.743),(2.84,.883),(3.09,1.038),(3.175,1.10),(3.322,1.23),
    (3.454,1.372),(3.54,1.516),(3.582,1.63),(3.608,1.78),(3.616,1.916)],
 'gzhp':[(.52,.371),(.66,.249),(.77,.205),(.91,.165),(1.045,.138),(1.23,.124),
    (1.39,.152),(1.62,.218),(1.8,.278),(2.,.353),(2.24,.459),(2.61,.624),
    (2.83,.725),(3.09,.857),(3.175,.904),(3.322,1.007),(3.454,1.12),
    (3.54,1.236),(3.582,1.336),(3.608,1.46),(3.616,1.616)],
 'szlh':[(.52,.37),(.63,.247),(.76,.166),(.91,.134),(1.02,.121),(1.156,.117),
    (1.25,.136),(1.41,.185),(1.57,.246),(1.74,.332),(2.,.484),(2.36,.688),
    (2.66,.856),(2.881,.984),(3.09,1.112),(3.175,1.172),(3.322,1.29),
    (3.454,1.433),(3.54,1.57),(3.582,1.68),(3.608,1.81),(3.616,1.96)]}
ROOF={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0.}
TURN=[(0,0),(.22,.011),(.436,.046),(.602,.097),(.729,.162),(.821,.237),
      (.887,.322),(.939,.422),(.973,.534),(.991,.68),(.998,.847),(1.,1.)]

def desk(key):
    """Centred driving position, measured from the saloon end of the nose."""
    return dict(gzh=1.32,gzhp=1.31,szlh=1.30)[key],0.


def _pchip(points):
    """Shape-preserving Hermite interpolation; horizontal tangents at extrema."""
    d=[(v-u)/(b-a) for (a,u),(b,v) in zip(points,points[1:])]
    slope=[d[0]]+[0 if u*v<=0 else 2*u*v/(u+v) for u,v in zip(d,d[1:])]+[d[-1]]
    def sample(x):
        if x<=points[0][0]:return points[0][1]
        if x>=points[-1][0]:return points[-1][1]
        j=bisect_right(points,(x,1e9))-1
        a,u=points[j]
        b,v=points[j+1]
        t=(x-a)/(b-a)
        return u+(v-u)*(3-2*t)*t*t+(b-a)*t*(1-t)*((1-t)*slope[j]-t*slope[j+1])
    return sample


def _glaze(m,points,normal,outer=PANE):
    # Real clearance, with the two faces of the laminated glass separated.
    m.face(points,outer,'glass',normal)
    points=[tuple(a-b*.006 for a,b in zip(p,normal)) for p in points]
    m.face(points,'83aabd22','glass',tuple(-v for v in normal))


def _hull(m,key,b,tip):
    hp=key=='gzhp'
    sz=key=='szlh'
    k=.895 if sz else .685 if hp else .79
    # The moulded black mask, frit, glass and return to the A-pillar are in
    # one continuous grid. No white shell or dummy reflections behind glass.
    if hp:
        low,high,half,splay=1.551,2.887,.922,.122
        outline=[(1.23,.462),(1.263,.674),(1.38,.902),(1.652,1.116),(2.61,1.219),
                 (3.09,1.214),(3.322,1.169),(3.454,1.042)]
    elif sz:
        low,high,half,splay=1.57,2.86,.899,.094
        outline=[(1.123,.215),(1.156,.504),(1.25,.792),(1.41,.999),(1.74,1.133),
                (2.36,1.209),(3.09,1.192),(3.322,1.153),(3.454,.975)]
    else:
        low,high,half,splay=1.55,2.88,.853,.112
        outline=[(1.058,.316),(1.112,.644),(1.196,.842),(1.32,.955),(1.63,1.054),
                 (2.6,1.158),(3.09,1.185),(3.322,1.139),(3.454,.946)]
    fair=_pchip(SECTIONS[key])
    turn=_pchip(TURN)
    mask=_pchip(outline)
    heights={y for y,_ in SECTIONS[key]+outline}
    # Retain the exact transverse profile shared with the carriage roof.
    # Interleave sections in the strongly curved regions of the front apron.
    heights.update((.58,.62,.75,.852,.98,1.315,1.43,1.72,1.736,1.77,2.55,2.69,2.741,2.766,2.791))
    for y,Y in zip(SECTIONS[key],SECTIONS[key][1:]):
        if y[0]<1.48 and Y[0]-y[0]>.123:heights.add((y[0]+Y[0])*.5)
    heights.update((low-.042,low,low+.016,low+.047,low+.105,low+.19,high-.117,
                    high-.044,high-.013,high,high+.045))
    ys=sorted(set(round(y,6) for y in heights))
    rows=[]
    for y in ys:
        width=ROOF.get(y,1.42-max(0,.91-y)**2*.67)
        black=mask(y)
        if y>3.454:black=width*mask(3.454)/ROOF[3.454]
        r=half+splay*(y-low)
        # Swept elliptical corners with a larger lower radius.
        if y<low+.19:
            r-=.218*(1-sqrt(max(0,1-((low+.19-y)/.19)**2)))
        if y>high-.117:
            r-=.113*(1-sqrt(max(0,1-((y-high+.117)/.117)**2)))
        r=min(r,.9*black,black-.055)
        if y<low-.042 or y>high+.045:r=.71*black
        r=max(0,r)
        if width==0:
            rows.append([(0,y,tip-fair(y))]*21+[(0,y,b)])
            continue
        xs=[r*t for t in (0,.208,.411,.61,.79,.924,1)]
        xs += [r+min(.019,(black-r)*.37),r+min(.044,(black-r)*.74),black]
        xs += [black+(width-black)*t for t in (.154,.294,.429,.556,.669,.765,.848,.912,.963,.991,1)]
        row=[(x,y,tip-fair(y)-turn(x/width)*k) for x in xs]
        row.append((width,y,b))
        rows.append(row)
    for s in (-1,1):
        for a,c in zip(rows,rows[1:]):
            y=.5*(a[0][1]+c[0][1])
            base=RED if hp else WHITE
            if y<.62:base=DARK
            elif y<.75:base=WINE if hp else GOLD if sz else RED
            elif sz and (y<1.02 or y>=3.09):base=HONEY
            elif hp and y<.91:base='bf1025'
            for j in range(len(a)-1):
                panel=[(s*x,v,z) for x,v,z in (a[j],a[j+1],c[j+1],c[j])]
                if j<6 and low<y<high:
                    _glaze(m,panel,(0,0,1),'233a4a84' if y>2.766 else PANE)
                    continue
                if j==len(a)-2 and 1.72<y<2.791:
                    _sideglass(m,s,key,b,a[-2],c[-2])
                    continue
                color=base
                if j<9 and outline[0][0]<y<3.454:
                    color=INK
                    if j<8 and low-.042<y<high+.045:
                        color='080f15' if j!=6 else '334451'
                if j==20 and 1.63<y<2.84:color=INK
                m.face(panel,color,'body',(s,0,1))
                if 1.475<=a[0][1] and y<3.18:
                    # Satin inner pillar trim. It follows the compound glass
                    # curvature so both the driver's and street views read cleanly.
                    coat='1b2730' if j<9 else '303e48'
                    m.face([(x*.995,v,max(b,z-.012)) for x,v,z in panel],coat,'interior',(-s,0,-1))
        # Solid lower panelling behind the control desk. Match the sill at
        # the top and reduce subdivisions in the unlit footwell below.
        footwell=[r for r in rows if r[0][1]>=.98][:1]
        footwell += [r for r in rows if r[0][1]>=1.23][:1]
        footwell += [r for r in rows if r[0][1]>=1.475][:1]
        for a,c in zip(footwell,footwell[1:]):
            for j in range(len(a)-1):
                panel=[(s*x*.995,v,max(b,z-.012)) for x,v,z in (a[j],a[j+1],c[j+1],c[j])]
                m.face(panel,'27333e','interior',(-s,0,-1))
        m.face([(s*x,y,z) for x,y,z in rows[0]]+[(0,.52,b)],DARK,normal=(0,-1,0))
    # Project the additional seams and lamp surrounds onto the very same
    # tessellated fairing. Interpolate on the two triangles of each quad.
    def at(x,y,l=.008):
        j=max(0,min(len(rows)-2,bisect_right(ys,y)-1))
        a,c=rows[j:j+2]
        t=(y-a[0][1])/(c[0][1]-a[0][1])
        def lerp(left,right):
            return tuple((1-t)*left[i]+t*right[i] for i in (0,2))
        X=abs(x)
        for i in range(len(a)-2):
            upper=lerp(a[i+1],c[i+1])
            if X<=upper[0]+.00001:break
        cut=lerp(a[i],c[i+1])
        (x1,z1),(x2,z2)=(lerp(a[i],c[i]),cut) if X<cut[0] and t>0 else (cut,upper)
        return x,y,z1+(X-x1)*(z2-z1)/max(x2-x1,1e-7)+l
    return at


def _sideglass(m,s,key,b,l,r):
    """Sloped front quarter-light, narrow hinged vent at the rear."""
    def section(p):
        x,y,z=p
        dy=max(0,1.77-y,y-2.741)
        inset=.05-sqrt(max(0,.05**2-dy**2))
        start=b+.146+inset
        stop=min(z-.06,b+1.512-.48*(y-1.72))-inset
        return [(s*x,y,k) for k in (b,start-.037,start,b+.462,b+.518,stop,stop+.038,z)]
    v,w=section(l),section(r)
    for i in range(7):
        q=[v[i],v[i+1],w[i+1],w[i]]
        if i in (2,4):
            _glaze(m,q,(s,0,0),'314c5b72')
        else:
            m.face(q,'101820' if i<6 else RED if key=='gzhp' else WHITE,normal=(s,0,0))
            m.face([(s*1.42*.995,y,max(b,z-.012)) for _,y,z in q],'384550','interior',(-s,0,0))


def _front_trim(m,key,at):
    hp=key=='gzhp'
    sz=key=='szlh'
    def patch(outline,c,d,g='body'):
        m.face([at(x,y,d) for x,y in outline],c,g,(0,0,1))
    # Recessed, curved destination display. Bend the lettering with the
    # carrier rather than hiding its centre behind the bowed forehead.
    def label(y,w,h,t,fg,bg,g='body',font='bold'):
        tex=m.atlas.lettering(t,fg,bg,font)
        for j in range(8):
            x=w*(j/8-.5)
            X=x+w/8
            a=tex[0][0]+(tex[2][0]-tex[0][0])*j/8
            A=tex[0][0]+(tex[2][0]-tex[0][0])*(j+1)/8
            u,v=tex[0][1],tex[1][1]
            points=[at(p,r,.041) for p,r in ((x,y+h/2),(x,y-h/2),(X,y-h/2),(X,y+h/2))]
            m.face(points,None,g,(0,0,1),[(a,u),(a,v),(A,v),(A,u)])
    for yy,w,hh,c,d in [(3.08,1.381,.269,'343c43',.014),(3.08,1.346,.236,'080e14',.023)]:
        for j in range(8):
            x=w*(j/8-.5)
            X=x+w/8
            patch([(x,yy+hh/2),(X,yy+hh/2),(X,yy-hh/2),(x,yy-hh/2)],c,d)
    label(3.081,1.142,.159,('开往 ' if sz else '开往  ')+MODELS[key]['dest'],
          'ff4f3a' if sz else 'feae3e','0a131a','light')
    label(1.378 if hp else 1.321,.412 if sz else .264,.113,MODELS[key]['number'],'e6edf2',INK,font='din')
    # Pantograph wiper with isolated drive pivots, parallel links, rigid
    # carrier and soft blade. The lower link follows the bulge of the nose.
    for n in range(2):
        x=-.061+n*.069
        j=.636+n*.029
        m.rod(at(x,1.485,.005),at(x,1.485,.069),.031,IRON,n=8)
        m.rod(at(x,1.485,.069),at(x,1.485,.081),.022,'0e1c24',n=8)
        m.rod(at(x,1.485,.071),at(j,2.124,.078),.014,'0b1118',n=6)
    m.rod(at(.624,2.122,.079),at(.702,2.122,.081),.032,'0f1721',n=8)
    for yy,Y in zip((1.665,1.931,2.25,2.55),(1.931,2.25,2.55,2.691)):
        m.rod(at(.663,yy,.039),at(.663,Y,.039),.012,'0c1720',n=5)
        m.rod(at(.663,yy,.065),at(.663,Y,.065),.015,'232c34',n=6)
    for h in (1.85,2.13,2.502):
        m.rod(at(.663,h,.05),at(.663,h,.07),.016,IRON,n=6)
    for s in (-1,1):
        for i in range(17):
            a=i/17.;b=(i+1)/17.
            # Gold smile around the lower edge of the window on Longhua.
            def point(t,d):
                return s*t*.92,(1.047 if sz else .975 if not hp else 1.081)+t*t*(.27 if sz else .21)+d*(1-.7*t)
            patch([point(a,0),point(a,.045),point(b,.045),point(b,0)],GOLD if sz else WHITE if hp else RED,.018)
        if sz:
            m.disc(at(s*.858,3.116,.055),(s*.27,.43,1),.073,IRON)
            m.disc(at(s*.858,3.116,.067),(s*.27,.43,1),.056,'fffad5','headlight')
        # Contrasting lamp shields with machined rings and separate LED markers.
        lamps=([(1.133,1.302,.083),(1.191,1.488,.067)] if not hp and not sz else
               [(.948,1.157,.075),(1.114,1.259,.069)] if sz else
               [(1.033,1.276,.077),(1.165,1.403,.064)])
        for trim,col in [(1.08,IRON),(1.,INK)]:
            def axis(t,d):
                if sz:return s*(.758+.578*t),.978+.469*t+d
                if hp:return s*(.842+.465*t),1.064+.491*t+d
                return s*(.985+.312*t),.977+.807*t+d
            stops=[(0,.014),(.17,.098),(.36,.137),(.61,.143),(.825,.101),(1,.008)]
            profile=_pchip(stops)
            for j in range(10):
                x,X=j/10,(j+1)/10
                w,v=profile(x),profile(X)
                patch([axis(x,w*trim),axis(X,v*trim),axis(X,-v*trim),axis(x,-w*trim)],col,.018 if trim>1 else .023)
        for i,(x,y,r) in enumerate(lamps):
            def ring(f,d):
                return [at(s*(x+r*f*cos(t*pi/10)),y+r*f*sin(t*pi/10),d) for t in range(20)]
            for f,F,d,D,mat in [(1.127,1.023,.031,.051,'889aa4'),(1.023,.955,.051,.055,'d9e3e4'),
                                  (.955,.79,.055,.048,'212a34'),(.79,.624,.048,.066,'a9bfc8')]:
                rim=ring(f,d)
                inset=ring(F,D)
                for a in range(20):
                    m.face([rim[a-1],rim[a],inset[a],inset[a-1]],mat,normal=(s*.30,.06,1))
            m.face(ring(.624,.066),'758893',normal=(s*.30,.06,1))
            m.face(ring(.607,.071),'ffe595' if sz and i==0 else 'fffee7','headlight',(s*.30,.06,1))
        x,y,_=lamps[0]
        for j in range(5):
            t=j*.029
            patch([(s*(x-.07+r),y-.107+r*.6+d) for r,d in [(t,0),(t+.023,0),(t+.023,.018),(t,.018)]],'ff293d',.054,'taillight')
        # Flush joint on the removable lower fairing around the rescue hitch.
        for j,(x,y,X,Y) in enumerate([(.0,.606,.435,.606),(.435,.606,.524,.694),
                                   (.524,.694,.524,.794),(.524,.794,.482,.862),(.482,.862,0,.862)]):
            dd=.011 if j==2 else 0
            dh=0 if j==2 else .012
            patch([(s*x,y),(s*X,Y),(s*(X+dd),Y+dh),(s*(x+dd),y+dh)],'66747a' if not hp else WINE,.022)
        for n in range(3):
            y=.64+n*.034
            patch([(s*x,h) for x,h in ((.085,y),(.446,y),(.446,y+.02),(.085,y+.02))],DARK,.022)


def _sides(m,key,b):
    hp=key=='gzhp'
    sz=key=='szlh'
    for s in (-1,1):
        def sheet(poly,c,d=.006):
            m.face([(s*(1.42+d),y,b+t) for t,y in poly],c,normal=(s,0,0))
        def box(a,A,l,h,c,d=.006):
            sheet([(a,l),(a,h),(A,h),(A,l)],c,d)
        # Side window mouldings and narrow vent latch on the door pillar.
        box(.14,.471,2.442,2.479,INK,.004)
        box(.457,.523,1.762,2.752,'263541',.005)
        box(.476,.485,1.785,2.731,'5d6c73',.007)
        box(.04,.054,.953,3.058,IRON,.013)
        box(.194,.269,2.414,2.466,'62747e',.008)
        box(.158,.224,1.238,1.296,'515c62',.01)
        box(.158,.337,1.27,1.288,'aebfc5',.015)
        if sz:
            sheet([(0,.995),(0,1.244),(1.755,1.464),(1.501,1.263)],GOLD)
        elif not hp:
            sheet([(0,.791),(0,1.026),(1.762,1.527),(1.647,1.284)],RED)
        else:
            sheet([(0,1.19),(0,1.603),(.862,1.601),(1.661,1.375)],GREY)
        m.label(side(s,b+.442,1.43 if sz else 1.395,.509,.121,1.436),MODELS[key]['number'],
                INK,WHITE if not hp else GREY,font='din')
        # Streamlined camera pod, folding bracket and convex lens inset.
        m.rod((s*1.402,2.923,b+.894),(s*1.532,2.826,b+.882),.031,INK)
        m.rod((s*1.512,2.845,b+.884),(s*1.512,2.779,b+.884),.051,IRON,n=8)
        for i,(a,A,r,R) in enumerate([(.75,.78,.042,.059),(.78,.943,.059,.055),(.943,.986,.055,.042),(.986,1.01,.042,.009)]):
            def edge(j,z,radius):
                return (s*(1.534+radius*cos(j*pi/7)),2.789+radius*sin(j*pi/7),b+z)
            for j in range(14):
                m.face([edge(j,a,r),edge(j,A,R),edge(j+1,A,R),edge(j+1,a,r)],DARK if i else IRON,normal=(s*cos((j+.5)*pi/7),sin((j+.5)*pi/7),0))
        for y,r,c in [(.747,.045,INK),(.744,.028,'425a69'),(.739,.013,'7e929c')]:
            m.disc((s*1.534,2.789,b+y),(0,0,-1),r,c,n=14)
        box(1.421,1.602,1.164,1.233,IRON,.009)
        box(1.442,1.595,1.169,1.227,'faba34',.016)

def decorate(m,key,s,lo,hi,cab):
    length=hi-lo
    if length<.4:return
    center=(hi+lo)*.5
    if key=='szlh':
        for i in range(19):
            def pt(j,dy):
                t=j/19
                return s*1.427,1.243+.179*sin(t*pi)**2+dy,lo+length*t
            m.face([pt(i,0),pt(i+1,0),pt(i+1,.033),pt(i,.033)],GOLD,normal=(s,0,0))
            m.face([pt(i,-.053),pt(i+1,-.053),pt(i+1,-.028),pt(i,-.028)],HONEY,normal=(s,0,0))
        if length>1.69:
            m.label(side(s,center,1.108,1.218,.141,1.432),'龙华现代有轨电车','fffcee',GOLD)
        return
    hp=key=='gzhp'
    # Kapok has long folded petals, plum has five near-circular petals.
    def bloom(z,y,r,tilt,color):
        for j in range(5):
            a=tilt+j*2*pi/5
            def mark(dx,dy,d=.427):
                return s*(1+d),y+r*(sin(a)*dx+cos(a)*dy),z+r*(cos(a)*dx-sin(a)*dy)
            shape=[(.55+.44*cos(t*pi/5),.372*sin(t*pi/5)) for t in range(10)] if hp else [
                (.075,0),(.423,-.248),(.79,-.286),(1,-.123),(.94,.118),(.692,.275),(.399,.247)]
            m.face([mark(x,h) for x,h in shape],color,normal=(s,0,0))
            m.face([mark(.119,0,.429),mark(.838,.046,.429),mark(.528,.13,.429)],'f89189',normal=(s,0,0))
        m.disc((s*1.431,y,z),(s,0,0),r*.185,'ffcc4e',n=10)
    y=1.402 if hp else 1.325
    radius=min(.194 if hp else .271,.43*length)
    bloom(lo+.22*length if length>1.29 else center,y,radius,.72,RED if hp else ROSE)
    if length>1.29:
        bloom(hi-.21*length,y-.048,radius*.684,-.26,'e66161')
        if length>2.1:bloom(hi-.085*length,y+.085,radius*.483,1.36,WINE)
    if length>2.76:
        m.label(side(s,center,1.381 if hp else 1.254,.944,.15,1.434),'广州有轨电车',DARK,GREY if hp else WHITE)

def front(m,key,b,tip):
    at=_hull(m,key,b,tip)
    _front_trim(m,key,at)
    _sides(m,key,b)
