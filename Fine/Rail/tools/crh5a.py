"""CRH5A cab with a raised windshield and two-piece coupler fairing."""
from math import cos, sin
from mesh import add, mul
from functools import lru_cache
from coaches import SIL
from crh3c import sample,interpolate,panel,binnacle

NOSE=6.85

def desk(key):
    return (2.64,0.)

BLUE='175db1'
BANDS=[(1.631,SIL),(1.788,BLUE),(3.09,SIL)]
DARK='19232e'
RUBBER='111820'
# Longitudinal sections. Each row sets the half width, underside, shoulder
# and crown. The last few sections describe the two convex coupler doors.
STATIONS=[
  (0,     1.420,.737,3.090,3.616),
  (.925,  1.420,.737,3.090,3.616),
  (1.305, 1.420,.737,3.085,3.613),
  (1.56,  1.420,.737,3.060,3.595),
  (1.86,  1.419,.737,2.983,3.538),
  (2.18,  1.416,.737,2.848,3.408),
  (2.45,  1.412,.737,2.695,3.236),
  (2.82,  1.405,.737,2.467,2.990),
  (3.18,  1.395,.737,2.241,2.751),
  (3.56,  1.382,.737,2.018,2.498),
  (3.84,  1.371,.521,1.856,2.312),
  (4.13,  1.357,.469,1.702,2.153),
  (4.47,  1.335,.460,1.546,2.002),
  (4.78,  1.310,.456,1.424,1.890),
  (5.08,  1.276,.455,1.309,1.783),
  (5.40,  1.231,.456,1.184,1.668),
  (5.72,  1.164,.462,1.075,1.551),
  (5.93,  1.103,.469,1.013,1.473),
  (5.957, 1.094,.473,1.006,1.459),
  (6.185, .990,.49, .964,1.367),
  (6.385, .841,.526,.939,1.272),
  (6.545, .655,.583,.927,1.187),
  (6.655, .456,.658,.918,1.119),
  (6.716, .257,.745,.908,1.048),
  (6.741, .098,.827,.901, .983),
  (6.748, 0,   .903,.903, .903)]
ROOF=[(1.417,3.175),(1.38,3.322),(1.281,3.454),(1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
ROUND=[(.976,.368),(.887,.679),(.754,.853),(.582,.947),(.4,.985),(.207,.998),(0,1)]
SHADES=[SIL,'dde2e5','d6dbdf','cdd4da','bbc3cb','b2bbc3','a6b0b9']


def mix(a,b,t):
    return add(mul(a,1-t),mul(b,t))


def section(z,s,w,base,edge,peak,t):
    k=min(1,max(0,(t-1.305)/2.2))
    u=min(1,max(0,(t-4.13)/2.05))
    v=min(1,max(0,(t-5.4)/1.3))
    side=[(0,0),(.915-.52*u,.02*u),(.982-.17*u,.022+.101*u),(.998-.044*u,.076+.276*u),
          (1,.279+.409*u),(1,1)]
    points=[(s*w*x,base+(edge-base)*y,z) for x,y in side]
    for (x,y),(a,b) in zip(ROOF,ROUND):
        x1,y1=mix((x/1.42,(y-3.09)/.526),(a,b),k)
        x2,y2=mix((x1,y1),(x1,b**1.83),v)
        points.append((s*w*x2,edge+(peak-edge)*y2,z))
    return points


def front(m,root,end):
    assert abs(root+NOSE-end)<.01
    for s in (-1,1):
        seg=[section(root+t,s,w,b,e,p,t) for t,w,b,e,p in STATIONS]
        # Longitudinal control points are deliberately uneven around the
        # coupler hatch seam. Preserve its narrow join while refining the loft.
        grid=[[[ (a[0],b[k]) for a,b in zip(STATIONS,column)] for k in (0,1)] for column in zip(*seg)]
        @lru_cache(None)
        def profile(t):
            return [(interpolate(x,t),interpolate(y,t),root+t) for x,y in grid]
        def index(row,value,top):
            # Invert a monotone arc to position both windscreen edge and
            # weatherseal precisely on the same roof as the exterior paint.
            lo,hi=(5,12) if top else (0,10)
            if top and value<=0:return 12
            if top and value>=s*row[5][0]:return 5
            for k in range(20):
                j=(lo+hi)/2
                x,y,z=sample(row,j)
                if (s*x>value if top else y<value):lo=j
                else:hi=j
            return (lo+hi)/2
        canopy=[(1.31,0),(1.367,.87),(1.51,1.046),(1.608,1.074),(2.45,1.034),
                (3.56,.985),(3.9,.937),(4.13,.857),(4.33,.745),
                (4.49,.593),(4.596,.412),(4.662,.21),(4.679,0)]
        seal=[(2.453,0),(2.494,.666),(2.557,.771),(2.687,.799),(3.748,.831),
              (3.818,.782),(3.86,0)]
        pane=[(2.526,0),(2.574,.66),(2.655,.726),(3.711,.761),(3.749,.727),(3.787,0)]
        sideband=[(1.577,2.841,2.841),(1.63,2.625,2.992),(1.75,2.473,3.014),
                  (1.99,2.339,2.972),(2.196,2.27,2.879),(3.551,1.916,2.064),
                  (3.668,1.923,1.973),(3.683,1.94,1.94)]
        sidepane=[(1.682,2.78,2.78),(1.717,2.672,2.853),(1.806,2.528,2.927),
                  (2.032,2.407,2.885),(2.523,2.258,2.599),(2.545,2.27,2.568),(2.591,2.4,2.4)]
        def interval(row,data,t):
            z=[index(row,interpolate([(a[0],a[k]) for a in data],t),False) for k in [1,2]]
            return sorted(max(4,min(7.33,v)) for v in z)
        stations=sorted({p[0] for p in STATIONS}|
                        {a[0] for curve in [canopy,seal,pane,sidepane,sideband] for a in curve}|
                        {1.934,1.978,2.264,2.297,2.998,3.33,4.015,4.933,5.247,5.543,6.094,6.297,6.47,6.605,6.69,6.732})
        previous=None
        for t in stations:
            row=profile(t)
            a,b=interval(row,sideband,t) if 1.577<=t<=3.683 else (5.62,5.62)
            if 1.682<=t<=2.591:
                c,d=interval(row,sidepane,t)
                c,d=max(a,c),min(b,d)
            else:
                c=d=(a+b)/2
            upper=[max(7.33,index(row,interpolate(data,t),True)) for data in [canopy,seal,pane]]
            x,y,z=sorted(upper)
            levels=[0,.5,1,1.5,2,3,4]
            for target,n in [(a,2),(c,1),(d,1),(b,1),(7.33,3),(x,4),(y,2),(z,1),(12,4)]:
                start=levels[-1]
                levels.extend(start+(target-start)*k/n for k in range(1,n+1))
            ring=[sample(row,k) for k in levels]
            if previous:
                mid=(t+previous)/2
                valance=['46535f','46535f','74818b','74818b','a8b2bc','d1d9df']
                if mid>=3.84:valance=['68747d','68747d','acb7bf','acb7bf','c7ced4','d7dee3']
                flank=RUBBER if 1.934<mid<1.978 or 2.264<mid<2.297 else '#294a5b60'
                windshield='#24455a93' if mid<2.82 else '#2c526866'
                colors=valance+[SIL,SIL,DARK,flank,DARK]+[SIL]*7+[DARK,DARK,RUBBER]+[windshield]*4
                if 5.93<mid<5.957:colors=['48525c']*len(colors)
                for k,col in enumerate(colors):
                    panel(m,s,root,prev[k],prev[k+1],ring[k+1],ring[k],col,
                          -1 if k<5 else 0 if k<12 else 1,liner=mid<4.12)
            previous=t
            prev=ring
        def on(t,value,lift=0,top=True):
            row=profile(t)
            pt=sample(row,index(row,value*s if top else value,top))
            return add(pt,(0,lift,0) if top else (s*lift,0,0))
        def top(t,x,lift=.012):
            return on(t,x*s,lift,True)

        def side(t,y,lift=.012):
            return on(t,y,lift,False)

        def ribbon(rows,color,lift=.012,fn=top,g='body',width=1):
            for a,b in zip(rows,rows[1:]):
                stops=[a[0]]+[t for t in stations if a[0]<t<b[0]]+[b[0]]
                for k,t in enumerate(stops):
                    _,lo,hi=mix(a,b,(t-a[0])/(b[0]-a[0]))
                    strip=[fn(t,lo+(hi-lo)*j/width,lift) for j in range(width+1)]
                    if k:
                        for j in range(width):
                            m.face([last[j],last[j+1],strip[j+1],strip[j]],color,g,(s,1,.5))
                    last=strip

        ribbon([(0,1.631,1.788),(2.28,1.631,1.788),(3.35,1.584,1.73),
                (4.31,1.489,1.581),(4.455,1.468,1.469)],BLUE,.009,side)
        ribbon([(3.915,0,.656),(4.029,0,.559)],'0f1920',.04,width=3)
        for t in (4.126,4.211,4.296,4.381):
            ribbon([(t,0,.31),(t+.024,0,.31)],'303d48',.031,width=2)
        # Slender black teardrops contain a large headlamp, a smaller
        # reverse marker and a polished reflector which is always visible.
        lamp=[(4.425,1.162,1.163),(4.524,.984,1.187),(4.736,.843,1.171),
              (4.954,.769,1.096),(5.198,.749,1.026),(5.421,.736,.947),
              (5.626,.730,.844),(5.712,.776,.777)]
        ribbon(lamp,RUBBER,.022,width=3)
        ribbon([(4.573,1.045,1.126),(4.738,.891,1.123),(4.977,.814,1.058),
                (5.213,.78,.987),(5.406,.779,.923),(5.571,.803,.856)],
               '32404f',.037,width=2)
        ribbon([(4.662,.976,1.064),(4.805,.88,1.084),(5.041,.819,1.008),
                (5.266,.802,.898),(5.32,.842,.85)],'657580',.049,width=2)
        ribbon([(4.715,.985,.986),(4.777,.914,1.048),(4.891,.872,1.054),
                (5.019,.874,.989),(5.069,.931,.932)],'fff3d5',.062,g='headlight',width=2)
        ribbon([(5.132,.898,.899),(5.22,.837,.946),(5.326,.809,.922),
                (5.417,.829,.881),(5.426,.855,.856)],'78212e',.058,width=2)
        ribbon([(5.15,.898,.899),(5.235,.847,.931),(5.314,.821,.91),
                (5.382,.842,.88),(5.4,.855,.856)],'ff2337',.068,g='taillight',width=2)
        # Layered reflector rim and a narrow rotating-light eyebrow.
        ribbon([(4.615,1.001,1.031),(4.825,.841,.863),(5.002,.799,.812),
                (5.243,.763,.779),(5.391,.759,.778)],'b8c6ce',.046)
        for a,x in [(4.799,.986),(4.902,.964),(5.246,.902)]:
            p=top(a,x,.071)
            n=(.36*s,.86,.41)
            m.disc(p,n,.038,'d5e4ec' if a<5 else 'b95954',n=14)
            m.disc(add(p,mul(n,.003)),n,.026,'fffbe0' if a<5 else 'ff4538',
                   'headlight' if a<5 else 'taillight',n=12)
        # Match the central separation line to the two convex hatch leaves.
        ribbon([(5.954,0,.01),(6.732,0,.01)],'46525b',.01)
        for i in range(18,25):
            q=[]
            for j,x in [(i,0),(i,.01),(i+1,.01),(i+1,0)]:
                p=seg[j][0]
                q.append((x*s,p[1]-.004,p[2]+.004))
            m.face(q,'46525b',normal=(0,-1,1))
        m.face([(s*x,y,root+t) for x,y,t in [(0,.903,6.752),(.01,.903,6.752),(.01,.973,6.743),(0,.973,6.743)]],
               '46525b',normal=(0,0,1))
        # Access covers below the blue stripe on the nose flank.
        for t,u,lo,hi in [(3.72,4.497,.793,1.341),(4.692,5.31,.762,1.226)]:
            for y in (lo,hi):
                ribbon([(t,y,y+.014),(u,y,y+.014)],'707b82',.013,side)
            for v in (t,u-.014):
                ribbon([(v,lo,hi),(v+.014,lo,hi)],'707b82',.012,side,width=3)
            for v in (t+.071,u-.071):
                m.disc(side(v,lo+.061,.021),(s,0,.09),.013,'545d65',n=6)
        # Wiper pivot, parallel linkage and blade. The wiper is parked
        # slightly off the centre line on a single forward pane.
        if s>0:
            m.rod(top(3.918,.133,.07),top(2.953,.334,.078),.019,'141b21',n=6)
            m.rod(top(3.918,.203,.07),top(2.953,.388,.078),.012,'43505a',n=5)
            for j in range(7):
                a,b=j/7,(j+1)/7
                m.rod(top(3.559-.922*a,.186+.221*a,.049),
                      top(3.559-.922*b,.186+.221*b,.049),.016,'0c1218',n=5)
            m.rod(top(2.953,.334,.078),top(2.953,.337,.048),.026,'18232b')
            m.rod(top(3.918,.133,.07),top(3.918,.203,.07),.026,'475864')
            m.rod(top(3.92,.167,.043),top(3.925,.167,.093),.062,'252c32',n=8)
            # Project the lettering onto the crowned hood, preserving the
            # slope and the shallow arch down to the headlight surrounds.
            uv=m.atlas.lettering('和谐号','172435',SIL,'bold')
            def mark(i,j):
                x=(i/5-1)*.647
                v=j/2
                _,y,zt=on(4.947+.386*v,abs(x),.007)
                p=(x,y,zt)
                return p,mix(mix(uv[0],uv[3],i/10),mix(uv[1],uv[2],i/10),v)
            for i in range(10):
                for j in range(2):
                    pts,tex=zip(mark(i,j),mark(i,j+1),mark(i+1,j+1),mark(i+1,j))
                    m.face(pts,None,normal=(0,1,.45),uv=tex)
        cab_detail(m,s,root)
        pilot(m,s,root)
    binnacle(m,root,desk('crh5a')[0],3.963,1.953)
    # The 5A's guide pin remains exposed with the nose doors shut.
    m.rod((0,.756,root+6.598),(0,.756,root+6.727),.087,RUBBER,n=10)
    m.rod((0,.756,root+6.727),(0,.733,end-.007),.028,'566169',n=7)


def cab_detail(m,s,z):
    def patch(a,b,y,h,c,x=1.429):
        m.face([(s*x,j,z+t) for t,j in [(a,y),(a,h),(b,h),(b,y)]],c,normal=(s,0,0))
    def label(t,y,w,h,text,ink,font='din'):
        m.label([(s*1.425,y+v*h/2,z+t-s*u*w/2)
                for u,v in ((-1,1),(-1,-1),(1,-1),(1,1))],text,ink,SIL,font=font)
    # Crew access hatch with a hand rail on either side and a metal step.
    for t in (.083,.733):
        patch(t,t+.013,.914,2.907,'869299',1.434)
        m.rod((s*1.456,1.104,z+t),(s*1.456,2.419,z+t),.018,'a7acb0@metal',n=8)
        for y in (1.1,2.416):
            m.rod((s*1.419,y,z+t),(s*1.456,y,z+t),.023,'748084',n=5)
    for y in (.914,2.894):
        patch(.083,.746,y,y+.013,'869299')
    patch(.05,.81,3.036,3.071,'a0adb8')
    for y in (1.395,2.024):
        patch(.527,.641,y,y+.124,'596470')
        patch(.545,.698,y+.064,y+.086,'b6c0c6',1.437)
    m.box(1.208*s,.418,z+.098,1.347*s,.77,z+.765,'485059')
    for y in (.447,.657):
        m.box(s*1.294,y,z+.108,s*1.426,y+.032,z+.764,'acb4b7')
    # Small side mirror pod and short rain deflector.
    m.rod((1.407*s,2.635,z+.923),(1.475*s,2.618,z+.923),.094,'c4cdd0',n=8)
    m.rod((1.473*s,2.618,z+.827),(1.473*s,2.618,z+1.032),.081,SIL,n=8)
    m.disc((1.473*s,2.618,z+.824),(0,0,-1),.066,'405059',n=8)
    label(1.316+.149*s,2.018,.523,.219,'CRH','1b3042')
    label(1.255,1.26,.804,.108,'CRH5A-5054','2e3842')
    for j in range(3):
        def sweep(f,d):
            theta=.1+(1.13+.23*j)*f
            t=1.316-s*(.151+(.126+.057*j)*sin(theta)+d)
            return (1.432*s,2.062+(.119+.043*j)*cos(theta)-j*.04,z+t)
        for k in range(5):
            m.face([sweep(k/5,0),sweep((k+1)/5,0),sweep((k+1)/5,.036),sweep(k/5,.036)],BLUE,normal=(s,0,0))
    # Grille at the roof joint, ahead of the air conditioning unit.
    for j in range(8):
        t=1.017+j*.044
        m.face([(s*x,y,z+v) for v,x,y in [(t,1.279,3.463),(t,1.118,3.55),
                (t+.022,1.118,3.55),(t+.022,1.279,3.463)]],'586471',normal=(s,1,0))


def pilot(m,s,z):
    sections=[]
    for t,w,b in [(3.57,1.201,.723),(3.932,1.297,.342),(4.51,1.275,.306),
                  (5.267,1.169,.282),(5.794,1.024,.263),(6.098,.862,.259),
                  (6.38,.576,.273),(6.55,.279,.304),(6.598,0,.325)]:
        sections.append([(s*x*w,y,z+t) for x,y in ((0,b),(.989,b),(1,b+.034),(.968,.676),(0,.758))])
    for a,b in zip(sections,sections[1:]):
        for i,c in enumerate(('444e59','a8b3ba','cdd6dd','76858f')):
            m.face([a[i],a[i+1],b[i+1],b[i]],c,normal=(s,i-1.4,.34))
