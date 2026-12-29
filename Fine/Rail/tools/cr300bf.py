"""Production CR300BF. The blue shell and the centre mask share a single loft."""
from math import cos, sin, pi
from mesh import add, mul, sub
from detail.parts import bend
from cr300af import _Canopy, _fit_cab, _resample

NOSE = 8.10
SKY, BRONZE, BELT = '97c3ed', 'cb8836', '16212b'
BANDS = [(1.565, SKY), (1.638, BRONZE), (1.746, SKY),
         (1.833, BRONZE), (2.853, BELT), (3.09, SKY)]

# From the cab bulkhead forward: length, half-width, skirt bottom, skirt top,
# break at the shoulder, half-width of the black hood, hood rim and crown.
# The forward bogie sits under the shallower, straight part of the skirting.
SHAPE = [
    (0,    1.420, .38, .91, 3.09,  .870, 3.582, 3.616),
    (.80,  1.420, .38, .91, 3.09,  .870, 3.582, 3.616),
    (1.06, 1.420, .59, .91, 3.09,  .877, 3.579, 3.613),
    (1.28, 1.420, .65, .91, 3.05,  .898, 3.566, 3.605),
    (1.95, 1.420, .65, .91, 2.937, .969, 3.511, 3.576),
    (2.46, 1.419, .65, .91, 2.778,1.019, 3.425, 3.518),
    (2.94, 1.415, .65, .91, 2.585,1.047, 3.312, 3.429),
    (3.52, 1.405, .65, .91, 2.357,1.052, 3.159, 3.289),
    (4.06, 1.389, .65, .91, 2.165,1.039, 2.995, 3.125),
    (4.65, 1.365, .65, .90, 1.945,1.004, 2.790, 2.925),
    (5.03, 1.341, .62, .88, 1.806, .968, 2.646, 2.780),
    (5.32, 1.324, .39, .85, 1.711, .936, 2.526, 2.663),
    (5.72, 1.293, .35, .79, 1.572, .884, 2.351, 2.488),
    (6.17, 1.248, .34, .71, 1.445, .819, 2.148, 2.280),
    (6.60, 1.184, .36, .61, 1.324, .746, 1.938, 2.073),
    (6.95, 1.095, .41, .54, 1.238, .667, 1.776, 1.900),
    (7.20, 1.006, .46, .55, 1.180, .595, 1.661, 1.769),
    (7.46,  .879, .52, .60, 1.122, .507, 1.550, 1.640),
    (7.68,  .719, .60, .66, 1.069, .401, 1.463, 1.514),
    (7.82,  .587, .68, .73, 1.031, .286, 1.403, 1.431),
    (7.92,  .471, .75, .79, 1.007, .161, 1.351, 1.363),
    (7.96,  .409, .79, .83, 1.001, .046, 1.324, 1.325),
    (8.04,  .283, .87, .90,  .996, .073, 1.242, 1.245),
    (8.09,  .135, .94, .96, 1.005, .032, 1.141, 1.143),
    (8.10,  .018,1.02,1.03, 1.042, .004, 1.065, 1.066),
]

def section(data):
    t, w, base, grey, shoulder, edge, rim, roof = data
    # Cross sections of the fairing become more elliptical near the clamshell.
    k = max(0, min(1, (t-4.7)/2.4))
    p = [(0,base),(.70*w,base),(.888*w,base+(grey-base)*.19),
         (.965*w, base+(grey-base)*.57), ((1-.025*k)*w,grey),
         ((1-.007*k)*w,grey+.51*(shoulder-grey)), (w,shoulder)]
    if t>6.35:
        # Blend the planar sill into the elliptical coupling hatch. Neither
        # the windscreen station table nor the upper hood is displaced.
        t0=min(1.,(t-6.35)/1.34)
        f=t0*t0*(3-2*t0)
        for j in range(1,6):
            r=pi*j/12
            x,y=p[j]
            p[j]=x+(w*sin(r)-x)*f,y+(shoulder-(shoulder-base)*cos(r)-y)*f
    if t <= .8:
        p += [(1.417,3.175),(1.38,3.322),(1.281,3.454),(1.116,3.54)]
    else:
        for a in (.245,.52,.83,1.115):
            p.append((edge+(w-edge)*cos(a),shoulder+(rim-shoulder)*sin(a)))
    p += [(edge+.035*(w-edge), rim-.021*(rim-shoulder)),(edge,rim)]
    for f in (.817,.58,.29,0):
        p.append((f*edge,roof-(roof-rim)*f*f))
    if not t:
        p[11] = (.993,3.561)
        p[13:15] = [(.69,3.595),(.51,3.608)]
        p[15] = (.255,3.612)
    return [(t,x,y) for x,y in p]


def _det(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


class Surface:
    """Cut each painted polygon at panel edges so it follows the actual facets."""
    def __init__(self, m, root, s, panels, top, canopy):
        self.canopy=canopy
        self.m, self.s, self.root, self.top = m, s, root, top
        self.normal = (0,1,0) if top else (s,0,0)
        self.triangles = []
        for quad in panels:
            for a,b,c in ((quad[0],quad[1],quad[2]), (quad[0],quad[2],quad[3])):
                if not top:
                    a,b,c = [(t,y,x) for t,x,y in (a,b,c)]
                area = _det(a,b,c)
                if abs(area)<1e-9:
                    continue
                if area<0:
                    b,c = c,b
                self.triangles.append((a,b,c,abs(area),min(a[1],b[1],c[1]),max(a[1],b[1],c[1])))

    def _at(self, a,b,c,area,p,lift):
        u,v = _det(a,p,c)/area, _det(a,b,p)/area
        h = a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])+lift
        x,y = (p[1],h) if self.top else (h,p[1])
        return self.s*x,y,self.root+p[0]

    def point(self,p,lift):
        for a,b,c,area,lo,hi in self.triangles:
            if lo<=p[1]<=hi and a[0]<=p[0]<=max(b[0],c[0]):
                if min(_det(a,b,p),_det(b,c,p),_det(c,a,p))>=-1e-9:
                    return self._at(a,b,c,area,p,lift)
        raise ValueError(p)

    def paint(self,poly,color,lift=.006,group='body'):
        lo,hi = min(poly)[0],max(poly)[0]
        left,right = min(p[1] for p in poly),max(p[1] for p in poly)
        for a,b,c,area,mn,mx in self.triangles:
            if hi<=a[0] or lo>=max(b[0],c[0]) or right<=mn or left>=mx:
                continue
            cut = poly
            for u,v in ((a,b),(b,c),(c,a)):
                result=[]
                p=cut[-1]
                d=_det(u,v,p)
                for q in cut:
                    e=_det(u,v,q)
                    if (d<0) != (e<0):
                        result.append(add(p,mul(sub(q,p),d/(d-e))))
                    if e>=0:
                        result.append(q)
                    p,d=q,e
                cut=result
                if len(cut)<3:
                    break
            if len(cut)>=3:
                pts=[self._at(a,b,c,area,p,lift) for p in cut]
                self.canopy.panel(pts,color,group,self.normal)

    def ribbon(self,rows,col,lift=.006,group='body'):
        for (t,l,h),(u,a,b) in zip(rows,rows[1:]):
            self.paint([(t,l),(t,h),(u,b),(u,a)],col,lift,group)


def _sides(m,s,root,skin):
    # Two gold waist lines. The upper one ends with the dark coach band.
    skin.ribbon([(0,1.565,1.638),(3.05,1.565,1.638),(4.25,1.58,1.654),
                 (5.29,1.571,1.643),(6.19,1.535,1.591),(6.804,1.485,1.485)],BRONZE)
    skin.paint([(0,1.746),(4.175,1.746),(4.075,1.833),(0,1.833)],BRONZE)
    skin.paint([(0,1.833),(0,2.853),(2.823,2.853),(2.934,2.814),
                (3.078,2.706),(4.075,1.833)],BELT)

    # Swept gold wedge and the set-in driver's side light.
    def wing(rows):
        return [(2.78+.89*(t-2.78),*(v-.019 if len(yz)==2 else
                                   2.47+.903*(v-2.54) for v in yz)) for t,*yz in rows]
    skin.ribbon(wing([(2.799,3.23,3.23),(3.355,2.809,3.125),(3.953,2.337,2.984),
                 (4.258,2.123,2.894),(4.465,2.044,2.829),(4.757,2.021,2.727),
                 (5.35,1.991,2.508),(6.05,1.942,2.23),(6.77,1.807,1.916),
                 (7.115,1.747,1.747)]),'e2a852')
    skin.paint(wing([(3.604,3.046),(3.505,3.013),(3.566,2.905),(4.183,2.314),
                (4.409,2.198),(4.714,2.145),(5.122,2.154),(5.458,2.211),
                (5.585,2.287),(5.574,2.398),(5.431,2.511),(5.030,2.69),
                (4.394,2.906),(3.894,3.008)]),'111b24',.016)
    skin.ribbon([(0,.992,1.004),(3.46,.992,1.004),(5.70,.978,.990),
                 (5.84,.971,.983)],'526a7e')
    skin.paint([(5.823,.807),(5.84,.807),(5.84,.983),(5.823,.983)],'526a7e')
    # Driver's access door is fixed, with an oval window and two locks.
    for z in (.37,1.236):
        m.box(1.427*s,1.064,root+z,1.437*s,3.105,root+z+.019,'313e49')
    for h in (1.046,3.105):
        m.box(1.427*s,h,root+.37,1.437*s,h+.025,root+1.255,'313e49')
    m.box(s*1.421,3.165,root+.303,s*1.473,3.197,root+1.33,'516478')
    for size,x,color in ((.197,1.433,'0c141e'),(.178,1.435,'657180')):
        p=[]
        for i in range(32):
            a=i*pi/16
            p.append((s*x,2.505+size*sin(a)+(.142 if i<16 else -.142),
                      root+.823+size*cos(a)))
        skin.canopy.panel(p,color,normal=(s,0,0))
    for h in (1.575,2.164):
        m.disc((s*1.44,h,root+1.118),(s,0,0),.047,'263542',n=8)
        m.disc((s*1.444,h,root+1.118),(s,0,0),.025,'cad4d7',n=8)
    uv=m.atlas.lettering('CR300BF-3008','19282f',SKY,'din')
    def stamp(t,y):
        u=.5-s*(t-4.51)/1.36
        v=.5-(y-1.29)/.166
        return (uv[0][0]+u*(uv[3][0]-uv[0][0]),uv[0][1]+v*(uv[1][1]-uv[0][1]))
    joints=(3.83,4.06,4.65,5.03,5.19)
    for u,v in zip(joints,joints[1:]):
        p=[(u,1.207),(u,1.373),(v,1.373),(v,1.207)]
        m.face([skin.point(q,.007) for q in p],None,normal=(s,0,0),uv=[stamp(*q) for q in p])


def desk(key):
    return 4.11,0.


def front(m,root,end):
    assert abs(end-root-NOSE)<.0001
    _fit_cab(m,root,desk(None)[0],5.893,.626)
    curves=[section(d) for d in _resample(SHAPE)]
    # Preserve exact material and decal break points on the upper bonnet.
    from detail.loft import rounded,split_seal
    curves=[rounded(row[:7],[3,2,2,2,2,2])[:-1]+row[6:] for row in curves]
    # The pilot looks through a single broad bowed windscreen. Carry its
    # lower rim down the long blue fairing to the actual line of sight.
    screen=[(2.464,0),(2.464,.61),(2.54,.794),(2.757,.873),(3.5,.905),
            (4.526,.853),(5.06,.788),(5.439,.698),(5.66,.625),
            (5.778,.534),(5.842,.398),(5.866,.219),(5.872,0)]
    quarter=[(2.78+.89*(t-2.78),2.47+.903*(y-2.54)) for t,y in
             [(3.76,2.945),(4.237,2.387),(4.472,2.256),(4.813,2.228),
              (5.207,2.257),(5.369,2.334),(5.266,2.46),(4.716,2.678),
              (4.03,2.884)]]
    port=[(.823+.167*cos(j*pi/14),2.505+.167*sin(j*pi/14)+.142*d)
          for d in (1,-1) for j in range(0 if d>0 else 14,15 if d>0 else 29)]
    bands=[j for j,k in enumerate((3,2,2,2,2,2)) for _ in range(k)]+list(range(6,16))
    for s in (-1,1):
        cab=_Canopy(m,root,s,screen,quarter,port)
        def world(p):
            t,x,y=p
            return (s*x,y,root+t)
        body,hood=[],[]
        for i,(p,q) in enumerate(zip(curves,curves[1:])):
            if p[0][0]==6.95:
                # Follow the surface with a constant-diameter rubber seal,
                # including where the joint turns under the fairing.
                bend(m,[(s*x*1.0018,y+.002*(y-1.18),root+z+.002)
                         for z,x,y in p],.0047,'53667a',g='body',n=6)
            for n,j in enumerate(bands):
                surf=[p[n],p[n+1],q[n+1],q[n]]
                c=SKY
                if j<4 and p[0][0]<6.95:
                    c=('394551','515d66','697883','788792')[j]
                elif j==11 and p[0][0]<7.96:
                    c='dc9f50'
                elif j>=12 and p[0][0]<7.96:
                    c='111b24' if p[0][0]>.8 else '495761'
                order=(0,1,2,3) if s>0 else (0,3,2,1)
                cab.panel([world(surf[jj]) for jj in order],c,shell=True)
                if 3<=j<=11:
                    body.append(surf)
                if j>=11:
                    hood.append(surf)
        if s>0:
            tip=[p for p in curves if p[0][0]>=6.95]
            path=[world(p[-1]) for p in tip]+[world(p[0]) for p in reversed(tip)]
            split_seal(m,path,end,'3b5369',.0051,.0036)
        m.face([world(v) for v in curves[-1]],SKY,normal=(0,0,1))
        _sides(m,s,root,Surface(m,root,s,body,False,cab))
        _hood(m,s,root,Surface(m,root,s,hood,True,cab))
        cab.reveal()


def _hood(m,s,root,h):
    # Windshield gasket, shaded brow and single wide pane.
    h.ribbon([(2.09,0,.397),(2.202,0,.782),(2.4,0,.897),(2.95,0,.96),
              (4.16,0,.953),(4.819,0,.887),(5.101,0,.83),(5.464,0,.752),
              (5.754,0,.666),(5.94,0,.495),(6.014,0,0)],'0a1117')
    h.ribbon([(2.396,0,.6),(2.48,0,.801),(2.744,0,.904),(3.50,0,.934),
              (4.526,0,.878),(5.065,0,.809),(5.45,0,.724),(5.674,0,.652),
              (5.806,0,.551),(5.875,0,.411),(5.931,0,0)],'455968',.011)
    # Recessed upper high beam.
    h.ribbon([(1.406,0,.24),(1.576,0,.402),(1.968,0,.398),(2.039,0,.32)],
             '394751',.018)
    h.ribbon([(1.545,0,.23),(1.667,0,.334),(1.953,0,.306)],
             '0b131a',.029)
    h.ribbon([(1.704,.012,.22),(1.777,.012,.281),(1.91,.012,.26)],
             'fff5cf',.04,'headlight')

    # Gold Chinese railway emblem. Its arc and foot are mirrored at x=0.
    for i in range(13):
        a,b=i*.062*pi,(i+1)*.062*pi
        def pt(u,r):
            return (6.435-r*1.46*cos(u),r*sin(u))
        h.paint([pt(a,.173),pt(b,.173),pt(b,.227),pt(a,.227)],'f2b752',.015)
    h.ribbon([(6.362,0,.091),(6.457,0,.091),(6.475,0,.033),
              (6.733,0,.033),(6.75,0,.148),(6.82,0,.148)],'f2b752',.015)

    # Tapered, silver-lined lamp trays. Each has a bank of marker diodes and
    # a pair of white or red projectors selected by MTR's direction groups.
    h.ribbon([(5.49,.739,.749),(5.66,.549,.79),(6.06,.436,.733),
              (6.64,.376,.64),(6.856,.4,.556),(6.901,.425,.486)],'394955',.01)
    h.ribbon([(5.61,.674,.723),(5.817,.525,.736),(6.148,.457,.684),
              (6.658,.406,.597),(6.805,.441,.545)],'93a4ad',.018)
    h.ribbon([(5.66,.668,.709),(5.826,.564,.709),(6.038,.522,.668),
              (6.058,.527,.635)],'334451',.026)
    for i in range(3):
        u=5.772+.093*i
        a=.599-.028*i
        h.ribbon([(u,a,a+.076),(u+.057,a-.011,a+.065)],'e1faff',.036,'headlight')
    for t,x in ((6.245,.563),(6.561,.515)):
        for r,c,lift,g in ((.107,'39434b',.026,'body'),(.095,'cbdadc',.029,'body'),
                            (.085,'14283b',.032,'body'),(.072,'fff2cf',.036,'headlight'),
                            (.076,'ff2533',.036,'taillight')):
            h.paint([(t+1.405*r*cos(j*pi/10),x+r*sin(j*pi/10)) for j in range(20)],c,lift,g)

    # Twin sprung wipers. The two blades park outboard to clear the
    # standing sight line. Small links bridge the gap to the curved glass.
    def pt(t,x,d=.049):return h.point((t,x),d)
    pivot=pt(5.942,.145,.089)
    m.rod(pt(5.942,.145,.012),pivot,.051,'111920',n=10)
    m.rod(pivot,pt(5.942,.145,.104),.028,'a8b6bc@metal',n=10)
    for n in (-1,1):
        arm=[pt(5.942,.145+n*.021,.078),pt(5.595,.313+n*.021,.068),
             pt(5.281,.445+n*.021,.069)]
        for a,b in zip(arm,arm[1:]):
            m.rod(a,b,.011,'1c2932',n=7)
    for t,x in ((5.28,.446),(4.94,.497),(5.55,.403)):
        m.rod(pt(t,x,.02),pt(t,x,.077),.018,'566574',n=8)
    path=[pt(4.465+j*.147,.576-j*.023) for j in range(9)]
    for a,b in zip(path,path[1:]):
        m.rod(a,b,.016,'101a22',n=7)
