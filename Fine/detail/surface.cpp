// SPDX-License-Identifier: AGPL-3.0-only
// Offline refinement of the actual MTR vehicle meshes, in metres.
// Input is private to surface.py. No normals or files are shared between builds.
#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

struct Vec {
    double x,y,z;
    double operator[](int j) const {return j==0 ? x : j==1 ? y : z;}
    Vec operator+(Vec b) const {return {x+b.x,y+b.y,z+b.z};}
    Vec operator-(Vec b) const {return {x-b.x,y-b.y,z-b.z};}
    Vec operator*(double s) const {return {x*s,y*s,z*s};}
    double dot(Vec b) const {return x*b.x+y*b.y+z*b.z;}
    Vec cross(Vec b) const {return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    double length() const {return sqrt(dot(*this));}
    Vec unit() const {return *this*(1/max(1e-16,length()));}
};
struct UV {double u,v;};
struct Corner {int v,t,n;};
struct Face {Corner a[3];};
struct Group {
    string name;
    vector<Face> faces;
    bool keep() const {return name.rfind("hit_",0)==0 || name.rfind("ref_",0)==0;}
    bool window() const {return name=="glass" || name.rfind("pane_",0)==0;}
    bool base() const {return name=="body" || name=="interior";}
    bool lamp() const {return name=="entrylit" || name=="light" || name=="headlight" || name=="taillight" ||
                              name=="cabopen" || name=="cabclosed" || name=="cabforward" || name=="cabreverse" || name=="cabdepot";}
};
static vector<Vec> v,normals;
static vector<UV> uv;
static vector<array<double,4>> coating;
static vector<Group> groups;
static int width,height;

struct Grid {
    int x,y,z;
    bool operator==(Grid b) const {return x==b.x && y==b.y && z==b.z;}
};
struct Key {
    size_t operator()(Grid a) const {
        return (a.x*73856093u) ^ (a.y*19349663u) ^ (a.z*83492791u);
    }
};
unordered_map<Grid,int,Key> normalIds,uvIds;
int insertNormal(Vec a) {
    auto r=normalIds.emplace(Grid{int(round(a.x*1e6)),int(round(a.y*1e6)),int(round(a.z*1e6))},int(normals.size()));
    if(r.second) normals.push_back(a);
    return r.first->second;
}
int insertUV(UV a) {
    auto r=uvIds.emplace(Grid{int(round(a.u*1e7)),int(round(a.v*1e7)),0},int(uv.size()));
    if(r.second) uv.push_back(a);
    return r.first->second;
}
double cornerAngle(Vec a,Vec b) {
    return atan2(a.cross(b).length(),a.dot(b));
}

// Angle weighting gives the same result either way a quad is triangulated.
// Only blend across actual edges. A pane touching a mask, a light or an
// actuator is intentionally a separate surface. Keep analytic tube normals.
void smooth(Group& g) {
    if(g.keep())return;
    auto& faces=g.faces;
    vector<vector<int>> adjacent(v.size());
    vector<double> weights;
    vector<Vec> fn;
    for(int i=0;i<(int)faces.size();++i){
        auto& f=faces[i].a;
        Vec a=v[f[0].v],b=v[f[1].v],c=v[f[2].v];
        Vec u=(b-a).cross(c-a);
        bool specified=f[0].n!=f[1].n || f[1].n!=f[2].n || u.length()<1e-11;
        fn.push_back(specified ? normals[f[0].n] : u.unit());
        for(int j=0;j<3;++j){
            int k=f[j].v;
            if(!specified) adjacent[k].push_back(i*3+j);
            weights.push_back(specified ? 0. : cornerAngle(v[f[(j+1)%3].v]-v[k],v[f[(j+2)%3].v]-v[k]));
        }
    }
    const double limit=g.window() ? .82 : .765;
    for(auto& fan:adjacent){
        if(fan.empty())continue;
        vector<int> label(fan.size(),-1);
        for(int o=0;o<int(fan.size());++o){
            if(label[o]>=0)continue;
            label[o]=o;
            // Partition at sharp creases, then collect all incident faces.
            vector<int> fill{o};
            Vec sum{};
            for(size_t p=0;p<fill.size();++p){
                int item=fan[fill[p]],i=item/3,j=item%3;
                sum=sum+fn[i]*weights[item];
                auto &a=faces[i].a;
                int left=a[(j+1)%3].v,right=a[(j+2)%3].v;
                for(int t=o+1;t<int(fan.size());++t){
                    if(label[t]!=-1)continue;
                    int h=fan[t]/3,k=fan[t]%3;
                    if(fn[i].dot(fn[h])<limit || fn[fan[o]/3].dot(fn[h])<.54)continue;
                    auto& b=faces[h].a;
                    if(left==b[(k+2)%3].v || right==b[(k+1)%3].v){
                        label[t]=o;fill.push_back(t);
                    }
                }
            }
            if(sum.length()<1e-10)continue;
            int ni=insertNormal(sum.unit());
            for(int t:fill){int k=fan[t];faces[k/3].a[k%3].n=ni;}
        }
    }
}

// Split a shared edge only if both triangles describe a continuous curved
// skin. Cubic Hermite midpoint projected to the end tangent planes. A 3 mm
// cap keeps raised lettering and lenses clear of the interpolated surface.
struct Edge {
    int i=-1,j=0,count=0,point=0;
    Vec shift{};
    double error=0;
};
uint64_t edgeKey(int a,int b){
    return (uint64_t(min(a,b))<<32)|uint32_t(max(a,b));
}
void refine(Group& g) {
    if(g.name!="body" && g.name!="glass")return;
    vector<Face>& faces=g.faces;
    unordered_map<uint64_t,Edge> edges;
    edges.reserve(faces.size()*2);
    vector<uint64_t> candidates;
    for(int i=0;i<int(faces.size());++i){
        auto& f=faces[i].a;
        for(int j=0;j<3;++j){
            Corner a=f[j],b=f[(j+1)%3];
            Vec p=v[a.v],q=v[b.v],d=q-p;
            double l2=d.dot(d);
            if(l2<.000441 || l2>.36 || min(p.y,q.y)<.315)continue;
            uint64_t k=edgeKey(a.v,b.v);
            Edge &e=edges[k];
            if(++e.count==1){e.i=i;e.j=j;continue;}
            if(e.count>2 || a.n==b.n)continue;
            auto& other=faces[e.i].a;
            Corner opp=other[e.j],opq=other[(e.j+1)%3];
            if(opp.v!=b.v || opp.n!=b.n || opq.n!=a.n)continue;
            Vec u=normals[a.n],w=normals[b.n];
            if(u.dot(w)<.72)continue;
            double da=d.dot(u),db=d.dot(w);
            if(da*db>=0 || min(abs(da),abs(db))<.1*max(abs(da),abs(db)))continue;
            Vec shift=(w*db-u*da)*.125;
            // Thin faces near sharp returns can invert if one edge moves
            // farther than its local altitude, even within the overall cap.
            double length=sqrt(l2);
            double altitude=min(d.cross(v[f[(j+2)%3].v]-p).length(),
                                d.cross(v[other[(e.j+2)%3].v]-p).length())/length;
            double distance=shift.length();
            e.error=min({distance,.003,.038*length,.108*altitude});
            if(e.error<.00063)continue;
            e.shift=shift*(e.error/distance);
            candidates.push_back(k);
        }
    }
    sort(candidates.begin(),candidates.end(),[&](auto a,auto b){
        double x=edges.at(a).error,y=edges.at(b).error;
        return x==y?a<b:x>y;
    });
    const size_t budget=min(size_t(2650),faces.size()/5);
    size_t count=0;
    for(auto k:candidates){
        auto &e=edges.at(k);if(e.count!=2)continue;
        if(count++>=budget)break;
        e.point=int(v.size());
        v.push_back((v[k>>32]+v[uint32_t(k)])*.5+e.shift);
    }
    vector<Face> out;
    out.reserve(faces.size()+count*2);
    for(auto& face:faces){
        auto& f=face.a;
        Corner mid[3]{};
        int mask=0;
        for(int j=0;j<3;++j){
            auto a=f[j],b=f[(j+1)%3];
            if(a.n==b.n)continue;
            auto it=edges.find(edgeKey(a.v,b.v));
            if(it==edges.end() || !it->second.point)continue;
            auto t=uv[a.t],s=uv[b.t];
            mid[j]={it->second.point,a.t==b.t?a.t:insertUV({(t.u+s.u)*.5,(t.v+s.v)*.5}),
                    insertNormal((normals[a.n]+normals[b.n]).unit())};
            mask|=1<<j;
        }
        if(!mask){out.push_back(face);continue;}
        if(mask==7){
            for(int i=0;i<3;++i)out.push_back({{f[i],mid[i],mid[(i+2)%3]}});
            out.push_back({{mid[0],mid[1],mid[2]}});
        } else if(!(mask&(mask-1))){
            int i=mask>>1;
            out.push_back({{f[i],mid[i],f[(i+2)%3]}});
            out.push_back({{mid[i],f[(i+1)%3],f[(i+2)%3]}});
        } else {
            int i=mask==3?0:mask==6?1:2,j=(i+1)%3,k=(i+2)%3;
            out.push_back({{mid[i],f[j],mid[j]}});
            out.push_back({{f[i],mid[i],f[k]}});
            out.push_back({{mid[i],mid[j],f[k]}});
        }
    }
    faces.swap(out);
}

// Short-range, object-space visibility. Exclude glass and animated parts
// from the occluders, so opening the doors cannot leave a shadow behind.
struct Bounds {
    Vec lo={1e6,1e6,1e6},hi={-1e6,-1e6,-1e6};
    void grow(Vec p) {
        lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
        hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
    }
    bool hit(Vec o,Vec inv,double dist)const {
        double a=(lo.x-o.x)*inv.x,b=(hi.x-o.x)*inv.x;
        double c=(lo.y-o.y)*inv.y,d=(hi.y-o.y)*inv.y;
        double e=(lo.z-o.z)*inv.z,f=(hi.z-o.z)*inv.z;
        return max(max(.002,min(a,b)),max(min(c,d),min(e,f)))<=min(min(dist,max(a,b)),min(max(c,d),max(e,f)));
    }
};
struct Occluder {
    Vec a,e,f,c;
    void test(Vec o,Vec dir,double& dist)const{
        Vec h=dir.cross(f),r=o-a;
        double det=e.dot(h);
        // Reverse faces only darken an underside if they are visible.
        if(det<1.e-10)return;
        double u=r.dot(h);
        if(u<0 || u>det)return;
        Vec q=r.cross(e);
        double s=dir.dot(q);
        if(s<0 || u+s>det)return;
        double d=f.dot(q);
        if(d>det*.0028 && d<det*dist)dist=d/det;
    }
};
struct Node {Bounds box;int left=0,right=0,begin=0,end=0;};
vector<Node> tree;
vector<Occluder> triangles;
int build(int l,int r) {
    int id=int(tree.size());
    tree.emplace_back();
    Bounds box,centres;
    for(int i=l;i<r;i++){
        auto &t=triangles[i];
        box.grow(t.a);box.grow(t.a+t.e);box.grow(t.a+t.f);centres.grow(t.c);
    }
    tree[id].box=box;
    if(r-l<=6){
        tree[id].begin=l;tree[id].end=r;return id;
    }
    Vec s=centres.hi-centres.lo;
    int axis=s.x>s.y ? 0:1;if(s.z>s[axis])axis=2;
    int mid=(l+r)/2;
    nth_element(triangles.begin()+l,triangles.begin()+mid,triangles.begin()+r,[axis](auto &a,auto&b){return a.c[axis]<b.c[axis];});
    int left=build(l,mid),right=build(mid,r);
    tree[id].left=left;tree[id].right=right;
    return id;
}
#include "liners.hpp"

double occlusion(Vec pos,Vec n) {
    Vec t=n.cross(abs(n.y)>.8?Vec{0,0,1}:Vec{0,1,0}).unit(),b=t.cross(n);
    Vec o=pos+n*.002;
    const int rays=32;
    const double range=.22;
    double total=0;
    for(int k=0;k<rays;++k){
        double u=(k+.5)/rays,angle=2.399963229728653*k+.27;
        Vec dir=t*(sqrt(u)*cos(angle))+b*(sqrt(u)*sin(angle))+n*sqrt(1-u);
        Vec inv={1./(dir.x+1.e-24),1./(dir.y+1.e-24),1./(dir.z+1.e-24)};
        double dist=range;
        int stack[64]={0};int p=1;
        while(p!=0){
            auto& node=tree[stack[--p]];
            if(!node.box.hit(o,inv,dist))continue;
            if(node.left){
                stack[p++]=node.right;stack[p++]=node.left;
            }else{
                for(int j=node.begin;j<node.end;++j)triangles[j].test(o,dir,dist);
            }
        }
        double q=1.-dist/range;
        total+=q*q*(3.-2.*q);
    }
    return total/rays;
}
// OBJ drawing in MTR is charged per triangle for every car in the consist.
// Detect intact rectangular solids *after* doors, windows, cabins, and width
// transforms. Never infer a volume from a mere outline or a partial box.
struct Solid {Bounds bounds; int face;};
bool cuboid(const vector<Face>& f,int at,Bounds& box){
    if(at+12>int(f.size()))return false;
    for(int j=0;j<12;++j){
        auto& a=f[at+j].a;
        int k=(j/2)%3;
        if(v[a[0].v][k]!=v[a[1].v][k] || v[a[0].v][k]!=v[a[2].v][k])return false;
        for(auto p:a)box.grow(v[p.v]);
    }
    for(int k=0;k<3;++k)if(box.hi[k]-box.lo[k]<.00005)return false;
    unsigned sides=0;
    for(int j=0;j<6;++j){
        int k=j%3;
        auto a=f[at+2*j].a;
        bool upper=v[a[0].v][k]==box.hi[k];
        int index=1<<(2*k+upper);
        if(sides&index)return false;
        sides|=index;
        int corners[4]={};
        for(int h=0;h<2;++h){
            auto b=f[at+2*j+h].a;
            Vec n=(v[b[1].v]-v[b[0].v]).cross(v[b[2].v]-v[b[0].v]);
            if((upper?1:-1)*n[k]<=0)return false;
            for(int t=0;t<3;++t){
                auto q=v[b[t].v];
                if(q[k]!=(upper?box.hi[k]:box.lo[k]))return false;
                int which=0;
                for(int c=1;c<3;++c){
                    int l=(k+c)%3;
                    if(q[l]==box.hi[l])which+=c;
                    else if(q[l]!=box.lo[l])return false;
                }
                corners[which]++;
            }
        }
        // Only two complementary triangles can certify a closed panel.
        if(corners[0]!=corners[3] || corners[1]!=corners[2] ||
           !corners[0] || !corners[1])return false;
    }
    return sides==63;
}
void stripInternal(Group& g){
    if(!g.base() && g.name.rfind("door_",0)!=0)return;
    auto& f=g.faces;
    vector<Solid> boxes;
    unordered_map<int,vector<int>> bins;
    const auto bin=[](double z){return int(floor(4.*z));};
    for(int i=0;i<int(f.size());++i){
        Bounds box;
        if(!cuboid(f,i,box))continue;
        for(int z=bin(box.lo.z);z<=bin(box.hi.z);++z)
            bins[z].push_back(int(boxes.size()));
        boxes.push_back({box,i});
        i+=11;
    }
    if(boxes.empty())return;
    int out=0;
    for(int i=0;i<int(f.size());++i){
        auto& a=f[i].a;
        Bounds b;
        for(int j=0;j<3;++j)b.grow(v[a[j].v]);
        bool hidden=false;
        for(auto k:bins[bin(b.lo.z)]){
            const Solid& s=boxes[k];
            if(i>=s.face && i<s.face+12)continue;
            const Bounds& u=s.bounds;
            if(u.lo.x>b.lo.x || u.hi.x<b.hi.x || u.lo.y>b.lo.y ||
               u.hi.y<b.hi.y || u.lo.z>b.lo.z || u.hi.z<b.hi.z)continue;
            // A triangle's open interior must lie in the solid. At a
            // butt joint remove only the two faces opposed inside it.
            Vec n=(v[a[1].v]-v[a[0].v]).cross(v[a[2].v]-v[a[0].v]);
            bool inside=true;
            for(int axis=0;axis<3;++axis){
                if(b.lo[axis]!=b.hi[axis])continue;
                if((b.lo[axis]==u.lo[axis] && n[axis]<=0) ||
                   (b.hi[axis]==u.hi[axis] && n[axis]>=0))inside=false;
            }
            if(inside){hidden=true;break;}
        }
        if(!hidden)f[out++]=f[i];
    }
    f.resize(out);
}

// Keep vertex order (the enamel-plate pass locates precise body datums).
// Dispose of redundant face normals and stale UVs after the bake.
void compact(){
    vector<int> tn(uv.size()),nn(normals.size());
    for(auto& g:groups)for(auto& f:g.faces)for(auto t:f.a)tn[t.t]=nn[t.n]=1;
    int t=0,n=0;
    for(size_t i=1;i<tn.size();++i)if(tn[i]){tn[i]=++t;uv[t]=uv[i];}
    for(size_t i=1;i<nn.size();++i)if(nn[i]){nn[i]=++n;normals[n]=normals[i];}
    uv.resize(t+1);normals.resize(n+1);
    for(auto& g:groups)for(auto& f:g.faces)for(auto& a:f.a){a.t=tn[a.t];a.n=nn[a.n];}
}

struct Site {int i,n;double ao;};
struct Target {int spot;Corner *ptr;int optical;bool enamel;};
void tint(){
    for(auto&g:groups)if(g.base())for(auto&f:g.faces){
        Vec a=v[f.a[0].v],b=v[f.a[1].v],c=v[f.a[2].v];
        Vec s=b-a,t=c-a;
        if(s.cross(t).length()>.00006)triangles.push_back({a,s,t,(a+b+c)*(1./3)});
    }
    build(0,int(triangles.size()));
    unordered_map<uint64_t,int> keys;
    vector<Site> sites;
    vector<Target> jobs;
    for(auto&g:groups){
        if(g.keep()||g.lamp())continue;
        int optical=g.window()?2:g.name=="interior"?1:0;
        bool shell=g.name=="body" || g.name.rfind("door_",0)==0;
        for(auto& f:g.faces)for(auto& p:f.a){
            UV a=uv[p.t];
            if((1-a.v)*height>191.95)continue;
            uint64_t key=(uint64_t(p.v)<<32)|p.n;
            auto res=keys.emplace(key,int(sites.size()));
            if(res.second)sites.push_back({p.v,p.n,g.window()?-1.:0.});
            jobs.push_back({res.first->second,&p,optical,shell && p.t<int(coating.size()) && coating[p.t][0]!=0.});
        }
    }
    #pragma omp parallel for schedule(dynamic,128)
    for(int i=0;i<int(sites.size());++i){
        auto& s=sites[i];if(s.ao>=0)s.ao=occlusion(v[s.i],normals[s.n]);
    }
    for(auto& j:jobs){
        auto& s=sites[j.spot];
        Vec a=v[s.i],n=normals[s.n];
        UV t=uv[j.ptr->t];
        double x=0,y=0;
        double ao=max(s.ao,0.);
        if(j.enamel){
            auto r=coating[j.ptr->t];
            double h=clamp((a.y-1.96)*.66,-1.,1.);
            double slope=clamp(.868*n.y+.096*h+.073*abs(n.z)-.012,-1.,1.);
            double exposure=clamp(.44*h+.12+.12*n.y-1.31*ao,-1.,1.);
            double u=round((.5+.5*slope)*632.)/632.;
            double v=round((.5+.5*exposure)*104.)/104.;
            j.ptr->t=insertUV({r[0]+u*(r[2]-r[0]),r[1]+v*(r[3]-r[1])});
            continue;
        }
        if(j.optical==2){
            // The two sides of glass use different tints. Avoid making
            // bright markings on the windscreen in the driver's eye line.
            x=clamp(3.5*(a.y-2.22)+.9*n.y,-2.3,3.);
            y=clamp(4.*(a.y-2.26),-2.7,2.7);
        }else if(j.optical==1){
            x=.19+.55*n.y+.11*(a.y-1.85)-4.45*ao;
            y=-.31+.47*n.y;
        }else{
            // Curved clear-coat picks up more sky above the waist.
            // Wide top highlight and narrower horizon line in local space.
            double h=clamp((a.y-1.68)*.74,-1.,1.);
            double rim=exp(-pow((n.y-.35)*6.5,2.));
            double roll=exp(-pow((n.y+.274)*7.,2.));
            x=.15+1.39*n.y+.97*h+1.74*rim-.62*roll-4.79*ao;
            if(a.y<.91)x-=.38;
            y=1.79*n.y+1.3*h+.54+rim;
        }
        // Quantisation bounds the texture-coordinate count and prevents
        // colour bleed even with a half-texel bilinear footprint.
        t.u+=round(clamp(x,-5.5,4.75)*4.)*.25/width;
        t.v-=round(y*2.)*.5/height;
        j.ptr->t=insertUV(t);
    }
}

void read(void*p,size_t n){if(fread(p,1,n,stdin)!=n)abort();}
template<class T>void arrayIn(vector<T>&db,int n){
    db.resize(n+1);read(&db[1],n*sizeof(T));
}
string buffer;
void number(double x){
    char out[48];
    auto k=to_chars(out,out+sizeof(out),abs(x)<.00000005?0.:x,chars_format::fixed,7).ptr;
    while(k>out && k[-1]=='0')--k;
    if(k>out && k[-1]=='.')--k;
    buffer.append(out,k);
}
void id(int x){char s[20];auto k=to_chars(s,s+sizeof(s),x).ptr;buffer.append(s,k);}
void emit(){
    buffer.reserve(3000000);
    buffer+="# MTR China Trains | metres, +Y up, cab 1 faces +Z\n";
    for(size_t i=1;i<v.size();i++){
        auto a=v[i];buffer+="v ";number(a.x);buffer+=' ';number(a.y);buffer+=' ';number(a.z);buffer+='\n';
    }
    for(size_t i=1;i<uv.size();i++){
        auto a=uv[i];buffer+="vt ";number(a.u);buffer+=' ';number(a.v);buffer+='\n';
    }
    for(size_t i=1;i<normals.size();i++){
        auto a=normals[i];buffer+="vn ";number(a.x);buffer+=' ';number(a.y);buffer+=' ';number(a.z);buffer+='\n';
    }
    for(auto&g:groups){
        buffer+="g "+g.name+"\nusemtl default.png";
        if(g.name.rfind("pane_",0)==0)buffer+="#interior_translucent";
        buffer+='\n';
        for(auto&f:g.faces){
            buffer+='f';
            for(auto a:f.a){
                buffer+=' ';id(a.v);buffer+='/';id(a.t);buffer+='/';id(a.n);
            }
            buffer+='\n';
        }
    }
    fwrite(buffer.data(),1,buffer.size(),stdout);
}
int main(){
    uint32_t h[6];read(h,sizeof(h));width=h[4];height=h[5];
    arrayIn(v,h[0]);arrayIn(uv,h[1]);arrayIn(normals,h[2]);
    groups.resize(h[3]);
    for(auto&g:groups){
        uint32_t z[2];read(z,sizeof(z));
        g.name.resize(z[0]);read(g.name.data(),z[0]);g.faces.resize(z[1]);
        read(g.faces.data(),z[1]*sizeof(Face));
        for(auto &f:g.faces)for(auto p:f.a)if(p.v<1||p.t<1||p.n<1||
            p.v>=int(v.size())||p.t>=int(uv.size())||p.n>=int(normals.size()))return 2;
    }
    for(size_t i=1;i<normals.size();++i){
        auto a=normals[i];normalIds.emplace(Grid{int(round(a.x*1e6)),int(round(a.y*1e6)),int(round(a.z*1e6))},i);
    }
    for(size_t i=1;i<uv.size();++i){
        auto a=uv[i];uvIds.emplace(Grid{int(round(a.u*1e7)),int(round(a.v*1e7)),0},i);
    }
    uint32_t count;
    read(&count,sizeof(count));coating.resize(uv.size());
    for(uint32_t i=0;i<count;++i){
        uint32_t key;
        read(&key,sizeof(key));if(key>=coating.size())return 2;
        read(coating[key].data(),4*sizeof(double));
    }
    read(&count,sizeof(count));
    cabins.resize(count);
    for(auto &cab:cabins) {
        read(&cab.eye,sizeof(Vec));read(&cab.dir,sizeof(double));
        read(cab.finishes.data(),4*sizeof(int));
        for(int t:cab.finishes)if(t<1||t>=int(uv.size()))return 2;
    }
    for(auto &g:groups)stripInternal(g);
    for(auto &g:groups)smooth(g);
    for(auto &g:groups)refine(g);
    linings();
    tint();
    compact();
    emit();
}
