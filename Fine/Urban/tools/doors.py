"""Metro vehicle door spacing, paired moving leaves and MTR platform detection."""
from coaches import W,side,softcorners,stripe,floor
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import pi,cos,sin

DARK='27343a'
GASKET='172027'
INOX='b7bdbf'
LINER='e1e5e6'
LIGHT='fff3c5'
SHOES='fff050'
BEIGE='e9e5da'
INK='223446'

@lru_cache(maxsize=48)
def font(size,bold=True):
    path='/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc'
    return ImageFont.truetype(path,size,index=2)

def intervals(key,u,a,b):
    """Paired sliding leaves need a full door width of run-out on each end."""
    n=u['nd']
    if not n: return 0,[]
    dw=min(u.get('doorwidth',1.3), (b-a-.26)/(2*n))
    assert dw>=.85,(key,dw,a,b,n)
    margin=dw+.117
    zs=[(a+b)/2] if n==1 else [a+margin+i*(b-a-2*margin)/(n-1) for i in range(n)]
    if n==1 and u['cab'] and not u['single']:
        zs[0]=min(b-margin,(a+b)/2+min(1.4,.19*(b-a)))
    return dw,zs

def color_at(u,y):
    return next((c for hi,c in u['bands'] if hi>=y),u['bands'][-1][1])

def map_art(m,key,u):
    # A line-coloured strip map. Station dots intentionally denote selected stops.
    cache=('metro_map',key)
    if cache not in m.atlas.tiles:
        pts=[u['start']]+list(u['via'])+[u['dest']]
        width=640
        f=Image.new('RGBA',(width,76),'#f8f9f6')
        d=ImageDraw.Draw(f)
        c='#'+u['accent']
        route=str(u.get('mapCode',u['line'])).replace('有轨电车','').replace('号线','').replace('磁浮示范线','SMT').replace('旅游线','').replace('光谷空轨','光谷').replace('快速线','').replace('磁浮快线','磁浮')[:3] or 'T'
        d.rounded_rectangle((3,5,53,70),6,fill=c)
        d.text((28,35),route,anchor='mm',font=font(26 if len(route)<3 else 14),fill='white',stroke_width=1,stroke_fill='#353535')
        step=580/len(pts)
        centers=[round(56+step*(j+.5)) for j in range(len(pts))]
        d.line((centers[0],18,centers[-1],18),fill=c,width=6)
        for i,(x,name) in enumerate(zip(centers,pts)):
            r=9 if i in (0,len(pts)-1) else 7
            d.ellipse((x-r,18-r,x+r,18+r),fill='white',outline=c,width=4)
            size=min(19,max(9,int((step-1)/max(1,len(name))+.25)))
            if len(name)>4:
                p=len(name)//2
                for j,t in enumerate([name[:p],name[p:]]):
                    d.text((x,37+20*j),t,anchor='mm',font=font(min(17,int((step-2)/len(t)))),fill='#19293b')
            else:d.text((x,47),name,anchor='mm',font=font(size),fill='#19293b')
        m.atlas.tile(cache,f)
    return m.atlas.tiles[cache]

def warning(m,local=False):
    cache='doorwarn-tw' if local else 'doorwarn'
    if cache not in m.atlas.tiles:
        f=Image.new('RGBA',(206,37),'#f4b52b')
        d=ImageDraw.Draw(f)
        d.polygon([(4,31),(18,5),(32,31)],fill='#25333e')
        d.line((18,14,18,21),fill='white',width=3)
        d.ellipse((17,24,19,26),fill='white')
        d.text((114,17),'請勿倚靠車門' if local else '请勿倚靠车门',anchor='mm',font=font(25),fill='#172333')
        m.atlas.tile(cache,f)
    return m.atlas.tiles[cache]

def doorway(m,key,u,mod,s,z,width,index):
    h=width/2
    stem=('l' if s<0 else 'r')+str(index)
    threshold=1.002
    top=2.948
    tall=u['kind'] in ('sky','tram') or u.get('tall',False)
    bottom,upper=(1.215 if tall else 1.836),2.773
    if key in ('tpbr','tpyel'):bottom=1.70
    base=u['door']
    m.box(s*1.06,1,z-h,s*1.526,1,z+h,'ffffff','hit_door_'+stem)
    m.box(s*1.30,.955,z-h-.056,s*1.468,.998,z+h+.056,'939ea5')
    m.box(s*1.335,.994,z-h,s*1.414,1.001,z+h,'ffc341')
    for t in (-1,1):
        m.box(s*1.31,.998,z+t*h,s*1.435,3.07,z+t*(h+.037),GASKET)
        m.box(s*1.308,1.02,z+t*(h+.037),s*1.33,3.069,z+t*(h+.058),INOX)
    m.box(s*1.302,top,z-h,s*1.42,3.09,z+h,color_at(u,3.04))
    m.box(s*1.267,top,z-h-.12,s*1.313,3.142,z+h+.12,'49545b','interior')
    m.face(side(-s,z,3.047,width+.098,.171,-1.263),None,'light',uv=map_art(m,key,u))
    stripe(m,s,z-.143,z+.143,3.012,3.105,DARK,1.435)
    stripe(m,s,z-.114,z+.114,3.03,3.085,'efb63f',1.437)
    # The two meshes share ONE hit_door. MTR maps each leaf individually.
    for t in (-1,1):
        name=stem+('_p' if t>0 else '_n')
        g='door_'+name
        x=1.428
        a,b=sorted([z+t*.002,z+t*(h-.005)])
        center=(a+b)/2
        gap=.092 if h>.72 else .083
        lo,hi=a+gap,b-gap
        m.doors[g]=(s*1.72,-t*16*(h+.038))
        def plate(sign,low,high,inner,outer,paint,dist):
            if outer>inner+1e-5 and high>low+1e-5:
                m.face(side(sign,(inner+outer)/2,(high+low)/2,outer-inner,high-low,dist),paint,g)
        # Real through openings for both leaf windows, plus lining and gasket.
        for L,H,A,B in [(1.006,bottom,a,b),(bottom,upper,a,lo),(bottom,upper,hi,b),(upper,top-.006,a,b)]:
            y=L
            for end,col in (u['bands'] if base=='bands' else [(3.09,base)]):
                if end>y:
                    plate(s,y,min(end,H),A,B,col,x)
                    y=end
                if y>=H:break
            plate(-s,L,H,A,B,'c3cbd0' if key.startswith('hk') else LINER,-1.355)
        m.box(s*1.352,1.005,z+t*.001,s*1.432,top-.003,z+t*.02,GASKET,g)
        m.box(s*1.354,1.007,z+t*(h-.02),s*1.435,top-.008,z+t*(h-.003),'7f8b90',g)
        if 'door_trim' in u:
            edge=(z+t*.045) if key=='sjz1' else center+t*(h/2-.045)
            stripe(m,s,edge-.0275,edge+.0275,1.013,top-.006,u['door_trim'],1.434,g)
        stripe(m,s,a+.015,b-.015,1.019,1.065,'a9b2b8',1.431,g)
        stripe(m,-s,a+.018,b-.018,1.013,1.072,'939da4',-1.352,g)
        y=(bottom+upper)/2
        def ring(offset,inset,rad):
            return [(s*offset,j,i) for i,j in softcorners(center,y,hi-lo-2*inset,upper-bottom-2*inset,rad)]
        outer=ring(x,0,0)
        frame=ring(1.432,.032,.074)
        inside=ring(1.352,.034,.071)
        inner=ring(1.355,0,0)
        for i in range(len(outer)):
            m.face([outer[i-1],outer[i],frame[i],frame[i-1]],GASKET,g,(s,0,0))
            m.face([inside[i-1],inside[i],inner[i],inner[i-1]],DARK,g,(-s,0,0))
            m.face([frame[i-1],frame[i],inside[i],inside[i-1]],'445059',g,(0,y-frame[i][1],center-frame[i][2]))
        pane='pane_'+name
        m.face(ring(1.402,.033,.073),'1c394e79',pane,(s,0,0))
        m.face(ring(1.396,.033,.073),'96b8c834',pane,(-s,0,0))
        for sign in (-1,1):
            stripe(m,s*sign,lo+.063,hi-.063,upper-.131,upper-.105,'78a1ab6b',sign*1.408,pane)
        # Safety sticker printed on the inner door leaf.
        m.face(side(-s,center,1.684,.394,.071,-1.349),None,g,uv=warning(m,key in ('tpbr','tpyel','khlrt','dhlrt')))
        if tall:
            # Contrasting markings across full-height door glazing.
            stripe(m,s,a+.026,b-.026,1.841,1.882,'f0eac5',1.436,g)
            for j in range(3):
                k=center+(j-1)*.114
                stripe(m,s,k-.021,k+.021,1.797,1.829,'e9dfc4',1.435,g)
            if t>0 and u['kind']=='tram':
                for r,c,d in ((.083,'202b32',1.437),(.065,'69c377',1.442),(.038,'f5fae1',1.446)):
                    m.disc((s*d,1.493,z+.129),(s,0,0),r,c,g)
        if hasattr(mod,'door_art'): mod.door_art(m,key,s,center,h,x+.008,g)
        # Reference triangle corrects the raw OBJ X sign before MTR maps each leaf.
        m.face([(-s*1.06,.998,z+t*h),(-s*1.061,.998,z+t*h),(-s*1.06,.999,z+t*(h-.001))],'373d44','ref_'+name)
