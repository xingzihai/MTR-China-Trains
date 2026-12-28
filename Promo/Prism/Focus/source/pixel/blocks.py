"""Local landmark kits, foliage and railway furniture, built from block instances."""
from math import *

ice='aaffff';top='fdf5ae';rose='ff556e';aqua='5ee0ef';amber='ff9d45';wine='75244a';dark='201948';teal='24788d'
def bank(s,k):
    r=s.rand
    # Dense high cumulus and small wisps, broken into sunlit tiers.
    for x,y,w in [(-13,58,42),(136,76,48),(204,41,57),(326,80,64),(417,59,43)]:
        y+=r.randrange(-21,20)
        g=s.grid(x,1090,0.)
        for m in range(-w,w+1,5):
            dy=max(1,round((w/2)*(1-abs(m)/w)**1.9+r.randrange(-7,7)))
            for b in range(0,dy,5):
                g(m,y+b,b*.5+r.randrange(-3,4),r.randrange(7,16),5,11,('813f9c','d360ab','ff94a0')[min(2,b*3//dy)])
            g(m,y+dy,4,6,3,4,'ffbf87',.72)
            if m%3==1:
                g(m-2,y+dy+2,-4,5,3,3,'fd87a0',.82)
                g(m,y+dy+3,-4,3,2,3,'ffdb8f',.95)
            if m%2==1:g(m+1,y+dy-2,-6,8,2,4,'ff9366',.65)
        for i in range(8):
            g(r.randrange(-w-13,w),y-r.randrange(9),-5,r.randrange(6,26),r.randint(1,2),4,'ec848d',.45)
    if k in ['szlh','sjt','cd3','wu2','bjy']:
        snow=k=='cd3'
        for v in range(2):
            for x in range(-22,430,3):
                h=13+7*v+6*sin(x*.067+3*v)+3*cos(x*.174+v)+3*r.random()
                if snow:h+=50*max(0,1-abs((x-240)%90-45)/45)**1.13
                if k=='szlh':h+=34*max(0,1-abs(x-120)/82)
                if k=='sjt':h+=26*max(0,1-abs(x-80)/66)
                h=round(h*.5)*2
                g=s.grid(x,840-143*v+r.randint(-12,8),.2)
                g(0,h/2,0,5,h,19,('5b4890','293575')[v])
                if snow and h>42:g(0,h-6,0,5,15,21,'fbdae3' if h>52 else 'd1a1cf',.56)
                elif h>28:g(0,h-3,0,5,7,20,('275ba1','223666')[v])
    # Distant apartment towers and service decks.
    density=11 if k not in ('sjt','wu2','cd3') else 23
    for x in range(-12,422,density):
        h=r.randrange(16,49)
        if k in ('sjt','wu2','cd3'):h*=.53
        if k=='wu2' and x<116:continue
        tower(s,x,r.randrange(510,662),h,r.randint(8,16),r.random()*.7-.38,0)
    g=s.grid(192,292,0)
    g(0,-1,0,509,5,16,dark)
    g(0,1.5,0,509,1,16,'803d91')
    for i in range(-223,225,7):
        g(i,2,-8,4,.95,1,r.choice([amber,'ef6d7c',aqua,'f2aeaa',dark]),.9)
        if i%3==0:g(i,4,-6,.8,6,1,'653273');g(i,7,-6,2,1.7,2,top,.95)

def tower(s,x,z,h,w,rot,kind):
    g=s.grid(x,z,rot)
    r=s.rand
    a=r.choice(['212258','433878','623673','423479'])
    b=r.choice(['459bbc','6e4aa4','903e9e','7857a6'])
    lit=r.choice([amber,ice,'ef7eb6','899eff'])
    g(0,h*.5,0,w,h,w*.83,a)
    g(0,h+1,0,w*.72,2,w*.66,b)
    g(w*.1,h+3,0,w*.34,3,w*.36,a)
    if kind:
        g(0,h+5,0,1,8,1,'744674')
        g(0,h+9,0,1,1,1,rose,1.)
    for j in range(1,int(h),3):
        if kind in (1,2):g(0,j,0,w+.8,.65,w*.83+.72,b,.36)
        if kind==3:g(0,j,0,w+.76,1.1,w*.83+.76,ice if j%9==1 else b,.6)
        for i in range(-int(w//2)+1,int(w//2),3):
            if r.random()<.56:g(i,j,-w*.42,1.84,1.34,1,r.choice([b,lit,lit,'ed7a95',a]),.62)
            if kind and abs(i)<w*.4 and r.random()<.58:g(w*.5,j,i,1,1.3,2,r.choice([b,lit,lit,'e77ea3']),.67)
    if kind:
        for X in (-1,1):g(X*w*.5,h*.5,-w*.42,1.2,h,1.2,lit,.76)
        g(0,h,0,w+1,1.24,w*.83+1,lit,.94)

def grove(s,x,z,w,h,color=0,base=-2.1):
    r=s.rand
    g=s.grid(x,z,-.2,base)
    g(0,h*.32,0,w*.13,h*.73,w*.12,'392040')
    palette=[('15254d','18565c','318263','a2cf59','dfeb6f'),('801e58','c94432','fc7835','ffd039','fff788'),('3c1849','942170','d52f78','ff7a94','ffc392'),('292161','175454','207971','4abb78','97ed77')][color]
    for j in range(31):
        X=r.randrange(-5,6)/12;Z=r.randrange(-4,5)/11
        ht=h*(.95-.29*hypot(X,Z)-.3*r.random())
        R=w*(.15+.175*r.random())
        col=min(3,max(0,int((ht/h-.5)*8)))
        g(X*w,ht,Z*w,R,R,R,palette[col],-.1)
        g(X*w,ht+R*.44,Z*w-.18*R,R,.24*R,.95*R,palette[col+1],-.1)
        if j%2==0:g(X*w+.25*R,ht+R*.57,Z*w,.44*R,.29*R,.38*R,palette[col+1],-.1)
        if j%4==2:g(X*w-.5*R,ht-.27*R,Z*w-.49*R,.6*R,.6*R,.4*R,palette[col],-.1)
def palms(s,x,z,h):
    g=s.grid(x,z,-.1)
    for j in range(8):
        g(round(j*.7),h*j/8,0,2.4,h/8+1,2.4,'3d2749')
    for j in range(9):
        t=j*.7
        for l in range(1,7):
            y=.9*h+1.55*l-.4*(l-3)**2+(j%3)*3
            g(5+cos(t)*l*2.1,y,sin(t)*l*2.1,3,4,3,('232555','205b5a','258662')[j%3])

def tile_roof(g,y,w,red=False):
    for j in range(4):
        b=w-2*j
        g(0,y+j,0,b,1.08,b,'283262' if not red else '882951')
        g(0,y+j+.55,-b*.5,b,.5,.7,'874685' if not red else 'f78437')
    g(0,y-.6,0,w+1,.95,w+1,'de6137',.6)
    for side in [-1,1]:
        for e in [-1,1]:
            g(side*w/2,y+1,e*w/2,3,1.3,3,'392259')
            g(side*(w/2+1),y+2,e*(w/2+1),2,2,2,amber,.65)

def pagoda(s,x,z,n=9):
    g=s.grid(x,z,-.23)
    for j in range(n):
        h=8+j*8.4
        w=(22-j*1.28) if n>4 else (30-j*3)
        g(0,h-5,0,w,9,w,'a13b3a')
        for m in [-1,0,1]:
            g(w*.3*m,h-4.4,-w*.5,w*.18,4,1,'e66e30',.9)
            g(w*.3*m,h-4,-w*.5,1.5,3,1.28,'fff384',1.)
            g(w*.5,h-4.4,w*.3*m,1,4,w*.16,'713039')
        for X in (-1,1):
            g(X*w*.5,h-4.4,-w*.51,1.2,8,1.2,'ffbc62',.55)
        g(0,h-7.7,0,w+3,1.4,w+3,'382355')
        tile_roof(g,h,w+7,n<5)
    for j in range(5):
        g(0,h+4+2*j,0,5-.88*j,2,5-.88*j,'91644b')
        g(0,h+4.6+2*j,0,6-.88*j,.72,6-.88*j,top,.8)
    g(0,h+14,0,.94,6,.94,amber,.6)
    g(0,h+17,0,1.7,1.7,1.7,top,1.)
def campus(s):
    g=s.grid(42,273,.28)
    for y in (0,22,44):
        w=88+y/2
        g(0,y+10,0,w,21,43,'203b81')
        for j in range(5):
            ht=y+2+j*4
            g(0,ht,0,w+1,.95,44,'73addf',.65)
            for x in range(-int(w*.5),int(w*.5),6):
                g(x,ht+1.8,-22,5.5,2.8,1,s.rand.choice(['4159af','793688','9384cf',amber,'e64a56']),.45)
        for x in range(-int(w*.5),int(w*.5),6):g(x,y+10,-22.5,.9,21,1.4,ice,.57)
        g(0,y+20,0,w+9,2.8,53,'c4abc7')
        g(0,y+18,0,w+11,.95,55,top,.95)
        g(0,y+22,0,w+11,1,55,'f7cebf',.72)
    for m in (10,34):
        g(m,32,-26,6,64,5,'257b9c')
        g(m+1,32,-29,1,64,1.4,aqua,.8)
    for j in range(12):
        g(j*10-60,66+round(6*cos(.39*j)),-2,11,3.3,56,'eddde3')
        g(j*10-60,64+round(6*cos(.39*j)),-2,11,1,57,'ffdda4',1.)
    tower(s,87,460,74,19,.12,3)
    tower(s,136,425,41,18,-.15,1)
    for x in range(-6,99,11):grove(s,x,218,11,s.rand.randint(14,23),0)
def shelter(s):
    g=s.grid(59,272,-.14)
    for i in range(-13,14):
        h=29+round((13-abs(i))**1.5*.3)
        g(i*4,h*.5,0,4,h,35,'313975')
        for j in range(4,h-3,5):
            g(i*4,j,-17.5,3.6,4,1,s.rand.choice(['609ed2','5a82b2','cd6770','f9c063']),.57)
        g(i*4,h,-2,4,4,44,'c0f4ff')
        g(i*4,h-2,-2,4,1.15,44.7,top,.95)
        g(i*4,h+1,-2,4,1.15,45,ice,.88)
    for i in range(-3,4):
        g(i*16,15,-19,2.5,30,4,'e9afae')
        for j in range(5):g(i*16-j*2+5,24+2*j,-20,3,3,3,'7cc8e6')
    for i in range(2):
        g(0,8+12*i,-20,110,1.55,6,'3c5e83')
        g(0,9+12*i,-20,110,1.3,7,ice,.99)
    for x in [28,85,91]:palms(s,x,219,32 if x!=28 else 38)
    for x in [12,30,54,122]:tower(s,x,478,64+x%29,16,-.19,2)

def canton(s,x):
    g=s.grid(x,349,-.18)
    c=['ff8a23','ee395a','ff409c','b036e0','477beb','4dbeef','d35bff']
    for j in range(38):
        h=2+2*j
        w=8+round(14*((j-24)/25)**2)
        g(0,h,0,w,2,w,c[j//6],.94)
        for u in range(4):
            X=(((j*.155+u/4)%1)-.5)*w
            g(X,h,-w*.51,1,2,1,ice if u==2 else '6f4998',.8)
        g(w/2,h,-w/2,1.2,2,1.3,top,.8)
        if j%3==0:g(0,h,0,w+1.25,.67,w+1,'753eaa')
    g(0,78,0,17,3.4,17,'383872')
    g(0,79,0,18,1.3,18,top,1.)
    g(0,86,0,4,14,4,'fb539c',.9)
    g(0,94,0,1.5,18,1.5,ice,.94)
    g(0,103,0,2,2,2,rose,1.)
    for a,h in [(8,43),(24,32),(86,52),(101,46),(123,61),(153,88)]:tower(s,a,426,h,12,-.26,1)
    for a in (1,21,91,106):grove(s,a,241,12,15,0)
def circle(s):
    g=s.grid(56,325,-.18)
    for j in range(-20,21):
        y=44+2*j
        w=round(sqrt(21**2-j*j))*2
        inner=round(sqrt(max(0,13**2-j*j)))*2
        for side in (-1,1):
            x=side*(w+inner)*.5
            g(x,y,0,w-inner,2,18,'a13d49')
            g(x,y-.7,0,w-inner,.67,19,amber,.8)
            for t in range(inner+2,w,4):g(t*side,y,-9.4,3,1.2,1,s.rand.choice([amber,top,'df7140','723069']),.82)
            g(side*w,y,0,1.1,2,20,'fcbe68',.68)
            if inner:g(side*inner,y,0,1,2,19,top,.86)
    for x in [111,134,148]:tower(s,x,477,80+x%23,13,.28,2)
    palms(s,4,217,45);palms(s,93,238,29)
def shanghai(s):
    g=s.grid(52,332,.0)
    for d in (-3,0,3):
        g(d,42,0,2,82,2,'dea9c1')
        g(d,42,-1,.8,82,1,amber,.8)
    for m in (-1,1):
        for i in range(14):
            g(m*(18-i),i*2,0,4,3,5,'a65b83')
            g(m*(18-i),i*2,-3,1,3,1,top,.8)
    for h,r in [(30,14),(65,9),(81,4)]:
        # Octagonal steps on the spheres put the sunset on the water-facing edge.
        for j in range(-r,r+1):
            w=round(sqrt(r*r-j*j))
            w=max(w,1)
            g(0,h+j,0,w*2,1,w,'f23775',.7)
            g(0,h+j,0,w,1,w*2,'f55aa4',.44)
            g(0,h+j,0,w*1.54,1,w*1.54,'e44692',.69)
            g(w*.81,h+j,-w*.58,1.4,1,1.4,top,.8)
            if j%3==0:
                g(0,h+j,0,2*w+.5,.65,w+1,'802460')
                g(0,h+j,0,w+1,.65,2*w+1,'802460')
        g(0,h,0,2*r+2,2,2*r,'57295b')
        g(0,h+.92,0,2*r+2,1,2*r+.5,top,.94)
    g(0,90,0,2,20,2,'e35472')
    g(0,97,-1,1,19,1,ice,.85)
    g(0,107,0,2,2,2,rose,.94)
    for j in range(35):
        g=s.grid(124+3*cos(j*.174),434,.038*j)
        a=27-j*.31
        g(0,j*3,0,a,3,a,'415395')
        g(0,j*3+1.4,0,a+1,.88,a+1,ice if j%6==0 else '728bba',.85)
        g(-a*.5,j*3,-a*.5,1,3,1,top,.8)
    for a,h in [(4,39),(23,30),(84,48),(99,69),(166,84)]:tower(s,a,485,h,12,-.26,1)
    g=s.grid(79,228,.18)
    for j in range(15):g(j*2-14,9,0,2,3,4,amber if j in (0,14) else '632749')
    for d in (-9,3):
        g(d,17,1,1,19,1,'372746')
        for j in range(6):g(d+5-j*.5,11+2*j,0,10-j,1.8,1,'ee3c4b',.75)
def panda(s):
    # Block sculpture above the bamboo. Two rows for the paws and ears.
    g=s.grid(55,261,-.23)
    g(0,56,0,53,38,32,'fce5cf',.69)
    g(0,56,0,44,48,36,'fff5e6',.74)
    for i in (-1,1):
        for h,w in [(56,12),(51,11),(60,9)]:
            g(i*(11+(55-h)*.37),h,-19,w,7,5,'1f1a44')
        g(i*10,57,-23,4,5,3,'040d26')
        g(i*10-1,59,-25,2.6,2.6,2.6,'fff5dd',.97)
        g(i*20,49,-19,7,3,2,'f3829a',.68)
        g(i*23,80,0,17,14,13,dark);g(i*23,80,0,12,19,12,dark)
        g(i*23,80,-7,8,9,2,'533356')
        g(i*25,35,-19,14,11,12,dark)
        g(i*25,34,-19,10,17,10,dark)
        for j in (-1,0,1):g(i*25+3*j,36,-26,1.5,5,2,'755b75')
    g(0,50,-19,8,4,4,dark)
    g(0,47,-20,3,4,3,dark)
    for i in (-1,1):g(3*i,45,-21,5,1.5,2,dark);g(5*i,46,-21,2,2,2,dark)
    for x in range(-10,154,4):
        h=s.rand.randrange(51,89) if x<16 or x>92 else s.rand.randrange(15,31)
        g=s.grid(x,226+s.rand.randint(-8,11),.17)
        g(0,h*.5,0,1.7,h,2,'937637')
        for j in range(0,h,7):
            g(0,j,0,2.6,1.5,2.5,'d1a752')
            for q in range(4):
                d=s.rand.choice([-1,1])
                y=j+s.rand.randrange(4,10)
                g(d*3,y,1,6,2,3,s.rand.choice(['ba5128','ff8e33','ffb134','c59b36']),.38)
                g(d*6,y-2,1,3,3,2,s.rand.choice(['7e6624','ffbf3e','dd512d']),.31)
    for x in range(-12,128,10):grove(s,x,209,12,17,0)
def bridge(s):
    g=s.grid(192,357,.055)
    g(0,24,0,491,7,17,'28215e')
    g(0,28,0,495,1,18,top,.95)
    g(0,20,0,491,1,18,amber,.94)
    for x in range(-236,238,6):
        g(x,24,-9,1.5,7,1,amber,.86)
        for a in range(3):g(x+2*a,26-2*a,-9,2,2,1,'9e434b',.63)
    for x,h in [(-122,95),(118,74)]:
        g(x,28+h*.5-14,0,5,h-28,9,'e9a5a6')
        g(x,h*.5,-4.6,1.65,h,1.4,top,.97)
        g(x,h+1,0,2.5,2.5,2.5,rose,1.)
        g(x,10,0,12,21,14,'37255c')
        for side in (-1,1):
            for j in range(8):
                anchor=21+13*j
                y=h-3*j
                for l in range(0,anchor):
                    span=1.22*max(1.,(y-28)/anchor)
                    g(x+side*l,y-l*(y-28)/anchor,-4,1.13,span,1.7,'ffd3ac' if j%2==0 else 'ff9187',.8)
    # Sculptural shore silhouettes and a riverside hall.
    pagoda(s,16,225,4)
    for x in range(-13,62,7):grove(s,x,189,11,s.rand.randrange(8,18),0)
    g=s.grid(92,203,.75)
    for i in range(22):
        t=i*pi/21
        g(8*cos(t),16*sin(t),i*.6,2,2.5,2,'e65035',.73)
        g(8*cos(t)+6,16*sin(t),-i*.6,2,2.5,2,'ffa543',.7)
def platform(s,k):
    # Quayside promenade, energised edge, stepped brackets, moving lampposts.
    g=s.grid(192,51,.0,-2.83)
    s.rand.seed(5308)

    g(0,-4,0,820,9,8,'1a1545')
    g(0,.3,0,821,1.4,9,'95579e')
    g(0,1,-3,821,1,5,amber,.83)
    g(0,-3,-4.7,820,1,1,'734784')
    g(0,7,1,820,1.1,1.5,'6a3782')
    g(0,7.7,1,820,.75,1.5,'ffd179',.95)
    for x in range(-335,335,10):
        g(x,3.5,1,1.1,7.5,1.3,'332565')
        g(x,6,1,1.1,1.34,1.37,'a8deff',.8)

    for x in range(-331,352,24):
        g(x,-4,-5,4,1.1,1,'65e8ff',.97)
        g(x,-18,-1,6,22,6,'221748')
        g(x,-17,-4,1,23,1,'7f3d76')
        for j in range(4):g(x+2*j,-11+j,0,2,3,5,'4d3688')
    for x in [-214,-76,62,200,338]:
        g(x,24,1,2.4,48,3,'302050')
        g(x+.8,24,-1,1,48,1,'714181')
        g(x,49,-1,10,3,4,'241947')
        g(x,47.6,-2,9,1.5,4,amber,.95)
        g(x,47.5,-2.5,5,1.35,4,'fff7cc',1.)
        g(x,46.5,-2.5,1.5,5,3,'fffacb',.9)
        g(x,18,1,3,2,3,'ff5f80',.9)
        g(x,7,1,4,12,4,'26174a')
        g(x,14,1,4,1.5,4,'774281')
    for x in (-165,14,193,372):
        grove(s,x,58,28,28,1 if k=='sjt' else 2,-3.18)
def diorama(s,k):
    if k=='boom':
        grove(s,192,28,142,169,2,-13.3)
        return
    bank(s,k)
    if k=='bjy':campus(s)
    if k=='sjt':
        pagoda(s,52,280)
        for x in (7,22,79,111):grove(s,x,237,21,s.rand.randrange(41,76),1)
        for x in (-5,94,124):pagoda(s,x,335,2)
    if k=='gzh':canton(s,51)
    if k=='szlh':shelter(s)
    if k=='cd3':panda(s)
    if k=='sh2':shanghai(s)
    if k=='wu2':bridge(s)
    if k=='gz5':circle(s)
    platform(s,k)
