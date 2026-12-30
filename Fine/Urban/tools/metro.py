"""Bodies, cabs, roof equipment and circulating spaces of the city fleet."""
from math import sqrt
import math
from detail import roof as crown
from mesh import Mesh,unit
from coaches import W,wall,window,stripe,floor,side,end_wall,rounded
from doors import doorway,intervals,color_at,DARK,GASKET,INOX,LINER,LIGHT,BEIGE,INK
from running import panto,coupler
import saloon,urbogies,cockpit

ALLOY='a9b1b6'
STEEL='7f8a92'
CERAMIC='d6dbda'
WHITE='efefee'
I='interior'
FLUOR='fff9e5'
HK={'hkt','hkt2','lr1','lr5'}
PROFILE=[(W,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),(1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]

from detail import service

def gearclass(key,u):
    if key=='tpbr':return 'val'
    if key=='tpyel':return 'yellow'
    if key=='red':return 'skyMag'
    if u['kind']=='tram' and u['L']>=7.12:return 'tram_twin'
    return u['kind']

def bogie_offsets(key,u):
    kind=gearclass(key,u)
    L=u['L']
    extent=urbogies.REACH[kind]
    padding=extent+.319
    if kind in ('sky','skyMag') and u['cab']:
        return (round(-L/2+u['nose']+1.135,4),round(L/2-1.8,4))
    if kind=='fast':
        return (round(-L/2+(u['nose']+1.88 if u['cab'] else 3.07),4),round(L/2-3.07,4))
    default=L*(.62 if kind in ('maglev','heritage') else .52)
    spacing=2.8 if key.startswith('hkt') else u.get('wheelbase',default)
    pivot=min(L/2-padding,max(.085+extent,spacing/2))
    assert pivot>extent or L<3.0,(key,L,kind)
    return round(-pivot,4),round(pivot,4)

def bandwall(m,u,s,a,b,lo=.91,hi=3.09):
    y=.91
    for top,col in u['bands']:
        Y,U=max(y,lo),min(top,hi)
        if U>Y+1e-4:
            wall(m,s,a,b,Y,U,col,'dfdfd9' if Y<1.9 else 'e8e9e7')
        y=top

def sidewalls(m,key,u,mod,a,b,zs,dw):
    h=dw*.5
    spans=list(zip([a]+[z+h for z in zs],[z-h for z in zs]+[b]))
    kind=u['kind']
    vintage=kind=='heritage'
    low,high={'tram':(1.66,2.84),'sky':(1.66,2.84),'heritage':(1.88,2.79),'fast':(1.89,2.69)}.get(kind,(1.83,2.78))
    if key=='lj':low,high=1.49,2.927
    width={'tram':1.98,'sky':2.12,'heritage':.874,'fast':1.27,'saddle':1.77,'maglev':1.65}[kind]
    rim='6e4c36' if vintage else '18212a'
    tint='46555076' if vintage else '22415177' if kind=='sky' else '223c4c8e'
    for s in [-1,1]:
        for i,(lo,hi) in enumerate(spans):
            length=hi-lo
            center=(lo+hi)/2
            if length<.837:
                bandwall(m,u,s,lo,hi)
                continue
            n=max(1,round((length-.18)/(width+.15)))
            split=.068 if vintage else .19 if kind=='fast' else .139
            panel=min(width*1.24,(length-(.238 if vintage else .364)-split*(n-1))/n)
            bandwall(m,u,s,lo,hi,hi=low)
            bandwall(m,u,s,lo,hi,lo=high)
            prev=lo
            for j in range(n):
                z=center+(j-(n-1)*.5)*(panel+split)
                bandwall(m,u,s,prev,z-panel/2,low,high)
                window(m,s,z,(low+high)/2,panel,high-low,True,rim,tint,
                       skin=(color_at(u,low+.038),color_at(u,high-.038)))
                prev=z+panel/2
                if vintage or key in ('cq2','cq3','lr1'):
                    for d in (-1,1):
                        stripe(m,s*d,z-panel/2+.021,z+panel/2-.021,2.501,2.543,'987453' if vintage else STEEL,1.41 if d>0 else -1.334)
                m.box(s*1.30,low-.025,z-panel/2,s*1.335,low+.012,z+panel/2,'87532e' if vintage else '8998a3',I)
                if vintage:
                    stripe(m,s,z-panel/2-.021,z+panel/2+.021,low-.047,low-.012,'dec290',1.424)
            bandwall(m,u,s,prev,hi,low,high)
            if hasattr(mod,'decorate'):mod.decorate(m,key,s,lo,hi,u['cab'])
            elif i==max(range(len(spans)),key=lambda j:spans[j][1]-spans[j][0]):
                brand=u.get('brand',u['city']+dict(tram='有轨电车',heritage='電車',sky='空轨',saddle='轨道交通',maglev='磁浮',fast='磁浮')[kind])
                bg=color_at(u,1.207)
                ink='f7f5ed' if int(bg[2:4],16)<127 else '293f51'
                m.label(side(s,center,1.207,min(length-.114,.17*len(brand)),.179,1.433),brand,ink,bg)
            if not u.get('noNumber') and i==max(range(len(spans)),key=lambda j:spans[j][1]-spans[j][0]):
                c=color_at(u,2.969)
                txt='f6f3e6' if int(c[2:4],16)<132 else INK
                m.label(side(s,center,2.969,min(length-.12,.145*len(u['number'])+.139),.15,1.434),u['number'],txt,c,font='din' if u['number'].isascii() else 'bold')
            stripe(m,s,lo,hi,.915,.937,'aa9358' if vintage else '87949d',1.422)
        for j,z in enumerate(zs):doorway(m,key,u,mod,s,z,dw,j)
    return spans

def merge_reversed(m,t):
    """Second driving end on a single car. Its red lamps face the running direction at reverse."""
    m.terminals.extend((-a,b,-c,-d) for a,b,c,d in t.terminals)
    swap={'cabforward':'cabreverse','cabreverse':'cabforward','hit_floor_cab':'hit_floor_rear','headlight':'taillight','taillight':'headlight'}
    def xyz(pos):
        x,y,z=pos
        return -x,y,-z
    vv={i:m._id(m.v,xyz(p)) for p,i in t.v.items()}
    vn={i:m._id(m.vn,xyz(p)) for p,i in t.vn.items()}
    vt={i:m._id(m.vt,p) for p,i in t.vt.items()}
    for g,faces in t.groups.items():
        m.groups[swap.get(g,g)].extend(tuple((vv[i],vt[j],vn[k]) for i,j,k in f) for f in faces)

def viewing_floor(m,a,b,shade,aisle):
    side=(a+b)/2
    corner=max(.81,(b-a)*.20)
    l,r=a+corner,b-corner
    for x,X,z,Z in [(-1.404,1.404,a,l),(-1.404,1.404,r,b),(-1.404,-.541,l,r),(.541,1.404,l,r)]:
        m.box(x,.855,z,X,1.001,Z,shade,I)
    n=max(1,round((r-l)/1.15))
    for j in range(n+1):
        z=l+(r-l)*j/n
        m.box(-.552,.873,z-.024,.552,1.005,z+.024,'596977',I)
        m.box(-.53,1.005,z-.012,.53,1.008,z+.012,'c9dbe1',I)
    for s in (-1,1):
        m.box(.522*s,.866,l,.563*s,1.01,r,'687582',I)
        m.box(.527*s,1.011,l,.542*s,1.013,r,'d6e4e4',I)
        m.face([(-.525,.998,l),(.525,.998,l),(.525,.998,r),(-.525,.998,r)],'65b5d337','glass',(0,s,0))

def cab_wall(m,key,u,z,style):
    """Wide, walk-through bulkhead. The vintage vestibules stay open."""
    if u['kind']=='heritage' or u.get('panorama'):return
    # Clear opening width 1.29 blocks, sufficient for walking into the cab.
    for side in (-1,1):
        m.box(side*.641,1,z-.046,side*.688,3.111,z+.036,'344657',I)
        m.box(side*.682,1,z-.046,side*1.335,1.765,z+.031,'d7dadc',I)
        m.box(side*.682,1.733,z-.058,side*1.334,1.799,z+.041,'98a4aa',I)
        for d in (-1,1):
            m.face([(side*.685,1.80,z),(side*1.33,1.8,z),(side*1.33,3.098,z),(side*.685,3.098,z)],'7896a344','glass',(0,0,d))
        m.box(side*.661,2.039,z-.011,side*1.33,2.056,z+.011,'c1c6ce',I)
        for j in range(4):
            m.box(side*.843,1.16+.059*j,z-.056,side*1.19,1.185+.059*j,z-.045,'5a6878',I)
        m.rod((side*.713,1.51,z-.124),(side*.713,2.72,z-.124),.022,'bec9ce',I,9)
        for yy in (1.51,2.72):
            m.rod((side*.713,yy,z-.124),(side*.713,yy,z),.018,'8998a5',I,8)
    m.box(-1.328,2.964,z-.057,1.328,3.162,z+.063,'455563',I)
    m.label([(.59,3.126,z-.062),(.59,3.003,z-.062),(-.59,3.003,z-.062),(-.59,3.126,z-.062)],'駕駛室    CAB' if key in ('khlrt','dhlrt') else '驾驶室    CAB','e2eff2','344350',I)

def driver(m,key,u,mod,b,facing=1):
    dist,x=mod.desk(key)
    z=b+dist
    # Side-to-side access to the driving position from the passenger aisle.
    floor(m,-.883,b-.332,.883,z-.304,'cab')
    old=u['kind']=='heritage'
    m.box(-1.226,.908,b,1.226,1.001,z+.191,'785233@wood' if old else '4a5661@rubber',I)
    if not old:
        m.box(-1.18,3.139,b,1.18,3.163,b+min(.12,dist*.19),'d3dcdf',I)
        for s in (-1,1):
            m.box(s*.723,3.123,b,s*.934,3.149,b+.107,'f9f0d8','light')
    from detail import driving
    m.profile['cabDepth']=dist
    driving.skirt(m,b,z+.185,1.226,old)
    cockpit.furnish(m,key,u,z,x)

def fit(m,key,u,a,b,zs,dw,gaps,cab,style):
    closed=key=='tpbr'
    floor(m,-.578,a+.211 if u["single"] or closed else a-.335,.578,b-.254 if cab or closed else b+.335,'aisle')
    soft=style=='business'
    cover='875638' if u['kind']=='heritage' else '344864' if soft else 'a5b4b8'
    carpet='a7754b' if u['kind']=='heritage' else '446689' if soft else '7292a2' if u['kind'] in ('fast','maglev') else '6f8b95'
    if key=='whsky':
        viewing_floor(m,a,b,cover,carpet)
    else:
        m.box(-1.406,.854,a,1.406,.995,b,'535e68')
        # Tiled floor panels maintain a consistent print scale down the aisle.
        segments=max(1,math.ceil((b-a)/1.73))
        surface='@wood' if u['kind']=='heritage' else '@fabric' if u['kind']=='fast' else '@rubber'
        for i in range(segments):
            f=a+(b-a)*i/segments
            r=a+(b-a)*(i+1)/segments
            m.box(-1.334,.991,f,1.334,1,r,cover+surface,I)
            m.box(-.579,1,f,.579,1.003,r,carpet+surface,I)
        for sign in (-1,1):
            m.box(sign*.578,1.003,a,sign*.597,1.005,b,'e5ddc0',I)
        if u['kind']=='heritage':
            for i in range(-8,9):m.box(.15*i,1.003,a,.15*i+.013,1.004,b,'593a29',I)
    for j,z in enumerate(zs):
        floor(m,-1.224,z-dw/2-.116,1.224,z+dw/2+.116,str(j))
        for sign in (-1,1):
            m.box(sign*.644,1,z-dw/2-.108,sign*1.35,1.004,z+dw/2+.108,'697f8d',I)
            m.box(sign*1.266,1.004,z-dw/2,sign*1.308,1.006,z+dw/2,'f9bc37',I)
            for t in (-1,1):
                m.box(sign*1.072,1.004,z+(dw/2-.096)*t,sign*1.285,1.008,z+(dw/2-.07)*t,'ebe3ce',I)
    m.box(-1.33,3.143,a,1.33,3.206,b,'efede5' if soft else 'e3e7e8',I)
    for s in (-1,1):
        for x,X,c,y,g in [(.76,1.008,'fff4d8' if soft else 'f4f9ff',3.106,'light'),(.738,.759,INOX,3.1,I),(1.01,1.038,INOX,3.1,I),(.51,.63,'828f93',3.129,I)]:
            m.box(s*x,y,a,s*X,3.142,b,c,g)
        for x in (.534,.571,.608):
            m.box(s*x,3.119,a,s*(x+.012),3.129,b,'414d5a',I)
        for lo,hi in gaps:
            if hi-lo<.488:continue
            center=(lo+hi)/2
            m.box(s*.71,3.096,center-.022,s*1.039,3.13,center+.022,'b5baba',I)
            m.box(s*1.302,2.93,lo+.042,s*1.331,3.141,hi-.042,'dadfdf',I)
            if key in HK and hi-lo>1.4:
                m.label(side(-s,center,2.98,1.25,.165,-1.293),'請勿靠近車門','2d455c','f3f6f6',I)
    from detail import cabin as fixtures
    fixtures.ceiling(m,a,b,False,m.profile['series']=='heritage',soft)
    saloon.furnish(m,key,u,[(l+.071,r-.071) for l,r in gaps],style)
    if cab: cab_wall(m,key,u,b,style)
    if u['single']:
        if key not in ('lr1','lr5'):
            other=Mesh(m.atlas)
            cab_wall(other,key,u,-a,style)
            merge_reversed(m,other)
        return
    for d,z in [(-1,a)]+([] if cab else [(1,b)]):
        if closed:
            # The four VAL saloons have separate end bulkheads and no gangways.
            m.box(-1.418,.911,z,1.418,3.152,z-.074*d,color_at(u,1.11))
            m.box(-.717,1,z-.077*d,.717,3.115,z-.091*d,'ced7d8',I)
            m.box(-.551,1,z-.092*d,.551,3.015,z-.112*d,'536776',I)
            m.box(-.509,1.051,z-.113*d,.509,2.971,z-.116*d,'e3eced',I)
            m.box(-.423,1.88,z-.118*d,.423,2.731,z-.127*d,'263849',I)
            m.box(-.387,1.912,z-.128*d,.387,2.696,z-.134*d,'4b6872',I)
            m.box(.297,1.708,z-.133*d,.441,1.743,z-.164*d,'596671',I)
            m.box(-1.405,1.729,z+.005*d,1.405,2.872,z+.019*d,'23374b')
            m.box(-.448,1.885,z+.025*d,.448,2.728,z+.032*d,'3c5967')
            m.box(-1.377,1.474,z+.005*d,1.377,1.596,z+.019*d,u['accent'])
        else:
            end_wall(m,z,d,True,True,color_at(u,1.11))
        m.box(-1.33,3.118,z-.054,1.33,3.315,z+.054,STEEL)
        for t in (-1,1):
            m.box(t*.716,1.016,z-d*.066,t*1.32,3.115,z-d*.098,'d2d9dc',I)
            m.rod((t*.828,1.06,z-d*.181),(t*.828,3.077,z-d*.181),.024,'9fadb6',I,6)
            m.box(t*.894,2.663,z-d*.099,t*1.23,2.816,z-d*.112,u['accent'],I)
            for k in range(5):
                m.box(t*.916,1.273+k*.047,z-d*.1,t*1.26,1.286+k*.047,z-d*.114,'596870',I)

        # Outer concertina behind the rotating, full-width tram articulation.
        if u['kind']=='tram' and not closed:
            for j in range(5):
                dep=(.063+j*.055)*d
                rad=1.299 if j%2 else 1.332
                for s in (-1,1):
                    m.box(s*1.125,.814,z+dep,s*rad,3.26,z+dep+.043*d,'393c41' if j%2 else '53565a')
                m.box(-rad,3.23,z+dep,rad,3.399,z+dep+.043*d,'393c41' if j%2 else '53565a')
                m.box(-rad,.696,z+dep,rad,.954,z+dep+.043*d,'45464c')

def equipment(m,key,u,mod,a,b,zs,dw):
    if hasattr(mod,'upper'):
        mod.upper(m,key,u,a,b,zs,dw)
        return
    kind=u['kind']
    vintage=kind=='heritage'
    silver=color_at(u,3.04)
    colors=[silver,silver,'c5cdd1','b9c3c7','a5b0b6','a0aaaf','a5afb4']
    if vintage:colors=[silver]+['757977']*6
    if kind in ('fast','sky'):colors=[silver]*3+['d8dbde','dce2e5','e4e6ea','e6e9ea']
    for s in (-1,1):
        crown.skin(m,s,a,b,PROFILE,colors)
        if kind=='tram':
            crown.apron(m,s,a,b,silver,u['cab'],u['single'])
        if kind in ('tram','saddle','maglev'):
            crown.conduit(m,s,a,b)
        if kind in ('sky','fast','saddle','maglev'):
            crown.joints(m,s,a,b,PROFILE,True)
        if kind in ('sky','fast'):
            m.box(.973*s,3.469,a,1.024*s,3.55,b,'c6cdd0')
    if kind in ('sky','fast'):return
    length=b-a
    mid=(a+b)/2
    if u['pan'] or key in ('njhx','njql') and u['cab']:
        if vintage:
            # Classic diamond-frame pantograph, copper shoes at both ends.
            for s in (-1,1):
                m.box(.42*s,3.594,mid-.81,.55*s,3.778,mid+.81,'454347')
                for t in (-1,1):
                    v=(.475*s,4.525,mid+t*1.145)
                    for y in (3.756,5.31):
                        m.rod((s*.478,y,mid+t*.205),v,.04,'352f2b',n=6)
                    if s==1:m.rod(v,(-.475*s,4.525,mid+t*1.145),.034,'6f635c',n=6)
                m.box(-.839,5.292,mid+s*.236,.839,5.38,mid+s*.177,'584941')
        else:
            from detail import collector
            if length>=2.78:collector.bed(m,mid,3.63,2.572,False)
            panto(m,mid,3.63,1,u['pan'])
    if vintage:
        for z in [a+.548,b-.548]:
            m.box(-.46,3.58,z-.31,.46,3.687,z+.31,'484749')
            m.box(-.487,3.686,z-.323,.487,3.751,z+.323,'929592')
        return
    # Low-profile integrated coolers adapt to short centre modules.
    cooling=[a+2.191,b-2.191] if length>9.2 else [] if u['pan'] or (key in ('njhx','njql') and u['cab']) else [mid]
    for z in cooling:
        span=min(1.813,length/2-.124)
        m.box(-.89,3.559,z-span,.89,3.757,z+span,'929da5')
        m.box(-.879,3.757,z-span+.03,.879,3.804,z+span-.03,'c0c9ce')
        service.cover(m,z,3.804,1.758,2*span-.06)
        for sign in (-1,1):
            center=z+sign*.466*span
            r=min(.552,span*.393)
            service.fan(m,center,3.804,r)
            service.louvre(m,sign,.891,z,3.669,span*2-.29,.107,3)


def make(atlas,key,u,mod):
    atlas.profile=dict(key=key,role=u['role'],number=u['number'],accent=u['accent'],
                       series=u['kind'],style=u['style'],city=u['city'],line=u['line'])
    m=Mesh(atlas)
    L=u['L']
    cab=u['cab']
    a=-L/2+(u['nose'] if u['single'] else .335)
    b=L/2-(u['nose'] if cab else .335)
    dw,zs=intervals(key,u,a,b)
    gaps=sidewalls(m,key,u,mod,a,b,zs,dw)
    fit(m,key,u,a,b,zs,dw,gaps,cab,u['style'])
    equipment(m,key,u,mod,a,b,zs,dw)
    p,q=bogie_offsets(key,u)
    urbogies.under(m,key,dict(u,kind=gearclass(key,u)),a,b,p,q)
    if cab:
        mod.front(m,key,b,L/2)
        driver(m,key,u,mod,b)
    if u['single']:
        t=Mesh(atlas)
        getattr(mod,'rear',mod.front)(t,key,-a,L/2)
        if not hasattr(mod,'rear'):driver(t,key,u,mod,-a,-1)
        merge_reversed(m,t)
    elif u['kind'] not in ('saddle','maglev','fast'):
        coupler(m,L,-1)
        if not cab:coupler(m,L,1)
    from detail import information
    information.display(m)
    m.profile['endpos']=L/2
    m.profile['dest']=u['dest']
    return m
