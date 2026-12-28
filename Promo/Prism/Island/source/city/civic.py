"""Three illuminated miniature sets, dimensioned in the local axes of shore.Stage.
The tower, concourse and airport are independently assembled from solids.
Landmarks are compressed in scale to read during a 24-frame tracking shot.
"""
from math import cos,sin,pi
from random import Random

ink=0x101935
steel=0x5B6D88
silver=0xAFBDC8
frost=0xDDF1FA
lamp=0xFFCC7B
amber=0xE98F36
ice=0x6BDAFF
green=0x52E8CD
violet=0x966AEA

def taipei(s):
    r=Random(101)
    # A steel-and-glass datum behind the wedding-cake centrepiece.
    s.layer(241,205,-10)
    for j in range(-7,10):
        if abs(j)<2:continue
        h=r.uniform(7,19) if j%3 else r.uniform(16,28)
        x=j*10+.5
        s.box(x,0,0,8.4,h,6,r.choice([0x15294B,0x253361,0x253A56]),r.choice([1,2]))
        s.box(x,h,0,8.55,.21,6.21,r.choice([ice,amber,0xDF76A7]),7)
        for k in range(4):s.box(x+2*k-3,.03,-3.05,.1,h-.05,.2,0x50647B)
        s.box(x,h+.21,.1,5.9,.92,4.38,steel,5)
        if j%2:
            s.box(x,h+1,.1,.17,2,.18,silver)
            s.box(x,h+3,.1,.29,.26,.27,0xFC553E,7)
    s.layer(230,181,-18,.86)
    # Monumental square fluted base with two elevations tapering inwards.
    for j in range(20):
        y=.52*j
        w=11.2-.175*j
        s.box(0,y,0,w,.523,w,0x154463 if j%2 else 0x163448)
        s.box(0,y+.39,0,w+.08,.095,w+.08,0x52738A)
        for sign in (-1,1):
            s.box(sign*(w*.5-.25),y,-w*.5,.21,.52,.16,green,7)
    for k in range(6):
        s.box(0,9.6+k*.16,-4.2,2.2-.36*abs(k-2.5),.19,.34,0xFFE976,7)
    # Eight flaring bamboo sections, each with eight recessed glass floors.
    for i in range(8):
        h=10.4+3.45*i
        accent=[0x44BBA4,0x53D3BA,0x63C6DB,0x57DBE6,0x73D6FF,0x9CB0FD,0xB68FF7,0xD5C0FF][i]
        for j in range(8):
            w=6.0+j*.294; y=h+.4*j
            s.box(0,y,0,w,.395,w,0x0C3551 if j%2 else 0x0C4464)
            s.box(0,y+.308,0,w+.04,.079,w+.04,0x2E6A85)
            for k in range(10):
                if r.random()<.54:
                    col=r.choice((0x59ACBD,0xA7E9C9,0xF7BF70,0x87D3EA))
                    x=(k-4.5)*w*.09
                    s.rect(x-.167,y+.078,x+.167,y+.234,-w*.5-.042,col,7)
            for sign in (-1,1):
                s.box(sign*(w/2-.25),y,-w/2,.18,.424,.18,accent,7)
                s.box(sign*(w/2-.84),y,-w/2,.103,.424,.145,0x4D899C)
                s.box(sign*w/2,y,w/2-.24,.18,.424,.17,accent,7)
        s.box(0,h+3.19,0,8.27,.1,8.27,accent,7)
        s.box(0,h+3.29,0,7.72,.167,7.72,0x0A263C)
        for sign in (-1,1):
            x=sign*4.04
            s.box(x,h+3.2,-4.03,.48,.18,.41,accent,7)
            s.box(x,h+3.36,-4.03,.19,.25,.22,accent,7)
        s.box(0,h+3.07,-4.16,.64,.29,.21,lamp,7)
    # Lantern and stepped antenna whose warning beacon is visible in profile.
    for i,w in enumerate([6.2,5.6,5.35,4.5,4.15,3.75,3.1,2.7,1.72]):
        s.box(0,38+i*.39,0,w,.392,w,0x24728E)
        s.box(0,38+i*.39,0,w+.08,.129,w+.08,ice if i%2 else frost,7)
    for i,w in enumerate((1.8,1.43,1.17,.76,.48,.34,.28,.2)):
        s.box(0,41.49+i*.71,0,w,.718,w,0xE8BB63 if i<2 else frost,7)
    s.box(0,47.17,0,.28,.31,.28,0xFF4841,7)
    # A staggered commercial podium and entrance lights.
    s.layer(245,150,8)
    for i in range(-10,21):
        x=i*4
        h=r.randrange(3,6)
        s.box(x,0,1,3.99,h,4.7,0x213754,1)
        s.box(x,h,1,3.98,.13,4.8,lamp if i%3 else ice,7)
        s.box(x,h+.14,1,3.22,.254,3.94,0x405669,5)
        s.box(x+1.78,.01,-1.43,.14,h,.26,0xDB9364)
        s.box(x,1.07,-1.36,3.86,.115,.53,amber,7)

def palm(s,x,y,z,h):
    # Rough palm bark with a crown of drooping square-tipped fronds.
    s.box(x,y,z,.31,h,.31,0x5B3C38,5)
    for j in range(6):s.box(x,y+j*h/6,z,.37,.15,.37,0x916B4E)
    for k in range(8):
        a=pi*k/4
        for j in range(5):
            t=.38*j
            s.box(x+t*cos(a),y+h+.57*sin(j*.94)-.035*j*(k%3),z+t*sin(a),
                  .56,.29,.59,[0x2B6953,0x32765B,0x19473C][k%3],5)

def taichung(s):
    s.layer(242,177,13)
    b=s.box
    # Shadowed upper platforms, lit by a pale roof with a long rising arc.
    b(12.5,0,1,120,2.5,18,0x273558,4)
    b(12.5,2.5,1,120,9.65,17.5,0x264978,2)
    b(12.5,12.15,1,120,2.42,17.6,0x223454)
    b(12.5,14.57,1,120,7.72,17.4,0x6C492F,1)
    for level in [2.64,11.8,14.36,21.3]:
        b(12.5,level,-7.88,120,.44,.72,steel)
        b(12.5,level+.32,-8.28,120,.117,.095,lamp if level>12 else ice,7)
    for j in range(-8,13):
        x=5.77*j;z=-8.1
        b(x,0,z,.4,21.45,.51,silver,5)
        for k in range(1,4):
            b(x+k*1.44,2.57,z,.092,19.16,.15,0x658095)
        for dy in (4,6,8,10,16,18,20):
            b(x+2.89,dy,z,5.79,.092,.164,0x8A9AAB)
        # Raked props and bright collars carrying the undulating steel roof.
        for sign in (-1,1):
            s.rod((x,14.4,-8.94),(x+sign*2.8,21.4,-8.94),.29,silver)
            s.rod((x+sign*2.8,14.4,-8.93),(x,21.4,-8.93),.095,0x8E938A)
        b(x,15.2,-8.96,.58,.64,.78,lamp,7)
    # Cantilevered roof with box girders and lattice tubes facing the plaza.
    def top(x):return 26.6+3.8*cos((x+10)*.051)-.042*x
    for i in range(-24,40):
        x=i*1.92
        h=top(x)
        b(x,h,0,1.95,.55,23.4,0x9AB0BB)
        b(x,h-.12,-11.72,1.95,.19,.2,frost,7)
        b(x,h-.5,-11.62,1.96,.39,.3,0x4D647D)
        b(x,21.83,-10.05,1.96,h-21.3 if h>21.9 else .21,.35,0x233F56)
        s.rod((x-.96,22.16 if i%2 else h-.29,-11.61),
              (x+.96,h-.29 if i%2 else 22.16,-11.61),.225,0xCBD9DE)
        if i%3==0:b(x,21.65,-11.54,.29,max(.19,h-21.65),.41,silver)
        if i%3==0:b(x,h-.21,-11.96,.46,.29,.47,lamp,7)
    b(12.5,21.72,-11.57,120,.57,.71,0x889EB2)
    b(12.5,21.88,-11.98,120,.124,.12,lamp,7)
    for y in [7.3,13.9]:
        b(12.5,y,-11.2,120,.45,6,0xA4B8BF)
        b(12.5,y-.116,-14.29,120,.19,.23,ice if y<8 else frost,7)
        for k in range(-7,12):
            x=k*6
            b(x,.07,-12.95,.38,y-.08,.38,0xB5A690)
            s.rod((x,y-2.47,-13.35),(x+2.9,y-.11,-13.35),.17,steel)
    # Orange station band and a segmented clock face over the main entry.
    b(-1.5,11.12,-14.56,17,2.47,.65,0xA04B25)
    for i in range(14):b(i-8,11.76,-14.95,.65,1.16,.15,amber,7)
    for i,w in enumerate((3.4,5.3,5.85,5.85,5.85,5.3,3.4)):
        b(-.5,14.72+i*.812,-11.44,w,.816,.69,0x0C3E48)
        b(-.5,14.72+i*.812,-11.82,w-.29,.815,.22,0x0F253D)
    for i in range(16):
        a=i*pi/8
        b(-.5+2.2*cos(a),17.5+2.24*sin(a),-12.02,.34,.34,.45,lamp,7)
    s.rod((-.5,17.65,-12.27),(-.5,19.37,-12.27),.25,frost,7)
    s.rod((-.5,17.65,-12.28),(1.06,18.12,-12.28),.31,frost,7)
    # Palms, planters, light standards and approach steps are a nearer layer.
    s.layer(245,139,-4)
    for k in range(8):
        b(0,k*.26,-4.2+k*.49,24-k*.31,.265,13-k*.68,0x65748B,4)
        b(0,k*.26,-10.75+k*.83,24-k*.31,.07,.08,0xDEA567,7)
    for k in range(-3,8):
        x=12*k
        if not k:continue
        b(x,0,0,5,.85,2,0x374657,4)
        palm(s,x,.85,.35,6.6+.6*sin(k))
        b(x+3.05,0,0,.12,5.5,.12,steel)
        b(x+3.05,5.5,0,.64,.21,.31,frost,7)

def tower(s):
    b=s.box
    # White woven ribs flare outwards below the illuminated cab.
    for j in range(36):
        y=j*.92
        w=3.54+3.2*(max(0,1-j/11))**2+3.91*max(0,(j-26)/10)**2
        b(0,y,0,w,.93,w,0x526797)
        for k in range(5):
            x=(k-2)*w*.214
            b(x,y,-w*.5,.25,.93,.26,0xA9ABCD)
        if j in (7,16,25,33):b(0,y,0,w+.14,.2,w+.14,violet,7)
    for j in range(5):
        w=7.26+j*.51
        b(0,33.12+j*.45,0,w,.46,w,0xBAA2E4)
        b(0,33.12+j*.45,0,w+.03,.122,w+.03,violet,7)
    for j in range(4):
        w=9.28-.32*j
        b(0,35.36+j*.47,0,w,.48,w,0x263866,2)
        for k in range(9):b((k-4)*w*.114,35.36+j*.47,-w*.5,.17,.48,.27,0xACDBF0)
    for j,w in enumerate([9.6,9.22,8.52,7.15,5.33,3.1]):
        b(0,37.24+j*.41,0,w,.42,w,0x6E7197 if j%2 else frost,7)
    for k in range(-3,4):
        h=1.65+1.54*(k%2==0)+1.52*(k==0)
        b(k*.93,39.44,0,.149,h,.136,steel)
        b(k*.93,39.39+h,0,.24,.22,.28,0xFF5955,7)

def aircraft(s):
    b=s.box
    # Miniature airliner on final. The shader moves all its hull pieces as one.
    for i in range(42):
        t=i/41;x=11.1-t*22.2
        v=min(1.,(i+1)*.14,(42-i)*.085)
        h=.99*v
        y=29.22-.042*x+max(0,i-27)*.089
        b(x,y-h,0,.564,h*1.42,h*1.84,0x9BAECC)
        b(x,y-.14*h,0,.564,h*1.12,h*1.8,0xF5F4E8)
        if 3<=i<7:b(x,y+h*.36,-h*.84,.595,.362,.19,ink)
        elif 7<i<34:b(x,y+h*.24,-h*.911,.172,.237,.14,0x345470)
        if i==3:b(x,y+.16,-h*.98,.29,.23,.22,lamp,7)
    for j in range(10):
        b(-6.1-j*.37,29.76+j*.54,0,3.81-.24*j,.57,.34,0x8261C5 if j!=7 else 0xFFD278,7)
        for sign in (-1,1):
            b(-j*.44,28.86+j*.112,j*.88*sign,4.21-.287*j,.26,.94,0xAFBACE)
            b(-8.45-j*.21,30.62+j*.053,.44*j*sign,2.15-j*.15,.226,.49,0xBCC7DF)
    for sign in (-1,1):
        b(1.07,27.84,3.02*sign,2.9,1.12,1.28,0xAFB8DF)
        b(2.51,27.96,3.02*sign,.18,.81,.97,0x273251)
        b(-3.94,29.89,7.91*sign,.29,.36,.32,0xF75042 if sign<0 else green,7)

def airport(s):
    s.layer(123,188,-12,.865)
    tower(s)
    s.layer(363,181,-15,.985)
    aircraft(s)
    s.colors=[(r,g,b,m+10) for r,g,b,m in s.colors]
    # The T1 glass wall is layered behind steel struts, edge panels and lamps.
    s.layer(258,152,6)
    b=s.box
    b(32,0,0,148,13.27,15.25,0x193B68,2)
    b(32,0,-7.9,148,1.2,.58,steel,4)
    for y in [3.39,6.74,9.69,12.57]:
        b(32,y,-7.92,148,.34,.67,0x575D99)
        b(32,y+.27,-8.31,148,.132,.18,0xAB7EF1,7)
    for k in range(-7,18):
        x=6*k
        b(x,.04,-8.22,.31,12.94,.71,silver)
        for t in [1.5,3,4.5]:b(x+t,.08,-8.23,.09,12.87,.38,0x7791B3)
        for sign in (-1,1):
            s.rod((x,6.46,-10.5),(x+sign*3,13.18,-10.5),.26,0xAFB8D1)
            s.rod((x,6.46,-10.51),(x+sign*3,1.13,-10.51),.179,0x8486AB)
            s.rod((x,12.89,-11.17),(x+sign*3,15.79,-11.17),.225,0xEAF2FC)
        b(x,1.07,-10.38,.34,5.47,.43,0xB3BCD9)
        b(x,6.18,-10.4,.72,.4,.83,0xFDB756,7)
        for j in range(12):
            y=13.4+(5.5-abs(j-5.5))*.52
            b(x+.25+j*.5,y,0,.53,.42,22.9,0x537AB6)
            b(x+.25+j*.5,y-.12,-11.44,.53,.214,.28,0xDAC4FD,7)
            b(x+.25+j*.5,y-.53,-10.81,.53,.53,.61,0x593287)
    b(32,6.74,-11.04,148,.64,5.35,0x787D9E)
    b(32,6.75,-13.74,148,.16,.17,lamp,7)
    b(32,12.83,-11.07,148,.38,.84,silver)
    b(32,12.87,-11.55,148,.14,.19,ice,7)
    for k in range(-6,17):
        x=k*6
        b(x,0,-15.92,.159,5,.162,steel)
        b(x,5,-15.92,.72,.3,.43,frost,7)
        for j in range(3):
            y=j*.31
            b(x+3.1,y,-15.64,2.82-.5*j,.37,1.18,0x563878 if j<2 else 0x9896B6)
        b(x+4.51,.41,-16.21,.24,.19,.24,amber,7)

def civic(s,key):
    return {'tp381':taipei,'tcgreen':taichung,'tyexp':airport}[key](s)
