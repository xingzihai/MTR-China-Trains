"""Four miniature, approximate locations for the offline portrait camera."""
from viaduct import hills, clouds, trees, river, highrise, lettering, SKY
from streets import lane, skyline, waterfront, palm, power
from math import sin, pi

def scene(sc,card,rng):
    k=card['key']
    b=sc.box
    beam=sc.beam
    clouds(sc,rng)
    cream=(241,238,220)
    steel=(77,87,98)
    if k in ('khlrt','dhlrt'):
        lane(sc,rng,'bay',k)
        waterfront(sc,rng,k,'bay')
        if k=='khlrt':
            # Pier Two. Zigzag red-brick warehouse gables and an orange derrick.
            for n in range(10):
                x=-17;z=-11-8*n
                b(x,2.43,z,11,4.8,7.78,(168,83,65),3)
                b(x+5.52,1.38,z,.15,2.7,3.71,(55,76,81))
                for i in range(6):
                    b(x+5.63,3.72,z+i*.967-2.42,.11,.792,.842,(98,141,156),1)
                    b(x,4.95+i*.291,z,11,.31,7.79-i*1.27,(181,94,72))
                for d in (-1,1):
                    for i in range(14):
                        b(x,6.79-i*.146,z+d*(.132+i*.294),11.6,.155,.322,steel)
            for z in range(-63,16,11):palm(sc,-8.55,z)
            x,z=-26,-22
            iron=(217,112,44)
            for d in (-1,1):
                beam((x+2*d,.22,z),(x+.65*d,8.8,z),.51,iron)
                beam((x,8.85,z),(x+5*d,10.11,z),.23,iron)
            b(x,8.67,z,3,.99,2,iron)
            b(x,10.1,z,14,.46,.81,iron)
            b(x,10.5,z,.48,4.6,.54,iron)
            beam((x+7,10.08,z),(x,12.75,z),.098,iron)
            beam((x-7,10.08,z),(x,12.75,z),.098,iron)
            # Grass in the reservation around the in-game track.
            b(0,.247,-48,9,.01,148,(101,155,81),4)
            return SKY['morning']
        # Fisherman's Wharf. Footbridge with one slanted mast and two cable fans.
        x,z=-25,-21
        b(x,2.92,z,2.2,.41,49,cream)
        for d in (-1,1):
            xx=x+.99*d
            beam((xx,2.8,z-3),(xx,11.41,z+1),.36,cream)
            for i in range(8):
                beam((xx,11.31-.34*i,z+1-.16*i),(xx,3,z+20.91-2*i),.049,cream)
                beam((xx,11.31-.34*i,z+1-.16*i),(xx,3,z-21.3+1.7*i),.049,cream)
        for zz in range(-43,8,10):b(x,1.38,zz,.99,2.82,1,steel)
        power(sc,False)
        return SKY['sunset']
    # Elevated concrete guideways for the two driverless routes.
    y=-8.4
    river(sc,rng,y,23)
    b(0,-.41,-68,3.79,.82,173,(181,183,186),3)
    for side in (-1,1):
        b(side*1.612,.131,-68,.316,.29,173,(199,205,201))
        b(side*1.853,-.258,-68,.11,.115,173,(213,163,86))
        b(side*1.852,-.045,-68,.091,.064,173,(70,81,92))
    for z in range(-125,12,13):
        b(0,-.955,z,3.6,.33,1.74,steel)
        b(0,-4.75,z,1.73,7.5,1.61,(161,167,179))
    hills(sc,rng,y)
    if k=='tpbr':
        # Dahu Park's tall arc, stone steps, pavilion and trees.
        trees(sc,rng,y,96,-29,-21)
        x,z=-23,-21
        for j in range(-33,34):
            h=.35+8.2*max(0,1-abs(j/33)**2)**.58
            for d in (-1,1):
                b(x+d*.76,h+.39,z+j*.56,.103,.98,.11,(251,243,229))
                b(x+d*.76,h+.78,z+j*.56,.142,.115,.61,(244,239,227))
            b(x,h-.5,z+j*.56,1.93,1,.572,cream)
        for t in range(2):
            xx=x+9*t;zz=-12+8*t
            for a in (-1,1):
                for c in (-1,1):
                    b(xx+a*1.75,-2.71,zz+c*1.75,.386,9.43,.39,(167,61,47))
            for i in range(6):
                b(xx,1.98+i*.363,zz,6.47-1.02*i,.40,6.47-1.02*i,(187,72,37))
            b(xx,4.46,zz,.43,1.27,.43,(240,193,111))
        return SKY['spring']
    # Yellow line. Waterside apartment blocks and a ribbon of yellow gantries.
    for j in range(32):
        highrise(sc,-27-rng.uniform(0,18),-5*j,y,rng.uniform(4,13),rng.uniform(3.2,5.17),rng.choice([(137,165,178),(123,145,158),(155,148,138)]))
    trees(sc,rng,y,64,-26,-21)
    for i in range(3):
        x=-13;z=-12-i*19
        for d in (-1,1):
            beam((x+3*d,y,z),(x+.41*d,6.65,z),.59,(250,177,27))
        b(x,6.72,z,1.34,.37,1.75,(250,177,27))
        for j in range(9):
            beam((x,6.488-j*.435,z),(x,-1,z+14-j),.082,cream)
    b(-13,-1.26,-66,6,.67,156,(121,130,138))
    return SKY['gold']
