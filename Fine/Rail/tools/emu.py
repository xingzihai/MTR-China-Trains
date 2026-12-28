"""Parametric passenger saloons for the China Rail fleet.

Working +Z points towards a driving cab. The pack reverses the complete
last car (including all functional parts), not just its visible shell.
"""
from dataclasses import dataclass,replace
from importlib import import_module
from math import floor as int_floor
from coaches import (W,SIL,BAND,wall,window,passenger_door,cabin,seats,
                     floor,side,stripe,roof,underframe,end_wall)
from running import coupler,panto
from coaches import _section,_places,CHROME,INOX,WOOD,CLOTH

@dataclass(frozen=True)
class Unit:
    label: str
    serial: str
    style: str
    head: float
    mid: float
    bogies: float    # half of middle wheelbase
    pattern: str     # one letter per vehicle, see ROLES
    count: int       # middle passenger bays
    width: float
    paint: str
    seat: str
    first: str
    source: str
    @property
    def number(self):
        return self.label+'-'+self.serial

# The patterns are example consists for game use. Cabin seating and geometry
# are stylised to clear Minecraft's 3-block loading gauge.
UNITS={
 'cr400af': Unit('CR400AF','2007','红神龙',27.525,25.65,8.9,'HMPMCFMT',11,1.50,'c41635','345578','733846','CR400AF-1'),
 'cr400bf': Unit('CR400BF','5001','金凤凰',27.58,25.65,8.9,'HMPMCFMT',11,1.48,'c89126','245473','782e43','CR400BF'),
 'cr400afz':Unit('CR400AF-Z','2251','智能复兴号',27.58,25.65,8.9,'HMPMCFMT',11,1.5,'bd152b','395672','815345','CR400AF-Z'),
 'cr400bfc':Unit('CR400BF-C','5162','瑞雪迎春',28.705,25.65,8.90,'HMPMCFMT',11,1.50,'2476bd','426685','70554f','CR400BF-C-5162'),
 'cr300af':Unit('CR300AF','2004','蓝色车身 · 红腰线',27.525,25.65,8.9,'HMPMCFMT',12,1.38,'407bbe','435f84','973b42','CR300AF-1'),
 'cr300bf':Unit('CR300BF','3008','天蓝车身 · 双金线',27.525,25.65,8.9,'HMPMCFMT',11,1.49,'408cc7','535f74','8e473f','CR300BF-1'),
 'cr200j':Unit('CR200J','2038','绿巨人 · 动力集中',28.5,26.576,9,'LAMMCMMMT',12,1.385,'00a65d','45646e','805a43','CR200J1-A'),
 'crh1a':Unit('CRH1A','1025','大地铁',26.95,26.6,9.5,'HPMMCMFT',12,1.343,'1d629c','39566c','7a4751','CRH1A-200'),
 'crh2a':Unit('CRH2A','2212','统型 · 蓝白子弹头',25.7,25,8.75,'HMMPCFMT',10,1.559,'174b98','555a73','824544','CRH2A-T'),
 'crh2g':Unit('CRH2G','2418','高寒防风沙',25.7,25,8.75,'HMMPCFMT',10,1.56,'225a92','374f74','8c584a','CRH2G'),
 'crh2e':Unit('CRH2E','2121','动卧 · 四人包厢',25.7,25,8.75,'HSSUSSSCSSSSVSST',10,1.57,'193682','344a70','713c45','CRH2E'),
 'crh2eng':Unit('CRH2E','2463','动卧 · 纵向铺位',26.825,25.65,8.75,'HSSUVSSSCSSUVSST',10,1.57,'426aa1','345073','5b3f45','CRH2E-Z'),
 'crh3c':Unit('CRH3C','3001','唐山 · 早期型',25.86,24.825,8.6875,'HPMCIMFT',11,1.446,'1754a4','334465','6b4655','CRH3C-Gen1'),
 'crh5a':Unit('CRH5A','5054','高寒动车',28.05,25.9,9.5,'HMPMMDMT',12,1.34,'175db1','3b657e','81534b','CRH5A'),
 'crh6a':Unit('CRH6A','0616','城际 · 广珠',25.7,25,8.75,'HMMPMFMT',9,1.54,'1867b7','306a93','306a93','CRH6A-Gen3'),
 'crh380a':Unit('CRH380A','2885','长鼻流线型',26.50,25,8.75,'HMMPCFMT',11,1.423,'125aa9','344f7a','734149','CRH380A'),
 'crh380b':Unit('CRH380B','5678','统型 · 八辆编组',26.475,25,8.6875,'HPMMCMFT',11,1.427,'224c9e','315477','833441','CRH380B'),
 'crh380cl':Unit('CRH380CL','5617','十六辆长编组',26.46,24.825,8.6875,'HQIMMMFMC PMMMMFT'.replace(' ',''),11,1.411,'154597','36496e','94474e','CRH380CL'),
 'crh380d':Unit('CRH380D','1517','统型 · 宽体客室',27.85,26.6,9.5,'HPMMCMFT',12,1.407,'174b94','3b5571','80514c','CRH380D-T'),
}
ROLES={
 'H':('head','头车'), 'T':('tail','尾车'), 'M':('mid','二等座'),
 'A':('front','机后二等座'),'P':('panto','二等座 · 升弓'),
 'F':('fold','二等座 · 降弓'),'C':('cafe','餐吧车'),
 'D':('bar_fold','餐吧车 · 降弓'),'I':('first','一等座'),
 'Q':('first_pan','一等座 · 升弓'),'L':('power','FXD1-J 动力车'),
 'S':('sleep','动卧车'), 'U':('sleep_up','动卧车 · 升弓'), 'V':('sleep_down','动卧车 · 降弓')}
# The folding collectors are displayed as fixed poses, not operating rules.
MODULES={'crh2e':'crh2a','crh2eng':'crh2g'}
# 16/17 car trains have business-class end cars and unbroken gangways.
LONG={'cr400afa':'2065','cr400afb':'2116','cr400bfa':'5082','cr400bfb':'5097'}
for _key,_serial in LONG.items():
    _base=_key[:-1]
    _u=UNITS[_base]
    _label=_u.label+'-'+_key[-1].upper()
    _pattern='HIPMMFMMCMPMMFIT' if _key[-1]=='a' else 'HIPMMFMMCMPMMFMIT'
    UNITS[_key]=replace(_u,label=_label,serial=_serial,pattern=_pattern,
                        style=_u.style+' · '+str(len(_pattern))+' 辆长编组',source=_label)
    MODULES[_key]='nose' if _base=='cr400af' else 'cr400bf'
UNITS={k:UNITS[k] for k in list(UNITS)[:4]+list(LONG)+list(UNITS)[4:-len(LONG)]}
WHITE='edf2f3'

def positions(key,role):
    # Preserve stored bogie positions used in the first pack's fleet.
    if key=='cr400af' and role in 'HT':
        return (-7.95,9.85) if role=='H' else (-9.85,7.95)
    u=UNITS[key]
    if role in 'HT':
        front={'crh1a':3.975,'cr400bfc':5.25,'crh6a':4.4,'crh380cl':4.9,
               'crh2a':4.42,'crh2e':4.42,'crh2eng':4.42,'crh2g':4.42,
               'cr200j':6.45,'crh3c':4.69}.get(key,5.81 if key.startswith('cr4') or key.startswith('cr3') else 4.93)
        first=u.head/2-front
        second=2*u.bogies-first
        return (-first,second) if role=='H' else (-second,first)
    return (-u.bogies,u.bogies)

def first_class(key,role):
    if role in 'IQ' or (key in LONG and role in 'HT'): return True
    if role=='H': return key not in ('crh6a','crh2e','crh2eng','crh3c')
    return role=='T' and key in ('cr200j','crh1a','crh5a','crh380cl')

def at(bands,y):
    return next(c for hi,c in bands if hi>=y)

def bays(m,s,a,b,panes,bands,tint):
    lo,hi=1.902,2.773
    y=.91
    for top,color in bands:
        if y<lo: wall(m,s,a,b,y,min(top,lo),color)
        if top>hi: wall(m,s,a,b,max(y,hi),top,color)
        y=top
    belt=at(bands,2.3)
    prev=a
    for z,w in panes:
        wall(m,s,prev,z-w/2,lo,hi,belt)
        window(m,s,z,(lo+hi)/2,w,hi-lo,True,belt,tint)
        prev=z+w/2
    wall(m,s,prev,b,lo,hi,belt)
    stripe(m,s,a,b,1.002,1.023,'a0acb7')

def collector(m,role,key):
    if role not in 'PFDQUV': return
    raised=role in 'PQU'
    d=1 if raised or key in ('crh6a','crh2a','crh2g') else -1
    z=5.32*d
    panto(m,z,3.618,d,raised)
    for x in (-.46,.46):
        for station in (3.04,3.64):
            m.rod((x,3.606,station*d),(x,3.824,station*d),.067,'914637')
        m.rod((x,3.84,3.04*d),(x,3.84,4.63*d),.027,'574a40')
    if key in ('crh2a','crh380a','crh2e','crh2g','crh2eng'):
        # Narrow noise barriers beside the collector well.
        for s in [-1,1]:
            m.box(.96*s,3.545,z-1.53,1.04*s,3.86,z+1.53,'cfd7de')
            m.box(.95*s,3.85,z-1.52,1.05*s,3.886,z+1.52,'94a0ad')
    elif not key.startswith('crh'):
        for x in (-.63,.63):
            m.box(x-.09,3.587,2.19*d,x+.09,3.705,2.77*d,'7a8391')

def skyline(m,key,a,b,bands):
    painter=at(bands,3)
    if key=='cr400bfc': painter=SIL
    shades=[painter,painter,'d9dfe4','c3cbd2','b8c0c9','aebabf','a6b0b9']
    if key=='cr200j': shades=[painter,painter,'636e7a','535e68','5a6671','606c77','68757f']
    if key in ('cr300af','cr300bf'): shades[:4]=[painter]*4
    roof(m,a,b,True,shades)
    if key in ('crh1a','crh5a','cr200j'):
        for d in (-1,1):
            z=(a+3.28 if d<0 else b-2.55)
            m.box(-.799,3.594,z-1.512,.799,3.731,z+1.512,'657381')
            for k in [-1,1]:
                m.rod((0,3.729,z+k*.697),(0,3.763,z+k*.697),.54,'3b4850',n=16)
                for j in range(-4,5):
                    l=(.53**2-(j*.11)**2)**.5
                    m.box(-l,3.763,z+k*.697+j*.11-.016,l,3.782,z+k*.697+j*.11+.016,'8998a1')
    elif key in ('crh3c','crh380b','crh380cl','crh380d'):
        for s in (-1,1):
            for x in (1.202,1.265):
                m.box(s*x,3.46,a+.1,s*(x+.022),3.505 if x<1.25 else 3.478,b-.08,'9fadb9')
    if key.startswith('cr4'):
        m.box(-.35,3.607,a+1.12,.35,3.724,a+1.46,'84949f')

def lounge(m,lo,hi,direction,business=False):
    # Three individual lounge seats per row, with high wrap-around shells.
    for x in (-.951,-.408,.824):
        for i in range(6 if business else 2):
            if business and x==-.408 and i==0: continue
            z=lo+.72+((hi-lo-1.44)/5 if business else 1.39)*i
            if z+.57>hi: continue
            def part(w,y,Y,u,v,c):
                m.box(x-w,y,z+u*direction,x+w,Y,z+v*direction,c,'interior')
            part(.254,1.052,1.392,-.54,.47,WOOD)
            hide='863847@leather'
            _section(m,1,z,direction,x-.242,x+.242,
                     [(1.376,-.418),(1.417,-.483),(1.484,-.48),(1.513,-.434),
                      (1.503,.306),(1.376,.294)],hide)
            _section(m,1,z,direction,x-.255,x+.255,
                     [(1.34,.238),(2.186,.291),(2.265,.334),(2.274,.394),(2.245,.459),
                      (2.172,.474),(1.342,.474)],'e5d5bd',{4:CHROME,5:WOOD,6:WOOD})
            _section(m,1,z,direction,x-.213,x+.213,
                     [(1.43,.091),(1.627,.113),(2.143,.176),(2.208,.193),
                      (2.224,.245),(2.17,.319),(1.456,.311)],hide)
            part(.132,2.029,2.201,.133,.237,CLOTH)
            for t in [-1,1]:
                m.box(x+t*.218,1.31,z-.39,x+t*.252,1.713,z+.31,'e0cda7','interior')
                m.box(x+t*.184,1.701,z-.39,x+t*.249,1.753,z+.31,WOOD,'interior')
                m.box(x+t*.194,1.751,z-.263*direction,x+t*.239,1.758,z-.046*direction,'252e38','interior')
                for d in range(3):
                    m.box(x+t*.203,1.756,z+(-.233+d*.072)*direction,x+t*.227,1.762,z+(-.206+d*.072)*direction,'f2b653' if d==0 else '70c2ca','light')
                a,b=sorted([x+t*.209,x+t*.249])
                _section(m,1,z,direction,a,b,
                         [(1.73,.036),(2.124,.139),(2.219,.212),(2.25,.348),(1.711,.412)],'d9c9b2')
            part(.157,1.773,1.969,.476,.489,'252c30')
            part(.128,1.79,1.952,.49,.492,'224265')
            m.label([(x+direction*l,h,z+direction*.494) for l,h in [(-.113,1.907),(-.113,1.856),(.113,1.856),(.113,1.907)]],
                    '中国铁路','fff4e5','224265','light')
            part(.102,1.818,1.826,.493,.496,'d69d37')
            part(.124,1.604,1.629,.48,.499,INOX)
            if business:
                part(.202,1.103,1.279,-.637,-.492,WOOD)
                part(.22,1.279,1.364,-.661,-.48,hide)
    if business:
        for s in (-1,1):
            m.box(s*1.222,1.077,lo+.1,s*1.314,1.474,hi-.11,WOOD,'interior')
            m.box(s*1.23,2.704,lo+.03,s*1.262,2.73,hi-.03,'f0cf91','light')
        m.box(-.93,1.01,lo+.11,-.324,1.939,lo+1.14,WOOD,'interior')
        m.box(-.948,1.933,lo+.092,-.315,1.968,lo+1.16,'e8d9bc','interior')
        for y in (1.286,1.526,1.766):
            m.box(-.469,y,lo+.44,-.318,y+.038,lo+.844,'b8c0c9','interior')

def intercity(m,segments):
    for lo,hi in segments:
        if hi-lo<1.45: continue
        n=max(1,int((hi-lo)/.95))
        for s in [-1,1]:
            for x in (.533,1.00):
                for i in range(n):
                    z=(lo+hi)/2+(i-(n-1)/2)*.95
                    d=1 if z>(lo+hi)/2 else -1
                    m.box(s*x-.14,1,z-.185,s*x+.14,1.363,z+.185,'7c888e','interior')
                    blue='2573a3@fabric'
                    _section(m,s,z,d,x-.225,x+.225,[(1.352,-.19),(1.395,-.24),(1.466,-.232),
                                                       (1.494,-.202),(1.479,.232),(1.354,.217)],blue)
                    _section(m,s,z,d,x-.226,x+.226,[(1.429,.12),(1.923,.157),(2.032,.183),
                            (2.074,.224),(2.062,.306),(1.936,.313),(1.411,.246)],blue,
                            {2:'76a5c8',3:'76a5c8',4:'76a5c8',5:'76a5c8'})
                    m.box(s*(x-.222),1.593,z-.16,s*(x-.176),1.645,z+.19,'576b81','interior')
                    if x<.9:_places(m,s,z,i+1,'AC' if s>0 else 'DF')
            m.rod((s*.569,2.806,lo),(s*.569,2.806,hi),.023,INOX,'interior')
            for j in range(n):
                z=lo+.43+j*(hi-lo)/n
                m.box(s*.569,2.697,z-.02,s*.586,2.816,z+.02,'5d7788','interior')
                for t in [-1,1]:
                    m.rod((s*.57,2.716,z),(s*.57,2.589,z+t*.081),.014,'edaf36','interior',5)
                m.rod((s*.57,2.589,z-.081),(s*.57,2.589,z+.081),.014,'edaf36','interior',5)

def build(m,key,role):
    u=UNITS[key]
    if role=='L':
        import cr200j
        cr200j.build(m,'cr200j_power')
        return cr200j.MODELS['cr200j_power'][0]
    if role in 'SUV':
        import sleeper
        sleeper.build(m,'crh2e_sleep' if key=='crh2e' else 'crh2e_pod')
        if u.mid!=25.:
            # Lengthen only the central saloon, leaving end doors and couplers unchanged.
            def stretch(z):
                return z+max(-1,min(1,z/9.8))*(u.mid-25)/2
            m.v={(x,y,round(stretch(z),7)):i for (x,y,z),i in m.v.items()}
        collector(m,role,key)
        return u.mid
    if key=='cr400af':
        from coaches import coach
        legacy,length=coach(m.atlas,'cr400af_'+ROLES[role][0])
        m.__dict__.update(legacy.__dict__)
        return length
    cab=role in 'HT'
    mod=import_module(MODULES.get(key,key))
    bands=mod.G_BANDS if key=='crh2g' else mod.BANDS
    length=u.head if cab else u.mid
    a=-length/2+.375
    b=length/2-mod.NOSE if cab else -a
    first=first_class(key,role)
    cafe=role in 'CD'
    city=key=='crh6a'
    pods=key=='crh2eng'
    fx=not key.startswith('crh')
    art=hasattr(mod,'decorate')
    belt=at(bands,2.3)
    dark=int(belt[:2],16)<125
    base=at(bands,1.224)
    brand='复兴号' if fx else '和谐号'
    doorz=[a+1.208]
    if not cab: doorz.append(b-1.208)
    elif key in ('cr400bf','cr400bfa','cr400bfb'): doorz.append(b-.621)
    if city: doorz=[-8.65,-.3] if cab else [-8.35,8.35]
    segments=list(zip([a]+[z+.493 for z in doorz],[z-.493 for z in doorz]+[b]))
    main=max(segments,key=lambda r:r[1]-r[0])
    tint='27475494' if not dark else '1b3b4ca6'
    printed=int(base[:2],16)<100
    txt='ecf4ee' if printed else '27394a'
    for k,(left,right) in enumerate(segments):
        if pods and (left,right)==main:
            import sleeper
            endpods=b-2.135 if cab else -3.316
            sleeper.pod_section(m,left,endpods,10 if cab else 5)
            left=endpods
        space=right-left
        panez=[]
        if space>2.45:
            margin=.41
            avail=space-2*margin
            if cab and not city and right==b: avail-=1.94
            n=(max(1,round(avail/1.81)) if cab else u.count)
            if city: n=([1,3,3] if cab else [1,7,1])[k]
            if pods and cafe: n=7
            if key=='cr200j' and cab: n=9
            if key in LONG and role=='H': n=6
            step=avail/n
            w=min(step-.186,u.width+.071*first)
            if w>.36:
                panez=[(left+margin+step*(i+.5),w) for i in range(n)]
        for s in [-1,1]:
            bays(m,s,left,right,panez,bands,tint)
        if art: mod.decorate(m,left,right,cab,ROLES[role][0])
    for s in [-1,1]:
        for j,z in enumerate(doorz):
            passenger_door(m,s,z,True,('left_' if s<0 else 'right_')+str(j),1 if j==0 else -1,
                           [(3.09,base)] if key in ('crh5a','crh2a','crh2e','crh2g','crh2eng') else bands)
            d=1 if j==0 else -1
            x=W+.014
            m.disc((s*x,1.52,z+d*.617),(s,0,0),.049,'354653')
            m.disc((s*(x+.004),1.52,z+d*.617),(s,0,0),.032,'7de3ac')
            stripe(m,s,z-.107,z+.107,3.109,3.18,'34404b',x)
            stripe(m,s,z-.078,z+.078,3.126,3.167,'ffbc3e',x+.003)
            if j==0 and not city:
                text=('01' if role=='H' else f'{len(u.pattern)-(key=="cr200j"):02d}') if cab else ('CR' if fx else 'CRH')
                m.label(side(s,z-.819,2.385,.348,.235),text,'fff2d0' if dark else '153560',belt,font='din')
        zl,zr=main
        zmid=(zl+zr)*.5
        zs=b-1.04 if city and cab else zmid
        title=u.number if not cab or key in ('crh6a','crh1a','crh3c') else ('一等座' if first else '二等座')
        if key in LONG and role=='H': title='商务座'
        if key.startswith('cr400af') and key in LONG and cab: title=u.number
        if pods and cab: title='纵向动卧'
        if cafe: title='多功能车' if key=='cr400bfc' else '餐车   CAFÉ'
        y=1.527 if key=='cr400bfc' else 1.144 if pods else 1.231
        m.label(side(s,zs,y,1.84 if len(title)>7 else 1.12,.165,1.432),title,txt,at(bands,y),font='din' if title==u.number else 'bold')
        if cab and not city and doorz[-1]<0 and b-main[0]>3:
            m.label(side(s,b-1.183,2.349,1.702,.404),brand,'f6f7ee' if dark else '233e5c',belt,font='serif')
        elif cab:
            m.label(side(s,zmid,2.982,1.529,.158),brand,'243946',at(bands,3),font='serif')
        elif not art and not pods:
            m.label(side(s,zl+1.79,1.231,1.157,.154),('一等座' if first else '二等座') if not cafe else '餐吧',txt,base)
            m.label(side(s,zr-2.105,1.233,1.524,.142),'CHINA RAILWAY',txt,base,font='din')
    cabin(m,a,b,True,cafe,'866256' if first else '52616d' if fx else '526272',racks=not pods)
    lo,hi=doorz[0]+.954,b-.5 if len(doorz)==1 else doorz[-1]-.955
    if pods:
        if cafe: seats(m,3.73,hi,True,False,False,u.seat)
    elif city:
        intercity(m,[(l+.625,r-.625) for l,r in segments])
        for z in doorz:
            for s in [-1,1]:
                for d in [-1,1]:
                    m.rod((s*.805,1.008,z+d*.808),(s*.805,3.134,z+d*.808),.026,'909fa3','interior')
    elif key in LONG and role=='H':
        lounge(m,lo+.11,hi,-1,True)
    else:
        if cab and key.startswith(('cr4','crh380')):
            lounge(m,hi-2.92,hi,-1)
            hi-=3.1
        seats(m,lo,hi,True,first,cafe,u.first if first else u.seat,role=='T')
    floor(m,-.37,a-.375,.37,b-.16 if cab else b+.375,'aisle')
    for j,z in enumerate(doorz): floor(m,-1.06,z-.734,1.06,min(b,z+.734),str(j))
    end_wall(m,a,-1,True,True,base)
    coupler(m,length,-1)
    skyline(m,key,a,b,bands)
    gear=positions(key,'H' if cab else role)
    underframe(m,a,b,True,cab,(-gear[1]+1.95,min(b,-gear[0]-1.95)))
    if cab:
        if key in ('crh2e','crh2g','crh2eng','cr400bfa','cr400bfb'): mod.front(m,b,length/2,serial=u.number)
        else: mod.front(m,b,length/2)
    else:
        end_wall(m,b,1,True,role!='A',base)
        coupler(m,length,1)
        collector(m,role,key)
    return length
