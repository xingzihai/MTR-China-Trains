// SPDX-License-Identifier: AGPL-3.0-only
// Hidden-side test for a cab's folded metal skin. The station and lamp
// fittings are left intact. A windscreen must stay open even if a wiper,
// decorative stripe or a lamp housing is visible beyond the glass.
struct Cabin {
    Vec eye;
    double dir;
    array<int,4> finishes;
};
vector<Cabin> cabins;

bool openSight(Vec p,Vec target) {
    Vec dir=target-p;
    double maxT=1.-.00015/max(.001,dir.length());
    Vec inv={1./(dir.x+1e-24),1./(dir.y+1e-24),1./(dir.z+1e-24)};
    int stack[64]={0},n=1;
    while(n) {
        auto &node=tree[stack[--n]];
        if(!node.box.hit(p,inv,maxT))continue;
        if(node.left){
            stack[n++]=node.left;stack[n++]=node.right;
        } else for(int j=node.begin;j<node.end;j++){
            auto &tri=triangles[j];
            Vec h=dir.cross(tri.f),s=p-tri.a;
            double det=tri.e.dot(h);
            if(abs(det)<1e-12)continue;
            double u=s.dot(h)/det;
            if(u<0 || u>1)continue;
            Vec q=s.cross(tri.e);
            double t=dir.dot(q)/det;
            if(t<0 || t+u>1)continue;
            double z=tri.f.dot(q)/det;
            if(z>.002 && z<maxT)return false;
        }
    }
    return true;
}

void linings() {
    if(cabins.empty())return;
    Group *outside=nullptr,*inside=nullptr;
    for(auto &g:groups){
        if(g.name=="body")outside=&g;
        if(g.name=="interior")inside=&g;
    }
    if(!outside || !inside)return;
    for(auto &cab:cabins){
        Vec o=cab.eye;
        // The brake and signal panels leave the line of sight of a standing
        // driver unobstructed. Check both shoulders and the second seat too.
        Vec centre={0.,2.34,o.z-.036*cab.dir};
        Vec eyes[]={o,{-.68,2.53,o.z},{.68,2.53,o.z},{0.,2.01,o.z-.13*cab.dir},
                     {0.,2.8,o.z-.17*cab.dir}};
        for(auto& g:groups)if(g.base()||g.window())for(auto& f:g.faces){
            Vec a=v[f.a[0].v],b=v[f.a[1].v],c=v[f.a[2].v];
            if(max({a.z*cab.dir,b.z*cab.dir,c.z*cab.dir})<o.z*cab.dir-1.5)continue;
            if(max({a.y,b.y,c.y})<.76 || min({a.y,b.y,c.y})>3.91)continue;
            triangles.push_back({a,b-a,c-a,(a+b+c)*(1./3.)});
        }
        build(0,int(triangles.size()));
        auto &faces=outside->faces;
        vector<char> selected(faces.size());
        // Only select back-facing panels visible through the cabin volume.
        // Test near each corner too. A long panel can hide behind the desk at
        // its centre but remain visible on both sides of the display.
        #pragma omp parallel for schedule(dynamic,128)
        for(int i=0;i<int(faces.size());i++){
            auto &f=faces[i];
            Vec a=v[f.a[0].v],b=v[f.a[1].v],c=v[f.a[2].v];
            Vec p=(a+b+c)*(1./3.),normal=(b-a).cross(c-a);
            if(p.y<.78||p.y>3.91 || (p.z-o.z)*cab.dir< -1.4)continue;
            if(normal.dot(p-centre)<1.e-9)continue;
            Vec points[]={p,a*.966+p*.034,b*.966+p*.034,c*.966+p*.034};
            for(auto q:points){
                if(q.y<.92||q.y>3.8||(q.z-o.z)*cab.dir< -1.32)continue;
                for(auto eye:eyes)if(normal.dot(q-eye)>1.e-9 && openSight(eye,q)){
                    selected[i]=1;
                    break;
                }
                if(selected[i])break;
            }
        }
        // Offset about a single centre. Independent normal extrusion would
        // separate the haunches, pillars and reveals at every sharp crease.
        // Chosen clearances are 6–10 mm at a typical sidewall and roof.
        unordered_map<int,int> positions;
        for(int i=0;i<int(faces.size());i++)if(selected[i]){
            auto f=faces[i];
            UV upper=uv[cab.finishes[0]],lower=uv[cab.finishes[2]];
            for(auto &p:f.a){
                auto entry=positions.emplace(p.v,int(v.size()));
                if(entry.second)v.push_back(centre+(v[p.v]-centre)*.993);
                p.v=entry.first->second;
                Vec n=normals[p.n]*-1;
                double u=clamp(.673+.19*n.y+.045*n.x-.071*n.z,.01,.99);
                double t=clamp((3.9-v[p.v].y)/3.2,0.,1.);
                p.t=insertUV({upper.u+u*(lower.u-upper.u),upper.v+t*(lower.v-upper.v)});
                p.n=insertNormal(n);
            }
            swap(f.a[0],f.a[2]);
            inside->faces.push_back(f);
        }
        triangles.clear();tree.clear();
    }
}
