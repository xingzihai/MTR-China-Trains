"""Common passenger-car construction. All dimensions in Minecraft blocks."""
from running import DARK,STEEL,BLACK,EDGE

W=1.42
SIL='e0e5e7'
GREEN='204c39'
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
    import math
    r=min(w*.45,h*.45,r)
    pts=[]
    for sx,sy,angle in [(-1,1,180),(1,1,90),(1,-1,0),(-1,-1,-90)]:
        for t in range(5):
            a=math.radians(angle-t*22.5)
            pts.append((z+sx*(w/2-r)+r*math.cos(a),y+sy*(h/2-r)+r*math.sin(a)))
    return pts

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
    m.face(inner,'95b5be21','glass',(-s,0,0))
    # Laminated edge and a thin ceramic screen-print border.
    stripe(m,s,z-w/2+.151,z+w/2-.151,y+h/2-.076,y+h/2-.057,'52677755',W-.013,'glass')
    if not cr:
        m.box(s*(W-.085),y+.144,z-w/2,s*(W+.006),y+.186,z+w/2,'727e80')
        m.box(s*(W-.08),y-h/2-.018,z-w/2,s*(W+.024),y-h/2+.025,z+w/2,'9ca5a0')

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
