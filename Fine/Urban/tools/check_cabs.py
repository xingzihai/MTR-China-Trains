"""Verify usable driving stations against the released ZIP, requiring only NumPy
and the pack's companion gallery/catalog.js. Usage: python3 check_cabs.py ZIP"""
from pathlib import Path
from zipfile import ZipFile
import json,sys
import numpy as np
def point_inside(lo, hi, p):
    return (lo<=p).all() and (hi>=p).all()
def check(car, raw, config, positions=None):
    name=car['key']
    floors={}; triangles=[]; classes=[]
    parts={n:p for p in config['parts'] for n in p['names']}
    assert parts['glass']['renderStage']=='INTERIOR_TRANSLUCENT'
    if positions is None:
        text=raw.decode('ascii')
        pre,*groups=text.split('\ng ')
        vertices=np.fromstring(pre.split('\nv ',1)[1].split('\nvt ',1)[0].replace('\nv ',' '),
                               sep=' ').reshape((-1,3))
        positions={}
        for group in groups:
            g=group.split('\n',1)[0]
            t=group.split('\nf ',1)[1].replace('\nf ',' ').replace('/',' ')
            f=np.fromstring(t,sep=' ',dtype='i4').reshape((-1,3,3))[:,:,0]-1
            positions[g]=vertices[f]
    for g,tris in positions.items():
        if g.startswith('hit_floor_'):
            assert parts[g]['type']=='FLOOR' and parts[g]['positionDefinitions']==['main']
            assert (abs(tris[:,:,1]-1)<1e-6).all()
            floors[g[10:]]=(tris.min((0,1)),tris.max((0,1)))
        if g.startswith(('hit_','ref_')):continue
        triangles.append(tris)
        classes.extend([g]*len(tris))
    cab=floors['cab'];aisle=floors['aisle']
    overlap=np.minimum(cab[1],aisle[1])-np.maximum(cab[0],aisle[0])
    assert overlap[2]>.001 and overlap[0]>.60, (name,'aisle-cab floor gap',overlap)
    x,y,z=car['cab']['eye']
    assert any(point_inside(lo,hi,[x,1,z]) for lo,hi in floors.values()),(name,'unsupported eye',x,y,z)
    # Sample the direct walking path on the joined floor.
    for t in np.linspace(0.,1.,81):
        p=[x*t,1,aisle[1][2]-1.4+(z-aisle[1][2]+1.4)*t]
        assert any(point_inside(lo,hi,p) for lo,hi in floors.values()), (name,'no floor',p)
    tris=np.concatenate(triangles)
    labels=np.asarray(classes)
    # Test projection on xy, all intersections from the eye up to the front.
    a=tris[:,0];b=tris[:,1]-a;c=tris[:,2]-a
    det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
    ok=abs(det)>1e-11
    det=np.where(ok,det,1.)
    def ray(X,Y):
        u=((X-a[:,0])*c[:,1]-(Y-a[:,1])*c[:,0])/det
        v=(b[:,0]*(Y-a[:,1])-b[:,1]*(X-a[:,0]))/det
        Z=a[:,2]+u*b[:,2]+v*c[:,2]
        valid=ok&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1.00000001)&(Z>z+.00005)
        return sorted((round(float(p-z),4),str(g)) for p,g in zip(Z[valid],labels[valid]))
    good=0; bad=[]
    for X in (x,x-.095,x+.095):
        for Y in (2.53,2.59,2.62):
            hits=ray(X,Y)
            if hits and all(g=='glass' for _,g in hits):good+=1
            else:
                # Wiper arms outside the glass cross two offset lines on
                # historic trams. Never allow misses, interior walls, or a
                # blocked centre/standing sightline.
                assert X!=x and Y!=2.62 and hits and hits[0][1]=='glass', (name,X,Y,hits)
                bad.append((round(X,3),Y,hits[:5]))
    print(name,good,'clear rays, overlap %.3f'%overlap[2],'eye',x,round(z,3),'reach',round(cab[1][2]-z,3),bad if bad else '')
    return good,len(bad)
def main(path):
    cards=json.loads((path.parent/'gallery/catalog.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
    with ZipFile(path) as pack:
        file=lambda id: pack.read('assets/'+id.replace(':','/'))
        cars={x['id']:x for x in json.loads(file('mtr:mtr_custom_resources.json'))['vehicles']}
        total=np.zeros(2,dtype='i4')
        for card in cards:
            head=cars[card['formation'][0]['id']]
            model=head['models'][0]
            total+=check(card,file(model['modelResource']),json.loads(file(model['modelPropertiesResource'])))
        print('TOTAL',len(cards),*total)
if __name__=='__main__':main(Path(sys.argv[1]))
