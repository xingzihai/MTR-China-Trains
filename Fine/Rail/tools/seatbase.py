"""Open steel seat mounting frames and end fittings for the intercity fleet.

Local +t points towards the seat back. The passenger sockets, latches and
pedals are model details, and do not change MTR's floor or seat behaviour.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from PIL import Image,ImageDraw
from detail.parts import I,side,end,tile,material,label,screws


def _outlet(usb):
    im=material('414854','metal',218,91,.46)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,217,90),11,outline='#242b31',width=6)
    d.rounded_rectangle((5,4,212,85),8,outline='#aab2ba',width=2)
    d.rounded_rectangle((18,12,108,78),6,'#1d252c',outline='#adb4ba',width=2)
    for x in (49,78):
        d.rounded_rectangle((x-9,23,x+9,29),2,'#070e14')
    d.line((63,38,63,51),'#03090d',6)
    for x,s in ((45,-1),(81,1)):
        d.line((x,51,x-s*6,65),'#020809',6)
    d.ellipse((121,21,128,28),'#9debc9')
    label(d,165,23,'AC 220 V',15,'#f4f5ea',74)
    if usb:
        for x in (132,169):
            d.rounded_rectangle((x-2,45,x+29,61),3,fill='#0d1921',outline='#bac4cb',width=2)
            d.line((x+3,56,x+24,56),'#5c9db1',4)
        label(d,164,74,'USB',11,'#ede8dd')
    else:
        for j in range(4):
            d.line((132,44+j*8,197,44+j*8),'#242a32',4)
    screws(d,[(11,46),(207,46)],2)
    return im


def _pivot(first):
    im=material('6a625d' if first else '515d6c','metal',210,88,.38)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,208,86),10,outline='#28333d',width=4)
    d.rounded_rectangle((6,6,203,80),7,outline='#9c9f9d',width=2)
    for x in (40,164):
        d.ellipse((x-19,23,x+19,61),fill='#202b36',outline='#929ca2',width=2)
        d.ellipse((x-12,29,x+12,53),fill='#8d9396',outline='#d7d6d1',width=2)
        d.line((x-7,39,x+7,44),'#3c4146',3)
    for x in range(78,133,8):
        d.rounded_rectangle((x,19,x+4,67),2,fill='#26313c')
    return im


def _grille():
    im=material('bdc1c0','metal',271,73,.36)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,270,72),outline='#828784',width=2)
    for y in (14,29,44,59):
        d.rounded_rectangle((18,y-3,253,y+3),3,fill='#4d585e')
        d.line((21,y+5,250,y+5),'#f0ebe4',2)
    screws(d,[(10,15),(10,58),(261,15),(261,58)],2)
    return im


def install(m,s,z,d,lo,hi,count,first):
    key=m.profile.get('key','')
    def box(x,y,t,X,Y,T,c):
        m.box(s*x,y,z+d*t,s*X,Y,z+d*T,c,I)
    def point(x,y,t):
        return (s*x,y,z+d*t)
    # Rounded castings secured to the floor and tied by two transverse beams.
    for x in (lo+.163,hi-.164):
        box(x-.058,1.002,-.179,x+.058,1.034,.166,'4a535c')
        for t in (-.138,.128):
            m.disc(point(x,1.035,t),(0,1,0),.017,'989fa2',I,6)
        profile=[(1.029,-.094),(1.052,-.099),(1.225,-.057),(1.311,-.107),
                 (1.338,-.112),(1.338,.137),(1.296,.131),(1.056,.079),(1.029,.079)]
        # Triangulate the small concave shoulder explicitly.
        loops=[]
        for q in (-1,1):
            p=[point(x+q*.036,y,t) for y,t in profile]
            for indices in ((0,1,2,8),(8,2,6,7),(2,3,6),(3,4,5,6)):
                m.face([p[i] for i in indices],'727b80',I,(s*q,0,0))
            loops.append(p)
        a,b=loops
        for j,(y,t) in enumerate(profile):
            Y,T=profile[j-1]
            m.face([a[j-1],a[j],b[j],b[j-1]],'414850' if j in (2,7) else '505961',I,
                   (0,t-T,d*(Y-y)))
    box(lo+.026,1.321,-.183,hi-.032,1.389,.21,'434d57')
    box(lo+.04,1.312,-.176,hi-.042,1.33,-.131,'7e898e')
    box(lo+.037,1.305,.139,hi-.039,1.333,.193,'666f75')
    m.face(side(-s,z,1.356,.249,.063,s*(lo+.024)),None,I,uv=tile(m,'seat pivots',_pivot,first))
    # Under-seat module is visible from the passenger's side only.
    if key.startswith(('cr400','cr300','cr200j','crh380')):
        x=lo+(hi-lo)/count
        box(x-.099,1.251,-.204,x+.099,1.365,-.091,'36414a')
        m.face(end(-d,z-.205*d,1.309,.185,.097,s*x),None,I,
               uv=tile(m,'power',_outlet,key.startswith(('cr400','cr300'))))
    if key.startswith(('cr400','cr300','crh')):
        # Seat rotation release under the aisle end.
        box(lo+.071,1.112,.029,lo+.159,1.149,.067,'4f545e')
        box(lo+.041,1.091,.006,lo+.104,1.125,.097,'767e84')
        box(lo+.044,1.123,.009,lo+.106,1.13,.095,'d19240')
    box(1.289,1.026,-.399,1.337,1.204,.399,'b6b7ae')
    m.face(side(-s,z,1.118,.63,.151,s*1.288),None,I,uv=tile(m,'wall convector',_grille))


def hinge(m,s,z,d,x,w,first):
    """Armrest post, outboard recline pivot, backrest footrest hinge."""
    def box(a,b,h,A,B,H,c):
        m.box(s*a,b,z+d*h,s*A,B,z+d*H,c,I)
    box(x+.004,1.381,.092,x+.036,1.625,.156,'76818a')
    m.disc((s*(x+.003),1.6,z+.129*d),(-s,0,0),.019,'c1c4c3',I,8)
    if first:
        for u in (x+.055,x+w-.055):
            box(u-.012,1.364,.176,u+.012,1.393,.316,'606871')


def fixed(m,s,z,edge,top,wall=1.29,oxygen=False):
    """Non-rotating coaches. Retain a sealed manifold for oxygen stock."""
    def box(a,y,t,A,Y,T,col):
        m.box(s*a,y,z+t,s*A,Y,z+T,col,I)
    steel='747a75'
    dark='414c4f'
    if oxygen:
        box(edge+.062,1.011,-.179,wall-.081,top,.199,'515f60')
        box(edge+.086,1.,-.143,wall-.082,1.062,.142,dark)
        for t in (-.139,.16):
            box(edge+.058,1.045,t,edge+.067,top-.016,t+.012,steel)
            for y in (1.077,top-.065):
                m.disc((s*(edge+.057),y,z+t+.006),(-s,0,0),.009,'c7cfbe',I,n=6)
        return
    # Twin folded U sections. Seat pitch and table leg room stay unchanged.
    for x in (edge+.134,wall-.169):
        box(x-.042,1.001,-.153,x+.041,1.032,.153,dark)
        for d in (-1,1):
            box(x-.022,1.03,d*.073,x+.022,top-.019,d*.108,steel)
            m.disc((s*x,1.033,z+d*.13),(0,1,0),.014,'b5afa0',I,n=6)
        box(x-.03,top-.049,-.153,x+.029,top,.153,'505a5d')
    for d in (-1,1):
        box(edge+.023,top-.034,d*.145,wall-.012,top+.002,d*.177,dark)
    box(edge+.022,top-.039,-.18,edge+.043,top,.18,steel)
    for t in (-.137,.137):
        m.disc((s*(edge+.021),top-.019,z+t),(-s,0,0),.01,'d2cbba',I,7)


def brace(m,s,z,edge,top,post):
    """Raked steel cantilever, recessed hinge and through bolts."""
    x=edge+.109
    m.box(s*(edge+.056),top-.035,z-.042,s*(post+.021),top,z+.042,'817c70',I)
    m.rod((s*x,top-.021,z),(s*(post+.011),top-.312,z),.017,'777d7e',I,n=6)
    m.box(s*(post-.019),top-.338,z-.042,s*(post+.035),top-.277,z+.042,'4b5350',I)
    for zoff in (-.024,.024):
        m.disc((s*(post-.020),top-.31,z+zoff),(-s,0,0),.01,'c7c8be',I,7)
