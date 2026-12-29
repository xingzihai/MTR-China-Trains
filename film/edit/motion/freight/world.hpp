// Parallel projection for long-lens railway vistas. Each output pixel combines four
// subpixel box/ray intersections, a sampled sun depth field and three-probe occlusion.
#include <vector>
namespace scene {
constexpr int A=2240,B=1000,SS=A*B, R=2,C=R*A,Ht=R*B;
constexpr int SX=1728,SY=1440;
struct Cube {float a,b,c,w,h,d,tone,emit;};
inline V value(int k){return V{float(k>>16&255),float(k>>8&255),float(k&255)};}
inline float noise(int a,int b,int h){
 unsigned k=unsigned(a)*375791171u+unsigned(b)*2876411123u+unsigned(h)*40503u;
 k^=k>>16;k*=0x7feb352du;k^=k>>15;
 return (k&65535)*.000015259f;
}
inline float foggy(float z){return sat((z+2.f)*.012f);}
struct Layer {float z;int index;};
inline void sun(vector<float>& zmap,const Cube&v){
 const float a=v.a+v.w,b=v.b+v.h,c=v.c+v.d;
 int x0=max(0,int((v.a-.84*b+32)*16)),x1=min(SX,int((a-.84*v.b+32)*16)+1);
 int y0=max(0,int((v.c+.67*v.b+9)*16)),y1=min(SY,int((c+.67*b+9)*16)+1);
 for(int y=y0;y<y1;y++){
  float Z=(y+.5f)/16.f-9;
  float high=min(b,(Z-v.c)/.67f),low=max(v.b,(Z-c)/.67f);
  for(int x=x0;x<x1;x++){
   float X=(x+.5f)/16.f-32;
   float enter=min(high,(a-X)/.84f);
   if(enter>max(low,(v.a-X)/.84f)) zmap[y*SX+x]=max(enter,zmap[y*SX+x]);
  }
 }
}
inline void raster(vector<Layer>&buf,const Cube&v,int key){
 float a=v.a+v.w,b=v.b+v.h,c=v.c+v.d;
 int x0=max(0,int(R*(160.f+40*(v.a+.33f*v.c)))),x1=min(C,int(R*(160.f+40*(a+.33f*c)))+1);
 int y0=max(0,int(R*(650.f-40*(b+.14f*c-.035f*v.a)))),y1=min(Ht,int(R*(650.f-40*(v.b+.14f*v.c-.035f*a)))+1);
 for(int y=y0;y<y1;y++){
  float Y=(650.f-(y+.5f)/R)*.025f;
  for(int x=x0;x<x1;x++){
   float X=((x+.5f)/R-160.f)*.025f;
   float Y1=Y+.035f*X;
   float right=(X-a)/.33f,top=(Y1-b)/.15155f,front=v.c;
   float zin=max(front,max(top,right)),zout=min(c,min((X-v.a)/.33f,(Y1-v.b)/.15155f));
   Layer &b=buf[y*C+x];
   if(zin<=zout&&zin<=b.z)b={zin,key*4+(zin==front?0:zin==right?1:2)};
  }
 }
}
extern "C" void bake(byte8*target, const Cube* cubes, int count, int hi,int lo,int axis,int power,int layer){
 V upper=value(hi),lower=value(lo),sunclr=value(power);
 vector<Layer> buf(C*Ht,Layer{999.f,-1});vector<float> zmap(SX*SY,-99.f);
 for(int i=0;i<count;i++){
  if(cubes[i].emit>=-.5f)sun(zmap,cubes[i]);
  raster(buf,cubes[i],i);
 }
 V warm=mix(V{1.27f,1.11f,.89f},sunclr*.0052f,.44f);
 V skyAmbient=V{.33f,.39f,.52f}+upper*.0012f;
 float strength=.47f+lower.g*.0025f;
 for(int i=0;i<B;i++){
  V horiz=mix(upper,lower,sat((i+2)*.00195f));
  for(int j=0;j<A;j++){
   byte8 *dst=target+(i*A+j)*4;
   V sum{};int alpha=0;
   float ax=(j-axis-160),ay=(i-177.f);
   V skyglow=sunclr*(.29f*glow((ax*.0038f)*(ax*.0038f)+(ay*.0042f)*(ay*.0042f))+.25f*glow(ay*.0026f)*glow(ax*.004f));
   V sky=horiz+skyglow;
   if(!layer && abs(ax)<44.f&&abs(ay)<44.f)sky=V{255,244,188};
   for(int s=0;s<2;s++)for(int t=0;t<2;t++){
    int ix=j*2+t,iy=i*2+s,pos=iy*C+ix;
    auto l=buf[pos];
    if(l.index==-1){if(!layer){sum=sum+sky;alpha++;}continue;}
    auto &v=cubes[l.index>>2];
    int f=l.index&3;
    V rgb=value(int(v.tone+.0f));
    if(v.emit<0){sum=sum+mix(sky,rgb,-v.emit);alpha++;continue;}
    float z=l.z,x=((ix+.5f)*.5f-160.f)*.025f-.33f*z;
    float y=(650.f-(iy+.5f)*.5f)*.025f-.14f*z+.035f*x;
    int sx=int((32+x-.84f*y)*16),sy=int((9+z+.67f*y)*16);
    float exposure=1.f;
    if(sx>0&&sx<SX-1&&sy>0&&sy<SY-1){
     int p=sy*SX+sx;
     exposure=1.f-.225f*(float(zmap[p]>y+.083f)+float(zmap[p+1]>y+.109f)+float(zmap[p-SX]>y+.139f)+float(zmap[p-SX+1]>y+.132f));
    }
    float dark=0;
    if(ix>15 && ix<C-15 && iy>15 && iy<Ht-15){
      for(int off:{6,-6,-6*C,6*C,15,-15,-15*C,15*C}){
       float d=z-buf[pos+off].z;
       if(d>.118f&&d<1.52f)dark+=.044f;
      }
    }
    float a=f==1?z:x,b=f==2?z:y;
    float mott=.91f+.12f*noise(int(floorf(8*a)),int(floorf(8*b)),f)+.073f*noise(int(floorf(3*a)),int(floorf(3*b)),f);
    float edge=min(f==1?min(z-v.c,v.c+v.d-z):min(x-v.a,v.a+v.w-x),f==2?min(z-v.c,v.c+v.d-z):min(y-v.b,v.b+v.h-y));
    float n=f==0?.41f:f==1?.75f:1.05f;
    float rim=sat(1-edge*24);
    V q=rgb*(skyAmbient*(f==2?1.12f:.90f)+warm*(exposure*strength*n))*(mott*(1-dark));
    q=q+sunclr*(rim*.075f*exposure);
    if(v.emit>.0f)q=mix(q,rgb*(1+v.emit*.23f),sat(v.emit));
    float fog=sat((z-3)*.0145f)*.91f;
    q=mix(q,lower*.70f+upper*.32f,fog);
    sum=sum+q;alpha++;
   }
   V out=sum*.25f;
   dst[0]=min(out.r,255.f);dst[1]=min(out.g,255.f);dst[2]=min(out.b,255.f);dst[3]=alpha==4?255:alpha*64;
  }
 }
}
}
struct Atlas {
 const byte8 *source;float farshift,shift;
 // The camera follows the train to screen left. A world feature must
 // travel RIGHT, so the texture read coordinate decreases as time advances.
 // At 60 Hz, time=0 is placed halfway between frame 11 and frame 12.
 // Keep at least 10 px of guard band for bilinear filtering.
 Atlas(const byte8*s,int p,float u,float kph):source(s){
   const float seconds=(u*24.f-11.5f)/60.f;
   const float v=min(kph/3.6f,44.45f);
   farshift=160.f-seconds*v*9.4f;
   shift=160.f-seconds*v*16.8f;
 }
 V skyat(int i,int j)const{
  int y=min(999,j)*2240;
  int x=i+int(shift); float f=shift-int(shift);
  const byte8 *p=source+(2240000+y+x)*4;
  V near=mix(rgb(p),rgb(p+4),f);
  float a=(p[3]+(p[7]-p[3])*f)*(1.f/255);
  V color=near;
  if(a<1){
    p=source+(y+i+int(farshift))*4;
    color=color+mix(rgb(p),rgb(p+4),farshift-int(farshift))*(1.f-a);
  }
  return color*(1.f-.55f*sat((j-620.f)/277.f));
 }
 V sample(int i,int j,float u)const{
   return skyat(90+int(560*(.50f+.44f*sinf(i*.003f+j*.007f-1.6f*u))),127+int(376.f*sat((j-60)*.0016f)));
 }
};
