"""CR400BF-C 5162, Beijing–Zhangjiakou. Geometry in blocks, cab faces +Z."""
from math import cos, sin, pi, tau, sqrt
from bisect import bisect_right
from PIL import Image, ImageDraw
from mesh import add, mul, unit
from cr400afz import _refined, _surface, _skin, _seals, _hull, _deck, _cowl

NOSE=9.55
BANDS=[(1.04,'2476bd'),(1.8,'cae5f5'),(2.87,'16212b'),(3.09,'306fc0')]
BLACK='16212b'
ACCENT='267bd7'
GOLD='ffc141'

# Longitudinal sections. Distance, half width, bottom of skirt, lower blue
# boundary, upper blue boundary, roof height, half width of dark bonnet.
STATIONS=[
    (0,    1.420,.380,.910,3.090,3.616,1.116),
    (.48,  1.420,.390,.910,3.090,3.616,1.116),
    (1.04, 1.420,.410,.910,3.088,3.614,1.105),
    (1.48, 1.420,.455,.910,3.070,3.601,1.096),
    (1.98, 1.420,.492,.910,3.025,3.566,1.091),
    (2.46, 1.420,.590,.910,2.947,3.490,1.089),
    (3.04, 1.420,.622,.910,2.799,3.345,1.080),
    (3.67, 1.415,.632,.902,2.608,3.142,1.056),
    (4.31, 1.403,.634,.880,2.408,2.916,1.028),
    (4.94, 1.385,.630,.847,2.210,2.688,.995),
    (5.52, 1.362,.605,.796,2.039,2.497,.969),
    (6.07, 1.333,.551,.748,1.875,2.334,.933),
    (6.61, 1.290,.399,.704,1.718,2.181,.892),
    (7.10, 1.233,.337,.668,1.579,2.046,.834),
    (7.55, 1.155,.337,.661,1.452,1.922,.763),
    (7.96, 1.065,.360,.678,1.348,1.805,.677),
    (8.31, .973,.403,.715,1.268,1.701,.575),
    (8.58, .866,.458,.737,1.214,1.614,.470),
    (8.82, .753,.539,.773,1.174,1.530,.327),
    (8.96, .665,.593,.796,1.153,1.476,.120),
    (9.04, .612,.632,.820,1.143,1.445,.065),
    (9.28, .418,.779,.907,1.118,1.337,.044),
    (9.42, .290,.886,.968,1.110,1.256,.030),
    (9.51, .154,.983,1.028,1.104,1.186,.015),
    (NOSE, 0,1.102,1.102,1.102,1.102,0),
]
DIST=[q[0] for q in STATIONS]

def _mix(a,b,t):
    return a+(b-a)*t

def _clamp(t):
    return min(1,max(0,t))

def _flake(draw,xy,x,y,r,color,rot,style):
    """Three kinds of sixfold ice crystal, drawn in metric coordinates."""
    for i in range(6):
        angle=rot+i*tau/6
        u,v=r*cos(angle),r*sin(angle)
        def point(a,b):
            return xy(x+u*a-v*b,y+u*b+v*a)
        def shape(*pts):
            draw.polygon([point(a,b) for a,b in pts],fill=color)
        d=(.026,.04,.029)[style]
        shape((0,-d),(.94,-d),(1,0),(.94,d),(0,d))
        for s in (-1,1):
            for a,b in ([(.52,.22),(.70,.17)] if style==0 else
                        [(.59,.265)] if style==1 else [(.36,.19),(.60,.165),(.77,.13)]):
                shape((a-d,0),(a+.91*b,s*b),(a+1.4*b,s*1.08*b),(a+1.11*b,s*.81*b),(a+d,0))
            shape((.09,0),(.34,.18*s),(.36,.13*s),(.19,0))
            if style==1:
                shape((.38,0),(.47,.112*s),(.57,0),(.48,.022*s))
                shape((.64,0),(.75,.115*s),(.98,.114*s),(.79,.069*s))
            elif style==0:
                shape((.56,.32*s),(.75,.18*s),(.74,.13*s),(.50,.29*s))

def _ribbon(draw,xy,curve,width,color,length):
    arc=[(length*i/160,curve(i/160)) for i in range(161)]
    draw.polygon([xy(x,y+width) for x,y in arc]+[xy(x,y-width) for x,y in reversed(arc)],color)

def _painting(atlas,cab):
    key='jingzhang-cab' if cab else 'jingzhang-coach'
    if key in atlas.tiles: return atlas.tiles[key]
    length,bottom,top,w,h=(NOSE,.65,3.11,824,214) if cab else (20,1.04,1.8,1080,44)
    scale=3
    img=Image.new('RGBA',(w*scale,h*scale),'#cae5f5')
    draw=ImageDraw.Draw(img)
    def xy(x,y):
        return (scale*(1+(w-2)*x/length),scale*(1+(h-2)*(top-y)/(top-bottom)))
    if cab:
        # Blue gradient, a continuation of the car's waist and header.
        for i in range(0,w*scale,3):
            if i>w*scale*.20+3: break
            t=i/(w*scale)
            for j in range(0,h*scale,3):
                y=top-(top-bottom)*j/(h*scale)
                f=_clamp((y-.78)/2.3)
                k=max(0,1-t*5.3)*_clamp(min((1.96-y)*5,(y-.96)*4))
                col=tuple(round(_mix(_mix(a,b,f),c,k)) for a,b,c in zip((12,86,169),(51,121,199),(202,229,245)))
                draw.rectangle((i,j,w*scale,j+2),col)
        flakes=[
            (1.64,2.60,.33,1),(1.86,1.51,.15,0),(2.95,1.65,.27,2),(3.87,1.75,.74,0),
            (4.62,2.19,.35,1),(4.72,1.06,.39,0),(5.62,1.39,.73,1),(6.17,1.82,.21,2),
            (6.58,1.00,.23,2),(7.27,1.11,.43,0),(8.03,.92,.16,1)]
        for i,(x,y,r,style) in enumerate(flakes):
            _flake(draw,xy,x,y,r,('#acdafa','#e0f4ff','#85bdec')[i%3],i*.231,style)
        for k in range(3):
            def path(t):
                return (1.77-.25*t-.38*t*t+.17*cos((1.46*t-.29)*pi),
                        1.68-.36*t-.5*t*t+.20*cos((1.68*t-.33)*pi),
                        1.46+.31*cos((1.65*t-.53)*pi)-.27*t)[k]
            _ribbon(draw,xy,path,.025 if k==1 else .019,('#a5dcf6','#f0fcff','#c9edff')[k],6.36-k*.43)
    else:
        for i in range(2):
            for j in range(6):
                x,y,r=[(.78,1.30,.144),(1.75,1.51,.267),(2.5,1.41,.107),(3.93,1.45,.31),
                       (5.31,1.62,.137),(6.37,1.36,.20)][j]
                _flake(draw,xy,length-x if i else x,y,r,'#ecfaff',j*.16+i*.19,(i+j)%3)
        def base(t): return 1.17+.12*cos(4*pi*t)+.052*cos(8*pi*t)
        draw.polygon([xy(length*i/180,base(i/180)) for i in range(181)]+[xy(length,.85),xy(0,.85)],'#2476bd')
        for k in range(3):
            _ribbon(draw,xy,lambda t:base(t)+(.023,.078,.18)[k]+(.01,.08,.19)[k]*sin(6*pi*t),
                    (.023,.02,.016)[k],('#75bde8','#f5ffff','#fffaff')[k],length)
        for p in (.055,.176,.266,.338,.669,.756,.875,.948):
            _flake(draw,xy,p*length,base(p)+.27,.16,'#6fb4ea',p*4,2)
    if not cab:
        return atlas.tile(key,img.resize((w,h),Image.Resampling.LANCZOS))
    # Map the side elevation onto the curved hatch before adding the broad
    # sky and ground response. Height alone cannot parameterise the bottom
    # of the nose, where multiple points are at the same height.
    import numpy as np
    from detail.enamel import wrapped
    shell,uu,vv=_refined([[(x,y,row[0]) for x,y in _section(row)] for row in STATIONS],
                         DIST,list(range(17)),{1,2,3,7,8,9,10,13,14,15})
    def section(x,v):
        return _surface(shell,uu,vv,x,_band(v))[:2]
    nx,ny=226,115
    y=np.array([[section(x,v)[1] for x in np.linspace(0,NOSE,nx)]
                for v in np.linspace(0,1,ny)],dtype='f4')
    width,height=1184,332
    y=np.asarray(Image.fromarray(y).resize((width,height),Image.Resampling.BICUBIC))
    pos=np.clip((top-y)/(top-bottom)*(img.height-1),0,img.height-1)
    lo=pos.astype('i4')
    t=(pos-lo)[:,:,None]
    data=np.asarray(img.resize((width,img.height),Image.Resampling.LANCZOS),float)[:,:,:3]
    columns=np.arange(width)
    rgb=data[lo,columns]*(1.-t)+data[np.minimum(lo+1,img.height-1),columns]*t
    return atlas.tile(key,wrapped(rgb,NOSE,1,0,section))

def _band(v):
    # The upper belt holds the miniature snowflake graphics.
    return 8.-v*5.75 if v<.696 else 8.-.696*5.75-(v-.696)*(8.-.696*5.75)/.304


def _coord(j):
    cut=8.-.696*5.75
    return (8.-j)/5.75 if j>cut else .696+.304*(1.-j/cut)

def decorate(m,a,b,cab,role):
    """Both continuous waist panels stop just short of the moving door jambs."""
    if b-a<.15: return
    uv=_painting(m.atlas,False)
    if role in ('fold','tail','cafe'): uv=uv[::-1]
    for s in (-1,1):
        m.face([(s*1.424,y,z) for z,y in [(a,1.8),(a,1.04),(b,1.04),(b,1.8)]],
               None,normal=(s,0,0),uv=uv)

def _section(row):
    t,w,bottom,lo,hi,roof,cap=row
    # The broad shoulders at the saloon narrow into a distinct raised
    # central bonnet. The cobalt line wraps under the very end of the bonnet.
    taper=_clamp((t-1.45)/5)
    last=_clamp((t-8.4)/1.15)
    offset=_clamp((t-1)/1.8)
    q=w*(1-.049*taper+.049*last)
    trim=_clamp((t-1.0)/.8)*(.021+.073*_clamp((t-8.0)/.9))*(1-_clamp((t-8.96)/.59))
    e=cap+trim
    rise=roof-hi
    def deck(x,y):
        # Ease the crown to an ellipse as the central bonnet narrows. Its
        # taper is independent of the changing width of the silver shoulders.
        ellipse=sqrt(max(0,1-(x/q)**2)) if q else 0
        return (x,hi+rise*_mix(y,ellipse,taper))
    def corner(u,f,v):
        return deck(_mix(q,e,_mix(u,f,taper)),v)
    upper=lo+(hi-lo)*1.96/2.18
    pts=[(0,bottom),(.8*w,bottom),(.932*w,_mix(bottom,lo,.137)),
            (.988*w,_mix(bottom,lo,.57)),(w,lo),(w,_mix(lo,hi,.13/2.18)),
            (w*(1-.004*taper),_mix(lo,hi,.89/2.18)),
            (w*(1-.033*taper+.033*last),upper),(q,hi),
            corner(.003/.304,.162,.085/.526),
            corner(.040/.304,.546,.232/.526),
            corner(.139/.304,.827,.364/.526),
            deck(e,.45/.526),
            deck(cap,.45/.526+.01*offset),
            deck(cap*.87/1.116,.492/.526),
            deck(cap*.51/1.116,.518/.526),
            (0,roof)]
    # Turn the skirt inwards around the retractable cover. The original
    # paint boundary and the upper light recess both stay on station 8.
    q0=_clamp((t-6.53)/2.08)
    k=q0*q0*(3-2*q0)
    for j in range(1,8):
        r=pi*j/16
        x,y=pts[j]
        pts[j]=(_mix(x,q*sin(r),k),_mix(y,hi-(hi-bottom)*cos(r),k))
    return pts

def desk(key):
    return (3.69,0.)

def front(m,root,end):
    assert abs(end-root-NOSE)<.01
    windows=[
       _hull([(2.642,16),(2.658,14.82),(2.747,13.959),(2.942,13.471),(3.388,13.22),
              (4.265,13.241),(5.046,13.52),(5.438,13.823),(5.755,14.326),(5.932,15.139),
              (5.961,16)]),
       _hull([(1.702,6.25),(1.863,6.184),(2.951,6.264),(3.481,6.598),(3.631,7.18),(3.498,7.423),
              (2.748,7.444),(2.105,7.243),(1.814,6.985)])]
    uv=_painting(m.atlas,True)

    def pixel(t,v):
        return (_mix(uv[0][0],uv[2][0],t/NOSE),
                _mix(uv[0][1],uv[1][1],_clamp(_coord(v))))

    for s in (-1,1):
        skin,us,vs=_refined([[(s*x,y,root+row[0]) for x,y in _section(row)] for row in STATIONS],
                            DIST,list(range(17)),{1,2,3,7,8,9,10,13,14,15})
        for i,(a,b) in enumerate(zip(skin,skin[1:])):
            row=bisect_right(DIST,us[i])-1
            for r in range(len(vs)-1):
                j=int(vs[r])
                ij=[(i,r),(i,r+1),(i+1,r+1),(i+1,r)]
                if s<0:ij=[ij[0],*reversed(ij[1:])]
                q=[(us[k],vs[l],*skin[k][l],*pixel(us[k],vs[l])) for k,l in ij]
                if us[i]>=8.31:
                    # Continue one enamel through the tip. Facet-by-facet
                    # baked bands otherwise converge in a visible pinwheel.
                    color=None if j<8 else 'dee5e9' if j<12 or row>19 else (
                        ACCENT if j==12 or row==19 else '454d5a')
                elif j<4 and us[i]>=6.61:color=None
                elif j<4:
                    metal=('465563','63707c','8b989f','a1abb3')[j]
                    paint=('234979','1d549b','13539e','1355a5')[j]
                    color=metal if row+j<12 else paint
                elif j<8:color=BLACK if row==0 and j==6 else None
                elif j<12 or row<2:
                    color=('dee5e9','dce4e9','d9e1e5','d8dfe5','b9c3cc','b8c0cb','b9c2ce','bcc5cc')[j-8]
                elif row<19:
                    color=ACCENT if j==12 else ('454d5a','444c59','444c58')[j-13]
                else:color='ced9e2' if row>19 else ACCENT
                lining='384454' if j>7 else ('657787' if j>5 else '41505e')
                _skin(m,windows,q,color,color is None,lining)

        _cowl(m,skin,us)

        def surface(t,j,lift=.009):
            p=_surface(skin,us,vs,t,j)
            x=_clamp((16-j)/6)
            n=unit((s*x,_clamp((j-7.5)/4),.12*_clamp((t-1)/4)+.24*_clamp((t-3)/3)))
            return add(p,mul(n,lift))
        for w in windows:_seals(m,w,lambda t,j:surface(t,j,0),16,s)

        def patch(rows,color,lift=.01,cols=1,step=.4,g='body'):
            for p,q in zip(rows,rows[1:]):
                n=max(1,round((q[0]-p[0])/step))
                def at(a,b):
                    t=_mix(p[0],q[0],a)
                    j=_mix(_mix(p[1],p[2],b),_mix(q[1],q[2],b),a)
                    return surface(t,j,lift)
                for r in range(n):
                    for c in range(cols):
                        quad=[at((r+h)/n,(c+k)/cols) for h,k in ((0,0),(0,1),(1,1),(1,0))]
                        m.face(quad,color,g,(s,.85,.36))

        # Dedicated driving-crew door. Rounded vertical light, rubber gasket,
        # latch and a shallow kick plate are separate from the passenger doors.
        def panel(points,col,x):
            m.face([(x*s,y,root+t) for t,y in points],col,normal=(s,0,0))
        def bezel(y,z,dy,dz,rad,col,x):
            pts=[]
            for c in range(4):
                i,j=((1,1),(1,-1),(-1,-1),(-1,1))[c]
                for k in range(5):
                    a=pi*(c/2+k/8)
                    pts.append((z+j*(dz-rad)+rad*cos(a),y+i*(dy-rad)+rad*sin(a)))
            panel(pts,col,x)
        for z in (.51,1.28):
            panel([(z,.984),(z+.022,.984),(z+.022,3.034),(z,3.034)],'283f51',1.428)
        for y in (.975,3.014):
            panel([(.51,y),(1.30,y),(1.30,y+.021),(.51,y+.021)],'283f51',1.428)
        bezel(2.53,.89,.367,.179,.169,'829fab',1.430)
        bezel(2.53,.89,.351,.162,.152,'0c1722',1.433)
        bezel(2.53,.89,.314,.130,.125,'304b60',1.436)
        bezel(1.755,1.15,.109,.059,.029,'c9d6de',1.432)
        m.box(s*1.432,1.7,root+1.136,s*1.458,1.805,root+1.167,'647087')
        m.box(s*1.426,.956,root+.513,s*1.462,.988,root+1.304,'87949d')

        # Roof-mounted high beam between cab and windscreen.
        patch([(2.28,15.105,16),(2.315,14.832,16),(2.418,14.83,16),(2.47,15.073,16)],BLACK,.012)
        patch([(2.327,15.227,16),(2.406,15.24,16)],'ffffde',.024,g='headlight')

        # Two recessed, swept LED projectors in each side of the bonnet.
        patch([(5.695,13.166,13.22),(5.98,13.117,13.634),(6.25,13.093,13.866),
               (6.75,13.087,14.033),(7.19,13.125,13.973),(7.53,13.248,13.795),
               (7.724,13.464,13.520)],'101b27',.014,2,.14)
        patch([(5.89,13.211,13.273),(6.207,13.172,13.65),(6.633,13.184,13.913),
               (7.195,13.216,13.848),(7.514,13.354,13.657),(7.594,13.462,13.493)],
               '4b697b',.023,2,.145)
        for k in range(5):
            t=6.005+.129*k
            v=13.265+.079*k
            patch([(t,v-.033,v+.048),(t+.075,v-.018,v+.086)],'f1ffff',.033,g='headlight')
        for k in range(3):
            t=6.665+.215*k
            patch([(t,13.453,13.578),(t+.044,13.398,13.728),
                   (t+.152,13.423,13.741),(t+.18,13.553,13.642)],'fffbcf',.039,g='headlight')
        stalk=[(6.152,13.20,13.234),(6.523,13.158,13.288),
               (7.146,13.194,13.353),(7.442,13.317,13.447),(7.554,13.435,13.466)]
        patch(stalk,'ddfaff',.037,1,.14,'headlight')
        patch(stalk,'ff3347',.038,1,.14,'taillight')

        # Service hatch around the automatic coupler, with a central split.
        seam=[8.22]*9+[8.273,8.346,8.415,8.464,8.476,8.493,8.51,8.513]
        for j in range(2,16):
            points=[surface(seam[j+k]+d,j+k,.01) for d,k in ((0,0),(0,1),(.016,1),(.016,0))]
            m.face(points,'345577' if j<8 else '718193',normal=(s,.6,.4))
        if s>0:
            from detail.loft import split_seal
            path=[_surface(skin,us,vs,8.51,16)]
            path.extend(p[-1] for z,p in zip(us,skin) if z>8.51)
            path.extend(p[0] for z,p in zip(us[::-1],skin[::-1]) if 8.22<z<NOSE)
            split_seal(m,path,end,'405772',.0044,.004)
        patch([(6.19,3.25,3.345),(7.11,3.317,3.414),(8.22,3.499,3.583)],'5a7597',.007,1,.22)
        # Hinged linkage is stowed at the edge of the single-piece glass.
        if s>0:
            def wiper(t,j,h):return surface(t,16-j,h)
            p0=(6.014,.673)
            m.rod(wiper(*p0,.015),wiper(*p0,.123),.053,'202c37')
            m.rod(wiper(*p0,.121),wiper(*p0,.133),.037,'8693a1')
            for off in (0,.09):
                arm=[wiper(u,v+off,h) for u,v,h in [(6.014,.673,.104),(5.339,1.497,.125),(4.559,1.911,.102)]]
                for p,q in zip(arm,arm[1:]):m.rod(p,q,.017,'131c24')
            m.rod(wiper(4.559,1.861,.107),wiper(4.559,2.114,.063),.036,'202832')
            blade=[(5.372,1.258),(5.15,1.492),(4.862,1.761),(4.559,1.979),
                   (4.249,2.156),(3.947,2.266),(3.708,2.324)]
            for p,q in zip(blade,blade[1:]):
                m.rod(wiper(*p,.054),wiper(*q,.054),.023,'101922')
                m.rod(wiper(*p,.073),wiper(*q,.073),.009,'606b76')
        for k in range(3):
            t=6.745+.215*k
            for r,h,col,g in [(.075,.043,'6d7e8b','body'),(.061,.048,'1c2e41','body'),
                              (.05,.053,'fff7d5','headlight')]:
                m.face([surface(t+r*cos(i*tau/18),13.569+r*3.25*sin(i*tau/18),h)
                        for i in range(18)],col,g,normal=(s,1,.46))

    _deck(m,root,desk(None)[0],'e2f7ff')
    _emblem(m,root)

def _emblem(m,root):
    # Railway roundel on the sloping graphite bonnet. Follow the crown.
    def on(x,v):
        t=6.575-.77*v
        i=bisect_right(DIST,t)-1
        y=_mix(STATIONS[i][5],STATIONS[i+1][5],(t-DIST[i])/(DIST[i+1]-DIST[i]))
        return (x,y+.012-.053*abs(x),root+t)
    def mark(*coords): m.face([on(x,y) for x,y in coords],GOLD,normal=(0,1,.3))
    def arc(a,r): return (.32*r*cos(a),.02+.44*r*sin(a))
    for i in range(24):
        a=(i/24*1.70-.35)*pi
        b=((i+1)/24*1.70-.35)*pi
        mark(arc(a,1),arc(a,.778),arc(b,.778),arc(b,1))
    mark((-.110,.17),(.110,.17),(.110,.081),(-.110,.081))
    mark((-.044,.087),(.044,.087),(.044,-.390),(-.044,-.390))
    mark((-.044,-.344),(.044,-.344),(.174,-.492),(-.174,-.492))
