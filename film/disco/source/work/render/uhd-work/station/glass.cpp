// Original real-time optics for Prism. Input and output are BGRA8. Sampling is subpixel.
// The film gate, ink and oxidized copper engravings follow the same forward track.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
using namespace std;
constexpr int W=3840,H=2160;
using B=uint8_t;
struct C {
 float b,g,r;
 C operator+(C c)const{return {b+c.b,g+c.g,r+c.r};}
 C operator-(C c)const{return {b-c.b,g-c.g,r-c.r};}
 C operator*(float a)const{return {b*a,g*a,r*a};}
 C operator*(C c)const{return {b*c.b,g*c.g,r*c.r};}
};
inline float sat(float x){return min(1.f,max(0.f,x));}
inline float smooth(float x){x=sat(x);return x*x*(3-2*x);}
inline float f(float q){return q-floorf(q);}
inline float glow(float q){return 1/(1+q*q);}
inline float n(float x){return 255*sat(x/255);}
inline C col(const B*p){return {(float)p[0],(float)p[1],(float)p[2]};}
inline float lum(C c){return .291f*c.r+.608f*c.g+.101f*c.b;}
inline C mix(C a,C b,float t){return a+(b-a)*t;}
inline void put(B*out,C c){out[0]=n(c.b);out[1]=n(c.g);out[2]=n(c.r);out[3]=255;}
inline uint32_t shuffle(uint32_t a){a^=a>>16;a*=0x7feb352dU;a^=a>>15;a*=0x846ca68bU;a^=a>>16;return a;}
inline float rand2(int x,int y){return (shuffle(x*10232389u+y*23147909u)&65535)/65535.f;}
inline C sample(const B*s,float u,float v){
 u=clamp(u,0.f,3838.99f);v=clamp(v,0.f,2158.99f);
 const B*p=s+4*(int(u)+W*int(v));
 float a=u-int(u),b=v-int(v);
 return mix(mix(col(p),col(p+4),a),mix(col(p+W*4),col(p+W*4+4),a),b);
}
const C cyan={255,239,92},rust={43,85,255},cream={188,235,255},paper={198,226,236},blue={65,29,8},ink={42,18,16};
const C night={30,15,9};
extern "C" void optics(B*out,const B*src,int mode,int frame,int frames,float z,float rot,float cx,float cy,float amount,int workers){
 const float u=frame/float(frames),cc=cosf(.017453293f*rot)/z,ss=sinf(.017453293f*rot)/z;
 const float fade=.94f+.03f*rand2(frame/3,7),dust1=rand2(frame/7,21)*W,dust2=rand2(frame/12,16)*W;
 const float jiggle=3.f*(rand2(frame/3,17)-.5f);
 const float burn=2550.f*smooth(1.f-(frames-frame)/13.f)-331.f;
 const float direc=frame/24%2?1.f:-1.f;
 #pragma omp parallel for num_threads(workers) schedule(static)
 for(int y=0;y<H;y++){
  const float baseX=cx+ss*(y-cy)-cc*cx,baseY=cy+cc*(y-cy)+ss*cx;
  for(int x=0;x<W;x++){
   int i=(y*W+x)*4;
   float p=baseX+x*cc,q=baseY-x*ss;
   C c;
    c=sample(src,p,q);
    if(amount>.004f){
     // Sliding lens, a narrow fringe near the edges only at the hardest impacts.
     float dx=(p-cx)*.017f*amount,dy=(q-cy)*.018f*amount;
     C left=sample(src,p-dx,q-dy),right=sample(src,p+dx,q+dy);
     c=mix(c,C{left.b,(left.g+right.g)*.5f,right.r},amount*.41f);
    }
   put(out+i,c);
  }
 }
}
