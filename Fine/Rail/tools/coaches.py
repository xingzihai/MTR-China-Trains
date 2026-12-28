"""Common passenger-car construction. All dimensions in Minecraft blocks."""
import math
from mesh import Mesh
from running import DARK,STEEL,BLACK,EDGE,panto,coupler

W=1.42
I='interior'
WOOD='9a694a@wood'
CHROME='a4b2bb@metal'
INOX='b6bcbf@metal'
CLOTH='e8e4d4@fabric'
RUBBER='414951@rubber'
SIL='e0e5e7'
RED='d51631'
GREEN='204c39'
YELLOW='ffca4c'
BAND='16212b'
CREAM='e9e5d9'

def side(s,z,y,w,h,x=W+.007):
    return [(s*x,y+v*h/2,z-s*u*w/2) for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]]

def floor(m,x1,z1,x2,z2,name):
    m.box(x1,1,z1,x2,1,z2,'ffffff','hit_floor_'+name)

def stripe(m,s,a,b,lo,hi,col,x=W+.003,g='body'):
    if b-a>1e-5:
        m.face(side(s,(a+b)/2,(lo+hi)/2,b-a,hi-lo,x),col,g)

def wall(m,s,a,b,lo,hi,col,lining=CREAM):
    if b<=a: return
    stripe(m,s,a,b,lo,hi,col,W)
    stripe(m,-s,a,b,lo,hi,lining,-(W-.094),'interior')

def rounded(z,y,w,h,r):
    return [(z+dx,y+dy) for dx,dy in [
        (-w/2+r,h/2),(w/2-r,h/2),(w/2,h/2-r),(w/2,-h/2+r),
        (w/2-r,-h/2),(-w/2+r,-h/2),(-w/2,-h/2+r),(-w/2,h/2-r)]]

def softcorners(z,y,w,h,r):
    """Clockwise outline with 3 segments per quadrant, also at zero radius."""
    r=min(w*.48,h*.48,r)
    return [(z+sx*(w/2-r)+r*math.cos(a),y+sy*(h/2-r)+r*math.sin(a))
            for sx,sy,i in [(-1,1,6),(1,1,3),(1,-1,0),(-1,-1,-3)]
            for j in range(4) for a in [math.pi*(i-j)/6]]

def window(m,s,z,y,w,h,cr,frame=None,tint=None):
    # Thin double-sided panes with a bevelled, recessed surround.
    def ring(points,x): return [(s*x,j,i) for i,j in points]
    outer=ring(softcorners(z,y,w,h,0),W)
    cut=ring(softcorners(z,y,w,h,.106 if cr else .052),W)
    lip=ring(softcorners(z,y,w-.08,h-.08,.082 if cr else .036),W-.016)
    inner=ring(softcorners(z,y,w-.08,h-.08,.082 if cr else .036),W-.094)
    lining=ring(softcorners(z,y,w,h,0),W-.094)
    for a,b,c,g,d in [(outer,cut,frame or (BAND if cr else GREEN),'body',s),(cut,lip,'0d161d' if cr else 'a7aaa3','body',s),
                      (lining,inner,'abaca7' if cr else '878880','interior',-s)]:
        for i in range(len(lip)): m.face([a[i-1],a[i],b[i],b[i-1]],c,g,(d,0,0))
    for i in range(len(lip)):
        pts=[lip[i-1],lip[i],inner[i],inner[i-1]]
        m.face(pts,'363e42','interior',(0,y-pts[0][1],z-pts[0][2]))
    m.face(lip,tint or ('193848b8' if cr else '42717b87'),'glass',(s,0,0))
    m.face(inner,'95b5be44','glass',(-s,0,0))
    stripe(m,s,z-w/2+.14,z+w/2-.14,y+h/2-.108,y+h/2-.064,'89b4c461',W-.014,'glass')
    if cr:
        # Extruded guide track, rolled blind with centre pull and a wood-tone reveal.
        m.box(s*1.292,y+h*.5-.02,z-w/2,s*1.325,y+h*.5+.027,z+w/2,'beb7aa',I)
        m.box(s*1.285,y+h*.5-.044,z-.076,s*1.307,y+h*.5-.01,z+.076,'787c80',I)
        m.box(s*1.297,y-h*.5-.015,z-w/2,s*1.327,y-h*.5+.02,z+w/2,INOX,I)
    else:
        m.box(s*(W-.085),y+.144,z-w/2,s*(W+.006),y+.186,z+w/2,'727e80')
        m.box(s*(W-.08),y-h/2-.018,z-w/2,s*(W+.024),y-h/2+.025,z+w/2,'9ca5a0')

def passenger_door(m,s,z,cr,index,direction,bands=None):
    col=bands[0][1] if bands else (SIL if cr else GREEN)
    # Preserve the underlying coach variant without obscuring the glazing.
    if bands and not cr:col=next((c for hi,c in bands if hi>=2.36),col)
    g='door_'+index
    m.doors[g]=(s*1.68,-direction*16.5)
    x=W+.006
    # The moving leaf fills a real opening in the body. Its insertion and
    # translation are both supplied by MTR's plug-door animation.
    radius=.094 if cr else .064
    h,w=(.836,.526) if cr else (.756,.569)
    cy=2.335
    low,high=cy-h*.5,cy+h*.5
    l,r=z-w*.5,z+w*.5
    back=W-.053
    # Four strips and cut corners, not a painted square on a solid leaf.
    for L,R,a,b in [(z-.487,z+.487,1.005,low),(z-.487,z+.487,high,3.075),
                    (z-.487,l,low,high),(r,z+.487,low,high)]:
        m.box(s*back,a,L,s*x,b,R,col,g)
    def ring(xx,dr,rad):
        return [(s*xx,y,t) for t,y in softcorners(z,cy,w-dr,h-dr,rad)]
    cup=ring(x+.006,0,0)
    gasket=ring(x+.012,0,radius)
    lip=ring(x-.009,.064,radius*.77)
    liner=ring(back,.064,radius*.77)
    room=ring(back-.003,0,0)
    for a,b,c,d in [(cup,gasket,BLACK,s),(gasket,lip,'23313b',s),
                    (liner,room,'495456',-s),(liner,lip,'334043',0)]:
        for j in range(len(a)):
            mid=(0,cy-(a[j][1]+a[j-1][1])*.5,z-(a[j][2]+a[j-1][2])*.5)
            m.face([a[j-1],a[j],b[j],b[j-1]],c,g,(d,0,0) if d else mid)
    pane='pane_'+index
    m.face(lip,'19384894' if cr else '42717b78',pane,(s,0,0))
    m.face(liner,'95b5be39',pane,(-s,0,0))
    stripe(m,s,l+.132,r-.094,high-.113,high-.086,'a2c6d459',x-.007,pane)
    # Inner safety plate and polished tread move with the leaf.
    m.label(side(-s,z,low-.077,.46,.079,-back+.004),'请勿倚靠车门','1f2934','f9c84d',g)
    stripe(m,-s,z-.45,z+.45,1.063,1.259,CHROME,-back+.003,g)
    m.box(s*(back-.01),1.76,z-.413,s*(back-.053),2.155,z-.382,INOX,g)
    for yy in (1.751,2.145):
        m.box(s*back,yy,z-.42,s*(back-.047),yy+.028,z-.375,'45505d',g)
    for d in [-1,1]:
        m.box(s*(W-.095),1,z+d*.485,s*(W+.011),3.09,z+d*.505,DARK)
        m.box(s*(x+.001),1.03,z+d*.462,s*(x+.008),3.037,z+d*.477,'80888b',g)
    m.box(s*(W-.096),3.075,z-.5,s*(W+.01),3.098,z+.5,DARK)
    m.box(s*(W-.095),.956,z-.53,s*1.48,1.007,z+.53,'9fa5a0')
    def paint(y,Y,c):
        if y>=Y:return
        for a,b,L,R in [(y,min(Y,low),z-.46,z+.46),(max(y,high),Y,z-.46,z+.46),
                         (max(y,low),min(Y,high),z-.46,l),(max(y,low),min(Y,high),r,z+.46)]:
            if b>a:stripe(m,s,L,R,a,b,c,x+.003,g)
    if bands:
        y=1.016
        for top,color in bands:
            if top>y: paint(y,min(3.06,top),color)
            y=max(y,top)
        stripe(m,s,z-.475,z+.475,1.038,1.075,INOX,x+.005,g)
    elif cr:
        stripe(m,s,z-.475,z+.475,1.565,1.803,RED,x+.003,g)
        paint(1.803,2.883,BAND)
        stripe(m,s,z-.475,z+.475,1.038,1.075,'a2adb4',x+.003,g)
    else:
        stripe(m,s,z-.475,z+.475,1.452,1.505,YELLOW,x+.003,g)
        stripe(m,s,z-.475,z+.475,2.996,3.046,YELLOW,x+.003,g)
        for i in range(2):
            m.box(s*1.19,.48+i*.24,z-.435,s*1.44,.535+i*.24,z+.435,'65706c')
        for d in [-1,1]:
            m.rod((s*1.46,1.15,z+d*.55),(s*1.46,2.25,z+d*.55),.022,'c3c5b9',n=6)
    m.box(s*(x+.01),1.735,z-.39,s*(x+.035),1.781,z-.21,INOX,g)
    stripe(m,s,z-.11,z+.11,1.13,1.155,'ffc231',x+.011,g)
    m.box(s*1.04,1,z-.496,s*1.52,1,z+.496,'ffffff','hit_door_'+index)
    # In MTR 4.1 beta 2 the OBJ renderer reverses X in the vehicle frame,
    # while the doorway matcher compares raw X bounds. Give it a separate
    # reference under the sill so the physical door stays on the platform side.
    # Do not extend the moving leaf's own collision box across the aisle.
    m.face([(-s*1.04,.998,z-.496),(-s*1.041,.998,z-.496),
            (-s*1.04,.999,z-.495)],'454a54','ref_'+index)

def cabin(m,a,b,cr,diner,carpet=None,racks=True):
    # Side luggage racks, lighting strips, trim and carpet.
    m.box(-W+.008,.875,a,W-.008,.994,b,'626e77' if cr else '48504b')
    m.box(-1.33,.994,a,1.33,1,b,'7b8589' if cr else '978975','interior')
    tiles=math.ceil((b-a)/1.53)
    for i in range(tiles):
        lo=a+(b-a)*i/tiles
        hi=a+(b-a)*(i+1)/tiles
        for x,X,c,y in [(-1.33,-.36,'7b8589@rubber',1.001),(.36,1.33,'7b8589@rubber',1.001),
                        (-.36,.36,(carpet or ('556774' if cr else '70695c'))+'@fabric',1.004)]:
            m.face([(x,y,lo),(x,y,hi),(X,y,hi),(X,y,lo)],c,I,(0,1,0))
    for s in (-1,1):
        m.box(s*.352,1.002,a,s*.36,1.005,b,'b9b39f',I)
    m.box(-1.337,3.136,a,1.337,3.21,b,'eee9d9','interior')
    for j in range(1,math.ceil((b-a-.44)/2.42)):
        z=a+j*2.42
        m.box(-.61,3.128,z-.011,.61,3.136,z+.011,'bdbeb7','interior')
        if j%2:
            for k in range(5):
                m.box(-.208,3.124,z+.206+k*.049,.208,3.135,z+.233+k*.049,'8b8c85','interior')
    for s in [-1,1]:
        m.box(s*.63,3.098,a,s*.785,3.135,b,'fff7dd','light')
        if not racks: continue
        m.box(s*.579,3.099,a,s*.598,3.13,b,CHROME,I)
        m.box(s*.79,3.115,a,s*.818,3.127,b,'686c73',I)
        m.box(s*.855,2.852,a+.4,s*1.34,2.914,b,'d4d1c5' if cr else 'a59679','interior')
        m.box(s*.838,2.83,a+.4,s*.89,2.97,b,'bfc4c0' if cr else '706d61','interior')
        m.box(s*.51,3.122,a,s*.546,3.135,b,'9da4a7' if cr else 'a99780','interior')
        m.box(s*.88,2.821,a+.4,s*1.02,2.848,b,'fffaec','light')
        m.box(s*.839,2.951,a+.4,s*.892,2.977,b,CHROME,I)
        m.box(s*1.019,2.839,a+.4,s*1.312,2.848,b,'d9d9d1',I)
        for i in range(3):
            x=.81+.010*i
            m.box(s*x,3.016+.022*i,a+.4,s*(x+.012),3.028+.022*i,b,'60686d',I)
        for j in range(int((b-a-.7)/2.4)):
            z=a+.7+j*2.4
            m.box(s*.86,2.91,z,s*1.33,3.127,z+.05,'b1b7b3','interior')
            m.box(s*.63,3.087,z,s*.79,3.123,z+.028,'b0b4ae','interior')
            m.box(s*.837,2.972,z,s*.876,3.132,z+.04,INOX,I)
            m.box(s*1.011,2.82,z,s*1.265,2.854,z+.045,'adaeaa',I)
            m.box(s*1.061,2.814,z+.004,s*1.171,2.827,z+.042,'ffefc2','light')
    if diner:
        m.box(-1.29,1,-3.2,-.52,1.95,3.2,WOOD,I)
        m.box(-1.3,1.95,-3.24,-.48,2.015,3.24,'e0caa9','interior')
        m.box(-1.32,2.24,-2.2,-1.13,2.82,2.2,WOOD,I)
        m.box(-1.26,2.82,-2.19,-1.17,2.86,2.19,'806652','interior')
        m.label([(-1.125,2.77,1.35),(-1.125,2.34,1.35),(-1.125,2.34,-1.35),(-1.125,2.77,-1.35)],'餐吧  ·  CAFÉ','ffdf9c','55392d','interior')
        m.box(.99,1.75,-3,1.34,1.82,3,WOOD,I)
        for sign in [-1,1]:
            z=sign*2.54
            m.box(-1.29,2.015,z-.3,-.88,2.475,z+.3,'414146','interior')
            m.box(-.88,2.282,z-.291,-.78,2.459,z+.291,'171e27','interior')
            m.box(-.78,2.34,z-.127,-.776,2.42,z+.127,'a8d9cd','light')
            for q in [-1,1]:
                m.rod((-.816,2.014,z+q*.147),(-.816,2.155,z+q*.147),.061,'eee5dd','interior')
                m.rod((-.816,2.126,z+q*.147),(-.816,2.155,z+q*.147),.064,'854a38','interior')
            m.box(-.526,1.153,sign*.034,-.51,1.854,sign*3.14,WOOD,I)
        # Fascia inlay, lamp and transparent sneeze guard.
        m.box(-.488,1.965,-3.215,-.474,1.987,3.215,CHROME,I)
        m.box(-1.157,2.259,-2.12,-1.119,2.272,2.12,'ffefc9','light')
        for zz in (-1.54,-.54,.54,1.54):
            m.box(-.786,2.026,zz-.41,-.625,2.09,zz+.41,CHROME,I)
            m.box(-.779,2.088,zz-.397,-.63,2.093,zz+.395,'c59b6b',I)
        for zz in (-2,2):
            m.box(-.587,2.01,zz-.012,-.56,2.264,zz+.012,INOX,I)
        for normal in (-1,1):
            m.face([(-.569,2.067,-2),(-.569,2.067,2),(-.612,2.247,2),(-.612,2.247,-2)],
                   '8cb3bb3b','glass',(normal,0,0))
        for z in [-2.34,-.78,.78,2.34]:
            m.rod((.855,1.01,z),(.855,1.48,z),.058,CHROME,I)
            m.rod((.855,1.47,z),(.855,1.58,z),.214,'434f63@leather',I,10)

def _section(m,s,z,d,l,r,profile,cloth,edge=None):
    """Extrude a shaped cushion. The top of each wrap has its own UV strip."""
    Y=sum(p[0] for p in profile)/len(profile)
    U=sum(p[1] for p in profile)/len(profile)
    left,right=[[(s*x,y,z+d*u) for y,u in profile] for x in (l,r)]
    m.face(left,cloth,I,(-s,0,0))
    m.face(right,cloth,I,(s,0,0))
    for n,(y,u) in enumerate(profile):
        yo,uo=profile[n-1]
        # Select the outward normal of every convex cross-section edge.
        v,w=uo-u,y-yo
        sign=1 if v*(y-Y)+w*(u-U)>0 else -1
        m.face([left[n-1],left[n],right[n],right[n-1]],
               edge.get(n,cloth) if edge else cloth,I,(0,sign*v,d*sign*w))

def _tray(m):
    """Shared seat-back laminate. The latch and pocket have separate relief."""
    key='seatback_4'
    if key not in m.atlas.tiles:
        from PIL import Image,ImageFont,ImageDraw
        im=Image.new('RGB',(192,147),'#69777e')
        dr=ImageDraw.Draw(im)
        dr.rounded_rectangle((1,1,190,145),12,'#a7b0b1',outline='#aab9bd',width=3)
        dr.rounded_rectangle((8,9,183,138),8,'#d9dad3',outline='#888e8d')
        dr.rounded_rectangle((12,13,179,133),6,'#ced1cf',outline='#fffcf2')
        f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',14,index=2)
        dr.text((96,82),'离座请收起小桌板',anchor='mm',font=f,fill='#454f58')
        for x in (24,167):
            dr.ellipse((x-3,118,x+3,124),'#838d8c')
            dr.line((x-1,120,x+1,122),'#e7edea')
        for y in (29,35,41): dr.line((59,y,133,y),'#b9bdbb',width=2)
        m.atlas.tile(key,im)
    return m.atlas.tiles[key]

def _places(m,s,z,num,layout):
    # Two split digits plus the seat-letter strip let every row share a small atlas.
    from PIL import Image,ImageFont,ImageDraw
    x=.836
    mid=2.898
    positions=f'{num:02d}'+layout
    for i,c in enumerate(positions):
        key='rack-'+c
        if key not in m.atlas.tiles:
            im=Image.new('RGB',(31,40),'#2d3c48')
            d=ImageDraw.Draw(im)
            font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',30)
            d.text((15,18),c,font=font,fill='#ffeeab' if i<2 else '#fafafa',anchor='mm')
            m.atlas.tile(key,im)
        offs=(-(len(positions)-1)*.5+i)*.045
        m.face(side(-s,z+s*offs,mid,.045,.064,-x),None,I,uv=m.atlas.tiles[key])

def seats(m,lo,hi,cr,first,diner,cloth=None,reverse=False):
    pitch=(1.195 if first else 1.015) if cr else 1.55
    count=int((hi-lo)/pitch)
    for i in range(count):
        z=(lo+hi)/2+pitch*(i-(count-1)/2)
        if diner and abs(z)<3.85: continue
        for s in [-1,1]:
            row=2 if first or s==-1 else 3
            x0,x1=(.417,1.307) if row==2 and not first else (.305,1.307)
            if row==3: x0=.293
            color=cloth or (('733846' if first else '345578') if cr else '386c65')
            color+='@fabric' if cr else '@leather'
            d=1 if reverse else -1
            if not cr:d=1 if i%2 else -1
            def box(l,y,u,r,Y,v,c):
                m.box(s*l,y,z+d*u,s*r,Y,z+d*v,c,I)
            box(x0+.115,1.008,-.155,x1-.115,1.386,.155,'555958')
            _section(m,s,z,d,x0,x1,[(1.36,-.241),(1.392,-.28),(1.464,-.285),(1.497,-.246),
                                     (1.483,.217),(1.36,.242)],color,{0:'414b55',1:'535e69'})
            if cr:
                _places(m,s,z,i+1,'DF' if s<0 else 'AC' if first else 'ABC')
                for j in range(row):
                    l=x0+(x1-x0)*j/row
                    r=l+(x1-x0)/row
                    center=(l+r)*.5
                    # An angled high back with rolled shoulders and cotton antimacassar.
                    _section(m,s,z,d,l+.006,r-.006,
                             [(1.392,.138),(1.617,.145),(1.998,.186),(2.116,.202),
                              (2.175,.226),(2.201,.268),(2.198,.341),(2.162,.37),
                              (2.009,.35),(1.39,.27)],color,
                             {3:CLOTH,4:CLOTH,5:CLOTH,6:CLOTH,7:CLOTH,8:CLOTH})
                    # Upright at the aisle, satin inlay and rotary armrest.
                    box(l,1.606,-.205,l+.041,1.672,.205,'59636e')
                    m.face([(s*x,1.674,z+d*t) for x,t in [(l,-.182),(l,.197),(l+.041,.197),(l+.041,-.182)]],
                           CHROME,I,(0,1,0))
                    if j==0:box(l+.004,1.438,.023,l+.034,1.62,.107,CHROME)
                    def upper(y):return .277+(y-1.39)*.13
                    def face(w,y,Y,bias=0):
                        return [(s*center+d*u*min(w,(r-l)*.407),v,z+d*(upper(v)+bias))
                                for u,v in ((-1,Y),(-1,y),(1,y),(1,Y))]
                    m.face(face(.17,1.624,1.897),None,I,uv=_tray(m))
                    box(center-.026,1.862,.341,center+.026,1.912,.362,INOX)
                    m.face(face(.153,1.429,1.581,.007),RUBBER,I)
                    m.face(face(.153,1.564,1.587,.01),'87959b',I)
                    m.face(face(.112,1.586,1.608,.009),'e0dbcd',I)
            else:
                _section(m,s,z,d,x0,x1,
                         [(1.39,.14),(1.893,.175),(1.951,.196),(1.977,.226),
                          (1.967,.312),(1.93,.342),(1.399,.29)],color,{2:CLOTH,3:CLOTH,4:CLOTH,5:CLOTH})
                box(x0,1.674,.18,x0+.032,1.702,.301,CHROME)
                if i%2==0 and i<count-1:
                    m.box(s*.68,1.722,z+.486,s*1.31,1.782,z+1.065,WOOD,I)
                    m.box(s*.697,1.782,z+.51,s*1.31,1.789,z+1.041,'e3d2b5',I)
                    m.box(s*1.214,1.13,z+.745,s*1.31,1.726,z+.82,CHROME,I)
                    m.box(s*1.174,1.787,z+.571,s*1.275,1.861,z+.941,'777c6e',I)
                    for h in (0,.123,.246):
                        m.box(s*1.153,1.859,z+.587+h,s*1.284,1.883,z+.671+h,'999f9b',I)

def end_wall(m,z,s,cr,open_end=True,paint=None):
    col=paint or (SIL if cr else GREEN)
    inner=.623 if open_end else 0
    for t in [-1,1]:
        m.box(t*inner,.944,z,t*1.417,3.143,z-.054*s,col)
        m.box(t*.623,.96,z+.003*s,t*.709,3.139,z+.069*s,DARK)
        for k in range(3):
            off=(.04+k*.082)*s
            m.box(t*.623,1,z+off,t*.694,3.142,z+off+.054*s,BLACK if k%2 else '373d46')
    m.box(-.71,3.117,z,.71,3.235,z+.251*s,DARK)
    m.box(-.71,.904,z,.71,1,z+.262*s,STEEL)
    if not open_end:
        m.box(-.54,1,z+s*.01,.54,3.05,z+s*.04,'34483d')
        m.box(-.365,1.86,z+s*.04,.365,2.76,z+s*.06,'203743')
        m.box(-.562,1,z-s*.058,.562,3.055,z-s*.073,'9a9e94','interior')
        m.box(-.499,1,z-s*.074,.499,3.012,z-s*.082,'d9d6c8','interior')
        m.box(-.335,1.86,z-s*.083,.335,2.732,z-s*.092,'27424d','interior')
        m.box(.261,1.701,z-s*.095,.442,1.739,z-s*.118,'616466','interior')
        if s < 0:
            for t in [-1,1]:
                m.disc((t*1.044,1.67,z+s*.019),(0,0,s),.102,DARK)
                m.disc((t*1.044,1.67,z+s*.025),(0,0,s),.075,'ff3425','light')
    if not cr:
        for t in [-1,1]:
            m.rod((t*.957,.866,z+.105*s),(t*.957,2.974,z+.105*s),.022,EDGE)
            if t>0:
                for i in range(6):
                    m.box(.966,1.1+i*.34,z+s*.07,1.35,1.135+i*.34,z+s*.129,STEEL)
    return

def roof(m,a,b,cr,paint=None):
    if cr:
        points=[(W,3.09),(1.417,3.175),(1.38,3.322),(1.281,3.454),(1.116,3.54),(.87,3.582),(.51,3.608),(0,3.616)]
        shades=[SIL,'dde2e5','d6dbdf','cdd4da','bbc3cb','b2bbc3','a6b0b9']
    else:
        points=[(W,3.09),(1.418,3.22),(1.319,3.417),(1.115,3.584),(.783,3.69),(.413,3.765),(0,3.78)]
        shades=[GREEN,'7b8683','919b98','9ea6a1','a3aba5','adb3b0']
    if paint: shades=paint
    # Monotone cubic in each coordinate interpolates every surveyed roof
    # station while holding a vertical tangent at the wall and a level crown.
    stations=points
    def tangent(j,axis):
        if j==0:return 0 if axis==0 else stations[1][1]-stations[0][1]
        if j==len(stations)-1:return stations[-1][0]-stations[-2][0] if axis==0 else 0
        l=stations[j][axis]-stations[j-1][axis]
        r=stations[j+1][axis]-stations[j][axis]
        return 2*l*r/(l+r) if l*r>0 else 0
    def sample(j,t,axis):
        return ((2*t-3)*t*t+1)*stations[j][axis]+(3-2*t)*t*t*stations[j+1][axis]+(1-t)**2*t*tangent(j,axis)+(t-1)*t*t*tangent(j+1,axis)
    points=[tuple(sample(j,k/3,axis) for axis in (0,1)) for j in range(len(stations)-1) for k in range(3)]+[stations[-1]]
    shades=[shade for shade in shades for _ in range(3)]
    for s in [-1,1]:
        for ((x,y),(u,v)),c in zip(zip(points,points[1:]),shades):
            m.face([(x*s,y,a),(u*s,v,a),(u*s,v,b),(x*s,y,b)],c,'body',(s,1,0))
        for z,t in [(a,-1),(b,1)]:
            m.face([(x*s,y,z) for x,y in points]+[(0,3.09,z)],shades[1],'body',(0,0,t))
    if cr:
        for s in [-1,1]:
            m.box(.896*s,3.53,a,.939*s,3.604,b,'abb5bc')
        for z in [a+3.28,b-2.55]:
            m.box(-.73,3.59,z-1.5,.73,3.67,z+1.5,'9eabb6')
            for s in [-1,1]:
                m.box(.07*s,3.67,z-.72,.638*s,3.681,z+.72,'46525e')
                for j in range(-7,8):
                    m.box(.066*s,3.68,z+j*.09-.018,.641*s,3.697,z+j*.09+.018,'87929a')
    else:
        for s in [-1,1]:
            m.box(s*1.411,3.197,a,s*1.474,3.247,b,'556662')
            for x,y in [(.49,3.75),(.885,3.656)]:
                m.box(s*x,y-.02,a,s*(x+.042),y+.032,b,'7b8581')
            z=s*8.47
            m.box(-.931,3.635,z-1.70,.931,3.958,z+1.70,'7b8381')
            m.box(-.911,3.958,z-1.691,.911,4.013,z+1.691,'9ba5a2')
            for d in [-1,1]:
                m.rod((0,4.01,z+d*.785),(0,4.032,z+d*.785),.56,'333e41',n=14)
                for k in range(-5,6):
                    w=math.sqrt(.56**2-(k*.099)**2)
                    m.box(-w,4.032,z+d*.785+k*.099-.018,w,4.05,z+d*.785+k*.099+.018,'79817e')
                for k in range(5):
                    m.box(.93*d,3.739+k*.04,z-1.48,.946*d,3.76+k*.04,z+1.48,'48544f')
        for z in [-5,-3,-1,1,3,5]:
            m.box(-.183,3.772,z-.117,.183,3.839,z+.117,'7b8581')
            m.box(-.222,3.839,z-.161,.222,3.864,z+.161,'a2aca8')

def panels(m,s,a,b,windows,cr):
    if b<=a: return
    if cr:
        bands=[(.91,1.565,SIL),(1.565,1.803,RED),(1.803,1.902,BAND),(2.773,2.883,BAND),(2.883,3.09,SIL)]
        low,high=1.902,2.773
        base=BAND
    else:
        bands=[(.91,1.452,GREEN),(1.452,1.505,YELLOW),(1.505,1.759,GREEN),(2.805,2.996,GREEN),
               (2.996,3.046,YELLOW),(3.046,3.09,GREEN)]
        low,high=1.759,2.805
        base=GREEN
    for y,Y,c in bands: wall(m,s,a,b,y,Y,c)
    prev=a
    for z,w in windows:
        if z-w/2<a or z+w/2>b: continue
        wall(m,s,prev,z-w/2,low,high,base)
        window(m,s,z,(low+high)/2,w,high-low,cr)
        prev=z+w/2
    wall(m,s,prev,b,low,high,base)
    if cr:
        stripe(m,s,a,b,1.555,1.575,'af1e33')
        stripe(m,s,a,b,1.014,1.036,'a7b1b9')
    else:
        stripe(m,s,a,b,.939,.992,'163c2f')

def underframe(m,a,b,cr,cab,limits=None):
    if cr:
        for s in [-1,1]:
            stripe(m,s,a,b,.77,.91,'bdc6ce',W-.004)
            stripe(m,s,a,b,.737,.77,'586470',W-.005)
            m.box(s*1.26,.727,a,s*(W-.013),.872,b,'b1bac1')
            lo,hi=(-8.18,5.45) if cab else (-6.91,6.91)
            if limits: lo,hi=limits
            count=round((hi-lo)/1.31)
            m.box(.4*s,.35,lo,s*1.327,.789,hi,'515f69')
            for j in range(count):
                v=lo+(hi-lo)*j/count
                u=lo+(hi-lo)*(j+1)/count-.019
                m.box(s*1.325,.388,v,s*1.384,.719,u,'929fa9')
                for h in (.405,.693):stripe(m,s,v+.017,u-.017,h,h+.011,CHROME,1.387)
                for p in (v+.061,u-.061):
                    stripe(m,s,p-.016,p+.016,.603,.655,'43515d',1.389)
                if j%3==1:
                    for k in range(4):
                        stripe(m,s,v+.13,u-.13,.446+k*.06,.476+k*.06,'556471',1.39)
                else:
                    stripe(m,s,v+.13,v+.268,.63,.669,'586671',1.39)
                    stripe(m,s,v+.16,v+.245,.644,.659,INOX,1.393)
            for z,Z in [(a,a+1.61)]+([] if cab else [(b-1.61,b)]):
                m.box(s*1.03,.437,z,s*1.359,.773,Z,'85939e')
    else:
        m.box(-1.29,.752,a+.02,1.29,.887,b-.02,'343e42')
        for z,w in [(-5.95,1.73),(-3.83,2.0),(-1.93,1.31),(.04,2.23),(2.5,2.23),(5.38,2.85)]:
            m.box(-1.116,.359,z-w/2,1.116,.766,z+w/2,'424c4f')
            for s in [-1,1]:
                m.box(1.117*s,.398,z-w/2+.033,s*1.148,.725,z+w/2-.033,'566163')
                for j in [-1,1]: m.box(s*1.146,.35,z+j*w*.389,1.17*s,.754,z+j*w*.389+.054,'313b3e')

def coach(atlas,kind):
    m=Mesh(atlas)
    cr=kind.startswith('cr400af')
    cab=kind in ('cr400af_head','cr400af_tail')
    first=kind=='cr400af_head'
    diner=kind=='cr400af_cafe'
    length=27.525 if cab else (25.65 if cr else 25.5)
    a=-length/2+.375
    b=5.42 if cab else -a
    doors=[a+1.208] if cab else [a+1.208,b-1.208]
    if cr:
        nz=8 if cab else 11
        w=1.404 if cab else 1.50
        zl,zh=(a+3.12,b-2.81) if cab else (a+3.23,b-3.23)
    else:
        nz,w,zl,zh=12,1.212,-9.16,9.16
    windows=[(zl+(zh-zl)*i/(nz-1),w) for i in range(nz)]
    for s in [-1,1]:
        prev=a
        for j,z in enumerate(doors):
            panels(m,s,prev,z-.493,windows,cr)
            passenger_door(m,s,z,cr,('left_' if s<0 else 'right_')+str(j),1 if j==0 else -1)
            prev=z+.493
        panels(m,s,prev,b,windows,cr)
        for z in doors:
            d=1 if z<0 else -1
            m.disc((s*1.431,1.687,z+d*.613),(s,0,0),.049,'334049')
            m.disc((s*1.435,1.687,z+d*.613),(s,0,0),.03,'82e48d')
            if cr:
                m.label(side(s,z-d*.823,2.364,.329,.257),('01' if first else '08') if cab else 'CR','eee7cb',BAND,font='din')
                stripe(m,s,z-.105,z+.105,3.115,3.18,'34404b',W+.012)
                stripe(m,s,z-.075,z+.075,3.128,3.167,'f2a842',W+.014)
            else:
                m.label(side(s,z+d*.987,2.32,.63,.22),'硬 座','fbecce',GREEN)
        if cr:
            m.label(side(s,-4.75 if cab else -.2,1.287,2.088,.196),'CR400AF-2007','273442',SIL,font='din')
            if cab:
                m.label(side(s,4.248,2.388,1.683,.485),'复兴号','f5f3ec',BAND,font='serif')
                m.label(side(s,4.248,1.28,1.331,.184),'中国铁路','3f4851',SIL)
            else:
                m.label(side(s,7.79,1.265,1.2,.143),'餐车' if diner else '二等座','394351',SIL)
                m.label(side(s,-7.80,1.272,1.61,.16),'CHINA RAILWAY','394351',SIL,font='din')
        else:
            stripe(m,s,-8.87,8.87,1.39,1.56,YELLOW)
            for d in [-1,1]:
                for k in range(3):
                    u=d*(9.037+k*.255)
                    stripe(m,s,u-.084,u+.084,1.39,1.56,YELLOW)
            m.label(side(s,-4.86,1.184,1.58,.155),'YZ 25G  345218','ece3c7',GREEN,font='din')
            m.label(side(s,5.768,1.19,1.23,.152),'定员 118 人','ece3c7',GREEN)
            stripe(m,s,-1.021,1.021,1.067,1.358,'dfdfcd')
            m.label(side(s,0,1.214,1.914,.242,W+.011),'中国铁路  ·  硬座车','eef4e1','284e73')
    cabin(m,a,b,cr,diner)
    seats(m,doors[0]+.963,b-.46 if cab else doors[1]-.963,cr,first,diner)
    floor(m,-.369,a-.375,.369,b-.15 if cab else b+.375,'aisle')
    for j,z in enumerate(doors): floor(m,-1.06,z-.74,1.06,z+.74,str(j))
    end_wall(m,a,-1,cr,kind!='yz25g_tail')
    coupler(m,length,-1)
    roof(m,a,b,cr)
    underframe(m,a,b,cr,cab)
    if cab:
        from nose import front
        front(m,b,length/2)
    else:
        end_wall(m,b,1,cr,kind!='yz25g_front')
        coupler(m,length,1)
        if kind in ('cr400af_panto','cr400af_fold'):
            d=1 if kind=='cr400af_panto' else -1
            panto(m,5.33*d,3.618,d,d==1)
            for x in (-.48,.48):
                for z in (3.04,3.64):
                    m.rod((x,3.606,z*d),(x,3.824,z*d),.067,'914637')
                m.rod((x,3.84,3.04*d),(x,3.84,4.63*d),.027,'574a40')
    return m,length
