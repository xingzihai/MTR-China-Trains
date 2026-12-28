#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
inline float sat(float a){return clamp(a,0.f,1.f);}
inline float ease(float a){a=sat(a);return a*a*(3-2*a);}
extern "C" void add(uint8_t* src,const uint8_t* city,int i,const float* h) {
 int idx=i/24;
 const float limits[8]={542,545,521,485,466,483,433,404};
 float limit=limits[idx],u=i%24;
 float tabs[8]={.93,.98,.99,.96,.98,.94,1.,.98};
 float sh=(u-12)*2.7,sp=tabs[idx];
 for(int x=0;x<604;x++){
  float y0=h[0]+h[1]*x;
  float y1=h[2]+h[3]*x;
  float c=ease((limit-x)/96.f);
  for(int y=0;y<1080;y++){
   bool r=y>y1;
   float z=r?(y-y1)*1.12f:y0-y;
   if(z<-1)continue;
   float f=r?(2.4*sinf(1.3f*y+i*.11f)+3.f*sinf(y*.19f-i*.168f)+2.2*sinf(y*.88f)):0;
   float xx=(x+96-sh)/sp+f;
   float yy=760-z/sp+(r?.72*f:0);
   if(yy<1||yy>=798||xx<0||xx>=728)continue;
   float k=c*ease(z/13.f)*ease((y-31.f)/100.f);
   if(idx==5 && !r)k*=ease((y-204.f)/87.f);
   if (idx==7 && i>171) {
    float q=(y-(843-.075*x-(i-171)*22.68))*.022;
    k*=1-.98/(1+q*q);
   }
   auto* o=src+4*(1920*y+x);
   // Remove the magenta background spire where it emerges in the thin
   // gap between the arch cables and leading cab. Keep the train opaque.
   if ((idx==3||idx==4||idx==6||idx==7)&&x>limit-95&&z>2) {
    float tint=ease((int(o[2])-o[1]-10)/40.f)*ease((int(o[0])-o[1]-37)/50.f)*ease((o[0]-142)/40.f);
    float gap=ease((606.f-x)/40.f)*ease(z/12.f);
    k=max(k,tint*gap);
   }
   if(k<.0001f)continue;
   const uint8_t* p=city+3*(int(xx)+736*int(yy));
   float dx=xx-int(xx),dy=yy-int(yy);
   for(int j=0;j<3;j++){
    auto w=p+2-j;
    float a=w[0]+dx*(w[3]-w[0]),b=w[2208]+dx*(w[2211]-w[2208]);
    float v=a+dy*(b-a);
    if(r)v=(.58f+.021*f)*v+(j==0?55.f:j==1?27.f:13.f);
    o[j]=clamp(o[j]+k*(v-o[j]),0.f,255.f);
   }
  }
 }
}
