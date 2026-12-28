"""Fujian. Tangshan-family six-car sets with independent banyan and egret faces.

All surfaces use block units. The saloon, doors, end partitions and running
gear belong to the pack builder. Nose dimensions are adapted to MTR clearance.
"""
from math import sin, cos, pi
from coaches import side
from zhongyuan import Canopy,_side_pane,_fair

PORCELAIN='eef1ef'
SCARLET='d62430'
TANGERINE='ed652a'
SILK='f3f5f4'
BAND='212933'
BLACK='10171e'
GRAPHITE='394450'
ALLUMINIUM='bdc7ce'
GLAZING='283d4a'
SKY='384e5c'

MODELS={
    'fz1':dict(city='福州',line='1',model='唐车 B2 型',train='B',doors=4,
        head=20.28,mid=19.52,nose=2.60,
        bands=[(1.306,PORCELAIN),(1.434,SCARLET),(3.09,PORCELAIN)],
        door='bands',accent=SCARLET,seat='679ebd',number='0116',
        dest='三江口',start='象峰',via=['福州火车站','东街口','南门兜','三叉街','福州火车南站'],
        consist='HPMMPT',sources=[
        'https://crrcgc.cc/crrcgc/2015-04/22/article_96861F405E3746EA87616C22C44D8BFC.html',
        'https://www.fx361.com/page/2016/0202/16939016.shtml',
        'https://www.china-emu.cn/UrbanRails/Line/350101/',
        'https://www.trainnets.com/archives/34502'],
        note='红色新月与绿色榕树组成笑脸，车侧的红色波纹取意闽江。'),
    'xm1':dict(city='厦门',line='1',model='唐山 B 型',train='B',doors=4,
        head=20.30,mid=19.52,nose=2.71,
        bands=[(1.415,SILK),(1.524,TANGERINE),(1.808,SILK),(2.888,BAND),(3.09,SILK)],
        door='bands',accent=TANGERINE,seat='dd8256',number='0118',
        dest='镇海路',start='岩内',via=['厦门北站','园博苑','集美学村','高崎','吕厝','中山公园'],
        consist='HPMMPT',sources=[
        'https://www.trainnets.com/archives/34489',
        'https://www.china-emu.cn/Trains/UrbanRails/Model/M-621-T.html',
        'https://www.china-emu.cn/UrbanRails/Line/350201/',
        'https://www.chinametro.net/index.php?aid=41325&id=539&m=newscon'],
        note='前脸以白鹭展翅为原型，双翼灯组汇向正中的弧形尖角。')
}


def decorate(m,key,s,lo,hi,cab):
    if key!='fz1' or hi-lo<.32: return
    # Keep the ribbon continuous at moving door seams.
    def at(t,v,h):
        a=sin(t*pi*2*s)*.177*sin(pi*t)
        return (1.425*s,1.370+a+v*(.064+.031*sin(pi*t))+h,lo+(hi-lo)*t)
    m.face(side(s,(lo+hi)/2,1.368,hi-lo,.165,1.422),PORCELAIN,normal=(s,0,0))
    for j in range(16):
        a=j/16
        b=(j+1)/16
        m.face([at(a,-1,0),at(a,1,0),at(b,1,0),at(b,-1,0)],SCARLET,normal=(s,0,0))


def _shell(m,root,end,fz,p):
    # The straight body flows around the two different windscreens. A pair of
    # longitudinal creases on the egret leaves the centre section proud.
    white=PORCELAIN if fz else SILK
    profile=[(.365,1.074),(.413,1.245),(.537,1.35),(.720,1.406),(.91,1.42),
             (1.12,1.42),(1.45,1.42),(1.80,1.42),(2.23,1.42),(2.65,1.42),
             (3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
             (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
    profile=list(_fair(profile,.194))
    def row(y,w,s):
        pts=[]
        cap=min(w*.962,1.23)
        for j in range(15):
            pts.append(p(cap*s*j/14,y))
        a=pts[-1][2]
        drop=(.35 if fz else .28)*min(1,w*1.6)
        for r,t in [(.226,.024),(.43,.09),(.628,.192),(.78,.34),(.886,.513),(.94,.66),(.987,.84),(1,1)]:
            pts.append((s*(cap+(w-cap)*r),y,a-t*drop))
        # Cut away the skirt by the leading axle.
        pts.append((s*w,y,max(root,end-1.61) if y<.91 else root))
        return pts
    for s in [-1,1]:
        last=row(*profile[0],s)
        for y,w in profile[1:]:
            current=row(y,w,s)
            for i,(a,b,c,d) in enumerate(zip(last,last[1:],current[1:],current)):
                shade=white
                if not fz and i==17: shade='dee5e9'
                if y<=.413: shade='7d868b'
                if y>3.54 and i==22: shade='cbd2d4'
                m.face([a,b,c,d],shade,normal=(s*.36,0,1) if i<22 else (s,.08,0))
            last=current
    m.box(-1.188,.493,end-1.576,1.188,.762,end-.55,'2f363e')
    m.box(-1.206,.758,root,1.206,.912,end-.874,'353b40')
    # Dark lower recess and visible automatic coupler with guide cone.
    m.box(-.294,.473,end-.42,.294,.839,end-.127,'282d33')
    m.box(-.237,.499,end-.139,.237,.798,end-.107,'7f8991')
    m.box(-.211,.534,end-.112,.211,.774,end-.095,'444c52')
    m.rod((-.094,.646,end-.119),(-.094,.646,end-.017),.069,'a8b3b7',n=10)
    m.disc((.086,.646,end-.093),(0,0,1),.09,'0e1218',n=12)
    for s in (-1,1):
        m.box(s*.259,.471,end-.191,s*.315,.833,end-.136,'414950')
        for y in (.535,.751):
            m.disc((s*.21,y,end-.093),(0,0,1),.019,ALLUMINIUM,n=6)
        m.box(s*1.263,.644,end-1.73,s*1.367,.911,end-1.57,GRAPHITE)


def _side(m,root,end,fz):
    def sign(s):
        # Small M mark on Xiamen crew doors.
        start=root+.48
        for t in [-1,1]:
            for points,color in [
                    ([(0,-.05),(.117,.076),(.117,.13),(0,.008)],'eb3129'),
                    ([(.10,-.14),(.17,-.14),(.17,.14),(.108,.14),(.108,-.115)],SILK),
                    ([(0,.015),(.12,.14),(.13,.08),(0,-.05)],SILK)]:
                m.face([(s*1.445,2.349+y,start+t*z) for z,y in points],
                       color,normal=(s,0,0))
    for s in (-1,1):
        def plate(points,c,x=1.423):
            m.face([(s*x,y,root+z) for z,y in points],c,normal=(s,0,0))
        def box(z,y,Z,Y,c,x=1.425):
            plate([(z,y),(z,Y),(Z,Y),(Z,y)],c,x)
        # Side emergency driver door with a narrow fixed cab light.
        if not fz:
            plate([(0,1.808),(0,2.888),(1.48,2.888),(1.58,2.833),(1.68,1.881),(1.63,1.808)],BAND)
            box(0,1.415,1.676,1.524,TANGERINE,1.422)
        else:
            for j in range(8):
                t=j/8
                k=(j+1)/8
                f=lambda a,b:(1.49*a,1.37+.135*sin(pi*a)+b*(1-a**3))
                plate([f(t,.064),f(k,.064),f(k,-.064),f(t,-.064)],SCARLET)
        # Recessed frame around a crew access panel.
        for z in (.111,.867):
            box(z,1.046,z+.014,2.981,'515b60',1.429)
        for y in (1.044,2.967): box(.111,y,.881,y+.013,'596066',1.429)
        for z0,z1 in ((.19,.80),(.941,1.545)):
            fixed=z0>.90
            for j,col in enumerate((BLACK,GLAZING)):
                d=.028*j
                low=1.893+d
                high=2.825-d
                a=z0+d
                b=z1-d
                c=b-(.102 if fixed else 0)
                plate([(a,low+.043),(a,high-.049),(a+.043,high),(c-.048,high),
                       (c,high-.041),(b,low+.038),(b-.041,low),(a+.052,low)],col,1.431+j*.003)
            if fixed:
                box(.993,1.916,1.008,2.801,'78868e',1.438)
        if not fz: sign(s)
        else:
            m.label(side(s,root+.509,1.17,.437,.124,1.439),'0116','344450',PORCELAIN,font='din')
        box(.643,1.61,.822,1.694,'6c7a83',1.435)
        box(.652,1.62,.812,1.68,'273440',1.437)
        m.box(s*1.429,1.647,root+.694,s*1.46,1.676,root+.805,ALLUMINIUM)
        m.box(s*1.341,.87,root+.115,s*1.452,.915,root+.891,'909ca3')
        for yy in (1.19,2.931):
            m.box(s*1.434,yy,root+.122,s*1.445,yy+.043,root+.18,ALLUMINIUM)
        m.box(s*1.42,2.973,root+.314,s*1.442,3.013,root+.568,'7f8b96')


def desk(key):
    return (1.341 if key=='fz1' else 1.384,0.)

def front(m,key,root,end):
    fz=key=='fz1'
    # Developing the coloured panels directly on the cab skin keeps all waist
    # joints and glazing concentric, including the swept V below Xiamen glass.
    def p(x,y,h=0):
        relief=.046*(x*x)+.021*(x**4) if fz else .058*x*x+.009*x**4
        inset=(.142 if fz else .168)*max(0,y-1.60)
        inset+=.13*max(0,1.22-y)**2+.22*max(0,y-3.0)**2
        return (x,y,end-(.275 if fz else .296)-relief-inset+h)
    def patch(pts,col,h=.014,g='body'):
        m.face([p(x,y,h) for x,y in pts],col,g,normal=(0,0,1))
    def sweep(rows,col,h=.011,n=12):
        with canopy.trim(m):
            tile(rows,col,h,n)
    def tile(rows,col,h,n):
        for (y0,w0),(y1,w1) in zip(rows,rows[1:]):
            for i in range(-n,n):
                patch([(w0*i/n,y0),(w0*(i+1)/n,y0),
                       (w1*(i+1)/n,y1),(w1*i/n,y1)],col,h)
    def stroke(points,col,thick,h=.042,g='body'):
        vv=[p(x,y,h) for x,y in points]
        for a,b in zip(vv,vv[1:]):m.rod(a,b,thick,col,g,n=6)
    def ellipse(s,x,y,rx,ry,col,h,g='body',n=12):
        patch([(s*(x+rx*cos(i*2*pi/n)),y+ry*sin(i*2*pi/n)) for i in range(n)],col,h,g)
    def label(x,y,w,h,text,fg,bg=BLACK,g='light',font='bold'):
        m.label([p(x+a*w/2,y+b*h/2,.056) for a,b in [(-1,1),(-1,-1),(1,-1),(1,1)]],
                text,fg,bg,g,font)
    if fz:
        glass=[(1.809,.266),(1.83,.695),(1.87,.847),(1.938,.93),(2.16,.916),
               (2.806,.853),(2.873,.799),(2.886,.666)]
    else:
        glass=[(1.643,.14),(1.67,.463),(1.746,.866),(1.809,.981),
               (1.882,.990),(2.773,.901),(2.851,.859),(2.88,.805)]
    canopy=Canopy(root,list(_fair(glass,.198)),[_side_pane(.5,.503,2.36,.835),_side_pane(1.243,.482,2.36,.824,.055,.094)])
    with canopy.trim(m):
        _shell(m,root,end,fz,p)
        _side(m,root,end,fz)
    canopy.line_cabin(m,p,desk(key)[0])
    if fz:
        # A continuous red outline around the pear-shaped black mask.
        outer=[(.392,.468),(.459,.806),(.544,.99),(.689,1.129),(.831,1.193),
               (1.007,1.218),(1.239,1.215),(1.528,1.186),(1.837,1.112),
               (2.12,1.054),(2.88,1.006),(3.163,.962),(3.309,.904),
               (3.427,.794),(3.495,.619),(3.540,.421),(3.562,.055)]
        sweep(outer,SCARLET)
        sweep([(y+.042 if y<.48 else y-.03 if y>3.4 else y,w-.046)
               for y,w in outer],BLACK,.023)
    else:
        # Xiamen has an angular shield rising to a pair of long, white brows.
        crest=[(1.014,.078),(1.048,.238),(1.307,.944),(1.387,1.071),
               (1.489,1.147),(1.61,1.171),(1.817,1.173),(2.829,1.126),
               (3.134,1.108),(3.322,1.068),(3.454,1.008),(3.524,.976),
               (3.567,.760),(3.594,.564),(3.608,.276)]
        sweep(crest,'3d4249')
        sweep([(y+.04 if y<1.76 else y,w-.038) for y,w in crest],BAND,.019)
        def angle(u):
            return 1.172+.372*abs(u)**1.58
        for s in (-1,1):
            for j in range(12):
                a,b=j/12,(j+1)/12
                def edge(t,k):return s*1.10*t,angle(t)+k
                patch([edge(a,-.093),edge(a,-.018),edge(b,-.018),edge(b,-.093)],SILK,.032)
                if j>=7:
                    patch([edge(a+.006,-.077),edge(a+.006,-.031),edge(b-.005,-.031),
                           edge(b-.005,-.077)],'777f88',.039)
                    for t in [a+.024,a+.061]:
                        ellipse(s,t*1.10,angle(t)-.051,.016,.017,'263342',.048,n=9)
                        ellipse(s,t*1.10,angle(t)-.051,.011,.012,'fff9df',.054,'headlight',10)
            trim=[(1.10,1.451),(1.122,1.517),(1.144,1.61),(1.147,1.832),
                  (1.089,2.898),(1.067,3.137),(1.048,3.182)]
            for (x,y),(u,v) in zip(trim,trim[1:]):
                patch([(s*x,y),(s*u,v),(s*(u-.052),v+.023),(s*(x-.052),y+.023)],SILK,.033)
            ellipse(s,1.087,1.506,.017,.023,'712825',.037)
            ellipse(s,1.087,1.506,.013,.02,'ff6441',.043,'taillight')
            # Inset M-shaped badge.
            patch([(s*x,y) for x,y in [(.001,1.275),(.159,1.402),(.159,1.295),(.002,1.176)]],'db3128',.041)
            patch([(s*x,y) for x,y in [(.105,1.212),(.166,1.229),(.166,1.421),(.105,1.412)]],SILK,.051)
            patch([(s*x,y) for x,y in [(.002,1.346),(.106,1.412),(.157,1.394),(0,1.274)]],SILK,.048)
        sweep([(.424,.613),(.486,.828),(.624,.988),(.767,1.061),(.831,1.023),
               (.852,.617),(.783,.251),(.770,.091)],BLACK,.013)
    # Recessed glazing, pale sunstrip, front binnacle and an amber destination.
    sweep([(y-.045 if y<2 else y+.039,w+.035) for y,w in glass],'080f16',.031)
    canopy.screen(m,p,.041)
    panel=3.114 if fz else 3.112
    sweep([(panel-.13,.47),(panel-.095,.542),(panel+.089,.542),(panel+.13,.484)],BLACK,.036,6)
    label(-.361,panel,.14,.153,'1','ffe6a1',SCARLET if fz else 'cf4f1d',font='din')
    label(.113,panel,.557,.177,MODELS[key]['dest'],'ffc066')
    if fz:
        # Two round optics on each side of the new moon.
        for s in (-1,1):
            def eye(pts,c,h):
                patch([(x*s,y) for x,y in pts],c,h)
            eye([(.506,1.275),(.567,1.469),(1.062,1.64),(1.115,1.327),
                 (1.083,1.28)],'ad2330',.038)
            eye([(.547,1.296),(.602,1.46),(1.045,1.595),(1.086,1.311)],'73808a',.047)
            for x,y,r in [(.741,1.402,.079),(.949,1.435,.114)]:
                prev=None
                for k,t,col in [(1.,.053,'1c2831'),(.943,.064,'232d39'),(.833,.070,'cdd2d9'),(.657,.067,'334759')]:
                    ring=[p(s*(x+r*k*cos(j*pi/10)),y+r*k*sin(j*pi/10),t) for j in range(20)]
                    if prev:
                        for j in range(20):m.face([prev[j-1],prev[j],ring[j],ring[j-1]],col,normal=(0,0,1))
                    prev=ring
                ellipse(s,x,y,r*.671,r*.671,'35414d',.066,n=20)
                ellipse(s,x,y,r*.613,r*.613,'fff9db',.073,'headlight',20)
            ellipse(s,.604,1.355,.035,.035,'6c2628',.059)
            ellipse(s,.604,1.355,.029,.027,'ff3c3e',.067,'taillight')
            for j in range(8):
                a=j/8
                b=(j+1)/8
                def moon(t,k):return (.522*t,1.052+.196*t*t-k*(1-t*t))
                eye([moon(a,.089),moon(a,0),moon(b,0),moon(b,.089)],SCARLET,.046)
            # Green banyan. Lobes surround a split stem.
            leaf=[(.01,1.414),(.06,1.401),(.129,1.336),(.135,1.301),
                  (.11,1.274),(.071,1.28),(.056,1.30),(.056,1.34)]
            stroke([(s*x,y) for x,y in leaf],'169359',.014,.045)
            stroke([(s*.018,1.248),(s*.018,1.363)],'19965c',.012,.045)
        sweep([(.369,.515),(.812,.516),(.872,.483)],'151b21',.034,6)
    # Two banks of anti-climber ribs.
    for s in (-1,1):
        x0,x1,y0=(.605,1.063,.823) if fz else (.691,1.108,.742)
        patch([(s*x,y) for x,y in [(x0,y0),(x1,y0),(x1,y0+.179),(x0,y0+.179)]],BLACK,.044)
        for j in range(4):
            y=y0+.047*j
            patch([(s*x,y+d) for x,d in [(x0,.005),(x1,.005),(x1,.023),(x0,.023)]],GRAPHITE,.052)
        m.rod((s*.24,.596,end-.226),(s*.416,.506,end-.163),.033,'12191d',n=7)
    # Pantograph wiper at the lower edge of the front glazing.
    s=-1 if fz else 1
    py=1.611 if fz else 1.417
    for offset in (0,.061):
        stroke([(s*(.02+offset),py),(s*(.386+offset),1.99),(s*(.47+offset),2.233)],'101719',.011,.079)
        ellipse(s,.02+offset,py,.028,.028,'69757d',.092)
    stroke([(s*.426,1.928),(s*.529,2.547)],'0b1115',.019,.096)
    stroke([(s*.44,1.928),(s*.543,2.547)],'596676',.007,.111)
    for x,y,r in [(.02,py,.026),(.081,py,.026),(.47,2.233,.037)]:
        ellipse(s,x,y,r,r,'14212e',.117)
        ellipse(s,x,y,.47*r,.47*r,'81929f',.122)
