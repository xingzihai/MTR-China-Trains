"""Dalian HXD3 freight locomotive, six axles, blue and silver livery."""
from math import cos, sin
from freightpower import (steps, lens, underbody, roof, pilot, glazing, carbody, IRON,
                          TYRE, RIM, RED, DARK, WINDOW, SKY, METAL, PALE, BLUE3)
from hxd import wall_label, side_plate, clipped
from running import coupler

# 14.700 m extreme wheelbase less 4.250 m fixed wheelbase.
MODELS={'hxd3':(20.846,5.225)}
ID='HXD3 0426'
WHITE='d5dde1'
BLUE='245397'

def desk(key):
    return 8.773,.447,7.247,BLUE

def side(m,s,end):
    def patch(x,p,c):
        side_plate(m,s,x,p,c)
    def strip(x,y,Y,z,Z,c):
        patch(x,[(z,y),(Z,y),(Z,Y),(z,Y)],c)
    patch(1.425,[(-5.31,1.53),(5.31,1.53),(3.71,3.705),(-3.71,3.705)],PALE)
    wall_label(m,s,1.58*s,2.09,2.245,.848,'和谐',RED,PALE,'serif',1.429)
    wall_label(m,s,-1.51*s,2.17,2.49,.387,ID,RED,PALE,'din',1.429)
    wall_label(m,s,0,1.19,1.15,.193,'上局宁东',PALE,IRON,'serif',1.426)
    # Upper air intakes in diagonal pairs. Leave the centre panel clear.
    for d in (-1,1):
        for j in range(5):
            z=d*(1.26+j*1.226)
            def panel(lo,hi,w,x,c):
                m.face([(s*(1.42-h*.74+x),3.71+h,z+k)
                         for h,k in [(lo,-w),(lo,w),(hi,w),(hi,-w)]],c,normal=(s,1,0))
            panel(.001,.359,.596,.026,'68869e')
            panel(.025,.333,.567,.032,TYRE)
            for i in range(6):
                panel(.031+i*.05,.058+i*.05,.561,.039,'566d7e')
        z=d*7.247
        steps(m,s,z)
        a=d*8.515
        m.rod((s*1.422,3.354,a+d*.414),(s*1.519,3.398,a+d*.483),.024,IRON,n=5)
        m.box(s*1.477,3.024,a+d*.454,s*1.547,3.413,a+d*.507,DARK)
        m.box(s*1.484,3.05,a+d*.448,s*1.533,3.391,a+d*.46,RIM)
        wall_label(m,s,a,2.153,1.092,.18,ID,'e24d44',BLUE,'din',1.428)
        wall_label(m,s,a,1.867,.821,.15,'上局宁东','e24d44',BLUE,'serif',1.428)
        wall_label(m,s,d*5.054,1.206,.906,.134,'120 km/h',PALE,IRON,'din',1.427)
        wall_label(m,s,d*7.917,1.222,.145,.169,'I' if d>0 else 'II',PALE,IRON,'din',1.427)
        for p in (2.25,3.069,5.989):
            q=d*p
            m.box(1.41*s,1.101,q-.17,1.452*s,1.285,q+.17,METAL)
            strip(1.454,1.14,1.235,q-.117,q+.117,TYRE)
        for j in range(7):
            q=d*(.914+1.032*j)
            m.box(1.411*s,1.395,q-.077,1.455*s,1.449,q+.077,DARK)
    m.box(s*1.417,3.659,-7.707,s*1.46,3.699,7.707,BLUE3)

def nose(m,d,end):
    fwd,tail=('headlight','taillight') if d>0 else ('taillight','headlight')
    z=end-.65
    n=(0,0,d)
    def pt(x,y,t):return (x*d,y,d*(z+t))
    def face(points,t,c):
        m.face([pt(x,y,t) for x,y in points],c,normal=n)
    def label(x,y,w,h,text,font='serif'):
        m.label([pt(p,q,.006) for p,q in [(x-w,y+h),(x-w,y),(x+w,y),(x+w,y+h)]],
                text,RED,WHITE,font=font)
    def lamp(x,y,t,r,marker=False):
        lens(m,x*d,y,d,z+t,r,marker,tail if marker else fwd)
    # Headlights under the centre visor, paired marker sockets and louvers.
    m.box(-.331,3.686,d*(z-.632),.331,3.962,d*(z-.317),IRON)
    face(clipped(-.315,3.707,.315,3.947,.031),-.312,TYRE)
    m.box(-.369,3.962,d*(z-.717),.369,3.997,d*(z-.243),METAL)
    for s in (-1,1):
        lamp(s*.134,3.827,-.286,.098)
        lamp(s*.997,1.945,.051,.117)
        lamp(s*.997,1.68,.051,.099,True)
        label(s*.458,2.036,.173,.185,'和' if s<0 else '谐')
        for i in range(9):
            y=1.765+.027*i
            for a in (.126,.402):
                face([(s*x,h) for x,h in ((a,y),(a+.241,y),(a+.241,y+.013),(a,y+.013))],.009,'4a5661')
        for x in (.798,1.173):
            m.rod(pt(s*x,1.636,.028),pt(s*x,2.137,.028),.016,METAL,n=6)
            for h in (1.636,2.137):
                m.rod(pt(s*x,h,-.023),pt(s*x,h,.028),.022,IRON,n=5)
        m.rod(pt(s*.669,3.785,-.523),pt(s*.669,3.785,-.299),.076,METAL,n=8)
        m.disc(pt(s*.669,3.785,-.294),n,.058,TYRE,n=8)
    label(0,1.556,.571,.157,ID,'din')
    y0=2.037
    for t,r,c in ((.011,.199,RIM),(.015,.18,PALE)):
        m.disc(pt(0,y0,t),n,r,c,n=20)
    for i in range(18):
        face([(r*cos(u),y0+r*sin(u)) for r,u in
              [(.136,-.94+i*.279),(.136,-.94+(i+1)*.279),(.1,-.94+(i+1)*.279),
               (.1,-.94+i*.279)]],.021,METAL)
    for a,b,h,H in ((.025,.025,-.11,.028),(.069,.069,.012,.055),(.106,.071,-.139,-.096)):
        face([(-a,y0+h),(a,y0+h),(b,y0+H),(-b,y0+H)],.024,METAL)

def build(m,key):
    length,_=MODELS[key]
    end=length/2
    carbody(m,end,False,BLUE)
    underbody(m,False)
    roof(m,False,True)
    for d in (-1,1):
        side(m,d,end)
        glazing(m,d,end,False)
        nose(m,d,end)
        pilot(m,d,end,False)
        coupler(m,length,d)
