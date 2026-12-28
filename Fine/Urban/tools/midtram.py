"""Supercapacitor streetcars of Wuhan and the Qingdao Sifang SFY03.
Each fascia is a loft from the lower bumper to the car roof. Distances
are in blocks, with a raised threshold for level boarding on MTR platforms.
"""
from math import pi, sin, cos
from bisect import bisect_right
from coaches import side

SNOW='f0f2ef'
ICE='dae2e5'
BLACK='121a24'
CHAR='202a35'
OCEAN='2c9cde'
TANGERINE='ed681d'
AMBER='f78a1e'
GLAZE='283f53'
DARK='0f151e'
ALLOY='a3afb9'
MODELS = {
    'wht':dict(city='武汉',line='光谷L3线',mapCode='L3',kind='tram',model='光谷量子号',number='L3-003',
        accent=OCEAN,nose=2.76,head=8.4,mid=6.4,lengths=[8.4,6.4,5.2,6.4,8.4],
        consist='HMMMT',doors=2,headDoors=1,doorsList=[1,2,0,2,1],doorwidth=1.29,
        bands=[(1.05,'8a9ca5'),(1.56,ICE),(1.59,'83cfdf'),(1.626,OCEAN),
               (2.896,CHAR),(3.09,ICE)],door=CHAR,door_trim='70c8ec',
        seat='row',seatcolor='428dbc',pole='e6bd40',
        start='华中大',via=['光谷步行街省中医院','雄楚大街','万科城市花园','华夏学院','华中科技园'],
        dest='城铁汤逊湖',sources=['https://jtj.wuhan.gov.cn/jtzx/zwdt/202311/t20231128_2309248.shtml',
             'https://jtj.wuhan.gov.cn/jtzx/zwdt/202311/t20231124_2306982.shtml',
             'https://news.sina.com.cn/o/2018-04-01/doc-ifysutmm3329286.shtml'],
        note='光谷量子号的 L3 交路采用天蓝色车头。五个模块每侧共六组客门，中央短模块为无门段。'),
    'whc':dict(city='武汉',line='车都T1线',mapCode='T1',kind='tram',model='车都工匠号',number='T1-001',
        accent=TANGERINE,nose=2.49,head=10.05,mid=8.43,consist='HMMT',doors=1,headDoors=1,doorwidth=1.34,
        bands=[(1.005,'9da6ab'),(1.564,SNOW),(2.891,BLACK),(2.934,AMBER),(3.09,TANGERINE)],
        door=BLACK,seatcolor='608dbc',pole='ecac49',
        start='车轮广场',via=['水府街','车城大道','枫树三路','武汉商学院','硃山','幸福桥'],dest='得胜港',
        sources=['https://hn.rednet.cn/c/2016/06/04/1035634.htm',
             'https://news.cnhubei.com/xw/wuhan/201707/t3869795.shtml',
             'https://china-emu.cn/UrbanRails/Line/420181/'],
        note='取材于株机首列“车都工匠号”，橙色肩带连接两端车头，黑色门窗配白色车身。四模块超级电容列车。'),
    'qd':dict(city='青岛',line='城阳有轨电车1号线',mapCode='1',model='SFY03',number='003',kind='tram',
        accent='e76f1b',nose=2.63,head=12.19,mid=10.81,consist='HPT',doors=2,headDoors=2,doorwidth=1.31,
        bands=[(1.02,'ce511e'),(1.55,AMBER),(1.595,'ffc641'),(2.896,CHAR),(3.09,AMBER)],
        door=CHAR,door_trim='ffb537',seat='row',seatcolor='4896a8',pole='f5bc38',
        start='城阳批发市场',via=['正阳路','农业大学','长城路','春城路','天安数码城','水库公园'],dest='前旺疃',
        sources=['https://china-emu.cn/Trains/UrbanRails/Model/M-187-T.html',
             'https://china-emu.cn/UrbanRails/Line/370299/',
             'https://news.qingdaonews.com/qingdao/2016-05/09/content_11593405.htm',
             'https://www.dailyqd.com/2014-12/28/content_190869.htm'],
        note='中车四方三模块铰接电车，橙色车身配深色窗带。采用接触网供电，方向牌选取开通时的前旺疃方向。')
}

# Vertical stations: (height, setback from the coupling plane). Curvature
# and shoulder fall-off have separate lateral splines for each design.
SECTIONS={
 'wht':[(.52,.30),(.61,.20),(.82,.13),(1.04,.114),(1.32,.153),(1.51,.207),
        (1.70,.261),(2.03,.395),(2.39,.571),(2.71,.758),(2.91,.901),(3.09,1.047),
        (3.175,1.132),(3.322,1.287),(3.454,1.45),(3.54,1.58),(3.582,1.69),(3.608,1.81),(3.616,1.98)],
 'whc':[(.52,.22),(.57,.157),(.84,.119),(1.05,.134),(1.27,.17),(1.48,.223),
        (1.68,.29),(2.05,.449),(2.55,.685),(2.89,.848),(3.09,.957),
        (3.175,1.014),(3.322,1.177),(3.454,1.341),(3.54,1.476),(3.582,1.564),(3.608,1.70),(3.616,1.89)],
 'qd':[(.52,.266),(.60,.174),(.76,.136),(.92,.15),(1.03,.218),(1.21,.202),
        (1.53,.216),(1.79,.268),(2.21,.39),(2.55,.508),(2.89,.645),(3.09,.743),
        (3.175,.799),(3.322,.907),(3.454,1.03),(3.54,1.14),(3.582,1.21),(3.608,1.325),(3.616,1.49)]
}
BOW={
 'wht':[0,.005,.022,.057,.112,.191,.297,.433,.637,.882,1.12],
 'whc':[0,.003,.014,.036,.071,.115,.174,.26,.393,.587,.837],
 'qd':[0,.006,.024,.052,.097,.148,.202,.271,.353,.503,.749]}
LATERAL=(0,.18,.36,.525,.66,.77,.855,.92,.971,.996,1.)
ROOF={3.175:1.417,3.322:1.38,3.454:1.281,3.54:1.116,3.582:.87,3.608:.51,3.616:0}
PAINT={'whc':SNOW,'wht':OCEAN,'qd':AMBER}
def mix(x,y,f):return x+(y-x)*f

def desk(key):
    return {'wht':1.26,'whc':1.145,'qd':1.235}[key],0.

def _smooth(values,flat=False):
    # Monotone cubic Hermite midpoints keep the nose within its control cage.
    # The bow at the centre plane meets its reflection with zero slope.
    delta=[b-a for a,b in zip(values,values[1:])]
    slope=[0 if flat else delta[0]]
    for a,b in zip(delta,delta[1:]):
        slope.append(2*a*b/(a+b) if a*b>0 else 0)
    slope.append(delta[-1])
    result=[values[0]]
    for i,(a,b) in enumerate(zip(values,values[1:])):
        result.extend([.5*(a+b)+.125*(slope[i]-slope[i+1]),b])
    return result

def _loft(m,key,base,end):
    stock=SECTIONS[key]
    # Above the cant rail keep the car body's existing roof breakpoints.
    n=next(i for i,p in enumerate(stock) if p[0]==3.09)
    levels=list(zip(*[_smooth(v) for v in zip(*stock[:n+1])]))+stock[n+1:]
    shape=_smooth(BOW[key],True)
    lateral=_smooth(LATERAL)
    rows=[]
    cheeks=[]
    for y,d in levels:
        w=ROOF.get(y,1.406)
        roundness=(w/1.42)**.75
        row=[(t*w,y,end-d-k*roundness) for t,k in zip(lateral,shape)]
        row.append((w,y,base))
        rows.append(row)
    for s in [-1,1]:
        for l,r in zip(rows,rows[1:]):
            for j in range(len(l)-1):
                y=l[0][1]
                tint=PAINT[key]
                if y<stock[1][0]:tint='445360'
                if key=='whc' and y>=3.09:tint=TANGERINE
                if key=='qd' and stock[1][0]<=y<stock[2][0]:tint='596470'
                if key=='whc' and j>=12 and y>=2.89:tint=TANGERINE
                if y>=3.322 and j<10 and key!='whc':tint=CHAR
                points=[(x*s,h,z) for x,h,z in [l[j],l[j+1],r[j+1],r[j]]]
                if j==len(l)-2 and y<3.09:
                    cheeks.append((s,points,tint))
                else:
                    m.face(points,tint,normal=(s,.45,1))
        bottom=rows[0]
        m.face([(s*x,y,z) for x,y,z in bottom]+[(0,.52,base)],CHAR,normal=(0,-1,0))
    # Map a point on the original shell onto the precise mesh triangle.
    def sample(y):
        i=max(0,min(len(rows)-2,bisect_right(levels,(y,999))-1))
        f=(y-levels[i][0])/(levels[i+1][0]-levels[i][0])
        return rows[i],rows[i+1],f
    def at(x,y,off):
        lower,upper,f=sample(y)
        def section(v,w):
            return mix(v[0],w[0],f),mix(v[2],w[2],f)
        ax=abs(x)
        j=next(j for j in range(len(lateral)-1) if ax<=section(lower[j+1],upper[j+1])[0]+.00001)
        middle=section(lower[j],upper[j+1])
        left=section(lower[j],upper[j])
        right=section(lower[j+1],upper[j+1])
        (a,z),(b,Z)=(left,middle) if f and ax<=middle[0] else (middle,right)
        return (x,y,mix(z,Z,(ax-a)/(b-a))+off)
    def sidez(y,t):
        l,r,f=sample(y)
        return mix(base,mix(l[-2][2],r[-2][2],f),t)
    return at,sidez,cheeks,levels

PANES={
    'whc':(1.516,.89,1.,3.081),
    'wht':(1.603,.817,1.001,3.06),
    'qd':(1.32,.838,1.059,3.038)
}

def _pane(key,off=0):
    sill,w0,w1,header=PANES[key]
    top=header-.162
    return [(sill-off,w0-.147+off),(sill+.012-off,w0-.096+off),
            (sill+.04-off,w0-.054+off),(sill+.084-off,w0-.019+off),
            (sill+.138-off,w0+off),(top-.086+off,w1+off),
            (top-.053+off,w1-.006+off),(top-.025+off,w1-.024+off),
            (top-.006+off,w1-.051+off),(top+off,w1-.087+off)]

def _outline(key):
    rows=_pane(key)
    return [(w,y) for y,w in rows]+[(-w,y) for y,w in rows[::-1]]

def _masker(m,at,levels):
    def patch(points,color,z,g='body'):
        m.face([at(x,y,z) for x,y in points],color,g,(0,0,1))
    def mask(rows,col,z):
        # Tessellate a projected mask to preserve the compound curvature.
        samples=[rows[0]]
        for (y,w),(Y,W) in zip(rows,rows[1:]):
            for y0,_ in levels:
                if y<y0<Y:samples.append((y0,mix(w,W,(y0-y)/(Y-y))))
            samples.append((Y,W))
        for s in (-1,1):
            for (y,w),(Y,W) in zip(samples,samples[1:]):
                steps=[0,.18,.36,.54,.69,.83,.93,1]
                for a,b in zip(steps,steps[1:]):
                    patch([(s*a*w,y),(s*b*w,y),(s*b*W,Y),(s*a*W,Y)],col,z)
    return patch,mask

def _frame(key,mask):
    if key=='whc':
        mask([(1.03,.444),(1.092,.747),(1.252,1.009),(1.50,1.166),(2.23,1.22),
              (2.98,1.259),(3.175,1.261),(3.322,1.202),(3.454,1.135)],TANGERINE,.011)
        mask([(1.127,.443),(1.201,.71),(1.318,.93),(1.53,1.043),(2.404,1.075),
              (3.109,1.132),(3.258,1.081),(3.367,.963)],BLACK,.022)
    elif key=='wht':
        mask([(1.308,.449),(1.334,.587),(1.396,.766),(1.619,.959),(1.989,1.064),
              (2.923,1.156),(3.176,1.146),(3.294,1.084),(3.355,.954)],BLACK,.016)
    else:
        mask([(.968,.815),(1.047,1.064),(1.229,1.18),(1.581,1.27),(2.883,1.27),
              (3.13,1.229),(3.323,1.126)],CHAR,.014)
        mask([(1.02,.817),(1.286,.884),(1.669,1.085),(2.977,1.168),(3.21,1.108),
              (3.312,1.048)],DARK,.025)
    mask(_pane(key),GLAZE,.047)

def _seals(m,key,at):
    # Use stepped loops for the stainless edge, rubber seal and transition to
    # the interior trim. The folds run continuously down the cab A-pillars.
    for s in (-1,1):
        def loop(off,d):
            rows=_pane(key,off)
            a,w=rows[0]
            b,W=rows[-1]
            y,r=rows[4]
            Y,R=rows[5]
            edge=[(a,w*j/6) for j in range(6)]+rows[:5]
            edge.extend((mix(y,Y,j/8),mix(r,R,j/8)) for j in range(1,8))
            edge.extend(rows[5:]+[(b,W*j/6) for j in range(5,-1,-1)])
            return [at(s*x,y,d) for y,x in edge]
        r=loop(.049,.031)
        for off,d,c,g,n in [(.027,.041,DARK,'body',1),(.018,.047,'52616b','body',1),
                            (0,.047,BLACK,'body',1),(0,-.026,'19232b','interior',0),
                            (.026,-.047,'344351','interior',-1),(.099,-.073,'526272','interior',-1),
                            (.119,-.018,CHAR,'interior',-1)]:
            t=loop(off,d)
            for i in range(1,len(r)):
                normal=(0,0,n) if n else (-r[i][0],2.24-r[i][1],0)
                m.face([r[i-1],r[i],t[i],t[i-1]],c,g,normal)
            r=t

def _lining(m,key,at):
    # Moulded trim behind the windscreen. The panel returns to the recessed
    # side lining, leaving the entire footwell open for the common cab.
    pane=_pane(key,.077)
    a,w=pane[0]
    b,W=pane[-1]
    y,r=pane[4]
    Y,R=pane[5]
    rows=[(1.,w)]+pane[:5]+[(mix(y,Y,t/5),mix(r,R,t/5)) for t in range(1,5)]
    rows+=pane[5:]+[(3.09,W)]
    for s in (-1,1):
        def panel(y,w):
            points=[at(s*mix(w,1.388,t),y,-.041) for t in [0,.45,.8,1.]]
            # Compress the inside of the turn towards the opening side window.
            return [(x-s*.047*t*t,y,z) for t,(x,y,z) in zip([0,.45,.8,1.],points)]+[
                (s*1.357,y,at(1.406,y,0)[2])]
        strips=[panel(y,r) for y,r in rows]
        for left,right in zip(strips,strips[1:]):
            for i in range(1,len(left)):
                m.face([left[i-1],left[i],right[i],right[i-1]],'394957','interior',(-s,0,-1))
        for y,Y,r in [(1.,a,w),(b,3.09,W)]:
            for j in range(6):
                m.face([at(s*r*t/6,h,-.041) for t,h in [(j,y),(j+1,y),(j+1,Y),(j,Y)]],
                       '293742','interior',(0,0,-1))

def _front(m,key,at,patch,mask):
    sill,w0,w1,header=PANES[key]
    top=header-.162
    def word(x,y,w,h,text,fg,bg,lift=.042,g='body',font='bold'):
        m.label([at(x+i*w/2,y+j*h/2,lift) for i,j in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                text,fg,bg,g,font)
    # The route number and destination share one dot matrix behind the windscreen.
    data=MODELS[key]
    route={'wht':'L3','whc':'T1','qd':'1'}[key]
    width_led={'wht':1.32,'whc':1.01,'qd':1.04}[key]
    word(0,header,width_led,.176,route+'  '+data['dest'],'ffb651','10171d',.076,'light')
    # Parallel arms, twin gearbox bosses, stainless end caps and a flexible
    # blade. Follow the windscreen rake at several heights along its spine.
    sign=-1 if key=='qd' else 1
    base=sill-.103
    for j in range(2):
        x=sign*(-.024+j*.074)
        elbow=at(sign*(.282+.052*j),sill+.174,.098)
        wrist=at(sign*(.645+.019*j),sill+.551,.094)
        m.rod(at(x,base,.019),at(x,base,.085),.032,CHAR)
        m.rod(at(x,base,.085),elbow,.013,BLACK)
        m.rod(elbow,wrist,.010,CHAR)
        m.disc(at(x,base,.09),(0,0,1),.016,ALLOY)
        m.disc(at(x,base,.093),(0,0,1),.009,DARK,n=6)
        m.disc((elbow[0],elbow[1],elbow[2]+.014),(0,0,1),.009,ALLOY)
    ys=[sill+.083,sill+.252,sill+.402,sill+.551,top-.423,top-.279,top-.144]
    def rail(y,d):return at(sign*(.634+.036*(y-sill)),y,d)
    for a,b in zip(ys,ys[1:]):
        m.rod(rail(a,.064),rail(b,.064),.012,DARK,n=5)
    for i,j,d,e in [(1,2,.068,.086),(2,3,.086,.099),(3,4,.099,.087),(4,5,.087,.068)]:
        m.rod(rail(ys[i],d),rail(ys[j],e),.008,'435361',n=5)
    m.rod(rail(ys[3],.065),rail(ys[3],.109),.024,BLACK)
    m.disc(rail(ys[3],.112),(0,0,1),.011,ALLOY)
    for s in (-1,1):
        def shape(points,col,z,g='body'):
            patch([(s*x,y) for x,y in points],col,z,g)
        # A separate optical assembly for each type.
        if key=='qd':
            # Clear vertical mask follows the outer rake of the windscreen.
            for edge,col,d in [(0,'687786',.031),(.022,BLACK,.04)]:
                for j in range(6):
                    def cheek(t,outer):
                        return (.835+.225*t+edge if not outer else 1.095+.112*t-edge,
                                1.061+.584*t+(.05 if outer else 0)+edge*(1-2*t))
                    a,b=j/6,(j+1)/6
                    shape([cheek(a,0),cheek(a,1),cheek(b,1),cheek(b,0)],col,d)
            lamps=[(.998,1.218,.093),(1.067,1.394,.083),(1.111,1.546,.059)]
        else:
            q=key=='whc'
            # Curved, tapered lamp eyebrows. Splitting the strip prevents
            # the concave lower edge from disappearing inside the shell.
            def line(t):
                if q:return (.728+.576*t,1.126+.352*t*t,.244*(1-t**4)+.05)
                return (.624+.665*t,1.07+.389*t*t,.205*(1-t**4)+.029)
            for n,(col,z) in enumerate([(ALLOY,.029),(BLACK,.044),('3c4954',.051)]):
                for j in range(10):
                    def lens(t,k):
                        x,y,h=line(.024*n+(1-.052*n)*t)
                        return x,y+(.021*n if not k else h-.018*n)
                    a,b=j/10,(j+1)/10
                    shape([lens(a,0),lens(a,1),lens(b,1),lens(b,0)],col,z)
                    if n==2 and 1<j<9:
                        x,y=lens(a,1); X,Y=lens(b,1)
                        shape([(x,y),(x,y-.018),(X,Y-.018),(X,Y)],'fdf8d2',.063,'headlight')
            lamps=[(.837,1.274,.093),(1.024,1.331,.074),(1.172,1.398,.045)] if q else [
                   (.738,1.179,.073),(.904,1.252,.064),(1.062,1.34,.046)]
        for j,(x,y,r) in enumerate(lamps):
            rear=j==2
            # Collars step into the fascia, with a concave reflector annulus
            # around each projector. A dark backing remains when lights swap.
            def ring(frac):
                return [(x+frac*r*cos(i*pi/9),y+frac*r*sin(i*pi/9)) for i in range(18)]
            for a,b,d,e,c in [(1,.907,.058,.069,'b5c5cc'),(.907,.753,.069,.064,BLACK),
                              (.753,.595,.064,.059,'8f9fae')]:
                outer=[at(s*u,v,d) for u,v in ring(a)]
                inner=[at(s*u,v,e) for u,v in ring(b)]
                for k in range(18):
                    m.face([outer[k-1],outer[k],inner[k],inner[k-1]],c,normal=(0,0,1))
            shape(ring(.595),'772234' if rear else '627684',.059)
            shape(ring(.553),'f32a42' if rear else 'fffae2',.065,'taillight' if rear else 'headlight')
    # Flush rescue-coupler access cover above a slotted ventilation air dam.
    cap=PAINT[key]
    if key=='qd':cap='596470'
    mask([(.648,.504),(.704,.666),(.855,.715),(.889,.645)],'455560',.011)
    mask([(.663,.494),(.713,.65),(.845,.698),(.878,.64)],cap,.02)
    for s in (-1,1):
        for y in (.731,.822):
            m.disc(at(s*.575,y,.029),(0,0,1),.017,'45525a')
            m.disc(at(s*.575,y,.031),(0,0,1),.010,ALLOY,n=6)
        for j in range(3):
            x=.785+.014*j
            y=.709+.052*j
            for k in range(4):
                def louvre(i,d):return s*(x+.066*i),y+.00825*i+d
                patch([louvre(k,0),louvre(k+1,0),louvre(k+1,.026),louvre(k,.026)],DARK,.018)
                patch([louvre(k,.019),louvre(k+1,.019),louvre(k+1,.026),louvre(k,.026)],'697988',.024)
    if key=='wht':
        word(0,1.117,.664,.119,'光谷交通',SNOW,OCEAN,.034)
        word(0,.978,.352,.073,data['number'],SNOW,OCEAN,.03,font='din')
    elif key=='whc':
        word(0,.964,.541,.118,'武汉公交',TANGERINE,SNOW,.029)
        word(0,1.242,.38,.072,data['number'],SNOW,BLACK,.033,font='din')
    else:
        word(0,1.106,.342,.105,data['number'],SNOW,DARK,.039,font='din')
        word(0,.79,.502,.114,'青岛公交',SNOW,cap,.029)

def _sideglass(m,key,base,sidez,cheeks):
    from aperture import planes,split
    # The taper and the cab side window have distinct rakes on the three
    # vehicles. Cut the car skin and the belt stripes in the longitudinal plane.
    w={'wht':(.605,.801),'whc':(.735,.51),'qd':(.9,.907)}[key]
    a,b=1.755,2.741
    low,high=sidez(a,w[0]-.049),sidez(b,w[1]-.051)
    back=base+.116
    pane=[(back+.042,a),(low-.071,a),(low-.023,a+.019),(low-.012,a+.041),
          (high+.012,b-.044),(high-.004,b-.017),(high-.046,b),
          (back+.042,b),(back+.012,b-.011),(back,b-.041),
          (back,a+.041),(back+.012,a+.011)]
    edges=planes(pane)
    for s in (-1,1):
        def block(path,color,x=1.414):
            outside,_=split(path,edges)
            for polygon in outside:
                m.face([(x*s,y,z) for z,y in polygon],color,normal=(s,0,0))
        for sign,points,tint in cheeks:
            if sign!=s:continue
            path=[(z,y) for _,y,z in points]
            block(path,tint,1.406)
            if points[2][1]>1:
                for part in split(path,edges)[0]:
                    m.face([(s*1.357,y,z) for z,y in part],'394957','interior',(-s,0,0))
        m.face([(s*x,y,base) for x,y in [(1.406,.52),(1.42,.52),(1.42,3.09),(1.406,3.09)]],
               CHAR,normal=(0,0,1))
        def strip(knots,col,x):
            for (y,l,r),(Y,L,R) in zip(knots,knots[1:]):
                block([(sidez(y,l),y),(sidez(y,r),y),(sidez(Y,R),Y),(sidez(Y,L),Y)],col,x)
        # The side rail climbs to the leading edge of the windshield.
        if key=='wht':
            strip([(.611,0,.626),(.91,0,.49),(1.31,0,.29),(1.57,0,.198),
                   (2.1,0,.3),(2.9,0,.51),(3.09,0,.59)],ICE,1.409)
            strip([(1.565,0,.34),(1.58,0,.61),(1.632,0,.72),(2.04,0,.83),
                   (2.51,0,.866),(2.89,0,.927)],CHAR,1.412)
        elif key=='whc':
            strip([(1.369,.92,1),(1.69,.81,1),(2.26,.693,1),(2.69,.53,1),
                   (2.89,.429,1),(2.93,0,1),(3.09,0,1)],TANGERINE,1.409)
            strip([(1.564,0,.473),(1.617,0,.76),(2.03,0,.786),
                   (2.55,0,.705),(2.891,0,.551)],BLACK,1.412)
        else:
            strip([(1.502,.72,1),(1.594,0,1),(2.36,0,1),(2.891,0,1)],CHAR,1.409)
        strip([(1.7,.04,w[0]-.056),(1.759,.036,w[0]),(2.741,.045,w[1]),(2.806,.071,w[1]-.051)],DARK,1.415)
        for x,c,sign in [(1.408,'233d5071',s),(1.391,'89b5c32e',-s)]:
            m.face([(s*x,y,z) for z,y in pane],c,'glass',(sign,0,0))
        # Recess and angled inner lining leading down to the opening pane.
        for i,(z,y) in enumerate(pane):
            Z,Y=pane[i-1]
            n=(0,2.25-.5*(y+Y),.5*(back+high-z-Z))
            m.face([(s*x,j,k) for x,j,k in [(1.415,y,z),(1.415,Y,Z),(1.357,Y,Z),(1.357,y,z)]],
                   '3b4751','interior',n)
        z=base+.253
        m.box(s*1.376,a,z,s*1.419,b,z+.027,CHAR)
        m.box(s*1.368,a,z-.008,s*1.379,b,z+.035,'5d6972','interior')
        for y in (.843,.884,.925):
            block([(base+.14,y),(base+.614,y),(base+.609,y+.019),(base+.14,y+.019)],'687984')
        # An oval camera housing under the outer roof shoulder. Keep the
        # stalk and lens inside the same loading gauge as the body sides.
        p=base+.276
        m.rod((s*1.168,3.469,p),(s*1.34,3.534,p),.024,CHAR)
        def hood(xradius,yradius,d):
            return [(s*(1.345+xradius*cos(i*pi/7)),3.527+yradius*sin(i*pi/7),p+d) for i in range(14)]
        rings=[hood(.055,.05,-.088),hood(.07,.064,-.057),hood(.068,.059,.052),hood(.047,.043,.089)]
        for j,(r,t) in enumerate(zip(rings,rings[1:])):
            for i in range(14):
                m.face([r[i-1],r[i],t[i],t[i-1]],CHAR if j!=1 else '414f58',
                       normal=(r[i][0]-s*1.345,r[i][1]-3.527,0))
        for ring,sign in [(rings[0],-1),(rings[-1],1)]:
            m.face(ring,BLACK,normal=(0,0,sign))
        for r,d,c in [(.039,.09,ALLOY),(.033,.093,BLACK),(.024,.096,'42617a')]:
            m.disc((1.345*s,3.527,p-d),(0,0,-1),r,c)
        m.disc((1.336*s,3.536,p-.099),(0,0,-1),.006,'b9dbeb')

def decorate(m,key,s,lo,hi,cab):
    if hi-lo<1.17:return
    text={'wht':'光谷量子号','whc':'车都工匠号','qd':'青岛公交'}[key]
    col={'wht':ICE,'whc':SNOW,'qd':AMBER}[key]
    brand={'wht':'1e609b','whc':'384c64','qd':'fff9ea'}[key]
    center=(lo+hi)/2
    m.label(side(s,center,1.296,.87,.174,1.431),text,brand,col)
    if hi-lo>1.82 and key=='wht':
        # Three intersecting orbital ellipses echo the Quantum nickname.
        z=center+s*.665
        for n,c in enumerate(('108bcf','43ae9b','336faa')):
            def point(t,r):
                a=pi*n/3
                return (s*(1.431+n*.002),1.318+r*(cos(t)*sin(a)+.425*sin(t)*cos(a)),
                        z+r*(cos(t)*cos(a)-.425*sin(t)*sin(a)))
            for j in range(20):
                a,b=pi*j/10,pi*(j+1)/10
                m.face([point(a,.14),point(a,.158),point(b,.158),point(b,.14)],c,normal=(s,0,0))
        m.disc((s*1.439,1.318,z),(s,0,0),.031,TANGERINE)
    if hi-lo>1.54 and key=='qd':
        for i,c in enumerate(('fff4de','ffc245')):
            def knot(j,r):
                t=j/24
                return (s*1.428,1.101+.038*sin(4*pi*t)+.027*i+r,lo+(hi-lo)*t)
            for j in range(24):
                m.face([knot(j,0),knot(j,.017),knot(j+1,.017),knot(j+1,0)],c,normal=(s,0,0))

def front(m,key,b,tip):
    from aperture import cut
    with cut(m,b,_outline(key),glaze=GLAZE):
        project,sidez,cheeks,levels=_loft(m,key,b,tip)
        patch,mask=_masker(m,project,levels)
        _frame(key,mask)
    _seals(m,key,project)
    _lining(m,key,project)
    _sideglass(m,key,b,sidez,cheeks)
    _front(m,key,project,patch,mask)
