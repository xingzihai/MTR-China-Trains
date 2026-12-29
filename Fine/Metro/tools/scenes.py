"""Draw a line guide from the pack's actual OBJ meshes and atlas.
Run after build.py. Optional --only bj1 sh2, --sheet /tmp/metrotable.jpg.
All environments and signs are procedural scenery for the previews.
"""
import argparse
import json
import os
import random
import subprocess
from math import atan, cos, radians, sin, tan
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import preview

ROOT=preview.ROOT
TYPEFACE='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
LIGHT={
    'day': ((.84,.83,.62),(214,236,249),(88,158,215),(.61,.55,.475)),
    'clear': ((.73,.72,.68),(231,240,245),(111,177,223),(.59,.53,.47)),
    'warm': ((.79,.54,.61),(255,237,206),(106,156,205),(.61,.505,.402)),
    'evening': ((.67,.42,.71),(249,216,201),(102,126,190),(.606,.46,.396)),
    'hall': ((.88,.125,.66),(130,155,182),(119,151,189),(.56,.518,.488)),
    'cool': ((.74,.11,.75),(122,157,178),(101,138,177),(.539,.519,.485)),
    'snow': ((.76,.65,.67),(225,234,244),(115,162,211),(.57,.527,.476)),
}

# Eye offset, height, distance on the track axis, horizontal lens, position
# of the centre of the driver's windscreen as a fraction of the image.
LENS={
    'track': (10.91,2.39,17.1,32.2,.265),
    'profile': (11.78,3.18,15.4,34.1,.262),
    'rapid': (10.46,2.13,18.97,29.3,.259),
    'deck': (10.51,3.53,18.3,31.4,.258),
    'low': (10.56,1.89,16.4,34.1,.263),
    'hall': (11.97,2.24,16.55,31.6,.314),
    'stop': (10.74,2.75,17.97,31.4,.321),
}
# Named lines get carefully varied settings. Scenery is illustrative, not a
# claim to reproduce any particular section of a city's real railway.
SETTINGS={
    'tp301':('deck',-1,'river','clear'),
    'tp381':('stop',1,'hall','cool'),
    'khred':('profile',1,'bay','warm'),
    'tyexp':('rapid',-1,'district','clear'),
    'tyloc':('deck',1,'canal','day'),
    'tcgreen':('track',1,'park','day'),
    'bj1': ('hall', 1,'hall','hall'),
    'bj2': ('rapid', -1,'city','warm'),
    'bj14':('profile', 1,'canal','day'),
    'bj19':('low', -1,'district','clear'),
    'bj16':('low', -1,'district','clear'),
    'sh1': ('track', 1,'district','day'),
    'sh2': ('hall', -1,'hall','cool'),
    'sh11':('deck', 1,'river','day'),
    'sh14':('profile', -1,'park','warm'),
    'sh18':('profile', -1,'park','warm'),
    'gz1': ('track', -1,'park','day'),
    'gz3': ('stop', 1,'stop','clear'),
    'gz18':('rapid',-1,'river','warm'),
    'sz1': ('profile', 1,'district','day'),
    'sz11':('deck', -1,'bay','clear'),
    'hkm': ('stop', -1,'hall','hall'),
    'hkq': ('track', 1,'bay','day'),
    'cd1': ('stop', 1,'hall','cool'),
    'cd7': ('deck', -1,'canal','warm'),
    'cd18':('deck', -1,'canal','warm'),
    'cq1': ('profile', 1,'river','clear'),
    'cq10':('track', -1,'hill','warm'),
    'cq6': ('track', -1,'hill','warm'),
    'hz1': ('rapid', 1,'canal','warm'),
    'hz19':('hall', -1,'stop','day'),
    'nj1': ('profile', -1,'district','warm'),
    'su1': ('track', 1,'canal','clear'),
    'wx1': ('deck', -1,'canal','evening'),
    'wh2': ('profile', 1,'spring','day'),
    'wh6': ('track', -1,'river','clear'),
    'wh7': ('track', -1,'river','clear'),
    'tj1': ('deck', -1,'city','warm'),
    'sjz1':('low', 1,'park','day'),
    'qd3': ('rapid', 1,'bay','clear'),
    'jn1': ('track', -1,'hill','day'),
    'sy1': ('profile', -1,'rust','warm'),
    'dl2': ('deck', 1,'bay','day'),
    'heb1':('track',-1,'winter','snow'),
    'cc1': ('profile', 1,'winter','snow'),
    'xa2': ('stop', 1,'hall','hall'),
    'lz1': ('track', -1,'river','warm'),
    'wl1': ('rapid', 1,'hill','clear'),
    'zz1': ('track', 1,'city','day'),
    'ty2': ('profile', -1,'rust','warm'),
    'ly1': ('rapid', 1,'spring','clear'),
    'xm1': ('track', -1,'bay','clear'),
    'fz1': ('low', 1,'park','warm'),
    'cs2': ('deck', 1,'river','warm'),
    'nc1': ('stop', -1,'stop','day'),
    'hf1': ('rapid', 1,'district','clear'),
    'km1': ('profile', -1,'spring','clear'),
    'gy1': ('rapid', 1,'hill','day'),
    'nn1': ('track', 1,'park','day'),
    'fs2': ('track', -1,'district','clear'),
    'dg2': ('hall', 1,'hall','cool'),
    'nb1': ('deck', -1,'river','day'),
    'sx1': ('profile', 1,'canal','warm'),
    'cz1': ('low', -1,'city','day'),
    'gz5': ('hall', 1,'hall','cool'),
    'cd3': ('track', 1,'park','clear'),
    'xz1': ('rapid', 1,'rust','warm'),
    'nt1': ('deck', -1,'bay','clear'),
    'hh1': ('track', -1,'winter','snow'),
    'wzs1':('profile', 1,'hill','day'),
    'nj2': ('track', 1,'spring','warm'),
    'su2': ('deck', -1,'canal','clear'),
    'wx2': ('rapid', 1,'river','day'),
}

def track(sc, elevated, overhead, station):
    b,beam=sc.box,sc.beam
    grey, steel, cable = (165,170,173),(127,136,141),(42,51,62)
    b(0,-.34,-44,5.9,.43,116,grey,2)
    b(0,-.114,-44,3.61,.086,116,(154,148,141),2)
    b(0,-.071,-44,.53,.014,116,(122,123,122),2)
    for d in [-1,1]:
        if d==1 or not station:
            b(d*2.38,-.017,-44,.72,.214,116,(193,197,188),3)
            b(d*2.827,.008,-44,.16,.32,116,(201,205,199))
            b(d*2.833,-.41,-44,.16,.126,116,(123,132,141))
            for l in [-.149,.148]:
                b(d*2.38+l,.091,-44,.014,.012,116,(119,127,135))
            for z in range(-74,10,2):
                b(d*2.38,.092,z,.72,.011,.015,(118,126,136))
        x=.75*d
        b(x,.074,-44,.158,.023,116,(125,102,95))
        b(x,.104,-44,.041,.068,116,(112,88,78))
        b(x,.159,-44,.078,.042,116,(176,176,170),1)
    for z in np.arange(-85,10,.625):
        b(0,-.031,z,2.51,.106,.268,(172,166,159),3)
        for x in [-.75,.75]:
            b(x,.039,z,.355,.042,.216,(84,79,76))
            for k in (-1,1):
                b(x+k*.121,.064,z,.052,.061,.096,(76,71,66))
    if elevated:
        b(0,-.96,-44,4.52,.84,116,(168,172,181),3)
        b(0,-1.49,-44,3.92,.237,116,(136,145,151))
        for z in range(5,-90,-14):
            b(0,-1.858,z,4.82,.53,1.9,(183,181,166))
            b(0,-2.409,z,3.91,.61,1.7,(160,165,165))
            b(0,-5.083,z,2.37,4.76,1.54,(179,180,177))
            b(0,-7.4,z,3.91,.88,2.35,grey)
    beam((-1.75,-.17,9),(-1.31,-.42,9),.03,cable)
    # A rigid conductor in stations, conventional suspended wire outside.
    if overhead:
        b(0,5.388,-44,.023,.016,116,cable)
        if station:
            b(0,5.448,-44,.095,.103,116,steel)
            for z in range(-80,11,6):
                b(0,5.732,z,.082,.47,.08,cable)
            return
        for z in range(12,-100,-29):
            for x in (-2.823,-2.61):
                b(x,3.52,z,.05,7.38,.24,steel)
            b(-2.72,3.52,z,.177,7.38,.056,steel)
            b(-2.72,.33,z,.52,.87,.54,(123,136,144))
            b(-2.72,1.024,z,.32,.18,.29,(235,191,64))
            beam((-2.7,6.96,z),(.45,6.14,z),.079,steel)
            beam((-2.7,5.18,z),(-.79,6.48,z),.078,steel)
            beam((-1.67,5.90,z),(0,5.41,z),.046,steel)
            for j in range(6):
                b(-2.42+j*.07,6.887-j*.018,z,.032,.17,.2,(70,75,79))
            def wire(i):
                return (0,5.75+.42*((i-4)/4)**2,z-i*29/8)
            for i in range(8):
                beam(wire(i),wire(i+1),.020,cable)
                _,y,depth=wire(i)
                b(0,(y+5.39)/2,depth,.014,y-5.39,.014,cable)
    else:
        b(-1.202,.273,-44,.108,.083,116,(129,124,115))
        b(-1.202,.343,-44,.21,.066,116,(242,213,113))
        for z in range(-72,10,2):
            b(-1.225,.104,z,.211,.23,.179,(97,95,97))
            b(-1.232,.189,z,.264,.059,.247,(150,148,141))


def grove(sc,rng,setting,ground):
    b=sc.box
    treecolors={
        'winter':[(32,73,69),(61,99,93),(43,82,74)],
        'rust':[(224,139,53),(137,112,55),(191,69,34),(163,128,54),(209,172,61)],
        'spring':[(227,147,171),(255,191,198),(239,160,176),(154,180,109),(102,147,79)],
        'park':[(76,138,69),(43,112,79),(81,149,96),(128,165,74)]
    }
    colors=treecolors.get(setting,treecolors['park'])
    for j in range(53):
        x=rng.randint(-35,-9)
        z=rng.randint(-84,5)
        h=rng.randint(4,9)
        tone=rng.choice(colors)
        b(x,ground+h*.39,z,.7,h*.79,.7,(102,78,56),3)
        if setting=='winter':
            for k in range(4):
                w=4-k
                b(x,ground+h-3+k,z,w,1,w,tone,4)
                b(x,ground+h-2.411+k,z,w,.177,w,(244,247,250),3)
        else:
            for k in range(5):
                w=3 if k<4 else 2
                b(x+rng.randint(-1,1),ground+h+k*.6-1.45,z+rng.randint(-1,1),w,1.7,w,tone,4)
    if setting in treecolors:
        for z in range(-61,10,2):
            b(-4.6,ground+.168,z,2,.47,2,(113,147,76),4)
            b(-3.15,.53,z,.11,1.29,.068,(122,142,148))
        for y in (.17,.694,1.1):
            b(-3.178,y,-22,.063,.059,70,(156,166,169))
        if setting=='winter':
            for x in (-4.49,3.50):
                b(x,-.152,-36,1.62,.296,94,(240,247,254),3)
        else:
            for _ in range(320):
                x,z=rng.uniform(3.04,8),rng.uniform(-39,9)
                h=rng.uniform(.08,.428)
                b(x,ground+h/2,z,.109,h,.116,rng.choice(colors),4)
                if rng.random()<.11:
                    b(x,ground+h,z,.12,.14,.12,rng.choice([(243,210,96),(248,248,246)]))


def towers(sc,rng,ground,water,high):
    b=sc.box
    for row in (1,0):
        x0=(-47 if water else -30)-row*29
        for z0 in range(-150,7,11):
            x=x0+rng.randint(-5,5)
            z=z0+rng.randint(-2,2)
            w=rng.randint(6,10)
            levels=rng.randint(6,15 if row else 10)
            if not high: levels=round(levels*.65)
            rise=rng.choice((1.7,1.9,2.0))
            h=levels*rise
            stone=rng.choice([(165,179,191),(226,212,197),(184,192,200),(187,204,215),(153,166,182)])
            glass=rng.choice([(90,127,158),(100,143,169),(74,112,147),(112,144,167)])
            b(x,ground+h/2,z,w,h,w,stone)
            b(x,ground+h+.46,z,w*.52,.92,w*.66,(136,156,168))
            for floor in range(levels):
                y=ground+.79+floor*rise
                b(x,y,z,w+.073,rise*.61,w+.073,glass)
                if row==0 and rng.random()<.15:
                    b(x+w*.5+.047,y,z-w*.28,.023,.66,w*.18,(245,216,141),6)
            step=rng.choice((2,2,3))
            for a in range(1,w,step):
                b(x+w/2+.043,ground+h/2,z-w/2+a,.16,h-.31,.21,stone)
                b(x-w/2+a,ground+h/2,z+w/2+.043,.21,h-.31,.16,stone)
            if rng.random()<.39:
                b(x,ground+h+2.2,z,.082,3.8,.082,(124,138,148))
                b(x,ground+h+4.1,z,.28,.24,.29,(250,89,67),6)


def outside(sc,rng,setting,ground):
    b=sc.box
    water=setting in ('river','bay','canal')
    city=setting in ('city','district','stop')
    if water:
        b(0,ground-.49,-43,370,.98,345,(76,163,206),1)
        b(-101,ground-.055,-47,132,.5,340,(122,157,94),3)
        b(-34,ground+.36,-47,2,.75,340,(185,180,164),2)
        for i in range(104):
            b(rng.randint(-35,16),ground+.013,rng.randint(-61,1),rng.uniform(.5,2.6),.024,.23,
              rng.choice(((122,200,225),(154,214,237),(84,168,211))))
        if setting=='river':
            # A cable-stayed crossing on the opposite bank.
            for z in (-26,-60):
                for x in (-30.07,-28.22):
                    b(x,ground+9.5,z,.57,19,1.122,(213,213,208),3)
                    for i in range(7):
                        for k in (-1,1):
                            sc.beam((x,ground+18.48-i*.54,z),(x,ground+6.15,z+k*(14-i*1.83)),
                                    .052,(222,224,209))
                b(-29.145,ground+17.64,z,2.32,.39,1.02,(218,217,208))
            b(-29.14,ground+5.96,-40,3.05,.56,118,(164,164,151))
            b(-29.14,ground+6.25,-40,3.26,.128,118,(229,230,218))
    else:
        grass=(226,239,247) if setting=='winter' else (165,153,90) if setting=='rust' else (123,157,77)
        b(0,ground-.57,-42,350,1.12,345,grass,3)
        grove(sc,rng,setting,ground)
    if (water or city) and setting!='canal': towers(sc,rng,ground,water,setting in ('bay','district'))
    if (not city and setting!='bay') or setting=='stop':
        for x in (46,71,101):
            for z in range(-144,23,4):
                h=round((sin(z/13+x)*2+cos(z/16+x*.23)*2+5+rng.uniform(-1,1))*x/49)
                if setting=='hill': h=round(h*1.35)
                if setting=='river': h=round(h*.68)
                b(-x,ground+h/2,z,23,h,4,((75,133,109) if x<70 else (68,117,129)),3)
                if setting=='winter': b(-x,ground+h+.31,z,23,.66,4,(226,242,249),3)
    if setting in ('city','canal','district'):
        # Sound barrier, ribs and a low maintenance railing on the far edge.
        for z in range(-78,10,3):
            b(-2.786,.994,z,.132,2.166,.103,(119,140,150))
            b(-2.826,.975,z-1.5,.043,1.9,2.9,(168,192,201))
            for i in range(3):
                b(-2.792,.46+i*.57,z-1.5,.031,.083,2.9,(200,211,217))
        b(-2.751,2.06,-36,.174,.065,90,(109,129,141))
    for _ in range(34):
        x,z=rng.uniform(-127,-32),rng.uniform(-162,4)
        y=rng.uniform(10,16)
        for k in range(rng.randint(3,7)):
            b(x+rng.uniform(-10,10),y+rng.randrange(3),z+rng.uniform(-8,8),
              rng.uniform(6,11),rng.uniform(.58,1.73),rng.uniform(7,11),(266,263,254),6)

def skyline(sc,key,x,z,top):
    # Small stylised landmarks for selected cards. The silhouettes are built
    # from blocks, in the same perspective and atmosphere as the bridge.
    b=sc.box
    white=(219,225,227)
    pearl=(170,57,86)
    if key in ('sh1','sh11'):
        b(x,-5,z,4,4.2,3.7,(178,189,167),3)
        for off in (-.25,.25):
            b(x+off,(top-6)/2,z,.31,top+2,.32,white)
        for dy,r in [(2.23,.69),(5.1,1.013)]:
            y=top-dy
            for j in range(-4,5):
                w=2*r*(1-(j/4.7)**2)**.5
                b(x,y+j*.22*r,z,.96*w,.221*r,.64*w,pearl if j>=0 else (169,48,81))
                b(x,y+j*.22*r,z,.64*w,.221*r,.96*w,pearl if j>=0 else (163,42,80))
            for j in (-1,0,1):
                b(x,y+j*.088*r,z,1.965*r,.089*r,1.35*r,(86,111,140) if j==0 else white)
                b(x,y+j*.088*r,z,1.35*r,.089*r,1.965*r,(86,111,140) if j==0 else white)
        for j in range(5):
            b(x,top-j*.375,z,.08+j*.033,.38,.08+j*.033,pearl if j%2==0 else white)
        b(x,top-1.26,z,.519,.427,.517,white)
        b(x,top-1.24,z,.537,.169,.542,(126,138,166))
        for i in (-1,1):
            sc.beam((x+i*1.636,-3,z),(x+i*.52,top-5.49,z),.31,white)
    elif key=='gz18':
        b(x,-5,z,5,4.2,3.97,(166,169,146),3)
        for j in range(25):
            y=top-1.57-j*.32
            w=1.06+.0078*(j-8)**2
            b(x,y,z,w,.328,w,(148,168,184))
            b(x,y,z,w+.036,.065,w+.036,(201,207,209))
        for j in range(8):
            l=j/7-.5
            sc.beam((x+l*1.59,top-1.47,z+.81),(x-l*3.4,-3,z+1.74),.045,white)
            sc.beam((x+.81,top-1.47,z+l*1.59),(x+1.74,-3,z-l*3.4),.045,white)
        b(x,top-.78,z,.169,1.59,.169,white)
        b(x,top,z,.147,.226,.147,pearl)


def platform(sc,card,setting,sign_x):
    """The camera looks over the track. The island platform is on the far side."""
    b=sc.box
    tunnel=setting=='hall'
    ink=(33,50,64)
    metal=(120,137,146)
    tile=(225,228,230)
    color=bytes.fromhex(card['color'].lstrip('#'))[:3]
    light=(366,390,422)
    overhead=card.get('panto',False)
    ceiling=5.98 if overhead else 5.18
    # Full-height platform and tactile strips.
    b(-6.418,.36,-37,9.57,1.096,98,(105,116,124),3)
    b(-6.412,.954,-37,9.58,.092,98,(198,204,205),1)
    b(-1.693,.934,-37,.193,.112,98,(176,182,184))
    for x,w,c in [(-1.632,.034,ink),(-1.76,.17,(249,205,67)),(-1.903,.045,ink),
                  (-2.236,.32,(227,186,54)),(-3.739,.043,(126,137,147)),(-5.67,.09,metal)]:
        b(x,1.008,-37,w,.017,98,c)
    for z in range(-67,11,1):
        b(-5.608,1.001,z,7.94,.006,.013,(92,103,119))
        for j in (0,.21,.41):
            b(-1.624,.932,z+j,.022,.109,.12,ink)
            b(-1.625,.932,z+.55+j,.024,.109,.12,(255,209,56))
    b(-1.625,.627,-37,.072,.083,98,(100,105,97))
    for y in (.499,.583,.699):
        b(-1.579,y,-37,.11,.049,98,(54,60,65))
    if tunnel:
        # The concourse is cut away toward the camera, preserving soft fill light.
        b(-1.4,ceiling+.22,-33,19.2,.44,108,(145,160,169))
        b(-11.125,3.44,-37,.22,5.05,98,(191,206,211))
        b(0,2.3,-80.3,34,19,.62,ink)
        for y in [1.37,2.12,2.87,3.62,4.37]:
            b(-10.991,y,-37,.041,.023,98,(135,150,156))
        for y,w,c in [(1.17,.34,(77,96,110)),(2.66,.29,color),(2.94,.048,color),
                      (4.395,.623,(57,72,78)),(4.254,.024,light)]:
            b(-10.964,y,-37,.053,w,98,c,6 if c==light else 0)
        for z in range(-74,12,2):
            b(-10.981,2.81,z,.029,3.53,.021,(139,154,158))
        b(9.23,-.45,-35,14.2,.48,98,(131,146,155),3)
        b(4.6,-.043,-35,1.83,.356,98,(102,117,126),3)
    else:
        b(-5.84,ceiling+.05,-36,11.12,.22,95,(205,210,215))
        b(-10.74,1.55,-36,.27,1.16,95,(194,200,203))
        for y in (2.24,2.57):
            b(-10.707,y,-36,.047,.058,95,(123,143,149))
        for z in range(-80,10,2): b(-10.697,2.46,z,.092,.784,.083,(108,128,138))
    # Slatted ceiling, linear light rails, transverse roof frames and tile-clad columns.
    for i in range(42 if tunnel else 22):
        x=-10.916+i*.455
        b(x,ceiling-.121,-37,.332,.226,98,(193,192,186) if i%2 else (196,202,208))
    for x in ((-9.19,-6.423,-3.035,-1.223,1.73,3.62,5.7,7.49) if tunnel else (-9.19,-6.423,-3.035,-1.223)):
        b(x,ceiling-.268,-37,.43,.17,98,(91,100,108))
        b(x,ceiling-.351,-37,.292,.062,98,light,6)
    for z in np.arange(-77.42,9,6):
        b(-6.125,ceiling-.166,z,10.12,.442,.25,(139,150,157))
        b(-5.10,(ceiling+1)/2,z,.825,ceiling-1,.928,tile)
        for y in (1.245,1.861,2.478,3.09,3.709,4.329):
            b(-5.10,y,z,.842,.017,.946,(118,131,138))
        for y,h,c in [(1.107,.213,(66,90,104)),(2.75,.43,color),(3.046,.053,color),
                      (ceiling-.541,.14,(97,111,124)),(ceiling-.343,.25,tile)]:
            b(-5.10,y,z,.926,h,1.038,c)
        for x in (-5.489,-4.711):
            b(x,2.468,z+.468,.046,2.885,.038,metal)
        if tunnel: b(-5.101,ceiling-.698,z+.494,.646,.123,.042,light,6)
        # Two benches between consecutive pillars, small arm rests and ribbed steel seats.
        for x in (-6.283,-4.093):
            for y in (1.384,1.456):
                b(x,y,z-2.918,.686,.064,2.24,(150,167,177))
            b(x-.31,1.679,z-2.918,.064,.399,2.26,(131,143,157))
            for s in (-1,1):
                b(x,1.181,z-2.918+s*.874,.427,.363,.105,(92,114,127))
                b(x,1.56,z-2.918+s*1.11,.507,.28,.041,metal)
    # Hanging station name lightbox. -4.64 is ahead of the nearest column.
    bx,by,bz=sign_x,3.767,-4.64
    for dx in (-1.515,1.515):
        b(bx+dx,(ceiling+by)/2,bz,.072,ceiling-by,.072,metal)
        b(bx+dx,ceiling-.221,bz,.302,.347,.24,metal)
    b(bx,by,bz,3.942,.871,.239,ink)
    b(bx,by-.424,bz,3.864,.058,.264,color)
    return (bx*sc.side,by+.011,bz+.124)


def sign(cars,atlas,card,pos):
    # Append a zero-bleed strip to the in-memory preview atlas. Existing model
    # coordinates retain their original pixel locations. The pack is untouched.
    w,h=atlas.size
    sign_w,sign_h=512,112
    strip=Image.new('RGBA',(w,h+sign_h+4),(27,40,48,255))
    strip.paste(atlas)
    pen=ImageDraw.Draw(strip)
    accent=tuple(bytes.fromhex(card['color'].lstrip('#'))[:3])
    line=str(card['line'])
    via=card['via'] or [card['dest']]
    name=min(via,key=lambda n:abs(len(n)-3))
    pen.rounded_rectangle((9,h+9,105,h+105),radius=11,fill=accent)
    shade='#10232d' if sum(accent)>515 else '#fcfcf7'
    def font(n):
        return ImageFont.truetype(TYPEFACE,n,index=2)
    pen.text((56,h+53),line,fill=shade,font=font(min(82,82//max(1,len(line))+6)),anchor='mm')
    pen.text((302,h+54),name,fill='#fbfcf8',font=font(min(77,377//len(name))),anchor='mm')
    cars[:,4:15:5]=1-(1-cars[:,4:15:5])*h/strip.height
    x,y,z=pos
    quad=np.asarray([(x+1.885*a,y+.383*b,z,(sign_w*.5*(1+a)+1)/w,
                      1-(h+2+sign_h*.5*(1-b))/strip.height)
                     for a,b in [(-1,1),(-1,-1),(1,-1),(1,1)]],dtype=np.float32)
    faces=np.zeros((2,19),dtype=np.float32)
    faces[:,:15]=quad[[[0,1,2],[0,2,3]]].reshape(2,15)
    faces[:,18]=11
    atlas.close()
    return np.concatenate((cars,faces)),strip


def frame(vehicles,card,renderer,width=1170,samples=8,preset=None):
    rng=random.Random('metro:'+card['key'])
    fallback=(rng.choice(('track','profile','deck','rapid')),rng.choice((-1,1)),
              rng.choice(('city','park','river','district')),rng.choice(('day','warm','clear')))
    lens,side,setting,sky=preset or SETTINGS.get(card['key'],fallback)
    x,y,z,fov,center=LENS[lens]
    eye=np.asarray((x*side,y,z))
    yaw=atan(x/z)-atan((1-2*center)*tan(radians(fov)/2))
    tilt=atan((y-1.96)/np.hypot(x,z))-.004
    target=eye+np.asarray((-side*sin(yaw)*cos(tilt),-sin(tilt),-cos(yaw)*cos(tilt)))
    sc=preview.Scenery(side)
    station=setting in ('hall','stop')
    elevated=setting in ('city','district','bay','canal','river','hill','stop')
    track(sc,elevated,card.get('panto',False),station)
    if setting!='hall':
        ground=-6.9 if elevated else -.267
        outside(sc,rng,setting,ground)
        if card['key'] in ('sh1','sh11','gz18'):
            depth=z+24
            sx=x-depth*tan(yaw+atan(.816*tan(radians(fov)/2)))
            top=y+(depth*cos(yaw)+(x-sx)*sin(yaw))*(tan(radians(fov)/2)/2.25*.823-tilt)
            skyline(sc,card['key'],sx,-24,top)
    if station:
        sign_x=x-(z+4.64)*tan(yaw+atan(.758*tan(radians(fov)/2)))
        pos=platform(sc,card,setting,sign_x)
    (sx,sy,sz),horizon,zenith,tint=LIGHT[sky]
    lighting=((side*sx,sy,sz),horizon,zenith,tint)
    consist=[car['id'] for car in card['formation'][:3]]
    cars,atlas=preview.train(vehicles,consist,card)
    preview.obj.cache_clear()
    if station:
        cars,atlas=sign(cars,atlas,card,pos)
    try:
        return preview.draw(renderer,width,round(width/2.25),samples,eye,target,fov,lighting,cars,atlas,sc)
    finally:
        atlas.close()


def sheet(cards,path):
    w,h,cols,margin,caption=360,160,4,6,32
    rows=(len(cards)+cols-1)//cols
    out=Image.new('RGB',((w+margin)*cols+margin,(h+caption+margin)*rows+margin),'#e5ecf0')
    pen=ImageDraw.Draw(out)
    font=ImageFont.truetype(TYPEFACE,15,index=2)
    for i,c in enumerate(cards):
        x,y=margin+i%cols*(w+margin),margin+i//cols*(h+caption+margin)
        with Image.open(ROOT/c['image']) as image:
            out.paste(image.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        pen.rectangle((x,y+h,x+w-1,y+h+caption-1),'white')
        pen.rectangle((x,y+h,x+6,y+h+caption-1),'#'+c['color'].lstrip('#'))
        pen.text((x+16,y+h+caption*.46),c['label']+'  '+c['model'],fill='#112c43',anchor='lm',font=font)
        pen.text((x+w-8,y+h+caption*.46),c['key'],fill='#596f80',anchor='rm',font=font)
    out.save(path,quality=93)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--width',type=int,default=1170)
    cli.add_argument('--samples',type=int,default=8)
    cli.add_argument('--only',nargs='+')
    cli.add_argument('--sheet',type=Path)
    cli.add_argument('--sheet-only',action='store_true')
    cli.add_argument('--renderer',type=Path,help='Optional existing preview_render executable')
    args=cli.parse_args()
    os.environ.setdefault('OMP_NUM_THREADS','2')
    cards=json.loads((ROOT/'gallery/catalog.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
    if args.only:
        missing=set(args.only)-{c['key'] for c in cards}
        if missing: cli.error('Unknown keys: '+', '.join(sorted(missing)))
    if not args.sheet_only:
        data=json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text('utf8'))
        vehicles={v['id']:v for v in data['vehicles']}
        with TemporaryDirectory() as tmp:
            renderer=args.renderer or Path(tmp)/'renderer'
            if not args.renderer:
                subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-std=c++17',
                                Path(__file__).with_name('preview_render.cpp'),'-o',renderer],check=True)
            for i,c in enumerate(cards,1):
                if args.only and c['key'] not in args.only: continue
                shot=frame(vehicles,c,renderer,args.width,args.samples)
                shot.save(ROOT/c['image'],quality=95,subsampling=0,optimize=True)
                print(f"{i}/{len(cards)}  {c['key']}",flush=True)
    if args.sheet:
        sheet(cards,args.sheet)


if __name__=='__main__':
    main()
