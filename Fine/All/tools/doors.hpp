// SPDX-License-Identifier: AGPL-3.0-only
// Reuse co-moving door trim across different openings on a car. MTR caches
// each leaf separately, including its own animation, name, glass and reference
// point. Give each assembly a local origin relative to the first leaf of its
// kind. Only triangles with the same coordinates, normals and paint can share
// their OBJ group. In particular the enamel door numbers cannot be swapped.
#include <cctype>
#include <set>

int originalVertices;

string metres(int fixed) {
    bool neg=fixed<0;
    auto mag=abs(fixed);
    return string(neg?"-":"")+to_string(mag/10000000)+"."+to_string((mag%10000000)+10000000).substr(1);
}

void moving(vector<Group>&added) {
    originalVertices=int(pos.size());
    map<string,int> byName;
    for(int i=0;i<int(groups.size());i++)byName[groups[i].name]=i;
    map<string,vector<string>> batches;
    for(const auto&g:groups){
        if(g.name.rfind("door_",0)!=0)continue;
        string stem=g.name.substr(5);
        if(!byName.count("ref_"+stem)||!byName.count("pane_"+stem))continue;
        auto key=stem;
        for(char&c:key)if(isdigit(static_cast<unsigned char>(c)))c='#';
        batches[key].push_back(stem);
    }
    // Keep the source's last N plate vertices at the end of the output.
    map<Vec,int> translated;
    auto shifted=[&](int i,int dz){
        if(!dz)return i;
        Vec v=pos[i];
        v[2]-=dz;
        auto slot=translated.emplace(v,int(pos.size()));
        if(slot.second){
            pos.push_back(v);
            vp.push_back("v "+metres(v[0])+" "+metres(v[1])+" "+metres(v[2]));
        }
        return slot.first->second;
    };
    for(auto&batch:batches){
        const auto& stems=batch.second;
        int count=int(stems.size());
        if(count<2)continue;
        auto group=[&](int i,const string&part)->Group&{
            return groups.at(byName.at(part+"_"+stems.at(i)));
        };
        auto station=[&](int i){return pos.at(group(i,"ref").faces.at(0)[0].v)[2];};
        using Pattern=array<int,21>;  // 3 x (xyz,nx,ny,nz,pigment)
        using Leaves=vector<int>;
        using Faces=vector<int>;
        map<Pattern,vector<pair<int,int>>> occurrences;
        vector<int> dz(count);
        for(int i=0;i<count;i++){
            dz[i]=station(i)-station(0);
            auto&g=group(i,"door");
            if(g.mtl!=group(0,"door").mtl)continue;
            for(int j=0;j<int(g.faces.size());++j){
                Pattern key{};
                int k=0;
                for(auto c:g.faces[j]){
                    auto p=pos[c.v];p[2]-=dz[i];
                    for(int n:p)key[k++]=n;
                    for(int n:norms[c.n])key[k++]=n;
                    key[k++]=tex[c.t].token;
                }
                occurrences[key].push_back({i,j});
            }
        }
        map<Leaves,vector<Faces>> layouts;
        for(const auto& match:occurrences){
            if(match.second.size()<2)continue;
            Leaves leaves;
            Faces faces;
            for(auto f:match.second){leaves.push_back(f.first);faces.push_back(f.second);}
            if(adjacent_find(leaves.begin(),leaves.end())==leaves.end())
                layouts[leaves].push_back(move(faces));
        }
        vector<set<int>> used(count);
        vector<string> tags(count);
        vector<int> saving(count);
        for(auto& layout:layouts){
            const auto& leaves=layout.first;
            size_t n=layout.second.size();
            if(n*(leaves.size()-1)<18)continue;
            // Leave at least one triangle in each existing group. Part names
            // and references stay distinct, even if the livery repeats.
            for(int i:leaves)n=min(n,group(i,"door").faces.size()-used[i].size()-1);
            if(!n)continue;
            Group shared{"seal_"+to_string(added.size()),group(0,"door").mtl,{}};
            for(auto i:leaves){
                tags[i]+=" "+shared.name;
                if(i!=leaves[0])saving[i]+=int(n);
            }
            for(size_t j=0;j<n;j++){
                int first=leaves[0];
                auto& indices=layout.second[j];
                Tri face=group(first,"door").faces[indices[0]];
                for(auto&c:face)c.v=shifted(c.v,dz[first]);
                shared.faces.push_back(face);
                for(size_t t=0;t<leaves.size();t++)used[leaves[t]].insert(indices[t]);
            }
            added.push_back(move(shared));
        }
        for(int i=0;i<count;i++){
            if(tags[i].empty())continue;
            meta+="leaf "+stems[i]+" "+to_string(dz[i])+" "+to_string(saving[i])+tags[i]+"\n";
            for(const string channel:{"door","pane","ref"}){
                auto& faces=group(i,channel).faces;
                int out=0;
                for(int j=0;j<int(faces.size());j++){
                    if(channel=="door"&&used[i].count(j))continue;
                    Tri face=faces[j];
                    for(auto&c:face)c.v=shifted(c.v,dz[i]);
                    faces[out++]=face;
                }
                if(!out)throw runtime_error("Empty door part");
                faces.resize(out);
            }
        }
    }
}
