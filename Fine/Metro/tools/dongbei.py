"""Two Liaoning metro cabs. All distances are in blocks from rail datum."""
from math import pi, sin, cos, sqrt
from coaches import side

STEEL='d1d5d6'
WHITE='ecf0ee'
RED='ca1a2a'
BLUE='105497'
TIRE='131c23'
RIM='626f79'
EDGE='a1b0b9'
PANE='213b4a'

MODELS={
    'sy1':dict(city='沈阳',line='1',model='SY1',train='B',doors=4,
        head=20.02,mid=19.52,nose=2.67,
        bands=[(1.033,'a6b2b8'),(1.382,STEEL),(1.424,'92172a'),
               (1.671,RED),(1.729,'eaedf0'),(1.778,RED),(3.09,STEEL)],
        door='bands',accent=RED,seat='c43835',number='0124',
        dest='双马',start='十三号街',via=['于洪广场','铁西广场','沈阳站','青年大街','中街','黎明广场'],
        consist='HPMMPT',sources=[
          'https://www.china-emu.cn/Trains/UrbanRails/Model/M-895-T.html',
          'https://www.china-emu.cn/UrbanRails/Line/210101/',
          'https://zh.wikipedia.org/wiki/沈阳地铁1号线'],
        note='大连制增购车，红色腰带与红白客室，三动三拖。'),
    'dl2':dict(city='大连',line='2',model='DLDT-1',train='B',doors=4,
        head=20.02,mid=19.52,nose=2.59,
        bands=[(1.026,'98a5aa'),(1.434,'c9cfd2'),(1.672,BLUE),
               (1.706,'2d78bc'),(3.09,'c9cfd2')],
        door='bands',accent=BLUE,seat='b5c2ca',number='0201',
        dest='海之韵',start='大连北站',via=['体育中心','机场','马栏广场','西安路','青泥洼桥','中山广场'],
        consist='HPMMPT',sources=[
          'https://www.crrcgc.cc/dl/2014-04/22/article_CDAB2F6DD5B74938AF3ADC4E3C001286.html',
          'https://www.china-emu.cn/UrbanRails/Line/210202/',
          'https://www.china-emu.cn/Trains/UrbanRails/Model/M-689-T.html',
          'https://www.hkcd.com.hk/content_p/2014-04/22/content_7682.html'],
        note='首列“时光海”，深海蓝腰带、不锈钢原色车身，四动两拖。')
}

# Matching arch at the joint with the saloon. At the front the lower skirt
# curves inwards and the upper shoulder rolls into the sides of the roof.
ARCH=[(3.09,1.42),(3.175,1.417),(3.322,1.38),(3.454,1.281),
      (3.54,1.116),(3.582,.87),(3.608,.51),(3.616,0)]
# Height, centre-line inset relative to coupling tip. SY1 has a broken slope
# at the bottom of the front windows, DLDT-1 a narrower radiused upper end.
PROFILES={
  'sy1':[(.681,.469),(.83,.379),(.93,.297),(1.24,.261),(1.68,.263),
         (1.823,.281),(2.83,.389),(3.114,.426),(3.322,.473),(3.454,.549),
         (3.54,.667),(3.582,.808),(3.608,.929),(3.616,1.084)],
  'dl2':[(.681,.481),(.799,.402),(.933,.359),(1.24,.302),(1.55,.267),
         (1.778,.301),(2.11,.365),(2.91,.486),(3.26,.508),(3.454,.543),
         (3.54,.583),(3.582,.684),(3.608,.826),(3.616,.997)]
}

# DK-series cabs have a door light and a forward quarterlight on each side.
# Keep aperture handling common across both Liaoning cars and the DKZ cars
# in ice.py so inner frames, outer seals and the panes are always registered.
from contextlib import contextmanager
from aperture import planes,split
from mesh import sub,cross,norm

def desk(key):
    # On SY1/DLDT the emergency ramp is to the left as seen from the cab.
    return (1.389,-.416) if key=='sy1' else (1.317,-.430)

def _pchip(table,y,k=1):
    """Interpolate nose stations without overshooting flat parts of the mask."""
    if y<=table[0][0]:return table[0][k]
    def slope(i):
        a,b=table[i:i+2]
        return (b[k]-a[k])/(b[0]-a[0])
    def derivative(i):
        if i==0:return slope(0)
        if i==len(table)-1:return slope(i-1)
        p,q=slope(i-1),slope(i)
        return 0 if p*q<=0 else 2*p*q/(p+q)
    for i,(a,b) in enumerate(zip(table,table[1:])):
        if y<=b[0]:
            h=b[0]-a[0]
            t=(y-a[0])/h
            return a[k]+(b[k]-a[k])*t*t*(3-2*t)+h*t*(1-t)*((1-t)*derivative(i)-t*derivative(i+1))
    return table[-1][k]

def _rows(left,right,lo,hi,radius,slope=0):
    # Circular fillet at each corner. Positive slope narrows the forward side.
    points=[]
    for y0,sign in ((lo+radius,-1),(hi-radius,1)):
        for i in range(5):
            a=pi/8*(4-i if sign<0 else i)
            y=y0+sign*radius*sin(a)
            dx=radius*(1-cos(a))
            points.append((y,left+dx,right-dx-slope*(y-lo)/(hi-lo)))
    return points

def _path(rows):
    return [(r,y) for y,l,r in rows]+[(l,y) for y,l,r in reversed(rows)]

def _stencil(rows):
    points=_path(rows)
    return (min(x for x,_ in points),max(x for x,_ in points),rows[0][0],rows[-1][0],planes(points))

@contextmanager
def _openings(m,root,front,side):
    """Subtract the same window profiles from every layer including the liners."""
    original=m.face
    front=[_stencil(i) for i in front]
    side=[_stencil(i) for i in side]
    def emit(points,c,g='body',normal=None,uv=None):
        pts=list(points)
        if g not in ('body','interior') or min(y for _,y,_ in pts)>=3 or max(y for _,y,_ in pts)<=1.8:
            return original(pts,c,g,normal,uv)
        lateral=min(abs(x) for x,y,z in pts)>1.29 and all(x*pts[0][0]>0 for x,y,z in pts)
        def xyz(p):
            a,b,d=p[:3]
            return (d,b,a+root) if lateral else (a,b,d)
        verts=[((z-root,y,x) if lateral else (x,y,z))+(tuple(uv[i]) if uv is not None else ()) for i,(x,y,z) in enumerate(pts)]
        x0=min(p[0] for p in verts);x1=max(p[0] for p in verts)
        y0=min(p[1] for p in verts);y1=max(p[1] for p in verts)
        cutters=[clip for l,r,b,t,clip in (side if lateral else front) if x0<r and x1>l and y0<t and y1>b]
        if not cutters:return original(pts,c,g,normal,uv)
        for i in range(2,len(verts)):
            pieces=[[verts[0],verts[i-1],verts[i]]]
            for clip in cutters:
                pieces=[fragment for poly in pieces for fragment in split(poly,clip)[0] if len(fragment)>2]
            for poly in pieces:
                v=[tuple(round(a,7) for a in xyz(p)) for p in poly]
                for j in range(2,len(v)):
                    if norm(cross(sub(v[j-1],v[0]),sub(v[j],v[0])))<1e-8: continue
                    indices=(0,j-1,j)
                    original([v[k] for k in indices],c,g,normal,[poly[k][3:] for k in indices] if uv is not None else None)
    m.face=emit
    try:yield
    finally:m.face=original

def _glass(m,rows,P,axis,side=False,planar=False):
    """Bonded glass with a rounded weatherstrip and deep inner reveal."""
    poly=_path(rows)
    reverse=tuple(-x for x in axis)
    center=(sum(x for x,y in poly)/len(poly),(rows[0][0]+rows[-1][0])/2)
    w=max(x for x,y in poly)-min(x for x,y in poly)
    h=rows[-1][0]-rows[0][0]
    def ring(g,d):
        return [P(x+(x-center[0])*g*2/w,y+(y-center[1])*g*2/h,d) for x,y in poly]
    # Hollow section from the outer flange to the painted interior surround.
    specs=[(.042,.007),(.023,.016),(.006,.017),(-.003,.010),(-.003,-.073),(.005,-.089),(.057,-.090)]
    shades=['212f38','41515b','14212a','303b44','475766','394955']
    first=ring(*specs[0])
    for i,spec in enumerate(specs[1:]):
        second=ring(*spec)
        for j in range(len(first)):
            if i==3:
                p,q=poly[j-1],poly[j]
                v=(p[1]-q[1],q[0]-p[0])
                direction=(0,v[1],v[0]) if side else (v[0],v[1],0)
            else:direction=axis if i<3 else reverse
            m.face([first[j-1],first[j],second[j],second[j-1]],shades[i],'body' if i<3 else 'interior',direction)
        first=second
    # The glass is tessellated across curved windscreens only.
    n=1 if side or planar else 4
    prev=None
    for y,left,right in rows:
        now=[(left+(right-left)*j/n,y) for j in range(n+1)]
        if prev:
            frit=y>rows[-1][0]-.115
            for j in range(n):
                quad=[prev[j],prev[j+1],now[j+1],now[j]]
                m.face([P(x,v,.004) for x,v in quad],'2037468c' if frit else '22405264','glass',axis)
                m.face([P(x,v,-.002) for x,v in quad],'6495a734' if frit else '8cb1c529','glass',reverse)
        prev=now

def _lining(m,P,root,zend,door,driver):
    """Interior A-pillars, header roll, escape hatch and recesses."""
    for lo,hi,col in [(1,1.789,'758390'),(1.789,2.956,'354450'),(2.956,3.14,'465461')]:
        for s in (-1,1):
            a=lambda y:P(s*1.20,y,-.085)
            b=lambda y:(s*1.339,y,root+zend)
            m.face([a(lo),a(hi),b(hi),b(lo)],col,'interior',(-s,0,-1))
            m.face([b(lo),b(hi),(s*1.339,hi,root),(s*1.339,lo,root)],'9dabb4' if lo<1.5 else col,'interior',(-s,0,0))
        for j in range(8):
            x=-1.2+.3*j
            m.face([P(u,v,-.085) for u,v in [(x,lo),(x+.3,lo),(x+.3,hi),(x,hi)]],col,'interior',(0,0,-1))
    z=P(0,3.09,-.126)[2]
    # Contoured floor and roof, closing all four corners without protruding.
    for y,s,c in [(1,1,'454e58'),(3.14,-1,'c1c8cb')]:
        pts=[(x*1.336,y,root) for x in (-1,1)]+[(1.339,y,root+zend)]
        pts+=[P(1.20-.3*j,y,-.077) for j in range(9)]+[(-1.339,y,root+zend)]
        m.face(pts,c,'interior',(0,s,0))
    for s in (-1,1):
        m.box(1.304*s,1.795,root,1.334*s,1.835,root+zend,'424c58','interior')
        m.box(.923*s,3.092,root,.986*s,3.15,root+zend-.089,'89929c','interior')
        m.box(.69*s,3.123,root+.36,.795*s,3.144,root+.871,'eff8fa','light')
        for j in range(5):
            m.box(s*.404,3.133,root+.164+.049*j,s*.607,3.141,root+.181+.049*j,'6f7c85','interior')
    width=.42 if door else .347
    for s in (-1,1):
        x=door+s*width*.94
        m.rod(P(x,1.083,-.106),P(x,1.831,-.105),.009,'293644','interior',6)
    x=door+.172
    m.rod(P(x,1.609,-.161),P(x,1.755,-.16),.016,'c8cdd2','interior',8)
    for y in (1.609,1.755):m.rod(P(x,y,-.163),P(x,y,-.079),.019,'a1acb4','interior')
    m.label([P(door+u,1.68+v,-.117) for u,v in [( .098,.049),(.098,-.049),(-.098,-.049),(-.098,.049)]],
            '应急门','ebf6f6','237761','interior')
    m.rod((driver-.425,3.062,z-.075),(driver+.425,3.062,z-.075),.036,'242d37','interior',10)
    for x in (driver-.412,driver+.412):
        m.box(x-.026,3.018,z-.103,x+.026,3.141,z-.029,'4c5a68','interior')


class Cab:
    def __init__(self,m,key,root,end):
        self.m=m
        self.data=MODELS[key]
        self.sy=key=='sy1'
        self.profile=PROFILES[key]
        self.end=end
        self.root=root
        self.paint=self.data['accent']
        self.skin=WHITE if self.sy else 'd9dfe0'
        self.depth=.326 if self.sy else .255
        self.curve=.048 if self.sy else .026

    def shape(self,y):
        w=_pchip(ARCH,y)
        if y<.933: w-= (.933-y)*(.405 if self.sy else .259)
        a=w*(.773 if self.sy else .827)
        d=self.depth*min(1,w/.98)
        return w,a,d

    def pos(self,x,y,lift=0):
        w,a,d=self.shape(y)
        t=min(1,max(0,(abs(x)-a)/(w-a))) if w>a else 0
        bow=self.curve*x*x+d*(1-sqrt(max(0,1-t*t)))
        return x,y,self.end-_pchip(self.profile,y)-bow+lift

    def shell(self):
        bands=self.data['bands']
        levels=sorted({y for y,_ in self.profile+bands+ARCH}|{.91,1.755,1.886,2.94})
        levels=sorted(set(levels)|{(a+b)/2 for a,b in zip(levels,levels[1:]) if b-a>.105 or a>=3.454})
        def contour(y,s):
            w,a,d=self.shape(y)
            r=[self.pos(x*s,y) for x in [0,a*.198,a*.389,a*.562,a*.719,a*.88,a]]
            r.extend(self.pos((a+(w-a)*sin(j*pi/18))*s,y) for j in range(1,10))
            r.append((1.42*s if y<=3.09 else w*s,y,self.root+.138))
            r.append((1.42*s if y<=3.09 else w*s,y,self.root))
            return r
        for s in (-1,1):
            prev=contour(levels[0],s)
            for y in levels[1:]:
                row=contour(y,s)
                base=next((c for u,c in bands if y<=u),STEEL)
                col=base if y<=1.778 else self.skin
                if y<=.91: col='424e59' if y<=.83 else '7c8a95'
                elif y<=1.382 or (not self.sy and y<=1.434):
                    col=self.skin if y>1.04 else 'a6b1b8'
                elif y>3.454: col='bac4cc'
                for j in range(1,len(row)):
                    c=base if j==len(row)-1 and y>.91 else col
                    self.m.face([prev[j-1],prev[j],row[j],row[j-1]],c,normal=(s,.8 if y>3.09 else 0,1))
                prev=row

    def patch(self,rows,color,lift,n=5,group='body'):
        """Fit a succession of horizontal strips over the actual cab curvature."""
        last=None
        for y,left,right in rows:
            ring=[self.pos(left+(right-left)*i/n,y,lift) for i in range(n+1)]
            if last:
                for j in range(n):
                    self.m.face([last[j],last[j+1],ring[j+1],ring[j]],color,group,(0,0,1))
            last=ring

    def rect(self,x,y,w,h,r,c,lift,n=4,group='body',shear=0):
        l,u=x-w/2,x+w/2
        b,t=y-h/2,y+h/2
        points=[(b,r),(b+.28*r,.3*r),(b+r,0),(t-r,0),(t-.28*r,.3*r),(t,r)]
        self.patch([(h,l+q+(h-y)*shear,u-q+(h-y)*shear) for h,q in points],c,lift,n,group)

    def label(self,x,y,w,h,text,fg,bg,lift,font='bold',group='body'):
        points=[self.pos(x+w*u/2,y+h*v/2,lift) for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]]
        self.m.label(points,text,fg,bg,group,font)

    def bar(self,x,y,X,Y,lift,r,c,n=5):
        self.m.rod(self.pos(x,y,lift),self.pos(X,Y,lift),r,c,n=n)

    def apertures(self):
        if self.sy:
            face=[_rows(-1.111,.287,1.931,2.919,.103),_rows(.402,1.085,1.945,2.907,.086)]
        else:
            large=_rows(-1.147,.245,1.895,2.897,.083)
            face=[[(y,l+.09*(y-1.895),r) for y,l,r in large],_rows(.402,1.136,1.894,2.897,.081,.081)]
        a=.249 if self.sy else .185
        b=a+.737
        lateral=[_rows(a+.119,b-.117,1.894,2.781,.06),
                 _rows(b+.143,1.917 if self.sy else 1.841,1.912,2.813,.073,.189 if self.sy else .149)]
        return face,lateral

    def visor(self):
        # Glazing split at the offset emergency door. The large pane carries
        # the wiping mechanism, the short pane and its surround hinge out.
        if self.sy:
            widths=[(1.774,.982),(1.818,1.146),(1.91,1.249),(2.89,1.238),
                    (3.143,1.201),(3.244,1.121),(3.29,1.016)]
            self.patch([(h,-w-.022,w+.022) for h,w in widths],'aeb6b8',.013,12)
            self.patch([(h,-w,w) for h,w in widths],TIRE,.021,12)
        else:
            widths=[(1.752,1.026),(1.802,1.184),(1.905,1.26),(2.34,1.248),
                    (3.034,1.17),(3.225,1.087),(3.26,1.024)]
            self.patch([(h,-w-.019,w+.019) for h,w in widths],'65737f',.012,12)
            self.patch([(h,-w,w) for h,w in widths],'17222a',.022,12)

    def front_glass(self):
        sign_x=-.117 if self.sy else 0
        # Separate window wiper arm and rubber blade with pivot and drive link.
        self.bar(-.815,1.896,-.028,2.236,.078,.022,TIRE)
        self.bar(-.739,1.891,-.006,2.214,.077,.011,RIM)
        self.bar(-.138,1.94,.146,2.711,.096,.021,'10191c')
        self.bar(-.121,1.965,.148,2.709,.114,.007,RIM)
        self.m.disc(self.pos(-.817,1.901,.104),(0,.08,1),.048,RIM,n=10)
        # Concentric seals at the shaft, flexible drive bearing and spray nozzle.
        self.m.disc(self.pos(-.817,1.901,.110),(0,.08,1),.034,TIRE,n=12)
        self.m.disc(self.pos(-.817,1.901,.114),(0,.08,1),.021,EDGE,n=6)
        self.m.rod(self.pos(-.055,2.222,.079),self.pos(-.021,2.242,.118),.019,RIM,n=7)
        for x in (-.64,.773):
            self.m.disc(self.pos(x,1.847,.034),(0,.201,1),.026,'45535c',n=8)
            self.m.disc(self.pos(x,1.847,.04),(0,.201,1),.012,'12232a',n=8)
        if not self.sy:
            self.bar(.488,1.868,.87,2.146,.081,.016,TIRE)
            self.bar(.771,1.923,1.036,2.608,.094,.016,'0d1822')
            self.bar(.786,1.964,1.026,2.577,.11,.006,RIM)
            self.m.disc(self.pos(.488,1.868,.104),(0,.08,1),.034,RIM,n=9)
        for x in (.334,1.173):
            c='192229'
            for lo,hi in [(1.018,1.375),(1.712,2.929)] if x>1 else [(1.018,2.929)]:
                heights=[lo]+[y for y in (1.24,1.55,1.778,2.11,2.54,2.91) if lo<y<hi]+[hi]
                self.patch([(y,x-.009,x+.009) for y in heights],c,.017,1)
        self.patch([(1.014,.348,1.158),(1.035,.34,1.166)],'49555c',.015)
        self.patch([(2.925,.338,1.171),(2.947,.342,1.169)],'0d1419',.047)
        for x in (.459,1.046):
            self.rect(x,1.047,.118,.042,.012,'697883',.039,1)
        self.rect(.431,1.29,.091,.124,.012,'8e9ca4',.023,2)
        self.rect(.431,1.29,.073,.083,.01,'d6dee1',.033,2)
        self.rect(.431,1.303,.037,.016,.004,'46535d',.039,1)
        # Pixel destination display. Separate surround prevents lamp glow on trim.
        x=sign_x
        self.rect(x,3.095,1.51,.261,.032,'080f15',.04,6)
        self.rect(x-.544,3.092,.24,.213,.021,self.paint,.048,2)
        self.label(x-.544,3.093,.112,.153,self.data['line'],'fff1c7',self.paint,.06,'din','light')
        self.label(x+.082,3.092,.482 if self.sy else .639,.166,self.data['dest'],
                   'ffb23d' if self.sy else 'f6ba50','080f15',.058,group='light')
        for s in (-1,1):
            if self.sy:
                self.rect(s*1.003,3.103,.142,.076,.018,'738290',.053,2)
                self.rect(s*1.003,3.103,.12,.055,.014,'dfe8ec',.056,2,'headlight')
            else:
                for y in [3.038,3.082,3.126]:
                    self.rect(s*.976,y,.174,.021,.006,'4c5e67',.038,2)
        self.label(-.723,1.194,.424,.156,self.data['number'],TIRE,self.skin,.011,'din')

    def beacons(self):
        # The marker, auxiliary light and the larger main reflector each have
        # an unlit seat and their own lens. Only the lens changes with direction.
        for s in (-1,1):
            if self.sy:
                for inset,fill,z in ((0,'7c1822',.029),(.025,'242a2e',.041)):
                    self.rect(s*.937,1.542,.667-inset,.294-inset,.105,fill,z,7,shear=s*.26)
                lamps=[(.769,1.521,.08,False),(.968,1.54,.103,False),(1.148,1.559,.056,True)]
            else:
                # Folded stainless trim curves up at the outside of the lamp.
                for inset,fill,z in ((0,'78888f',.022),(.025,'182833',.035)):
                    row=[(1.351+inset,.806,1.142),(1.398+inset,.731+inset,1.209-inset),
                         (1.599,.645+inset,1.249-inset),(1.652,.699+inset,1.236-inset),
                         (1.715-inset,1.108,1.171)]
                    self.patch([(y,x*s,X*s) for y,x,X in row],fill,z,7)
                lamps=[(.787,1.548,.062,True),(.984,1.548,.102,False),(1.151,1.556,.053,False)]
            for x,y,r,rear in lamps:
                axis=(s*(.086 if self.sy else .045),0,1)
                self.m.rod(self.pos(s*x,y,.041),self.pos(s*x,y,.058),r*1.046,'525b66',n=13)
                for size,lift,c in [(1.04,.06,'b3bdc4'),(.943,.062,'717e89'),(.864,.064,'111a23'),(.767,.068,'831929' if rear else 'ccd6d3')]:
                    self.m.disc(self.pos(s*x,y,lift),axis,r*size,c,n=14)
                self.m.disc(self.pos(s*x,y,.074),axis,r*.67,'fa2c3d' if rear else 'fff7d7',
                            'taillight' if rear else 'headlight',n=14)
                # Offset clear lens, with a small specular crescent at 11 o'clock.
                self.m.disc(self.pos(s*x,y,.081),axis,r*.749,'8ca8c02a','glass',n=15)
                arc=[self.pos(s*x-r*.575*cos(i*pi/10),y+r*.575*sin(i*pi/10),.084) for i in range(1,6)]
                self.m.face(arc,'e4f9ff6a','glass',axis)
            if not self.sy:
                self.rect(.97*s,1.426,.341,.021,.007,'c9e4f8',.051,3)
                # A pronounced chine over the lower front fairing.
                self.patch([(1.013,.396*s,1.273*s),(1.044,.396*s,1.29*s)],'8b9ca7',.018,7)
                self.patch([(1.046,.4*s,1.29*s),(1.053,.4*s,1.289*s)],'f2f5f7',.02,7)
        if self.sy:
            # Stylised red arc and parallel tracks on the lower front panel.
            for t in [-1,1]:
                for i in range(8):
                    a,b=i*pi/16,(i+1)*pi/16
                    self.m.face([self.pos(t*r*sin(ang),1.149+r*cos(ang),.012)
                                 for r,ang in [(.19,a),(.19,b),(.128,b),(.128,a)]],RED,normal=(0,0,1))
                self.m.disc(self.pos(.116*t,1.092,.014),(0,0,1),.046,RED,n=10)
            self.rect(0,1.125,.221,.039,.008,RED,.016,2)
        else:
            # Circular stylisation of the Dalian D / rail icon.
            self.m.disc(self.pos(0,1.553,.018),(0,0,1),.139,'f4f9fb',n=24)
            self.m.disc(self.pos(0,1.553,.024),(0,0,1),.119,'155492',n=24)
            self.m.disc(self.pos(-.024,1.53,.029),(0,0,1),.065,WHITE,n=16)
            self.m.disc(self.pos(-.024,1.53,.034),(0,0,1),.035,'155492',n=16)
            self.patch([(1.506,.039,.068),(1.634,.039,.068)],WHITE,.038,1)
            self.patch([(1.603,.032,.071),(1.637,.053,.098)],WHITE,.039,1)

    def sidewalls(self):
        m=self.m
        for s in (-1,1):
            def slab(x,a,b,l,h,c):
                m.face(side(s,self.root+(a+b)/2,(l+h)/2,b-a,h-l,x),c)
            a=.249 if self.sy else .185
            b=a+.737
            for z in (a,b):
                slab(1.424,z-.012,z+.012,1.012,2.961,'45535c')
            for y in (1.019,2.95):
                slab(1.424,a,b,y-.013,y+.012,'4c5965')
            for y in (1.269,2.765):
                m.box(1.424*s,y-.059,self.root+b-.011,1.455*s,y+.059,self.root+b+.014,RIM)
                slab(1.456,b-.011,b+.014,y-.018,y+.017,EDGE)
            slab(1.43,a+.044,a+.159,1.199,1.334,'45535c')
            slab(1.432,a+.061,a+.141,1.217,1.313,EDGE)
            m.box(1.434*s,1.271,self.root+a+.083,1.475*s,1.297,self.root+a+.233,RIM)
            slab(1.428,a-.042,b+.033,.981,1.009,'6e777d')
            slab(1.428,a-.042,b+.033,.965,.981,'e7c661')
            # Roofline gutter, mirror/camera, and lamps over each cab door.
            m.box(s*1.415,2.995,self.root+a-.039,s*1.458,3.032,self.root+b+.035,RIM)
            slab(1.46,a,b,3.017,3.031,EDGE)
            x=self.root+1.554
            m.box(s*1.42,2.922,x,s*1.478,3.008,x+.129,TIRE)
            m.disc((s*1.478,2.957,x+.096),(s,0,0),.021,EDGE,n=8)
            slab(1.431,.071,.149,2.67,2.918,'4a565b')
            for j,c in enumerate(['f9bc58','e4edf2','b42a2d']):
                slab(1.433,.082,.139,2.691+j*.074,2.747+j*.074,c)
            # Cast hand rail and inset treads along the cab doorstep.
            z=self.root+b+.08
            for y in (1.079,1.669):
                m.rod((1.423*s,y,z),(1.481*s,y,z),.017,RIM,n=6)
            m.rod((1.481*s,1.079,z),(1.481*s,1.669,z),.017,EDGE,n=6)
            for z in (self.root+a+.069,self.root+b-.069):
                m.box(1.323*s,.434,z-.023,1.369*s,.9,z+.023,'36414a')
            for j in (0,1):
                y=.466+j*.231
                m.box(s*1.28,y-.039,self.root+a+.042,s*1.453,y,self.root+b-.043,'61717e')
                m.box(s*1.455,y-.014,self.root+a+.048,s*1.458,y,self.root+b-.054,EDGE)
            # Inner release bar and driver side door reveal.
            m.box(s*1.336,1.654,self.root+a+.127,s*1.302,1.729,self.root+a+.346,'34414a','interior')
            m.rod((s*1.299,1.692,self.root+a+.139),(s*1.299,1.692,self.root+a+.328),.017,EDGE,'interior',8)
            for p in (a,b):
                m.box(1.319*s,1.011,self.root+p-.013,s*1.343,3.08,self.root+p+.013,'495964','interior')
            z=self.root+1.405
            if self.sy:
                m.label(side(s,z,1.235,.629,.124,1.431),'沈阳地铁','424c50',self.skin)
            else:
                m.label(side(s,z,1.233,.684,.116,1.431),'大连地铁','165394',self.skin)

    def pilot(self):
        m=self.m
        end=self.end
        # Two lateral skirt sections flanking a recessed automatic coupler.
        for s in [-1,1]:
            def panel(x,y,z): return (x*s,y,end-z)
            def part(y,z,w):
                return [panel(x,y,z+d) for x,d in
                        [(.38,0),(.77,.022),(1.12,.068),(w,.213),(w,.865)]]
            skirt=[(.335,.62,1.213),(.419,.545,1.301),(.664,.429,1.354),(.86,.4,1.373)]
            for (y,z,w),(Y,Z,W),color in zip(skirt,skirt[1:],['323d46','586674','38454f']):
                strip=part(y,z,w)
                nxt=part(Y,Z,W)
                for j in range(4):
                    m.face([strip[j],strip[j+1],nxt[j+1],nxt[j]],color,normal=(s,0,1))
                m.face([strip[0],nxt[0],panel(.38,Y,1.22),panel(.38,y,1.22)],'313f4b',normal=(-s,0,0))
            for j in range(3):
                y=.475+j*.055
                z=end-.515+j*.026
                m.face([(.535*s,y,z),(.948*s,y,z-.04),(.948*s,y+.024,z-.029),(.535*s,y+.024,z+.011)],
                       '1d272d',normal=(0,0,1))
            # Ribbed anti-climber casting on the end sill.
            cx=.927 if self.sy else .8
            w=.19 if self.sy else .307
            m.box((cx-w)*s,.778,end-.536,(cx+w)*s,.938,end-.328,'36414b')
            for k in range(3):
                y=.789+k*.054
                m.box((cx-w-.009)*s,y,end-.375,(cx+w+.009)*s,y+.019,end-.295,'596770')
            for dx in (-.141,.141):
                m.disc(((cx+dx)*s,.874,end-.326),(0,0,1),.016,'272e32',n=8)
            # Lateral hose with a lock valve under the buffer.
            m.rod((s*.38,.718,end-.552),(s*.238,.397,end-.364),.024,'15222c',n=6)
            m.rod((s*.238,.397,end-.364),(s*.152,.386,end-.244),.026,TIRE,n=6)
            m.rod((s*.152,.386,end-.244),(s*.142,.412,end-.212),.033,'bc4926',n=6)
        m.box(-1.24,.606,end-1.734,1.24,.828,end-.8,'3b464e')
        m.box(-.42,.483,end-.867,.42,.88,end-.671,TIRE)
        m.rod((0,.684,end-.769),(0,.684,end-.126),.134,'57636b')
        m.box(-.233,.523,end-.299,.233,.835,end-.093,'313941')
        m.box(-.202,.545,end-.108,.202,.813,end-.055,'a7acb0@metal')
        m.box(-.194,.56,end-.062,.194,.802,end-.045,'333b40')
        m.disc((-.082,.688,end-.042),(0,0,1),.08,'121a1e',n=10)
        m.rod((.082,.687,end-.043),(.082,.687,end-.014),.063,'989e97',n=10)
        m.disc((.082,.687,end-.012),(0,0,1),.04,TIRE,n=10)
        m.box(-.173,.837,end-.262,.173,.916,end-.143,'56636d')
        for i in range(6):
            x=(i-2.5)*.051
            m.box(x-.014,.846,end-.144,x+.014,.892,end-.136,'1b252f')

def front(m,key,root,end):
    cab=Cab(m,key,root,end)
    windows,sidepanes=cab.apertures()
    with _openings(m,root,windows,sidepanes):
        cab.shell()
        cab.visor()
        _lining(m,cab.pos,root,1.926 if cab.sy else 1.866,.749,desk(key)[1])
    def clear(x,y,d):
        return cab.pos(x,y,d+(.028 if d>0 else 0))
    for window in windows:
        _glass(m,window,clear,(0,0,1))
    for s in (-1,1):
        def panel(z,y,d):return (s*(1.426+d),y,root+z)
        for window in sidepanes:
            _glass(m,window,panel,(s,0,0),side=True)
    cab.front_glass()
    cab.beacons()
    cab.sidewalls()
    cab.pilot()
