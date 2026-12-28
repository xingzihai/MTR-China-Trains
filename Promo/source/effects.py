#!/usr/bin/env python3
"""MTR China Trains | location effects. All original DSP, no sample dependencies.
Python 3, numpy, scipy, soundfile. Run from any working directory.
"""
from pathlib import Path
import csv
import numpy as np
from scipy import signal
import soundfile as sf

out=Path(__file__).resolve().parent
fs=48000
rng=np.random.default_rng(2461325)
mix=np.zeros((fs*180,2),'f')
events=[]
def time(d):
    return np.arange(round(fs*d),dtype=float)/fs
def db(d): return 10**(d/20)
def at(x): return round(fs*x)
def smooth(v):
    v=np.clip(v,0.,1.);return v*v*(3-2*v)
def env(t,a=.03,r=.09):
    return smooth(t/a)*smooth((t[-1]-t)/r)
def bp(x,l=36,h=14500,n=2):
    return signal.sosfilt(signal.butter(n,[l,h],'bandpass',fs=fs,output='sos'),x)
def norm(x):
    return x/np.sqrt(np.mean(x*x)+1e-20)
def band(t,l,h,n=2):
    return norm(bp(rng.normal(0,1,len(t)),l,h,n))
def drift(t,r=14):
    return np.interp(t,np.linspace(0,t[-1],max(3,round(r*t[-1]))),rng.normal(0,1,max(3,round(r*t[-1]))))
def osc(t,hz):
    return np.sin((2*np.pi/fs)*np.cumsum(hz)+rng.uniform(-np.pi,np.pi)) if np.ndim(hz) else np.sin(2*np.pi*hz*t+rng.uniform(-np.pi,np.pi))
def mark(a,b,label):
    events.append((f'{a:.3f}',f'{b:.3f}',label))
def place(start,y,gain=0):
    lo=max(0,at(start));hi=min(len(mix),at(start)+len(y))
    if lo<hi: mix[lo:hi]+=y[lo-at(start):hi-at(start)]*db(gain)
# Sparse directional bounces transitioning into diffuse reflections.
def room(decay,cut,delay):
    t=time(decay*1.05)
    m=np.stack([band(t,180,cut,2) for _ in range(2)],axis=1)
    m*=np.exp(-t[:,None]*7/decay)*smooth(t[:,None]/.018)
    m/=np.sqrt((m*m).sum(axis=0))
    for tm,gain in [(0.012,.32),(.029,.34),(.064,.18),(.104,.13)]:
        for j in range(2):
            m[at((tm+rng.uniform(-.01,.01))*min(1,decay)),j]+=gain
    return np.pad(m,((at(delay),0),(0,0)))
rooms={'field':room(.95,2700,.065),'city':room(1.12,4100,.026),'cab':room(.29,4800,.009),'tunnel':room(1.93,3900,.043)}
def sound(a,x,gain,pan=0,space=None,wet=-20):
    x=x*db(gain)
    p=np.asarray(pan)*(.25*np.pi)+np.pi*.25
    y=np.stack([x*np.cos(p)*1.414,x*np.sin(p)*1.414],axis=1)
    place(a,y)
    if space:
        z=signal.oaconvolve(x[:,None],rooms[space],axes=0)
        place(a,z,wet)
# Correlated low end and two independent high bands provide width without delaying mono.
def texture(a,d,gain,style='train',a0=.45,r0=.65,pan=0,shape=None):
    t=time(d)
    layers={
      'train':[(34,125,0),(170,550,-4),(745,1520,-11),(2550,6800,-13)],
      'wind':[(44,173,-4),(200,710,-3),(750,3500,-9),(4900,10500,-16)],
      'wheel':[(68,167,-2),(270,640,-5),(1050,1890,-11),(3180,6300,-19)],
      'cabin':[(39,90,-2),(105,229,-5),(425,780,-14),(1380,2400,-22)],
      'street':[(60,160,-5),(260,485,-8),(810,1820,-9),(3100,6400,-17)],
    }
    e=env(t,a0,r0)*(1+drift(t,2.7)*.10)
    if shape is not None:e*=shape(t)
    for l,h,g in layers[style]:
        x=band(t,l,h,3)*(1+drift(t,rng.uniform(5,14))*.08)*e
        sound(a,x,gain+g,pan)
        if l>150:
            for side in [-.78,.78]:sound(a,band(t,l,h,3)*e,gain+g-9,side)
# Swept pressure transient, low moving source pushes through a wide midrange slipstream.
def sweep(a,d,gain,dir=-1,density=1):
    t=time(d);k=t/d;v=k-.52
    pressure=(1+(v*9)**2)**-1.08
    p=dir*.77*np.tanh(5*v)
    e=env(t,.35*d,.43*d)
    for low,hi,vol,expo in [(37,124,-1,1.15),(152,428,-3,.63),(480,1490,-8,.8),(1840,6600,-14,1.85)]:
        y=band(t,low,hi,3)*e*pressure**expo*(1+.07*drift(t,40))
        sound(a,y,gain+vol,p)
    x=(osc(t,136-72*k+drift(t)*1.5)+.32*osc(t,276-133*k+drift(t)*4))*e*pressure
    sound(a,x*density,gain-5,p*.43,'field',-17)
def bump(a,gain,pan=0,mode='cab',metal=.7):
    t=time(.46)
    x=1.12*band(t,90,280)*np.exp(-39*t)+band(t,390,1480)*np.exp(-85*t)
    x+=metal*band(t,2600,6700)*np.exp(-160*t)
    for f,g,r in [(117,.68,27),(242,.40,38),(416,.38,19),(927,.25,33),(1532,.15,37),(2247,.20,33),(4202,.09,43)]:
        x+=osc(t,f*rng.uniform(.96,1.04))*np.exp(-t*r)*g*(1 if f<290 else metal)
    sound(a,x*env(t,.0009,.09),gain,pan,mode,-15)
def bogies(a,d,speed,gain,mode='field',inside=False,pan=0):
    car=25.5;end=a+d;b=a
    while b<end:
        for i,distance in enumerate([0,2.51,7.55,10.06]):
            c=b+distance/speed+rng.uniform(-.005,.005)
            if c>end:break
            # The sleeper impact, rail modes and loaded carbody respond at different times.
            k=gain+[0,-2,-1,-2][i]+rng.uniform(-1.75,.8)+min(0,(end-c-.35)*23)
            side=pan+rng.uniform(-.09,.09)
            bump(c,k-1.6,side,mode,metal=.27 if inside else .88)
            t=time(.335)
            y=(osc(t,71+rng.uniform(-9,9)-32*t)*.68+band(t,38,124)*.60)*env(t,.006,.045)*np.exp(-20*t)
            sound(c+.012,y,k+2,side*.4)
            if not inside:
                sound(c+.004,band(t,950,4200)*env(t,.001,.033)*np.exp(-t*52),k-4,side)
                ringing=0
                for f,v,r in [(553,.54,16),(832,.30,19),(1342,.45,15),(2065,.23,24),(3129,.18,23)]:
                    ringing+=osc(t,f*(1-.019*t+drift(t,34)*.0009))*np.exp(-r*t)*v
                sound(c+.002,ringing*env(t,.005,.10),k-4,side,'field',-16)
                sound(c+.011,band(t,419,950)*env(t,.003,.08)*np.exp(-t*23),k-6,side)
        b+=car/speed*rng.uniform(.987,1.014)
def horn(a,d,gain,pan=.2,far=False):
    t=time(d+.34)
    # Compressed-air horn. Air valve opens a little before the diaphragms lock.
    speed=1.017-.03*smooth((t-.17)/d)-.064*np.exp(-t*43)-.047*smooth((t-d)/.079)
    x=0
    for f,vol,lag in [(363,1,.008),(437,.79,.021)]:
        f=f*speed*(1+drift(t,45)*.0015)
        pressure=smooth((t-lag)/.052)*(1-smooth((t-d-lag)/.067))
        p=np.cumsum(f)*(2*np.pi/fs)
        x+=pressure*vol*(np.sin(p)+.45*np.sin(2*p+.3)+.39*np.sin(3*p+.7)+.18*np.sin(4*p)+.075*np.sin(7*p))
    x+=band(t,670,3600)*.072*env(t,.018,.34)
    x=bp(x,170,1560 if far else 3300,2)
    sound(a,x,gain,pan,'field',-12 if far else -16)
    sound(a+.245,x,gain-15,-pan,'city',-15)
    sound(a+.42,x,gain-22,pan*.75)
def inverter(a,d,gain,f0,f1,pan=0,opening=.28,closing=.45):
    t=time(d);u=t/d
    f=f0+(f1-f0)*u+drift(t,9)*.35
    e=env(t,opening,closing)
    p=np.cumsum(f)*2*np.pi/fs
    x=np.sin(p*2)*.53+.30*np.sin(p*4)+np.sin(p)*.6+.29*np.sin(p*6)
    x+=.15*np.sin(2*np.pi*875*t+1.5*np.sin(p*2))+.085*np.sin(2*np.pi*1728*t+1.2*np.sin(p))
    x+=band(t,172,518)*.38
    sound(a,x*e*(1+.058*drift(t,12)),gain,pan,'cab',-16)
def hiss(a,d,gain,pan=.28,shape='release'):
    t=time(d)
    e=env(t,.054,.16)*(1+.095*drift(t,23))*np.exp(-t/d*(2.4 if shape=='release' else .84))
    y=band(t,2550,6600)*.59+band(t,1100,2410)*.73+band(t,315,580)*.38
    sound(a,y*e,gain,pan,'city',-17)
def doors(a,b,gain):
    mark(a,b,'双扇车门解锁、滑行、缓冲到位')
    bump(a,gain+.4,.01,'city')
    hiss(a+.022,.65,gain-3,-.16)
    d=b-a-.083;t=time(d);stroke=env(t,.195,.378)
    for side in [-1,1]:
        x=(band(t,91,183)+band(t,539,1570)*.48+band(t,2500,5800)*.18)*(1+drift(t,32)*.15)
        f=153+stroke*181+drift(t,12)*1.5+side*3.15
        y=osc(t,f)*.34+osc(t,2*f)*.16
        sound(a+.083,(x+y)*stroke,gain-9,side*(.04+.59*t/d),'city',-18)
        bump(b-.012*side,gain-.7,side*.57,'city',.34)
    bump(b+.073,gain-7,.31,'city',.24)
def brake(a,b,gain):
    t=time(b-a)
    e=env(t,.2,.18)
    rough=drift(t,13)
    y=np.maximum(0,.43+.24*rough)
    x=osc(t,1414-79*t+10*rough)*.25+osc(t,2580-117*t+15*rough)*.21
    x+=band(t,1240,1680)*.32+band(t,4990,6720)*.08
    x+=osc(t,712-42*t+4*rough)*.37
    sound(a,x*y*e,gain,.22,'city',-17)
def bell(a,gain):
    t=time(2.8)
    x=(band(t,710,3500)+band(t,4200,8300)*.47)*np.exp(-t*112)
    for f,g,r in [(685,.24,2.75),(1072,1,2.63),(1820,.48,5.79),(2716,.48,4.62),(3382,.27,5.92),(4526,.12,12),(6120,.08,18)]:
        x+=g*(osc(t,f)+.47*osc(t,f*1.0031))*np.exp(-t*r)
    sound(a,x*env(t,.0018,.22),gain,-.12,'city',-14)

def timeline():
    mark(0,4,'轨旁远景、接触器、临近气流')
    texture(0,4.65,-36,'street',.105,.66)
    texture(.07,4.32,-34,'cabin',.32,.43)
    bump(.09,-26,-.4,'city')
    bump(.177,-29,.06,'city')
    sweep(1.62,.77,-34,1)
    sweep(3.14,1.63,-27)
    mark(4,8,'复兴号跟拍、车鼻掠过、气流尾迹')
    texture(3.52,4.98,-33,'train',1.28,.53,-.23,lambda t: .71+.22*t)
    texture(3.68,4.77,-32,'wind',1.29,.42,.02,lambda t:.49+.21*t)
    inverter(3.78,3.61,-36,185,155,-.17)
    for b in [4.31,5.56,6.64]:
        sweep(b-.19,.39,-36,.85,.15)
    sweep(6.29,1.66,-24,-1)
    for a in [7.17,7.49,7.82]:
        sweep(a,.26,-34,-1,.21)
    mark(8,12,'绿皮车走行部')
    texture(7.87,4.72,-33,'wheel')
    bogies(8.09,4.02,24.8,-27,'field',False,.17)
    sweep(11.41,1.24,-31,1)
    mark(12,32,'高速动车图鉴，沿线风声与转场')
    texture(11.75,20.42,-44,'train',.73,.9)
    texture(14.04,16,-46,'wind',3.9,4.2)
    for a in [19.96,25.99,31.98]:
        sweep(a-.53,1.09,-34,-1)
    mark(32,36,'卧铺客室远处的轨道声')
    texture(31.72,4.96,-35,'cabin')
    bogies(32.32,3.42,32.4,-37,'cab',True)
    mark(36,40,'HXD3D 短鸣与机车轮对')
    horn(35.96,.45,-24,.22)
    texture(35.51,5.12,-30,'train',.56,.91,.14)
    texture(35.95,4.26,-35,'wind',.5,.56)
    inverter(35.79,4.55,-34,145,169,.24)
    bogies(36.12,4.41,33.2,-25.4,'field',False,.21)
    mark(40,58,'机车牵引与货运')
    texture(39.75,18.65,-42,'wheel',1.65,1.2)
    sweep(42.67,.63,-37,1)
    bogies(46.5,3.3,21.6,-36,'cab',True)
    sweep(51.31,1.31,-33,1)
    bump(53.04,-27,.35,'field',1.24)
    bump(53.23,-31,-.25,'field',1.10)
    hiss(53.28,.82,-35,-.29)
    sweep(57.43,1.2,-35,-1)
    mark(58,62,'客室空调与行驶低频')
    texture(57.79,4.79,-36,'cabin')
    bogies(58.22,3.26,27.5,-39,'cab',True)
    mark(62,66,'司机室三次加档、牵引变流器与牵引电机升速')
    for k in [62.25,62.50,62.75]:
        bump(k,-24,-.33,'cab',1.4)
        bump(k+.038,-31,-.14,'cab',.4)
    texture(61.88,4.47,-32,'cabin',1.21,.48)
    inverter(62.36,3.89,-29,44,131,-.06,.63,.38)
    t=time(3.67)
    f=357+t*113+1.22*drift(t,7)
    m=np.cumsum(f)*2*np.pi/fs
    motor=np.sin(m)+.24*np.sin(2*m)+.35*np.sin(m+1.72*np.sin(m/6))
    sound(62.395,motor*env(t,.65,.5),-36,-.15,'cab',-18)
    texture(63.23,3.55,-36,'wheel',1.72,.71)
    mark(66,69.792,'地铁制动、停车压缩回弹')
    texture(65.65,4.12,-33,'cabin',.61,2.14)
    texture(65.63,7.73,-41,'street',1.21,1.98)
    inverter(65.93,3.49,-31,85,28,.12,.45,1.2)
    brake(67.32,69.77,-28)
    hiss(68.91,1.05,-32,-.23)
    bump(69.792,-29,.05,'cab',.32)
    bump(69.952,-36,-.11,'cab',.21)
    doors(70.333,71.583,-24)
    mark(72,104,'地铁图鉴，站厅与出站列车')
    sweep(71.63,.88,-33,-1)
    texture(71.52,12.83,-43,'wheel',1.59,1.49)
    texture(75.13,13.95,-44,'street',2.8,1.65)
    inverter(76.85,3.76,-42,83,148,-.37,1.26,1.53)
    sweep(79.54,.92,-37,-1)
    doors(84.15,85.55,-27)
    texture(85.14,3.38,-38,'cabin',.55,.94)
    sweep(87.42,1.1,-34)
    texture(87.39,16.99,-43,'wheel',1.96,1.09)
    for a in [93.98,99.97]:
        sweep(a-.39,.86,-35,1,.32)
    mark(104,108,'上海地铁从隧道驶抵站台')
    texture(103.26,5.68,-30,'train',.87,.91)
    inverter(103.58,3.14,-32,126,112,.03,.79,.31)
    inverter(106.375,2.11,-32,117,72,.04,.27,.52)
    hiss(106.385,1.05,-33)
    brake(106.98,108.38,-34)
    t=time(4.44)
    tunnel=band(t,166,870)*env(t,.58,1.4)*(1+.42*np.cos(t*2*np.pi*3.53))
    sound(103.67,tunnel,-34,-.19,'tunnel',-13)
    sweep(107.68,.64,-35,-1,.23)
    mark(108,120,'地铁图鉴，夜间轨旁')
    texture(107.79,12.29,-43,'wind',1.6,.94)
    texture(109.02,9.23,-43,'cabin',1.6,2.14)
    sweep(113.41,1.13,-35,1)
    sweep(119.08,1.23,-33,-1,.19)
    mark(120,124,'香港电车双叮、轮轨摩擦与沿街环境')
    bell(119.994,-23)
    bell(120.362,-22)
    texture(119.39,5.46,-33,'street',.81,.91)
    texture(119.81,4.63,-34,'wheel')
    inverter(120.23,3.99,-36,97,117,-.04)
    brake(121.64,123.46,-33)
    bogies(121.27,2.79,6.7,-31,'city')
    mark(124,144,'有轨电车图鉴与街沿风声')
    texture(123.81,20.57,-43,'street',1.45,1.01)
    for a in [127.98,135.99,141.97]:
        sweep(a-.55,1.16,-35,1,.17)
    brake(136.93,138.61,-39)
    bogies(137.52,3.31,8.4,-39,'city')
    mark(144,148,'单轨驶离站棚，轮胎与电机声逐渐清晰')
    texture(143.39,5.19,-33,'wind',1.4,.74,-.16,lambda t:.57+.19*t)
    texture(143.55,4.84,-32,'cabin',1.37,.43)
    inverter(143.67,4.66,-31,54,122,-.15,1.2,.41)
    t=time(3.25)
    sound(143.52,band(t,140,460)*env(t,.85,1.74),-36,-.1,'tunnel',-14)
    sweep(147.42,1.2,-33,-1,.35)
    mark(148,158,'高架单轨和磁浮图鉴')
    texture(147.53,11.44,-43,'wind',1.8,1.47)
    sweep(153.26,1.36,-34,-1)
    mark(158,162,'磁浮跟拍，持续上升的风压')
    texture(157.14,5.62,-30,'wind',2.91,.71)
    texture(157.65,4.85,-32,'cabin',1.86,.55)
    inverter(157.48,4.98,-38,155,205,-.11,1.1,.6)
    sweep(160.48,2.33,-26,-1,.35)
    mark(162,176,'安装提示与编组挂接')
    texture(161.72,14.63,-45,'street',1.03,1.37)
    sweep(165.54,.89,-35,1,.16)
    for a in [168.72,170.63]:
        bump(a,-34,.07,'cab',.41)
    for a in [172.19,173.16,174.19]:
        bump(a,-29,-.15,'field',.77)
        bump(a+.062,-35,.16,'field',.32)
    hiss(174.53,.76,-36)
    mark(176,180,'金凤凰远行，桥面低频与远方风声渐隐')
    sweep(175.21,1.36,-31,-1,.52)
    horn(175.64,.39,-33,-.34,True)
    texture(175.37,4.61,-34,'train',.66,2.81,-.1)
    texture(175.59,4.41,-34,'wind',.85,1.89)

def deliver():
    with open(out/'events.tsv','w',encoding='utf8') as f:
        wr=csv.writer(f,delimiter='\t'); wr.writerow(['起点秒','终点秒','声音事件']);wr.writerows(sorted(events,key=lambda v:float(v[0])))
    for c in range(2):
        mix[:,c]=bp(mix[:,c],32,15100,3)
    # Retain transient headroom. Do not normalise quiet beds individually.
    peak=np.max(np.abs(mix))
    print('Pre-master peak',20*np.log10(peak))
    mix[:]*=db(-5.5)/peak
    sf.write(out/'effects.wav',mix,fs,subtype='PCM_24')
    for k in range(0,180,4):
        s=mix[k*fs:(k+4)*fs]
        print(f'{k:3d}   peak {20*np.log10(np.max(np.abs(s))):6.2f}  rms {10*np.log10((s*s).mean()):6.2f}')
if __name__=='__main__':
    timeline()
    deliver()
