"""Elevated preview worlds. The track and train geometry come from the pack.
The lower city layers use forced perspective, with one block near the railway
representing several blocks in the distant skyline. No real locations are
exactly reconstructed. X positions are supplied before mirroring the scene.
"""
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont

VIEWS={
    'khlrt':(10.4,2.19,14.9,41,.254), 'dhlrt':(10.7,2.44,15.3,39,.258),
    'tpbr':(10.8,1.98,16.4,38.4,.275),'tpyel':(10.4,2.8,16.1,39.2,.248),
    'cq2':(10.5,1.90,16.4,35,.265), 'cq2n':(11.1,2.36,17.7,34,.259),
    'cq3':(10.7,2.16,17.5,34.2,.264),'wu1':(10.6,2.54,16.7,34.8,.268),
    'wu2':(11.5,2.2,16.8,33.8,.275),'byd':(10.5,3.34,16.4,36,.265),
    'whsky':(11.68,1.45,17.21,37.6,.265),'red':(11.4,2.94,16.3,38.3,.283),
    'cdsky':(10.45,1.92,16.65,37.9,.28),'bs1':(11.67,2.84,17.87,34.3,.262),
    'csm':(10.7,2.15,18.64,31.4,.27),'fhm':(11.9,2.87,16.23,35.2,.273),
    'smt':(11.36,2.6,19.8,33,.235),
}

GREY=(168,174,178)
STONE=(208,207,196)
DARK=(87,103,115)
WHITE=(227,230,227)
GLASS=(87,135,166)
SKY={
    'morning': ((.76,.72,.68),(231,240,245),(106,174,223),(.586,.525,.464)),
    'spring': ((.89,.68,.61),(211,244,254),(67,152,222),(.586,.556,.489)),
    'gold': ((.73,.45,.65),(255,229,199),(136,149,207),(.624,.506,.438)),
    'sunset': ((.70,.23,.65),(255,209,184),(93,126,188),(.601,.429,.339)),
    'winter': ((.73,.44,.79),(225,240,254),(125,166,207),(.544,.507,.478)),
}

def supports(sc,kind,y):
    b=sc.box
    for z in range(5 if kind=='sky' else -2,-140,-19):
        if kind=='sky':
            # One-sided white cantilevers leave the running channel clear.
            x=-3.34
            b(x,.5*(5.7+y),z,.76,5.7-y,1.12,WHITE,3)
            b(x+.378,(4.53+y)*.5,z,.05,4.5-y,.72,(141,159,169))
            b(x,y+.4,z,1.61,1.08,1.78,GREY,3)
            b(x/2-.027,5.77,z,4.03,.711,1.05,WHITE)
            b(x/2-.027,6.127,z,4.03,.103,1.05,GREY)
            b(.0,5.30,z,1.61,.19,1.06,DARK)
            b(0,5.411,z,1.71,.066,1.1,WHITE)
            sc.beam((x,4.17,z),(-1.51,5.68,z),.47,WHITE)
            for s in (-1,1):
                b(.72*s,5.14,z,.156,.363,1.068,GREY)
            continue
        top={'saddle':-1.2,'maglev':-.34,'fast':-1.42}[kind]
        width=1.706 if kind=='saddle' else 3.45
        b(0,top-.074,z,width*.68,.16,.98,DARK)
        b(0,top-.322,z,width,.362,1.47,STONE,3)
        b(0,top-.537,z,width-.16,.114,1.39,GREY)
        b(0,(top-.51+y)*.5,z,1.242,top-.50-y,1.21,(178,183,180),3)
        b(0,y+.491,z,2.164,1.01,1.93,GREY)
        for d in (-1,1):
            sc.beam((d*.462,top-1.39,z),(d*(width*.5-.178),top-.35,z),.316,GREY)
            b(d*.62,(top+y-.86)*.5,z,.053,top-.86-y,.74,(134,148,154))
            b(d*.62,top-.9,z,.062,.17,.75,(230,189,89))

def clouds(sc,rng):
    b=sc.box
    for i in range(32):
        x,y,z=rng.randint(-118,-23),rng.uniform(9,14),rng.randint(-170,-57)
        for j in range(5):
            b(x+rng.uniform(-8,8),y+rng.uniform(-.5,.5),z+rng.uniform(-6,6),
              rng.uniform(5,13),.61,rng.uniform(5,14),(270,267,256),6)

def hills(sc,rng,y,near=False):
    for row in range(3):
        x=(32 if near else 65)+row*23
        for z in range(-163,12,3):
            height=round(10+5*row+sin(z/9+row*3)*2+sin(z/4+row)*2+rng.uniform(0,2))
            sc.box(-x,y+height/2,z,23,height,3,((76,126,91),(65,116,112),(69,114,128))[row],4)
            if near:
                sc.box(-x+11,y+height-.17,z,1.25,1.35,3,(88,146,99),4)

def river(sc,rng,y,width=32):
    b=sc.box
    b(0,y-.35,-68,390,.7,307,(64,159,185),1)
    b(-width-85,y+.07,-65,170,.46,310,(137,164,96),3)
    b(-width,y+.214,-65,.84,.87,310,(190,189,169),3)
    for i in range(220):
        b(rng.uniform(-width,19),y+.009,rng.uniform(-96,3),rng.uniform(.61,3),
          .024,rng.uniform(.12,.37),rng.choice([(118,185,201),(147,212,223),(70,168,196)]))

def trees(sc,rng,y,n,x0=-28,x1=-6,tone='park'):
    colours={'spring':[(219,139,168),(253,182,201),(250,198,212),(121,171,69)],
             'sun':[(188,133,53),(223,148,44),(175,79,41),(241,190,76)],
             'winter':[(67,96,88),(64,91,92),(47,82,84)],
             'park':[(88,133,61),(120,164,75),(46,108,68),(85,152,92)]}
    b=sc.box
    for i in range(n):
        x,z,h=rng.randint(x0,x1),rng.randint(-80,7),rng.randint(3,8)
        b(x,y+h*.41,z,.43,h*.86,.43,(94,68,44),3)
        c=rng.choice(colours[tone])
        for k in range(4):
            q=3 if k<3 else 2
            tx,tz=x+rng.randint(-1,1),z+rng.randint(-1,1)
            b(tx,y+h-1.6+k*.77,tz,q,1.42,q,c,4)
            if tone=='winter':b(tx,y+h-.863+k*.77,tz,q,.16,q,(237,243,253),3)

def lettering(sc,text,x,y,z,w,col,scale=18):
    # A bitmap converted to runs of tiny blocks on the (+Z) facade.
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',scale,index=2)
    lo,top,hi,bot=f.getbbox(text)
    img=Image.new('1',(hi-lo,bot-top))
    ImageDraw.Draw(img).text((-lo,-top),text,font=f,fill=1)
    unit=w/img.width
    for j in range(img.height):
        start=None
        for i in range(img.width+1):
            if i<img.width and img.getpixel((i,j)):
                if start is None:start=i
            elif start is not None:
                cx=((start+i)*.5-img.width*.5)*sc.side
                sc.box(x+cx*unit,y+((img.height-1)*.5-j)*unit,z,
                       unit*(i-start),unit,.034,col,6)
                start=None

def liziba(sc,rng,y):
    # The cut-out on the sixth-storey level is a real opening in the geometry.
    b=sc.box
    wall=(224,204,176); mullion=(186,154,134); steel=(106,131,136)
    z=-20.3
    b(-1,(y-1.4)/2,z-8,14.8,-1.4-y,16,wall,3)
    b(-1,14.3,z-8,14.8,18.45,16,wall,3)
    b(-5.1,1.82,z-8,6.7,6.22,16,steel)
    b(4.32,1.82,z-8,4.16,6.22,16,steel)
    for i in range(-3,8):
        if i in (0,1):continue
        level=i*2.76+1.06
        for col in range(7):
            x=col*1.99-6.93
            b(x,level,z+.042,1.66,1.92,.127,mullion)
            b(x,level+.033,z+.13,1.45,1.61,.08,rng.choice([GLASS,DARK,steel]))
            b(x,level,z+.19,.07,1.76,.086,WHITE)
            b(x,level+.371,z+.19,1.55,.081,.089,WHITE)
            if col%3==0:
                b(x,level-.746,z+.38,1.99,.25,.86,wall)
                for h in (-.48,-.11): b(x,level+h,z+.812,1.958,.052,.052,DARK)
                for dx in (-.91,-.47,0,.47,.91):
                    b(x+dx,level-.4,z+.812,.04,.752,.05,steel)
        b(-1,level-1.208,z-8,14.86,.158,16.251,mullion)
    b(-1,4.941,z-8,14.99,.596,16.792,wall,3)
    b(-1,4.61,z-8,15.11,.133,16.87,(89,111,115))
    b(-1,5.279,z+.225,14.955,.123,.33,(56,155,112))
    for sign in (-1,1):
        x=3.58*sign
        b(x,2.133,z+.16,2.725,4.063,.73,(84,122,135))
        for h in (1.19,2.47,3.822):b(x,h,z+.541,2.822,.091,.092,WHITE)
        for dx in (-1.31,-.68,0,.68,1.31):b(x+dx,2.089,z+.548,.076,4.16,.063,WHITE)
    b(2.78,4.895,z+.573,4.289,1.391,.252,(38,62,72))
    b(1.279,4.895,z+.729,1.058,1.034,.076,(25,139,98))
    lettering(sc,'2',1.279,4.895,z+.79,.459,(254,255,253))
    lettering(sc,'李子坝',3.351,4.895,z+.728,2.727,(251,253,241),25)

def arch(sc,y):
    b=sc.box
    crimson=(190,58,40); vermilion=(211,71,44)
    x,z=-21.2,-27.9
    b(x,y+5.4,z,3.06,.789,99,(138,140,139))
    b(x,y+5.83,z,3.34,.145,99,STONE)
    for d in (-1,1):
        b(x+d*1.62,y+6,z,.092,.548,99,crimson)
        for q in (-1,1):
            b(x,y+2.766,z+q*17.9,3.7,5.69,1.12,GREY)
        u=x+d*1.337
        for i in range(-12,12):
            def curve(j):return (u,y+5.67+8.136*(1-(j/12)**2),z+1.514*j)
            a,c=curve(i),curve(i+1)
            sc.beam(a,c,.416,vermilion)
            if i>-12:
                b(u,(a[1]+y+6)*.5,a[2],.078,a[1]-y-6,.078,crimson)
                if d>0 and i%2==0:b(x,a[1],a[2],2.734,.256,.241,crimson)

def highrise(sc,x,z,y,top,w,c):
    b=sc.box
    b(x,(top+y)*.5,z,w,top-y,w,c,1)
    b(x,top+.24,z,w*.76,.51,w*.754,GREY)
    for j in range(1,round(top-y)):
        b(x,top-j,z,w+.071,.12,w+.071,GREY)
    for d in (-1,1):
        for u in (-.4,-.1,.1,.4):
            b(x+u*w,(top+y)/2,z+d*w*.5,.093,top-y,.141,STONE)
            b(x+d*w*.5,(top+y)/2,z+u*w,.14,top-y,.105,STONE)

def raffles(sc,y):
    b=sc.box
    for i in range(4):
        highrise(sc,-28.8+i*.46,-26.1-i*4.34,y,6.21-(i%2)*.63,3.263,(82,131,161))
    for j in range(6):
        b(-28.13,5.31+j*.264,-32.68,4.127-j*j*.083,.267,17.1,(207,221,228) if j in (0,5) else GLASS)
    for i in range(12):b(-28.13,5.84,-40.7+i*1.473,4.252,.93,.16,STONE)

def pagoda(sc,x,z,base,levels):
    b=sc.box
    b(x,base+.21,z,4.7,.62,4.7,GREY)
    for i in range(levels):
        w=2.82-.21*i
        y=base+.82+i*1.83
        b(x,y,z,w,1.91,w,(227,206,178))
        for u in (-.35,0,.35):
            b(x+u*w,y+.14,z+w*.5,.27,.84,.064,(108,69,45))
            b(x+w*.5,y+.14,z+u*w,.064,.84,.26,(108,69,45))
        b(x,y+.654,z,w+1.09,.19,w+1.09,(174,62,51))
        for j in range(4):
            size=w+1.526-.38*j
            b(x,y+.833+j*.151,z,size,.163,size,(59,79,84))
        for dx in (-1,1):
            for dz in (-1,1):
                b(x+dx*(w*.5+.736),y+.984,z+dz*(w*.5+.736),.235,.315,.235,(82,88,87))
    b(x,y+1.941,z,.124,1.34,.124,(166,118,54))
    b(x,y+2.387,z,.322,.354,.322,(198,156,76))

def airport(sc,y):
    b=sc.box
    # Apron, control tower, glazed terminal and scalloped roof.
    x,z=-20.66,-26.8
    b(x,(4.176+y)*.5,z,1.39,4.176-y,1.39,(217,225,225))
    for i in range(4):
        b(x,4.305+i*.175,z,1.65+i*.511,.193,1.67+i*.515,GREY)
    b(x,5.259,z,3.07,.837,3.07,(49,85,103),1)
    for axis in (-1.42,-.77,0,.77,1.42):
        b(x+axis,5.259,z+1.541,.069,.868,.08,WHITE)
        b(x+1.541,5.259,z+axis,.08,.868,.069,WHITE)
    b(x,5.77,z,3.442,.224,3.442,WHITE)
    b(x,6.082,z,1.182,.636,1.182,GREY)
    b(x,6.834,z,.078,1.25,.078,WHITE)
    b(x,7.492,z,.121,.162,.121,(250,51,48),6)
    b(-27,y*.5-.7,-62,12,abs(y)-1.4,112,GLASS,1)
    for i in range(-114,-8,2):
        b(-20.97,y*.5-.61,i,.19,abs(y)-1.22,.185,STONE)
        h=.87+.736*cos(i*pi/9)
        b(-26.55,h-2.154,i,14.49,.224,2.08,WHITE)
    for i in range(-110,12,6):
        b(-4.84,y+.056,i,.216,.117,3.12,(248,197,41))
        for j in [-4.46,-3.71]:
            b(j,y+.14,i,.167,.28,.226,(218,218,221))
            b(j,y+.32,i,.126,.08,.132,(62,151,245),6)

def cooling(sc,x,z,y,h):
    # Hyperbolic stacks in the steelworks district.
    b=sc.box
    for j in range(19):
        t=j/18
        r=2.611+6.83*(t-.68)**2
        level=y+1.422+(h-1.422)*(j+.5)/19
        for u in range(-5,6):
            k=u/5.5
            b(x+k*r,level,z,r/5.42,(h-1.422)/19+.012,2*r*(1-k*k)**.5,
              (217,208,193) if j not in (0,7,18) else GREY,3)
    for s in range(16):
        t=s*pi/8
        sc.beam((x+6*cos(t),y,z+6*sin(t)),(x+5.273*cos(t+.15),y+1.66,z+5.273*sin(t+.15)),.33,GREY)

def village(sc,rng,y):
    b=sc.box
    white=(238,226,206); tile=(77,87,89); varnish=(139,71,51); timber=(101,69,54)
    for i in range(2):
        for j in range(13):
            x=-12.6-8.26*i+rng.random()
            z=-5.55*j
            h=4.21+2.28*i+rng.randint(0,3)
            b(x,y+h/2+.98,z,4.8,h,5.31,white if i else varnish)
            for u in range(3):
                b(x+2.16,y+.71,z-1.87+u*1.87,.28,2.33,.28,timber)
            for level in (h/2,h):
                cy=y+level
                b(x+2.84,cy-.845,z,1.156,.165,5.41,timber)
                b(x+2.4,cy+.415,z,.206,1.52,4.623,DARK)
                for l in range(8):
                    b(x+2.55,cy+.427,z+l*.591-2.07,.151,1.66,.085,timber)
                    b(x+3.38,cy-.53,z+l*.706-2.475,.102,.58,.115,timber)
                b(x+3.38,cy-.236,z,.169,.115,5.37,timber)
                b(x+2.6,cy+1.254,z,1.714,.247,5.546,tile)
                for p in (-1,1):
                    b(x+3.087,cy+.677,z+p*1.766,.456,.787,.427,(221,51,35))
                    b(x+3.08,cy+.22,z+p*1.766,.197,.22,.196,(254,183,41))
            for q in range(6):b(x,y+h+1.389+.24*q,z,7.351-1.314*q,.249,5.566,tile)
            for p in (-1,1):
                b(x,y+h+1.093,z+p*2.619,5.757,.688,.168,white)
                b(x,y+h+1.623,z+p*2.619,4.365,.738,.169,white)
                b(x,y+h+2.043,z+p*2.619,3.34,.139,.221,tile)

def cable(sc,y):
    b=sc.box
    for za in (-25,-61):
        for x in (-23.2,-21.45):
            b(x,y+8.17,za,.42,16.34,.88,(222,217,205))
            for k in range(7):
                for s in (-1,1):
                    sc.beam((x,y+16.27-.68*k,za),(x,y+5.35,za+s*(15.43-1.95*k)),.063,WHITE)
        b(-22.32,y+15.94,za,2.219,.56,.854,(222,217,205))
        b(-22.32,y+5,za,2.29,.898,1.31,GREY)
    b(-22.32,y+5,-49,2.5,.591,113,GREY)
    b(-22.32,y+5.371,-49,2.58,.134,113,WHITE)

def shanghai(sc,y):
    from scenes import skyline
    b=sc.box
    skyline(sc,'sh1',-24.96,-34.8,8.31)
    # Stepped, shrinking plan rotated visually by alternating offsets.
    for i in range(36):
        k=i/36
        w=4.5-k*2
        x,z=-29.45+1.154*sin(k*pi),-35.27
        b(x,y+.22+i*.433,z,w,.445,w,(107,157,189) if i%3 else (151,184,202))
        b(x,y+.22+i*.433,z,w*.78,.451,w*1.156,(102,154,179))
    for i in range(21):
        b(-19.2,y+.395+i*.6,-36.475,3.944-i*.059,.605,2.95,GLASS if i%3 else GREY)
    for s in (-1,1):
        sc.beam((-19.2+s*1.106,y+12.615,-36.475),(-19.2+s*.789,y+14.567,-36.475),.373,GLASS)
    b(-19.2,y+14.638,-36.475,2.031,.404,2.395,GLASS)
    highrise(sc,-21.96,-41.738,y,3.357,2.778,(131,145,162))

def garden(sc,rng,y,tone):
    b=sc.box
    # Water, a greenway on each bank and a bright cycle route.
    b(-7.85,y,-65,4.354,.125,180,(62,149,177),1)
    for d in (-1,1):
        b(-7.85+2.37*d,y+.129,-65,.541,.43,180,STONE)
    b(-3.51,y-.02,-64,2.461,.201,179,(197,99,73),3)
    for i in range(-91,4,3):
        b(-3.51,y+.086,i,.052,.017,1.268,WHITE)
    trees(sc,rng,y,75,-33,-12,tone)
    trees(sc,rng,y-4.45,16,6,18,'park')
    for i in range(240):
        b(rng.choice([-4.98,-2.143,2.19])+rng.uniform(-.17,.18),y+.32,rng.uniform(-72,6),
          .442,.647,.654,rng.choice([(107,163,71),(154,187,66),(67,123,72)]),4)

def elevated(sc,card,rng):
    """Build non-pack scenery, returning the light before applying sc.side."""
    from scenes import towers
    k=card['key']
    kind=card['kind']
    b=sc.box
    ground={'cq2':-9.8,'cq2n':-9.1,'cq3':-7.37,'wu1':-8.6,'wu2':-5.5,'smt':-7.2,
            'whsky':-4.8,'red':-5.26,'cdsky':-5.26,'fhm':-5.3,'csm':-6.5}.get(k,-6.87)
    supports(sc,kind,ground)
    clouds(sc,rng)
    mood={'cq2n':'sunset','cq2':'morning','cq3':'gold','wu1':'morning','wu2':'gold','bs1':'winter',
          'csm':'morning','fhm':'gold','whsky':'spring','red':'gold','cdsky':'spring','smt':'spring'}.get(k,'morning')
    if k in ('cq2','cq2n','cq3','wu1','smt','fhm','byd'):
        river(sc,rng,ground,10 if k=='fhm' else 33)
    else:
        tone=(235,241,246) if k=='bs1' else (152,163,159) if k=='csm' else (119,162,84)
        b(0,ground-.39,-63,362,.78,311,tone,3)
    if k in ('cq2','cq2n','cq3','wu1','smt'):
        towers(sc,rng,ground,True,k in ('cq2','cq2n','smt'))
        if k=='cq2':
            liziba(sc,rng,ground)
            b(-14,ground+.722,-48,17,1.936,126,GREY)
            trees(sc,rng,ground+1.595,49,-19,-7)
            hills(sc,rng,ground)
        elif k=='cq2n':raffles(sc,ground)
        elif k=='cq3':arch(sc,ground)
        elif k=='wu1':cable(sc,ground)
        else:shanghai(sc,ground)
    elif k=='bs1':
        hills(sc,rng,ground)
        cooling(sc,-23,-27.3,ground,11.82)
        cooling(sc,-29,-34.17,ground,12.34)
        trees(sc,rng,ground,46,-15,-5,'winter')
        for z in range(-90,10,8):
            b(-19,ground+3.28,z,1.13,6.56,.626,(122,87,72))
        for i in (0,.75):
            b(-19.41+i,ground+6.174,-41,.545,.554,111,(157,95,67))
    elif k=='csm':
        airport(sc,ground)
        hills(sc,rng,ground)
        trees(sc,rng,ground,35,-15,-10)
    elif k=='fhm':
        hills(sc,rng,ground+1,True)
        village(sc,rng,ground)
    elif k=='byd':
        hills(sc,rng,ground)
        # Exhibition garden, with a flower of laminated timber over the pavilion.
        b(-22.4,ground+.43,-41,21.1,.918,68,STONE,3)
        b(-22.4,ground+.87,-41,20.7,.531,67.68,(129,167,88),4)
        x,z=-18.68,-19.05
        b(x,ground+2.01,z,6.733,4.11,6.318,(62,129,154),1)
        b(x,ground+4.122,z,7.314,.278,6.932,WHITE)
        for i in range(21):
            u=2*pi*i/21
            a=4.5*cos(u)
            c=4.5*sin(u)
            b(x+a,ground+2.57,z+c,.201,3.86,.204,(230,202,162))
            for l in range(5):
                def petal(t):
                    r=4.732-.04*t*t
                    return (x+r*cos(u),ground+4.29+t*.65+.64*(cos(u*7)+1)*(5-t)/5,z+r*sin(u))
                sc.beam(petal(l),petal(l+1),.137,WHITE)
        for i in range(11):
            radius=4.569*(1-(i/10.6)**2)**.5
            for j in range(-5,6):
                k=j/5.5
                b(x+radius*k,ground+4.31+.38*i,z,radius/5.47,.388,
                  radius*2*(1-k*k)**.5,(106,168,188) if i not in (2,8) else STONE)
        b(x,ground+8.788,z,.213,1.57,.25,GREY)
        for i in range(8):
            def point(t,r=1.94):
                return (x+r*cos((t+.17)*pi/4),ground+10.12+r*sin((t+.17)*pi/4),z)
            sc.beam(point(i),point(i+1),.12,(193,147,82))
            sc.beam(point(i,1.44),point(i,.556),.594,(240,153,50) if i%2 else (246,110,86))
        b(x,ground+10.12,z,1.059,1.059,.7,(251,191,72))
        for j in range(160):
            h=rng.uniform(1.22,2.36)
            b(rng.uniform(-14.85,-12.39),ground+h,rng.uniform(-46,-7),.727,.564,.718,
              rng.choice([(240,128,151),(147,178,77),(235,151,165),(239,186,57)]),4)
    else:
        if k in ('wu2','red'):
            hills(sc,rng,ground,True)
            pagoda(sc,-13.14,-12.76,ground+.595,5)
            trees(sc,rng,ground-1.24,35,-15,-9,'spring' if k=='wu2' else 'sun')
        else:
            hills(sc,rng,ground)
            towers(sc,rng,ground,True,False)
            garden(sc,rng,ground,'spring' if k=='whsky' else 'park')
    return SKY[mood]
