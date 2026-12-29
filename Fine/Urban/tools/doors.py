"""Metro vehicle door spacing, paired moving leaves and MTR platform detection."""
from coaches import W,side,stripe,floor
from detail import glazing,linemap,entry

DARK='27343a'
GASKET='172027'
INOX='b7bdbf'
LINER='e1e5e6'
LIGHT='fff3c5'
SHOES='fff050'
BEIGE='e9e5da'
INK='223446'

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

def doorway(m,key,u,mod,s,z,width,index):
    h=width/2
    stem=('l' if s<0 else 'r')+str(index)
    threshold=1.002
    top=2.948
    tall=u['kind'] in ('sky','tram') or u.get('tall',False)
    bottom,upper=(1.215 if tall else 1.836),2.773
    if key in ('tpbr','tpyel'):bottom=1.70
    base=u['door']
    liner='c3cbd0' if key.startswith('hk') else LINER
    if u['kind']=='heritage':liner='84563b' if key.startswith('hkt') else 'a87845'
    m.box(s*1.06,1,z-h,s*1.526,1,z+h,'ffffff','hit_door_'+stem)
    m.box(s*1.30,.955,z-h-.056,s*1.468,.998,z+h+.056,'939ea5')
    m.box(s*1.335,.994,z-h,s*1.414,1.001,z+h,'ffc341')
    for t in (-1,1):
        m.box(s*1.31,.998,z+t*h,s*1.435,3.07,z+t*(h+.037),GASKET)
        m.box(s*1.308,1.02,z+t*(h+.037),s*1.33,3.069,z+t*(h+.058),INOX)
    m.box(s*1.302,top,z-h,s*1.42,3.09,z+h,color_at(u,3.04))
    m.box(s*1.267,top,z-h-.12,s*1.313,3.142,z+h+.12,'49545b','interior')
    linemap.mount(m,key,u,s,z,width)
    from detail import information
    information.door_frame(m,s,z,width)
    if index==0 and not u.get('luggage'):information.call_button(m,s,z,h,1)
    for t in (-1,1):
        name=stem+('_p' if t>0 else '_n')
        g='door_'+name
        x=1.428
        a,b=sorted([z+t*.002,z+t*(h-.005)])
        center=(a+b)/2
        gap=.092 if h>.72 else .083
        lo,hi=a+gap,b-gap
        information.leaf(m,g,s,z,h,t)
        information.city_trim(m,g,s,z,h,index,t,bottom)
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
            plate(-s,L,H,A,B,liner,-1.355)
        m.box(s*1.352,1.005,z+t*.001,s*1.432,top-.003,z+t*.02,GASKET,g)
        m.box(s*1.354,1.007,z+t*(h-.02),s*1.435,top-.008,z+t*(h-.003),'7f8b90',g)
        if 'door_trim' in u:
            edge=(z+t*.045) if key=='sjz1' else center+t*(h/2-.045)
            stripe(m,s,edge-.0275,edge+.0275,1.013,top-.006,u['door_trim'],1.434,g)
        stripe(m,s,a+.015,b-.015,1.019,1.065,'a9b2b8',1.431,g)
        stripe(m,-s,a+.018,b-.018,1.013,1.072,'939da4',-1.352,g)
        y=(bottom+upper)/2
        face=(color_at(u,bottom+.027),color_at(u,upper-.027)) if base=='bands' else base
        glazing.door(m,s,center,y,hi-lo,upper-bottom,g,'pane_'+name,
                     skin=face,liner=liner)
        entry.finish(m,key,u,s,z,h,t,g,bottom,upper)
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
