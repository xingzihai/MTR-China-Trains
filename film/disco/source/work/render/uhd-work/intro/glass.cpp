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
 u=clamp(2*u+.5f,0.f,3838.99f);v=clamp(2*v+.5f,0.f,2158.99f);
 const B*p=s+4*(int(u)+W*int(v));
 float a=u-int(u),b=v-int(v);
 return mix(mix(col(p),col(p+4),a),mix(col(p+W*4),col(p+W*4+4),a),b);
}
const C cyan={255,239,92},rust={43,85,255},cream={188,235,255},paper={198,226,236},blue={65,29,8},ink={42,18,16};
const C night={30,15,9};
extern "C" void optics(B*out,const B*src,int mode,float frame,int frames,float z,float rot,float cx,float cy,float amount,int workers){
 const float u=frame/float(frames),cc=cosf(.017453293f*rot)/z,ss=sinf(.017453293f*rot)/z;
 const float fade=.94f+.03f*rand2(frame/3,7),dust1=rand2(frame/7,21)*1920,dust2=rand2(frame/12,16)*1920;
 const float jiggle=3.f*(rand2(frame/3,17)-.5f);
 const float burn=2550.f*smooth(1.f-(frames-frame)/13.f)-331.f;
 const float direc=int(frame)/24%2?1.f:-1.f;
 #pragma omp parallel for num_threads(workers) schedule(static)
 for(int Y=0;Y<H;Y++){ float y=(Y+.5f)*.5f-.5f;
  const float baseX=cx+ss*(y-cy)-cc*cx,baseY=cy+cc*(y-cy)+ss*cx;
  for(int X=0;X<W;X++){ float x=(X+.5f)*.5f-.5f;
   int i=(Y*W+X)*4;
   float p=baseX+x*cc,q=baseY-x*ss;
   C c;
   if(mode==1){
    // Luminous silver emulsion, hairlines and a shadow in the sprocket holes.
    float cut=burn+.22f*(y-540)+25*sinf(y*.008)+11*cosf(y*.05);
    float xx=(x-960)/962.f,yy=(y-540)/636.f;
    float gate=1.f-.24f*xx*xx-.15f*yy*yy,roll=abs(y-540.f);
    float k=rand2(X,Y+frame*H)-.5f;
    float jitter=jiggle+.2f*sinf(y*.015f+frame*.07f);
    C raw=sample(src,p+jitter,q+1.1f*jiggle);
    float a=sat((lum(raw)+3)*.0047f);
    a=(.43f*a+.57f*smooth(a))*gate*fade;
    c=mix(C{19,19,17},C{209,239,255},a);
    c=c+cream*(.034f*k+.15f*glow((x-dust1-jiggle)*1.3f)+.07f*glow((x-dust2-jitter)*.57f));
    c=c+rust*(.19f*glow((x-190)/98.f)*glow((y-121)/360.f));
    float l=min(x,1919.f-x);
    if(l<58){
     float t=abs(f((y+frame*7)/109.f)-.5f)*109;
     float hole=smooth((16-abs(l-28))*.53)*smooth((20-t)*.73);
     c=mix(C{8,12,15},C{134,203,245},hole*(.59f+k*.024f));
     c=c+rust*(.52f*glow((l-50)/5.7f));
    }
    if(cut>-339){
     c=mix(c,raw,smooth((cut-x+63)/171));
     c=c+rust*(1.2f*glow((x-cut)*.0047f))+cream*(.89f*glow((x-cut)*.015f));
    }
   }else if(mode==2||mode==3){
    // Screen-printed travel illustration. Key, vermilion and persimmon with misregistered indigo.
    c=sample(src,p,q);
    float L=lum(c),l=L/255.f;
    float h=abs(f((x+y*.48f)/8)-.5f),j=abs(f((y-x*.48f)/8)-.5f);
    float dot=sat((.12f-l*.23f-h*h-j*j)*34);
    float e=abs(L-lum(sample(src,p+2.2f,q+2)))+abs(L-lum(sample(src,p+2.2f,q-2)));
    C b=mode==2?ink:night;
    C yellow=mode==2?C{66,185,255}:C{253,221,77};
    C flat=l<.17f?b:l<.31f?C{83,52,24}:l<.49f?C{141,114,46}:l<.64f?C{195,186,87}:paper;
    if(c.r>c.b*1.05f || (c.r>c.g*1.16f&&c.b<c.r)){
      flat=l<.17f?b:l<.32f?C{57,41,134}:l<.59f?C{49,92,242}:l<.78f?yellow:paper;
    }
    flat=mix(flat,b,.57f*dot+.42f*sat(e/155));
    flat=flat+C{8,12,13}*(rand2(x,y)-.5f);
    c=mix(c,flat,amount);
   }else if(mode==4){
    // Electronic contact print with motion shadows. Keep a low luminance ceiling.
    c=sample(src,p,q);
    float L=lum(c);
    float e=abs(L-lum(sample(src,p+2.5f,q-2)))+abs(L-lum(sample(src,p+2,q+2.75)));
    C o=mix(blue,cyan,sat(e/88))+cyan*(L/540)+cream*(.32f*sat((L-124)/112));
    if(X%96<4||Y%96<4)o=o+cyan*.09f;
    c=mix(c,o,amount);
   }else{
    c=sample(src,p,q);
    if(amount>.004f){
     // Sliding lens, a narrow fringe near the edges only at the hardest impacts.
     float dx=(p-cx)*.017f*amount,dy=(q-cy)*.018f*amount;
     C left=sample(src,p-dx,q-dy),right=sample(src,p+dx,q+dy);
     c=mix(c,C{left.b,(left.g+right.g)*.5f,right.r},amount*.41f);
    }
   }
   put(out+i,c);
  }
 }
}
