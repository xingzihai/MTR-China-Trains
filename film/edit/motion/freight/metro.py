"""Original architectural miniatures. Sizes and skyline edited for 24-frame inserts.
Coordinates are in the renderer's axes, with one unit about 40 px at screen centre.
"""
from math import sin,cos,pi,ceil
from random import Random

def build(g,k):
    b=g.box
    rnd=Random(k)
    choose=rnd.choice
    # Stepped trusses: adjacent voxels meet at their flanks.
    def beam(p,q,s,col,e=0):
        n=max(1,ceil(max(abs(j-i) for i,j in zip(p,q))/s))
        for i in range(n+1):
            a=i/n
            x,y,z=(l*(1-a)+r*a-.51*s for l,r in zip(p,q))
            b(x,y,z,s*1.02,s*1.02,s*1.02,col,e)
    def shrub(x,y,z,h):
        b(x-.12,y,z,.24,h*.76,.25,0x674c42)
        for i in range(4):
            for j in range(6-i):
                a=2*pi*(j+.35*i)/(6-i)
                r=h*(.32-.078*i)
                w=round((.24+rnd.random()*.13)*h*8)/8
                b(x+round(8*r*sin(a))/8-w/2,y+h*(.32+i*.141)+choose([0,.125]),z+round(8*r*cos(a))/8-w/2,w,.30*h,w,
                  choose(((0x153044,0x263843),(0x174942,0x2a5443),(0x38725a,0x457855),(0x81935a,0x679557))[i]))
    def skyline(glow):
        b(-10,-.2,11.5,64,.5,9,0x292e4d)
        b(-10,.3,11.45,64,.071,.14,0xeaa584,.54)
        for j in range(25):
            x=-6+j*2.15
            h=choose((2.5,4,4,5,7,5.5))+(2.5 if 5<j<12 else 0)
            z=rnd.randrange(14,18)
            color=choose((0x384166,0x3c4a72,0x333356,0x1e2d4d))
            b(x,0,z,1.86,h,1.25,color)
            b(x+.24,h,z+.23,1.18,.38,.82,0x2f3452)
            b(x,h-.1,z-.035,1.88,.135,1.34,choose(glow),.58)
            if j%3==0:
                b(x+.21,.36,z-.07,.072,h-.46,.18,glow[1],.62)
                b(x+1.59,.36,z-.07,.072,h-.46,.18,glow[1],.62)
                b(x+.53,h+.38,z+.5,.06,.78,.082,glow[0],.19)
            elif j%3==1:
                for fr in range(1,int(h/.44)-1):
                    b(x,fr*.44+.27,z-.04,1.88,.058,1.34,0x565271,.21)
            for f in range(int(h/.44)-1):
                for i in range(4):
                    if rnd.random()<.38:
                        b(x+.15+i*.425,.36+f*.44,z-.035,.28,.15,.06,choose(glow),.49)
    def lamps(start,stop,step,y,z,h=2.55):
        for x in range(start,stop,step):
            b(x-.12,y,z-.05,.25,.43,.23,0x5a6387)
            b(x-.05,y,z,.11,h,.14,0x263452)
            b(x-.47,y+h-.04,z,.94,.115,.15,0x393352)
            for dx in (-.47,.16):
                b(x+dx,y+h-.09,z-.02,.31,.083,.16,0xffdf9e,.99)
    def flight(x,y,z):
        # Swept wings, a navy fin and paired underslung nacelles.
        for i in range(34):
            hi=y+.125*int(i/5)
            r=(.14 if i<5 or i>=32 else .24 if i<8 or i>=30 else .32)
            b(x+i*.20,hi-r,z-r,.205,2*r,2*r,0xdbe3ee)
            b(x+i*.20,hi-r,z-r-.014,.21,.077,2*r,0x315384)
            if 7<i<30:
                b(x+i*.20,hi+.05,z-r-.023,.121,.088,.04,0x26324c)
        b(x+6.08,y+.8,z-.265,.36,.145,.3,0x193656)
        for i in range(8):
            b(x+.7-.114*i,y+i*.18,z-.08,.96-.038*i,.18,.18,0x253356)
            b(x+.7-.114*i,y+i*.18,z-.1,.15,.18,.2,0x34acd2)
        for j in (-1,1):
            for i in range(18):
                b(x+3.22-.136*i,y+.22+.043*i,z+j*i*.2-.1,1.43-.061*i,.14,.21,0xb4c4dc)
            b(x+3.23,y-.31,z+1.47*j-.21,.86,.4,.42,0x38699b)
            b(x+4.09,y-.26,z+1.47*j-.17,.03,.32,.34,0x121c28)
            b(x+.59,y+1.04,z+3.49*j,.19,.09,.16,0xff6546 if j<0 else 0x64ffaf,1)
    # Bay mullions, projecting floor ledges and reflected ceiling lights
    def glass(x,y,z,n,rows,warm):
        for j in range(n):
            xx=x+j*.8
            for i in range(rows):
                yy=y+.75*i
                if warm:
                    col=choose((0x614755,0x956052,0x824f4b,0x98675d,0xae7353))
                else:
                    col=choose((0x436885,0x426683,0x346080,0x647f9a,0x295072))
                b(xx,yy,z,.8,.75,.3,col,.19)
                if i%3==1:
                    b(xx+.085,yy+.49,z-.016,.6,.088,.08,0xffda92 if warm else 0xc3edef,.91)
                b(xx,yy+.66,z-.056,.8,.082,.13,0x202a40)
            b(xx,y,z-.12,.086,.75*rows,.19,0x313348)
            b(xx+.02,y,z-.155,.03,.75*rows,.041,0x98a3ac)
        b(x,y,z-.19,n*.8,.23,.6,0x596176)
    def canopy(cx,top,x0,x1,kind):
        # Three distinct roof profiles, all with stepped, bright leading edges.
        sz=kind=='sz11'
        dg=kind=='dg2'
        def roof(x):
            rad=abs(x-cx)
            if sz: v=top+1.55*cos((x-cx)*.365)
            elif dg: v=top+min(2.2,.033*rad**2)
            else: v=top+min(3.65,.155*rad**2)+.35*cos(rad*.58)
            return round(v*4)/4
        glass(x0,.3,5.4,int((x1-x0)/.8),int((top-(1.8 if sz else .25))/.75),not dg)
        for j in range(int((x1-x0)*4)):
            x=x0+.25*j
            h=roof(x)
            fr=1.7+round((.95*cos(.61*(x-cx)) if not dg else -.92*sin(.43*abs(x-cx)))*4)/4
            b(x,.28,6,.25,h-.28,3.2,0x272b43)
            if j%4==0: b(x,.33,4.94,.23,h-.46,.19,0x47394a if not dg else 0x2c546d)
            b(x,h-.78,fr+.22,.25,.66,6.5,0x604550 if not dg else 0x4d687f)
            b(x,h-.55,fr+.1,.25,.11,1,0xffd693 if not dg else 0xcae3ed,.77)
            b(x,h-.4,fr,.25,.37,7.7,0xa6b6ce if sz else 0xe3e6ed)
            b(x,h-.06,fr-.05,.25,.135,7.8,0xeaffff,.26)
            if sz:
                # Bao'an T3: alternating apertures in a cellular white vault.
                for row in range(5):
                    center=(j+3*(row%2))%6
                    rim=center in (0,5)
                    height=(.62 if rim else .26 if center in (1,4) else .112)
                    yy=h+row*.61
                    zz=fr+.35*row
                    b(x,yy,zz+.23,.25,.64,4.6,0x354568 if row>1 else 0x383452)
                    b(x,yy,zz,.25,height,.47,0xe2e6ed,.15)
                    if not rim:
                        b(x,yy+.62-height*.43,zz,.25,height*.43,.47,0xdfe3f4)
                        if row==0:b(x,yy+.31,zz+.09,.25,.091,.21,0xffcb76,.8)
                b(x,h+3.03,fr+1.4,.25,.18,5,0xe7edf9)
            elif not dg:
                for row in range(3):
                    b(x,h+.125*row,fr+.7*row+.4,.25,.128,6.38-row*.75,0xa4b6c9)
                    b(x,h+.125*row,fr+.7*row+.35,.25,.09,.12,0xfbfcff)
        for j in range(-2,4):
            xx=cx+j*(7 if not dg else 6)
            if xx < x0+.75 or xx>=x1-.75: continue
            b(xx-.325,.12,2.55,.65,1.6,1,0x9299aa)
            b(xx-.225,.12,2.48,.45,2.8,1.1,0xf1f2fa)
            for sign in (-1,1):
                for i in range(28):
                    t=i/28
                    u=xx+sign*.125*round(26*t*t)
                    h=1.62+t*(roof(u)-1.84)
                    b(u-.24,h-.42,2.6,.47,.76,1.1,0xd6dbe5)
                    b(u-.12,h-.38,2.54,.23,.54,.17,0xf8f1dc,.2)
                    if i%2==0:
                        b(u-.18,h-.26,3.7,.38,.38,1.3,0x818498)
        b(x0,.07,1.3,x1-x0,.25,5.7,0x96a4b6)
        b(x0,.3,1.43,x1-x0,.07,1.25,0xffecae,.71)
        for x in range(-5,19):
            if (x+4)%4!=0:shrub(x,.25,.6,choose((1.36,1.87,2.27)))
        lamps(-4,21,6,.18,.85,2.87)
        if dg or sz:
            # Terminal forecourt palms.
            for x in ((.3,9.38,17) if dg else (1,12)):
                y=3.95 if dg else 4.76
                b(x-.124,.2,-.3,.248,y,.21,0x745047)
                for n in range(8):
                    a=pi*n*.25
                    for i in range(7):
                        p=i*.22
                        b(x-.22+p*cos(a),y+p-.76*p*p,-.35+p*sin(a),.445,.213,.365,choose((0x2e6448,0x46784a,0x607b4c)))
    if k=='sz11':
        canopy(3.9,6.72,-8,25,k)
        flight(23.68,11.84,9)
    elif k=='cd18':
        canopy(6.15,6.89,-6,25,k)
        # Fan of thin ribs under each phoenix wing.
        for j in (-1,1):
            for i in range(7):
                beam((6.13,1.45,3.9),(6.13+j*(3.3+i*.65),min(9.6,7.57+.44*i),4.6),.155,0x977668)
        flight(17,11.35,11)
    elif k=='dg2':
        canopy(4.13,8.11,-6,25,k)
        # Individually modelled rooftop letters on a silver frame.
        glyph=[
        ['.....#.......','.....#####...','.....#.......','..##########.','..#..#.....#.','..#.########.','..#..#.......','..#..######..','..#..........','..#..#..##...','..#..#...#...','.#..#....#..#','.#.#.....####'],
        ['..#..........','...#..######.','...........#.','.#.........#.','.#.........#.','.#.........#.','.#.........#.','.#.........#.','.#.........#.','.#.........#.','.#.........#.','.#.........#.','.#.......###.'],
        ['..#.....#....','...#....#....','######..#....','........#####','.#..#...#....','.#..#...#....','.#..#...#....','...#..######.','...#..#....#.','...#..#....#.','...##.#....#.','###...######.','......#....#.']]
        for j,G in enumerate(glyph):
            x=1.56+j*1.87
            b(x+.6,8.21,2.35,.14,1.54,.31,0x625868)
            for i,row in enumerate(G):
                for p,c in enumerate(row):
                    if c=='#':
                        b(x+.125*p,8.61+(12-i)*.125,2.08,.126,.126,.27,0xd61926,.45)

    elif k=='hz19':
        # Pengbu double deck: an amber continuous haunched steel truss.
        skyline((0xffc996,0x9dbcfe,0xbab3f9))
        b(-8,-.47,-1.42,61,.35,14,0x48527a)
        for _ in range(200):
            b(rnd.uniform(-4,14),-.111,rnd.uniform(-1,12),rnd.random()+.1,.018,.11,choose((0xdb87a0,0xedb57e,0x7f91aa)),.34)
        for x in (-12.25,3.75,19.75,35.75):
            b(x-1.24,-.13,1.95,2.48,.82,5.1,0x57637c)
            b(x-.84,.69,2.25,1.68,1.76,4.45,0xcdad94)
            b(x-.56,.69,2.19,1.12,1.83,4.5,0xb07757)
            for n in range(3):
                b(x-.98-n*.14,1.83+n*.25,2-n*.13,1.96+.28*n,.25,4.79+.26*n,0xf1bc86)
            for z in (2.25,5.75):
                def upper(u):
                    return round((5.71+4.25*((u-8)/8)**2)*8)/8
                b(x,2.5,z,16,.45,.38,0xd3683c)
                b(x,5.19,z,16,.42,.38,0xe17943)
                for j in range(8):
                    h0,h1=upper(j*2),upper(j*2+2)
                    beam((x+j*2,h0,z),(x+j*2+2,h1,z),.31,0xf18c45)
                    beam((x+j*2,h0+.21,z-.09),(x+j*2+2,h1+.21,z-.09),.129,0xffbd6f,.84)
                    b(x+j*2-.094,2.66,z-.13,.188,h0-2.55,.26,0xce734a)
                    for s in (-1,1):
                        beam((x+j*2+1+s,5.3,z),(x+j*2+1,2.77,z),.189,0xf5ac63)
                        if h0>6.3 or h1>6.3:
                            beam((x+j*2+1+s,upper(2*j+1+s),z),(x+j*2+1,5.38,z),.176,0xde774f)
                    for yy in (5.23,h0,2.65):
                        b(x+j*2-.2,yy-.15,z-.2,.4,.3,.33,0xbd5634)
                        b(x+j*2-.1,yy-.064,z-.221,.2,.128,.2,0xffce7d,.83)
            for y in (2.43,5.1):
                b(x,y,1.79,16,.29,4.93,0x995347)
                b(x,y+.18,1.735,16,.105,5.12,0xffc375,.8)
                b(x,y+.29,1.88,16,.125,4.75,0x404765)
                b(x,y+.71,1.88,16,.063,.125,0xf5b273)
                for j in range(32):b(x+j*.5,y+.39,1.88,.06,.36,.083,0xebae79)
        lamps(-5,37,6,5.43,3.56,1.82)
    elif k=='gz3':
        skyline((0xffcc9c,0xb189ea,0xa1eeff))
        # Twist a pair of circular rings and connect along the ruled surface.
        # Luminous cross-bands and separate helical ribs give the waist its silhouette.
        x,z=4.42,4.06
        b(-8,-.5,-1,53,.57,10,0x263470)
        for j in range(135):
            b(choose((1,4,5,6,8))+rnd.uniform(-1,1),.08,rnd.uniform(-.8,7),rnd.random(),.048,.16,choose((0xfc839f,0x607de2,0xdf4eb6)),.56)
        b(x-2.4,.06,z-2.35,4.8,.37,4.7,0x373c66)
        b(x-2.18,.42,z-2.18,4.36,.18,4.36,0xf281c7,.82)
        b(x-.52,.6,z-.44,1.04,11.81,.88,0x222545)
        palette=[0xff568a,0xff7f45,0xffc75b,0x5ed995,0x27cbeb,0x417afb,0x8159fb,0xf271ff]
        for j in range(112):
            t=j/111
            y=.62+11.46*t
            C=palette[min(7,8*j//112)]
            for i in range(19):
                a=i*2*pi/19
                dx=2.01*cos(a)*(1-t)+1.32*cos(a+2.27)*t
                dz=2.01*sin(a)*(1-t)+1.32*sin(a+2.27)*t
                b(x+dx-.075,y,z+dz-.075,.15,.117,.15,C,.93 if i%3 else .52)
                if j%5==0:
                    r=(dx**2+dz**2)**.5
                    for n in range(2):
                        a0=a+n*pi/19
                        b(x+cos(a0)*r-.093,y,z+sin(a0)*r-.09,.204,.092,.194,0xfea8f8 if j>90 else C,.8)
        for j,(r,c) in enumerate(((1.3,0xd270da),(1.34,0x703fb3),(1.4,0xf49dda),(1.36,0x1a265d),(1.22,0xeffeff),(.83,0x805aab))):
            for i in range(-9,10):
                rr=r*max(.01,1-(i/9.5)**2)**.5
                b(x-rr,12.13+j*.146,z+(i-.5)*r/9,2*rr,.147,r/9+.01,c,.66)
        b(x-.23,12.98,z-.23,.46,.95,.46,0xff97c6,.68)
        b(x-.11,13.92,z-.11,.22,.77,.22,0xf2c2f8,.74)
        b(x-.06,14.64,z-.06,.12,.7,.12,0xe9b9df,.9)
        b(x-.114,15.23,z-.11,.228,.15,.22,0xff3944,1)
        for x in (-4,-1,8,11,13):
            shrub(x,.08,1.55,rnd.uniform(1.7,2.6))
        lamps(-3,24,6,.04,1.27,1.77)
    elif k=='wzs1':
        # Estuary settlement, stepped ridges, fishing boat and deep painted tiles.
        b(-8,-.8,-2,64,.9,20,0x51778d)
        for j in range(580):
            b(rnd.uniform(-5,17),.12,rnd.uniform(-1.85,12),rnd.random()*1.25+.2,.02,.25,choose((0x6b98af,0xfaa480,0x8cabc1,0x527b99)),.29)
        for j in range(54):
            x=-8+.75*j
            h=round((3.1+7.3*(.5+.5*cos(.355*x+.11))**1.9+.6*sin(x*1.57)+rnd.random())*2)/2
            for i in range(6):
                d=round(h*(i+1)/6*2)/2
                z=8+1.36*i+rnd.random()*.38
                b(x,0,z,.762,d,2.15,choose((0x58634f,0x46534d,0x686d56,0x677350)))
                b(x,d,z-.11,.77,.29,2.26,choose((0x8c9254,0x647c54,0x9c9f60)))
                if rnd.random()<.61:
                    shrub(x+.34,d,z+.51,rnd.uniform(.86,1.7))
        for x,y,z in ((-4,1.3,5.75),(-1.19,1.3,6),(2.53,2.68,7.25),(5.13,1.72,6.5),(8.47,1.3,5.8),(11.74,1.37,5.4),(1,1.26,3.7)):
            h=choose((1.78,2.28,2.64))
            b(x,0,z,2.41,y,2.66,0x6c706b)
            b(x,y,z,2.41,h,2.66,choose((0xe4dece,0xffe4c6,0xc6b094)))
            for i in range(3):
                for j in range(2):
                    b(x+.25+i*.71,y+.22+j*h*.5,z-.05,.41,.58,.1,0x2f3545)
                    b(x+.32+i*.71,y+.3+j*h*.5,z-.072,.27,.42,.075,choose((0xe8b483,0x26303c,0x4a5363)),.38)
                    b(x+.15+i*.71,y+.2+j*h*.5,z-.14,.61,.08,.18,0x666475)
            for j in range(7):
                b(x-.18+.184*j,y+h+.125*j,z-.31,2.77-.368*j,.125,3.3,0x2e3c54)
                b(x-.18+.184*j,y+h+.125*j,z-.4,2.77-.368*j,.096,.091,0x566177)
            b(x+1.01,y+h+.865,z-.45,.38,.155,3.5,0x4f5c67)
            shrub(x,y-.27,z-.15,1.56)
        b(-8,.05,3.17,34,1.09,5.12,0x635a5a)
        b(-8,1.1,3.03,34,.16,5.31,0xb9b7a1)
        b(-8,1.56,3.13,34,.059,.13,0xe3d6bc)
        for j in range(42):
            b(j*.625-5,1.18,3.14,.1,.39,.1,0xb5b4ae)
        for j in range(6):
            b(4.45-.12*j,.1+.1*j,.19,2.27+.24*j,.1,.74,0xc15542 if j<2 else 0x1f3a5b)
        b(4.38,.7,.15,2.7,.14,.77,0xffd893)
        b(4.58,.84,.22,1.1,.52,.65,0xeee6ce)
        b(4.61,1.09,.16,.95,.21,.12,0x204764)
        b(4.47,1.36,.1,1.33,.1,.89,0x1e7994)
        b(5.97,.71,.38,.087,1.93,.098,0x323b41)
        beam((5.97,2.47,.38),(7.15,.7,.38),.064,0xd9d4ca)
        b(5.55,2.28,.32,.42,.32,.078,0xdd4f42)
    else:
        raise KeyError(k)

