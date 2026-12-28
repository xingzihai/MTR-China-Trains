"""Cut convex windscreen apertures into layered cab shells in local XY.
Retain original side profiles, interpolated decal UVs, and surface normals.
"""
from contextlib import contextmanager
from mesh import cross,sub,unit,norm

def planes(poly):
    edges=[]
    sign=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(poly,poly[1:]+poly[:1]))
    for a,b in zip(poly,poly[1:]+poly[:1]):
        x,y=a
        i,j=b
        u,v=y-j,i-x
        if sign<0:u,v=-u,-v
        if u or v:edges.append((u,v,-u*x-v*y))
    return edges

def split(vertices,edges):
    outside=[]
    for a,b,c in edges:
        if len(vertices)<3:break
        dist=[a*p[0]+b*p[1]+c for p in vertices]
        if min(dist)>-1e-8:continue
        if max(dist)<1e-8:return outside+[vertices],[]
        left,right=[],[]
        for i,p in enumerate(vertices):
            prev=dist[i-1]
            nxt=dist[i]
            if (prev<0)!=(nxt<0):
                t=prev/(prev-nxt)
                mid=tuple(j+t*(k-j) for j,k in zip(vertices[i-1],p))
                left.append(mid);right.append(mid)
            (left if nxt>=0 else right).append(p)
        outside.append(right)
        vertices=left
    return outside,vertices

@contextmanager
def cut(m,b,outline,glaze=()):
    if isinstance(outline[0][0],(int,float)): outline=[outline]
    cuts=[planes(list(poly)) for poly in outline]
    if isinstance(glaze,str):glaze=[glaze]
    glaze={c.lstrip('#').lower() for c in glaze}
    call=m.face
    def face(points,c,g='body',normal=None,uv=None):
        pts=list(points)
        if g not in ('body','exterior') or max(p[2] for p in pts)<b-.005:
            return call(pts,c,g,normal,uv)
        for j in range(1,len(pts)-1):
            tri=[tuple(pts[i])+(tuple(uv[i]) if uv is not None else ()) for i in (0,j,j+1)]
            n=cross(sub(tri[1][:3],tri[0][:3]),sub(tri[2][:3],tri[0][:3]))
            if norm(n)<1e-9: continue
            parts=[tri]
            for edges in cuts:
                pending=[]
                for polygon in parts:
                    out,inside=split(polygon,edges)
                    pending.extend(p for p in out if len(p)>=3)
                    if len(inside)>=3 and c and c.lstrip('#').lower() in glaze:
                        # A tinted external surface and less opaque passenger-facing layer.
                        s=[p[:3] for p in inside]
                        call(s,'22394b64','glass',(0,0,1))
                        call([(x,y,z-.007) for x,y,z in s],'7597a827','glass',(0,0,-1))
                parts=pending
            for poly in parts:
                call([p[:3] for p in poly],c,g,normal,[p[3:] for p in poly] if uv is not None else None)
    m.face=face
    try:
        yield
    finally:
        if getattr(call,'__self__',None) is m:
            del m.face
        else:m.face=call
