"""Original voxel city backdrops for the tram portraits.
The camera-side half of each right-of-way remains open to the light.
"""
from math import sin, cos
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

LOOKS={
    'hkt':'hongkong','hkt2':'hongkong','lr1':'boulevard','lr5':'bay',
    'dlold':'port','ccold':'snow','dl202':'bay','cc54':'port','sy':'rust',
    'bjx':'hills','bjy':'boulevard','sjt':'canal','teda':'bay',
    'gzh':'river','gzhp':'flowers','szlh':'boulevard','szu1':'canal',
    'szu2':'hills','jx':'canal','ha':'boulevard','cdt':'flowers','mz':'hills',
    'njql':'rust','njhx':'river','whc':'boulevard','wht':'flowers','qd':'bay'
}
LEAVES={
    'flowers':[(255,174,189),(219,109,143),(248,190,191),(250,154,168),(110,151,70)],
    'snow':[(65,104,98),(57,91,86),(80,119,111)],
    'spring':[(125,171,71),(90,156,81),(63,123,79),(144,181,72)],
    'rust':[(232,146,57),(200,90,43),(228,184,56),(186,119,53),(186,156,44)],
    'hills':[(194,71,49),(228,150,58),(172,153,46),(224,98,62),(99,137,68)],
}
INK=(45,54,63)
METAL=(131,145,154)
GOLD=(249,190,41)
MILK=(231,229,215)
TILE=(168,171,161)
ICE=(218,233,245)
WOOD=(115,85,60)
FOG=(194,211,227)

def shade(color,amount):
    return tuple(max(0,min(255,round(c*amount))) for c in color)

def power(sc,high):
    b,bar=sc.box,sc.beam
    h=6.31 if high else 5.389
    for x in (0,-3.51):
        b(x,h,-65,.021,.018,170,(48,53,58))
    for z in range(9,-151,-25 if high else -29):
        if high:
            # Building-to-building spans for trolley poles.
            for x in (-3.51,0):
                b(x,h+.078,z,.127,.122,.185,INK)
                b(x,h+.158,z,.297,.056,.081,METAL)
            bar((-13,h+1.49,z),(-3.47,h+.164,z),.032,INK)
            bar((-3.51,h+.164,z),(0,h+.164,z),.031,INK)
            bar((0,h+.164,z),(15,h+1.49,z),.032,INK)
        else:
            x=-5.73
            b(x,h*.5+.697,z,.185,h+.95,.185,METAL)
            b(x,.945,z,.315,1.425,.3,(103,114,125))
            b(x,1.733,z,.202,.179,.197,GOLD)
            bar((x,h+.878,z),(.36,h+.581,z),.091,METAL)
            bar((x,h-.82,z),(-3.16,h+.76,z),.089,METAL)
            for dx in (-3.51,0):
                bar((dx-.83,h+.627,z),(dx,h+.023,z),.042,INK)
                for j in range(3):
                    b(dx-.255+.06*j,h+.198-.045*j,z,.053,.136,.114,(91,70,57))
                b(dx,h+.266,z,.038,.523,.041,METAL)

def tree(sc,rng,x,z,kind='spring',height=6,willow=False):
    b=sc.box
    h=height
    t=rng.choice(LEAVES.get(kind,LEAVES['spring']))
    b(x,h*.44+.33,z,.48,h*.88,.48,WOOD,3)
    if kind=='snow':
        for i in range(5):
            w=(5-i)*.84
            b(x,h-3.2+i*.8,z,w,.82,w,t,4)
            b(x,h-2.74+i*.8,z,w,.139,w,ICE,3)
        return
    for j in range(6):
        dx,dz=(.95*cos(j*1.26),.95*sin(j*1.26)) if j!=5 else (0,0)
        dx,dz=round(dx*2)/2,round(dz*2)/2
        y=h-1.23+rng.randrange(3)*.31 if j<5 else h+.181
        size=1.99 if j<5 else 2.34
        if j<5:
            b(x+dx*.45,y-.6,z+dz*.45,.3+abs(dx),.31,.31+abs(dz),WOOD)
        b(x+dx,y,z+dz,size,1.75,size,shade(t,.841+.047*j),4)
        if willow and j<5:
            for k in range(3):
                reach=rng.uniform(1.21,3.494)
                b(x+dx*1.71,y-reach/2,z+dz*1.57+(k-1)*.47,.28,reach,.304,shade(t,.96),4)

def skyline(sc,rng,x,urban=True):
    b=sc.box
    for i in range(16):
        z=-146+10*i
        if x==-61 and -71<z<-44:continue
        xx=x+rng.randint(-10,3)
        w=rng.randint(6,9)
        floors=rng.randrange(5,15 if urban else 9)
        rise=rng.choice([1.71,1.94,2.06])
        h=floors*rise
        wall=rng.choice([(199,205,208),(198,186,171),(186,201,212),(134,161,179)])
        glass=rng.choice([(73,101,125),(116,159,180),(86,124,153),(97,125,167)])
        b(xx,h/2-.24,z,w,h+.5,w,wall)
        b(xx,h+.42,z,w*.63,.85,w*.72,METAL)
        if i%3==1:
            b(xx,h+1.16,z,.12,2.8,.12,INK)
        for j in range(floors):
            b(xx,(j+.5)*rise,z,w+.041,rise*.68,w+.041,glass,1)
        for j in range(1,w,2):
            b(xx+w*.5,h*.5,z-w*.5+j,.18,h,.23,wall)
            b(xx-w*.5+j,h*.5,z+w*.5,.19,h,.22,wall)

def sedan(sc,x,z,car,hk=False):
    b=sc.box
    b(x,.756,z,1.738,.53,4.04,car,1)
    b(x,.766,z,1.818,.32,3.96,car,1)
    b(x,.524,z,1.78,.083,4.08,(63,74,83))
    for k in range(3):
        b(x,1.076+.137*k,z-.211,1.67-.061*k,.155,2.825-.31*k,(55,79,91),1)
    b(x,1.482,z-.213,1.566,.134,1.923,MILK if hk else car,1)
    if hk: b(x,1.613,z-.207,.52,.154,.171,(236,241,228),6)
    for p in (-1,1):
        b(x+p*.807,1.233,z-.136,.064,.456,.089,INK)
        b(x+p*.915,1.082,z+.806,.155,.107,.146,car)
        b(x+p*.64,.831,z+2.025,.353,.156,.041,(250,244,206),6)
        for d in (-1,1):
            b(x+p*.832,.557,z+1.335*d,.208,.564,.591,(36,41,44))
            b(x+p*.944,.557,z+1.335*d,.028,.334,.35,METAL)
    b(x,.822,z+2.021,.81,.165,.045,INK)
    b(x,.62,z+2.052,.45,.116,.024,(236,209,127) if hk else (65,100,178))

@lru_cache(maxsize=100)
def glyph(ch):
    # Thin horizontal bars cut to a local font. This keeps sign text legible
    # from either camera side without depending on the vehicle texture atlas.
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',21,index=2)
    mask=Image.new('L',(25,25))
    ImageDraw.Draw(mask).text((12,11),ch,font=f,anchor='mm',fill=255)
    lines=[]
    for y in range(mask.height):
        start=None
        for x in range(mask.width+1):
            active=x<mask.width and mask.getpixel((x,y))>88
            if active and start is None:start=x
            if not active and start is not None:
                lines.append(((x+start)*.5-12.5,12-y,x-start))
                start=None
    return lines

def lightbox(sc,x,y,z,title,tone,fg,scale=.84):
    b=sc.box
    h=scale*len(title)+.25
    b(x,y,z,scale+.214,h,.216,INK)
    b(x,y,z+.112,scale+.127,h-.087,.033,fg,6)
    b(x,y,z+.132,scale+.033,h-.18,.032,tone)
    for yy in (-h*.39,h*.39):
        b(x-.96,y+yy,z,1.57,.07,.11,INK)
    step=scale/24
    for i,c in enumerate(title):
        yc=y+scale*((len(title)-1)*.5-i)
        for dx,dy,length in glyph(c):
            b(x+dx*step*sc.side,yc+dy*step,z+.159,step*length,step*1.011,.027,fg,6)

def pedestrian(sc,x,z,n,jacket,skin):
    b=sc.box
    b(x,1.949,z,.39,.396,.396,skin)
    b(x,2.121,z,.422,.135,.426,(63,55,53))
    b(x-.164,1.987,z,.112,.304,.425,INK)
    b(x,1.411,z,.353,.713,.486,jacket)
    for k in (-1,1):
        b(x,1.407,z+.318*k,.175,.628,.176,jacket)
        b(x,1.096,z+.318*k,.174,.128,.159,skin)
        b(x+.091*k,.778,z+.119*k,.195,.645,.208,INK if n%3 else (83,109,127))
        b(x+.138*k,.456,z+.116*k,.272,.121,.196,(222,222,213) if n%2 else (57,44,38))

def oldstreet(sc,rng,hk,snow,dusk):
    b=sc.box
    wall=[(174,179,172),(228,196,163),(179,211,207),(186,167,157),(238,213,180)] if hk else [(225,195,151),(215,189,151),(185,128,95),(214,209,187)]
    band=[(23,114,101),(191,76,46),(57,82,101),(214,135,41),(137,61,69)]
    b(-11.5,.26,-50,4.57,.255,133,(160,155,142),3)
    for i in range(13):
        z=6-i*8.81
        c=rng.choice(wall)
        n=rng.randint(4,8) if hk else rng.randint(2,4)
        color=band[(i+1)%5]
        h=3.4+2.49*n
        b(-17.254,h/2,z,8.6,h,8.79,c,3)
        b(-13.1,1.53,z,.634,3.07,8.055,(57,78,86),1)
        for j in range(6):
            b(-12.71,1.563,z-3.572+1.415*j,.14,2.55,.114,INK)
        for j in range(4):
            b(-12.398+j*.247,3.033-j*.131,z,.299,.167,8.19,color)
        b(-11.568,2.499,z,.13,.37,8.194,color)
        b(-11.497,2.401,z,.024,.058,8.187,MILK)
        for p in (-1,1):
            b(-12.19,1.718,z+4.136*p,.52,3.0,.406,c)
        b(-12.864,3.328,z,1.224,.253,8.82,MILK)
        for j in range(n):
            y=4.68+j*2.49
            b(-12.943,y,z,.233,1.632,7.72,(222,217,202))
            for k in range(4):
                xz=z+(k-1.5)*1.919
                b(-12.793,y,xz,.085,1.409,1.606,rng.choice([(95,143,155),(57,87,105),(102,140,156)]),1)
                b(-12.739,y,xz,.044,1.443,.088,MILK)
                b(-12.723,y+.205,xz,.045,.056,1.59,MILK)
                if hk and (k+j)%3==0:
                    b(-12.501,y-.751,xz+.173,.56,.495,.725,(190,188,168))
                    for l in range(3):
                        b(-12.216,y-.899+l*.121,xz+.146,.04,.045,.51,(95,97,96))
            b(-12.793,y-.94,z,.474,.13,8.513,MILK)
        b(-13.08,h,z,1.275,.341,8.87,MILK)
        if not hk:
            for j in range(5):
                b(-17,h+.312+j*.525,z,9.56-j*1.61,.555,9.1,
                  ICE if snow else (147,67,44),3)
            b(-15.5,h+1.42,z-2.637,.802,3.012,.736,(167,98,77))
    signs=[('茶餐廳',(177,28,41),(255,226,95)),('餅家',(26,118,109),(245,246,236)),('大藥房',(169,52,33),(255,245,202)),('茶莊',(34,77,78),(243,211,122)),('酒樓',(165,34,38),(249,237,198))]
    if dusk:
        signs=signs[2:]+signs[:2]
        for z in range(-49,4,2):
            b(-11.931,2.127,z,.467,.478,.506,(245,53,32),6)
            b(-11.931,1.851,z,.222,.087,.176,GOLD,6)
            b(-11.931,1.697,z,.053,.241,.049,GOLD)
            b(-11.931,2.414,z,.146,.113,.151,GOLD)
        for z in range(-49,3,9):
            b(-11.579,2.461,z,.11,.074,7.206,(244,202,131),6)
    if not hk:signs=[('书局',(13,82,76),(245,223,164)),('老街茶社',(137,61,49),(240,217,159)),('饭店',(181,56,42),(253,239,211))]
    for i,(title,tone,fg) in enumerate(signs):
        lightbox(sc,-11.213,5.43 if hk else 4.784,-6.13-9.061*i,title,tone,fg,.998 if hk else .825)
    for j in range(23):
        x,z=rng.uniform(-11.39,-9.61),rng.uniform(-42,4)
        pedestrian(sc,x,z,j,rng.choice(band+[MILK,(99,131,164)]),(221,171,128))
    if hk:
        for i,z in enumerate((-5,-19,-30,-49)):
            sedan(sc,-7.201,z,(187,39,42) if i!=2 else (197,203,204),True)
    else:
        for i,z in enumerate((-18,-34)):
            sedan(sc,-7.205,z,(100,146,178) if i==0 else (233,193,73))
        for z in range(-63,7,9): tree(sc,rng,-9.55,z,'snow' if snow else 'rust',6.18)
    for z in range(-60,14,3):
        b(-9.226,.97,z,.095,1.211,.095,METAL)
    for y in (1.012,1.48):
        b(-9.226,y,-24,.06,.074,74,METAL)

def waterfront(sc,rng,key,style):
    b=sc.box
    b(-31,-.267,-53,46,.44,163,(74,162,188),1)
    for i in range(205):
        b(rng.uniform(-46,-9),-.041,rng.uniform(-87,5),rng.uniform(.373,1.703),.023,.148,(130,206,222))
    b(-66,-.13,-45,43,.79,195,(131,156,117))
    b(-8,.321,-54,.45,.597,158,METAL)
    for z in range(-85,14,2):
        b(-7.875,1.013,z,.078,1.11,.084,(74,113,125))
    for y in (.802,1.54):
        b(-7.88,y,-37,.067,.064,107,(60,100,115))
    if style=='canal':
        # Whitewashed walls, dark stepped tile roofs, paired wooden screens.
        for i in range(16):
            z=2-7.28*i
            h=5.39 if i%4 else 7.72
            b(-27.24,h/2-.2,z,9,h+.6,7.24,MILK)
            b(-22.61,.351,z,.376,.813,7.24,INK,3)
            for j in range(5):
                b(-27.21,h+.283+j*.34,z,10.477-j*1.97,.357,7.65,(56,64,64),3)
            for y in (1.775,4.157):
                for k in range(3):
                    zi=z+2.08*(k-1)
                    b(-22.71,y,zi,.182,1.601,1.456,(90,66,56))
                    for l in range(4):
                        b(-22.606,y,zi+.289*(l-1.5),.041,1.375,.213,(142,156,154))
            if i%2==1:
                for k in (-1,1):
                    b(-22.374,2.428,z+2.762*k,.541,.764,.49,(204,46,37))
                    b(-22.374,2.036,z+2.762*k,.226,.147,.307,GOLD)
        for z in range(-66,8,12):
            tree(sc,rng,-7.41,z,'spring',6.59,True)
        return
    skyline(sc,rng,-61)
    if key=='gzh':
        # Tapered, twisting Canton Tower profile from riverside.
        x,z=-32,-26
        b(x,.17,z,6.5,.92,4,(206,201,186))
        for j in range(40):
            y=.578+.229*j
            w=1.34+.00356*(j-24)**2
            b(x,y,z,w,.257,w,(124,157,175))
            if j%2==0:b(x,y,z,w+.059,.061,w+.058,(224,236,244))
        for s in range(8):
            i=s/7-.5
            sc.beam((x+1.011*i,9.68,z+1.14),(x-3.8*i,.44,z+1.84),.056,MILK)
            sc.beam((x+1.106,9.68,z+1.444*i),(x+1.872,.44,z-3.54*i),.055,MILK)
        b(x,10.186,z,.249,1.51,.238,MILK)
        b(x,11.336,z,.104,1.41,.099,MILK)
        b(x,12.049,z,.085,.116,.088,(243,121,95),6)
    elif style=='river':
        for z in (-47,-88):
            for x in (-24,-20):
                b(x,5.94,z,.59,12,.822,MILK)
                for i in range(7):
                    for d in (-1,1):
                        sc.beam((x,11.646-i*.516,z),(x,4.143,z+d*(18-i*2.312)),.057,MILK)
            b(-22,11.243,z,4.46,.639,.9,MILK)
        b(-22,3.79,-56,5.05,.661,138,TILE)
    else:
        for i,z in enumerate((-23,-46,-62)):
            x=-26-i*3
            b(x,.303,z,1.871,.659,4.879,(224,210,185))
            b(x,.543,z,1.954,.181,4.944,(53,102,149))
            b(x,3.521,z,.066,6.22,.069,INK)
            for j in range(15):
                w=(15-j)*.179
                b(x,1.334+j*.329,z-w/2,.087,.332,w,MILK if j<9 else (232,103,69))

def palm(sc,x,z):
    b=sc.box
    b(x,3.043,z,.327,5.64,.346,(149,101,61),3)
    for i in range(8):
        dx,dz=cos(i*.7854),sin(i*.7854)
        for j in range(5):
            dist=.302+j*.506
            b(x+dist*dx,6.07-.115*(j-1)**2,z+dist*dz,.664,.36,.68,
              (89,141,48) if i%2 else (78,126,48),4)

def avenue(sc,rng,key,style):
    b=sc.box
    palmway=key in ('sytr','szlh','gm','nh')
    if style in ('rust','flowers','boulevard'):
        skyline(sc,rng,-36,style=='boulevard')
        b(-13,-.073,-55,14,.616,155,(110,122,129),3)
        for z in range(-87,14,6):
            b(-11.75,.239,z,.102,.014,2.877,MILK)
        for z in (-5,-31,-47):
            sedan(sc,-14,z,rng.choice([MILK,(87,107,121),(176,68,46)]))
        b(-32,-.3,-56,34,.946,164,(123,151,87),3)
    if style in ('hills','mountains','rust','flowers'):
        # Layered ridges of leaf, stone, and winter snow at different depths.
        for layer in range(3):
            dist=28+layer*19
            for i in range(-144,20,2):
                w=i+1
                h=4+2.8*sin(w*.097+layer*5)+1.14*cos(w*.15+layer*.69)+rng.uniform(-.41,.56)
                if style=='mountains':
                    if layer==2:
                        h=round(.62*h+max(3.21,22-abs(w+59)*.63,18-abs(w+49)*.67,17-abs(w+73)*.71,18-abs(w+96)*.64)+sin(w*.72)*1.63)
                    else:h=h*.49+layer*2
                h=max(1,round(h*.707*(1+layer*.468)) if style!='mountains' else h)
                if style=='mountains' and layer==2:
                    h*=.751
                    b(-dist,h/2-.27,w,2.41,h+.5,2,(79,104,129),3)
                    if h>8:
                        snow_depth=.68*(h-7.15)+rng.uniform(-.25,.48)
                        b(-dist,h-snow_depth/2,w,2.68,snow_depth+.19,2.026,(248,248,255),3)
                else:
                    b(-dist,h/2-.34,w,18,h+.644,2,
                      [(64,108,81),(58,99,97),(79,125,127)][layer],4)
        if style in ('hills','mountains'):
            b(-37,-.527,-37,72,1.372,195,(134,166,78),4)
        if style=='mountains':
            for z in range(-117,1,4):
                tree(sc,rng,-14.28,z,'snow',rng.random()*1.66+2.51)
        if key=='bjx':
            # Slender brick pagoda on a distant hill.
            b(-39,4.77,-37,2.147,9.57,2.147,(149,90,55))
            for j in range(8):
                b(-39,8.8+j*.582,-37,3.53-j*.231,.272,3.52-j*.243,(71,79,76))
                b(-39,8.977+j*.582,-37,2.737-j*.22,.423,2.762-j*.229,(190,146,94))
            b(-39,13.72,-37,.191,1.41,.187,(139,96,58))
    if style=='mountains':
        # Serrated snow line on the closer spurs.
        for x,z,peak,w in [(-47,-39,11.4,19),(-47,-52,13.3,16),(-52,-68,13.1,21),(-51,-90,10.7,16)]:
            for j in range(-w,w):
                distance=abs(j)/w
                h=peak*(1-.71*distance)+sin(j*.66)*1.15+rng.random()*1.23
                d=max(0,h-9.57+rng.uniform(-1.36,.716))
                xb=x+min(7,j*.204)
                b(xb,h*.5-.036,z+j,1.949,h,1.021,(79,120,135),3)
                if d>.24:
                    b(xb,h-.5*d,z+j,2.024,d,1.034,(241,248,255),3)
    if style!='mountains':
        for j in range(36):
            x,z=rng.uniform(-27,-18),rng.uniform(-85,10)
            tree(sc,rng,x,z,'spring' if palmway else style,rng.uniform(5,8.57))
    for i,z in enumerate(range(-96,14,8 if style!='mountains' else 16)):
        if palmway:palm(sc,-7.12,z)
        elif style!='mountains' or z<-50:
            tree(sc,rng,-7.3,z,style,rng.uniform(5.04,7.17))
    for z in range(-91,12,2):
        b(-5.916,.612,z,1.56,.84+rng.uniform(-.055,.07),2.021,
          rng.choice([(107,148,65),(77,134,73),(88,137,78)]),4)

def lane(sc,rng,style,key):
    b=sc.box
    old=style in ('hongkong','port','snow')
    asphalt=(123,126,128) if old else (137,139,136)
    b(0,-.153,-50,21.32,.795,163,asphalt,3)
    for r in (-4.262,-2.758):
        b(r,.251,-53,.168,.031,166,(82,83,81))
        b(r,.261,-53,.072,.014,166,(188,187,169),1)
    if old:
        for x in (-5.18,1.737):
            b(x,.251,-48,.081,.012,148,(241,226,174))
        for z in range(-74,13,6):
            b(-1.733,.251,z,.102,.014,2.233,MILK)
            b(4.997,.251,z,.112,.013,2.373,MILK)
        if style=='snow':
            for x in (-8.64,6.44):
                for z in range(-67,11,2):
                    b(x,.315,z,1.129+rng.random()*.434,.212+rng.random()*.164,2.042,ICE,3)
            for z in range(-65,-14,10):
                tree(sc,rng,6.52,z,'snow',3.99)
        if style=='hongkong':
            for x in (-8.948,-8.716,8.554,8.756):
                b(x,.251,-43,.093,.014,134,GOLD)
            for j in range(6):
                z=2.792+j*.579
                for a,c in ((-9.19,-4.37),(-4.161,-2.864),(-2.653,-.856),(-.643,.643),(.856,8.977)):
                    b((a+c)/2,.273,z,c-a,.013,.23,(246,189,41))
        return
    water=style in ('river','bay','canal')
    color=(96,158,78) if style not in ('rust','hills') else (153,161,84)
    b(-6.43,.21,-49,2.8,.315,163,TILE if water else color,3)
    b(4.171,.193,-49,5.286,.204,163,color,4)
    b(1.611,.248,-49,.201,.116,163,(185,187,171),3)
    b(-5.155,.26,-49,.217,.163,163,(187,187,174),3)
    b(7.811,.233,-49,2.174,.22,163,(191,175,158),3)
    for z in range(-79,13,2):
        b(1.616,.309,z,.211,.014,.015,(103,106,98))
        b(7.797,.348,z,2.18,.011,.025,(159,140,127))
    if key in ('sjt','ha','bjy','whc','lr1','qd','nh','cc54'):
        # Widen the sidewalk and add a line of tactile guidance slabs.
        b(4.277,.293,-51,5.103,.085,154,(173,179,175),3)
        for z in range(-63,13):
            b(4.278,.3365,z,5.092,.003,.012,METAL)
        for x in (2.127,2.172,2.217,2.262,2.302,2.347):
            b(x,.344,-51,.03,.014,154,(224,174,68))
        return
    warm=style in ('flowers','hills','rust')
    for j in range(430 if key in ('cdt','gzh','szu1','ws','lj') else 252):
        z=rng.uniform(-35,8)
        x=rng.uniform(1.823,5.013)
        h=rng.uniform(.085,.264)
        b(x,.294+h/2,z,.088,h,.089,rng.choice(LEAVES['spring']),4)
        if j%4==0 and key not in ('sx','bjy','szlh','njhx','gm','sytr'):
            b(x,.294+h,z,.152,.121,.139,rng.choice([GOLD,(249,240,180),(255,189,81)] if warm else
              [(251,227,110),(248,250,227),(227,137,148)]))

def street(sc,card,rng):
    """Build preview-only city scenery. Returned light already faces the camera side."""
    key=card['key']
    style=LOOKS.get(key,{'lj':'mountains','ws':'flowers','gm':'boulevard',
                         'nh':'flowers','sytr':'bay','ts':'hills','hs':'river'}.get(key,'boulevard'))
    b,bar=sc.box,sc.beam
    lane(sc,rng,style,key)
    if style in ('port','hongkong','snow'):
        oldstreet(sc,rng,style=='hongkong',style=='snow',key=='hkt2')
    elif style in ('river','bay','canal'):
        waterfront(sc,rng,key,style)
        if key=='sytr':
            for z in range(-101,8,13):palm(sc,-6.4,z)
    else:avenue(sc,rng,key,style)
    # City depth and an end to the road even for the widest lenses.
    for x in range(-36,42,6):
        h=rng.uniform(5,14) if style!='mountains' else 5
        b(x,h/2,-133,6.243,h+1,7,(104,133,147),3)
        for j in range(1,int(h/2)):
            b(x,2*j,-129.443,5.61,1.093,.138,(71,107,128))
        b(x,h+.711,-133,4.412,.862,4.322,METAL)
    if card.get('panto') or style=='hongkong':power(sc,style=='hongkong')
    # Far-side street lighting. The small angled outreach gives the light
    # a recognizable silhouette above avenues and the waterfront.
    for z in range(-16,-130,-24):
        x=-8.86 if style in ('port','hongkong','snow') else -6.377
        h=7.3 if style=='hongkong' else 5.026
        b(x,h/2+.248,z,.102,h,.107,(86,101,108))
        b(x,.738,z,.218,.986,.222,(112,127,137))
        bar((x,h+.253,z),(x+.739,h+.545,z),.096,INK)
        b(x+1.039,h+.506,z,.844,.172,.287,INK)
        b(x+1.076,h+.409,z,.686,.061,.225,(242,243,218),6)
    if style not in ('hongkong','mountains'):
        for i in range(24):
            x,z=rng.uniform(-87,-23),rng.uniform(-137,1)
            y=rng.uniform(9.8,16)
            for _ in range(4):
                b(x+rng.randrange(-7,8),y+rng.randrange(2),z+rng.randrange(-4,6),
                  rng.randrange(4,12),rng.uniform(.563,1.411),rng.randrange(4,10),(261,261,246),6)
    if style in ('port','hills','rust') or key in ('lr1','ha','nh','hs'):
        return ((.84*sc.side,.61,.703),(253,228,197),(101,158,213),(.641,.533,.443))
    if key=='hkt2':
        return ((.678*sc.side,.249,.686),(247,186,171),(98,113,159),(.512,.392,.365))
    if style=='hongkong':
        return ((.884*sc.side,.712,.732),(248,229,196),(109,154,202),(.613,.53,.461))
    if style in ('snow','mountains'):
        return ((.77*sc.side,.648,.64),(221,235,246),(61,136,212),(.604,.552,.513))
    if key in ('qd','szlh','gzhp','njhx'):
        return ((.78*sc.side,.422,.62),(243,209,202),(114,134,184),(.641,.481,.439))
    return ((.79*sc.side,.816,.723),(211,239,249),(87,160,220),(.631,.575,.491))
