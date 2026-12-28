"""Type 25 passenger stock. Body and floor coordinates follow coaches.py.
The sleeper passage is on +X. Number plates and destination boards are decorative.
"""
from math import sqrt
from coaches import (W, GREEN, YELLOW, CREAM, rounded, softcorners, side, stripe, wall,
                     floor, passenger_door, end_wall, roof, underframe)
from running import DARK, STEEL, BLACK, EDGE, coupler

LENGTH = 25.5
END = LENGTH/2 - .375
DOOR = END - 1.208
CABIN = 9.68
I = 'interior'
WHITE = 'e7ebea'
COBALT = '15539b'
INDIGO = '314962'
# Shared woven linen, upholstery and real wood veneers across the 25-series.
# Keep finishes common with the emu saloon so the atlas stores each once.
WOOD='9a694a@wood'
LINEN='e8e4d4@fabric'
METAL='a4b2bb@metal'
MATTING='7b8589@rubber'
JADE='386c65@leather'
CHERRY='803f43@fabric'
BLUE_SEAT='344f72@fabric'
RUSSET='995b40@leather'
RUG='556774@fabric'
RUNNER='414951@rubber'
TWEED='c0b092@fabric'
DARK_OAK='77503d@wood'
TEAL='508180@fabric'


def profiled(m,left,right,z,d,shape):
    """A cushion extruded across a seat bank, shaped in the vertical plane.
    Each profile point has the finish of the facet that starts there.
    """
    a,b=sorted([left,right])
    def end(x):
        return [(x,y,z+u*d) for u,y,_ in shape]
    for x,s in [(a,-1),(b,1)]:
        m.face(end(x),shape[0][2],I,(s,0,0))
    p,q=end(a),end(b)
    interior=(0,sum(v[1] for v in p)/len(p),sum(v[2] for v in p)/len(p))
    for j in range(len(p)):
        n=(0,.5*(p[j][1]+p[j-1][1])-interior[1],.5*(p[j][2]+p[j-1][2])-interior[2])
        m.face([p[j-1],p[j],q[j],q[j-1]],shape[j-1][2],I,n)


def pillow(m,x,z,y,w,h,loft=.096):
    """Bowed, tucked ends with a slightly raised central crown."""
    points=[(-.5,-.395),(-.44,-.5),(.44,-.5),(.5,-.395),
            (.5,.395),(.44,.5),(-.44,.5),(-.5,.395)]
    rim=[(x+i*w,y,z+j*h) for i,j in points]
    top=[(x+i*w*.835,y+loft*(.76 if abs(i)==.5 else .86),z+j*h*.82) for i,j in points]
    for k in range(8):
        m.face([rim[k-1],rim[k],top[k],top[k-1]],LINEN,I,(0,1,0))
        m.face([top[k-1],top[k],(x,y+loft,z)],LINEN,I,(0,1,0))


def _cotton(m,x1,x2,bottom,z,w,ink):
    """Duvet with a low crown, turned edge and a folded contrasting border."""
    u,v=z-w,z+w
    layer=bottom+.061
    high=layer+.017
    a=x1+(x2-x1)*.143
    m.face([(x1,layer,u),(a,high,u),(a,high,v),(x1,layer,v)],LINEN,I,(0,1,0))
    m.face([(a,high,u),(x2,layer,u),(x2,layer,v),(a,high,v)],ink,I,(0,1,0))
    for x,s in [(x1,-1),(x2,1)]:
        m.face([(x,bottom,u),(x,bottom,v),(x,layer,v),(x,layer,u)],ink,I,(s,0,0))
    for t,s in [(u,-1),(v,1)]:
        m.face([(x1,bottom,t),(x2,bottom,t),(x2,layer,t),(a,high,t),(x1,layer,t)],ink,I,(0,0,s))
    # Delicate woven band across the turn-down.
    m.face([(a-.041,high-.002,u),(a-.029,high-.001,u),
            (a-.029,high-.001,v),(a-.041,high-.002,v)],ink,I,(0,1,0))


def _carpet(m,x,X,length,material):
    # Keep the apparent weave at a uniform pitch down the corridor.
    sections=round(length*2/1.28)
    for j in range(sections):
        a=-length+length*2*j/sections
        b=-length+length*2*(j+1)/sections
        m.face([(x,1.005,a),(X,1.005,a),(X,1.005,b),(x,1.005,b)],material,I,(0,1,0))

# The green cars line up with the existing YZ25G. 25K and 25T wear their
# respective earlier liveries with contrasting window panels.
PAINT = {
    'g': [(.939,GREEN),(.992,'163c2f'),(1.452,GREEN),(1.505,YELLOW),
          (2.996,GREEN),(3.046,YELLOW),(3.09,GREEN)],
    'k': [(1.002,'163966'),(1.535,COBALT),(1.583,WHITE),(1.64,'c93438'),
          (2.977,WHITE),(3.09,COBALT)],
    't': [(.973,'8d9a9f'),(1.491,WHITE),(1.538,INDIGO),(1.603,WHITE),
          (2.919,INDIGO),(3.09,WHITE)],
}
STOCK = {'yz':'硬座','rz':'软座','yw':'硬卧','rw':'软卧','ca':'餐车','xl':'行李车'}
SERIAL = {'yz':'351325','rz':'110326','yw':'671445','rw':'553120',
          'ca':'897231','xl':'205318'}
MODELS = {}
for _f, _paint in [('g','绿皮'),('k','蓝白'),('t','黛青')]:
    for _role, _name in STOCK.items():
        if _role=='yz' and _f=='g':
            continue
        for _suffix in (['_front','','_tail'] if _role=='yz' else ['']):
            _desc = {'_front':' · 机后车','_tail':' · 尾车','':' · 中间车' if _role=='yz' else ''}[_suffix]
            MODELS[_role+'25'+_f+_suffix] = (
                LENGTH, 9, _suffix!='_front', _suffix!='_tail',
                '25'+_f.upper()+' '+_paint+_name+_desc)


class _Paint:
    """Reuse the working moving leaf, sill, door reference and end bellows."""
    def __init__(self, mesh, family):
        self.mesh = mesh
        self.col = {'g':GREEN, 'k':WHITE, 't':WHITE}[family]
        self.doors = mesh.doors

    def __getattr__(self, key):
        return getattr(self.mesh, key)

    def box(self, x,y,z,X,Y,Z,c,g='body'):
        if c in [GREEN,'34483d'] and self.col != GREEN:
            c = self.col
        self.mesh.box(x,y,z,X,Y,Z,c,g)

    def face(self,points,c,g='body',normal=None,uv=None):
        if c!=YELLOW or self.col==GREEN:
            self.mesh.face(points,c,g,normal,uv=uv)


def _bays(n, span=CABIN*2):
    return [(i-(n-1)*.5)*span/n for i in range(n)]


def _tables(f):
    return [8.665-1.94*i for i in range(5 if f=='t' else 6)]


def _openings(f,role,s):
    """Window centre, clear frame width, type. The galley faces the -X side."""
    if role=='ca':
        dining=[(z,1.38,'curtain') for z in _tables(f)]
        service=[(-8.91,.68,'frost'),(-7.37,.77,'frost'),(-5.32,.79,'frost'),
                 (-3.63,.75,'clear')] if s<0 else [
                     (z,1.16,'clear') for z in [-8.64,-6.85,-5.06,-3.27]]
        if f=='t':
            service.append((-1.35,.89,'clear'))
        return sorted(dining+service)
    if role=='xl':
        return [(z, w, kind) for z, w, kind in [
            (-9.05,.79,'frost'),(-7.66,1.02,'clear'),(-5.44,1.98,'cargo'),
            (-2.48,.74,'barred'),(0,.74,'barred'),(2.48,.74,'barred'),
            (5.44,1.98,'cargo'),(7.67,1.18,'clear'),(9.16,.67,'frost')]]
    count,width = {'yz':(12,1.22),'rz':(9,1.49),'rw':(9,1.37),'yw':(11,1.15)}[role]
    if s>0 and role in ('rw','yw'):
        width += .08
    return [(z,width,'curtain') for z in _bays(count)]


def _window(m,f,s,z,w,kind):
    sealed=f=='t'
    y,h=2.282, .968 if sealed else 1.046
    if kind in ('frost','barred'):
        y,h=2.412,.786
    radius = .117 if sealed else .058
    rim=PAINT[f][-2][1] if f!='g' else GREEN
    def ring(width,height,r,x):
        return [(s*x,b,a) for a,b in softcorners(z,y,width,height,r)]
    out=ring(w,h,0,W)
    cut=ring(w,h,radius,W)
    lip=ring(w-.081,h-.081,radius*.72,W-(.006 if sealed else .022))
    inside=ring(w-.081,h-.081,radius*.72,W-.094)
    back=ring(w,h,0,W-.094)
    for a,b,c,d,g in [(out,cut,rim,s,'body'),
                      (cut,lip,BLACK if sealed else METAL,s,'body'),
                      (back,inside,'a19a8d',-s,I),
                      (lip,inside,'374451',0,I)]:
        for j in range(len(a)):
            pts=[a[j-1],a[j],b[j],b[j-1]]
            m.face(pts,c,g,(d,0,0) if d else (0,y-pts[0][1],z-pts[0][2]))
    frost=kind=='frost'
    m.face(lip,'8ba5ad' if frost else ('173349a6' if sealed else '3257658c'),
           'body' if frost else 'glass',(s,0,0))
    m.face(inside,'c7d3d0' if frost else '8fa7b63c',I if frost else 'glass',(-s,0,0))
    stripe(m,s,z-w/2+.15,z+w/2-.15,y+h/2-.099,y+h/2-.064,'a6c9ce62',W-.003,'glass')
    if not sealed:
        m.box(s*(W-.095),y+.127,z-w/2,s*(W+.006),y+.165,z+w/2,'7f8b91')
        m.box(s*(W-.095),y-h/2-.013,z-w/2,s*(W+.023),y-h/2+.026,z+w/2,METAL)
    if kind=='barred':
        for j in [-1,0,1]:
            m.box(1.433*s,y-.343,z+j*.148-.011,1.448*s,y+.343,z+j*.148+.011,STEEL)
    if kind=='curtain':
        # Pleated drapes and tie-backs sit behind the glazing, visible from both sides.
        fabric=TWEED if f!='k' else RUG
        for d in [-1,1]:
            edge=z+d*w/2
            for sign in [-1,1]:
                a=edge+d*.038
                b=edge-d*(.095 if sign==1 else .056)
                p=[(s*1.299,y,a),(s*1.299,y,b),(s*1.288,y+.54*sign,edge-.136*d),
                   (s*1.288,y+.54*sign,a)]
                for t in [-1,1]:
                    m.face(p,fabric,I,(s*t,0,0))
            m.box(s*1.282,y-.032,edge+d*.035,s*1.307,y+.023,edge-d*.092,'857256',I)
            # Narrow gathered pleat at the edge of each drape.
            for sign in [-1,1]:
                m.face([(s*1.287,y,edge-.039*d),(s*1.286,y,edge-.018*d),
                        (s*1.268,y+.53*sign,edge-.037*d),(s*1.287,y+.53*sign,edge-.073*d)],
                       '847355' if f!='k' else '36485b',I,(-s,0,0))


def _cargo(m,f,s,z):
    # Static sliding freight hatch. Only the two passenger vestibules animate.
    m.box(s*1.327,.962,z-1.033,s*1.449,3.062,z+1.033,DARK)
    lo=1.005
    for hi,c in PAINT[f]:
        if hi>lo:
            stripe(m,s,z-.986,z+.986,lo,min(hi,3.024),c,1.454)
            lo=hi
    for d in [-1,1]:
        u=z+d*.46
        for j,col in enumerate([METAL,BLACK,'294355']):
            m.face([(s*(1.458+j*.004),y,t) for t,y in rounded(u,2.364,.668-j*.055,.67-j*.055,.057)],col,'body',(s,0,0))
        for k in [-1,0,1]:
            m.box(s*1.464,2.08,u+.143*k-.013,s*1.48,2.656,u+.143*k+.013,METAL)
        m.box(s*1.46,1.2,z+.788*d,s*1.493,1.731,z+.833*d,EDGE)
        m.box(s*1.465,1.156,z+.095*d,s*1.474,1.79,z+.124*d,STEEL)
    for y in [.977,3.057]:
        m.box(s*1.411,y-.041,z-1.129,s*1.499,y+.035,z+1.337,STEEL)
    m.box(s*1.454,1.464,z-.247,s*1.49,1.551,z+.111,DARK)
    m.box(s*1.295,1.016,z-.96,s*1.326,3.041,z+.96,'8a989d',I)
    for j in range(-4,5):
        m.box(s*1.279,1.064,z+j*.204,s*1.295,2.955,z+j*.204+.024,'687781',I)
    m.box(s*1.26,1.991,z-.89,s*1.291,2.731,z+.89,'354e59',I)


def _sidewall(m,f,role,s):
    lo,hi=1.759,2.805
    base={'g':GREEN,'k':WHITE,'t':INDIGO}[f]
    limit=DOOR-.493
    for a,b in [(-END,-DOOR-.493),(-limit,limit),(DOOR+.493,END)]:
        prev=.91
        for top,c in PAINT[f]:
            if prev<lo:
                wall(m,s,a,b,prev,min(top,lo),c)
            if top>hi:
                wall(m,s,a,b,max(prev,hi),top,c)
            prev=top
        pos=a
        for z,w,kind in _openings(f,role,s) if a==-limit else []:
            u,v=z-w/2,z+w/2
            wall(m,s,pos,u,lo,hi,base)
            if kind=='cargo':
                wall(m,s,u,v,lo,hi,base)
                _cargo(m,f,s,z)
            else:
                bottom,top=(2.019,2.805) if kind in ('frost','barred') else (
                    (1.798,2.766) if f=='t' else (lo,hi))
                wall(m,s,u,v,lo,bottom,base)
                wall(m,s,u,v,top,hi,base)
                _window(m,f,s,z,w,kind)
            pos=v
        wall(m,s,pos,b,lo,hi,base)

    for j,d in enumerate([-1,1]):
        z=d*DOOR
        idx=('left_' if s<0 else 'right_')+str(j)
        # Apply the livery *inside* the moving-leaf builder so the glass
        # aperture remains unobstructed by a second full-height colour layer.
        passenger_door(m,s,z,False,idx,-d,bands=None if f=='g' else PAINT[f])
        if f=='k':
            for y in (.495,.734):
                m.box(s*1.18,y,z-.434,s*1.45,y+.049,z+.434,METAL)
                stripe(m,s,z-.401,z+.401,y+.017,y+.031,'d7ba51',1.452)
        plate=z-d*1.013
        m.label(side(s,plate,2.31,.596,.208),STOCK[role],'f6eed9' if f!='k' else INDIGO,base)
        u=z-d*.671
        m.disc((s*1.427,1.702,u),(s,0,0),.054,DARK)
        m.disc((s*1.431,1.702,u),(s,0,0),.031,'81cd7e')
        if f=='t':
            stripe(m,s,plate-.323,plate+.323,2.638,2.862,BLACK)
            m.label(side(s,plate,2.751,.48,.128),'中国铁路','ffc35b',BLACK,'light')
    if f=='g':
        stripe(m,s,-8.87,8.87,1.39,1.56,YELLOW)
        for d in [-1,1]:
            for k in range(3):
                u=d*(9.037+k*.255)
                stripe(m,s,u-.084,u+.084,1.39,1.56,YELLOW)
    bg={'g':GREEN,'t':WHITE,'k':COBALT}[f]
    ink='ece3c7' if f!='t' else INDIGO
    z=3.19 if role=='xl' else 3.9
    m.label(side(s,z,1.181,1.65,.164),role.upper()+' 25'+f.upper()+'  '+SERIAL[role],ink,bg,font='din')
    m.label(side(s,-z,1.186,1.06,.144),{'g':'120 km/h','t':'160 km/h','k':'140 km/h'}[f],ink,bg,font='din')
    stripe(m,s,-1.012,1.012,1.063,1.358,'c1c7bf')
    m.label(side(s,0,1.212,1.929,.235,W+.011),'中国铁路  ·  '+STOCK[role],'eef4e1','284e73')


def _shell(m,f,role,front,back):
    for s,through in [(-1,back),(1,front)]:
        _sidewall(m,f,role,s)
        end_wall(_Paint(m,f),s*END,s,False,through)
        coupler(m,LENGTH,s)
        if through:
            m.box(-.617,.972,s*(END+.257),.617,1,s*LENGTH/2,STEEL)
        for j in range(2):
            z=s*(END-.78-j*.069)
            m.box(-1.348,3.09,z,1.348,3.133,z+.027,'777e7c')
    if f=='t':
        underframe(m,-END,END,True,False)
        # Flush equipment doors with the lower edge swept up at the bogies.
        for s in [-1,1]:
            for j in range(-5,6):
                z=j*1.247
                stripe(m,s,z-.61,z+.61,.396,.882,'a7b0b5',1.393)
                stripe(m,s,z-.507,z-.385,.761,.794,STEEL,1.398)
                if abs(j) in [1,4]:
                    for k in range(5):
                        stripe(m,s,z-.32,z+.32,.462+.053*k,.482+.053*k,'4c5962',1.398)
            m.box(s*1.276,.881,-END,s*1.419,.922,END,'89969f')
        _streamlined_roof(m)
    else:
        roof(_Paint(m,f),-END,END,False)
        underframe(m,-END,END,False,False)
        if f=='k':
            for s in [-1,1]:
                stripe(m,s,-END,END,3.083,3.204,COBALT,1.424)
                m.box(s*1.287,.788,-END,s*1.402,.911,END,'223956')
    if role=='ca':
        for z in [-5.855,-4.18]:
            m.rod((-.452,3.66,z),(-.452,3.875,z),.158,'6d7477',n=10)
            m.rod((-.452,3.854,z),(-.452,3.906,z),.214,'919b98',n=10)


def _streamlined_roof(m):
    points=[(W,3.09),(1.408,3.213),(1.315,3.39),(1.145,3.553),
            (.863,3.68),(.525,3.747),(0,3.775)]
    for s in [-1,1]:
        for ((x,y),(u,v)),c in zip(zip(points,points[1:]),
                     [WHITE,'bdc5c8','acb5ba','b6bfc1','c1c9ca','cdd5d5']):
            m.face([(s*x,y,-END),(s*u,v,-END),(s*u,v,END),(s*x,y,END)],c,'body',(s,1,0))
        m.face([(x,y,s*END) for x,y in points]+[(-x,y,s*END) for x,y in points[-2::-1]],
               'aab2b6','body',(0,0,s))
        m.box(s*1.4,3.157,-END,s*1.448,3.193,END,'8b989f')
        m.box(s*.777,3.682,-END,s*.813,3.736,END,'9ba5a9')
        z=8.14*s
        m.box(-.979,3.608,z-1.77,.979,3.92,z+1.77,'8a969e')
        m.box(-.982,3.92,z-1.74,.982,3.967,z+1.74,'bec6cb')
        for d in [-1,1]:
            for x in [-.987,.987]:
                for j in range(4):
                    m.face([(x,3.706+j*.049+a,z+d*b) for a,b in [(0,.043),(.025,.043),(.025,1.543),(0,1.543)]],
                           '35424a','body',(x,0,0))
            a,b=z+d*1.764,z+d*2.278
            m.face([(-.971,3.96,a),(.971,3.96,a),(.971,3.714,b),(-.971,3.714,b)],
                   'b7c0c3','body',(0,1,0))
            for t in [-1,1]:
                x=t*.971
                m.face([(x,3.964,a),(x,3.714,b),(x,3.617,b),(x,3.617,a)],
                       '96a3ab','body',(t,0,0))
            m.face([(-.971,3.714,b),(.971,3.714,b),(.971,3.617,b),(-.971,3.617,b)],
                   'a8b3ba','body',(0,0,d))
            v=z+d*.759
            m.disc((0,3.971,v),(0,1,0),.596,'283338',n=20)
            for j in range(-6,7):
                r=sqrt(.596**2-(j*.086)**2)
                m.face([(-r,3.978,v+j*.086),(r,3.978,v+j*.086),
                        (r,3.978,v+j*.086+.024),(-r,3.978,v+j*.086+.024)],METAL,'body',(0,1,0))
            m.disc((0,3.982,v),(0,1,0),.127,'aab2b6')


def _fit_out(m,f,role,front,back):
    sleeping = role in ('rw','yw')
    soft = role in ('rw','rz')
    carpet = CHERRY if soft else (RUNNER if role=='xl' else RUG)
    m.box(-1.413,.875,-END,1.413,.993,END,'4d5659')
    m.box(-1.335,.993,-END,1.335,1,END,'ab987e' if role!='xl' else MATTING,I)
    m.box(-1.338,3.135,-END,1.338,3.215,END,'eee9d9',I)
    l,r = (.376,1.193) if sleeping else (-.376,.376)
    _carpet(m,l,r,CABIN,carpet)
    for d in (-1,1):
        m.box(-1.312,1,d*CABIN,1.312,1.002,d*(END-.04),MATTING,I)
        for t in (-1,1):
            u=d*DOOR+t*.431
            m.box(-1.214,1.002,u-.013,1.214,1.005,u+.013,'e2c25f',I)

    for x in [l,r]:
        m.box(x-.017,1,-CABIN,x+.017,1.007,CABIN,'c8b18d',I)
    for s in [-1,1]:
        m.box(s*.735,3.099,-END,s*.868,3.134,END,'fff7dd','light')
        m.box(s*1.298,1.01,-CABIN,s*1.331,1.118,CABIN,'76695e',I)
        if role in ('yz','rz') or (sleeping and s>0):
            m.box(s*.916,2.842,-CABIN,s*1.33,2.901,CABIN,'c7b697',I)
            m.box(s*.885,2.826,-CABIN,s*.942,2.969,CABIN,WOOD if soft else STEEL,I)
            for z in _bays(9):
                m.box(s*.91,2.899,z-.026,s*1.311,3.135,z+.026,METAL,I)
    for z in _bays(10):
        m.box(-.662,3.116,z-.024,.662,3.133,z+.024,'b7b4aa',I)
        for j in range(4):
            m.box(-.201,3.123,z+.134+j*.055,.201,3.134,z+.158+j*.055,'888b86',I)
    # MTR flips X for visual geometry; floor bounds use the raw X coordinate.
    floor(m,-r,-CABIN-.52,-l,CABIN+.52,'aisle')
    for s,through in [(-1,back),(1,front)]:
        name='rear' if s==-1 else 'front'
        floor(m,-1.12,s*(CABIN-.01),1.12,s*(DOOR+.72),name)
        floor(m,-.378,s*DOOR,.378,s*(LENGTH/2 if through else END-.157),name+'_bridge')
        for t in [-1,1]:
            m.box(t*.597,1.003,s*(END-.587),t*1.291,3.126,s*(END-.126),'a99a84',I)
            m.box(t*.631,1.124,s*(END-.594),t*1.237,2.917,s*(END-.604),CREAM,I)
            m.box(t*.71,1.713,s*(END-.612),t*.763,1.89,s*(END-.635),STEEL,I)


def _bedding(m,x,y,z,X,Y,Z,c):
    """Exposed faces of the layers above each berth."""
    m.face([(x,Y,z),(x,Y,Z),(X,Y,Z),(X,Y,z)],c,I,(0,1,0))
    for w,d in [(x,-1),(X,1)]:
        m.face([(w,y,z),(w,Y,z),(w,Y,Z),(w,y,Z)],c,I,(d,0,0))
    for w,d in [(z,-1),(Z,1)]:
        m.face([(x,y,w),(x,Y,w),(X,Y,w),(X,y,w)],c,I,(0,0,d))


def _rail(m,points):
    # Thin sheet metal handrails, visible from both sides.
    m.face(points,METAL,I)
    m.face(points[::-1],METAL,I)


def _berths(m,f,soft):
    n=9 if soft else 11
    half=CABIN/n
    panel=DARK_OAK if soft else 'cbbfa6'
    blanket=CHERRY if soft else (TEAL if f=='g' else BLUE_SEAT)
    for i in range(n+1):
        z=-CABIN+i*2*half
        m.box(-1.318,1,z-.027,.355,3.134,z+.027,panel,I)
        m.box(.342,1,z-.039,.391,3.132,z+.039,'644338' if soft else '978770',I)
        if i<n:
            m.box(.391,2.498,z-.015,.405,2.7,z+.172,'433e3d',I)
            m.label(side(1,z+.078,2.599,.122,.099,.41),str(i+1).zfill(2),'ffdb99','433e3d',I,'din')
    for i,z in enumerate(_bays(n)):
        if soft:
            # Sliding wood compartment doors, some retracted into the pockets.
            m.box(.337,2.966,z-half,.414,3.132,z+half,'704436',I)
            for d in [-1,1]:
                m.box(.327,1,z+d*.415,.376,2.973,z+d*(half-.025),panel,I)
                m.box(.376,1.107,z+d*.478,.384,2.882,z+d*(half-.075),WOOD,I)
            if i%3==1:
                m.box(.333,1.011,z-.42,.397,2.96,z+.42,WOOD,I)
                m.box(.4,1.942,z-.271,.41,2.799,z+.271,'76858b',I)
                m.box(.41,1.655,z-.366,.441,1.907,z-.316,METAL,I)
        if not soft or i%3!=1:
            floor(m,-.855,z-.319,.792,z+.319,'bay_'+str(i))
        for d in [-1,1]:
            u=z+d*(half-(.343 if soft else .288))
            w=.297 if soft else .246
            m.box(-1.286,1.005,u-w+.006,.217,1.296 if soft else 1.276,u+w-.006,'716658',I)
            for h in ([1.296,2.186] if soft else [1.276,1.928,2.568]):
                m.box(-1.294,h,u-w,.311,h+.074,u+w,panel if soft else '536875',I)
                _bedding(m,-1.278,h+.074,u-w+.008,.293,h+.141,u+w-.008,'e2decd')
                pillow(m,-1.068,u,h+.14,.343,2*w-.093,.092)
                _cotton(m,-.586,.224,h+.141,u,w-.027,blanket)
                # Recessed reading lamp and torch-toned bezel on the head wall.
                t=u+d*(w-.014)
                m.face([(-1.193,h+.393,t),(-1.193,h+.477,t),(-.951,h+.477,t),(-.951,h+.393,t)],
                       '645947',I,(0,0,-d))
                m.face([(-1.167,h+.413,t-.003*d),(-1.167,h+.453,t-.003*d),
                        (-1.019,h+.453,t-.003*d),(-1.019,h+.413,t-.003*d)],'ffeac4','light',(0,0,-d))
                if h>1.4:
                    v=u-d*(w-.023)
                    _rail(m,[(-.838,h+.231,v),(-.838,h+.273,v),(-.213,h+.273,v),(-.213,h+.231,v)])
                    for x in [-.838,-.245]:
                        _rail(m,[(x,h+.14,v),(x,h+.231,v),(x+.032,h+.231,v),(x+.032,h+.14,v)])
            if not soft:
                for v in [u-.135,u+.11]:
                    _rail(m,[(.331,1.064,v),(.331,2.77,v),(.331,2.77,v+.025),(.331,1.064,v+.025)])
                for j in range(5):
                    h=1.243+.281*j
                    _rail(m,[(.331,h,u-.11),(.331,h+.038,u-.11),(.331,h+.038,u+.11),(.331,h,u+.11)])
            m.box(1.224,1.19,z+d*.34,1.312,1.614,z+d*.623,blanket,I)
        m.box(-1.305,1.698,z-.269,-.857,1.76,z+.269,WOOD,I)
        m.box(1.073,1.714,z-.226,1.324,1.766,z+.226,WOOD,I)
        m.box(1.25,1.372,z-.052,1.313,1.724,z+.052,STEEL,I)


def _seating(m,f,role):
    soft=role=='rz'
    diner=role=='ca'
    chairs=_tables(f) if diner else _bays(9 if soft else 12)
    fabric=RUSSET if diner else (CHERRY if soft else (BLUE_SEAT if f=='t' else JADE))
    for i,z in enumerate(chairs):
        for s in [-1,1]:
            for d in [-1,1]:
                a=.746 if soft else (.68 if diner else .534)
                u=z+d*a
                wide=not (soft or diner) and s>0 and not ((i==0 and d==-1) or (i==11 and d==1))
                x=.309 if wide else .416
                m.box(s*(x+.11),1.01,u-.147,s*1.218,1.363,u+.147,'5b5855',I)
                t=2.146 if soft else 1.988
                profiled(m,s*x,s*1.286,u,d,[(-.229,1.398,fabric),(-.216,1.447,fabric),
                    (-.19,1.477,fabric),(-.141,1.490,fabric),(.194,1.478,fabric),
                    (.219,1.445,fabric),(.218,1.349,fabric),(-.193,1.349,fabric)])
                profiled(m,s*x,s*1.286,u,d,[(.118,1.471,fabric),(.099,1.532,fabric),
                    (.107,1.693,fabric),(.138,t-.062,fabric),(.159,t,fabric),
                    (.239,t,fabric),(.245,1.463,fabric)])
                # Roll the aisle bolster towards the passenger and lift the
                # squab slightly at the knees. Contrast welt follows its hem.
                m.face([(s*x,1.423,u-d*.225),(s*1.282,1.423,u-d*.225),
                        (s*1.282,1.431,u-d*.223),(s*x,1.431,u-d*.223)],'c3bda6',I,(0,0,-d))
                for k in range(1,2+wide):
                    a=x+(1.28-x)*k/(2+wide)
                    m.face([(s*(a+dx),h,u+d*t) for dx,h,t in ((-.005,1.558,.098),(.005,1.558,.098),
                        (.005,1.887,.112),(-.005,1.887,.112))],'243d44' if not soft else '65302c',I,(0,0,-d))

                if soft:
                    for p in [x,.855]:
                        profiled(m,s*(p+.034),s*(p+.394),u,d,[(.107,1.989,LINEN),(.101,2.096,LINEN),(.117,2.15,LINEN),(.149,2.188,LINEN),(.26,2.174,LINEN),(.254,1.989,LINEN)])
                        m.box(s*p,1.58,u-d*.21,s*(p+.042),1.676,u+d*.122,WOOD,I)
                else:
                    m.box(s*(x-.004),1.898,u+d*.115,s*1.290,1.996,u+d*.258,LINEN,I)
            a=.403 if diner else .696
            m.box(s*1.159,1.005,z-.065,s*1.286,1.712,z+.065,STEEL,I)
            m.box(s*a,1.699,z-.271,s*1.314,1.751,z+.271,WOOD,I)
            m.box(s*(a+.009),1.751,z-.263,s*1.309,1.766,z+.263,LINEN,I)
            if diner:
                m.box(s*.412,1.766,z-.081,s*1.307,1.774,z+.081,CHERRY,I)
                for d in [-1,1]:
                    for x in [.627,1.04]:
                        m.disc((s*x,1.778,z+d*.157),(0,1,0),.089,'fcfcf4',I,10)
                        m.disc((s*x,1.779,z+d*.157),(0,1,0),.07,'e8ded5',I,6)
                        # Lacquered chopsticks and a small porcelain cup.
                        for dx in (.111,.122):
                            m.face([(s*(x-dx+t),1.769,z+d*w) for t,w in
                                    [(0,.048),(.007,.048),(.007,.239),(0,.239)]],DARK_OAK,I,(0,1,0))
                        m.rod((s*(x+.12),1.774,z+d*.046),(s*(x+.12),1.839,z+d*.046),.034,'f3efda',I,n=6)
                        m.disc((s*(x+.12),1.84,z+d*.046),(0,1,0),.027,'a65c27',I,7)
                m.box(s*1.145,1.773,z-.057,s*1.258,1.916,z+.057,WOOD,I)
                m.box(s*1.151,1.916,z-.034,s*1.249,1.972,z+.034,LINEN,I)


def _kitchen(m,f):
    edge=_tables(f)[-1]-.992
    for s in [-1,1]:
        m.box(s*.411,1.009,edge,s*1.314,3.131,edge-.073,WOOD,I)
        m.box(s*.47,1.172,edge,s*1.247,2.91,edge+.012,'e0c9a3',I)
    m.box(-1.303,1.01,-9.57,-.482,1.891,edge-.08,'7d8588',I)
    m.box(-1.309,1.891,-9.599,-.452,1.949,edge-.071,METAL,I)
    m.box(-1.307,2.641,-8.49,-.637,3.126,-4.8,'a6aeae',I)
    for j in range(6):
        z=-9.15+j*1.063
        m.box(-.481,1.103,z-.461,-.453,1.806,z+.461,'aeb9b5',I)
        m.box(-.452,1.709,z-.143,-.427,1.741,z+.143,STEEL,I)
        if j in [2,3]:
            m.rod((-.925,1.946,z),(-.925,2.178,z),.224,STEEL,I,10)
            m.rod((-.925,2.177,z),(-.925,2.216,z),.241,METAL,I,10)
            m.rod((-.925,2.215,z),(-.925,2.267,z),.047,DARK,I,8)
    m.box(.811,1.002,-9.58,1.312,1.975,edge-.122,WOOD,I)
    m.box(.789,1.957,-9.581,1.317,2.012,edge-.125,'e7d1b1',I)
    m.box(.728,2.644,-9.58,1.315,3.132,edge-.082,DARK_OAK,I)
    m.label(side(-1,-5.997,2.863,1.473,.212,-.717),'铁路餐车','ffdf9c','754939',I)


def _parcels(m):
    for s in [-1,1]:
        for a,b in [(-9.47,-6.712),(-4.173,4.173),(6.712,9.47)]:
            for y in [1.089,1.819,2.556]:
                m.box(s*.592,y,a,s*1.309,y+.059,b,'747f82',I)
            count=round((b-a)/.72)
            for j in range(count+1):
                z=a+(b-a)*j/count
                if not j%3 or j==count:
                    m.box(s*.583,1.009,z-.029,s*.642,2.838,z+.029,'566163',I)
                if j==count:
                    break
                for level in range(2):
                    k=(j+level+s*2+count)%6
                    if k==5:
                        continue
                    u=z+(b-a)/count/2
                    y=1.148+level*.73
                    h=[.415,.522,.318,.489,.365][k]
                    color=['b79364','99734f',RUSSET,JADE,DARK_OAK][k]
                    m.box(s*.673,y,u-.278,s*1.234,y+h,u+.278,color,I)
                    for d in [-1,1]:
                        m.box(s*.66,y,u+.148*d,s*1.248,y+h+.009,u+.148*d+.03,'e2cc98',I)
                    m.box(s*.663,y+.127,u-.112,s*.671,y+.238,u+.076,LINEN,I)
                    if k in (2,3):
                        m.box(s*.632,y+h*.58,u-.091,s*.667,y+h*.58+.032,u+.091,METAL,I)
                    else:
                        for band in (.151,.182,.209):
                            m.face(side(-s,u-.017,y+band,.106,.009,-.661),'5e5345',I,(-s,0,0))
    for u in [-5.44,5.44]:
        m.box(-1.299,1,u-.956,1.299,1.006,u+.956,'585f63',I)
        for d in [-1,1]:
            m.box(-1.295,1.005,u+.855*d,1.295,1.013,u+.855*d+.05,YELLOW,I)


def build(m,key):
    _,_,front,back,_=MODELS[key]
    role,f=key[:2],key[4]
    _shell(m,f,role,front,back)
    _fit_out(m,f,role,front,back)
    if role in ('rw','yw'):
        _berths(m,f,role=='rw')
    elif role=='xl':
        _parcels(m)
    else:
        _seating(m,f,role)
        if role=='ca':
            _kitchen(m,f)
