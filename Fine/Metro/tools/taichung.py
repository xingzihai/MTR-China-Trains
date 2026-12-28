"""Kawasaki DM pair. Swept bud nose, frameless panorama screen and brushed body."""
from math import sin, cos, exp, pi, sqrt
from coaches import W, side, stripe, softcorners

SIL='bec9cc'
JAD='009b7c'
MINT='90cc63'
ICE='f1f3ee'
B='11212d'
INK='152735'
I='interior'
MODELS={
    'tcgreen':dict(city='台中',line='绿',model='川崎 DM1＋DM2',train='捷运',doors=5,head=22.17,mid=22.17,
        nose=2.42,doorwidth=1.36,pitch=4.06,wheelbase=14.7,consist='HT',auto=True,
        bands=[(1.38,SIL),(1.413,JAD),(1.58,MINT),(1.648,JAD),(2.87,'243139'),(3.042,SIL),(3.09,MINT)],
        door='bands',accent='009a71',seat='6bcaae',number='06',dest='高鐵臺中站',start='北屯總站',
        via=['松竹','文心崇德','市政府','文心森林公園','大慶','烏日'],
        note='新芽绽放 · 双节自动列车，带贯通道和前窗应急驾驶台',
        sources=['https://www.tmrt.com.tw/metro-status/train-info','https://www.tmrt.com.tw/about',
                 'https://www.taichung.gov.tw/8868/8872/9962/990654','https://www.news.taichung.gov.tw/514999/post'])
}
def desk(key):return 1.0,0.

def decorate(m,key,s,a,b,cab):
    for y in (1.026,1.067,1.108):
        stripe(m,s,a+.05,b-.05,y,y+.017,'a0abaf',1.424)
    if a<0<b:
        m.label(side(s,(a+b)*.5,1.243,1.07,.158,1.429),'臺中捷運  TMRT','106a5d',SIL)
    else:
        for j in range(4):
            stripe(m,s,a+.088+j*.058,a+.11+j*.058,1.736,1.771,'92a9b7',1.425)

def front(m,key,root,end):
    # Curvature is continuous through the FRP sides, glass and their seals.
    def surface(theta,y,zoff=0.):
        q=abs(sin(theta))
        rx=(1.42-.105*(max(y-3.07,0)/.55)**1.65-.089*max(1.15-y,0)-.147*max(y-3.34,0))
        tip=end-.067-.124*(y-1.51)**2-.147*max(y-2.95,0)**1.31
        return (rx*sin(theta)+zoff*sin(theta),y,root+(tip-root)*(cos(theta)**.69)+zoff*cos(theta))
    # Parametric shell over the leading quarter-ellipses, with true glass inlays.
    ys=[.56,.66,.78,.947,1.086,1.215,1.40,1.607,1.726,1.85,2.045,2.28,2.55,2.76,2.963,3.107,3.244,3.369,3.47,3.542,3.598]
    shoulder=[.94,.986,1.02,1.056,1.065,1.084,1.067,1.025,.971,.973,1.003,1.033,1.037,1.036,1.022,.99,.945,.872,.763,.625,.435]
    def angles(j):
        y=ys[j]
        if j<9: glass=.55 if j<5 else .44+.062*(j-5)
        else:glass=[.763,.873,.901,.902,.909,.873,.777,.692,.57,.422,.323,.214][j-9]
        a=shoulder[j]
        return ([glass*i/11 for i in range(12)]+[glass+.022,(glass+a+.022)/2,a,a+.034]+[a+.034+(pi/2-a-.034)*i/8 for i in range(1,9)])
    for s in (-1,1):
        for j,(v,u) in enumerate(zip(ys,ys[1:])):
            aa,bb=angles(j),angles(j+1)
            for i in range(1,len(aa)):
                def panel(d):return [surface(s*t,y,d) for t,y in ((aa[i-1],v),(aa[i],v),(bb[i],u),(bb[i-1],u))]
                k=(aa[i]+aa[i-1])/2
                norm=(s*sin(k),.27*(v-1.37),cos(k))
                glass=(9<=j<15 and i<=11)
                if glass:c='15344598'
                elif j<2:c='29353f'
                elif j==2:c=INK
                elif j==3:c=JAD
                elif j==4:c=MINT
                elif i==14:c=JAD
                elif i==15:c=MINT
                elif i<14 and j>=8 and j<=17:c=B
                elif i>=21 and j>8 and j<15:c='2044528a'
                elif j>=18:c=JAD if i>=15 else ICE
                else:c=ICE
                luminous=glass or len(c)==8
                m.face(panel(0),c,'glass' if luminous else 'body',norm)
                m.face(panel(-.031),'dae7f024' if luminous else ('293e45' if i<=13 else 'd5dcdd'),
                       'glass' if luminous else I,tuple(-n for n in norm))
        # Cup-shaped corner lenses and three staggered diode blocks per lamp.
        def bezel(t,y,w,h,r,c,dist,g='body'):
            pts=[surface(s*a,Y,dist) for a,Y in softcorners(t,y,w,h,r)]
            m.face(pts,c,g,(s*sin(t),.085,cos(t)))
        bezel(.768,1.435,.386,.428,.127,B,.012)
        bezel(.768,1.435,.334,.353,.124,'748d94',.023)
        bezel(.759,1.458,.306,.303,.116,'273648',.031)
        for k in range(3):
            bezel(.666+k*.082,1.484+.018*k,.065,.116,.03,'c2dbd6',.046)
            bezel(.666+k*.082,1.484+.018*k,.049,.089,.017,'fffde8',.052,'headlight')
        bezel(.755,1.379,.208,.034,.015,'76202b',.045)
        bezel(.755,1.379,.186,.024,.011,'ff183f',.048,'taillight')
        for k in range(4):
            m.box(.44*s,.682+.049*k,end-.216,1.16*s,.709+.049*k,end-.12,'272e34@metal')
        # Resting wiper, spray jets and a shallow curved alignment lip.
        for t,y,T,Y in [(.72,1.779,.195,1.987),(.49,1.938,.052,2.037)]:
            for n in range(12):
                point=lambda l:surface(s*(t+(T-t)*l),y+(Y-y)*l,.036)
                m.rod(point(n/12),point((n+1)/12),.014,B,'body',6)
        # Three-tone leaf symbol.
        for x,y,t,c in [(0,1.4,.168,JAD),(.049,1.427,.17,MINT)]:
            m.face([surface(s*a,v,.009) for a,v in [(x,y),(x+.055,y+t*.74),(x+.15,y+t),(x+.081,y+t*.28)]],c,'body',(0,0,1))
    for y,word,x,w,h,c in [(3.227,'高鐵臺中站',0,.76,.148,'ffd077'),(2.933,'06',.704,.154,.129,'ffffff')]:
        tile=m.atlas.lettering(word,c,B,'bold')
        def uv(a,b):return (tile[0][0]+(tile[2][0]-tile[0][0])*a,tile[0][1]+(tile[2][1]-tile[0][1])*b)
        for t in range(18):
            q=[(t/18,0),(t/18,1),((t+1)/18,1),((t+1)/18,0)]
            m.face([surface(x+w*(i-.5),y+h*(.5-j),.018) for i,j in q],None,'light',uv=[uv(*p) for p in q])
    cap=[surface(i*pi/62,ys[-1]) for i in range(-31,32)]
    m.face(cap,JAD,'body',(0,1,0))
    m.face([(x,3.122,z) for x,y,z in cap],'d2dce2',I,(0,-1,0))
    for x in [-.8,.8]:
        m.box(x-.048,3.104,root,x+.048,3.128,root+1.246,'fffada','light')
    m.box(-.973,.661,end-.935,.973,.891,end-.227,'38424f')
    m.box(-.285,.451,end-.538,.285,.843,end-.147,'212e34')
    m.box(-.164,.493,end-.24,.164,.757,end-.108,'747a75')
    m.box(-.127,.518,end-.124,.127,.72,end-.079,'222a2f')
