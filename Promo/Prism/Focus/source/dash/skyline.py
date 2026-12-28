"""Original, deliberately compressed miniature skylines for the Focus chase.
All coordinates are in the local camera-facing harbour frame. Lights and
architectural outlines are built from solids, including the reflected side.
"""
from math import sin, cos, pi, sqrt

def build(b,key,rng):
    pick=rng.choice
    pearl=key=='crh2eng'
    shenzhen=key=='crh2e'
    tj=key in ('crh3c','cr400bf')
    hz=key=='crh380a'
    hub=key=='cr400af'
    assert pearl or shenzhen or tj or hz or hub
    white='#f4ebd6'; gold='#ffbe6a'; ice='#aff0ff'
    steel='#7286a3'; shade='#253653'; stone='#cea581'; til='#27304a'
    red='#ff5248'; pink='#ff75bb'
    led=(['#57cfe4',ice,'#89a6ff','#cb98e0'] if shenzhen else
         [gold,'#ffc09f',pink,'#c3aeff'] if pearl else
         ['#ddab60',gold,white,'#ffbdab'] if hz or tj else
         ['#75cbff',ice,'#70a2e8',white])
    glass=['#425475','#2c3e60','#334571','#526889','#314061','#516488']
    def box(x,y,z,w,h,d,c,lit=0):
        b(x,y,z,w,h,d,c,lit)
    def block(x,z,w,d,y0,y1,c,lit=0):
        box(x,(y0+y1)/2,z,w,y1-y0,d,c,lit)
    def light(x,y,z,w,h,d,c):
        b(x,y,z,w,h,d,c,1)
    def spot(x,y,z,c=red):
        light(x,y,z,.32,.32,.32,c)
    # Recessed windows and mullions, with grounded darker curtain walls
    # and scattered warm/cool office floors. Street side faces are modelled.
    def tower(x,z,w,top,hue=None,style=0):
        d=w*.89
        hue=hue or pick(led)
        wall=pick(glass)
        f=z+d*.5
        block(x,z,w,d,-12,top,wall)
        block(x,z,w+.24,d+.24,-12,-6,shade)
        block(x,z,w*.78,d*.78,top,top+1.1,til)
        block(x,z,w+.14,d+.14,top-.54,top-.24,hue,1)
        if style%2:
            block(x-w*.18,z,w*.36,d*.39,top+.9,top+2.2,steel)
            block(x-w*.18,z,.2,.2,top+2.2,top+4,shade)
            spot(x-w*.18,top+4,z)
        n=max(3,round(w/2.3))
        for i in range(n+1):
            xx=x-w*.486+w*.972*i/n
            block(xx,f+.12,.27,.35,-6,top-.55,steel if i%2 else shade)
            if (i==0 or i==n) and style%3==0:
                block(xx,f+.32,.19,.14,-5,top-.5,hue,1)
        for j in range(max(0,int((top+6)/2))):
            y=top-1.5-2*j
            box(x,y-.56,f+.08,w,.25,.21,shade)
            if style%4==1 and j%5==0:
                box(x,y,z,w+.29,.33,d+.29,hue,1)
                continue
            for m in range(rng.randrange(1,4)):
                slot=rng.randrange(n)
                a=w*.972/n
                xx=x+(slot+.5-n/2)*a
                tone=pick([gold,hue,white,'#94adcb','#7786b3'])
                box(xx,y,f+.05+m*.035,a-.41,.71,.12,tone,1)
            if j%2==0:
                for s in (-1,1):
                    box(x+s*w/2,y,z+pick([-1,1])*d*.17,.25,.65,d*.28,pick([hue,steel,gold]),1)
    # Clipped stepped spheres with full top, bottom and rim, no flat sprites.
    def pearl_ball(x,y,z,r,palette,trim):
        steps=round(r*1.45)
        for j in range(-steps,steps+1):
            t=j/(steps+.5)
            dy=r/(steps+.5)
            half=r*sqrt(1.-t*t)
            width=2*half
            col=palette[min(len(palette)-1,int((t+1)*len(palette)/2))]
            yy=y+dy*j
            box(x,yy,z,width,dy,half,col)
            box(x,yy,z,width*.84,dy,half*1.56,col)
            box(x,yy,z,width*.57,dy,half*2,col)
            if j%3==0:
                box(x,yy,z+half+.02,width*.56,.14,.09,trim,1)
                for s in (-1,1):
                    light(x+s*half*.709,yy,z+half*.785,half*.22,.15,.1,trim)
            light(x-half*.36,yy,z+half*.785,.35,.74*dy,.12,trim)
    def pinnacle(x,z,w,h,sh):
        # Tapered crown, paired ribs with a setback between floors.
        cz=sh and '#ebf9ff' or '#ffd99e'
        n=12 if sh else 10
        base=-9
        for i in range(n):
            width=w*(1-(i/n)**(2 if sh else 1)*.76)
            nexty=base+(h+9)/n
            block(x,z,width,width,base,nexty,'#485c7e' if sh else '#645670')
            for s in (-1,1):
                block(x+s*width*.41,z+width*.5,.42,.5,base,nexty,cz,1)
                if not sh:
                    block(x+s*width*.28,z+width*.51,.35,.45,base,nexty,stone)
            if sh:
                for off in (.3,1.33,2.1):
                    box(x,base+off,z,width+.2,.14,width+.2,shade)
                    light(x,base+off+.25,z+width*.51,width*.46,.17,.32,pick([ice,steel,cz]))
            else:
                box(x,nexty-.19,z,width+.38,.36,width+.38,cz,1)
            base=nexty
        for j in range(4):
            w1=(4-j)*.76
            block(x,z,w1,w1,h+j*1.3,h+(j+1)*1.3,cz,1)
        block(x,z,.35,.35,h+5,h+8.3,steel)
        spot(x,h+8.35,z)
    # Foundation behind the embankment detailed in world.py.
    block(0,-224,320,140,-12,-10.55,'#37405c')
    # Two skyline depth bands, independent of the featured buildings.
    for i in range(28):
        x=i*11-149
        h=rng.randint(1,16) if hub else rng.randint(6,25)
        w=rng.randint(7,13)
        z=-275+rng.randint(-11,8)
        block(x,z,w,11,-11,h,pick(glass))
        block(x,z,w*.66,7,h,h+2,steel)
        if i%4==1:
            spot(x,h+2.16,z)
        for y in range(-3,h-1,3):
            box(x+rng.uniform(-1,1),y,z+5.55,w*.58,.43,.21,pick(['#8795bd',steel,'#928693']),1)
    for i in range(-8,9):
        x=i*17+rng.randint(-2,2)
        h=rng.randint(1,13) if hub else rng.randint(6,30)
        if (tj and abs(x-42)<22) or (hz and abs(x+40)<20):
            h-=10
        if abs(x)<18:
            h*=.52
        tower(x,-246+rng.randint(-7,6),rng.randint(9,15),h,style=i)
    if shenzhen:
        pinnacle(-38,-210,11,21,True)
        # Rounded blue-glass tower with cut-back sail crown.
        x=44
        for j in range(11):
            w=17-.12*j*j
            z=-206
            y=-10+j*4
            xc=x+max(0,j-6)*1.22
            block(xc,z,w,12,y,y+4,'#346591')
            block(xc,z,w*.7,14,y,y+4,'#496c92')
            for off in (.8,2.6):
                box(xc,y+off,z,w+.23,.27,12.3,'#77b4ff',1)
                light(xc,y+off,z+7,w*.67,.29,.25,'#71dcff')
            for s in (-1,1):
                block(xc+s*w*.46,z+6,.46,.51,y,y+4,ice,1)
        for xx in (-74,-28,22,77):
            tower(xx,-186,12,rng.randint(10,23),style=3)
        for i in range(-22,23):
            x=i*3.2
            y=-1.8+3.8*(cos(i*.29)**2)
            box(x,y,-165,3.2,.75,20,steel)
            light(x,y,-154.9,3.18,.32,.35,ice)
            block(x,-166,3.18,16,-11,y-.35,'#406885')
            block(x,-157.7,.36,.64,-11,y-.35,'#c2ddea')
            if i%3==0:
                light(x+1,-4,-157.9,1.3,3,.26,gold)
    elif pearl:
        # Oriental Pearl and Jin Mao, with the cut-through top of SWFC.
        x=-33
        z=-218
        for s in (-1,0,1):
            block(x+s*2.1,z,1.62,2.2,-11,17,stone)
            block(x+s*2.1,z+1.13,.47,.2,-8,16,pink,1)
            if s:
                for i in range(11):
                    box(x+s*(2+i*.8),-i,z,2.1,1.02,2,stone)
        block(x,z,1.5,1.5,16,26,'#cf94aa')
        block(x,z,.5,.5,26,35,ice,1)
        for yy,rr in [(1.5,6.6),(15,4.6),(25,2.1)]:
            pearl_ball(x,yy,z,rr,['#69345b','#bd537d','#fa659d','#ff9ac6'],white)
        spot(x,35,z)
        pinnacle(45,-205,14,30,False)
        x=66
        block(x,-221,15,15,-11,28,'#3e6684')
        for i in range(16):
            box(x,i*2-3,-213.4,14,.27,.25,'#9ad5ee',1)
        for s in (-1,1):
            block(x+s*6,-221,3,15,28,35,steel)
            block(x+s*7,-213.4,.42,.43,-7,35,ice,1)
        block(x,-221,15,15,35,36,ice,1)
        for i in (-71,-15,22,82):
            tower(i,-190,12,rng.randint(7,19),style=1)
    elif hz:
        pearl_ball(-39,4,-190,14.5,['#905b35','#be7933','#db9d37','#ffbf5a','#fdd586'],white)
        # Moon theatre with upswept wings and a lit undercroft.
        for i in range(-20,21):
            x=43+i*1.32
            y=4+17*(i/20)**2
            block(x,-188,1.32,17,-11,y,'#485f78')
            block(x,-178.96,.39,.96,-11,y,stone)
            box(x,y,-187,1.32,.85,22,white)
            light(x,y-.24,-175.95,1.31,.35,.23,ice)
            box(x,y-1.55,-187,1.32,.56,21,'#a6b7c7')
            light(x,y-1.7,-176.4,1.3,.25,.33,gold)
        for x in (-68,-83,86):
            tower(x,-213,11,23+x%7,style=1)
    elif tj:
        # Wheel, suspension arms and cabins.
        x=-80 if key=='cr400bf' else 43
        z=-204
        y=6
        r=15
        for i in range(96):
            a=i*2*pi/96
            xx=x+cos(a)*r
            yy=y+sin(a)*r
            box(xx,yy,z,1.13,1.13,1.7,stone)
            light(xx,yy,z+.95,1.03,1.03,.3,'#ff7f70')
            if i%4==0:
                box(xx+1.03*cos(a),yy+1.03*sin(a),z,1.4,1.52,2,shade)
                light(xx+1.03*cos(a),yy+1.03*sin(a),z+1.05,.9,.63,.2,gold)
            if i%8==0:
                for j in range(1,16):
                    box(x+cos(a)*j,y+sin(a)*j,z,.45,.45,.6,'#baa9a2')
        for s in (-1,1):
            for i in range(17):
                box(x+i*s*.45,y-i,z+1.43,1.1,1.1,1.22,steel)
        # Steel arches and the bridge deck at the foot of the wheel.
        box(x,-5.8,z,63,1.1,5,shade)
        box(x,-5.23,z+2.58,63,.21,.2,gold,1)
        for xx in range(-28,29,4):
            block(x+xx,z,1.3,2.94,-11,-6,steel)
            block(x+xx,z+2.4,.19,.27,-5.6,-4,stone)
        light(x,-4,z+2.4,60,.17,.2,white)
        box(x,y,z,3,3,5,stone)
        light(x,y,z+2.56,1.9,1.9,.2,gold)
        tower(-61,-217,10,23,style=3)
        if key=='cr400bf':
            # Taller night skyline behind the west-bank arcade.
            pinnacle(-104,-229,15,33,True)
            tower(91,-218,14,35,'#99cbff',0)
            tower(74,-227,11,23,style=1)
            tower(-114,-207,20,20,style=2)
        tower(-23,-222,11,22,style=1)
        # Clock tower over the riverside arcades.
        x=-40
        block(x,-175,9,10,-11,15,stone)
        for j in (6,7,14,15):
            box(x,j,-175,10,.45,11,white)
        light(x,10.65,-169.9,4.6,4.6,.31,'#ffe9ac')
        box(x+.55,10.65,-169.62,1.5,.38,.4,til)
        box(x,11.41,-169.6,.34,1.87,.42,til)
        for tick in range(12):
            a=tick*pi/6
            box(x+cos(a)*2,10.65+sin(a)*2,-169.62,.35,.35,.38,til)
        for s in (-1,1):
            block(x+s*3.66,-169.8,.71,.66,7,14,'#e0bf83')
            block(x+s*3.67,-169.41,.24,.21,7,14,gold,1)
            box(x+s*3.67,15.45,-170,1,1,1,white)
        for j in range(9):
            box(x,15.72+j,-175,9-j,1,10-j,'#406673')
        block(x,-175,.31,.31,24,27,gold,1)
        for s in (-1,1):
            for j in range(7):
                xx=x+s*(7.38+5.56*j)
                box(xx,-4,-175,5.56,14,9,'#ac7562')
                for k in range(3):
                    box(xx,3.2+k,-175,5.56,1,10.6-2*k,til)
                box(xx,2.74,-169.94,5.56,.35,1.24,stone)
                block(xx-2.3,-170.1,.71,1.23,-10,2.65,stone)
                for k in range(3):
                    light(xx+.3,-7.6+3.5*k,-170.38,2.1,2,.38,gold)
    elif hub:
        # Rail-air interchange, deep two-storey glass curtain wall, layered
        # eaves, exposed lattice roof beams and a stepped control tower.
        x=-46
        block(x,-203,5.5,6,-11,18,steel)
        block(x,-199.95,2.5,.22,4,18,til)
        for j in range(4):
            box(x,18+j,-203,7+j*2,1,7+j*2,'#babfc9')
        box(x,22.7,-203,13.5,2.6,13.5,'#214365')
        for k in range(-3,4):
            box(x+k*1.8,23,-196.18,.22,2.8,.32,steel)
            light(x+k*1.8+.62,22.6,-196.21,.8,.6,.25,gold)
        box(x,24.23,-203,15,.7,15,white)
        light(x,24.6,-203,15.06,.2,15.06,ice)
        for dx in (-4,-2,1,5):
            block(x+dx,-203,.2,.2,24.5,28+dx%3,stone)
            spot(x+dx,28+dx%3,-203)
        for j in range(-26,27):
            x=j*4.5
            e=abs(j%10-5)
            y=6+.49*e
            block(x,-176,4.5,30,-11,y-1.4,'#34506a')
            for k in (0,1):
                yy=-7.35+6*k
                light(x,yy,-160.84,4.22,4.6,.34,pick([gold,'#d4b180','#9eabbe','#eda463']))
                box(x,yy+.1,-160.46,4.53,.33,.45,shade)
                box(x,yy,-160.45,.27,4.84,.51,steel)
            block(x-2.25,-160.4,.47,.89,-11,y-.7,steel)
            box(x,-4.53,-162,4.5,.62,10,steel)
            box(x,y-1,-176,4.5,.5,38,shade)
            light(x,y-1,-156.89,4.5,.28,.32,gold)
            box(x,y,-176,4.5,.9,43,steel)
            light(x,y,-154.41,4.5,.36,.35,ice)
            if j%3==0:
                spot(x,y+.63,-156)
        for x in (-80,-24,46,85):
            for s in (-1,1):
                block(x+2.7*s,-166,1,1,4,13,white)
                for j in range(5):
                    box(x+s*(2.7+j*.49),12.5-j*.74,-166,1,.93,.85,steel)
            box(x,13.35,-166,9.45,.55,6.67,steel)
            light(x,13.25,-162.62,9.52,.19,.29,ice)
        # Distinctive sloped roof datum of the urban offices behind the hall.
        for xx in (-78,22,50,77):
            z=-212
            w=18
            h=rng.randint(12,19)
            block(xx,z,w,12,-11,h,'#43496a')
            for j in range(6):
                box(xx,h-1-j*2,z,w+.38,.52,12.36,'#7781a7')
                light(xx,h-.54-j*2,z+6.04,w*.88,.44,.17,pick([gold,ice,steel]))
            for j in range(4):
                block(xx+j*4.5-6.75,z,4.5,12,h,h+.45+j*.73,steel)
                light(xx+j*4.5-6.75,h+.42+j*.73,z+6.1,4.5,.24,.25,ice)
    # Low-rise waterside commercial blocks. Adjacent roof heights change
    # independently of the skyline, leaving each landmark a clear silhouette.
    if not hub:
        for i in range(-9,10):
            x=i*13.4
            if shenzhen and abs(x)<73:continue
            if pearl and abs(x+33)<15:continue
            if hz and (abs(x+39)<20 or abs(x-43)<30):continue
            if tj and -86<x<68:continue
            z=-174+rng.uniform(-1,1)
            h=rng.randint(3,8)
            wall=pick(['#92716a','#9d786e','#c69274']) if pearl or tj else pick(glass)
            span=12.4
            block(x,z,span,8,-11,h,wall)
            box(x,h,z,span+.45,.65,8.52,stone)
            box(x,h+.37,z,span+.7,.21,8.7,gold,1)
            box(x,h+1.08,z,7.8,1.32,5.1,shade)
            front=z+4.05
            if pearl or tj:
                for j in range(5):
                    block(x-5.95+j*2.97,front+.25,.6,.76,-9,h-.2,stone)
                for j in range(4):
                    for k in range(1+(h+4)//3):
                        block(x-4.5+j*3,front,1.57,.23,h-3-3*k,h-1.14-3*k,pick([gold,til,white]),1)
                box(x,h-3.78,front,span+.3,.51,1.15,stone)
                if i%2==0:
                    for j in range(4):
                        box(x,h+1.87+j*.65,z,8-j*1.45,.66,6-j,til)
            else:
                for j in range(1+(h+4)//2):
                    box(x,h-1.25-2*j,front,span-.67,.69,.27,shade)
                    light(x+rng.uniform(-2.5,2.5),h-1.25-2*j,front+.17,6,.54,.28,pick([ice,gold,white]))
                for j in range(6):
                    block(x-5+j*2,front+.23,.32,.43,-7,h,steel)
