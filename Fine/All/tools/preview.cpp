// Shared BVH compiler and low-thread CPU fallback for the offline gallery.
// SPDX-License-Identifier: AGPL-3.0-only
#include <cstring>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>

using namespace std;
constexpr float inf = 1e12f;
struct V {
    float x, y, z;
    float operator[](int i) const { return i == 0 ? x : i == 1 ? y : z; }
    V operator+(V b) const { return {x+b.x,y+b.y,z+b.z}; }
    V operator-(V b) const { return {x-b.x,y-b.y,z-b.z}; }
    V operator*(V b) const { return {x*b.x,y*b.y,z*b.z}; }
    V operator*(float a) const { return {x*a,y*a,z*a}; }
    float dot(V b) const { return x*b.x+y*b.y+z*b.z; }
    V cross(V b) const { return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x}; }
    V unit() const { return *this * (1.f/sqrtf(dot(*this)+1e-30f)); }
};
V vmin(V a,V b) { return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)}; }
V vmax(V a,V b) { return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)}; }
V mix(V a,V b,float weight) { return a+(b-a)*clamp(weight,0.f,1.f); }
float hash01(unsigned x) {
    x ^= x>>16; x *= 0x7feb352dU; x ^= x>>15; x *= 0x846ca68bU; x ^= x>>16;
    return (x>>8)*5.96046448e-8f;
}
float blocks(V v,float scale) {
    return hash01(int(floor(v.x*scale))*0xa2ee6c31U + int(floor(v.y*scale))*0xde6cd453U + int(floor(v.z*scale))*0x8fe34291U);
}
struct Random {
    uint32_t state;
    float next() { return hash01(state+=0x9e3779b9); }
    V sphere() {
        float a=next()*6.283185307f, y=2*next()-1, r=sqrtf(max(0.f,1-y*y));
        return {r*cosf(a),y,r*sinf(a)};
    }
};
// Octahedral compression for three independent corner normals in each
// triangle. The Y pole is shared with preview.py's half_turn implementation.
V decode(float code,V fallback) {
    if(code<1) return fallback;
    int packed=int(code)-1;
    float x=(packed>>12)/2047.5f-1, z=(packed&4095)/2047.5f-1;
    float y=1-abs(x)-abs(z), t=max(0.f,-y);
    return V{x-copysignf(t,x),y,z-copysignf(t,z)}.unit();
}
struct Triangle {
    V origin, e1, e2, n;
    V uv0, uv1, uv2;
    V color;
    int material;
    V n0,dn1,dn2;
    V normal(float u,float v) const {
        return material>=10?(n0+dn1*u+dn2*v).unit():n;
    }
    V center() const { return origin+(e1+e2)*(1.f/3.f); }
};
struct Ray {
    V o,d,r;
    Ray(V o,V d):o(o),d(d),r{1.f/(d.x+1e-27f),1.f/(d.y+1e-27f),1.f/(d.z+1e-27f)} {}
};
struct Bounds {
    V lo{inf,inf,inf}, hi{-inf,-inf,-inf};
    void grow(V p) { lo=vmin(lo,p); hi=vmax(hi,p); }
    void grow(const Bounds& b) { lo=vmin(lo,b.lo); hi=vmax(hi,b.hi); }
    void grow(const Triangle& t) { grow(t.origin); grow(t.origin+t.e1); grow(t.origin+t.e2); }
    float area() const { V d=hi-lo; return d.x*d.y+d.y*d.z+d.x*d.z; }
    float near(const Ray& ray,float t) const {
        V a=(lo-ray.o)*ray.r,b=(hi-ray.o)*ray.r, c=vmin(a,b), d=vmax(a,b);
        float s=max(0.f,max(c.x,max(c.y,c.z)));
        return s<=min(t,min(d.x,min(d.y,d.z))) ? s : inf;
    }
};
struct Node {
    Bounds bounds;
    int first, count, axis;
};
struct Hit {
    float t,u,v;
    const Triangle* tri;
};
struct Scene {
    vector<Triangle> tris;
    vector<Node> tree;
    const unsigned char* texture;
    int tw,th;
    V sun, horizon, zenith, direct;
    void build(int root,int first,int end,int depth=0) {
        Node node{{},first,end-first,0};
        Bounds centers;
        for(int i=first;i<end;i++){
            node.bounds.grow(tris[i]);
            centers.grow(tris[i].center());
        }
        tree[root]=node;
        if(node.count<=4 || depth>=50) return;
        constexpr int N=12;
        float best=node.bounds.area()*node.count;
        int cut=-1;
        for(int a=0;a<3;a++) {
            float len=centers.hi[a]-centers.lo[a];
            if(len<1e-5f) continue;
            Bounds boxes[N],left;
            int counts[N]={},lc=0;
            float costs[N]={};
            for(int i=first;i<end;i++){
                int b=min(N-1,int((tris[i].center()[a]-centers.lo[a])*N/len));
                boxes[b].grow(tris[i]); counts[b]++;
            }
            for(int j=0;j<N;j++){
                left.grow(boxes[j]); lc+=counts[j]; costs[j]=left.area()*lc;
            }
            Bounds right;
            int rc=0;
            for(int j=N-1;j>0;j--){
                right.grow(boxes[j]); rc+=counts[j];
                float cost=right.area()*rc+costs[j-1];
                if(cost<best && rc>0 && rc<node.count) { best=cost; node.axis=a; cut=j; }
            }
        }
        if(cut<0) return;
        float split=centers.lo[node.axis]+(centers.hi[node.axis]-centers.lo[node.axis])*cut/N;
        int mid=partition(tris.begin()+first,tris.begin()+end,[&](const auto& t){return t.center()[node.axis]<split;})-tris.begin();
        if(mid<=first||mid>=end) return;
        node.first=tree.size(); node.count=0;
        tree.resize(tree.size()+2);
        tree[root]=node;
        build(node.first,first,mid,depth+1);
        build(node.first+1,mid,end,depth+1);
    }
    const unsigned char* sample(const Triangle& f,float u,float v) const {
        V uv=f.uv0+f.uv1*u+f.uv2*v;
        int x=clamp(int(uv.x*tw),0,tw-1),y=clamp(int((1-uv.y)*th),0,th-1);
        return texture+(x+y*tw)*4;
    }
    Hit trace(const Ray& ray,float nearT,float farT,bool shadow=false) const {
        Hit hit{farT,0,0,nullptr};
        int stack[64],size=1;
        stack[0]=0;
        while(size) {
            const Node& node=tree[stack[--size]];
            if(node.bounds.near(ray,hit.t)>=inf) continue;
            if(!node.count) {
                int a=(ray.d[node.axis]<0);
                stack[size++]=node.first+1-a;
                stack[size++]=node.first+a;
                continue;
            }
            for (int i=node.first;i<node.first+node.count;i++) {
                const Triangle& f=tris[i];
                V q=ray.d.cross(f.e2);
                float det=f.e1.dot(q);
                if(abs(det)<1e-10f) continue;
                V s=ray.o-f.origin;
                float u=s.dot(q)/det;
                if(u<0||u>1) continue;
                V r=s.cross(f.e1);
                float v=ray.d.dot(r)/det;
                if(v<0||u+v>1) continue;
                float t=f.e2.dot(r)/det;
                if(t<=nearT || t>=hit.t) continue;
                if(f.material>=10 && sample(f,u,v)[3]<(shadow?155:1)) continue;
                hit={t,u,v,&f};
                if(shadow) return hit;
            }
        }
        return hit;
    }
    V sky(V d) const {
        return mix(horizon,zenith,powf(max(0.f,d.y)*7.4f,.78f));
    }
    struct Surface {V rgb;float alpha;};
    Surface surface(const Triangle &f, const Hit &h, V p) const {
        if (f.material>=10) {
            if(tw<2 || th<2) {
                auto a=sample(f,h.u,h.v);
                return {{float(a[0]),float(a[1]),float(a[2])},a[3]/255.f};
            }
            // Bilinear sampling keeps small details legible on steeply oblique faces.
            V uv=f.uv0+f.uv1*h.u+f.uv2*h.v;
            float x=clamp(uv.x*tw-.5f,0.f,tw-1.f);
            float y=clamp((1-uv.y)*th-.5f,0.f,th-1.f);
            int i=min(tw-2,(int)x), j=min(th-2,(int)y);
            auto a=texture+(i+j*tw)*4;
            float u=x-i, v=y-j;
            auto channel=[&](int k) {
                return (a[k]*(1-u)+a[k+4]*u)*(1-v)+(a[k+tw*4]*(1-u)+a[k+4+tw*4]*u)*v;
            };
            return {{channel(0),channel(1),channel(2)},channel(3)/255.f};
        }
        V base=f.color;
        if(f.material==2) base=base*(.70f+.43f*blocks(p,10)+.17f*blocks(p,21));
        if(f.material==3) base=base*(.90f+.13f*blocks(p,6)+.07f*blocks(p,2));
        if(f.material==4) base=base*(.82f+.25f*blocks(p,6)+.11f*blocks(p,2));
        return {base,1};
    }
    // One traced bounce for glazing and polished surfaces. Distant reflections
    // keep their lighting, cabin lights and color; no recursive specular paths.
    V incident(const Ray& ray) const {
        const Hit h=trace(ray,.0002f,110);
        if(!h.tri) {
            V env=sky(ray.d);
            return mix({81,91,99},env,.64f+ray.d.y*3.8f);
        }
        const Triangle& f=*h.tri;
        V p=ray.o+ray.d*h.t, n=f.normal(h.u,h.v);
        if(n.dot(ray.d)>0)n=n*(-1);
        Surface surf=surface(f,h,p);
        V base=surf.rgb;
        if(f.material==11 || f.material==6) return base*1.09f;
        if(surf.alpha<.96f) base=mix(sky(ray.d),base,.68f);
        float lit=max(0.f,n.dot(sun));
        V fill=mix({.385f,.39f,.415f},{.629f,.669f,.742f},.5f+n.y*.5f);
        if(f.material==12) fill=fill+V{.32f,.295f,.24f};
        V result=base*(fill+direct*sqrtf(lit));
        return mix(result,horizon,1-expf(-max(0.f,h.t-10)*.013f));
    }
    static float fresnel(float ndv,float f0) {
        float q=1-clamp(ndv,0.f,1.f),q2=q*q;
        return f0+(1-f0)*q*q2*q2;
    }
    static V glossy(V base,V env,float F) {
        // Linear-light mixing, using gamma-two as a compact sRGB approximation.
        V v=mix(base*base,env*env,F);
        return {sqrtf(v.x),sqrtf(v.y),sqrtf(v.z)};
    }
    V radiance(const Ray& ray,Random& rng,float nearT=0,int layer=0) const {
        Hit h=trace(ray,nearT,inf);
        if(!h.tri) return sky(ray.d);
        const Triangle& f=*h.tri;
        V p=ray.o+ray.d*h.t, plane=f.n, n=f.normal(h.u,h.v);
        if(plane.dot(ray.d)>0) plane=plane*(-1);
        if(n.dot(plane)<0)n=n*(-1);
        if(n.dot(ray.d)>0) n=(n-ray.d*(n.dot(ray.d)+.0001f)).unit();
        const V offset=p+plane*.00039f;
        const Surface surf=surface(f,h,p);
        const V base=surf.rgb;
        const float alpha=surf.alpha;
        if(f.material==6) return mix(base,horizon,n.y<-.5f?.56f:.17f);
        if(f.material==11)return base*1.123f;
        const float ndv=clamp(-n.dot(ray.d),0.f,1.f);
        const V reflected=ray.d+n*(2*ndv);
        if(alpha<.995f && layer<8) {
            // Most windows have a tinted outer pane plus an anti-reflection
            // coating inside. Follow the sightline through both. Keep the
            // transmitted contrast higher at large incidence angles.
            V through=radiance(ray,rng,h.t+.0001f,layer+1);
            float incidence=fresnel(ndv,.044f);
            float optical=alpha*(1.f+.27f*(1-ndv));
            V transmitted=mix(through,base*.84f,min(.96f,optical));
            if(layer==0) {
                V env=incident({offset,(reflected+rng.sphere()*.0035f).unit()});
                float shine=powf(max(0.f,reflected.dot(sun)),410.f);
                env=env+V{345,315,242}*shine;
                // Multicoated windscreens reflect only a small percentage of
                // incident light head-on, but show real scenery at grazing angles.
                float fglass=clamp(incidence*.93f,.032f,.80f);
                transmitted=glossy(transmitted,env,fglass);
            }
            return transmitted;
        }
        const bool train=f.material>=10 && f.material<15;
        const bool inside=f.material==12;
        // Sun disk and cosine-weighted local visibility. The offset follows
        // the actual face plane rather than the interpolated normal to prevent
        // self-intersection near body panel seams.
        V L=(sun+rng.sphere()*.0145f).unit();
        float lambert=max(0.f,L.dot(n));
        if(lambert>0 && (plane.dot(L)<0 || trace({offset,L},0,65,true).tri)) lambert=0;
        float occ=0;
        int taps=train && layer==0 ? 3 : 1;
        V scatter=rng.sphere();
        for(int k=0;k<taps;k++) {
            V bounced=(n+scatter).unit();
            // Opposite sample pairs reduce variance in small crevices.
            scatter=(k%2==0)?scatter*(-1):rng.sphere();
            if(bounced.dot(plane)<.0001f) bounced=bounced-plane*(2*plane.dot(bounced));
            Hit ao=trace({offset,bounced},0,1.65f);
            if(ao.tri) {
                float contact=1.f/(1.f+ao.t*3.4f);
                float opacity=ao.tri->material>=10?sample(*ao.tri,ao.u,ao.v)[3]/255.f:1.f;
                occ+=opacity*contact*(1.f-ao.t/1.65f)/taps;
            }
        }
        V ambient=mix({.235f,.267f,.319f},{.621f,.697f,.773f},.55f+n.y*.45f);
        // Bounce from the platform, plus soft illumination from the twin
        // ceiling strips. The narrow pools at the edge of the ceiling are
        // visible from the driving desk as well as through the side windows.
        if(train)ambient=ambient+V{.042f,.036f,.030f}*max(0.f,-n.y);
        if(inside) {
            float across=abs(abs(p.x)-.88f), under=abs(p.y-3.105f);
            float spill=.095f/(.89f+across*across+under*under*.54f);
            ambient=ambient+V{.365f,.325f,.277f}*(.92f+.08f*n.y)+V{1.f,.945f,.796f}*spill;
        }
        float ambientShadow=1.f-(train?.63f:.47f)*occ;
        V albedo=ambient*ambientShadow+direct*sqrtf(lambert)*(inside?.82f:1.f)*(1-.26f*occ);
        V lit=base*albedo;
        if(train || f.material==1) {
            float brightness=(base.x+base.y+base.z)/765.f;
            float saturation=(max(base.x,max(base.y,base.z))-min(base.x,min(base.y,base.z)))/255.f;
            bool window=f.material==13 || (f.material==10 && base.z>base.x*1.26f && base.z<113 &&
                base.x<58 && base.y>base.x && p.y>1.59f && p.y<3.24f);
            bool alloy=!window && f.material==14 && brightness>.29f && saturation<.115f;
            bool rubber=!window && brightness<.175f && f.material==14;
            float rough=window?.095f:alloy?.32f:rubber?.68f:inside?.55f:f.material==14?.46f:.24f;
            float F0=window?.052f:alloy?.36f:rubber?.022f:inside?.025f:.039f;
            float F=fresnel(ndv,F0)*(1-.72f*rough);
            if(!window && !alloy) F*=.84f;
            V env=mix({55,66,74},sky(reflected),.48f+reflected.y*2.3f);
            if(layer==0 && (window||alloy||(!inside && !rubber && F>.026f))) {
                V jitter=rng.sphere()*(rough*rough*.42f);
                // Slightly anisotropic scattering along the brushed grain.
                if(alloy) jitter=jitter*V{.84f,.49f,1.46f};
                V bounce=(reflected+jitter).unit();
                if(bounce.dot(plane)>.001f) env=incident({offset,bounce});
            }
            float spec=0;
            if(lambert>0) {
                // GGX microfacet distribution, Schlick/Smith visibility,
                // and a dielectric varnish or metal-dependent Fresnel term.
                V halfV=(L-ray.d).unit();
                float ndh=max(0.f,n.dot(halfV));
                float vdh=max(0.f,-ray.d.dot(halfV));
                float a=max(.025f,rough*rough),a2=a*a;
                float denom=1.f+(a2-1.f)*ndh*ndh;
                float D=a2/(3.14159265f*denom*denom);
                float G1=ndv*(1-a*.5f)+a*.5f;
                float G2=lambert/(lambert*(1-a*.5f)+a*.5f);
                spec=clamp(D*fresnel(vdh,F0)*G2/(4*G1),0.f,2.6f);
            }
            if(alloy)lit=lit*.91f;
            if(inside)F*=.29f;
            lit=glossy(lit,env,F*(1-occ*.85f));
            lit=lit+V{98,91,81}*(sqrtf(spec)*(1-occ*.75f));
        }
        float air=max(0.f,h.t-18)*(train?.0022f:.0098f);
        return mix(lit,horizon,1-expf(-air));
    }
};
// std430 buffers for the OpenGL 4.3 path. Node and triangle fields with
// integral values are exact for these scenes (< 2^24 nodes and triangles).
int upload(const Scene& scene) {
    if(scene.tree.size()>=1u<<24 || scene.tris.size()>=1u<<24)return 2;
    uint32_t header[3]={0x3156424dU,uint32_t(scene.tree.size()),uint32_t(scene.tris.size())};
    fwrite(header,sizeof(header),1,stdout);
    for(auto& node:scene.tree){
        V a=node.bounds.lo,b=node.bounds.hi;
        float bounds[]={a.x,a.y,a.z,float(node.first),b.x,b.y,b.z,float(node.count?node.count:-1-node.axis)};
        fwrite(bounds,sizeof(bounds),1,stdout);
    }
    for(auto& f:scene.tris) {
        V a=f.origin,b=f.e1,c=f.e2;
        float tri[]={a.x,a.y,a.z,float(f.material),b.x,b.y,b.z,f.uv0.x,c.x,c.y,c.z,f.uv0.y,
                     f.uv1.x,f.uv1.y,f.uv2.x,f.uv2.y,f.color.x,f.color.y,f.color.z,0};
        fwrite(tri,sizeof(tri),1,stdout);
    }
    return ferror(stdout)!=0;
}

int main(int argc,char** argv){
    const bool gpu=argc==2 && strcmp(argv[1],"--bvh")==0;
    int w,h,spp,n,tw,th;
    auto read=[](void* ptr,size_t bytes){
        if(fread(ptr,1,bytes,stdin)!=bytes) exit(1);
    };
    read(&w,4);read(&h,4);read(&spp,4);read(&n,4);read(&tw,4);read(&th,4);
    Scene scene;
    V eye,target; float fov;
    read(&eye,12);read(&target,12);read(&fov,4);
    read(&scene.sun,12);read(&scene.horizon,12);read(&scene.zenith,12);read(&scene.direct,12);
    scene.sun=scene.sun.unit();
    vector<unsigned char> tex(gpu?0:tw*th*4);
    if(!gpu)read(tex.data(),tex.size());
    scene.texture=tex.data();scene.tw=tw;scene.th=th;
    scene.tris.reserve(n);
    for(int i=0;i<n;i++) {
        float t[19];read(t,sizeof(t));
        V a{t[0],t[1],t[2]},b=V{t[5],t[6],t[7]}-a,c=V{t[10],t[11],t[12]}-a;
        V uv{t[3],t[4],0},du=V{t[8],t[9],0}-uv,dv=V{t[13],t[14],0}-uv;
        V face=b.cross(c).unit(),n0=face,dn1{},dn2{};
        if(!gpu && t[18]>=10 && t[15]>=1) {
            n0=decode(t[15],face);
            dn1=decode(t[16],face)-n0;
            dn2=decode(t[17],face)-n0;
        }
        scene.tris.push_back({a,b,c,face,uv,du,dv,{t[15],t[16],t[17]},(int)t[18],n0,dn1,dn2});
    }
    scene.tree.resize(1);
    scene.build(0,0,n);
    if(gpu)return upload(scene);
    vector<unsigned char> pixels(w*h*3);
    V forward=(target-eye).unit(),right=forward.cross({0,1,0}).unit(),up=right.cross(forward);
    float lens=2*tanf(fov*3.141592654f/360.f)/w;
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<h;y++) for(int x=0;x<w;x++) {
        Random rng{uint32_t(y*w+x)*0xbfea3519U};
        V total{};
        float dx=rng.next(),dy=rng.next();
        for (int j=0;j<spp;j++) {
            // Quasi-uniform, independently rotated sample sets per pixel.
            float sx=fmodf(dx+j*.75487767f,1.f),sy=fmodf(dy+j*.56984029f,1.f);
            V d=(forward+right*((x+sx-w*.5f)*lens)+up*((h*.5f-y-sy)*lens)).unit();
            V rgb=scene.radiance({eye,d},rng);
            total=total+rgb*rgb;
        }
        for(int k=0;k<3;k++) pixels[3*(y*w+x)+k]=(unsigned char)clamp(sqrtf(total[k]/spp)+.5f,0.f,255.f);
    }
    fwrite(pixels.data(),1,pixels.size(),stdout);
}
