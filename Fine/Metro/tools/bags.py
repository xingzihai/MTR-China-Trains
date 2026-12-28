"""Dedicated airport hold in DM5. Keep MTR's walkable centre and movable leaves."""
from coaches import side,stripe
from doors import doorway
from metro import bandwall

def sides(m,key,u,mod,a,b,zs,dw):
    ends=list(zip([a]+[z+dw/2 for z in zs],[z-dw/2 for z in zs]+[b]))
    for s in (-1,1):
        for i,(lo,hi) in enumerate(ends):
            bandwall(m,u,s,lo,hi)
            t=(lo+hi)/2
            if hi-lo>.48:
                stripe(m,s,lo+.04,hi-.04,1.909,1.93,'838c92',1.421)
                stripe(m,s,lo+.04,hi-.04,2.794,2.82,'808893',1.421)
                for j in range(5):
                    stripe(m,s,t-.185,t+.185,2.41+.029*j,2.428+.029*j,'546269',1.428)
                if hi-lo>1:
                    m.label(side(s,t,2.185,.812,.164,1.429),'行李車　BAGGAGE','63397c','d5d9df')
                    m.label(side(s,t,2.98,.382,.121,1.429),'BAG 0'+str(i),'27384a','c9d6dc')
            stripe(m,s,lo+.06,hi-.06,.921,.965,'637480',1.423)
        for j,z in enumerate(zs):
            doorway(m,key,dict(u,luggage=True),mod,s,z,dw,j)
    return ends[1:-1]

def stow(m,u,gaps):
    # Fixed roller beds, retaining bars and unbranded luggage. Between-door
    # spacing and aisle width are preserved when the exterior bays open.
    for j,(a,b) in enumerate(gaps):
        for s in (-1,1):
            for h in (1.075,1.9):
                m.box(.685*s,h,a+.052,1.302*s,h+.076,b-.052,'a3adb8@metal','interior')
                for z in (a+.156,b-.156):
                    m.box(.655*s,h+.052,z-.034,.704*s,h+.75,z+.034,'354150','interior')
                for i in range(10):
                    z=a+.15+(b-a-.30)*i/9
                    m.rod((.728*s,h+.076,z),(1.29*s,h+.076,z),.043,'9ca2a4@metal','interior',6)
                for i in range(3):
                    c=['c35e36','296ba1','265066','ab5b46','724594'][(j+i+s)%5]
                    z=a+.347+i*(b-a-.696)/2
                    m.box(.823*s,h+.116,z-.191,1.229*s,h+.566,z+.191,c,'interior')
                    m.box(.81*s,h+.141,z-.03,1.241*s,h+.578,z+.03,'25313b','interior')
                    m.box(.985*s,h+.55,z-.075,1.027*s,h+.622,z+.075,'1f262d','interior')
                m.rod((.68*s,h+.262,a+.086),(.68*s,h+.262,b-.086),.019,'ffb353','interior',6)
