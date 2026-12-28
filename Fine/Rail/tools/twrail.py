"""Taiwan trains. The running gear uses the project's common MTR gauge."""
from importlib import import_module
from math import sin,cos,pi
import emu
from coaches import side,stripe,cabin,wall,passenger_door,window,seats,floor,roof,underframe,end_wall,CHROME,INOX,I,W
from running import coupler
LOCAL={'emu800','emu900'}
STOPS={'tw700t':'南港 台北 板桥 桃园 新竹 苗栗 台中 彰化 云林 嘉义 台南 左营','temu1000':'台北 瑞芳 宜兰 罗东 花莲','temu2000':'台北 宜兰 花莲 玉里 台东','emu3000':'台北 花莲 台东 屏东 高雄','emu800':'基隆 七堵 台北 板桥 桃园 中坜 新竹','emu900':'基隆 七堵 南港 松山 台北 板桥 树林'}
LINES={'tw700t':'台湾高铁','temu1000':'宜兰线 · 北回线','temu2000':'东部干线','emu3000':'东部干线 · 南回线','emu800':'纵贯线','emu900':'纵贯线'}
def stock():
    U=emu.Unit
    return {
      'tw700t':U('700T','03','橙黑双带 · 第 6 车商务车厢',27.,25.,8.75,'HMMPMIMMPMMT',11,1.54,'ec7425','495e7c','8a4a3a','700T'),
      'temu1000':U('TEMU1000','1001','太鲁阁号 · 橙色斜带',21.25,20.5,7.0,'HMPMMPMT',10,1.49,'f49523','435b83','435b83','TEMU1000'),
      'temu2000':U('TEMU2000','2001','普悠玛号 · 红白彩绘',21.10,20.5,7.0,'HMPMMPMT',10,1.49,'da1d39','985357','985357','TEMU2000'),
      'emu3000':U('EMU3000','3001','新自强号 · 第 6 车腾云座舱',21.75,20.5,7.0,'HPMMMIMPMMPT',10,1.45,'4b5d6e','6f6c69','926846','EMU3000'),
      'emu800':U('EMU800','801','微笑号 · 蓝黄彩带',21.60,20.30,7.0,'HMPMMPMT',8,1.50,'1b5593','28738a','3875a1','EMU800'),
      'emu900':U('EMU900','901','区间车 · 绿带笑脸',21.58,20.30,7.0,'HMPMPMMPMT',8,1.50,'80be41','42667a','ce9156','EMU900')}
def family(key):return '台湾高铁' if key=='tw700t' else '台铁'
def title(key,u):
    suffix={'temu1000':' 太鲁阁号','temu2000':' 普悠玛号','emu3000':' 新自强号','emu800':' 微笑号','emu900':' 区间车'}
    return family(key)+' '+u.label+suffix.get(key,'')
def role(key,r):
    return {'H':'头车','T':'尾车','M':'中间车','P':'受电弓车','I':'商务车厢' if key=='tw700t' else '腾云座舱'}[r]
def note(key,u):
    return f'{len(u.pattern)} 辆 · {LINES[key]}。'+('每侧三对双开门。' if key in LOCAL else '')+'尾车已反向。示例编组按游戏尺寸简化，受电弓为静态展示。'
def positions(key,u,r):
    if r in 'HT':
        d=u.head/2-(4.50 if key=='tw700t' else 3.59)
        e=u.bogies*2-d
        return (-d,e) if r=='H' else (-e,d)
    return (-u.bogies,u.bogies)

def leaf(m,s,z,j,d,band):
    # A wide doorway is a pair of independent leaves, each with its own
    # doorway, reference and moving glass pane for the MTR 4 OBJ loader.
    name=('l' if s<0 else 'r')+str(j)+('a' if d<0 else 'b')
    g='door_'+name;pane='pane_'+name
    m.doors[g]=(s*1.68,-d*11.7)
    c=z+d*.337
    def box(y,Y,a,b,col,x=1.427):
        m.box(s*1.362,y,c+a,s*x,Y,c+b,col,g)
    for y,Y,a,b in [(1.008,1.853,-.331,.331),(2.82,3.077,-.331,.331),(1.853,2.82,-.331,-.219),(1.853,2.82,.219,.331)]:box(y,Y,a,b,'b6c4cb')
    for a in [-.331,.327,-.226,.218]:
        box(1.85 if abs(a)<.28 else 1.012,2.82 if abs(a)<.28 else 3.076,a,a+.01,'152431',1.432)
    for h in [1.847,2.82]:box(h-.023,h+.023,-.226,.226,'172633',1.433)
    m.face(side(s,c,2.341,.44,.96,1.408),'214553a6',pane)
    m.face(side(-s,c,2.341,.44,.96,-1.39),'9ac6d739',pane)
    y=1.008
    for top,color in band:
        if top>y and y<1.85:stripe(m,s,c-.321,c+.321,y,min(1.842,top),color,1.432,g)
        y=top
    stripe(m,-s,c-.28,c+.28,1.09,1.21,INOX,-1.355,g)
    m.label(side(-s,c,1.716,.535,.08,-1.35),'請勿倚靠車門','273645','f7c445',g)
    m.box(s*1.04,1,c-.334,s*1.52,1,c+.334,'ffffff','hit_door_'+name)
    m.face([(-s*1.04,.998,c-.334),(-s*1.041,.998,c-.334),(-s*1.04,.999,c-.333)],'454a54','ref_'+name)
    m.box(s*1.319,.977,z-.672,s*1.484,1.001,z+.672,'878c8f') if d==1 else None
    m.box(s*1.317,1,z+d*.67,s*1.433,3.09,z+d*.698,'34444e')

def local_interior(m,u,l,r,key,section):
    if r-l<1.05:return
    length=r-l-.34;mid=(l+r)/2
    # Transverse and longitudinal seating alternate near vestibules.
    if section in (1,2) and length>3.4 and ((section==1) if key=='emu900' else (section==2)):
        emu.intercity(m,[(l+.06,r-.06)])
    else:
        count=max(1,int(length/.445))
        for s in [-1,1]:
            m.box(s*.844,1.176,l+.171,s*1.317,1.402,r-.171,'5b646b',I)
            for i in range(count):
                z=l+.17+(i+.5)*length/count
                color=('b87378' if i==0 and section==2 else u.seat)+'@fabric'
                for x,y,X,Y in [(.817,1.381,1.304,1.482),(1.215,1.465,1.307,1.945)]:
                    m.box(s*x,y,z-length/count*.48,s*X,Y,z+length/count*.48,color,I)
            for z in (l+.16,r-.16):
                m.box(s*.80,1.377,z-.021,s*1.312,2.067,z+.021,'95a1a9',I)
                m.rod((s*.804,1.519,z),(s*.804,3.112,z),.022,CHROME,I)
    for s in [-1,1]:
        m.rod((s*.513,2.895,l),(s*.513,2.895,r),.021,CHROME,I)
        for z in (l+.08,r-.08):
            m.rod((s*.513,2.895,z),(s*.513,3.149,z),.027,CHROME,I)
        for i in range(int(length/.494)):
            z=l+.43+.494*i
            m.box(s*.502,2.727,z-.025,s*.528,2.918,z+.025,'455161',I)
            points=[(s*.517,2.746,z),(s*.517,2.602,z-.081),(s*.517,2.602,z+.081)]
            for A,B in zip(points,points[1:]+points[:1]):m.rod(A,B,.016,'fff3db',I,5)

def build(m,key,u,r):
    mod=import_module(key)
    local=key in LOCAL
    speed=key=='tw700t'
    cab=r in 'HT'
    bands=mod.BANDS
    length=u.head if cab else u.mid
    a=-length/2+.375
    b=length/2-mod.NOSE if cab else -a
    # 3 wide entrances per side on the locals, single leaves on reserved trains.
    if local:
        lo=a+2.135
        hi=b-1.45 if cab else b-2.135
        doors=[lo,(lo+hi)/2,hi]
    else:
        doors=([a+1.34,b-.873] if cab and speed else [a+1.34] if cab or (speed and r=='I') else [a+1.34,b-1.34])
    radius=.685 if local else .493
    spans=list(zip([a]+[z+radius for z in doors],[z-radius for z in doors]+[b]))
    tint='1a394aa0' if key=='emu900' else '234250a6'
    for j,(l,h) in enumerate(spans):
        usable=h-l-.54
        reserve=1.63 if cab and not local and not speed and j==len(spans)-1 else 0
        usable-=reserve
        n=round(usable/1.68) if usable>1.13 else 0
        if local and j in (1,2):n=2 if cab else 3
        panes=[(l+.27+usable*(i+.5)/n,min(usable/n-.192,u.width)) for i in range(n)]
        for s in [-1,1]:
            emu.bays(m,s,l,h,panes,bands,tint)
            if local:
                for i in range(4):stripe(m,s,l,h,1.092+.079*i,1.108+.079*i,'8d9ba4',1.424)
                stripe(m,s,l,h,2.987,3.002,'7e898e',1.424)
        if hasattr(mod,'decorate'):mod.decorate(m,l,h,cab,emu.ROLES[r][0])
    mid=max(spans,key=lambda x:x[1]-x[0])
    for s in [-1,1]:
        for j,z in enumerate(doors):
            if local:
                for d in [-1,1]:leaf(m,s,z,j,d,bands)
                m.box(s*1.32,3.064,z-.691,s*1.437,3.088,z+.691,'202932')
                m.box(s*1.28,3.031,z-.66,s*1.32,3.132,z+.66,'273339',I)
                m.label(side(-s,z,3.083,1.104,.083,-1.268),'下一站   南港' if key=='emu900' else '下一站   桃園','f6bd53','192f39','light')
                m.box(-1.29,1.006,z-.676,1.29,1.014,z+.676,'d2a239@rubber',I)
            else:passenger_door(m,s,z,True,('left_' if s<0 else 'right_')+str(j),1 if j==0 else -1,bands)
            stripe(m,s,z-.089,z+.089,3.11,3.166,'324548',1.423)
            stripe(m,s,z-.067,z+.067,3.124,3.152,'febf40',1.429)
            m.disc((s*1.431,1.518,z+(.817 if local else .58)),(s,0,0),.036,'81b357')
        label='商務車廂' if speed and r=='I' else '騰雲座艙' if r=='I' else u.label
        zl,zr=mid;zs=(zl+zr)*.5
        m.label(side(s,zs,1.167,1.02,.149,1.434),label,'25394e',emu.at(bands,1.167))
        if not local:
            dest={'tw700t':'高鐵   左營','temu1000':'太魯閣  花蓮','temu2000':'普悠瑪  臺東','emu3000':'自強   臺東'}[key]
            m.label(side(s,zl+1.021,2.976,1.447,.16,1.432),dest,'ffda84','121d24','light')
            if cab and not speed and not hasattr(mod,'decorate'):
                m.label(side(s,b-.93,2.36,1.17,.288,1.431),'台灣高鐵' if speed else '臺鐵','d06528' if speed else '405362',emu.at(bands,2.36))
        else:
            m.label(side(s,zs,2.965,1.498,.156,1.433),'區間車    基隆' if key=='emu900' else '區間車   新竹','a1f275' if key=='emu900' else 'ffcd73','132127','light')
    cabin(m,a,b,True,False,'7e6951' if r=='I' else '58606a',racks=not local)
    if local:
        for j,(l,h) in enumerate(spans):local_interior(m,u,l+.05,h-.05,key,j)
    else:
        lo,hi=doors[0]+.838,b-.515 if len(doors)==1 else doors[-1]-.838
        seats(m,lo,hi,True,r=='I' or not speed,False,u.first if r=='I' else u.seat,r=='T')
    floor(m,-.37,a-.375,.37,b-.16 if cab else b+.375,'aisle')
    for j,z in enumerate(doors):floor(m,-1.06,z-.787,1.06,min(b,z+.787),str(j))
    base=emu.at(bands,1.21)
    end_wall(m,a,-1,True,True,base)
    coupler(m,length,-1)
    emu.skyline(m,key,a,b,bands)
    gear=positions(key,u,'H' if cab else r)
    underframe(m,a,b,True,cab,(-gear[1]+1.95,min(b,-gear[0]-1.95)))
    if cab:mod.front(m,b,length/2,serial=u.number)
    else:
        end_wall(m,b,1,True,True,base)
        coupler(m,length,1)
        emu.collector(m,r,key)
    return length
