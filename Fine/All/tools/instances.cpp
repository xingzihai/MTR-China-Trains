// SPDX-License-Identifier: AGPL-3.0-only
// Recover repeated rigid details in the finished Wavefront geometry. No scale,
// arbitrary rotations or mirrored triangles: only the two transforms MTR knows.
// Input is the triangle subset of OBJ emitted by this project's own builder.
#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Vec=array<int,3>;
using Pose=array<int,4>;
using Layout=vector<Pose>;
struct Corner {int v,t,n;};
using Tri=array<Corner,3>;
struct Group {string name,mtl;vector<Tri> faces;};
struct UV {double x,y;int token;};
vector<Vec> pos(1),norms(1);
vector<UV> tex(1);
vector<Group> groups;
vector<string> vp(1),tp(1),np(1);
string header,meta;
int width,height,protectedStart;

template<class T>T read(const char*&start,const char*end) {
    T v;
    auto r=from_chars(start,end,v);
    if(r.ec!=errc())throw runtime_error("Invalid OBJ number");
    start=r.ptr;
    if(start!=end)++start;
    return v;
}
void parse(){
    string s;
    while(getline(cin,s)){
        if(s.empty())continue;
        if(s[0]=='#'){header+=s+"\n";continue;}
        if(s.size()<2)throw runtime_error("Invalid OBJ record");
        const char* p=s.data()+2,*end=s.data()+s.size();
        if(s[0]=='v'){
            if(s[1]=='t'){
                ++p;
                double x=read<double>(p,end)*width,y=(1.-read<double>(p,end))*height;
                // Only share the stock colour ramps. Pictorial UVs, type, textile
                // weaves and the creator badges require an identical UV index.
                int token=-int(tex.size());
                if(y<191.95 && x<width-1824)token=int(x/16)+512*int(y/16);
                tex.push_back({x,y,token});tp.push_back(s);
            }else{
                bool normal=s[1]=='n';
                if(normal)++p;
                Vec v;
                for(auto& x:v)x=int(round(read<double>(p,end)*(normal?1000000.:10000000.)));
                (normal?norms:pos).push_back(v);
                (normal?np:vp).push_back(s);
            }
        }else if(s[0]=='g')groups.push_back({s.substr(2),{},{}});
        else if(s[0]=='u')groups.back().mtl=s;
        else if(s[0]=='f'){
            Tri f;
            for(auto& c:f){
                c={read<int>(p,end),read<int>(p,end),read<int>(p,end)};
                if(c.v<=0||c.v>=int(pos.size())||c.t<=0||c.t>=int(tex.size())||
                   c.n<=0||c.n>=int(norms.size()))throw runtime_error("OBJ index");
            }
            if(p!=end)throw runtime_error("Expected triangles");
            groups.back().faces.push_back(f);
        }else throw runtime_error("Unknown OBJ record");
    }
    // The credit plates are deliberately not candidates for factoring.
    protectedStart=int(pos.size())-protectedStart;
}
using Key=array<int,18>;
struct Hash {
    size_t operator()(const Key&k)const{
        uint64_t r=14695981039346656037ull;
        for(int i:k)r=(r^uint32_t(i))*1099511628211ull;
        return size_t(r);
    }
};
struct Match {int index,offset,sign;};
using Family=vector<Match>;

Key canonical(const Tri&f,Match& m){
    Key best{},trial{};
    bool first=true;
    for(int sign:{1,-1})for(int i=0;i<3;++i){
        auto p=pos[f[i].v];
        int k=0;
        for(int j=1;j<3;++j){
            auto q=pos[f[(i+j)%3].v];
            for(int a=0;a<3;++a)trial[k++]=(q[a]-p[a])*(a==1?1:sign);
        }
        if(!first && trial[0]>best[0])continue;
        for(int j=0;j<3;++j){
            auto c=f[(i+j)%3];
            for(int a=0;a<3;++a)trial[k++]=norms[c.n][a]*(a==1?1:sign);
            trial[k++]=tex[c.t].token;
        }
        if(first||trial<best){best=trial;m.offset=i;m.sign=sign;first=false;}
    }
    return best;
}
Pose delta(const Group&g,Match a,Match b){
    Vec p=pos[g.faces[a.index][a.offset].v],q=pos[g.faces[b.index][b.offset].v];
    int s=a.sign*b.sign;
    return {s,q[0]-s*p[0],q[1]-p[1],q[2]-s*p[2]};
}
// Keep the original pigment, picking the closest available shade to the mean
// at each corner. This avoids stamping the darkest corner seat throughout a car.
Tri representative(const Group&g,const Family&f){
    auto root=f.front();
    Tri t=g.faces[root.index];
    for(int j=0;j<3;++j){
        auto& c=t[(root.offset+j)%3];
        if(tex[c.t].token<0)continue;
        auto id=[&](Match m){return g.faces[m.index][(m.offset+j)%3].t;};
        double x=0,y=0;
        for(auto m:f){auto a=tex[id(m)];x+=a.x;y+=a.y;}
        x/=f.size();y/=f.size();
        double error=1e12;
        for(auto m:f){
            int i=id(m);
            auto a=tex[i];double dx=a.x-x,dy=a.y-y,d=dx*dx+dy*dy;
            if(d<error){error=d;c.t=i;}
        }
    }
    return t;
}
void factor(Group&g,vector<Group>&appended){
    if(g.name!="body"&&g.name!="interior"&&g.name!="light"&&g.name!="glass")return;
    unordered_map<Key,int,Hash> lookup;
    lookup.reserve(g.faces.size());
    vector<Family> families;
    for(int i=0;i<int(g.faces.size());++i){
        auto& t=g.faces[i];
        if(any_of(t.begin(),t.end(),[](Corner c){return c.v>=protectedStart;}))continue;
        Match m{i,0,1};
        auto k=canonical(t,m);
        auto r=lookup.emplace(k,int(families.size()));
        if(r.second)families.emplace_back();
        families[r.first->second].push_back(m);
    }
    // Keep the ordering stable by numbering templates by their first face.
    map<Layout,vector<int>> batches;
    for(int i=0;i<int(families.size());++i){
        auto& f=families[i];
        if(f.size()<2)continue;
        Layout layout;
        for(auto m:f)layout.push_back(delta(g,f[0],m));
        sort(layout.begin(),layout.end());
        if(adjacent_find(layout.begin(),layout.end())==layout.end())batches[layout].push_back(i);
    }
    vector<pair<int,decltype(batches)::iterator>> ordered;
    for(auto p=batches.begin();p!=batches.end();++p){
        int count=int(p->first.size()),saving=(count-1)*int(p->second.size());
        if(saving>14+count)ordered.push_back({-saving+count,p});
    }
    stable_sort(ordered.begin(),ordered.end(),[](auto a,auto b){return a.first<b.first;});
    vector<bool> used(g.faces.size());
    size_t total=0;
    int first=int(appended.size());
    for(auto pair:ordered){
        if(int(appended.size())-first>=64)break;
        auto& layout=pair.second->first;
        auto& selected=pair.second->second;
        // Preserve the original group even on cars where every glass pane
        // repeats. Retain a whole family, so equivalent faces stay symmetric.
        if(total+layout.size()*selected.size()==g.faces.size())selected.pop_back();
        if(selected.empty())continue;
        string name="repeat_"+g.name+"_"+to_string(appended.size());
        Group batch{name,g.mtl,{}};
        for(auto i:selected){
            auto& f=families[i];
            batch.faces.push_back(representative(g,f));
            for(auto m:f){if(used[m.index])throw runtime_error("Overlapping placement");used[m.index]=true;}
        }
        total+=layout.size()*selected.size();
        meta+=g.name+" "+name+" "+to_string(batch.faces.size());
        for(auto p:layout)for(auto d:p)meta+=" "+to_string(d);
        meta+="\n";
        appended.push_back(move(batch));
    }
    int dst=0;
    for(size_t i=0;i<used.size();++i)if(!used[i])g.faces[dst++]=g.faces[i];
    if(size_t(dst)+total!=used.size())throw runtime_error("Incomplete repeat cover");
    g.faces.resize(dst);
}
#include "doors.hpp"

void emit(){
    vector<int>a(pos.size()),b(tex.size()),c(norms.size());
    for(auto& g:groups)for(auto& t:g.faces)for(auto v:t)a[v.v]=b[v.t]=c[v.n]=1;
    cout<<meta<<"!\n"<<header;
    auto compact=[](auto& ref,auto& lines){
        int next=0;
        for(size_t i=1;i<ref.size();++i)if(ref[i]){ref[i]=++next;cout<<lines[i]<<'\n';}
    };
    int next=0;
    auto vertices=[&](int lo,int hi){
        for(int i=lo;i<hi;i++)if(a[i]){a[i]=++next;cout<<vp[i]<<'\n';}
    };
    vertices(1,protectedStart);
    vertices(originalVertices,int(pos.size()));
    vertices(protectedStart,originalVertices);
    compact(b,tp);compact(c,np);
    for(auto& g:groups){
        cout<<"g "<<g.name<<'\n'<<g.mtl<<'\n';
        for(auto& t:g.faces){
            cout<<"f";
            for(auto v:t)cout<<' '<<a[v.v]<<'/'<<b[v.t]<<'/'<<c[v.n];
            cout<<'\n';
        }
    }
}
int main(int argc,char**argv){
    if(argc!=4)return 2;
    width=stoi(argv[1]);height=stoi(argv[2]);protectedStart=stoi(argv[3]);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    parse();
    vector<Group> added;
    for(auto&g:groups)factor(g,added);
    moving(added);
    for(auto&g:added)groups.push_back(move(g));
    emit();
}
