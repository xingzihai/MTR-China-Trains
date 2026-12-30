"""Open, walkable control cabs and a coupled driver position for the local viewer."""
from importlib import import_module
import cockpit,emu
from mesh import Mesh
from coaches import floor

# Heights in metres from the model datum, only for the practice camera.
# Locomotive-hauled consists inherit the camera of their leading unit.
def practice_eye(key):
    if key in ('df11','df11g','crh380a','crh380b','crh380cl','crh380d'):
        return 2.67
    if key in ('cr400bfc','cr300bf','crh2a','crh2e','crh3c',
               'hxd1','hxd1c','hxd1d'):
        return 2.64
    return 2.59

def instrument(m,key,u,z,x):
    cockpit.furnish(m,key,u,z,x)
    return dict(eye=[x,practice_eye(key),round(z-.68,6)],desk=round(z,6),controls=cockpit.controls(key,u,z,x),
                k=.625 if abs(x)>.22 else 1.,vmax=cockpit.scale(key,u))

def loco(m,key,z,x,paint,double):
    u=dict(kind='loco',accent=paint,number=key.upper())
    spec=instrument(m,key,u,z,x)
    if not double:
        # A second outward-facing desk, mirrored across the machinery room.
        t=Mesh(m.atlas)
        cockpit.furnish(t,key,u,z,x)
        m.terminals.extend((-a,b,-c,-d) for a,b,c,d in t.terminals)
        v={i:m._id(m.v,(-a,b,-c)) for (a,b,c),i in t.v.items()}
        n={i:m._id(m.vn,(-a,b,-c)) for (a,b,c),i in t.vn.items()}
        uv={i:m._id(m.vt,p) for p,i in t.vt.items()}
        for g,faces in t.groups.items():
            g={'cabforward':'cabreverse','cabreverse':'cabforward'}.get(g,g)
            m.groups[g].extend(tuple((v[i],uv[j],n[k]) for i,j,k in f) for f in faces)
    return spec

def unit(m,key,unit,length,power):
    mod=import_module(emu.MODULES.get(key,'nose' if key=='cr400af' else key))
    u=dict(kind='loco' if power else 'emu',accent=unit.paint,number=unit.number)
    if power:
        z,x=mod.desk('cr200j_power')
        return instrument(m,key,u,z,x)
    b=5.42 if key=='cr400af' else length/2-mod.NOSE
    dz,x=mod.desk(key)
    z=b+dz
    floor(m,-.915,b-.315,.915,z-.286,'cab')
    I='interior'
    # Finished vestibule and glass panels to each side of a wide central entrance.
    depth=z+.18-b
    steps=max(1,round(depth/1.25))
    for j in range(steps):
        m.box(-1.138,.934,b+j*depth/steps,1.138,1.001,b+(j+1)*depth/steps,'475664@rubber',I)
    for s in (-1,1):
        m.box(s*.627,1,b-.026,s*.68,3.125,b+.02,'3c4859',I)
        m.box(s*.68,1,b-.015,s*1.314,1.757,b+.019,'d6dadd',I)
        m.box(s*.68,1.732,b-.023,s*1.314,1.788,b+.02,'81909b',I)
        m.box(s*.68,2.39,b-.017,s*1.314,2.421,b+.012,'637583',I)
        for d in (-1,1):
            m.face([(s*.681,1.78,b),(s*1.32,1.78,b),(s*1.32,3.09,b),(s*.681,3.09,b)],'3349636b','glass',(0,0,d))
        m.box(s*.709,3.094,b,s*.957,3.125,b+.142,'fff6d9','light')
        m.rod((s*.731,1.433,b-.071),(s*.731,2.185,b-.071),.019,'a7acb0@metal',I,10)
        for yy in (1.433,2.185):m.rod((s*.731,yy,b-.071),(s*.731,yy,b),.019,'a7acb0@metal',I,8)
        m.box(s*.71,1.338,b-.021,s*1.295,1.403,b-.017,unit.paint,I)
    m.box(-1.322,2.973,b-.045,1.322,3.127,b+.026,'354659',I)
    m.label([(.595,3.114,b-.048),(.595,2.986,b-.048),(-.595,2.986,b-.048),(-.595,3.114,b-.048)],'司机室   •   CAB','fff5d7','354659',I)
    from detail import driving
    m.profile['cabDepth']=dz
    driving.skirt(m,b,z+.185,1.138)
    driving.hood(m,b,z,key)
    return instrument(m,key,u,z,x)
