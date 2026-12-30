"""Dusk on the river. A seamless original procedural skyline."""
import math,os,random
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
base=Path(__file__).resolve().parent
W,H,Y,P=8192,1080,650,270
S=W+P*2
r=random.Random(8956)
rn=np.random.default_rng(3693)
u=r.uniform
q=r.choice

def byte(v):
    return np.clip(v,0,255).astype('uint8')
def color(c,a=1,b=0):
    return tuple(max(0,min(255,int(i*a+b))) for i in c)
def blend(c1,c2,t):
    return tuple(int(a*(1-t)+b*t) for a,b in zip(c1,c2))
def periodic(w,h,l=Y):
    a=rn.standard_normal((h,w),dtype='f')
    return np.array(Image.fromarray(np.tile(a,(1,3))).resize((W*3,l),Image.Resampling.BICUBIC).crop((W,0,W*2,l)))
# twilight, high cirrus, distant atmospheric light
v=np.arange(Y,dtype='f')[:,None]
x=np.arange(W,dtype='f')[None,:]
t=x*(2*math.pi/W)
dusk=.46+.24*np.cos(t*3+.21)+.22*np.sin(t*5-.6)
def gradient(stops):
    return np.stack([np.interp(v,[i for i,c in stops],[c[k] for i,c in stops]) for k in range(3)],-1).astype('f')
b=gradient([(0,(8,13,45)),(92,(17,30,76)),(233,(31,72,143)),(344,(66,114,178)),(462,(108,148,197)),(560,(153,175,211)),(649,(218,194,215))])
a=gradient([(0,(20,14,46)),(110,(47,42,102)),(189,(95,75,161)),(300,(167,100,174)),(400,(236,132,161)),(512,(255,193,161)),(649,(241,192,211))])
sky=b+(a-b)*dusk[...,None]
sky += np.exp(-((v-435)/170)**2)[...,None]*np.maximum(0,dusk-.54)[...,None]*np.array([88,59,15])
ct=periodic(19,14)*.63+periodic(48,34)*.36+periodic(97,54)*.29+periodic(209,72)*.16+periodic(487,180)*.16+periodic(1024,246)*.105+periodic(2048,446)*.047
ct=np.clip((ct-.27)*1.8,0,1)
sunlit=np.maximum(0,ct-np.roll(ct,-7,axis=0))
sky=sky*(1-.33*ct[...,None]) + ct[...,None]*np.array([8,5,17]) + sunlit[...,None]*(.33+dusk[...,None])*(v/420)[...,None]*np.array([103,66,57])
sky+=periodic(54,15)[...,None]*2.1
sky=byte(sky*1.07)
im=Image.fromarray(np.pad(sky,((0,0),(P,P),(0,0)),mode='wrap'))
g=ImageDraw.Draw(im)
for i in range(640):
    a,b=r.randrange(S),int(u(2,267))
    g.point((a,b),fill=color((186,191,255),u(.45,1)))
def rect(x,y,w,h,c):
    if w>0 and h>0:g.rectangle((x,y,x+w-1,y+h-1),c)
def line(x,y,a,b,c,w=1):g.line((x,y,a,b),c,w)
def oval(x,y,w,h,c):g.ellipse((x-w,y-h,x+w,y+h),c)
bright=[(115,215,255),(255,137,88),(207,230,252),(70,199,255),(155,132,255),(243,110,176),(253,215,152)]
def roof(x,y,w,base,hi,ant=0):
    rect(x+4,y-6,w-11,6,color(base,.8))
    rect(x+int(w*.5),y-10,w*.22,7,base)
    line(x+4,y-6,x+w-8,y-6,color(hi,.72))
    if ant:
        xx=x+int(w*.58)
        line(xx,y-7,xx,y-ant,color(base,.72),2)
        rect(xx-1,y-ant,3,3,(255,56,64))
        rect(xx-1,y-ant//2,3,1,(242,55,100))
        rect(xx-5,y-ant*.44,10,ant*.37,color(base,.7))
def tower(x,y,w,depth=0):
    h=Y-y
    sw=int(w*u(.20,.47))
    fw=w-sw
    value=u(.6,1.24)
    hue=q([(26,42,83),(36,43,86),(22,49,90),(19,34,76),(21,35,63),(35,42,69),(45,48,92)])
    base=color(hue,value*(1.16-depth*.08))
    side=color(base,u(.5,.73))
    if r.random()<.30:
        base,side=side,base
    twilight=color(q([(112,86,156),(97,116,178),(58,76,137),(106,106,169)]),value)
    tint=q(bright)
    if r.random()<.37:roof(x,y,w,base,tint,int(u(18,52)) if r.random()<.45 else 0)
    rect(x,y,fw,h,base)
    rect(x+fw,y+2,sw,h-2,side)
    dx,dy=q([(5,7),(7,10),(8,8),(5,8),(6,7),(8,11)])
    code=r.randrange(6)
    spark=r.uniform(.06,.34)
    mw=max(2,dx-2)
    tint2=q([(237,195,142),(121,193,229),(154,202,251),(225,197,173),(86,153,255)])
    for yy in range(y+3,Y-2,dy):
        lum=.16+.20*(1-(yy-y)/h)+.08*math.sin((yy-y)*.056)
        lit=u(.025,1.45)
        if code==1 and r.random()<.11:
            rect(x+1,yy,fw-2,2,color(tint,u(.47,.9)))
            rect(x+fw,yy,sw-2,2,color(tint,u(.24,.58)))
        else:
            rect(x+1,yy,fw-2,dy-3,blend(base,twilight,lum))
            rect(x+fw+1,yy,sw-2,dy-3,blend(side,twilight,lum*.42))
        if code==4:continue
        for xx in range(x+2,x+w-dx,dx):
            if r.random()<spark*lit:
                c=color(q([tint2,tint2,tint2,tint]),u(.39,1.18)*(1 if xx<x+fw else .75))
                rect(xx,yy,mw,q([2,2,3,dy-4]),c)
            elif code in (0,3):line(xx-1,yy,xx-1,min(Y,yy+dy),color(base,.65))
    if code==4:
        for xx in range(x+3,x+w,6):
            if r.random()<.3:
                line(xx,y+6,xx,Y,color(tint,u(.4,.92)),2)
            else:line(xx,y+5,xx,Y,color(base,.8),2)
    if code in (1,2,4) and r.random()<.6:
        line(x,y,x+w-1,y+1,tint,2)
        line(x+fw,y+2,x+fw,y+int(h*u(.26,.93)),tint,2)
        line(x+1,y,x+1,y+int(h*u(.32,.69)),color(tint,.8))
    else:
        line(x+fw,y+2,x+fw,Y,twilight)
        line(x,y,x+w-1,y+1,color(twilight,1.4))
    if code in (3,5):
        for xx in range(x+6,x+w-2,11):
            rect(xx,y+2,2,h,color(side,.74))
    if code==0 and r.random()<.38:
        rect(x+5,y+12,fw-10,6,color(tint,.83))
        for i in range(5,fw-11,6):rect(x+i,y+12,2,6,base)

def mist(c,top,bottom):
    global im,g
    m=byte(np.linspace(top,bottom,Y)*np.clip((np.arange(Y)-130)/305,0,1))
    mask=Image.fromarray(m[:,None]).resize(im.size)
    im=Image.composite(Image.new('RGB',im.size,c),im,mask)
    g=ImageDraw.Draw(im)

def pearl(x):
    metal=(45,56,99)
    pink=(253,99,149)
    for s in (-1,1):
        line(x,y0:=446,x+s*83,Y,metal,13)
        line(x+s*16,385,x+s*16,Y,(35,41,76),8)
        line(x+s*16,380,x+s*16,Y,(253,134,174),2)
    rect(x-7,204,14,443,(47,49,89))
    rect(x-5,193,4,314,(209,102,159))
    rect(x-3,156,6,115,metal)
    rect(x-1,115,3,78,metal)
    for yy in (115,153,188):rect(x-1,yy,3,4,(255,74,90))
    for yy in (175,182,189,198):rect(x-4,yy,8,3,(251,202,197))
    for y,d in [(201,10),(257,32),(341,10),(379,10),(413,10),(458,48)]:
        oval(x,y,d,d,(67,45,95))
        for k in range(-d+2,d,3):
            j=int(math.sqrt(d*d-k*k))
            rect(x-j,y+k,j*2,2,color((246,75,133),.63-.3*k/d))
            rect(x-j//2,y+k,max(1,j//2),2,color((255,168,181),.94-.18*k/d))
        for k in (-3,0,3):rect(x-d-2,y+k,d*2+4,2,(255,193,161) if k==0 else (255,99,136))
        line(x-d,y-7,x+d,y-7,(104,41,76),2)

def twist(x,ty=131):
    for y in range(ty,Y):
        t=(y-ty)/(Y-ty)
        a=math.sin(.7+4.9*t)
        w=32+int(37*t)
        mid=x+int(a*22)
        l=x-w+int(7*math.sin(t*6))
        end=x+w
        c1=color((47,80,149),1-.41*t)
        c2=color((25,38,77),1-.27*t)
        rect(l,y,mid-l,1,c1)
        rect(mid,y,end-mid,1,c2)
        if y%6<2:
            rect(l+2,y,mid-l-2,1,color((138,200,237),u(.44,1)))
            rect(mid,y,end-mid-2,1,color((112,167,250),u(.25,.67)))
        for i in range(l+4,end,9):
            if r.random()<.18:rect(i,y,5,1,(156,200,238))
        if (y-ty)%54<4 or y<ty+6:rect(l,y,end-l,1,(126,211,255))
        rect(mid,y,2,1,(133,191,241))
        rect(l,y,2,1,(78,212,250))
        rect(end,y,2,1,(231,172,184))

def prism(x,ty):
    for y in range(ty,Y):
        t=(y-ty)/(Y-ty)
        w=int(36+26*t)
        m=int(29*math.sin(t*2.1))
        k=y-ty
        if k<=9 or k>=61:
            rect(x-w,y,w+m,1,(42,76,146) if k%8<6 else (61,134,185))
            rect(x+m,y,w-m,1,(22,43,90) if k%8<6 else (32,65,115))
        else:
            rect(x-w,y,12+k*.16,1,(54,98,169))
            rect(x+w-12-k*.16,y,13+k*.16,1,(19,55,103))
        rect(x-w,y,2,1,(97,225,254))
        rect(x+w,y,2,1,(89,190,254))
        if k<3 or k==61:rect(x-w,y,w*2,3,(138,234,255))
        if k>=61 and k%6==0:
            for i in range(x-w+4,x+w-5,7):
                if r.random()<.27:rect(i,y,5,2,(181,211,255))
def spire(x,ty):
    for i in range(8):
        d=70-i*7
        tower(x-d,ty+8*(7-i)**2,d*2,1)
    line(x,ty,x,ty-52,(32,53,98),3)
    rect(x-1,ty-54,3,4,(255,50,60))

# distant silhouettes
for i in range(2):
    xx=-P
    while xx<W+P:
        wid=r.randrange(24,78)
        top=int(490+i*28+80*math.sin(xx/240)-u(7,96))
        rect(xx+P,top,wid,Y-top,q([(46,54,112),(57,68,126),(55,80,139)]))
        xx+=wid-1
    mist((209,161,211),65,139)
for i in range(2):
    xx=-P
    while xx<W+P:
        wid=r.randint(40,106)
        top=int(466+i*35+46*math.sin(xx/176)+26*math.cos(xx/394)-u(6,157))
        tower(xx+P,top,wid)
        xx+=wid-r.randint(2,12)
    mist((123,120,182),48,113)
for xx in [203,421,830,1317,1781,2111,2447,2669,2896,3377,3582,3938,4213,4522,4665,4892,5213,5770,6190,6600,6790,7370,7660,8044]:
    tower(xx+P,r.randint(212,346),r.randint(62,118))
for xx in (370,4940):pearl(xx+P)
for xx in (1040,5441):twist(xx+P)
for xx in (893,5335):prism(xx+P,185)
for xx in (1940,3840,7000):spire(xx+P,r.randrange(163,218))
mist((116,116,180),5,62)
xx=-P
while xx<W+P:
    wid=r.randint(47,136)
    top=int(525+54*math.sin(xx/262)+50*math.sin(xx/79)-u(12,137))
    if min(abs(xx-c) for c in (340,4910))<135:top+=84
    tower(xx+P,top,wid,2)
    xx+=wid-r.randint(4,22)
mist((97,108,162),4,35)
xx=-P
while xx<W+P:
    wid=r.randint(34,125)
    tower(xx+P,r.randint(546,620),wid,3)
    xx+=wid-r.randint(1,4)
rect(0,634,S,18,(13,20,49))
for i in range(0,S,6):
    rect(i,638,6,2,q([(248,129,62),(28,50,91),(255,190,123),(161,72,69)]))
    if r.random()<.28:rect(i,630,2,3,(243,186,126))
# seam between side towers
im=np.array(im)
join=P
im[:,P:P+join]=byte(im[:,P:P+join]*np.linspace(0,1,join)[None,:,None]+im[:,P+W:P+W+join]*np.linspace(1,0,join)[None,:,None])
im=im[:,P:P+W]
a=Image.fromarray(np.pad(im,((0,0),(76,76),(0,0)),mode='wrap'))
light=byte((np.asarray(a,dtype='f')-147)*1.65)
light=Image.fromarray(light)
halo=np.array(light.filter(ImageFilter.GaussianBlur(3)),dtype='f')*.81+np.array(light.filter(ImageFilter.GaussianBlur(14)),dtype='f')*1.2
pic=np.asarray(a,dtype='f')*.93+halo
pic=pic[:,76:76+W]
pic=pic*1.08-5
pic+=rn.normal(0,.9,size=pic.shape[:2])[...,None]
# water reflection
L=H-Y
z=np.arange(L,dtype='f')[:,None]/L
dx=periodic(64,189,L)+periodic(268,264,L)*.8+periodic(751,421,L)*.46
dy=periodic(53,296,L)+periodic(132,341,L)*.68
row=np.clip((Y-1-L*z+dy*(4+z*74)).astype(int),0,Y-1)
col=((x+dx*(2.5+22*z)).astype(int))%W
print('post',flush=True)
sea=pic[row,col,:]*(.53-.28*z[...,None])
sea+=np.array([3,9,20])+(dx+dy)[...,None]*1.6
full=byte(np.concatenate([pic,sea]))
out=Image.fromarray(full)
out.save(base/'sky.png',compress_level=1)
os.replace(base/'sky.png',base/'sky.png')
out.resize((2048,270),Image.Resampling.LANCZOS).save(base/'mini.jpg',quality=94)
out.crop((0,0,1920,1080)).resize((960,540),Image.Resampling.LANCZOS).save(base/'shot.jpg',quality=94)
