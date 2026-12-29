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

def intervals(key,u,cab,a,b):
    """Keep the nominal pitch where the driver's compartment allows it."""
    n=u.get('headDoors',u['doors']) if cab else u['doors']
    dw=u.get('doorwidth',1.4 if u['mid']>21 or u['doors']==5 else 1.30)
    pitch=u.get('pitch',6.13 if key=='dg2' else u['mid']/u['doors'])
    if n!=u['doors']: pitch=(b-a)/n
    if cab:
        rear=dw+.085
        pitch=min(pitch,(b-a-rear-dw/2-.154)/(n-1))
        offset=min(u['mid']/(2*u['doors'])-.345,b-a-(n-1)*pitch-dw/2-.16)
        offset=max(rear,offset)
        zs=[a+offset+i*pitch for i in range(n)]
    else:
        zs=[(i-(n-1)/2)*pitch for i in range(n)]
    assert zs[0]-dw>=a-.18 and zs[-1]+dw/2<b-.13,(key,n,zs,dw,a,b)
    return dw,zs

def color_at(u,y):
    return next((c for hi,c in u['bands'] if hi>=y),u['bands'][-1][1])

def doorway(m,key,u,mod,s,z,width,index):
    h=width/2
    stem=('l' if s<0 else 'r')+str(index)
    threshold=1.002
    top=2.948
    tall=key=='hz19'
    bottom,upper=(2.326 if u.get('luggage') else 1.215 if tall else 1.836),2.547 if u.get('luggage') else 2.773
    base=u['door']
    liner='c3cbd0' if key.startswith('hk') else LINER
    m.box(s*1.06,1,z-h,s*1.526,1,z+h,'ffffff','hit_door_'+stem)
    m.box(s*1.30,.955,z-h-.056,s*1.468,.998,z+h+.056,'939ea5')
    m.box(s*1.335,.994,z-h,s*1.414,1.001,z+h,'ffc341')
    for t in (-1,1):
        m.box(s*1.31,.998,z+t*h,s*1.435,3.07,z+t*(h+.037),GASKET)
        m.box(s*1.308,1.02,z+t*(h+.037),s*1.33,3.069,z+t*(h+.058),INOX)
    m.box(s*1.302,top,z-h,s*1.42,3.09,z+h,color_at(u,3.04))
    m.box(s*1.267,top,z-h-.12,s*1.313,3.142,z+h+.12,'49545b','interior')
    if u.get('luggage'):
        m.label(side(-s,z,3.047,width+.098,.171,-1.263),'行李裝卸　BAGGAGE','efeff2','653c84','light')
    else:
        linemap.mount(m,key,u,s,z,width)
    from detail import information
    information.door_frame(m,s,z,width)
    if index==0 and not u.get('luggage'):information.call_button(m,s,z,h,1)
    # The two meshes share ONE hit_door. MTR maps each leaf individually.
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
        if u.get('luggage'):
            stripe(m,s,lo-.01,hi+.01,2.301,2.57,'7a8493',1.435,g)
            for j in range(4):
                stripe(m,s,lo+.01,hi-.01,2.32+j*.06,2.344+j*.06,'343d48',1.438,g)
            stripe(m,s,a+.033,b-.033,1.258,1.966,'9da4ab',1.437,g)
            m.label(side(s,center,1.837,.415,.116,1.441),'行李車','ffffff','68418a',g)
        elif hasattr(mod,'door_art'): mod.door_art(m,key,s,center,h,x+.008,g)
        # Reference triangle corrects the raw OBJ X sign before MTR maps each leaf.
        m.face([(-s*1.06,.998,z+t*h),(-s*1.061,.998,z+t*h),(-s*1.06,.999,z+t*(h-.001))],'373d44','ref_'+name)
