"""Original railway dioramas. Geometry in block units, front -Z. No texture atlas."""
from math import hypot, sin, cos, pi, sqrt, ceil
from random import Random

def build(g,k):
    b = g.box
    r = Random(k)
    steel, iron, rust = 0x566273,0x303948,0x9f4b31
    yellow, brass, glass, glow = 0xefaf3e,0xa36f36,0x324b60,0xffc371
    chalk, stone = 0xdcccb1,0x88857c
    def bar(x,y,z,X,Y,Z,d,c,lit=0):
        dx,dy,dz=X-x,Y-y,Z-z
        n=max(1,ceil(max(abs(dx),abs(dy),abs(dz))/max(d,0.14)))
        for i in range(n):
            t=(i+.5)/n
            b(x+dx*t-.5*(d+abs(dx/n)),y+dy*t-.5*(d+abs(dy/n)),z+dz*t-.5*(d+abs(dz/n)),d+abs(dx/n),d+abs(dy/n),d+abs(dz/n),c,lit)
    def tank(x,y,z,R,h,c,step=.25):
        n=ceil(R/step)
        for i in range(-n,n):
            dx=round(n*sqrt(1-((i+.5)/n)**2))*R/n
            b(x-dx,y,z+i*R/n,dx*2,h,R/n,c)
    def rails(x,y,z,w,h=.85,c=yellow):
        for f in (.47,1):
            b(x,y+h*f,z,w,.065,.065,c)
        for i in range(ceil(w)+1):
            b(x+(w-.075)*i/ceil(w),y,z,.075,h,.075,c)
    def frame(x,y,z,w,h,c=iron,t=.18):
        for dx in [0,w-t]: b(x+dx,y,z,t,h,t,c)
        b(x,y+h-t,z,w,t,t,c)
        for l,m in ((0,w),(w,0)):
            bar(x+l,y,z,x+m,y+h,z,t*.6,c)
    def lamp(x,y,z):
        b(x-.3,y,z-.1,.6,.15,.35,iron)
        b(x-.2,y-.18,z-.06,.4,.18,.27,glow,1.)
    def wire(x,y,z,X,Y,c,fall=.5):
        for i in range(24):
            t=i/24
            b(x+(X-x)*t,y+(Y-y)*t-4*t*(1-t)*fall,z,(X-x)/24+.025,.052,.052,c)
    def crate(x,y,z,w=1.5,h=1.3):
        b(x,y,z,w,h,w,r.choice([0xb58054,0xa96942,0xc99861]))
        for j in range(1,5): b(x,y+j*h/5,z-.01,w,.027,.03,brass)
        for v in [0,w-.14]: b(x+v,y,z-.075,.14,h,.1,0xdfb276)
        for v in [0,h-.12]: b(x,y+v,z-.095,w,.12,.16,0xc79561)
        for v in [w*.3,w*.7]:
            b(x+v,y,z-.11,.045,h,w+.12,iron)
    def pipe(x,y,z,w,d,c):
        b(x,y,z,w,d,d,c)
        for j in range(ceil(w/1.65)):
            b(x+j*1.65,y-d*.12,z-d*.12,d*.28,d*1.24,d*1.24,iron)
    def siding(x,y,z,w,h,c):
        b(x,y,z,w,h,.35,c)
        for i in range(int(w*3)):
            b(x+i/3,y,z-.085,.09,h,.13,c)
    def window(x,y,z,w,h,c=glass):
        b(x,y,z,w,h,.15,c,.08)
        for i in range(5): b(x+i*(w-.075)/4,y,z-.1,.075,h,.12,iron)
        for i in range(3): b(x,y+i*(h-.075)/2,z-.125,w,.075,.13,iron)
    def stack(x,z,y,h,R,c=rust):
        for j in range(7):
            tank(x,y+h*j/7,z,R*(1-j*.06),h/7,c if j%2==0 else chalk,.2)
        tank(x,y+h,z,R*.75,.2,steel)
        b(x-.08,y+h+.2,z-.08,.16,.2,.16,0xff4a22,1)
    if k=='c70':
        # Open pit. Exposed benches and a crawler bucket-wheel excavator.
        for j in range(12):
            for i in range(-8,55,2):
                h=j*.74+.25*int(3*sin(i/6))
                b(i,h,11+j+r.choice([0,.25]),2,.85,1.2,r.choice([0x8e5741,0x85503d,0xb47a56,0x946653]) if j%3 else 0x543f3d)
        for x in (-2,3.25):
            b(x,0,1,4.25,1.5,3,iron)
            for i in range(8):
                b(x+i*.53,.15,.9,.46,1.2,.17,steel)
                b(x+i*.53+.12,.43,.78,.24,.5,.13,iron)
        b(-2,1.55,.75,10,.35,4,steel)
        b(-2,1.90,1,8.5,2,3.5,0x584f48)
        for x in [-1.75,.6,3.1]: window(x,2.35,.86,2,1.1,0xf29845)
        b(-2,3.9,.22,10,.22,5,iron)
        rails(-2,4.12,.25,10)
        for z in [1.25,3.25]:
            frame(1,4,z,4,5,steel,.5)
            bar(1,8,z,3,14,z,.58,iron)
            bar(5,8,z,4,14,z,.58,iron)
            for i in range(6): frame(i*2.75-4,5.5,z,2.75,1.75,steel,.22)
            for x in [-5,11,14]: bar(3.5,13.7,z,x,7.25,z,.095,iron)
        b(2.5,13.4,1,2,.65,3,steel)
        b(-5,5.2,.68,19,.3,3.4,iron)
        rails(-4,5.5,.7,18)
        b(.5,7.35,.75,5,.2,4,iron)
        rails(.5,7.55,.8,5)
        b(.6,7.55,1.35,3.3,1.9,2.3,0xad6327)
        window(.8,7.94,1.19,2.95,1.18)
        b(.4,9.4,.97,3.8,.25,2.9,steel)
        for j in range(16):
            a=j*pi/8
            x,y=8.2+2.1*cos(a),5.95+2.1*sin(a)
            if not j%2: bar(8.2,5.95,0,x,y,0,.24,brass)
            b(x-.42,y-.39,-.15,.84,.78,.94,0xc78025)
            b(x+.36*cos(a)-.25,y+.36*sin(a)-.25,-.28,.5,.5,1.25,iron)
        b(7.68,5.42,-.38,1.04,1.06,.63,steel)
        for x in (-1.25,4.8): lamp(x,3.94,.15)
    elif k=='hxd3':
        # Four tapered legs, both sets of lattice bracing and suspension strings.
        def tower(x,z,s):
            def beam(u,v,q,m,n,p,w=.105,c=iron):
                bar(x+u*s,v*s,z+q*s,x+m*s,n*s,z+p*s,w*s,c)
            levels=[(0,3.2),(3.5,2.25),(6.5,1.48),(9,1.05),(11,.78),(14,.58)]
            for (y,R),(Y,T) in zip(levels,levels[1:]):
                for a in [-1,1]:
                    for e in [-1,1]:
                        beam(a*R,y,e*R,a*T,Y,e*T,.21)
                        beam(a*R,y,e*R,-a*T,Y,e*T)
                        beam(a*R,y,e*R,a*T,Y,-e*T)
                    beam(-T,Y,a*T,T,Y,a*T,.14)
                    beam(a*T,Y,-T,a*T,Y,T,.14)
            for a in [-1,1]:
                b(x+(a*3.2-.45)*s,0,z-3.6*s,.9*s,.6*s,.9*s,stone)
                for j,(y,L) in enumerate([(8,5.8),(11,4.5),(13.6,3.6)]):
                    beam(0,y,-.8,L*a,y,-.8,.2)
                    beam(.68*a,y+1.35,-.8,L*a,y,-.8,.14)
                    for i in range(6):
                        b(x+(a*L-.17)*s,(y-.3-i*.18)*s,z-s,.34*s,.1*s,.34*s,0x4e817d)
                    wire(x+a*L*s,(y-1.36)*s,z-s,x+a*L*s+44,(y-2.55)*s,iron,2.25)
        for x,z,s in [(3.5,3.5,1),(13,9,.72),(22,12,.52),(31,14,.41)]: tower(x,z,s)
        for j in range(-2,9):
            x=6*j
            b(x,0,9,1.25,3,1.75,stone)
            b(x-.6,2.5,9,2.5,.65,1.75,stone)
            b(x,3.11,8.75,6,.53,2.5,chalk)
            rails(x,3.65,8.75,6,.43,steel)
        for i in range(520):
            h=r.uniform(.28,1.04)
            b(r.uniform(-4,14),0,r.uniform(-.8,2.5),.12,h,.17,r.choice([0xe2b959,0xb68436,0xf4da85,0xb19345]))
    elif k=='hxd3c':
        # Brick station, stepped brick arches and clock.
        def brick(x,y,z,w,h):
            b(x,y,z,w,h,2,0x8b4e3e)
            for j in range(int(h*4)):
                for i in range(int(w*1.5)):
                    b(x+i/1.5+(j%2)*.3,y+.25*j,z-.04,.63,.23,.08,r.choice([0xbd6545,0xa8573b,0xbc795a,0x995037]))
        brick(-6,0,4,48,9)
        for i in range(9): b(-6,9+i*.25,3.25+i*.35,49,.25,6-i*.55,0x843d31)
        for l in range(-1,7):
            x=5*l
            b(x,0,3.6,.38,9,.45,chalk)
            window(x+.8,.65,3.68,3.8,5.25,0xad7648)
            for j in range(8):
                w=sqrt(4-(j*.25)**2)
                b(x+2.7-w,5.9+j*.25,3.69,2*w,.25,.25,glass)
                for a in [-1,1]: b(x+2.55+a*w,5.9+j*.25,3.35,.36,.28,.52,chalk)
            for v in range(1,4):
                bar(x+2.7,5.91,3.5,x+2.7+1.9*cos(pi*v/4),5.91+1.9*sin(pi*v/4),3.5,.085,iron)
            b(x,8.55,3.31,5,.28,.75,chalk)
        brick(1,0,1.8,5,12.35)
        window(1.62,.6,1.57,3.75,5.35,0xcb9159)
        for y in [6.5,11.85,12.32]: b(.75,y,1.35,5.62,.32,3.5,chalk)
        for i in range(8): b(.6+i*.36,12.6+i*.27,1+i*.19,5.94-.72*i,.28,4-i*.38,0x444353)
        for j in range(24):
            a=pi*j/12
            w=sqrt(1.95**2-(1.86-j*.158)**2)
            b(3.5-w,7.36+j*.158,1.54,w*2,.16,.28,chalk,.18)
            b(3.41+1.66*cos(a),9.14+1.66*sin(a),1.42,.18,.21,.16,iron)
        bar(3.5,9.25,1.28,2.62,9.89,1.28,.14,iron)
        bar(3.5,9.25,1.28,4.42,10.3,1.28,.10,iron)
        for x in (1.3,5.7): lamp(x,6.41,1.25)
    elif k=='hxd2':
        # Ribbed domed silo; overhead enclosed belt climbs into the tower.
        for x,z,R in [(1,7.5,6.6),(20,9,5.6),(37,9,7.65)]:
            tank(x,0,z,R,6.15,0x686e81)
            for i in range(19):
                D=R*sqrt(1-(i/19)**2)
                tank(x,6.15+.25*i,z,D,.25,0x98a4ba)
                if i == 0: tank(x,6.15,z,R+.16,.18,steel)
                for j in range(12):
                    a=pi*(j+.5)/12
                    b(x+D*cos(a)-.09,6.16+.25*i,z-D*sin(a)-.09,.18,.28,.18,steel)
                    if i==0:
                        b(x+D*cos(a)-.12,0,z-D*sin(a)-.12,.24,6.26,.24,steel)
                        lamp(x+D*cos(a),5.75,z-D*sin(a)-.12)
            b(x-1.9,10.6,z-1.5,3.8,1.37,3,steel)
            b(x-2,11.97,z-1.65,4,.25,3.3,iron)
            window(x-1.66,10.94,z-1.68,3.31,.83,glow)
            rails(x-2,12.22,z-1.65,4,.49,steel)
        for x in [-4,8,28]:
            for j in range(4):
                frame(x,3.25*j,1.75,2.75,3.25,steel,.23)
                frame(x,3.25*j,4.75,2.75,3.25,iron,.23)
                b(x,3.25*j,1.45,2.75,.25,3.8,iron)
                rails(x,3.25*j+.25,1.45,2.75,.48,brass)
            b(x,13,1.75,2.75,1.45,3,0x5f6d82)
            window(x+.22,13.19,1.61,2.34,.96,glow)
            lamp(x+1.37,14.28,1.23)
            b(x-.24,14.4,1.24,3.26,.26,4,iron)
        for i in range(30):
            x=i*.5-5
            y=i*.34+2.22
            b(x,y,0,.55,1.28,1.69,0x51617b)
            b(x,y+1.28,-.15,.54,.16,1.91,0x8492a0)
            b(x,y,-.28,.55,.15,1.97,iron)
            b(x,y+.32,-.05,.3,.58,.14,0x172d4a)
            if i%5==1: lamp(x,y+1.31,-.21)
            if i%8==1: frame(x,0,.31,1.45,y,steel)
        for i in range(4): pipe(-5,.46+i*.43,-1,19,.28,steel if i%2 else rust)
    elif k=='hxd1':
        # Ridge watchtower with masonry courses, embrasures and autumn maples.
        def wall(x,y,z,w,d,h):
            palette=[0x857366,0x826a5b,0x956e53,0xb38b6a,0xb59375,0xa38162]
            b(x,y,z,w,h,d,0x765a48)
            for j in range(int(h*2)):
                for i in range(w):
                    b(x+i+.22*(j%2),y+j*.5,z-.125,.975,.475,.18,r.choice(palette))
                for i in range(d):
                    b(x+w-.015,y+j*.5,z+i,.08,.48,.95,r.choice(palette))
            b(x-.2,y+h,z-.31,w+.4,.27,d+.53,0xd1ab86)
            for i in range(w):
                b(x+i,y+h+.27,z-.15,.61,.68,.63,r.choice(palette))
                b(x+i-.04,y+h+.95,z-.16,.69,.15,.66,0xc3a178)
            for i in range(1,d): b(x+w-.54,y+h+.27,z+i,.62,.75,.63,stone)
        for i in range(14):
            x=i*4-6
            wall(x,0,6+abs(i-3)*.34,4,2,7+round(2.5*cos((i-3)*.72)))
        for x,z,h in [(0,3,12),(21,10,10),(41,11,11)]:
            wall(x,0,z,6,5,h)
            b(x-.26,h-4,z-.32,6.5,.24,5.6,chalk)
            for j in range(3):
                xx=x+.54+j*2
                b(xx,h-3.63,z-.26,1,1.92,.29,0x2f2730)
                b(xx+.16,h-1.71,z-.27,.68,.28,.25,0x2f2730)
                for a in [-1,1]: b(xx+.36+.7*a,h-3.63,z-.31,.26,1.92,.28,0xd6b38a)
                b(xx+.41,h-2.12,z-.34,.15,.36,.16,glow,.66)
            b(x+1,h+.27,z+.9,4,3.28,3.25,0x86523a)
            for i in range(5): b(x+.24+i*.41,h+3.38+i*.21,z+.13+i*.33,5.52-i*.82,.24,4.72-i*.66,0x4d4141)
        for x,z,H,pal in [(-1,0,5,[0xd99222,0xea6f23,0xb84523]),(8,1,7,[0xb44227,0xdd581f,0xf38224]),(4,1,3,[0xac4f25,0xe78a19,0xf8b839])]:
            b(x,0,z,.6,H,.6,0x503325)
            for j in range(12):
                a=r.uniform(-3,3)
                y=H+r.uniform(-2,.75)
                bar(x,H*.58,z,x+a,y,z,.21,0x643626)
                for i in range(20):
                    b(x+a+r.randint(-3,3)*.38,y+r.randint(-2,2)*.36,z+r.randint(-3,3)*.39,.57,.58,.59,r.choice(pal))
    elif k=='gq70':
        # Refinery: floating roof storage tanks, access stairs and distillation columns.
        for x,z,H in [(7,8,13),(11,9,11),(33,9,13),(37,9,10)]:
            tank(x,0,z,1,H,stone)
            for i in range(4):
                y=H-(i+1)*2.31
                tank(x,y,z,1.4,.25,steel)
                rails(x-1.31,y+.25,z-1.46,2.62,.57,brass)
                lamp(x,y,z-1.56)
            for i in range(2):
                b(x-.32+i*.53,0,z-1.24,.08,H,.12,steel)
            for i in range(int(H*4)): b(x-.31,i*.25,z-1.26,.6,.068,.1,steel)
            b(x,H,z,.1,1,.1,iron)
            b(x,H+1,z,.15,.15,.15,0xf73e23,.99)
        stack(40,7,0,15,.77)
        for x,z,h,R in [(1,6.5,9.6,5.62),(17,9,8,5.25),(26,10,8.5,4.6)]:
            tank(x,0,z,R,h,0xede0d0)
            for j in range(1,6): tank(x,j*h/6,z,R+.055,.075,0xb7a89b)
            tank(x,h-.97,z,R+.05,.46,0xca3d33)
            tank(x,h,z,R+.15,.24,steel)
            for i in range(25):
                a=pi*i/24
                X,Z=x+R*cos(a),z-R*sin(a)
                b(X,h+.15,Z,.08,.8,.08,brass)
                if i:
                    for v in [h+.58,h+.96]: bar(X,v,Z,x+R*cos(a-pi/24),v,z-R*sin(a-pi/24),.065,brass)
            for i in range(34):
                y=i*h/34
                a=pi*.89-i*pi*.027
                X,Z=x+(R+.5)*cos(a),z-(R+.5)*sin(a)
                b(X-.53,y,Z-.49,1.06,.23,1.05,steel)
                for j in [-1,1]:
                    b(X+j*.48,y,Z-.5,.08,.88,.08,brass)
                    if i: bar(X+j*.48,y+.85,Z-.5,X0+j*.48,y+.85-h/34,Z0-.5,.085,yellow)
                X0,Z0=X,Z
        for i in range(3): pipe(-4,.43+i*.53,-1.4,20,.38,[rust,stone,steel][i])
        for x in range(-3,14,4):
            b(x,0,-1.53,.19,2.25,1,iron)
            lamp(x,2.27,-1.45)
    elif k=='p70':
        # Loading dock with gantry crane, suspended lamps, trusses and stacks of goods.
        siding(-7,0,14,58,16,0x6b6a66)
        b(-7,-.2,0,58,.5,14,0x63534e)
        for x in range(-5,51,5):
            window(x,6,13.67,4.65,5,0xab6740)
            frame(x,1,12.9,5,13,iron,.24)
            for i in range(3):
                for j in range(3):
                    crate(x+i*1.56,.3+j*1.39,10)
        for z in [2,7.5,12]:
            for i in range(-1,14): frame(i*4,10.45,z,4,2,steel,.24)
            for x in [-1,11,23,35,47]:
                b(x,0,z,.72,14,.66,steel)
                for zz in [z-.07,z+.67]: b(x-.12,0,zz,.96,14,.12,0x707b84)
                b(x-.16,.3,z-.15,1.04,1.5,1.01,brass)
                for i in range(4): b(x-.16,.56+i*.32,z-.17,1.04,.12,.17,iron)
                for a in [-1,1]: bar(x+.36,7.43,z,x+.36+a*3.25,10.44,z,.34,steel)
                b(x+6.35,8,z,.08,2.49,.08,iron)
                b(x+6.08,7.9,z-.25,.66,.22,.66,steel)
                b(x+5.84,7.76,z-.48,1.14,.18,1.12,iron)
                b(x+6.02,7.57,z-.27,.78,.2,.74,glow,1)
        b(-5,12.6,1.2,60,.45,14,steel)
        for x in [-1,11,23,35,47]:
            siding(x,12.8,1,12,3.9,0x687988)
            window(x+.78,13.15,.76,10.44,2.5,glow)
        # Roller shutters and crane hook.
        for i in range(7): b(-.05,9.87+i*.39,1,11.26,.36,.34,0x89898c)
        for x in [-.55,10.75]:
            b(x,0,.63,.48,12.55,.47,steel)
            b(x+.14,.1,.55,.19,12.45,.1,0x929da4)
        b(.74,9.17,1.35,2.6,1.13,1.2,0xe58a29)
        for x in [1.3,2.81]: b(x,6.55,1.65,.09,2.67,.09,iron)
        b(1.16,6.12,1.45,1.88,.62,.54,yellow)
        for i in range(4): bar(1.31+i*.41,6.16,1.39,1.57+i*.41,6.63,1.39,.13,iron)
        b(1.97,5.41,1.63,.21,.71,.2,iron)
        b(1.97,5.34,1.63,.61,.21,.22,iron)
        b(2.41,5.51,1.63,.17,.22,.21,iron)
        for i in range(6):
            for j in range([3,2,1,0,1,2][i]):
                crate(.47+i*1.65,.47+j*1.42,1.81)
            b(.38+i*1.65,.3,1.75,1.67,.17,1.77,brass)
        # Yellow forklift with overhead cage and black mast.
        x=5.35
        for v in [0,1.94]:
            b(x+v,.29,.22,.89,.95,1.5,iron)
            b(x+v+.22,.48,.13,.45,.49,.12,steel)
        b(x-.19,1,.38,3.15,.73,1.48,yellow)
        b(x-.19,1.73,.38,.86,.34,1.48,0xd88123)
        for v in [x+.43,x+1.98]: b(v,1.72,.38,.14,1.72,.15,steel)
        b(x+.32,3.42,.27,1.95,.19,1.61,iron)
        b(x+2.89,.65,.35,.25,3.44,1.37,iron)
        for v in [.38,1.45]: b(x+3,.48,v,1.86,.14,.21,steel)
    elif k=='hxd1c':
        # Blast furnace with bustle pipe, downcomer, platforms and glowing tap.
        for x in [1,4,8,13]:
            stack(x,10,0,12+x%4,.8,0x713939)
        stack(42,8,0,15.32,1.16)
        for x in [-4,0,12,32]:
            for j in range(4): frame(x,j*2.83,7,3.75,2.83,0x654e4c,.32)
            pipe(x,11.12,6.93,3.75,.49,rust)
        for x in [6,24]:
            for y,h,R,c in [(0,2.5,2.45,iron),(2.5,2.8,3.22,0x914534),(5.3,1.5,2.8,0x713528),(6.8,1.5,2.47,0x693936),(8.3,2,2.17,0x653534),(10.3,4,1.65,iron)]:
                tank(x,y,5,R,h,c)
                tank(x,y,5,R+.15,.28,steel)
                for i in range(10):
                    a=i*pi/10
                    b(x+R*cos(a)-.09,y,5-R*sin(a)-.11,.19,h,.19,0x553738)
            for j in range(5):
                y=2.89*j
                for z in [1.5,8.5]:
                    for v in [-3.56,3.56]:
                        b(x+v,y,z,.34,2.9,.34,0x734238)
                        b(x+v-.1,y,z-.05,.54,.4,.54,iron)
                b(x-4.1,y,1,8.2,.28,8.44,0x5c4445)
                rails(x-4.1,y+.28,1.02,8.2,.62,0xc28229)
                for v in [-3.22,2.9]: lamp(x+v,y-.06,.87)
                if j<4:
                    for i in range(12): b(x-4.2+i*.25,y+.22+i*.24,.28,.31,.21,.69,steel)
                    bar(x-4.2,y+.91,.32,x-1.41,y+3.56,.32,.09,brass)
            for i in range(5):
                b(x-1.87+i*.86,1.05,1.62,.58,1.22,.64,0xfb5219,.72)
                b(x-1.75+i*.86,1.07,1.49,.34,.65,.14,0xffae30,1)
            b(x-.45,2.01,0,.85,11.83,.78,0x822c25)
            for i in range(9): b(x-.56,2.12+i*1.42,-.11,1.07,.25,1.01,0x5c3a37)
        pipe(-6,10.55,-.06,7.72,1.25,0x87362c)
        bar(1,11.25,.55,4.15,13.37,.55,1.29,0x87362c)
        pipe(4,12.74,-.06,2.48,1.25,0x87362c)
        frame(-.84,0,.12,2.42,10.58,0x623a30,.41)
        for i in range(4): pipe(-5,.42+i*.46,-1.77,23,.34,[steel,rust,iron,brass][i])
        for x in [-1.42,4.7,10.83]:
            b(x,.1,-2,.28,2.43,1.07,iron)
            lamp(x,2.62,-2.16)
    else:
        raise ValueError(k)
