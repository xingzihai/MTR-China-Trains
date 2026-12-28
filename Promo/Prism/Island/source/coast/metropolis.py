"""Miniature island city sets, articulated from independent solid blocks.
Buildings' relative positions and heights are compressed to share a trackside view.
Left-bank towers inspired by https://khh.travel/zh-tw/attractions/detail/11/
"""
from math import ceil, floor, sin, cos, pi

def build(b,key,rng):
    assert key in ('emu800','emu3000','tw700t')
    port=key=='emu800'
    taipei=key=='emu3000'
    pond=key=='tw700t'
    pick=rng.choice
    orange='#e49133'; yellow='#ffcf77'; ice='#aadeff'; warm='#ffeabd'
    red='#cf3c26'; bronze='#b27a29'; dark='#29384b'; ink='#1a2436'; tin='#8997ac'
    leaf=['#3a6950','#4a7644','#416343','#297261','#618544']
    glass=['#647b89','#4e6b7c','#7c8ea2','#8598a9','#627b97','#81a2aa']
    twil=['#363b58','#373b53','#3b4d66','#5b5766','#52566c']
    def lamp(x,y,z,w,h,d,c=warm):
        b(x,y,z,w,h,d,c,1)
    def col(x,z,y0,y1,w,d,c):
        b(x,(y0+y1)*.5,z,w,y1-y0,d,c)
    def beam(a,c,t,hue,step=.39):
        # Resolution independent stepped beams for trusses and ropes.
        dx,dy,dz=(c[k]-a[k] for k in range(3))
        n=max(1,ceil(max(abs(dx),abs(dy),abs(dz))/step))
        for i in range(n):
            u=(i+.5)/n
            b(a[0]+dx*u,a[1]+dy*u,a[2]+dz*u,abs(dx)/n+t,abs(dy)/n+t,abs(dz)/n+t,hue)
    def palm(x,z,y,h):
        col(x,z,y,y+h,.33,.33,'#71492f')
        for i in range(6):
            b(x,y+i*h/6+.4,z,.39,.14,.39,'#976f47')
        for i in range(6):
            a=pi*i/3+1.21
            for j in range(3):
                scale=.88*j+.47
                b(x+scale*sin(a),y+h+(.28,.25,-.36)[j],z+scale*cos(a),1.1,.6,1.1,leaf[(i+j)%5])
        b(x,y+h+.62,z,1.16,.87,1.44,'#6a913c')
    def tree(x,z,y,h):
        col(x,z,y,y+h*.71,.54,.51,'#493b3d')
        b(x,y+h*.54,z,h*.66,h*.4,h*.71,leaf[0])
        b(x,y+h*.78,z,h*.52,h*.38,h*.59,pick(leaf))
        b(x+h*.25,y+h*.71,z+.64,h*.32,h*.39,h*.34,pick(leaf))
    def tower(x,z,w,h,c,facade,style):
        y=-9.8
        d=w*.83
        col(x,z,y,h,w,d,c)
        b(x,h,z,w+.31,.46,d+.32,facade)
        b(x+w*.13,h+.55,z,w*.45,.75,d*.64,c)
        f=z+d*.5
        for side in (-1,1):
            col(x+side*w*.46,f,h-.82*(h-y),h,.47,.44,facade)
        if style%3==0:
            col(x+w*.2,z,h+.5,h+2.53,.19,.21,dark)
            lamp(x+w*.2,h+2.54,z,.31,.31,.31,'#ff4444')
        for j in range(int((h-y-1.1)/1.85)):
            yy=h-1.18-j*1.85
            b(x,yy,f+.02,w*.86,.81,.16,ink if port else '#395467')
            if style%2:
                b(x,yy+.54,f+.08,w*.92,.16,.61,facade)
            if (j+style)%4==0:
                b(x,yy+.12,z,w+.19,.36,d+.12,facade)
            else:
                row=pick([ice,yellow,warm,'#fa8763']) if port else pick(['#b0c6cc','#86b2ba','#afcad0'])
                for k in rng.sample(range(4),2):
                    b(x+(k-1.5)*w*.21,yy,f+.15,w*.17,.65,.14,row,1 if port else 0)
        if not style%2:
            for j in [-1,0,1]:
                col(x+j*w*.21,f+.28,y,h,.18,.13,facade)
    # Cut mountains behind port lights or the lakeside canopy.
    if not taipei:
        for band in range(2):
            for j in range(-28,29):
                x=j*4.46
                z=-252+band*26+rng.randrange(-2,3)
                h=round(9.5-6*band+6.5*sin(j*.25+band*2.1)+5.4*cos(.12*j+.36*band)+1.7*cos(j*.8)+rng.uniform(-1,1))
                h=max(-6,h)
                if port:h=h+3
                colors=(['#454863','#343f59'] if port else ['#58847c','#54815b'])
                col(x,z,-10,h,4.48,24,colors[band])
                b(x,h+.4,z,4.51,.89,24.1,('#48526a' if port else pick(leaf)))
                # Projecting rock ribs, ledges and edge trees break up each ridgeline.
                if band and j%2==0:tree(x,z+9,h,2.7)
                for step in range(3):
                    xx=x+1.495*(step-1)
                    ht=max(-8.5,h-(1.1+step*1.16+1.95*sin(j*1.44+step)**2))
                    zc=z+12.4+1.2*sin(j*1.6+step)
                    hue=(['#484964','#434d65','#524967'] if port else ['#538267','#598860','#638761'])[step]
                    col(xx,zc,-10,ht,1.54,5.1,hue)
                    b(xx,ht+.28,zc,1.58,.71,5.22,'#51566f' if port else '#739449')
                if h>5.5 and j%2:
                    # A per-tree RNG would shift distant building placements. Fixed variations here.
                    tx=x-1.03
                    for m in range(2):
                        b(tx+m*1.59,h+1.39,z+8.1,2.05,1.68,2.46,'#374158' if port else '#37623f')
                        b(tx+m*1.59,h+2.26,z+8.36,1.56,1.16,1.89,'#4c5772' if port else '#54803c')
    # Far back mixed-age office facades.
    for i in range(-12,13):
        x=i*10+rng.uniform(-1.1,1.1); z=-206+rng.randrange(-5,6)
        if taipei:
            ht=pick([8,11,12,14,16,19,22,23,26])
            if -83<x<-33:ht=6+abs(x+55)*.14
        elif port:
            ht=rng.uniform(0,7)
        else:
            ht=rng.uniform(-3,5)
        tower(x,z,rng.uniform(7.1,10.9),ht,pick(twil if port else glass),pick(twil if port else ['#a4abae','#bcc5c5','#c9c1a9']),i)
    if port:
        b(0,-9.85,-215,256,.88,82,'#55535e')
        for m in range(-14,15):
            xx=m*8.42
            if abs(xx+44)<8 or abs(xx-24)<9:continue
            zz=-183+(m%3)*3
            top=1.6+6.55*sin(.53*m+.25)**2
            col(xx,zz,-10,top,7.18,6.76,['#786977','#5e596c','#8a736b'][m%3])
            b(xx,top,zz,7.46,.38,7.23,tin)
            b(xx+1.67,top+.64,zz,2.43,1.11,1.85,dark)
            for j in range(5):
                b(xx,top-j*1.69-.97,zz+3.47,6.51,.93,.23,ink)
                b(xx+1.81*sin(j+m),top-j*1.69-.92,zz+3.64,1.53,.59,.18,warm if j%2 else yellow,1)
                b(xx,top-j*1.69-.35,zz+3.61,7.23,.22,.83,'#8f817b')
        # Tall, double-portal ship-to-shore gantries against a peach sunrise.
        def gantry(x,z,scale):
            def p(u,v,w):
                return x+u*scale,-6+v*scale,z+w*scale
            def bx(u,v,w,d,h,l,c):
                b(*p(u,v,w),d*scale,h*scale,l*scale,c)
            def cable(u,v,w,s,t,r,hue,tick):
                beam(p(u,v,w),p(s,t,r),tick*scale,hue,.58*scale)
            for side in (-1,1):
                q=side*3.25
                bx(q,8.45,0,1.12,16.9,3.87,orange)
                bx(q,.88,0,3.26,1.51,4.51,ink)
                bx(q,1.71,0,3.81,.56,4.67,orange)
                bx(q,9.34,0,1.32,.54,4.03,'#eaceac')
                bx(q,13.23,2.02,.6,7,.17,'#febe5b')
                for j in range(14):
                    bx(q,1.96+.89*j,2.19,.72,.13,.25,bronze)
                lamp(*p(q,18.14,2.15),.53,.42,.54)
            bx(0,5.1,0,7,.91,3.15,orange)
            cable(-3,8,1.12,3,16,1.12,bronze,.38)
            cable(3,8,1.02,-3,16,1.02,bronze,.42)
            bx(-3.6,17,0,30.7,1.16,3.05,'#d97732')
            bx(-3.6,17.64,0,30.95,.21,3.18,'#ffd676')
            bx(-3.6,18.44,1.47,30.74,.12,.12,bronze)
            for j in range(24):
                bx(-18.67+1.3*j,18.12,1.47,.14,.78,.14,bronze)
            bx(8.42,18.76,0,5.11,2.02,3.53,'#bcb5a6')
            bx(8.42,19.27,1.8,4.36,.56,.17,dark)
            bx(-7.18,15.2,0,2.62,2.62,3.36,orange)
            lamp(*p(-7.18,15.51,1.73),1.94*scale,.79*scale,.16,'#a7ecec')
            bx(1.8,22.1,0,1.22,9.54,2.73,orange)
            for u in [-18.56,-10.6,10.7]:
                cable(u,17.65,.58,1.7,26.84,.58,dark,.155)
            lamp(*p(1.8,27.15,0),.48,.49,.48,'#ff4c38')
            for u in [-14.35,-11.91]:
                bx(u,12.47,0,.13,8.04,.14,dark)
            bx(-13.15,8.55,0,3.82,.47,1.03,bronze)
            bx(-13.15,7.42,0,3.45,1.8,1.6,'#ac432e')
        col(0,-161,-10,-6,258,32,'#434960')
        b(0,-6.1,-161,258,.39,32.9,tin)
        for i in range(-22,23):
            x=i*5.78
            b(x,-8.2,-144.9,.89,3.51,1.21,dark)
            lamp(x,-6,-144.12,.62,.39,.19,'#ffa654')
        gantry(-41,-155,.98)
        gantry(24,-163,1.22)
        gantry(62,-152,.89)
        for i in range(-16,17):
            x=i*7.4
            if min(abs(x-px) for px in [-44,24,62])<7.8:continue
            for j in range(rng.randrange(1,5)):
                c=pick(['#af4445','#cc5832','#2a7181','#c2c8c4','#8b9551'])
                b(x,-4.92+2.19*j,-153,7.2,2.16,3.09,c)
                for k in range(6):
                    b(x+(k-2.5)*1.14,-4.92+j*2.19,-151.41,.11,1.91,.18,dark)
        # Hull, observation bridge, radar, anchor, navigation lights and lifeboats.
        x=-40; z=-124
        b(x,-9.32,z,30,1.87,7.36,'#811d2a')
        for j in range(5):b(x+.26*j,-8.55+.44*j,z,30+j*.73,.45,7.62,'#173045')
        b(x+1,-6.27,z,33.21,.42,7.88,'#e9b15c')
        b(x-2,-5.23,z,23,1.91,6.43,'#e9d9bd')
        for j in range(16):b(x-12.65+j*1.42,-5.16,z+3.23,.76,.81,.14,ink)
        for j in range(3):
            b(x-6+j,-3.91+1.4*j,z,12-j*2,1.48,5.31,'#efdcc7')
            b(x-6+j,-3.72+1.4*j,z+2.71,11.5-j*2,.69,.18,ink)
            for k in range(4):lamp(x-10+j*2+k*1.3,-3.72+1.4*j,z+2.83,.61,.48,.16)
        b(x-3,-.31,z,10,.37,6.91,'#d9e4d8')
        b(x-4,1.56,z,.24,3.82,.32,tin)
        b(x-4,2.16,z,4.78,.18,.26,ice)
        lamp(x-4,3.66,z,.39,.39,.39,'#ff5025')
        b(x-10,-2.14,z,2.11,4.82,3.51,'#d76532')
        b(x-10,.28,z,2.14,.64,3.62,ink)
        for j in range(6):b(x-11+j*2.36,-4.92,z+3.54,1.96,.64,.87,orange)
    if taipei:
        # Eight stacked flared sections, intermediate saddles and a separate spire.
        x=-47.9;z=-172
        col(x,z,-10,-.85,6.55,6.46,'#467878')
        for j in range(8):
            y=-1.35+j*2.85
            for k in range(5):
                width=5.73+.31*k
                b(x,y+.24+.48*k,z,width,.501,width*.94,'#317472' if k%2 else '#276761')
                b(x,y+.47+.48*k,z,width+.09,.12,width*.94+.11,'#73aaa0')
                for side in (-1,1):
                    b(x+side*width*.44,y+.24+.48*k,z+width*.47,.17,.5,.18,'#a3cfc5')
                    b(x+side*.71,y+.24+.48*k,z+width*.47,.11,.46,.16,'#85aea4')
            b(x,y+2.46,z,7.42,.21,6.98,'#215344')
            b(x,y+2.68,z,5.44,.42,5.48,'#254850')
            for side in (-1,1):
                b(x+3.35*side,y+2.42,z+3.3,.37,.56,.32,'#c5d0a8')
        for j in range(6):
            d=4.15-.49*j
            b(x,21.68+.58*j,z,d,.61,d,'#538776')
            b(x,21.94+.58*j,z,d+.15,.12,d+.15,'#a2c5b7')
        col(x,z,24.9,28.6,.41,.41,'#adb3ae')
        lamp(x,28.63,z,.34,.38,.34,'#ff542c')
        for q in [-1,1]:
            col(x+q*3.53,z,-8.34,-.31,.43,5.76,'#b6bca7')
        for i,(xx,h,w) in enumerate([(-100,15,11),(-84,13,12),(-67,7,9),(-29,8,12),(-14,18,9),(8,22,16),(25,15,10),(43,28,14),(68,17,15),(89,21,14)]):
            tower(xx,-152+rng.randrange(-6,5),w,h,pick(glass),'#bbb8b0',i)
        for i in range(-17,18):
            x=i*7.4
            y=pick([-1.,2.,3.,4.,6.])
            col(x,-139,-10,y,7.2,7.61,'#bfaa8f')
            for j in range(int(y+9)//2):
                b(x,y-1-j*2,-135.12,6.71,1.22,.21,'#4a6574')
                b(x,y-.29-j*2,-134.93,7.47,.31,.91,'#d8cbb2')
            b(x+1.43,y+.64,-138,2.43,1.84,2.1,'#a8a6a1')
            b(x+1.43,y+1.57,-138,2.62,.23,2.38,'#727683')
            tree(x,-131,-8,rng.uniform(6,10))
        b(0,-9,-157,260,2.62,105,'#507352')
        b(0,-2.6,-118,255,1.38,9.63,'#596273')
        b(0,-1.94,-113.23,255,.66,.79,'#dae1e6')
        b(0,-2.78,-113.23,255,.2,.62,'#e1b258')
        for i in range(-8,9):
            x=i*14
            col(x,-118,-9,-3.11,1.51,2.64,'#79838c')
            b(x,-3.61,-118,2.36,.98,7.45,tin)
            b(x,-.12,-113.31,.15,3.6,.13,dark)
            lamp(x,1.69,-113.31,.79,.15,.25)
            b(x+3,-1.34,-116,3.65,1.09,1.77,pick([yellow,'#b54e46','#d3dddb']))
            b(x+3,-.54,-116,2.13,.69,1.72,'#354959')
            tree(x+5,-108,-7.71,rng.uniform(5,7))
    if pond:
        # Lotus Pond composition. Two seven-storey pavilions on separate plinths.
        # Leave clearance for the speed ramp and film's upper corner signatures.
        prior=b
        def b(x,y,z,w,h,d,c,lit=0):
            prior(x+6.5,-10+(y+10)*.9,z,w,h*.9,d,c,lit)
        vermilion='#bd3021'; festoon='#762330'; cream='#fff0c3'; tile='#d55b23'
        border='#ffc965'; jade='#168273'; deep='#143c45'
        def octagon(x,y,z,w,h,c):
            # Three overlapping strips with inset diagonals and no coplanar tops.
            b(x,y,z,w,h,w*.47,c)
            b(x,y,z,w*.805,h+.008,w*.81,c)
            b(x,y,z,w*.46,h+.016,w,c)
        for side in (-1,1):
            x=-47.1+side*7.45;z=-156
            octagon(x,-8.84,z,12.13,2.8,'#77654c')
            octagon(x,-7.41,z,12.41,.56,cream)
            for j in range(7):
                y=-7.07+3.66*j
                w=7.76-.18*j
                octagon(x,y+1.16,z,w,2.63,'#e59c35')
                octagon(x,y+.21,z,w+1.53,.36,cream)
                octagon(x,y+2.28,z,w+1.28,.43,festoon)
                for slot in range(-2,3):
                    dz=w*.5 if abs(slot)<2 else w*.405
                    b(x+1.28*slot,y+1.22,z+dz+.05,.78,1.48,.14,deep)
                    b(x+1.28*slot,y+1.21,z+dz+.16,.24,1.58,.19,'#364757')
                    b(x+1.28*slot,y+2.07,z+dz+.1,.96,.26,.17,tile)
                for q in (-1,1):
                    for dx,dz in [(.21,.51),(.41,.39),(.5,.211)]:
                        b(x+q*dx*w,y+1.28,z+dz*w,.38,2.39,.41,vermilion)
                        b(x+q*dx*w,y+2.02,z+dz*w,.54,.32,.54,border)
                    b(x+q*w*.39,y+1.13,z+.487*w,.42,.79,.44,'#f95226')
                    lamp(x+q*w*.39,y+1.61,z+.487*w,.28,.17,.28,border)
                # Slatted painted gallery and pronounced turning ends of tiled eaves.
                for k in range(-4,5):
                    dz=(w+1.3)*(.5 if abs(k)<3 else .41)
                    b(x+k*.83,y+.73,z+dz,.16,.99,.18,vermilion)
                for q in (-1,1):b(x+q*2.99,y+.94,z+(w+1.3)*.41,2.03,.19,.21,vermilion)
                b(x,y+.99,z+(.5*w+.67),4.41,.21,.25,vermilion)
                octagon(x,y+2.55,z,w+3.46,.22,jade)
                octagon(x,y+2.75,z,w+3.92,.26,border)
                for k in range(3):
                    octagon(x,y+2.97+.22*k,z,w+3.46-1.61*k,.25,tile if k%2==0 else '#f6862e')
                for q in (-1,1):
                    for a in range(3):
                        b(x+q*(w*.5+1.5+.43*a),y+2.88+.28*a,z+1.15,.76,.28,2.15,border)
                    b(x+q*(w*.5+2.36),y+3.55,z+.89,.38,.72,1.46,tile)
            for k in range(5):
                octagon(x,18.42+k*.47,z,6.34-k*1.14,.54,tile if k<4 else '#e29f27')
            col(x,z,20.36,23.55,.35,.35,bronze)
            for i in range(4):
                octagon(x,20.49+.67*i,z,1.83-.37*i,.38,border)
            lamp(x,23.73,z,.53,.63,.53,yellow)
            # Each tower terminates at a stylised coloured guardian portal.
            jx=x+.21; jz=z+7.12
            skin='#bb411e' if side<0 else '#efa539'
            face='#f7982d' if side<0 else '#ffd789'
            b(jx,-6.73,jz,5.62,5.06,6.44,skin)
            b(jx,-5.04,jz+1.94,6.17,2.87,2.85,face)
            b(jx,-7.21,jz+3.23,4.68,3.42,.61,festoon)
            b(jx,-7.2,jz+3.62,3.95,2.67,.32,ink)
            b(jx,-5.74,jz+3.86,4.16,.83,1.02,cream)
            b(jx,-5.59,jz+4.36,1.41,.73,.42,skin if side<0 else dark)
            for q in (-1,1):
                b(jx+q*1.62,-6.27,jz+3.94,.45,1.04,.66,cream)
                b(jx+q*1.74,-4.72,jz+3.41,1.23,1.14,.66,cream)
                b(jx+q*1.56,-4.73,jz+3.83,.45,.67,.36,ink)
                b(jx+q*1.98,-4.04,jz+3.61,1.66,.39,.53,ink)
                b(jx+q*2.32,-3.54,jz+1.31,.84,1.31,1.41,skin)
                if side<0:
                    b(jx+q*2.51,-2.96,jz+.34,.46,1.98,1.11,border)
                    b(jx+q*2.74,-2.26,jz-.19,.32,1.28,1.23,cream)
                    for i in range(4):
                        b(jx+q*(3.11+i*.4),-5+i*.28,jz+2.31,.64,.53,1.28,jade)
                else:
                    for i in range(3):
                        b(jx+q*3.09,-4.51-.69*i,jz+3.31,.62,.38,.41,dark)
        # Long angled approach and central turnaround. The rear of the walk meets both mouths.
        b(-47,-8.66,-144,24,.85,4.57,'#d2b88e')
        for x in [-54.55,-39.65]:
            b(x,-8.88,-146.42,4.77,1.56,4.85,'#d6ba92')
            b(x,-9.51,-144.21,1.65,1.33,2.61,'#987345')
        for segment in range(9):
            x=-50-segment*2.8
            z=-137+segment*4.07
            shift=(1 if (segment//2)%2==0 else -1)*2.76
            b(x+shift,-9.44,z,2.4,1.31,1.78,'#84533b')
            b(x+shift,-8.63,z,9.81,1.42,4.09,'#dbc8a6')
            for q in (-1,1):
                xx=x+shift+q*4.83
                b(xx,-8.22,z,.27,2.81,.31,cream)
                b(xx,-7.62,z,.22,.19,4.13,red)
                b(xx,-7.04,z,.22,.21,4.23,red)
        # The opposite promenade against layered hills.
        for j in range(-10,11):
            xx=11.58*j
            zz=-195+3*sin(.87*j)
            wt=8.7
            ht=2.1+6.1*cos(.74*j)**2
            hue=['#b9b5a7','#cda682','#cccebf','#b5917a'][j%4]
            col(xx,zz,-9.92,ht,wt,6.1,hue)
            b(xx,ht+.08,zz,wt+.49,.43,6.68,cream)
            b(xx+1.84,ht+.66,zz,2.83,1.46,2.44,hue)
            b(xx+1.84,ht+1.33,zz,3.01,.21,2.72,tin)
            for l in range(5):
                b(xx,ht-.84-1.61*l,zz+3.11,wt-.63,.85,.23,'#5a7376')
                b(xx,ht-.29-1.61*l,zz+3.28,wt+.24,.25,.72,cream)
            for m in [-1,0,1]:
                col(xx+m*2.04,zz+3.46,-7.92,ht,.28,.35,hue)
                b(xx+m*2.04-.62,ht-1.41,zz+3.68,.81,.61,.53,'#b5b4a8')
        b(0,-8.47,-189,256,3.86,19,'#486445')
        b(0,-9.75,-212,255,.87,42,'#4c6652')
        b(0,-6.49,-181,256,.51,4.28,'#8f9162')
        for i in range(-32,33):
            x=i*3.9
            tree(x,-185,-6.4,rng.uniform(3.5,7.5))
            if not i%3:palm(x,-181,-6.4,rng.uniform(5.6,8.4))
        for i in range(16):
            x=8+7.6*i
            z=-125-3*cos(.36*i)
            b(x,-8.82,z,7.8,3.15,24,'#447442')
            if not i%2:palm(x,z+6,-7.21,rng.uniform(5.4,10.8))
            tree(x-1.4,z-2,-7.26,4.84)
