"""Fit cab emblems to the actual painted shell of the packaged fleet.

The 3-D cuts are indexed by the original *faces*, including baked curve
subdivisions. Never overwrite the side artwork or carve a rectangular hole.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
from collections import defaultdict
import io, json, hashlib
import numpy as np
from PIL import Image
from identity import path
from detail import cab_fields,cab_extra

DATA=Path(__file__).resolve().parents[2]/'detail'
def blob(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def surface(vertices,body):
    # Construct a local orthographic depth buffer on the +Z end of the car.
    # Exclude rearward geometry and the unrelated cab contents.
    w,h=601,881
    screen=np.full((h,w),-1.e5)
    triangles=vertices[body]
    a=triangles.min(axis=1)
    b=triangles.max(axis=1)
    mask=(a[:,0]<.75)&(b[:,0]>-.75)&(a[:,1]<2.95)&(b[:,1]>.75)&(b[:,2]>vertices[:,2].max()-1.65)
    data=triangles[mask].copy()
    data[:,:,:2]=(data[:,:,:2]+[.75,-.75])*400
    for A,B,C in data:
        dx,dy,dz=B-A
        ex,ey,ez=C-A
        det=dx*ey-dy*ex
        if abs(det)<.001:continue
        x0=max(0,int(min(A[0],B[0],C[0])))
        y0=max(0,int(min(A[1],B[1],C[1])))
        x1=min(w,int(max(A[0],B[0],C[0]))+1)
        y1=min(h,int(max(A[1],B[1],C[1]))+1)
        if x1<=x0 or y1<=y0:continue
        sx=np.arange(x0,x1)-A[0]
        sy=np.arange(y0,y1)[:,None]-A[1]
        u=(sx*ey-sy*ex)/det
        v=(sy*dx-sx*dy)/det
        active=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)
        here=screen[y0:y1,x0:x1]
        np.maximum(here,A[2]+u*dz+v*ez,out=here,where=active)
    return screen

def fit(screen,xy,stem):
    # Fit longitudinal and vertical camber at the mount (robust to blade
    # edges, panel gaps and isolated hardware). Preserve clear glass behind.
    x,y=xy.T
    centre=(xy.max(axis=0)+xy.min(axis=0))/2.
    a,b=np.floor((xy.min(axis=0)+[.75,-.75])*400).astype(int)
    c,d=np.ceil((xy.max(axis=0)+[.75,-.75])*400).astype(int)
    window=screen[max(b,0):d+1,max(a,0):c+1]
    yy,xx=np.nonzero(window>5)
    assert len(xx)>8,(stem,centre)
    z=window[yy,xx]
    x=(xx+max(a,0))/400.-.75-centre[0]
    y=(yy+max(b,0))/400.+.75-centre[1]
    mat=np.stack([x*x,y*y,x,y,x*y,np.ones_like(x)],axis=1)
    ok=z>np.percentile(z,75)-.19
    for _ in range(4):
        coeff=np.linalg.lstsq(mat[ok],z[ok],rcond=None)[0]
        residual=z-mat@coeff
        ok=np.abs(residual)<max(.003,2.85*np.median(abs(residual[ok])))
    # Do not let a windscreen seam pull the glyph into a sharp saddle.
    coeff[:2]=np.clip(coeff[:2],-.85,.85)
    coeff[2:4]=np.clip(coeff[2:4],-.85,.85)
    coeff[4]=np.clip(coeff[4],-.45,.45)
    err=z-mat@coeff
    coeff[-1]+=min(.028,max(.0,np.percentile(err,99.3)))+.004
    # Straddles the transition between the rake and lower windshield.
    if stem.startswith('hz19_'): coeff[-1]+=.010
    if stem.startswith('sh11_'): coeff[-1]+=.006
    return centre,coeff
def remove(raw,rec,stem):
    sections=raw.rstrip(b'\n').split(b'\ng ')
    header=sections[0]
    groups=[]
    gone=[]
    ranges={i for a,b in rec['faces'] for i in range(a,b)}
    removed=[]
    first=0
    for part in sections[1:]:
        title,*fs=part.split(b'\nf ')
        last=first+len(fs)
        if any(first<b and last>a for a,b in rec['faces']):
            removed.extend(b'f '+v for i,v in enumerate(fs,first) if i in ranges)
            fs=[v for i,v in enumerate(fs,first) if i not in ranges]
        if not fs:
            name=title.splitlines()[0].decode()
            assert name.startswith('repeat_body_'),(stem,name)
            gone.append(name)
        else:
            groups.append(b'\nf '.join([title]+fs))
        first=last
    assert len(removed)==rec['n'] and hashlib.sha256(b'\n'.join(removed)).hexdigest()==rec['sha'],stem
    return header,groups,gone

def mount(raw,rec,stem,art,samples,wh):
    header,groups,gone=remove(raw,rec,stem)
    if not art:return b'\ng '.join([header]+groups)+b'\n',gone
    before,vt=header.split(b'\nvt ',1)
    vt,vn=vt.split(b'\nvn ',1)
    verts=np.fromstring(before.split(b'\nv ',1)[1].replace(b'\nv ',b' '),sep=' ').reshape(-1,3)
    faces=[]
    for part in groups:
        if part.splitlines()[0] in (b'body',b'glass',b'metal',b'light'):
            data=part.split(b'\nf ',1)[1].replace(b'\nf ',b' ').replace(b'/',b' ')
            faces.append(np.fromstring(data,sep=' ',dtype=np.int32).reshape(-1,3,3)[:,:,0]-1)
    screen=surface(verts,np.concatenate(faces))
    mainxy=np.concatenate([np.array(p,dtype='d') for _,level,p,_ in art if level>=5])*1e-6
    fit_main=fit(screen,mainxy,stem)
    nv=len(verts);nt=vt.count(b'\nvt ')+1;nn=vn.count(b'\nvn ')+1
    addv=[];addt=[];addn=[];addf=[]
    colours={}
    kind=stem.split("_")[0]
    fascia=cab_extra if kind in cab_extra.PLACE else cab_fields
    custom=kind in fascia.PLACE
    def at(x,y):
        return (x-centre[0],y-centre[1])
    def coord(x,y):
        X,Y=at(x,y)
        z=aa*X*X+bb*Y*Y+cc*X+dd*Y+ee*X*Y+ff+level*.00117
        return x,y,fascia.skin(stem,x,y,z,level)
    def normal(x,y):
        if custom:
            # Surface gradients follow the actual fascia on a blended panel.
            step=.0005
            n=np.array([coord(x-step,y)[2]-coord(x+step,y)[2],
                        coord(x,y-step)[2]-coord(x,y+step)[2],2*step])
            return n/np.linalg.norm(n)
        X,Y=at(x,y)
        n=np.array([-(2*aa*X+cc+ee*Y),-(2*bb*Y+dd+ee*X),1.])
        return n/np.linalg.norm(n)
    index={}
    def vertex(x,y):
        token=(round(x,7),round(y,7),level)
        if token not in index:
            p=coord(x,y)
            addv.append('v %.7f %.7f %.7f'%p)
            addn.append('vn %.7f %.7f %.7f'%tuple(normal(x,y)))
            index[token]=(nv+len(addv),nn+len(addn))
        return index[token]
    def emit(p,q,r,refine=0):
        dx,dy=q-p
        ex,ey=r-p
        area=dx*ey-dy*ex
        if abs(area)<1.e-9:return
        if area<0:q,r=r,q
        # Adaptive bisection bounds chord error on rounded and raked cabs.
        def deviation(delta):
            x,y=delta
            d=abs(aa*x*x+bb*y*y+ee*x*y)
            return max(d,.58*(x*x+y*y)) if custom else d
        errors=(deviation(p-q),deviation(q-r),deviation(r-p))
        if max(errors)>.004:
            for _ in range(errors.index(max(errors))):p,q,r=q,r,p
            mid=(p+q)*.5
            emit(p,mid,r);emit(mid,q,r);return
        # A sub-millimetre sliver may span the curved surface diagonally
        # even when chord error on all three edges is below tolerance.
        # Subdivide it before deciding whether it needs a flat normal.
        planar=None
        if stem in ('cs2_head','hz19_head') and abs(area)<.00005:
            points=np.round([coord(*v) for v in (p,q,r)],7)
            cross=np.cross(points[1]-points[0],points[2]-points[0])
            length=np.linalg.norm(cross)
            if length<1.e-11:return
            if min(cross@normal(*v) for v in (p,q,r))<length*.2:
                if refine<3:
                    lengths=[d@d for d in (p-q,q-r,r-p)]
                    for _ in range(lengths.index(max(lengths))):p,q,r=q,r,p
                    mid=(p+q)*.5
                    emit(p,mid,r,refine+1)
                    emit(mid,q,r,refine+1)
                    return
                planar=cross/length
        nodes=[vertex(*p),vertex(*q),vertex(*r)]
        if planar is not None:
            addn.append('vn %.7f %.7f %.7f'%tuple(planar))
            nodes=[(v,nn+len(addn)) for v,_ in nodes]
        addf.append('f '+' '.join(f'{v}/{tex}/{n}' for v,n in nodes))
    plates={}
    for ink,level,xy,tri in art:
        pts=np.array(xy,dtype='d')*1e-6
        # Wide backing plates and distant numbers need their own local fit.
        separate=stem.startswith(('cs2_','tyexp_','tyloc_')) and level<5
        if separate:
            letter=(pts[:,1].mean()>1.49)
            if letter not in plates:
                whole=[np.array(v,dtype='d')*1e-6 for _,z,v,_ in art if z<5 and (np.mean(np.array(v)[:,1])>1490000)==letter]
                plates[letter]=fit(screen,np.concatenate(whole),stem)
            centre,coefs=plates[letter]
        else:centre,coefs=fit_main
        aa,bb,cc,dd,ee,ff=coefs
        if ink not in colours:
            X,Y=samples[ink]
            addt.append('vt %.8f %.8f'%(X/wh[0],1.-Y/wh[1]))
            colours[ink]=nt+len(addt)
        tex=colours[ink]
        for i,j,k in tri:emit(pts[i],pts[j],pts[k])
    assert addf and len(addf)<12000,(stem,len(addf))
    assert groups[0].startswith(b'body\n')
    groups[0]+=b'\n'+'\n'.join(addf).encode()
    header=b'\n'.join([before,'\n'.join(addv).encode(),b'vt '+vt,'\n'.join(addt).encode(),
                      b'vn '+vn,'\n'.join(addn).encode()])
    print(stem,rec['n'],'->',len(addf),'faces',gone,flush=True)
    return b'\ng '.join([header]+groups)+b'\n',gone

def uninstance(models,names,read,write):
    done=set()
    for m in models:
        prop=path(m['modelPropertiesResource'])
        if prop in done:continue
        done.add(prop)
        d=json.loads(read(prop))
        orphan={name for p in d['parts'] if set(p['names'])&set(names) for name in p['positionDefinitions']}
        assert len(orphan)==len(names)
        d['parts']=[p for p in d['parts'] if not set(p['names'])&set(names)]
        assert not {p for t in d['parts'] for p in t['positionDefinitions']}&orphan
        write(prop,blob(d))
        pos=path(m['positionDefinitionsResource'])
        t=json.loads(read(pos))
        t['positionDefinitions']=[p for p in t['positionDefinitions'] if p['name'] not in orphan]
        write(pos,blob(t))

def apply(vs,read,write):
    targets=json.loads((DATA/'nose_targets.json').read_text())
    shapes=json.loads((DATA/'nose_vectors.json').read_text())
    models=defaultdict(list)
    sheets=defaultdict(set)
    for v in vs:
        m=v['models'][0]
        r=m['modelResource']
        if not r.startswith('mtr:cnmetro/'):continue
        stem=Path(r).stem
        if stem in targets:
            models[stem].append(m)
            sheets[path(m['textureResource'])].add(stem)
    assert set(models)==set(targets)
    for tex,stems in sorted(sheets.items()):
        im=Image.open(io.BytesIO(read(tex))).convert('RGBA')
        inks=sorted({c for s in stems for c,*_ in shapes[s.split('_')[0]]})
        assert len(inks)<=32,(tex,inks)
        palette={c:(520+i*16,152) for i,c in enumerate(inks)}
        for c,(x,y) in palette.items():
            im.paste('#'+c,(x-8,y-8,x+8,y+8))
        buf=io.BytesIO()
        im.save(buf,'PNG',compress_level=3)
        write(tex,buf.getvalue())
        for stem in sorted(stems):
            name=path(models[stem][0]['modelResource'])
            data,missing=mount(read(name),targets[stem],stem,shapes[stem.split('_')[0]],palette,im.size)
            write(name,data)
            if missing:uninstance(models[stem],missing,read,write)
    return len(models),'cab meshes',len(shapes),'fleet keys'
