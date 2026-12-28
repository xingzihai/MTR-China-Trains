"""Automated straddle monorails, Wuhu and the Yinchuan flower expo loop.

The leading drop of the sill, window rake, transverse width, and setbacks
of the corners are independent. The two Wuhu lines share the CMR II shell.
The Yinchuan example uses a longer front fairing and a lower glass line.
"""
from math import cos, sin, pi, dist
from coaches import side
from mesh import add, sub, mul, cross, unit, dot

PEARL='f0f3f3'
STONE='e0e6e9'
SEAL='0c141c'
GLAZE='1c2a36'
RIM='a7b6bb'
DARK='313b47'
RED='d62d3e'
BLUE='117cc6'
SKY='008acd'
WREF='https://www.jprailfan.com/newtransit/other/ont9.php'
MANUFACTURER='https://www.alstom.com/press-releases-news/2021/11/chinas-first-fully-automated-and-driverless-elevated-monorail-provided'

def _innovia(n):
    one=n==1
    accent=RED if one else BLUE
    return dict(city='芜湖',line=f'{n}号线',model='CMR II · INNOVIA 300',
        number='0125' if one else '0206',kind='saddle',panorama=True,tall=True,
        accent=accent,head=13.2,mid=11.8,nose=2.34,consist='HMMMMT' if one else 'HMMT',
        doors=2,headDoors=2,doorwidth=1.5,
        bands=[(1.027,STONE),(1.489,PEARL),(1.724,accent),(1.766,PEARL),
               (2.851,GLAZE),(3.09,PEARL)],door='bands',
        seatcolor='df6d65' if one else '75b4d9',pole='abb5b9',brand='芜湖轨道交通',
        start='保顺路' if one else '鸠兹广场',dest='白马山' if one else '万春湖路',
        via=['鞍山路','天门山路','赭山公园','鸠兹广场','博览中心','芜湖南站'] if one else
            ['文化路','神山口','芜湖火车站','神山公园','政务中心','梦溪路'],
        sources=[f'https://www.wuhurailtransit.com/1hx/index.aspx?lcid={n+7}',WREF,
                 MANUFACTURER if one else 'https://www.wuhu.gov.cn/mlwh/lywh/jtxx/23578601.html'],
        note='全自动跨座式单轨，六辆编组。红色腰带顺着弧面车头向下收拢，车端设观景窗。' if one else
             '一期四辆编组，车身采用江蓝色腰带。与 1 号线共用同一系列的全自动单轨车辆。')

MODELS={
    'wu1':_innovia(1),
    'wu2':_innovia(2),
    'byd':dict(city='银川',line='花博园云轨',model='比亚迪 SkyRail',kind='saddle',
        number='03',panorama=True,tall=True,accent=SKY,head=14.0,mid=12.0,nose=3.32,
        consist='HMT',doors=2,headDoors=2,doorwidth=1.4,
        bands=[(1.066,DARK),(1.536,PEARL),(1.645,SKY),(1.683,'58caea'),
               (2.894,'15212b'),(3.09,PEARL)],door='bands',
        seatcolor='8fc443',pole='91c44d',brand='云轨 SkyRail',
        start='1号站',dest='8号站',via=['2号站','3号站','4号站','5号站','6号站'],
        sources=['https://www.xinhuanet.com/politics/2018-01/10/c_1122240479.htm',
                 'https://jprailfan.com/newtransit/other/ont1.php',
                 'https://www.china-emu.cn/UrbanRails/Line/640101/',
                 'https://jnjt.jining.gov.cn/art/2017/8/14/art_6310_260852.html'],
        note='银川花博园环线历史示例，取材于 2017 年开通的三节云轨与后续无人驾驶展示。蓝带环绕黑白车体，车长按同代展示车近似。')
}

# Each section is height / setback of the centre / setback to the shoulder
# for, respectively, the urban vehicle and the long-nosed sightseeing car.
SECTIONS=[
 (.48,.426,.897, .754,1.24),(.546,.316,.923,.641,1.26),
 (.78,.187,.944,.392,1.34),(.91,.144,.945,.293,1.387),
 (1.027,.121,.948,.212,1.42),(1.066,.118,.948,.193,1.43),
 (1.287,.113,.944,.128,1.46),(1.489,.131,.933,.111,1.49),
 (1.536,.137,.929,.113,1.49),(1.645,.156,.920,.122,1.49),
 (1.683,.164,.917,.128,1.48),(1.724,.174,.913,.139,1.48),
 (1.766,.184,.911,.152,1.47),(1.83,.203,.904,.171,1.46),
 (2.105,.294,.878,.303,1.415),(2.41,.422,.846,.501,1.371),
 (2.648,.545,.817,.689,1.352),(2.78,.625,.80,.801,1.335),
 (2.851,.673,.793,.864,1.321),(2.894,.704,.788,.907,1.31),
 (3.09,.858,.755,1.115,1.26),(3.175,.941,.733,1.21,1.234),
 (3.322,1.103,.687,1.4,1.156),(3.454,1.283,.61,1.597,1.062),
 (3.54,1.441,.57,1.767,1.012),(3.582,1.571,.504,1.89,.942),
 (3.608,1.698,.424,2.01,.84),(3.616,1.822,.358,2.106,.826)]
WIDTHS={.48:1.268,.546:1.339,.78:1.398,3.175:1.417,3.322:1.38,3.454:1.281,
        3.54:1.116,3.582:.87,3.608:.51,3.616:0}
# Equal progression along corners is too flat for a bevelled panorama.
CHEEKS=[(0,0),(.19,.003),(.34,.013),(.48,.034),(.59,.06),(.675,.092),
        (.741,.129),(.802,.176),(.854,.238),(.897,.307),(.932,.398),
        (.963,.511),(.982,.64),(.995,.794),(1,1)]

def _refine(points, intervals):
    """Insert monotone Hermite midpoints, keeping all livery breakpoints exact."""
    def tangent(a,b,c,ab,bc):
        left=(b-a)/ab
        right=(c-b)/bc
        return 2*left*right/(left+right) if left*right>0 else 0.
    for i,p in enumerate(points):
        yield i,p
        if i not in intervals:continue
        a,q,d=points[max(0,i-1)],points[i+1],points[min(i+2,len(points)-1)]
        ab,bc,cd=dist(a,p) or 1.,dist(p,q),dist(q,d) or 1.
        def blend(x,y,z,w):
            t0=tangent(x,y,z,ab,bc) if i else (z-y)/bc
            t1=tangent(y,z,w,bc,cd) if i+2<len(points) else (z-y)/bc
            return .5*(y+z)+.125*bc*(t0-t1)
        yield i,tuple(map(blend,a,p,q,d))


def _gaskets(m,edges):
    """Sweep a narrow raised seal along the joined outlines of the three panes."""
    adjacent={}
    for a,b in edges:
        adjacent.setdefault(a,[]).append(b)
        adjacent.setdefault(b,[]).append(a)
    profiles={}
    for p,(a,b) in adjacent.items():
        xyz,liner=p
        outward=unit(sub(xyz,liner))
        across=unit(cross(sub(b[0],a[0]),outward))
        def pt(u,v):return add(xyz,add(mul(outward,v),mul(across,u)))
        profiles[p]=([pt(-.017,-.002),pt(-.011,.006),pt(.011,.006),pt(.017,-.002)],outward)
    for a,b in edges:
        p,n=profiles[a]
        q,_=profiles[b]
        if dot(sub(p[0],p[-1]),sub(q[0],q[-1]))<0:q=q[::-1]
        for j,c in enumerate(('27323c','0b141c','27323c')):
            m.face([p[j],p[j+1],q[j+1],q[j]],c,'body',n)


def _loft(m,key,b,tip):
    long=key=='byd'
    accent=MODELS[key]['accent']
    # Leave the four rounded glass corner cells intact during refinement.
    sections=[(*p,WIDTHS.get(p[0],1.42)) for p in SECTIONS]
    sections=[p for _,p in _refine(sections,{0,1,14,15,21,22,23,24,25,26})]
    cheeks=list(_refine(CHEEKS,{1,4,6,7,9,10,11,13}))
    columns=[i for i,_ in cheeks]+list(range(len(CHEEKS),len(CHEEKS)+3))
    rows=[]
    for y,set1,should1,set2,should2,width in sections:
        d,r=(set2,should2) if long else (set1,should1)
        if long:
            fraction=max(0,min(1,(y-1.42)/1.88))
            d+=.408*fraction**1.9
            r-=.335*fraction**1.8
        row=[]
        # Inset the belt glazing and fade back to the full coach width at b.
        recess=.013*min(1,max(0,(.90-abs(y-2.32))/.36))
        for _,(f,t) in cheeks:
            # A scallop pulls the livery stripe and cowl down at the centre.
            dip=max(0,1-abs(y-1.61)/(1.07 if y<1.61 else 1.45))
            delta=(.114 if long else .249)*dip*(1-t)**1.67
            row.append((f*(width-recess),y-delta,tip-d-r*(t**.778 if long else t)))
        for u in (.76,.31,.11,0):
            row.append((width-recess*min(1,u/.30),y,b+(tip-d-r-b)*u))
        rows.append(row)

    def color(i,y):
        if y<.546: return '293039'
        if y<.91: return DARK if long else ('677481' if y<.78 else STONE)
        if y<(1.066 if long else 1.027): return DARK if long else STONE
        if long and i<9 and 1.066<=y<1.536: return GLAZE
        if y<(1.536 if long else 1.489): return PEARL
        if y<(1.683 if long else 1.724): return '5ecfed' if long and y>=1.645 else accent
        if not long and y<1.766: return PEARL
        crown=2.894 if long else 2.851
        if y<crown:
            if not long and 9<=i<=10: return accent
            return '15212b' if long else GLAZE
        if long and 2.894<=y<3.454 and i<=7:return SEAL
        if y<3.322 and i<7: return SEAL
        if y<3.175 and i<9: return GLAZE
        return PEARL

    def glass(i,y):
        # A real aperture, with an opaque setback mullion separating the two panes.
        if i<8:return (1.766 if long else 1.83)<=y<2.851
        if i==8:return 2.105<=y<2.78
        if 13<=i<=15:return 1.83<=y<2.78
        if i==12:return 2.105<=y<2.648
        return False

    edges=set()
    for s in (-1,1):
        for lo,hi,sec in zip(rows,rows[1:],sections):
            y=sec[0]
            for j,i in enumerate(columns):
                pts=[(s*x,h,z) for x,h,z in (lo[j],lo[j+1],hi[j+1],hi[j])]
                # Round each outside corner about the diagonally opposite point.
                cut={(8,1.83):1,(8,2.78):2,(12,1.83):0,(12,2.648):3}.get((i,y))
                if cut is None:
                    panes=[(pts,glass(i,y))]
                else:
                    a,e,c,f=pts[cut:]+pts[:cut]
                    arc=[e]
                    for k in range(1,5):
                        u,v=cos(pi*k/10),sin(pi*k/10)
                        arc.append(add(add(mul(c,(1-u)*(1-v)),mul(a,u*v)),
                                       add(mul(e,u*(1-v)),mul(f,v*(1-u)))))
                    arc.append(f)
                    panes=[([c]+arc,True),([a]+arc,False)]
                for outer,is_pane in panes:
                    inner=[(.985*x,h-.014*max(0,h-2.92),b+(z-b)*.986) for x,h,z in outer]
                    if is_pane:
                        tint='37566d59' if y>=2.648 else '1e364955'
                        m.face(outer,tint,'glass',(s,0,1))
                        m.face(inner,'8da4af20','glass',(-s,0,-1))
                        ring=list(zip(outer,inner))
                        for a,e in zip(ring,ring[1:]+ring[:1]):
                            edges.symmetric_difference_update([tuple(sorted((a,e)))])
                    else:
                        m.face(outer,color(i,y),'body',(s,0,1))
                        if y>=.91:
                            m.face(inner,'26313b' if y<3.175 else 'bac1c5','interior',(-s,0,-1))
        bottom=[(s*x,h,z) for x,h,z in rows[0]]
        m.face(bottom+[(0,.48,b)],'36404a','body',(0,-1,0))
    _gaskets(m,edges)

    # Follow the inside of the fairing all the way to the front footwell.
    # The hit surface is supplied by the shared cab at y=1.
    for s in (-1,1):
        deck=[]
        for column in list(zip(*rows))[:len(cheeks)]:
            p,q=next((p,q) for p,q in zip(column,column[1:]) if p[1]<=.996<q[1])
            x,_,z=add(p,mul(sub(q,p),(.996-p[1])/(q[1]-p[1])))
            deck.append((s*x*.99,.996,b+(z-b)*.99))
        for p,q in zip(deck,deck[1:]):
            m.face([p,q,(q[0],.996,b),(p[0],.996,b)],'727f8c','interior',(0,1,0))

    # Project paint and optics onto the exact triangles of this swept shell.
    def at(x,y,lift=.01):
        v=abs(x)
        def ring(row):
            start=0
            while start<len(cheeks)-2 and row[start+1][0]<v:start+=1
            p,q=row[start:start+2]
            t=(v-p[0])/max(q[0]-p[0],1e-9)
            return p[1]+t*(q[1]-p[1]),p[2]+t*(q[2]-p[2])
        j=0
        while j<len(rows)-2 and ring(rows[j+1])[0]<y:j+=1
        h,z=ring(rows[j]);H,Z=ring(rows[j+1])
        return (x,y,z+(Z-z)*(y-h)/(H-h)+lift)
    return at


def _nose(m,key,at):
    long=key=='byd'
    u=MODELS[key]
    def letters(x,y,w,h,txt,fg,bg,depth=.025,group='body',font='bold'):
        m.label([at(x+sx*w/2,y+sy*h/2,depth) for sx,sy in
                 ((-1,1),(-1,-1),(1,-1),(1,1))],txt,fg,bg,group,font)
    def panel(xy,paint,h=.012,g='body'):
        m.face([at(x,y,h) for x,y in xy],paint,g,(0,0,1))
    def roundel(x,y,r,c,layer,group='body'):
        panel([(x+r*cos(pi*i/8),y+r*sin(pi*i/8)) for i in range(16)],c,layer,group)
    def ring(x,y,w,h,layer,n=24):
        return [at(x+w*cos(2*pi*i/n),y+h*sin(2*pi*i/n),layer) for i in range(n)]
    def band(a,b,c,g='body'):
        for i in range(len(a)):
            m.face([a[i-1],a[i],b[i],b[i-1]],c,g,(0,0,1))
    def projector(x,y,r):
        # A raised lip, inset reflector and convex emitter follow the cheek rake.
        edge=ring(x,y,r,r,.033)
        for ratio,z,c in [(.96,.048,'53606b'),(.85,.053,'cfd9da'),(.78,.044,SEAL),
                          (.62,.056,'97a7ab'),(.48,.065,'f3ebd5')]:
            inside=ring(x,y,r*ratio,r*ratio,z)
            band(edge,inside,c)
            edge=inside
        m.face(edge,'fffde7','headlight',(0,0,1))
        m.face(ring(x-.28*r,y+.39*r,.21*r,.108*r,.068,12),'ffffff','headlight',(0,0,1))
    def link(xy,c,r=.012,g='body',d=.046):
        for p,q in zip(xy,xy[1:]):
            m.rod(at(*p,d),at(*q,d),r,c,g,n=6)

    # Route destination and set number, aligned above the observation glass.
    msg='环园观光' if long else u['line'][0]+' '+u['dest']
    letters(0,3.014,.97 if long else 1.015,.162,msg,'ffd177',SEAL,.047,'light')
    letters(.778,3.01,.272,.105,u['number'],'edf3ea',GLAZE,.037,'light','din')
    if long:
        letters(0,1.181,.336,.114,'BYD','e6edf0',GLAZE,.027,'body','din')
        band(ring(0,1.181,.244,.115,.029,40),ring(0,1.181,.226,.099,.035,40),'e8eff2')
    else:
        letters(0,1.099,.417,.146,u['number'],'222f3b',PEARL,.013,'body','din')
    # Bottom access plate, split catches and a covered tow point.
    def hatch(t,d):
        out=[]
        for a in range(4):
            cx=.362*(1 if a in (0,3) else -1)
            cy=.762+(.043 if a<2 else -.043)
            for i in range(6):
                angle=(a+i/5)*pi/2
                out.append(at(cx+t*cos(angle),cy+t*sin(angle),d))
            if a in (0,2):
                out.append(at(0,cy+(t if a==0 else -t),d))
        return out
    plate=hatch(.04,.018)
    band(hatch(.053,.006),plate,'556472')
    m.face([at(0,.762,.02)]+plate+[plate[0]],DARK if long else STONE,'body',(0,0,1))
    for s in (-1,1):
        roundel(s*.33,.767,.022,'929ea5',.028)
        roundel(s*.33,.767,.012,SEAL,.032)
        # A slim LED strip turns up at the cheek. Project each short run separately.
        if long:
            xs=[.54,.65,.805,.899,1.011,1.116,1.21,1.30,1.344]
            upper=[1.257,1.259,1.269,1.284,1.31,1.346,1.391,1.464,1.528]
            lower=[1.228,1.164,1.107,1.079,1.071,1.096,1.178,1.334,1.5]
            upper=[y+.094 for y in upper]
            lower=[y+.078 for y in lower]
            centers=[(.932,1.272,.069),(1.104,1.292,.063)]
        else:
            xs=[.69,.77,.85,.948,1.047,1.14,1.211,1.284,1.324]
            upper=[1.232,1.245,1.265,1.288,1.316,1.35,1.395,1.444,1.482]
            lower=[1.175,1.059,.997,.972,.973,1.005,1.094,1.257,1.429]
            centers=[(.905,1.132,.083),(1.109,1.173,.088)]
        for c,h,t in [(RIM,.019,0),(SEAL,.028,.064),('314656',.034,.149)]:
            for i in range(len(xs)-1):
                def pos(j,high):
                    return (s*xs[j],lower[j]+(upper[j]-lower[j])*(1-t if high else t))
                panel([pos(i,0),pos(i,1),pos(i+1,1),pos(i+1,0)],c,h)
        for x,y,r in centers:projector(s*x,y,r)
        link([(s*x,y-.033) for x,y in zip(xs[1:-1],upper[1:-1])],'f2fcff',.012,'headlight',.056)
        link([(s*xs[j],lower[j]+.044) for j in range(3,7)],'ff3135',.014,'taillight',.059)
        # Louver in lower apron.
        for i in range(3):
            x0=.674+.037*i
            y=.587+.042*i
            link([(s*x0,y),(s*.883,y+.014),(s*1.004,y+.048)],'2c353c' if not long else '161e26',.013,d=.021)

    # Wiper arms are articulated over the curved surface to avoid clipping the glass.
    for i in range(2):
        x=-.159+.075*i
        pts=[(x,1.603 if long else 1.495),(x+.33,1.819),(.404+.04*i,2.061),(.61+.04*i,2.185)]
        link(pts,'101921',.014,d=.063)
        m.rod(at(*pts[0],.01),at(*pts[0],.072),.031,'515c63')
        roundel(*pts[0],.021,'111c25',.076)
        roundel(*pts[0],.012,'b1bbc0',.079)
    link([(.641,1.781),(.634,2.015),(.63,2.192),(.626,2.441),(.621,2.634)],'111c25',.018,d=.071)
    link([(.625,2.132),(.621,2.24)],'394650',.027,d=.083)
    roundel(.625,2.187,.016,RIM,.114)


def desk(key):
    return (1.31 if key=='byd' else 1.11),0.


def _viewdeck(m,key,b):
    # Retain the panorama handrails at the sides of the central driving area.
    z0=b+desk(key)[0]+.04
    for sign in (-1,1):
        x=sign*1.261
        m.rod((x,.996,b+.074),(x,3.145,b+.074),.032,RIM,'interior')
        m.box(sign*1.19,3.118,b+.014,sign*1.32,3.176,b+.135,'93a0a6','interior')
        m.rod((x,1.746,b+.074),(sign*1.159,1.746,b+.408),.03,RIM,'interior')
        m.rod((sign*1.159,1.746,b+.408),(sign*1.063,1.746,z0),.03,RIM,'interior')
        m.rod((sign*1.063,.996,z0),(sign*1.063,1.749,z0),.03,RIM,'interior')
        for pos,z in ((x,b+.074),(sign*1.063,z0)):
            m.rod((pos,.993,z),(pos,1.05,z),.057,'435462','interior')
            m.rod((pos,1.0505,z),(pos,1.069,z),.046,'aab5ba','interior')
        m.box(sign*1.282,.996,b+.109,sign*1.395,1.349,b+.37,'bcc5c9','interior')
        for j in range(3):
            z=b+.13+j*.078
            m.box(sign*1.277,1.06,z,sign*1.284,1.309,z+.041,'35434e','interior')
    m.box(-.95,3.113,b+.028,.95,3.148,b+.172,'fefbe9','light')
    m.box(-1.24,3.148,b,1.24,3.206,b+.193,'dde0e2','interior')


def decorate(m,key,s,lo,hi,cab):
    """Small line identification and bilingual lettering below panorama panes."""
    w=hi-lo
    if w<2.366:return
    z=(hi+lo)/2
    if key=='byd':
        m.label(side(s,z,1.293,1.591,.201,1.429),'云轨 SkyRail','15537b',PEARL)
    else:
        line=MODELS[key]['line'][0]
        m.label(side(s,z+.66*s,1.257,.288,.272,1.429),line,'ffffff',MODELS[key]['accent'],font='din')
        m.label(side(s,z-.189*s,1.279,1.206,.17,1.429),'芜湖轨道交通','2d4052',PEARL)
        m.label(side(s,z-.189*s,1.148,1.17,.052,1.429),'WUHU RAIL TRANSIT','455769',PEARL,font='din')

def front(m,key,b,tip):
    at=_loft(m,key,b,tip)
    _nose(m,key,at)
    _viewdeck(m,key,b)
