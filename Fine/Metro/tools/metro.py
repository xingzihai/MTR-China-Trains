"""Bodies, cabs, roof equipment and circulating spaces of the city fleet."""
from math import sqrt
import math
from detail import roof as crown
from mesh import Mesh,unit
from coaches import W,wall,window,stripe,floor,side,end_wall,rounded
from doors import doorway,intervals,color_at,DARK,GASKET,INOX,LINER,LIGHT,BEIGE,INK
from running import panto,coupler
import saloon,cockpit

EXPRESS={'hz19','cd18','gz18','wzs1','jh1'}
ALLOY='a9b1b6'
STEEL='7f8a92'
CERAMIC='d6dbda'
WHITE='efefee'
I='interior'
FLUOR='fff9e5'
HK={'hkm','hkq'}
PROFILE=[(W,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),(1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]

from detail import service

def geometry(key,u,role):
    if key=='tyexp' and role=='T':u=dict(u,doors=5,headDoors=5,pitch=3.29,doorwidth=1.32)
    cab=role in ('H','T','C','D')
    L=u['head'] if cab else u['mid']
    a=-L/2+.335
    b=L/2-(u['nose'] if cab else .335)
    dw,zs=intervals(key,u,cab,a,b)
    return L,a,b,dw,zs

def bogie_offsets(key,u,cab):
    # A car has a longer overhang under the driver's compartment.
    base=u.get('wheelbase',15.7 if u['mid']>=21 else 12.6)
    if key in HK: base=15.1
    if key=='gz5': base=11.14
    if 'As' in u['train']:base=13.
    L=u['head'] if cab else u['mid']
    pivot= (base/2+max(0,L-u['mid'])*.5) if cab else base/2
    pivot=min(pivot,L/2-2.95,base/2+.95)
    return (round(-(base-pivot),4),round(pivot,4))

def bandwall(m,u,s,a,b,lo=.91,hi=3.09):
    y=.91
    for top,col in u['bands']:
        Y,U=max(y,lo),min(top,hi)
        if U>Y+1e-4:
            wall(m,s,a,b,Y,U,col,'dfdfd9' if Y<1.9 else 'e8e9e7')
        y=top

def sidewalls(m,key,u,mod,a,b,zs,dw,cab,style):
    if style=="luggage":
        from bags import sides
        return sides(m,key,u,mod,a,b,zs,dw)
    h=dw*.5
    gaps=list(zip([z+h for z in zs[:-1]],[z-h for z in zs[1:]]))
    low=1.88
    high=2.79
    silver=key in HK or key in ('sh2','cd1','sz1','gz1')
    modern=key not in ('hkm','sh1','gz1','bj2','tj1','sy1','bj1')
    rim='1c282f' if modern else '6e7779'
    for s in (-1,1):
        for lo,hi in [(a,zs[0]-h),(zs[-1]+h,b)]:
            bandwall(m,u,s,lo,hi)
            if hi-lo>1.085:
                # Narrow vertical equipment cabinet window in the end vestibule.
                middle=(lo+hi)/2
                stripe(m,s,middle-.295,middle+.295,1.98,2.67,DARK,1.423)
                stripe(m,s,middle-.261,middle+.261,2.018,2.634,'344c5a',1.425)
        for i,(lo,hi) in enumerate(gaps):
            length=hi-lo
            center=(lo+hi)/2
            n=2 if length>3.65 or (not modern and length>3.02 and key not in HK) else 1
            split=.158 if n==2 else 0
            width=min((length-.48-split)/n, 2.455 if modern else 2.24)
            if key in HK: width=min(2.246,length-.423)
            bandwall(m,u,s,lo,hi,hi=low)
            bandwall(m,u,s,lo,hi,lo=high)
            y=(low+high)*.5
            prev=lo
            for j in range(n):
                z=center+(j-(n-1)*.5)*(width+split)
                bandwall(m,u,s,prev,z-width/2,low,high)
                window(m,s,z,y,width,high-low,True,rim,'2442548a' if modern else '27485978',
                       skin=(color_at(u,low+.038),color_at(u,high-.038)))
                prev=z+width/2
                if not modern or key=='hz1':
                    for sign in (-1,1):
                        stripe(m,s*sign,z-width/2+.017,z+width/2-.017,2.519,2.557,STEEL,1.405 if sign>0 else -1.332)
                    if width>1.78:
                        stripe(m,s,z-.016,z+.016,low+.016,high-.016,STEEL,1.406)
                m.box(s*1.30,low-.025,z-width/2,s*1.335,low+.012,z+width/2,'8998a3',I)
            bandwall(m,u,s,prev,hi,low,high)
            if hasattr(mod,'decorate'):mod.decorate(m,key,s,lo,hi,cab)
            if i==len(gaps)//2 and not hasattr(mod,'decorate'):
                brand=('港鐵' if key in HK else u['city']+('轨道交通' if u['city'] in ('重庆','苏州','宁波','无锡','长沙') else '地铁'))
                y=1.246
                hue=color_at(u,y)
                ink='f3f3ec' if int(hue[2:4],16)<127 else '293f51'
                m.label(side(s,center,y,1.083 if len(brand)>2 else .57,.205,1.427),brand,ink,hue)
            if i==0:
                # Fleet number on the upper body panel, separate from the line livery.
                c=color_at(u,2.96)
                txt='fafafa' if int(c[2:4],16)<132 else INK
                m.label(side(s,center,2.962,min(1.404,.152*len(u['number'])+.19),.148,1.432),u['number'],txt,c,font='din' if u['number'].isascii() else 'bold')
            if style=='business':
                stripe(m,s,lo,hi,3.04,3.114,'d8a549',1.433)
                m.label(side(s,center,1.174,1.335,.179,1.435),'商务车  BUSINESS','f7ddb2','59432e')
        for j,z in enumerate(zs):
            doorway(m,key,u,mod,s,z,dw,j)
        # Door release lamps, anodized sill trim and a vertical seam.
        for lo,hi in [(a,zs[0]-h)]+gaps+[(zs[-1]+h,b)]:
            stripe(m,s,lo,hi,.918,.943,STEEL if silver else '859196',1.423)
        stripe(m,s,a+.22,a+.238,1.024,3.07,'929da2',1.424)
        for j,color in enumerate(('f5e399','d44e42','57ad94')):
            k=a+.31+j*.076
            stripe(m,s,k,k+.071,2.975,3.044,color,1.433)
    return gaps

def cab_wall(m,key,u,z,style):
    """Wide, walk-through bulkhead. The vintage vestibules stay open."""
    if key in ('sh14','tcgreen'):return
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
    m.label([(.59,3.126,z-.062),(.59,3.003,z-.062),(-.59,3.003,z-.062),(-.59,3.126,z-.062)],'驾驶室    CAB','e2eff2','344350',I)

def workstation(key,u,mod):
    scale=(1.464 if u['mid']>21 or u['train'].startswith('A') else 1.397)/W
    dz,x=mod.desk(key)
    z=u['head']/2-u['nose']+dz
    c=cockpit.controls(key,u,z,x)
    return dict(eye=[round(x*scale,6),2.64 if key=='wl1' else 2.59,round(z-.68,6)],desk=round(z,6),
                controls={n:[round(X*scale,6),round(Y,6),round(Z,6)] for n,(X,Y,Z) in c.items()},
                k=round((.595 if abs(x)>.22 else 1)*scale,7),vmax=cockpit.scale(key,u))

def mount(m,key,u,mod,b):
    dz,x=mod.desk(key)
    z=b+dz
    floor(m,-.96,b-.332,.96,z-.295,'cab')
    m.box(-1.22,.924,b,1.22,1.001,z+.18,'454f5a@rubber',I)
    for side in (-1,1):
        m.box(side*.655,3.117,b,side*1.09,3.141,b+.11,'fff4d5','light')
        m.rod((.96*side,1.03,b+.136),(.96*side,1.60,b+.136),.022,'a7acb0@metal',I,9)
    from detail import driving
    m.profile['cabDepth']=dz
    driving.skirt(m,b,z+.176,1.22)
    cockpit.furnish(m,key,u,z,x)

def fit(m,key,u,a,b,zs,dw,gaps,cab,style):
    floor(m,-.578,a-.335,.578,b-.254 if cab else b+.335,'aisle')
    m.box(-1.406,.854,a,1.406,.995,b,'535e68')
    soft=style=='business'
    cover='364d68' if soft else ('739988' if key=='hh1' else '84949c' if key in HK else '9dabb0')
    carpet='45698b' if soft else '59927c' if key=='hh1' else '698494' if key in HK else '78919e' if key in EXPRESS else '8397a1'
    if key=='tcgreen':cover='85c9b6';carpet='d7e9dc'
    n=math.ceil((b-a)/1.8)
    for i in range(n):
        low,high=a+(b-a)*i/n,a+(b-a)*(i+1)/n
        m.box(-1.334,.991,low,1.334,1,high,cover+'@rubber',I)
        m.box(-.579,1,low,.579,1.003,high,carpet+('@fabric' if soft else '@rubber'),I)
    for sign in (-1,1):
        m.box(sign*.578,1.003,a,sign*.597,1.005,b,'e5ddc0',I)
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
            center=(lo+hi)/2
            m.box(s*.71,3.096,center-.022,s*1.039,3.13,center+.022,'b5baba',I)
            m.box(s*1.302,2.801,lo+.042,s*1.331,3.141,hi-.042,'dadfdf',I)
            if key in HK:
                m.label(side(-s,center,2.98,1.25,.165,-1.293),'請勿靠近車門','2d455c','f3f6f6',I)
    from detail import cabin as fixtures
    fixtures.ceiling(m,a,b,False,m.profile['series']=='heritage',soft)
    saloon.furnish(m,key,u,[(l+.071,r-.071) for l,r in gaps],style)
    if cab: cab_wall(m,key,u,b,style)
    for d,z in [(-1,a)]+([] if cab else [(1,b)]):
        end_wall(m,z,d,True,True,color_at(u,1.11))
        m.box(-1.33,3.118,z-.054,1.33,3.315,z+.054,STEEL)
        for t in (-1,1):
            m.box(t*.716,1.016,z-d*.066,t*1.32,3.115,z-d*.098,'d2d9dc',I)
            m.rod((t*.828,1.06,z-d*.181),(t*.828,3.077,z-d*.181),.024,'9fadb6',I,6)
            m.box(t*.894,2.663,z-d*.099,t*1.23,2.816,z-d*.112,u['accent'],I)
            for k in range(5):
                m.box(t*.916,1.273+k*.047,z-d*.1,t*1.26,1.286+k*.047,z-d*.114,'596870',I)

def equipment(m,key,u,a,b,pan):
    silver=color_at(u,3.04)
    colors=[silver,silver,'c5cdd1','b9c3c7','a5b0b6','a0aaaf','a5afb4']
    if key=='tcgreen':colors[:4]=['65c281','019b73','019b73','008c68']
    if key in HK:colors[2:]=['adb3b5','a8afb6','98a0a6','92979e','8a949d']
    for s in (-1,1):
        crown.skin(m,s,a,b,PROFILE,colors)
        crown.conduit(m,s,a,b,True)
        for j in range(3 if key in HK else 2):
            x=.263*j+.346
            m.box(x*s,3.562,a+.07,(x+.031)*s,3.624-j*.02,b-.07,ALLOY)
    for z in [a+2.367,b-2.367]:
        m.box(-.899,3.539,z-1.912,.899,3.735,z+1.912,'939ea6')
        m.box(-.886,3.735,z-1.897,.886,3.81,z+1.897,'c1cacf')
        service.cover(m,z,3.81,1.772,3.794)
        for pos in (-1,1):
            service.fan(m,z+pos*1.027,3.81,.572)
            for t in (-1,1):
                service.louvre(m,pos,.902,z+t*.69,3.668,1.28,.118,4)
    if pan:
        z=a+5.96
        from detail import collector
        collector.bed(m,z,3.625,2.563,False)
        panto(m,z,3.625,1,key!='gz5')
        collector.feeder(m,z,3.625,-1,True)
    if b-a>17:
        m.box(-.348,3.596,b-5.44,.348,3.802,b-4.82,'626f77')
        m.box(-.366,3.806,b-5.46,.366,3.834,b-4.8,'a6b0b5')

def under(m,key,u,a,b,cab):
    # Service equipment, compressor cylinder and traction cabinet between bogies.
    p,q=bogie_offsets(key,u,cab)
    lo,hi=-q+1.92,-p-1.92
    for s in (-1,1):
        m.box(s*1.273,.734,a,s*1.42,.92,b,color_at(u,.963))
        m.box(s*1.33,.706,a,s*1.419,.736,b,'566570')
        m.box(s*.88,.641,a+.13,s*1.11,.806,b-.056,'414c54')
        if key in EXPRESS or key=='bj19':
            m.box(s*1.19,.475,lo-.13,s*1.387,.732,hi+.13,STEEL)
            for j in range(7):
                z=lo+(hi-lo)*j/7
                stop=z+(hi-lo)/7
                stripe(m,s,z+.012,stop-.011,.52,.716,'bec4c9' if j!=2 else '626e77',1.391)
                service.bay(m,s,1.393,(z+stop)/2,.618,stop-z-.026,.196,j,j in (1,4),True,j==3)
        for i in range(4):
            z=lo+(hi-lo)*i/4
            span=(hi-lo)/4
            m.box(.045*s,.39,z+.049,1.165*s,.789,z+span-.057,'414953')
            m.box(1.164*s,.408,z+.094,1.19*s,.72,z+span-.111,'66707a')
            if key not in EXPRESS and key!='bj19':
                for j in range(2):
                    service.bay(m,s,1.191,z+span*(j+.5)/2,.564,
                                span/2-.202,.314,i*2+j,(i+j)%3==2,True,i==1 and not j)
            if i%2==0:
                m.box(.571*s,.342,z+.183,1.113*s,.393,z+span-.181,'313b45')
        m.rod((.977*s,.471,lo+.3),(.977*s,.471,hi-.19),.154,'5e6671')
    if key=='gz5':
        m.box(-.38,.267,lo+.5,.38,.399,hi-.5,'343c49')
        m.box(-.324,.248,lo+.55,.324,.271,hi-.55,STEEL)

def make(atlas,key,u,mod,role,style):
    atlas.profile=dict(key=key,role=role,number=u['number'],accent=u['accent'],
                       series='metro',style=style,city=u['city'],line=u['line'])
    m=Mesh(atlas)
    L,a,b,dw,zs=geometry(key,u,role)
    cab=role in 'HTCD'
    gaps=sidewalls(m,key,u,mod,a,b,zs,dw,cab,style)
    fit(m,key,u,a,b,zs,dw,gaps,cab,style)
    equipment(m,key,u,a,b,role in 'PCD' or (key=='gz5' and (cab or style=='depot')))
    under(m,key,u,a,b,cab)
    coupler(m,L,-1)
    if cab:
        mod.front(m,key,b,L/2)
        mount(m,key,u,mod,b)
    else:
        coupler(m,L,1)
    from detail import information
    information.display(m)
    m.profile['endpos']=L/2
    m.profile['dest']=u['dest']
    # Adapt the width to the MTR platform gauge, normalising normals after scaling.
    scale=(1.464 if u['mid']>21 or u['train'].startswith('A') else 1.397)/W
    m.profile['half']=W*scale
    m.terminals=[(x*scale,y,z,d) for x,y,z,d in m.terminals]
    m.v={(round(x*scale,7),y,z):i for (x,y,z),i in m.v.items()}
    m.vn={unit((x/scale,y,z)):i for (x,y,z),i in m.vn.items()}
    assert set(m.vn.values())==set(range(1,len(m.vn)+1))
    return m
