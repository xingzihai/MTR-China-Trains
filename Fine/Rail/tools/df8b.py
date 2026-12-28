"""DF8B 0154, Qishuyan freight diesel. Engine compartment ahead of the twin fans."""
from math import sin, cos, pi
from df4 import (_skin, _shoulder, lamp, cab, cooler, ENDS, IVORY, BLACK,
                 DARK, SILVER, STEEL, ROOF, PLATE)
from df11 import fuel, pilot
from hxd import clipped, wall_label
from running import coupler

MODELS = {'df8b': (22., 6.)}
BLUE, CREAM, DEEP = '245797','f4eac9','193867'
WHITE, GLASS, RED = 'f8f5e4','263745','cf2234'
NOSE, RIM, TOP = 10.63, 10.555, 10.262
W = 1.111


def desk(key):
    return (9.68, .48, 8.10, BLUE)


def shell(m):
    # Three-part anticlimber, vertical headlight belt and two blue/cream filets.
    rows=[(.952,1.42,10.277,DARK),(1.18,1.42,10.346,DARK),
          (1.34,1.42,10.405,BLUE),(1.495,1.42,10.461,CREAM),
          (1.566,1.42,10.487,BLUE),(1.96,1.42,NOSE,BLUE),
          (2.26,1.42,NOSE,CREAM),(2.33,1.42,10.597,BLUE),
          (2.37,1.42,RIM,CREAM)]
    crown=[(3.625,1.42,TOP),(3.741,1.412,10.228),(3.943,1.318,10.086),
           (4.121,1.129,9.874),(4.23,.856,9.614)]
    _skin(m,rows+_shoulder(crown),W,.313,8.665,2.37,CREAM,9.338)


def lights(m,d):
    fwd,rev=('headlight','taillight') if d==1 else ('taillight','headlight')
    m.rod((0,3.921,d*9.718),(0,3.921,d*10.288),.235,ROOF,n=16)
    lamp(m,0,3.921,d,10.322,.195,fwd)
    m.box(-1.16,3.619,d*(TOP-.028),1.16,3.664,d*(TOP+.094),STEEL)
    m.box(-.578,1.973,d*NOSE,.578,2.247,d*(NOSE+.028),IVORY)
    m.box(-.561,1.988,d*(NOSE+.028),.561,2.233,d*(NOSE+.033),RED)
    def name(x,y,w,h,t):
        m.label([(u*d,v,d*(NOSE+.038)) for u,v in
                 [(x,y+h),(x,y),(x+w,y),(x+w,y+h)]],t,WHITE,RED,font='din')
    name(-.538,2.006,.263,.212,'DF')
    name(-.273,2.006,.105,.143,'8')
    name(-.16,2.006,.123,.212,'B')
    name(-.006,2.006,.541,.212,'0154')
    for s in ENDS:
        m.face([(s*x,y,d*(NOSE+.005)) for x,y in clipped(.641,1.982,1.096,2.236,.038)],
               DEEP,normal=(0,0,d))
        lamp(m,.979*s,2.11,d,NOSE+.045,.107,fwd)
        lamp(m,.755*s,2.11,d,NOSE+.045,.099,rev,True)
        m.rod((.174*s,1.613,d*10.594),(1.135*s,1.613,d*10.594),.015,SILVER,n=5)
        for x in (.186,1.119):
            m.rod((x*s,1.613,d*10.47),(x*s,1.613,d*10.594),.016,STEEL,n=5)
        for x in (.766,.812,.858):
            m.disc((x*s,1.856,d*10.607),(0,-.36,d),.012,IVORY,n=8)
        m.box(s*.436,4.213,8.036*d,s*.639,4.31,8.228*d,STEEL)
        m.rod((s*.541,4.329,8.149*d),(s*.541,4.334,8.595*d),.044,STEEL,n=6)
        m.rod((s*.541,4.334,8.553*d),(s*.541,4.334,8.71*d),.091,ROOF,n=8)
        m.disc((s*.541,4.334,8.718*d),(0,0,d),.075,BLACK,n=8)


def flank(m,s):
    def panel(x,points,col):
        m.face([(s*x,y,z) for z,y in points],col,normal=(s,0,0))
    def strip(x,z,y,Z,Y,c):
        panel(x,[(z,y),(Z,y),(Z,Y),(z,Y)],c)
    def louver(z,y,w,h,n,c):
        a,b=z-w/2,z+w/2
        panel(1.425,clipped(a,y,b,y+h,.033),DARK)
        strip(1.429,a+.03,y+.027,b-.03,y+h-.027,BLACK)
        step=(w-.052)/n
        for j in range(n):
            f=a+.023+j*step
            m.face([(s*x,v,u) for x,v,u in [(1.44,y+.034,f),(1.44,y+h-.032,f),
                    (1.459,y+h-.032,f+.632*step),(1.459,y+.034,f+.632*step)]],
                   c,normal=(s,0,0))
        for v in (.015,h/2,h-.035):
            strip(1.462,a,y+v,b,y+v+.021,c)
    # Removable radiator panels occupy the left bank near the no. 2 cab.
    for i in range(4):
        z=-6.85+1.103*i
        louver(z,2.544,1.026,.998,15,'c1b89f')
        louver(z,1.697,1.026,.495,15,BLUE)
    for i in range(9):
        z=-2.443+1.154*i
        if i in (0,2,3,5,8):
            for x,r,c in [(1.425,.0,DARK),(1.431,.039,STEEL),(1.436,.064,GLASS)]:
                panel(x,clipped(z-.405+r,2.647+r,z+.405-r,3.489-r,.087-r*.51),c)
            panel(1.442,[(z-.326,3.099),(z+.326,3.259),(z+.326,3.383),(z-.326,3.383)],'415c69')
        else:
            louver(z,2.666,.895,.828,12,'c1b89f')
        if i in (1,2,6,7,8):
            louver(z,1.746,.913,.413,14,BLUE)
    for z in (-7.51,-2.997,.45,3.91,7.525):
        strip(1.424,z,1.592,z+.017,2.245,DEEP)
        strip(1.424,z,2.488,z+.017,3.615,'bfb6a5')
    m.box(1.415*s,3.602,-7.643,1.459*s,3.661,7.643,ROOF)
    # Cast ballast slabs fitted to the sill, with contrasting short fasteners.
    for k in range(6):
        a=-3.32+1.11*k
        m.box(1.404*s,1.164,a,1.457*s,1.455,a+1.073,DARK)
        strip(1.463,a+.035,1.195,a+1.043,1.413,STEEL)
        for delta in (.105,.969):
            m.disc((s*1.469,1.303,a+delta),(s,0,0),.033,DARK,n=6)
    wall_label(m,s,2.095,1.872,1.323,.143,'最高速度 100 km/h',WHITE,BLUE,x=1.432)
    wall_label(m,s,6.635,1.319,.942,.121,'戚墅堰机车车辆厂',WHITE,PLATE,x=1.434)
    for d in ENDS:
        for z in (7.599,8.598):
            m.box(s*1.314,.41,(z-.029)*d,s*1.388,.982,(z+.029)*d,DARK)
        for i in range(3):
            y=.415+i*.245
            m.box(s*1.328,y,7.577*d,s*1.453,y+.047,8.634*d,STEEL)
            strip(1.46,7.616*d,y+.029,8.576*d,y+.044,SILVER)
        wall_label(m,s,9.378*d,1.857,1.179,.236,'DF8B 0154',IVORY,BLUE,'din',x=1.433)
        wall_label(m,s,9.378*d,1.677,.674,.106,'京 局 丰 段',IVORY,BLUE,x=1.433)
        wall_label(m,s,8.633*d,3.233,.117,.166,'Ⅰ' if d>0 else 'Ⅱ',BLUE,CREAM,x=1.434)


def top(m):
    for z in (-6.109,-4.066):
        cooler(m,z)
    for z in (-7.613,-5.108,-2.994,.335,3.979,6.342,7.612):
        for s in ENDS:
            pts=[(0,4.244),(.857,4.244),(1.139,4.133),(1.331,3.952),(1.427,3.742)]
            for (x,y),(u,v) in zip(pts,pts[1:]):
                m.face([(x*s,y,z-.028),(x*s,y,z+.028),(u*s,v,z+.028),(u*s,v,z-.028)],
                       STEEL,normal=(0,1,0))
    for s in ENDS:
        m.box(s*.814,4.229,-7.586,s*.856,4.275,7.586,STEEL)
        for i in range(4):
            a=-2.79+i*1.731
            def hatch(t,T,v,c):
                def p(d,z):
                    return (s*(1.318-.189*d+v),3.943+.178*d,z)
                m.face([p(t,a),p(T,a),p(T,a+1.244),p(t,a+1.244)],c,normal=(s,1,0))
            hatch(.021,.99,.007,DARK)
            for j in range(4):
                hatch(.048+j*.237,.155+j*.237,.016,ROOF)
    for z in (-1.929,2.553):
        m.box(-.716,4.23,z-.543,.716,4.337,z+.543,STEEL)
        m.box(-.511,4.337,z-.362,.511,4.438,z+.362,DARK)
        m.box(-.428,4.438,z-.267,.428,4.447,z+.267,BLACK)
        m.box(-.038,4.447,z-.267,.038,4.469,z+.267,STEEL)
    for z in (4.668,5.744,6.913):
        m.box(-.667,4.23,z-.431,.667,4.293,z+.431,DARK)
        for i in range(7):
            m.box(-.656,4.293,z-.407+.118*i,.656,4.358,z-.336+.118*i,STEEL)


def build(m,key):
    length,_=MODELS[key]
    shell(m)
    top(m)
    fuel(m,True)
    for d in ENDS:
        lights(m,d)
        flank(m,d)
        pilot(m,d,True)
        cab(m,d,RIM,TOP,2.37,8.10,9.68,.313,W,'87989b')
        coupler(m,length,d)
