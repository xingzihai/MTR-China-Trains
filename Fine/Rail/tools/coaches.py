"""Common passenger-car construction. All dimensions in Minecraft blocks."""
import math
from mesh import Mesh
import amenities
from detail import upholstery, cabin as fixtures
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

from detail import service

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
    from detail import glazing
    glazing.window(m,s,z,y,w,h,cr,frame or (BAND if cr else GREEN),
                   tint or ('193848b8' if cr else '42717b87'),rail=True)
    if cr:
        # Extruded guide track, rolled blind with centre pull and a wood-tone reveal.
        m.box(s*1.292,y+h*.5-.02,z-w/2,s*1.325,y+h*.5+.027,z+w/2,'beb7aa',I)
        fixtures.blind(m,s,z,y,w,h)
        m.box(s*1.297,y-h*.5-.015,z-w/2,s*1.327,y-h*.5+.02,z+w/2,INOX,I)
    else:
        m.box(s*(W-.085),y+.144,z-w/2,s*(W+.006),y+.186,z+w/2,'727e80')
        m.box(s*(W-.08),y-h/2-.018,z-w/2,s*(W+.024),y-h/2+.025,z+w/2,'9ca5a0')

def passenger_door(m,s,z,cr,index,direction,bands=None,clear=0):
    col=bands[0][1] if bands else (SIL if cr else GREEN)
    # Preserve the underlying coach variant without obscuring the glazing.
    if bands and not cr:col=next((c for hi,c in bands if hi>=2.36),col)
    g='door_'+index
    from detail import information
    information.door_frame(m,s,z,1.,rail=True)
    if cr and clear:
        from landing import fit
        fit(m,s,z,direction,clear)
    if s==1 and cr and m.profile.get('series')=='express':
        fixtures.vestibule(m,z,direction)
    information.leaf(m,g,s,z,.5,direction,rail=True)
    m.doors[g]=(s*1.68,-direction*16.5)
    x=W+.006
    # The moving leaf fills a real opening in the body. Its insertion and
    # translation are both supplied by MTR's plug-door animation.
    h,w=(.836,.526) if cr else (.756,.569)
    cy=2.335
    low,high=cy-h*.5,cy+h*.5
    l,r=z-w*.5,z+w*.5
    back=W-.053
    # Four strips and cut corners, not a painted square on a solid leaf.
    for L,R,a,b in [(z-.487,z+.487,1.005,low),(z-.487,z+.487,high,3.075),
                    (z-.487,l,low,high),(r,z+.487,low,high)]:
        m.box(s*back,a,L,s*x,b,R,col,g)
    from detail import glazing
    def edge(y):
        if bands:return next((c for Y,c in bands if Y>=y),col)
        return BAND if cr else col
    glazing.door(m,s,z,cy,w,h,g,'pane_'+index,True,cr,(edge(low+.03),edge(high-.03)),col)
    # Inner safety plate and polished tread move with the leaf.
    local=m.profile.get('key') in ('tw700t','emu3000','temu1000','temu2000')
    m.label(side(-s,z,low-.077,.46,.079,-back+.004),
            '請勿倚靠車門' if local else '请勿倚靠车门','1f2934','f9c84d',g)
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
    fixtures.rail(m,a,b,cr,racks)
    for s in [-1,1]:
        m.box(s*.63,3.098,a,s*.785,3.135,b,'fff7dd','light')
        if not racks: continue
        if cr:
            from landing import pelmet
            pelmet(m,s,a,b)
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
        from detail import galley
        galley.cafe(m)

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
    lo=amenities.equip(m,lo)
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
            import seatbase
            if cr:
                seatbase.install(m,s,z,d,x0,x1,row,first)
                _places(m,s,z,i+1,'DF' if s<0 else 'AC' if first else 'ABC')
                for j in range(row):
                    l=x0+(x1-x0)*j/row
                    r=l+(x1-x0)/row
                    center=(l+r)*.5
                    upholstery.cushion(m,s*center,z,d,r-l-.011,color,first)
                    upholstery.backrest(m,s*center,z,d,r-l-.013,color,first,aisle=j==0)
                    upholstery.armrest(m,s*(l+.018),z,d,'565860' if first else '59636e',first)
                    seatbase.hinge(m,s,z,d,l,r-l,first)
                    if first:
                        box(l+.049,1.151,.337,r-.049,1.182,.399,'555862')
                        box(l+.06,1.182,.339,r-.06,1.189,.394,'262d31')
                        for pos in (l+.055,r-.055):
                            box(pos-.011,1.145,.287,pos+.011,1.389,.335,CHROME)
            else:
                seatbase.fixed(m,s,z,x0,1.362)
                _section(m,s,z,d,x0,x1,[(1.36,-.241),(1.392,-.28),(1.464,-.285),(1.497,-.246),
                                         (1.483,.217),(1.36,.242)],color,{0:'414b55',1:'535e69'})
                _section(m,s,z,d,x0,x1,
                         [(1.39,.14),(1.893,.175),(1.951,.196),(1.977,.226),
                          (1.967,.312),(1.93,.342),(1.399,.29)],color,{2:CLOTH,3:CLOTH,4:CLOTH,5:CLOTH})
                box(x0,1.674,.18,x0+.032,1.702,.301,CHROME)
                if i%2==0 and i<count-1:
                    seatbase.brace(m,s,z+.775,.68,1.722,1.214)
                    m.box(s*.68,1.722,z+.486,s*1.31,1.782,z+1.065,WOOD,I)
                    m.box(s*.697,1.782,z+.51,s*1.31,1.789,z+1.041,'e3d2b5',I)
                    m.box(s*1.214,1.13,z+.745,s*1.31,1.726,z+.82,CHROME,I)
                    m.box(s*1.174,1.787,z+.571,s*1.275,1.861,z+.941,'777c6e',I)
                    from detail.galley import tea_set
                    if i%4==0:tea_set(m,s,z+.72,.945,1.79,i%8==0)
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
    from detail import roof as crown
    for s in [-1,1]:
        crown.skin(m,s,a,b,points,shades)
    if cr:
        for s in [-1,1]:
            crown.rail_cover(m,s,a,b)
            m.box(.896*s,3.53,a,.939*s,3.604,b,'abb5bc')
        for z in [a+3.28,b-2.55]:
            m.box(-.73,3.59,z-1.5,.73,3.67,z+1.5,'9eabb6')
            if m.profile.get('key') not in ('crh1a','crh5a','cr200j'):
                service.cover(m,z,3.67,1.46,3.)
                for s in [-1,1]:
                    service.grille(m,.326*s,3.672,z,.531,1.426,18)
                    m.box(-.569,3.67,z+s*.987,.569,3.676,z+s*1.013,'88989e')
    else:
        for s in [-1,1]:
            m.box(s*1.411,3.197,a,s*1.474,3.247,b,'556662')
            for x,y in [(.49,3.75),(.885,3.656)]:
                m.box(s*x,y-.02,a,s*(x+.042),y+.032,b,'7b8581')
            z=s*8.47
            m.box(-.931,3.635,z-1.70,.931,3.958,z+1.70,'7b8381')
            m.box(-.911,3.958,z-1.691,.911,4.013,z+1.691,'9ba5a2')
            service.cover(m,z,4.013,1.822,3.382)
            for d in [-1,1]:
                service.fan(m,z+d*.785,4.013,.56)
                service.louvre(m,d,.932,z,3.824,2.935,.182,5)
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
                if m.profile.get('key')!='25t':
                    service.bay(m,s,1.385,(v+u)/2,.554,u-v,.329,j,j%3==1,True,j==2)
            for z,Z in [(a,a+1.61)]+([] if cab else [(b-1.61,b)]):
                m.box(s*1.03,.437,z,s*1.359,.773,Z,'85939e')
    else:
        m.box(-1.29,.752,a+.02,1.29,.887,b-.02,'343e42')
        for z,w in [(-5.95,1.73),(-3.83,2.0),(-1.93,1.31),(.04,2.23),(2.5,2.23),(5.38,2.85)]:
            m.box(-1.116,.359,z-w/2,1.116,.766,z+w/2,'424c4f')
            for s in [-1,1]:
                m.box(1.117*s,.398,z-w/2+.033,s*1.148,.725,z+w/2-.033,'566163')
                for j in [-1,1]: m.box(s*1.146,.35,z+j*w*.389,1.17*s,.754,z+j*w*.389+.054,'313b3e')
                service.bay(m,s,1.149,z+.023,.565,w*.699,.309,2,z in (-3.83,2.5),True,z==.04)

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
        glazed=amenities.side_lights(m,s,windows)
        fixtures.pillars(m,s,glazed)
        prev=a
        for j,z in enumerate(doors):
            panels(m,s,prev,z-.493,glazed,cr)
            passenger_door(m,s,z,cr,('left_' if s<0 else 'right_')+str(j),1 if j==0 else -1,clear=z-a if not j else b-z)
            prev=z+.493
        panels(m,s,prev,b,glazed,cr)
        for z in doors:
            d=1 if z<0 else -1
            m.disc((s*1.431,1.687,z+d*.613),(s,0,0),.049,'334049')
            m.disc((s*1.435,1.687,z+d*.613),(s,0,0),.03,'82e48d')
            if cr:
                m.label(side(s,z-d*.823,2.364,.329,.257),('01' if first else '08') if cab else 'CR','eee7cb',BAND,font='din')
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
            from emu import collector
            collector(m,'P' if kind=='cr400af_panto' else 'F','cr400af')
    return m,length
