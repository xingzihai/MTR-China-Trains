// One luminous print pass over the street sequence. Input and output are limited BT.709 4:2:0.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdint>
using namespace std;
using pix=uint8_t;
constexpr int W=1920,H=1080,N=W*H, D=8,P=W/D,Q=H/D;
static pix y[N*3/2],out[N*3/2];
float sat(float f){return min(1.f,max(f,0.f));}
struct V {
    float y,u,v;
    V operator+(V a)const{return {y+a.y,u+a.u,v+a.v};}
    V operator*(float b)const{return {y*b,u*b,v*b};}
};
using atlas=V[Q+1][P+1];
static atlas hi,lo,t,s;
void filter(const atlas& a,atlas& b,int r){
    for(int j=0;j<Q;j++)for(int i=0;i<P;i++){
        V q={};
        for(int l=-r;l<=r;l++) q=q+a[j][clamp(i+l,0,P-1)]*(r+1-abs(l));
        t[j][i]=q*(1.f/((r+1)*(r+1)));
    }
    for(int j=0;j<Q;j++)for(int i=0;i<P;i++){
        V q={};
        for(int l=-r;l<=r;l++) q=q+t[clamp(j+l,0,Q-1)][i]*(r+1-abs(l));
        b[j][i]=q*(1.f/((r+1)*(r+1)));
    }
}
void glow(){
    for(int j=0;j<Q;j++)for(int i=0;i<P;i++){
        V q={};
        for(int b=0;b<D;b+=2)for(int a=0;a<D;a+=2){
            int k=(j*D+b)*W+(i*D+a),h=(j*D+b)*W/4+(i*D+a)/2;
            float l=.25f*(y[k]+y[k+1]+y[k+W]+y[k+W+1]),u=y[N+h]-128,v=y[N+N/4+h]-128;
            float peak=max({l,l+1.376f*v,l+1.72f*u});
            float energy=sat((peak-181)*.018f)*sat((l-99)*.0075f);
            q=q+V{l-78,u*1.9f,v*1.9f}*energy;
        }
        s[j][i]=q*(4.f/(D*D));
    }
    filter(s,hi,1);filter(s,lo,5);
    for(int j=0;j<Q;j++)for(int i=0;i<P;i++)s[j][i]=hi[j][i]*.154f+lo[j][i]*.206f;
    for(int j=0;j<Q;j++)s[j][P]=s[j][P-1];
    for(int i=0;i<=P;i++)s[Q][i]=s[Q-1][i];
}
inline int smooth(int i){
    int c=y[i],a=y[i-1],b=y[i+1],u=y[i-W],v=y[i+W];
    int x=a-b,r=u-v,dx=abs(x),dy=abs(r);
    if(max(dx,dy)<18)return c;
    int ul=y[i-W-1],ur=y[i-W+1],dl=y[i+W-1],dr=y[i+W+1];
    int l=dx>dy?a:u,h=dx>dy?b:v;
    int along=dx>dy?u+v:a+b;
    int isstep=min(abs(c*2-along)+abs(ul+dr-ur-dl),172);
    int cross=(l+h-2*c)*(21+isstep/2);
    int mid=(along-2*c)*67;
    return c+((cross+mid+256)>>9);
}
void process(){
    glow();
    for(int j=0;j<H;j++){
        const int sj=max(0,j-D/2)/D;
        float b=(max(0,j-D/2)%D)/float(D);
        V row[P+1];
        for(int i=0;i<=P;i++)row[i]=s[sj][i]*(1-b)+s[sj+1][i]*b;
        for(int i=0;i<W;i++){
            int k=j*W+i,m=max(0,i-D/2)/D;
            float a=(max(0,i-D/2)%D)/float(D);
            V light=row[m]*(1-a)+row[m+1]*a;
            int c=(j&&j<H-1&&i&&i<W-1)?smooth(k):y[k];
            int l=c+int(light.y*(1.035f-c*.00444f)+.5f);
            out[k]=clamp(l,16,235);
            if(!(j%2||i%2)){
                int index=N+j*W/4+i/2;
                float mix=1.f-c*.0032f;
                out[index]=clamp(int(y[index]+.5f+light.u*mix),16,240);
                out[index+N/4]=clamp(int(y[index+N/4]+.5f+light.v*mix),16,240);
            }
        }
    }
}
int main(){
    while(fread(y,sizeof y,1,stdin)==1){
        process();
        if(fwrite(out,sizeof out,1,stdout)!=1)return 1;
    }
    return ferror(stdin)!=0;
}
