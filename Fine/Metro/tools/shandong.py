"""Shandong metro cabs. Qingdao's swept gull and Jinan's lotus petal lights."""
from math import sin, cos, tau
from coaches import side, rounded
from jinji import glazed, oval, openings, samples, cab_base, cabin_trim, _DASH, _SEAL, _ALLOY

FROST='edf1f3'
BLUE='185995'
OCEAN='164579'
TANGERINE='f28735'
LILAC='a03f85'
WHITE='f6f5f2'
MASK='141b25'
RUBBER='0e151d'
DARK='28333e'
ALLOY='8e9caa'
CHROME='d2dce1'
LAMP='fff8e1'
LED='ef433c'
STEPS=(-1,1)

MODELS={
    'qd3':dict(city='青岛',line='3',model='SFM17',train='B',doors=4,
        head=20.145,mid=19.52,nose=2.71,
        bands=[(1.671,FROST),(1.771,TANGERINE),(1.805,FROST),(3.09,BLUE)],
        door='bands', accent='1263a2',seat='4486bc',number='0301',
        dest='青岛北站',start='青岛站',via=['人民会堂','中山公园','五四广场','江西路','错埠岭','李村'],
        consist='HMMMMT',
        sources=['https://www.dailyqd.com/channelzt/2014-10/14/content_144956.htm',
                 'https://www.china-emu.cn/Trains/UrbanRails/Model/M-194-T.html',
                 'https://news.qingdaonews.com/wap/2016-12/18/content_11872604.htm',
                 'https://zh.wikipedia.org/wiki/青岛地铁SFM17型电动车组'],
        note='海鸥展翼造型，深蓝窗带配橙色细线，第三轨供电。'),
    'jn1':dict(city='济南',line='1',model='R1 · B2',train='B',doors=4,
        head=20.145,mid=19.52,nose=2.76,
        bands=[(1.848,WHITE),(2.837,MASK),(2.894,WHITE),(3.044,LILAC),(3.09,WHITE)],
        door='bands', accent='a03f85',seat='a7699d',number='R0107',
        dest='方特',start='工研院',via=['创新谷','园博园','大学城','玉符河','王府庄','济南西站'],
        consist='HPPT',
        sources=['https://www.dailyqd.com/2018-05/30/content_430951.htm',
                 'https://www.china-emu.cn/Trains/UrbanRails/Model/M-796-T.html',
                 'https://jinan.dzwww.com/qcxw/201901/t20190106_16772561.htm',
                 'https://sd.dzwww.com/sdnews/201805/t20180518_17384351.htm'],
        note='“舞动青春”涂装，丁香紫飘带与荷瓣灯组，四辆编组。')
}

# Cross sections measured from the coupler plane. The middle of the screen is
# upright on the SFM17. The R1 carries its windscreen back into the roof crown.
Q_PROFILE=[(.91,.406),(1.034,.346),(1.205,.319),(1.50,.321),(1.78,.335),
           (2.04,.355),(2.53,.397),(2.98,.456),(3.09,.479),(3.175,.511),
           (3.322,.563),(3.454,.651),(3.54,.789),(3.582,.884),(3.608,1.041),(3.616,1.207)]
J_PROFILE=[(.91,.449),(.993,.397),(1.12,.343),(1.24,.313),(1.35,.323),
           (1.52,.362),(1.726,.36),(1.934,.376),(2.457,.442),(2.944,.548),(3.09,.596),
           (3.175,.636),(3.322,.717),(3.454,.823),(3.54,.944),(3.582,1.066),(3.608,1.222),(3.616,1.391)]
ROOF=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),(3.54,1.116),
      (3.582,.87),(3.608,.51),(3.616,0)]
WIDTHS=(0,.118,.225,.328,.424,.517,.6,.68,.744,.793,.83,.868,.895,.916,.935,.953,.968,.98,.989,.996,1.)

def desk(key):
    return (1.459 if key=='qd3' else 1.449,0.)

def interp(profile,y):
    for (h,d),(k,e) in zip(profile,profile[1:]):
        if y<=k:return d+(e-d)*(y-h)/(k-h)
    return profile[-1][1]

def shell(m,key,root,end):
    jin=key=='jn1'
    profile=list(samples(J_PROFILE if jin else Q_PROFILE))
    roof=list(samples(ROOF))
    paint=WHITE if jin else FROST
    def frontpt(x,y,delta=0):
        edge=abs(x)/1.42
        # Increase the return at the radiused corner, leaving a flat bearing
        # for the light clusters and a broad flat near the cab access door.
        return (x,y,end-interp(profile,y)-(.116 if jin else .074)*edge**2
                -(.363 if jin else .326)*edge**12+delta)
    last=None
    for y,offset in profile:
        width=1.42 if y<=3.09 else interp(roof,y)
        ring=[frontpt(w*width,y) for w in WIDTHS]+[(width,y,root)]
        if last:
            for s in STEPS:
                for j,(a,b,c,d) in enumerate(zip(last,last[1:],ring[1:],ring)):
                    m.face([(s*x,h,z) for x,h,z in (a,b,c,d)],paint,normal=(s*.19,.39,1))
        last=ring
    return frontpt

def apron(m,key,root,end):
    jin=key=='jn1'
    color=WHITE if jin else FROST
    m.box(-1.324,.74,root,1.324,.932,end-.64,'515b64')
    m.box(-1.39,.906,root,1.39,.938,end-.47,RUBBER)
    # Separate moulded skirts leave a clear coupling recess in the centre.
    for s in STEPS:
        prev=None
        for y,w,z,x in ([(.354,1.055,.747,.818),(.443,1.264,.675,.761),
                (.674,1.373,.519,.623),(.899,1.414,.452,.502)] if jin else
                [(.401,1.087,.775,.821),(.497,1.252,.693,.767),
                (.792,1.379,.466,.597),(.899,1.408,.408,.538)]):
            row=[(s*i,y,end-j) for i,j in ((x,z),(w*.853,z+.021),
                 (w*.958,z+.105),(w,z+.302),(w,z+.942))]+[(s*x,y,end-z-.942)]
            if prev:
                for a,b,c,d in zip(prev,prev[1:],row[1:],row):m.face([a,b,c,d],color,normal=(s,.09,1))
                m.face([prev[0],prev[-1],row[-1],row[0]],DARK,normal=(-s,0,0))
            else:m.face(row,'8d989f',normal=(0,-1,0))
            prev=row
        m.face(prev,DARK,normal=(0,1,0))
        m.box(s*1.283,.674,root,s*1.393,.896,end-1.081,'53606b')
        m.box(s*1.323,.878,root,s*1.413,.913,end-.715,'374350')
        m.box(s*.751,.864,end-.571,s*1.12,1.054,end-.281,RUBBER)
        m.box(s*.777,.875,end-.317,s*1.112,1.027,end-.235,'405160')
        for k in range(3):
            y=.878+.059*k
            m.box(s*.771,y,end-.266,s*1.118,y+.032,end-.198,'697b89')
        m.box(.372*s,.613,end-1.377,.618*s,.844,end-.556,DARK)
        m.rod((.431*s,.857,end-.677),(.206*s,.516,end-.268),.024,RUBBER,n=6)
        m.rod((.206*s,.516,end-.268),(.094*s,.584,end-.166),.024,RUBBER,n=6)
    m.rod((0,.719,end-1.39),(0,.719,end-.192),.106,DARK)
    m.rod((0,.719,end-.52),(0,.719,end-.387),.127,_ALLOY,n=14)
    for side in STEPS:
        for y in (.627,.745):m.disc((side*.196,y,end-.051),(0,0,1),.012,RUBBER,n=7)
        for j in range(4):
            m.box(side*.087+j*.021,.813,end-.154,side*.073+j*.021,.85,end-.146,DARK)
    m.box(-.201,.785,end-.327,.201,.881,end-.152,ALLOY)
    m.box(-.227,.573,end-.215,.223,.794,end-.085,'53606b')
    m.box(-.234,.603,end-.092,.234,.783,end-.053,ALLOY)
    m.rod((-.124,.688,end-.062),(-.124,.688,end-.016),.078,CHROME)
    m.disc((.117,.69,end-.047),(0,0,1),.072,DARK)
    m.box(-.028,.544,end-.086,.018,.618,end-.025,DARK)

def profile_lines(key):
    jin=key=="jn1"
    if jin:
        outline=[(1.413,.324),(1.437,.507),(1.501,.684),(1.613,.818),(1.744,.918),
                 (1.972,1.021),(2.411,1.13),(2.914,1.186),(3.10,1.178),(3.214,1.147),
                 (3.309,1.083),(3.365,.941),(3.407,.611),(3.423,.085)]
        glass=[(1.932,.308),(1.953,.649),(1.984,.869),(2.024,.927),(2.541,1.028),
               (2.944,1.072),(3.019,1.04),(3.056,.939),(3.071,.664),(3.082,.178)]
    else:
        outline=[(1.444,.737),(1.508,.813),(1.72,.881),(2.017,.962),(2.564,1.119),
                 (2.951,1.214),(3.098,1.235),(3.242,1.212),(3.328,1.148),(3.394,1.028),
                 (3.43,.797),(3.456,.253)]
        glass=[(1.971,.646),(1.991,.744),(2.023,.774),(2.415,.874),(2.829,.967),
               (2.907,.948),(2.945,.903),(2.966,.597),(2.976,.263)]
    return outline,glass

def crown(m,key,p):
    jin=key=='jn1'
    # Horizontal slices trace the panel and glass independently. The dark
    # surround widens sharply at the top of the Qingdao cab.
    def panel(rows,paint,offset):
        for s in STEPS:
            for (y,a),(h,b) in zip(rows,rows[1:]):
                m.face([p(s*a,y,-.002),p(s*b,h,-.002),p(s*b,h,offset),p(s*a,y,offset)],
                       RUBBER,normal=(s,0,0))
                for j in range(10):
                    m.face([p(s*w*k/10,g,offset) for w,k,g in ((a,j,y),(a,j+1,y),(b,j+1,h),(b,j,h))],
                           paint,normal=(s*.21,.15,1))
    outline,glass=profile_lines(key)
    panel([(y,w+.028) for y,w in outline],RUBBER,.026)
    panel(outline,MASK,.035)
    panel([(y,w+.026) for y,w in glass],RUBBER,.047)

    def panel_text(x,y,w,h,text,fg,bg,group='light',d=.059,font='bold'):
        m.label([p(x+u*w/2,y+v*h/2,d) for u,v in ((-1,1),(-1,-1),(1,-1),(1,1))],text,fg,bg,group,font)
    # Separate illuminated line number from the destination.
    v=MODELS[key]
    y=3.206 if jin else 3.182
    sign='101820'
    panel([(y-.122,.684),(y+.124,.684)],sign,.05)
    accent=v['accent']
    panel_text(-.488,y,.159,.181,v['line'],WHITE,accent)
    panel_text(.092,y,.493 if jin else .847,.169,v['dest'],'ffb478' if jin else 'ff614e',sign)
    if jin:
        panel_text(0,1.256,.573,.096,v['number'],'293844',WHITE,'body',.031,'din')
    else:
        panel_text(-.398,1.596,.396,.104,v['number'],CHROME,MASK,'body',.065,'din')
def blades(m,key,p):
    jin=key=='jn1'
    # Hinged wiper and a second low-profile arm.
    for s in ([1] if jin else STEPS):
        for i in (0,.051):
            a=p(s*(.024+i if jin else .369+i),1.815,.092)
            b=p(s*(.509+i if jin else .644+i),2.416,.092)
            m.disc(a,(0,0,1),.026,ALLOY,n=8)
            m.rod(a,b,.012,RUBBER,n=7)
            m.rod(p(s*(.024+i if jin else .369+i),1.815,.034),a,.018,_ALLOY,n=8)
        m.rod(a,p(s*(.075 if jin else .420),1.815,.108),.024,ALLOY,n=8)
        pivot=p(s*(.539 if jin else .666),2.417,.129)
        m.rod(b,pivot,.019,DARK,n=7)
        m.disc(pivot,(0,0,1),.013,ALLOY,n=8)
        for j in (.19,.79):
            edge=p(s*((.489 if jin else .594)+j*(.097 if jin else .14)),2.044+j*.713,.103)
            m.rod(pivot,edge,.01,DARK,n=6)
        m.rod(p(s*(.489 if jin else .594),2.044,.103),
              p(s*(.586 if jin else .734),2.757,.103),.015,_SEAL,n=7)

def optics(m,key,p):
    jin=key=='jn1'
    def continuous(s,rows,color,depth):
        for (x,a,b),(X,A,B) in zip(rows,rows[1:]):
            m.face([p(s*x,a,depth),p(s*X,A,depth),p(s*X,B,depth),p(s*x,b,depth)],
                    color,normal=(s*.31,0,1))
    if not jin:
        # Broad ocean blue cheek with swept-up outer end.
        for s in STEPS:
            continuous(s,[(0,1.046,1.477),(.41,1.063,1.479),(.75,1.091,1.505),
                          (.936,1.137,1.562),(1.09,1.175,1.634),(1.207,1.228,1.706),
                          (1.281,1.332,1.769),(1.313,1.536,1.783)],BLUE,.044)
            continuous(s,[(0,1.027,1.059),(.542,1.049,1.080),(.87,1.087,1.124),
                          (1.186,1.171,1.218),(1.262,1.234,1.293)],OCEAN,.052)
            continuous(s,[(0,1.239,1.308),(.05,1.272,1.339),(.13,1.32,1.358),(.19,1.337,1.342)],WHITE,.066)
        # Round split wave emblem and crest.
        m.disc(p(0,1.254,.068),(0,0,1),.138,WHITE,n=20)
        m.disc(p(0,1.263,.072),(0,0,1),.116,BLUE,n=20)
        for s in STEPS:
            continuous(s,[(0,1.259,1.306),(.042,1.276,1.313),(.108,1.299,1.306)],WHITE,.076)
            continuous(s,[(0,1.184,1.232),(.051,1.203,1.247),(.099,1.234,1.262)],WHITE,.076)
    else:
        # A small seal inspired by the strokes of 泉.
        def glyph(path):
            for (x,y),(u,v) in zip(path,path[1:]):
                m.rod(p(x,y,.056),p(u,v,.056),.012,'1476a0',n=5)
        glyph([(0,1.644),(0,1.526)])
        for s in STEPS:
            glyph([(s*.11,1.483),(s*.144,1.503),(s*.144,1.724),
                   (s*.119,1.752),(0,1.752)])
            glyph([(s*.091,1.515),(s*.071,1.544),(s*.092,1.632),
                   (s*.072,1.689),(s*.029,1.714),(0,1.714)])
            glyph([(0,1.526),(s*.029,1.499)])
        glyph([(-.034,1.648),(.034,1.648)])
    for s in STEPS:
        def bezel(outline,x,y,scale,col,offset):
            pts=[p(s*(x+u*scale),y+v*scale,offset) for u,v in outline]
            center=p(s*x,y,offset)
            for j,a in enumerate(pts):
                m.face([center,a,pts[j-1]],col,normal=(s*.4,0,1))
        def lamp(x,y,r,red=False):
            # An enclosed housing keeps the lenses abutted to the curved cheek.
            m.rod(p(s*x-.014*s,y,.053),p(s*x,y,.109),1.089*r,'4c5963@metal',n=16)
            for d,radius,c,group in [(0,1.12,DARK,'body'),(.004,1.,ALLOY,'body'),
                    (.009,.87,CHROME,'body'),(.014,.707,'371a22' if red else '434c52','body'),
                    (.019,.56,LED if red else LAMP,'taillight' if red else 'headlight')]:
                pt=p(s*x,y,.109+d)
                m.disc(pt,(s*.38,0,1),radius*r,c,group,16)
            # Convex lens outer edge and retainer clips.
            m.disc(p(s*x,y,.137),(s*.38,0,1),.815*r,'9ac7ea38','glass',n=16)
            for i in range(4):
                a=tau*(i+.5)/4
                m.disc(p(s*(x+.86*r*cos(a)),y+.86*r*sin(a),.134),(s*.38,0,1),.0054,'e5f1f7',n=6)
        if jin:
            # Teardrop-shaped lotus petal with tail unit above projector.
            path=[(-.181,-.151),(-.151,-.229),(-.086,-.275),(.018,-.283),
                  (.108,-.245),(.172,-.157),(.189,-.046),(.183,.119),(.144,.278),
                  (.091,.351),(.038,.324),(-.074,.202),(-.167,.029)]
            for scale,c,d in [(1.19,'e4e4e2',.047),(1.081,ALLOY,.065),(.989,RUBBER,.081),(.871,CHROME,.094)]:
                bezel(path,1.056,1.512,scale,c,d)
            lamp(1.025,1.391,.127)
            lamp(1.106,1.598,.094,True)
        else:
            path=[(-.289,-.023),(-.188,-.112),(.079,-.137),(.23,-.101),
                  (.267,-.056),(.235,.093),(.179,.145),(-.014,.14),(-.175,.086)]
            for scale,c,d in [(1.09,OCEAN,.049),(.986,ALLOY,.067),(.927,MASK,.087)]:
                bezel(path,1.032,1.362,scale,c,d)
            lamp(1.13,1.38,.107)
            lamp(.953,1.355,.071,True)
            m.disc(p(.827*s,1.351,.113),(s*.1,0,1),.029,CHROME,n=8)

def access(m,key,s,root,end):
    jin=key=='jn1'
    # Offsets measured forward from the saloon bulkhead.
    def poly(points,c,x=1.425):
        m.face([(s*x,y,root+u) for u,y in points],c,normal=(s,0,0))
    def mark(a,b,y,Y,c,x=1.425):
        poly([(a,y),(a,Y),(b,Y),(b,y)],c,x)
    def strip(rows,c,x):
        for (a,l,h),(b,L,H) in zip(rows,rows[1:]):
            poly([(a,l),(b,L),(b,H),(a,h)],c,x)
    if jin:
        strip([(0,1.848,2.837),(.965,1.848,2.837),(1.22,1.875,2.792),(1.399,1.908,2.673),
               (1.594,1.922,2.49),(1.729,1.92,2.248),(1.866,1.901,1.933)],MASK,1.422)
        strip([(0,2.894,3.044),(.903,2.894,3.044),(1.176,2.857,2.99),(1.384,2.756,2.867),
               (1.549,2.596,2.707),(1.713,2.425,2.487),(1.859,2.126,2.132)],LILAC,1.422)
    else:
        strip([(0,1.805,3.09),(1.295,1.805,3.09),(1.481,1.848,3.09),
               (1.642,2.017,3.062),(1.739,2.347,2.917),(1.806,2.507,2.553)],BLUE,1.422)
        strip([(0,1.671,1.771),(1.245,1.671,1.771),(1.486,1.728,1.802),
               (1.667,1.88,1.929),(1.754,2.073,2.087)],TANGERINE,1.422)
        strip([(1.002,1.967,2.871),(1.256,1.967,2.862),(1.46,2.012,2.768),
               (1.558,2.084,2.684),(1.582,2.207,2.641)],OCEAN,1.427)
        strip([(1.062,2.015,2.797),(1.237,2.015,2.797),(1.399,2.052,2.718),
               (1.486,2.116,2.65),(1.519,2.204,2.602)],RUBBER,1.429)
        strip([(1.091,2.054,2.751),(1.241,2.054,2.751),(1.375,2.089,2.683),
               (1.441,2.136,2.617),(1.472,2.218,2.577)],'28455b',1.432)
    # Driver's service leaf, glazed run-channel and threshold.
    b=.587
    for u in (-.418,.418):mark(b+u-.007,b+u+.007,1.011,3.051,'4b5663',1.427)
    for y in (1.011,3.051):mark(b-.418,b+.418,y-.008,y+.008,'5b6a78',1.427)
    for j,(w,h,c) in enumerate([(.696,.892,RUBBER),(.621,.817,ALLOY),(.594,.791,'233a4a')]):
        poly(rounded(b,2.365,w,h,.057),c,1.429+.003*j)
    m.box(s*1.417,1.429,root+.238,s*1.438,1.597,root+.299,'43505c')
    m.rod((s*1.449,1.508,root+.26),(s*1.449,1.508,root+.412),.012,CHROME,n=5)
    m.box(1.394*s,.854,root+.149,1.46*s,.923,root+1.024,ALLOY)
    for d in [1.168,1.256]:
        m.disc((s*1.426,1.186,root+d),(s,0,0),.017,DARK,n=6)
    m.disc((s*1.429,2.975,root+.081),(s,0,0),.046,'d9a342',n=8)

def front(m,key,root,end):
    jin=key=='jn1'
    glass=profile_lines(key)[1]
    window=[(y,-x,x) for y,x in glass]
    sides=[oval(root+.587,2.365,.572,.774,.056)]
    if not jin:
        # Short fixed observation light outboard of the sliding service glass.
        sides.append([(y,root+1.096,root+x) for y,x in
                      [(2.059,1.228),(2.104,1.371),(2.153,1.432),(2.228,1.46),
                       (2.57,1.46),(2.658,1.422),(2.723,1.308),(2.747,1.236)]])
    service=root+(1.503 if jin else 1.697)
    with openings(m,[window],sides):
        p=shell(m,key,root,end)
        crown(m,key,p)
        for s in STEPS:access(m,key,s,root,end)
        cabin_trim(m,root,service,sides,.826,MODELS[key]['accent'])
        # An inner carbon-grey reveal follows the exact windscreen rake.
        for i in range(13):
            l=-1.31+i*2.62/13
            r=l+2.62/13
            for y,Y,c in [(1.006,1.801,'47525f'),(1.801,1.916,'202a35'),(1.916,2.542,'293441'),(2.542,3.046,'293441'),(3.046,3.14,'3c4855')]:
                m.face([p(l,y,-.053),p(r,y,-.053),p(r,Y,-.053),p(l,Y,-.053)],c,'interior',(0,0,-1))
        for s in STEPS:
            for y,Y in ((1.006,1.831),(1.831,2.95),(2.95,3.14)):
                m.face([(s*1.333,y,service),(s*1.333,Y,service),p(s*1.31,Y,-.076),p(s*1.31,y,-.076)],
                       '3a4853','interior',(-s,0,-.2))
        m.box(-1.232,3.112,service,1.232,3.162,end-.863,'b2b8c0','interior')
        # Upper roller sunshade in the recessed cassette.
        m.rod((-1.021,3.089,end-.946),(1.021,3.089,end-.946),.029,'394451','interior',10)
        for s in STEPS:
            m.box(s*.961,3.051,end-1.001,s*1.024,3.121,end-.903,'5c6871','interior')
    glazed(m,window,lambda x,y,d:p(x,y,.046+d),(0,0,1),14,shade='203e5664' if jin else '21436063')
    for s in STEPS:
        for side in sides:
            glazed(m,side,lambda a,b,d:(s*(1.426+d),b,a),(s,0,0),1,True)
        m.box(s*1.323,1.973,root+.56,s*1.445,2.761,root+.578,RUBBER)
    # Gently rising padded cowl with demister grilles at the glass.
    d,_=desk(key)
    cab_base(m,root+d,end)
    blades(m,key,p)
    for i in range(13):
        l=-.931+i*1.862/13
        r=l+1.862/13
        m.face([(l,1.735,root+d+.243),(r,1.735,root+d+.243),p(r,1.879,-.061),p(l,1.879,-.061)],
               _DASH,'interior',(0,1,0))
    for s in STEPS:
        for j in range(3):
            y=1.844+j*.008
            m.rod(p(s*.274,y,-.147+j*.022),p(s*.684,y,-.147+j*.022),.0055,RUBBER,'interior',5)
    apron(m,key,root,end)
    optics(m,key,p)
