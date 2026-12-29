"""Shanghai 11A01 visor and 14A01 open driverless cab.
Longitudinal distances on the profiles below are measured from coupler tip.
"""
from math import cos,sin,tau
from shanghai import at, _cutouts, _side_glass, _gasket, _fitout, _corners

IVORY, CLARET, SILVER, LIME = 'eff1ed','852439','e3e6e6','9aa937'
BLUE='9aadc3'
INK='17212b'
BLACK='101923'
METAL='76818b'
PANEL='bcc3c7'
MODELS={
 'sh11':dict(city='上海',line='11',model='11A01',train='A',doors=5,
      head=23.59,mid=22.8,nose=2.86,doorwidth=1.40,
      bands=[(1.012,'808892'),(1.435,CLARET),(3.09,IVORY)],door='bands',
      accent='862534',seat='bd5254',number='1137',dest='迪士尼',start='花桥',
      via=['安亭','嘉定新城','江苏路','徐家汇','东方体育中心','罗山路'],consist='HPMMPT',
      sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-201-T.html',
               'https://www.elione.com.cn/?p=23693',
               'https://zh.wikipedia.org/wiki/上海地铁11A01型电动列车'],
      note='株洲制造的初代 11 号线列车，弧面风挡取意于赛车头盔。'),
 'sh14':dict(city='上海',line='14',model='14A01',train='A',doors=5,
      head=24.4,mid=22.8,nose=2.88,doorwidth=1.55,auto=True,
      bands=[(1.496,'c4cacf'),(1.611,LIME),(3.09,SILVER)],door='bands',
      accent='849321',seat='98ad52',number='14017',dest='桂桥路',start='封浜',
      via=['真如','静安寺','大世界','豫园','陆家嘴','云山路'],consist='HPMPMMPT',
      sources=['https://www.china-emu.cn/Trains/UrbanRails/Model/M-243-T.html',
               'https://www.elione.com.cn/?p=24010','https://ishare.ifeng.com/c/s/7pt2sqfz9QL'],
      note='浦镇制造的八辆编组全自动驾驶列车，前端设开放式司机室。')
}

# Each row: height, centre setback (11/14), half-width at rear of cap.
PROFILE=[
    (.91,.342,.401,1.42),(1.012,.317,.403,1.42),(1.09,.302,.409,1.42),
    (1.24,.289,.428,1.42),(1.435,.290,.452,1.42),(1.496,.297,.463,1.42),
    (1.611,.313,.485,1.42),(1.662,.324,.496,1.42),(1.72,.339,.509,1.42),
    (1.793,.363,.529,1.42),(1.863,.382,.548,1.42),(2.08,.457,.606,1.42),
    (2.46,.603,.715,1.42),(2.865,.771,.857,1.42),(3.02,.846,.924,1.42),
    (3.09,.889,.954,1.42),(3.175,.95,1.004,1.417),(3.322,1.07,1.103,1.38),
    (3.454,1.213,1.246,1.281),(3.54,1.387,1.399,1.116),
    (3.582,1.542,1.55,.87),(3.608,1.71,1.71,.51),(3.616,1.842,1.87,0)
]
def interp(y,vals):
    if y<=vals[0][0]: return vals[0][1]
    for (u,a),(v,b) in zip(vals,vals[1:]):
        if y<=v: return a+(b-a)*(y-u)/(v-u)
    return vals[-1][1]

def sphere_mark(m,pt,cy,r):
    # Continuous red roundel and horizontal ribbon.
    color='ca243a'
    for j in range(32):
        a,b=j*tau/32,(j+1)*tau/32
        m.face([pt(k*r*cos(t),cy+k*r*sin(t),.017) for k,t in ((1,a),(.76,a),(.76,b),(1,b))],color,normal=(0,0,1))
    for s in [-1,1]:
        poly=[(-.99,-.023),(-.48,-.023),(-.20,.25),(.18,.25),(.44,-.023),(.99,-.023)]
        for (x,y),(u,v) in zip(poly,poly[1:]):
            m.face([pt(t*s*r,cy+(w-d)*r*s,.018) for t,w,d in [(x,y,0),(x,y,.21),(u,v,.21),(u,v,0)]],color,normal=(0,0,1))

def undernose(m,end,auto):
    # Central Scharfenberg coupler, air/electrical sockets and two looped cables.
    def block(x,y,d,X,Y,D,c): m.box(x,y,end-d,X,Y,end-D,c)
    block(-1.33,.763,.64,1.33,.912,2.075,'3e494d')
    block(-.771,.445,.759,.771,.886,1.424,'272d32')
    block(-.369,.536,.45,.369,.809,.78,'101c27')
    m.rod((0,.66,end-.613),(0,.66,end-.13),.127,'363f46',n=10)
    block(-.29,.53,.069,.29,.788,.291,'4e5b64')
    block(-.205,.563,.031,.205,.763,.071,'c99530' if auto else METAL)
    block(-.164,.58,.029,.16,.743,.02,'37414c')
    m.rod((-.065,.669,end-.014),(.128,.699,end-.027),.009,'e9af42' if auto else '828b91')
    for s in (-1,1):
        block(.283*s,.495,.138,.388*s,.826,.265,'414d58')
        block(.296*s,.548,.102,.375*s,.694,.143,'efac35')
        block(.217*s,.781,.111,.323*s,.83,.224,'9eaab1')
        m.disc((.11*s,.658,end-.018),(0,0,1),.037,'202b32')
        from detail.running import hose
        points=[(s*x,h,end-d) for x,h,d in [(.33,.565,.242),(.43,.411,.332),
                (.603,.39,.445),(.711,.502,.575),(.712,.719,.64)]]
        hose(m,points,.024,'1a2028')
        # The corner guards leave clearance for the wheelsets.
        z=.326 if auto else .337
        bottom=.422 if auto else .372
        rows=[(.91,1.42,z+.049,2.816),(.813,1.411,z,2.32),
              (.58,1.378,z+.006,1.714),(bottom,1.292,z+.029,1.512)]
        def row(y,w,d,r):
            return [(x*s,y,end-t) for x,t in [(.759,.833),(.777,d),(.86,d), (1.123,d), (1.258,d+.026),(w-.026,d+.19),(w,d+.43),(w,r),(.73,r)]]
        colors=['252c32',PANEL,LIME,PANEL,'c4c9cb','b8bfc0','b0b6bd','8995a1'] if auto else ['262c32']+['92989d']*7
        for low,high in zip(rows[1:],rows):
            a,b=row(low[0],*low[1:]),row(high[0],*high[1:])
            for j,c in enumerate(colors):
                n=(s if j>=4 else 0,0,1) if j!=0 else (-s,0,.03)
                m.face([a[j],a[j+1],b[j+1],b[j]],c,normal=n)
        m.face(row(*rows[-1]),'47505b',normal=(0,-1,0))
        # Lamellar bump stops and lamp covers.
        block(.802*s,.594,z-.036,1.079*s,.87,z+.031,'505b60')
        for j in range(5):
            y=.61+j*.053
            block(.802*s,y,z-.068,1.077*s,y+.024,z-.029,'88969d')
        if auto and s<0:
            block(.796*s,.565,z-.081,1.075*s,.845,z-.068,INK)
            m.disc((s*.936,.706,end-z+.089),(0,0,1),.112,'b0bac2')
            m.disc((s*.936,.706,end-z+.094),(0,0,1),.088,'ffffe8','headlight')
        if not auto:
            for i in range(2):
                block(s*1.23,.51+.145*i,2.28,s*1.441,.544+.145*i,2.759,'80878b')
                block(s*1.232,.538+.145*i,2.28,s*1.39,.619+.145*i,2.759,'242e38')

def painted(m,vertices,j,start,finish,colors,n):
    # Clip the paint edges against the same angular grid as the skin. This
    # avoids pinching the bodywork where the lime band rolls around the nose.
    u,v=(j-9)/9,(j-8)/9
    poly=list(zip(vertices,(u,v,v,u),(0,0,1,1)))
    for a,b,col in zip(start,finish,colors):
        low,high=[],[]
        def dist(t):
            return t[1]-a-(b-a)*t[2]
        for i,q in enumerate(poly):
            p=poly[i-1]
            x,y=dist(p),dist(q)
            if x*y<0:
                k=x/(x-y)
                hit=tuple(l+(r-l)*k for l,r in zip(p[0],q[0]))
                t=(hit,p[1]+(q[1]-p[1])*k,p[2]+(q[2]-p[2])*k)
                low.append(t)
                high.append(t)
            if y<=0: low.append(q)
            if y>=0: high.append(q)
        if low: m.face([r[0] for r in low],col,normal=n)
        poly=high
    if poly: m.face([r[0] for r in poly],colors[-1],normal=n)


def desk(key):
    return (1.297 if key=='sh11' else 1.252,-.53)


def _bow(m,key,root,end,pt,auto):
    spec=MODELS[key]
    body=SILVER if auto else IVORY
    tint=BLUE if auto else INK
    w0=.309 if auto else .317
    def flat(poly,col,lift=.012,g='body'):
        m.face([pt(x,y,lift) for x,y in poly],col,g,(0,0,1))
    def lettering(x,y,w,h,text,fg,bg,lift=.035,group='body',font='din'):
        m.label([pt(x+u*w/2,y+v*h/2,lift) for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]],text,fg,bg,group,font)
    # Roof rows taper into the joint with the passenger unit. Front face
    # glass shares the boundary vertices with both moulded pillar frames.
    profile=[]
    columns=[[(r[0],r[i]) for r in PROFILE] for i in range(1,4)]
    for t,nxt in zip(PROFILE,PROFILE[1:]):
        profile.append(t)
        if nxt[0]-t[0]>.155 or t[0]>=3.09:
            y=(t[0]+nxt[0])*.5
            profile.append((y,*(at(col,y) for col in columns)))
    profile.append(PROFILE[-1])
    for s in (-1,1):
        rows=[]
        edges=[]
        for y,d,e,w in profile:
            scale=w/1.42
            if auto:
                edge=interp(y,[(.91,.514),(1.012,.56),(1.09,.673),(1.24,.846),(1.435,1.015),
                               (1.496,1.079),(1.611,1.13),(1.662,1.155)])*scale
            else:
                edge=interp(y,[(.91,1.002),(1.435,1.079),(1.72,1.057)])*scale
            mid=w0*scale
            line=[0,mid,mid+.012*scale,mid+.066*scale]
            line += [line[-1]+(edge-line[-1])*i/5 for i in range(1,6)]
            line += [edge+.048*scale]
            # Distinct lower edges to the glazing on the two series.
            row=[]
            for j,x in enumerate(line):
                fall=(x-mid)/.799 if mid<x else 0
                bias= min(max(0,1-abs(y-1.72)/.68),1) if auto else min(max(0,1-abs(y-1.72)/.64),1)
                Y=y+bias*fall*(.135 if auto else .077)
                row.append(pt(x*s,Y,0))
            base=row[-1]
            shoulder=(1.108+.378*(y-.91) if auto else 1.173+.452*(y-.91))
            # Shoulder parameter is an angular coordinate on a quarter ellipse.
            # Two moving knots trace the paint transition around the shoulder.
            if auto:
                p=interp(y,[(.91,.193),(1.012,.248),(1.09,.36),(1.24,.564),
                            (1.435,.821),(1.496,.903),(1.611,1.)])
                q=interp(y,[(.91,.417),(1.012,.515),(1.09,.66),(1.24,.947),(1.435,1.)])
            else:
                p=interp(y,[(.91,.34),(1.012,.36),(1.09,.56),(1.24,.847),(1.435,1.),
                            (1.72,1.),(2.865,1.),(3.09,.922),(3.175,.792),(3.322,.531),(3.454,.223),(3.54,.0)])
                q=1.0
            edges.append((p,q))
            knots=[i/9 for i in range(1,10)]
            for t in knots:
                u,v=sin(t*tau/4),1-cos(t*tau/4)
                row.append((base[0]*(1-u)+s*w*u,base[1]*(1-v)+y*v,base[2]*(1-v)+(end-shoulder)*v))
            row.append((s*w,y,root))
            rows.append(row)
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            y=profile[i][0]
            for j in range(19):
                c=body
                if j<9:
                    if auto:
                        c=BLUE if y>=1.012 else 'cdd3d5'
                        if j==1 and 1.012<=y<3.175: c='24384b'
                        if j in [2,8] and 1.662<=y<3.175: c=INK
                        if j in range(3,8) and (1.662<=y<1.72 or 2.865<=y<3.175): c=BLACK
                    else:
                        c=IVORY if y<1.72 else INK
                        if y>=3.54: c='e9eced'
                        if j==1 and 1.136<y<3.175: c=BLACK
                        if j==0 and 1.24<=y<1.72: c=PANEL
                        if j>=2 and 1.662<=y<1.72: c='aab3be'
                        if j==8 and 1.72<=y<3.322: c=BLACK
                    if 3<=j<8 and 1.72<=y<2.865:
                        c='1a2b37' if auto else '19242f'
                elif auto:
                    if j==18 and y<1.496: c='c4cacf'
                    if j==9 and y<1.012: c=PANEL
                else:
                    if 1.72<=y<3.322 and j<18:c=INK
                    if y<1.012:c='808892'
                    elif y<1.435 and j==18:c=CLARET
                    elif y<1.496 and j==18:c='b9bdc1'
                    elif 1.435<=y<1.662 and j<11:c='d6dadc'
                vertices=[a[j],a[j+1],b[j+1],b[j]]
                norm=(s, .18 if y>3.09 else 0, 1)
                if 9<=j<18 and auto and y<1.611:
                    painted(m,vertices,j,edges[i],edges[i+1],(SILVER,LIME,'c4cacf'),norm)
                elif 9<=j<18 and not auto and 1.012<=y<1.435:
                    painted(m,vertices,j,edges[i],edges[i+1],(IVORY,CLARET,CLARET),norm)
                elif 9<=j<18 and not auto and 2.865<=y<3.54:
                    painted(m,vertices,j,edges[i],edges[i+1],(INK,IVORY,IVORY),norm)
                else:m.face(vertices,c,normal=norm)
                if y<=3.175:
                    lining='39444c' if 1.66<=y<3.09 else 'b5bdbe'
                    def inside(x,h,z):
                        t=min(1,max(0,(abs(x)-1.12)/.29))
                        return x-s*.078*t,h,max(root,z-.064)
                    m.face([inside(x,h,z) for x,h,z in vertices],lining,'interior',normal=(-s,-.075,-1))
        # The lower seam returns to the recess above the coupler.
        for j in range(18):
            lx,rx=rows[0][j:j+2]
            m.face([lx,rx,(rx[0],.904,end-1.202),(lx[0],.904,end-1.202)],'78808a',normal=(0,-1,0))
        # Door joint, windshield mullions, asymmetric cab information displays.
        joint=1.012 if auto else 1.24
        upper=3.175 if auto else 3.09
        for y in (joint,upper):
            x0=s*w0
            flat([(0,y),(x0,y),(x0,y+.011),(0,y+.011)],'293c4a')
        if auto:
            text='14' if s<0 else spec['dest']
            lettering(s*.781,2.978,.273 if s<0 else .436,.117,text,'ffbc51','101924',.021,'light','din' if s<0 else 'bold')
        else:
            lettering(s*.719,3.013,.241 if s<0 else .461,.124,'11' if s<0 else spec['dest'],'ffc05d',BLACK,.024,'light','din' if s<0 else 'bold')
        if auto:
            # Swept arrow lamp housings and diamond projector.
            lens=[(.411,1.065),(.543,1.057),(.936,1.351),(.962,1.532)]
            for scale,paint,z in ((1.1,'506478',.026),(1,'bac6d3',.03),(.9,INK,.041)):
                poly=[(s*(.708+(x-.708)*scale),1.267+(y-1.267)*scale) for x,y in lens]
                flat(poly,paint,z)
            flat([(s*.878,1.379),(s*.876,1.282),(s*.78,1.219),(s*.777,1.312)],'f3f9ff',.056,'headlight')
            for j in range(4):
                x=.516+.031*j
                y=1.094+.019*j
                flat([(s*x,y),(s*x,y+.02),(s*(x+.022),y+.034),(s*(x+.022),y+.015)],'dee7e4',.051,'headlight')
            for b in range(4):
                x=.663+.028*b
                y=1.105+.022*b
                flat([(s*x,y),(s*x,y+.041),(s*(x+.018),y+.057),(s*(x+.018),y+.016)],'e83632',.057,'taillight')
        else:
            # Horizontal oval headlight plates, paired circular projector lenses.
            for scale,col,h in [(1.04,'76808b',.033),(1,'c0c6ca',.036),(.865,'9babb4',.039)]:
                pts=[]
                for j in range(32):
                    u,v=cos(tau*j/32),sin(tau*j/32)
                    pts.append(((.882+.32*u*scale)*s,1.453+(.133*v+.08*u)*scale))
                for a,b in zip(pts,pts[1:]+pts[:1]):
                    flat([(.882*s,1.453),a,b],col,h)
            for x,y in ((.753,1.422),(1.005,1.488)):
                for radius,col,height,g in [(.112,PANEL,.058,'body'),(.103,'737c86',.062,'body'),(.093,'303c47',.066,'body'),(.082,'9eafbd',.068,'body'),(.073,'f5fbff',.07,'headlight')]:
                    m.disc(pt(x*s,y,height),(s*x*.27,.1,1),radius,col,g,n=15)
                m.disc(pt(x*s,y,.075),(s*x*.27,.1,1),.042,'e7f1ff','headlight',n=14)
                for n in range(4):
                    a=tau*(n+.5)/4
                    m.disc(pt((x+.097*cos(a))*s,y+.097*sin(a),.074),(s*x*.27,.1,1),.007,'d2d9e1',n=6)
            m.disc(pt(.882*s,1.44,.072),(s*.244,.1,1),.036,'ff3932','taillight')
        sidework(m,s,root,end,auto)
    if auto:
        sphere_mark(m,pt,1.387,.145)
        lettering(0,1.148,.441,.117,spec['number'],'192735',BLUE,.014)
        # Track camera mounted on the upper crown.
        m.rod(pt(0,3.451,.014),pt(0,3.451,.123),.07,'576374')
        m.disc(pt(0,3.451,.132),(0,0,1),.046,'1d2839')
        m.disc(pt(0,3.451,.134),(0,0,1),.035,'365468')
        m.disc(pt(.013,3.464,.136),(0,0,1),.009,'8eb5ca')
    else:
        sphere_mark(m,pt,1.628,.166)
        lettering(0,1.11,.312,.09,spec['number'],'162433',IVORY,.011)
        for x in (-.195,.185):
            m.box(x-.009,1.31,end-.285,x+.012,1.357,end-.263,'717981')
    undernose(m,end,auto)


def sidework(m,s,root,end,auto):
    def flank(rows,paint,off=.005):
        for (y,a,b),(Y,A,B) in zip(rows,rows[1:]):
            m.face([(s*(1.42+off),h,root+t) for t,h in ((a,y),(b,y),(B,Y),(A,Y))],paint,normal=(s,0,0))
    def pane(z,y,w,h,r,col,x):
        m.face([(s*x,Y,root+Z) for Z,Y in _corners(z,y,w,h,r)],col,normal=(s,0,0))
    if auto:
        # Lime sweep identifies the 14A01, inlaid with a steel blue cab cheek.
        # The upper sweep abuts the olive shoulder along its last three rows.
        flank([(1.27,1.03,1.03),(1.422,.469,.826),(1.496,0,.642),(1.557,0,.425),(1.611,0,0)],LIME,.008)
        flank([(1.435,1.574,1.574),(1.496,.968,1.548),(1.611,.517,1.506),
               (1.722,.276,1.458),(1.829,.152,1.404),(2.39,.066,1.197),
               (2.756,0,1.01),(2.966,.07,.871),(3.052,.32,.745),(3.079,.446,.625)],LIME)
        flank([(1.57,1.03,1.309),(1.801,.377,1.23),(1.877,.26,1.204),
               (2.785,.113,.922),(2.891,.181,.818),(2.973,.46,.697)],BLUE,.009)
        pane(.561,2.438,.439,.911,.074,'5a6673',1.434)
        pane(.561,2.438,.402,.869,.066,INK,1.44)

        # White service lamp above the access hatch.
        m.box(s*1.426,2.679,root+.153,s*1.475,2.777,root+.283,'546172')
        m.box(s*1.475,2.692,root+.157,s*1.488,2.763,root+.275,'e1e1d8')
        for i in range(3):
            m.disc((s*1.423,.979,root+.31+i*.232),(s,0,0),.014,METAL,n=6)
        for y,Y,c in [(.932,.946,METAL),(.91,.93,'99a1ab')]:
            flank([(y,.01,1.744),(Y,.01,1.738)],c,.002)
        flank([(.927,.01,.019),(3.081,.01,.019)],'535758',.018)
    else:
        # The visor extends beyond the driver's door on the racing helmet cab.

        flank([(1.72,.28,1.322),(1.805,.204,1.282),
               (1.993,.195,1.202),(2.52,.231,.964),(2.887,.394,.808),
               (3.066,.58,.726),(3.087,.673,.681)],INK)
        # A steel framed side door follows the red and white body stripes.
        pane(.494,1.984,.786,1.964,.036,'364452',1.433)
        pane(.494,1.984,.745,1.907,.02,IVORY,1.437)
        flank([(1.034,.124,.864),(1.435,.124,.864)],CLARET,.019)
        pane(.493,2.397,.744,1.081,.022,INK,1.443)

        m.box(s*1.436,1.509,root+.731,s*1.465,1.781,root+.811,'2a3542')
        m.box(s*1.466,1.544,root+.755,s*1.479,1.777,root+.794,'8e979d')
        for y in (1.126,1.767,2.327,2.833):
            m.box(s*1.424,y,root+.071,s*1.473,y+.121,root+.117,'616d79')
        m.box(s*1.424,2.965,root+.132,s*1.475,2.997,root+.873,'505963')
        for y in (2.808,2.71):
            m.disc((s*1.445,y,root+.054),(s,0,0),.038,'696e74',n=8)
            m.disc((s*1.448,y,root+.054),(s,0,0),.026,'eedb99' if y>2.74 else 'a93235',n=8)
        # View along the visor towards the small quarter light.
        flank([(1.928,.887,1.209),(1.96,.887,1.19),(2.419,.887,.974),(2.60,.887,.887)],'334253',.011)


def _wiper(m,s,pt,auto):
    # Offset pivot and sprung pantograph linkage. Contacts track the
    # non-linear profile of the visor, keeping both arms outside the glazing.
    U=.69 if auto else .642
    X=.887 if auto else .836
    Y=1.675 if auto else 1.642
    def point(x,y,d=.064):return pt(x*s,y,d)
    for i in (-1,1):
        a=U+.035*i
        b=X+.028*i
        m.rod(point(a,Y,.023),point(a,Y,.08),.033,'323e4b',n=9)
        m.disc(point(a,Y,.083),(s*.17,.23,1),.02,'a5b1b8',n=6)
        for j in range(2):
            def loc(t):return point(a+(b-a)*t,Y+.693*t,.073)
            m.rod(loc(.5*j),loc(.5*j+.5),.01,'182029',n=6)
    m.rod(point(X-.047,Y+.693,.072),point(X+.057,Y+.693,.072),.015,INK,n=6)
    for j in range(5):
        def tip(i,d):return point(X-.042+.022*i,Y+.224+i*.178,d)
        m.rod(tip(j,.049),tip(j+1,.049),.013,'111b24',n=7)
        m.rod(tip(j,.066),tip(j+1,.066),.007,'515e69',n=5)
    m.disc(point(X,Y+.693,.089),(s*.19,.37,1),.012,'abb8bb',n=6)


def front(m,key,root,end):
    auto=key=='sh14'
    depths=[(r[0],r[2] if auto else r[1]) for r in PROFILE]
    k=.111 if auto else .151
    def pt(x,y,r=.012):
        return x,y,end-at(depths,y)-k*x*x+r
    window=(.561,2.438,.322,.812,.05) if auto else (.493,2.421,.568,.842,.057)
    wind=(.763,2.366,.74,.949,.071) if auto else (.722,2.334,.654,.978,.064)
    with _cutouts(m,root,window,wind):
        _bow(m,key,root,end,pt,auto)
    for s in (-1,1):
        _gasket(m,lambda x,y,d:pt(x*s,y,d),(0,0,1),wind)
        _wiper(m,s,pt,auto)
    _side_glass(m,root,window)
    _fitout(m,root,pt,desk(key)[0])
    m.box(-1.318,3.116,root,1.318,3.166,root+1.074,'b9c7ce','interior')
