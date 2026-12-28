"""Independent side elevations and horizontal sections of three TRA end cars.

The half section uses the arc length fraction at the window and the painted
fairing. It therefore leaves a real aperture viewed from either side. The
gasket and wipers are registered to points on the same mould as the skin.
"""
from math import cos,sin,pi,sqrt
from bisect import bisect_right
from crh1a import _pchip,_sidewindows,_inside,_round,_seal,_furnish,_lining
from mesh import unit,add,mul
from coaches import side
# y, half-width, centre setback, quarter setback, glass fraction, fairing fraction
# The last seven widths trace the standard pack roof rails and roof arc.
SHAPES=[
[(.355,.83,.64,1.75,.3,.41),(.44,1.015,.395,1.84,.3,.48),(.69,1.256,.156,1.92,.45,.63),
 (.91,1.42,.064,1.982,.5,.64),(1.16,1.42,.022,2.048,.54,.66),(1.51,1.42,.067,2.14,.61,.67),
 (1.88,1.42,.182,2.19,.67,.73),(2.16,1.42,.314,2.25,.727,.813),
 (2.19,1.42,.327,2.26,.772,.85),(2.25,1.42,.357,2.282,.806,.855),
 (2.74,1.42,.607,2.334,.814,.853),(3.017,1.42,.77,2.361,.809,.86),
 (3.09,1.42,.833,2.385,.783,.84),(3.175,1.417,.914,2.41,.748,.801),
 (3.322,1.38,1.12,2.45,.62,.73),(3.454,1.281,1.384,2.525,.52,.68),
 (3.54,1.116,1.69,2.611,.42,.61),(3.582,.87,1.963,2.7,.32,.54),(3.608,.51,2.17,2.8,.21,.45),(3.616,0,2.44,2.94,.18,.34)],
[(.303,1.05,.882,1.589,.26,.29),(.357,1.15,.742,1.65,.29,.334),(.523,1.217,.579,1.72,.295,.338),
 (.69,1.28,.398,1.78,.32,.36),(.773,1.326,.114,1.802,.323,.362),
 (.856,1.398,.028,1.817,.323,.372),(.91,1.42,.022,1.82,.319,.375),
 (1.25,1.42,.127,1.851,.41,.465),(1.56,1.42,.341,1.945,.538,.591),
 (1.68,1.42,.43,2.032,.596,.655),(2.065,1.42,.776,2.215,.661,.742),
 (2.27,1.42,.967,2.364,.58,.773),(2.34,1.42,1.035,2.394,.708,.801),
 (2.45,1.42,1.151,2.49,.781,.83),(2.83,1.42,1.562,2.773,.81,.86),
 (2.91,1.42,1.652,2.827,.763,.872),(3.09,1.42,1.864,2.947,.68,.892),
 (3.175,1.417,1.967,3.008,.66,.896),(3.322,1.38,2.157,3.121,.64,.93),
 (3.454,1.281,2.375,3.236,.64,.945),(3.54,1.116,2.601,3.372,.61,.96),
 (3.582,.87,2.812,3.499,.52,.97),(3.608,.51,3.14,3.581,.44,.98),(3.616,0,3.347,3.65,.49,.98)],
[(.333,.712,.54,1.062,.3,.5),(.427,.979,.333,1.153,.3,.5),(.602,1.191,.158,1.274,.32,.53),
 (.814,1.338,.037,1.351,.35,.58),(.91,1.42,.022,1.412,.38,.58),
 (1.122,1.42,.035,1.474,.28,.488),(1.269,1.42,.094,1.54,.06,.095),
 (1.327,1.42,.135,1.598,.225,.336),(1.44,1.42,.234,1.674,.418,.558),
 (1.76,1.42,.541,1.878,.56,.717),(2.01,1.42,.809,2.05,.575,.782),
 (2.11,1.42,.928,2.139,.692,.797),(2.226,1.42,1.064,2.228,.748,.822),
 (2.91,1.42,1.932,2.879,.795,.897),(3.09,1.42,2.186,3.08,.78,.921),
 (3.175,1.417,2.311,3.178,.752,.935),(3.322,1.38,2.553,3.327,.717,.956),
 (3.454,1.281,2.813,3.505,.668,.978),(3.54,1.116,3.042,3.716,.57,.981),
 (3.582,.87,3.261,3.83,.47,.983),(3.608,.51,3.54,3.92,.39,.985),(3.616,0,3.78,4.01,.36,.984)]]

def build(m,root,end,k,bands,desk):
    nose=end-root
    white=bands[0][1]
    red='da1d39'
    black='16212b'
    lo,hi=[(2.19,3.09),(2.27,2.91),(2.01,3.09)][k]
    rows=SHAPES[k]
    hs=sorted({r[0] for r in rows}|{lo,hi}|{r[0] for r in bands}|{(u[0]+v[0])/2 for u,v in zip(rows,rows[1:])}|{lo-.036,hi+.036})
    data=_pchip(rows,hs)
    def ring(rec):
        y,w,a,b,f,g=rec
        p=[0,f*.22,f*.46,f*.66,f*.85,f*.966,f,f+.21*(g-f),f+.66*(g-f),g]
        p.extend(g+(1-g)*sin(j*pi/24) for j in range(1,13))
        # Square front plane of Taroko, more convex twin-lamp Puyuma and EMU3000.
        shape=[2.02,1.42,1.15][k]
        line=[(w*t,y,a+(b-a)*(1-sqrt(max(0,1-t*t)))**shape) for t in p]
        tail=nose if y>=.91 else b+(nose-b)*max(0,min(1,(y-.68)/.23))
        return line+[(w,y,tail)]
    levels=[ring(r) for r in data]
    crewz=[3.64,3.86,4.05][k]
    windows=[
        [(1.48,2.246),(1.98,2.246),(2.035,2.32),(2.052,2.908),(2.007,2.944),(1.773,2.92),(1.473,2.373)],
        [(2.11,2.317),(3.063,2.317),(3.124,2.385),(3.113,2.895),(3.061,2.948),(2.849,2.943),(2.062,2.397)],
        [(2.058,2.527),(2.306,2.485),(3.083,2.633),(3.315,2.826),(3.442,3.084),(3.398,3.118),(2.829,2.931)]
    ][k]
    # Driver side access includes a cut-through droplight, recessed sill and latch.
    lite=_round(crewz,2.555,.354,.656,.063)
    for s in (-1,1):
        def world(p):return (s*p[0],p[1],end-p[2])
        def sample(x,y,ax=0):
            if ax==0 and x<0:
                u,v,z=sample(-x,y);return -u,v,z
            i=max(0,min(len(hs)-2,bisect_right(hs,y)-1))
            t=(y-hs[i])/(hs[i+1]-hs[i])
            def mix(p,q):return add(mul(p,1-t),mul(q,t))
            line=[mix(p,q) for p,q in zip(levels[i],levels[i+1])]
            j=max(0,min(len(line)-2,bisect_right([p[ax] for p in line],x)-1))
            diag=mix(levels[i][j],levels[i+1][j+1])
            u,v=(line[j],diag) if x<diag[ax] else (diag,line[j+1])
            if v[ax]==u[ax]:return world(u)
            f=(x-u[ax])/(v[ax]-u[ax])
            return world(add(mul(u,1-f),mul(v,f)))
        shell=_sidewindows(m,end,root,s,[lite,windows])
        for row,nxt in zip(levels,levels[1:]):
            y=row[0][1]
            for j in range(len(row)-1):
                quad=[world(p) for p in (row[j],row[j+1],nxt[j+1],nxt[j])]
                n=(s*.58,.7 if y>1.13 else -.52,1)
                if lo<=y<hi and j<6:
                    m.face(quad,'1d384b78','glass',n)
                    m.face([(x,y,z-.006) for x,y,z in quad],'86b4c820','glass',mul(n,-1))
                    continue
                col=white
                if k==0:
                    if lo-.036<=y<hi+.036 and j<8:col=black
                if k==1 and j<9 and y>=.773:col=red
                if k==2 and y>=1.269 and (j<9 or y>=3.322):col=black
                if j<7 and lo-.036<=y<hi+.036:col='0c151c'
                if y<.68 and j>10:col='a6b2b6' if k!=2 else '253039'
                shell(quad,col,n,_lining(y,j<9))
        m.face([world(p) for p in levels[0]]+[(0,hs[0],end-levels[0][-1][2])],'35424c',normal=(0,-1,0))
        for row,nxt in zip(levels,levels[1:]):
            if row[0][1]>=.91:break
            x,y,z=world(row[-1]);X,Y,Z=world(nxt[-1])
            m.face([(0,y,z),(x,y,z),(X,Y,Z),(0,Y,Z)],'4a5660',normal=(0,-1,-1))
        # Recessed jamb, inner gasket, demisters, padded sill.
        il,ih=hs.index(lo),hs.index(hi)
        outline=levels[il][:7]+[r[6] for r in levels[il+1:ih+1]]+levels[ih][5::-1]
        for a,b in zip(outline,outline[1:]):
            u,v=world(a),world(b)
            m.face([u,v,_inside(v,root),_inside(u,root)],black,'interior',(-u[0],2.6-u[1],0))
            m.rod(u,v,.009,'28313b',n=5)
        _furnish(m,root,root+desk,[world(p) for p in levels[hs.index(3.322)]],s,
                 [world(p) for p in levels[il][:10]])
        def sidept(d,y,lift=.009):
            return add(sample(d,y,2),(s*lift,0,.28*lift))
        def pane(poly,amt):return [sidept(d,y,amt) for d,y in poly]
        for poly in (lite,windows):
            x=sum(p[0] for p in poly)/len(poly); y=sum(p[1] for p in poly)/len(poly)
            rim=[(x+1.084*(d-x),y+1.097*(h-y)) for d,h in poly]
            _seal(m,pane(rim,.013),pane(poly,.016),s,root)
        for w,h,c,r in [(.619,1.934,'455060',.013),(.653,1.992,'a8b1b7',.007)]:
            ringpts=pane(_round(crewz,2.061,w,h,.047),.012)
            for i,u in enumerate(ringpts):m.rod(ringpts[i-1],u,r,c,n=5)
        m.box(s*1.425,1.075,end-crewz-.34,s*1.475,1.104,end-crewz+.34,'b6c4c8')
        m.box(s*1.424,1.728,end-crewz-.285,s*1.447,1.82,end-crewz-.184,'677681')
        m.box(s*1.443,1.749,end-crewz-.289,s*1.462,1.774,end-crewz-.132,'ced8db')
        for d in (crewz-.391,crewz+.392):
            m.rod((s*1.454,1.376,end-d),(s*1.454,2.18,end-d),.016,'a2afb5@metal')
            for y in (1.376,2.18):m.rod((s*1.422,y,end-d),(s*1.454,y,end-d),.019,'545f6b')
        def path(points,r,c,lift=.015):
            pts=[add(sample(x,y),(s*lift*.52,0,lift)) for x,y in points]
            for a,b in zip(pts,pts[1:]):m.rod(a,b,r,c,n=6)
        if k==0:
            for p0,p1,c in [(1.54,1.73,'f49523'),(1.73,2.89,'202933')]:
                a=2.44 if p0>1.6 else 2.25
                points=[(a,p0),(a+.17,p1),(nose,p1),(nose,p0)]
                shell(pane(points,.005),c,(s,0,0),coat=True)
            # Orange waist stripe wraps the tip, lower over the coupler than on the shoulder.
            for i in range(36):
                def coord(t,a):
                    x=sin(t*pi*.5)*1.42
                    y=1.06+.48*x**3/1.42**3+a*(.096+.094*t)
                    if t==1:return sidept(2.25+.17*a,y,.006)
                    return add(sample(x,y),(s*.013*t,0,.013*(1-t)))
                m.face([coord(i/36,0),coord(i/36,1),coord((i+1)/36,1),coord((i+1)/36,0)],'f49523',normal=(s,0,1))
            path([(0,1.604),(.22,1.599),(.44,1.577),(.636,1.525),(.788,1.418),(.871,1.21),(.869,.942),(.798,.704),(.721,.548),(.551,.422)],.009,'475663')
        elif k==1:
            for low,high in ((1.18,1.26),(1.31,1.54)):
                m.face(pane([(4.29,low),(4.65,high),(nose,high),(nose,low)],.007),red,normal=(s,0,0))
            path([(i*.075,1.649+.032*(i/14)**2) for i in range(15)],.011,'444453')
            path([(1.05,1.681),(1.124,1.498),(1.163,1.117),(1.119,.868),(.885,.712),(.378,.659),(0,.646)],.009,'7a868d')
        else:
            path([(0,1.642),(.334,1.638),(.698,1.584),(.868,1.526),(.92,1.403),(.916,1.061),(.793,.692),(.502,.459),(0,.394)],.007,'606975')
        # Wipers, hinge bosses and a second fine arm under each blade.
        path([(.953,lo+.16),(.81,lo+.118),(.465,lo+.056),(.229,lo+.038)],.012,'131c22',.042)
        path([(.34,lo+.043),(.55,lo+.158),(.754,lo+.293),(.941,lo+.424)],.017,'182329',.048)
        path([(.94,lo+.195),(.66,lo+.109),(.283,lo+.065)],.008,'313942',.053)
        def lamp(x,y,r,typ):
            p=sample(x,y)
            vec=unit((s*x*.47,.26 if k==0 else .89,1))
            for lift,scale,col in [(0,1.27,'122031'),(.011,1.09,'8c98a0'),(.019,.91,'445865'),(.024,.76,'152027')]:
                m.disc(add(p,mul(vec,.02+lift)),vec,r*scale,col,n=14)
            m.disc(add(p,mul(vec,.052)),vec,r*.688,'f5f8e5' if typ=='headlight' else 'f32321',typ,n=15)
            m.disc(add(p,mul(vec,.055)),vec,r*.96,'a9e9fb33','glass',n=15)
        if k!=2:
            x,y=(.806,1.94) if k==0 else (.813,1.949)
            for amount,col,d in [(1.05,'495b63',.01),(1,'21313e',.016)]:
                outline=_round(x,y,.572*amount,.288*amount,.123)
                path2=[add(sample(a,b+(.55 if k==0 else .132)*(a-x)),(s*d,0,d)) for a,b in outline]
                for a,b in zip(path2,path2[1:]+path2[:1]):
                    m.face([add(sample(x,y),(s*d,0,d)),a,b],col,normal=(s,.4,1))
            lamp(x+.082,y+.039,.094,'headlight')
            lamp(x-.087,y-.041,.062,'taillight')
            if k==1:lamp(.747,3.187,.143,'headlight')
        else:
            lamp(.937,1.948,.052,'headlight');lamp(.792,1.899,.042,'taillight')
            path([(.588,1.858),(.69,1.869),(.853,1.91),(1.026,2.009)],.012,'9dc2d3')
        if s>0:
            if k==0:
                m.box(-.281,3.024,end-1.325,.281,3.392,end-.861,'172333')
                for x in (-.119,.119):
                    m.disc((x,3.206,end-.851),(0,0,1),.091,'9d8d63',n=16)
                    m.disc((x,3.206,end-.844),(0,0,1),.074,'fff0ac','headlight',n=16)
                m.label([add(sample(x,y),(0,0,.036)) for x,y in ((-.238,2.018),(-.238,1.848),(.238,1.848),(.238,2.018))],
                        'TRA','454f5b',white,font='din')
            elif k==1:
                m.label([add(sample(x,y),(0,0,.03)) for x,y in ((-.219,3.25),(-.219,3.094),(.219,3.094),(.219,3.25))],
                        '自強號','ffd587','252431','light')
