// SPDX-License-Identifier: AGPL-3.0-only
// Three-dimensional world-space sweep. Camera follows the nose along +Z.
// Vehicle color, depth, reflection vector and specularity come from vehicle.py.
#include <cmath>
#include <cstdint>
#include <algorithm>
using namespace std;
using byte8=uint8_t;
struct V {
 float r,g,b;
 V operator+(V d)const{return {r+d.r,g+d.g,b+d.b};}
 V operator*(float q)const{return {r*q,g*q,b*q};}
 V operator*(V d)const{return {r*d.r,g*d.g,b*d.b};}
};
inline float sat(float x){return min(1.f,max(x,0.f));}
inline float fract(float x){return x-floorf(x);}
inline float line(float z,float pitch){return fabsf(fract(z/pitch+.5f)-.5f)*pitch;}
inline float gate(float x,float h,float blur){return sat(.5f+(h-x)/blur)*min(1.f,2*h/blur);}
inline float glow(float a){return 1.f/(1.f+a*a);}
inline V mix(V a,V b,float q){return a*(1-q)+b*q;}
inline float lum(float x){return x>217.f?217.f+38.f*(x-217.f)/(x-179.f):max(0.f,x);}
inline V rgb(const byte8* p){return {float(p[0]),float(p[1]),float(p[2])};}
constexpr int W=3840,H=2160;
const V amber={255,103,46},ice={71,211,255},rose={254,62,144},white={239,249,255},indigo={106,89,255};

// Parallel projection for long-lens railway vistas. Each output pixel combines four
// subpixel box/ray intersections, a sampled sun depth field and three-probe occlusion.
#include <vector>
namespace scene {
constexpr int A=4480,B=2000,SS=A*B, R=4,C=2*A,Ht=2*B;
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
  V horiz=mix(upper,lower,sat((i*.5f+1.75f)*.00195f));
  for(int j=0;j<A;j++){
   byte8 *dst=target+(i*A+j)*4;
   V sum{};int alpha=0;
   float ax=(j*.5f-axis-160.25f),ay=(i*.5f-177.25f);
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
    float z=l.z,x=((ix+.5f)*.25f-160.f)*.025f-.33f*z;
    float y=(650.f-(iy+.5f)*.25f)*.025f-.14f*z+.035f*x;
    int sx=int((32+x-.84f*y)*16),sy=int((9+z+.67f*y)*16);
    float exposure=1.f;
    if(sx>0&&sx<SX-1&&sy>0&&sy<SY-1){
     int p=sy*SX+sx;
     exposure=1.f-.225f*(float(zmap[p]>y+.083f)+float(zmap[p+1]>y+.109f)+float(zmap[p-SX]>y+.139f)+float(zmap[p-SX+1]>y+.132f));
    }
    float dark=0;
    if(ix>30 && ix<C-30 && iy>30 && iy<Ht-30){
      for(int off:{12,-12,-12*C,12*C,30,-30,-30*C,30*C}){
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
   farshift=320.f-seconds*v*18.8f;
   shift=320.f-seconds*v*33.6f;
 }
 V skyat(int i,int j)const{
  int y=min(1999,j)*4480;
  int x=i+int(shift); float f=shift-int(shift);
  const byte8 *p=source+(8960000+y+x)*4;
  V near=mix(rgb(p),rgb(p+4),f);
  float a=(p[3]+(p[7]-p[3])*f)*(1.f/255);
  V color=near;
  if(a<1){
    p=source+(y+i+int(farshift))*4;
    color=color+mix(rgb(p),rgb(p+4),farshift-int(farshift))*(1.f-a);
  }
  return color*(1.f-.55f*sat((j-1240.5f)/554.f));
 }
 V sample(int i,int j,float u)const{
   return skyat(180+int(1120*(.50f+.44f*sinf(i*.003f+j*.007f-1.6f*u))),254+int(752.f*sat((j-60)*.0016f)));
 }
};
extern "C" void frame(byte8 *out,const byte8 *veh,const byte8 *sky,int track,float metres,float kph,float strike,float heat,float phase,int deck,int nth, float tunnel, float exhaust,int mode,float u){
 const int panel=mode-10; const Atlas atls(sky,panel,u,kph); const bool wet=mode==1, alpine=mode==2||mode==4, bridge=mode==4||mode==5, sonic=mode==3;
 const float focus=2500, yaw=atanf(8.9f/11.7f)-atanf(335.f/focus), sn=sinf(yaw),cs=cosf(yaw);
 const float eyeX=8.9f*(deck?1.2f:1.f),eyeZ=11.7f*(deck?1.2f:1.f);
 const float w=kph/3.6f,blur=w*.010f+.015f;
 V hue=mix(ice,amber,sat((heat-.40f)*2.1f)),accent=mix(rose,ice,sat((heat-.45f)*2));

 if(alpine){hue=V{254,134,54};accent=V{255,201,111};}
 if(wet){hue=ice;accent=V{238,52,92};}
 if(sonic){hue=V{60,229,229};accent=V{254,83,40};}
 hue=mix(hue,atls.sample(20,330,.3f),.56f); accent=mix(accent,atls.sample(340,470,.6f),.39f);int worldOffset=(int)(metres*2.15f+36);
 float flareX=(mode==4? 985.f-u*640.f:627.f-u*324.f);

 const float cruise=metres;
 const float beam=track==2?.42:track==4?1.28:track==5?1.18f:2.49f;
 const float level=track==2?.25:track==5?.47:track==4?.35:track==1?.25:0.;
 const int length=track==3?0:1;
 const V haze={87,97,153};
 const byte8 *data=veh+W*H*4;
 struct Column{float dx,dz,fac,farZ,pole,spot,nearDist,nearY,zPlane,trackZ,extra,tower,uvz;};
 Column cols[W];
 for(int i=0;i<W;i++){
  float u=((i+.5f)*.5f-960.f)/focus;
  float dx=u*cs-sn,dz=-cs-u*sn;
  float d=(-3.35f-eyeX)/dx,z=eyeZ+d*dz+cruise;
  float dn=(beam-eyeX)/dx,zn=dn*dz+eyeZ+cruise;
  float far=(eyeX+13.f)/(-dx);
  cols[i]={dx,dz,d,z,gate(line(z,19.2f),.104f,blur+.03f),line(z,19.2f),dn,dn/focus,zn,eyeZ+dz*(-eyeX/dx),far,eyeZ+far*dz+cruise,0};
 }
 // Moving reflections indexed by the depth and the reflected sight line of each sample.
 float trans[256],side[256],lit[256],ref[65536];
 for(int i=0;i<256;i++){
  float pz=1.-48.f*i/255.f;
  float z=cruise+pz;
  float band=line(z,19.2f),cold=line(z+7.9f,19.2f);
  trans[i]=.83f+.115f*glow(band*.41f)+.035f*cosf(.4f*z)+strike*.028f;
  side[i]=glow((cold)/1.2f);lit[i]=glow(band*(.76f-blur*.12f));
  for(int j=0;j<256;j++){
   float e=z+(j-127)*.124f;
   float a=line(e+1.5f,19.2f);
   ref[(i<<8)|j]=glow(a/(.44f+blur*.23f))+.38f*glow(line(e+5.4f,19.2f)/(.27f+blur*.29f));
  }
 }
 #pragma omp parallel for num_threads(nth) schedule(static)
 for(int jj=0;jj<H;jj++){
  float j=(jj+.5f)*.5f-.5f;
  float pY=(596.5f-j)/focus,floorD=(level-1.6f)/min(-.00001f,pY);
  float vignY=(j-540)*.00140f;
  int row=clamp(int(645+((j-597)*.91f)),0,H-1);
  float aa=1.f;
  for(int ii=0;ii<W;ii++){
   float i=(ii+.5f)*.5f-.5f;
   int idx=(jj*W+ii)*4;
   auto q=veh+idx; auto g=data+idx;
   const auto &v=cols[ii];
   float xi=(i-960.f)/960.f;
   V base={0,0,0};
   if(q[3]!=255){
    // Moist air, water, then two rows of bridge and track-side lamps at different distances.
    base=atls.skyat(ii,jj);
    float ht=1.6f+pY*v.extra;
    if(ht>-.95f&&ht<2.95f){
     float z=v.tower;
     float e=line(z,8);
     float width=blur+.025f;
     float b=(ht-.06f);
     if(ht<.25)base=mix(base,V{14,22,42},.77f);
     if(ht<.42)base=base+indigo*glow(b/.072f);
     float l=glow(e/(.12f+blur*.44f))*glow((ht-2.5f)/.16f);
     base=mix(base,V{14,19,34},gate(e,.052,width)*sat((2.55f-ht)*22.f));
     base=base+accent*(l*1.95f)+ice*(.39f*glow((ht-.3f)*30));
    }
    float h=1.6f+pY*v.fac,z=v.farZ;
    if(bridge){
     float p=1.6+pY*v.extra;
     float e=line(v.tower,48.f);
     float cable=p-(2.3f+.035f*e*e);
     if(p>-3.f){
      float w=gate(line(v.tower,3.0f),.063f,blur*.7f);
      if(cable<=0)base=mix(base,V{32,29,42},.63f*w);
      if(p<1.3f)base=mix(base,V{39,27,30},.94f);
      if(e>22.72f||fabsf(cable)<.24f)base=V{31,25,39};
      float l=glow((cable+.17f)*16.f);
      base=base+amber*(l*.76f+.56f*glow((p-1.27f)*22.f));
      if(p<1.)base=base+amber*(glow((p-.56f)*12.f)*.37f);
     }
    }

    if(h>-1.45&&h<7.4f){
     float e=v.spot;
     if(h<.64&&track!=3){
      float a=h<.1?1.f:gate(line(z,1.6f),.042f,blur+.01f);
      if(h>.50f)a=1.f;
      base=mix(base,V{22,32,52},a*.95f);
      base=base+hue*(glow((h-.61f)*39)*(.27f+.44f*glow(line(z,3.2f))));
     }
     if(track!=3 && h<7.05f && !alpine) {
      base=mix(base,V{15,21,38},v.pole*.92f);
      base=base+mix(ice,accent,.4f)*(.65f*gate(e,.057,blur+.02f)*sat((h-1.0f)*8)*sat((6.9f-h)*10));
      float l=(glow(e/(.28f+blur*.25f))*.9f+.17f*glow(e*.65f))*glow((h-4.4f)*2.6f);
      base=base+hue*(l*1.36f);
     }
    }
    // Actual ray intersections with the near and far rail heads, sleepers and bridge web.
    if(length && j>597){
     float x=eyeX+floorD*v.dx,zz=eyeZ+floorD*v.dz+cruise;
     if(x>=-beam && x<beam){
      float k=fabsf(x); float a=line(zz,.62f);
      float joint=line(zz,4.96f);
      float tie=gate(a,.126f,blur*.84f+.02f);
      float b=track==0?(.58f+.25f*tie):(.82f-.23f*gate(joint,.023f,blur));
      float shade=sat(.11f+.82f*sat((k-1.17f)*1.45f)+.84f*sat((zz-cruise+.34f)*.8f));
      base=V{87,99,132}*(b*shade);
      if(track==1)base=base+V{.9f,1,1}*(13.f*gate(line(zz,.55f),.021f,blur*.65f));
      if(track==0||track==1) {
       float l=abs(k-.751f);
       if(l<.162f)base=base*.52f;
       if(l<.044f)base=mix(V{41,50,77},V{174,205,231},shade);
       if(k>1.67f)base=base+V{31,36,50}*gate(line(zz,2.48f),.062f,blur);
       if(k>2.15f)base=base*.76f+hue*(.32f*glow((k-2.36f)*75.f));
      }
      base=base+hue*(.18f*glow(line(zz+1.25f,19.2f)*.61f));
     }
     if(x>beam){
      float yh=1.60f+v.nearDist*pY;
      float zz=v.zPlane;
      if(yh<level&&yh>-1.60){
       float dist=level-yh;
       float groove=gate(line(zz,4.96f),.025f,blur);
       float flash=glow(line(zz,19.2f)*.45f);
       base=V{35,44,72}*(.9f-.65f*groove+.46f*flash);
       if(dist<.023f)base=V{144,157,194};
       else if(dist<.14f)base=V{57,70,99};
       else if(dist<.25f)base=V{15,24,42};
       else if(dist<.28f)base=V{84,137,164};
       else if(dist<.7f)base=base*.53f;
       if(track==2&&(dist<.42f||dist>1.08f))base=base*.58f;
       float l=glow((dist-.221f)*43.f);
       base=base+hue*((.77f+flash*.8f)*l+.09f*flash);
       if(dist>.39f&&dist<.51f){
        base=base+accent*(gate(line(zz-1.24f,4.96f),.24f,blur)*1.18f);
       }
      }
     }
     // Raised rail metal. Its running surface is at y=.18.
     if(track==0){
      float rx=eyeX+(-1.42f/pY)*v.dx;
      for(float a:{-.75f,.75f}){
       float r=fabsf(rx-a);
       if(r<.05f)base=V{148,166,211}*(.42f+.45f*sat((v.trackZ+1.6f)*.5f));
       else if(rx>a && x<a+.037f)base=V{27,33,48};
      }
     }
    }
    if(track==3){
     float d=(.91f-eyeX)/v.dx;
     float sy=1.60f+d*pY;
     if(sy>=4.f&&sy<=5.24f){
       base=V{46,56,88}*(.67f+.23f*glow(line(eyeZ+d*v.dz+cruise,8)));
       base=base+ice*glow((sy-4.062f)*44);
     }else if(sy<4&&1.60f+(-.9f-eyeX)/v.dx*pY>=4.f)base=V{19,26,49};
    }
    if(tunnel>0.f){
      float h=1.6f+pY*v.fac;
      if(h>=.06f||track==3){
       float d=v.fac;
       if(h>6.75f)d=5.15f/pY;
       float z=eyeZ+cruise+v.dz*d,x=eyeX+v.dx*d;
       float y=h>6.75f?x+10.1f:h;
       float e=line(z,8.f);
       V panel=V{38,45,72}*(.87f+.29f*glow((h-2.95f)*.8f)-.55f*gate(e,.13f,blur));
       panel=panel+indigo*(.36f*glow((y-1.55f)*2.f));
       panel=panel*(1-.44f*gate(line(y,1.15f),.028f,.045f)-.26f*gate(line(z,2.f),.02f,blur));
       panel=panel+hue*(.36f*glow((y-1.47f)*18)+.96f*glow((y-1.62f)*35));
       panel=panel+accent*(.78f*glow((y-2.51f)*10)*gate(e,2.4f,blur));
       panel=panel+ice*(.38f*glow((y-3.92f)*2.f));
       float spot=gate(line(z-4.f,8.f),2.86f,blur);
       panel=panel+V{142,218,252}*((glow((y-4.08)*9.f)+.26f*glow((y-4.08)*2.f)+glow((y-6.3f)*21.f))*spot);
       panel=panel+white*(gate(fabsf(y-4.08f),.057f,.012f)*spot);
       panel=panel+hue*(.65f*glow(e/(.1f+blur))*(h<4.8f));
       base=mix(base,panel,tunnel);
      }
    }
    if(track<2&&!sonic){
     float h=1.6f+(-eyeX/v.dx)*pY;
     float a=gate(fabsf(h-5.389f),.013f,.012f);
     base=mix(base,V{18,26,49},.94f*a);
    }
    base=base*(1.f-.11f*xi*xi);
   }
   V color=base;
   if(wet)color=color*V{.74f,.93f,1.f};
   if(alpine)color=color*V{1.14f,1.06f,.94f};
   if(q[3]){
    int z=g[0],b=g[1];float material=g[2]/255.f;
    float cover=q[3]/255.f;
    V car=rgb(q);
    float mirror=ref[(z<<8)|b];
    float refl=material*.91f+.055f;
    float L=lit[z],Y=side[z];
    // Metallic kick, glints that travel along the windscreen and white body.
    V spec=(hue*(.25f*L+.78f*mirror)+accent*(.48f*Y))*(refl*cover);
    if(g[2]>239)spec=spec+V{64,72,83};
    if(tunnel>0.f){
      float t=gate(line(cruise+1.f-z*(48.f/255.f),8.f),2.7f,.85f+blur);
      car=car*(1.f-tunnel*(.41f-.26f*t));
      spec=spec+ice*(refl*.48f*t*tunnel*cover);
    }
    car=car*(V{.90,.94,.98}*trans[z])+spec+V{.27,.24,.18}*(L*car.r);
    if(alpine)car=car*V{1.11f,1.015f,.93f}+V{255,146,39}*(.095f*refl);
    if(wet)car=car*V{.83f,.92f,1.02f}+ice*(.059f*refl);
    if(sonic)car=car*V{.89f,1.04f,.97f};
    if(material>.12f || j<378){
        V tint=atls.sample(i+int(g[1])*.14f,j,u);
        float amount=cover*(.11f*refl+.07f*sat((304.f-j)/41.f));
        car=car+tint*amount;
      }
      color=color*(1-cover)+car;
   }
   float vign=1.05f-.12f*xi*xi-.16f*vignY*vignY;
   if(j>690 && j<1060 && track!=3){
    float h=1.6f+v.nearY*(596.5f-j);
    color=color+hue*(.12f*glow((h-level+.22f)*10.f));
   }
   // Close balustrade, illuminated gaps underneath the train.
   if(j>835&&track!=3){
    float d=(eyeX-3.45f)/(-v.dx),h=1.6f+d*pY,z=eyeZ+cruise+v.dz*d;
    float m=h+.62f;
    if(m<.28f){
     float e=line(z,12.f);
     color=color+hue*((.38f+.7f*gate(e,3.1f,blur))*glow(m*29.f));
     if(m<-.03f)color=color*.52f+accent*(.89f*glow((m+.14f)*55)*gate(e,4.7f,blur));
    }
   }
   // Steel passing between the camera and the vehicle
   if(bridge||sonic){
    float dist=(3.15f-eyeX)/v.dx;
    float yh=1.60f+dist*pY;
    float zz=eyeZ+dist*v.dz+cruise;
    float edge=line(zz+(sonic?0:.10f)*yh,sonic?31.f:76.f);
    float foil=gate(edge,sonic?.18f:.31f,blur+.13f);
    V iron=V{13,20,31}+hue*(.54f*glow((edge-.201f)*15.f)+.25f*glow((yh-.72f)*3.5f));
    if(!sonic&&yh>2.64f)foil=max(foil,.89f*gate(line(zz-yh*.42f,76.f),.185f,blur+.21f));
    color=mix(color,iron,foil*.93f);
    if(yh<.42f&&!sonic){
     float w=gate(line(zz,2.6f),.062f,blur+.095f);
     if(yh>.33f||fabsf(yh-.073f)<.032f)w=1.f;
     color=mix(color,V{22,24,45},w*.95f);
     color=color+amber*(.73f*glow((yh-.307f)*83.f));
    }
   }
   if(alpine){
    float x=(i-flareX)/190.f,y=(j-148)/165.f;
    float l=glow(y)*glow(x);
    if(!q[3])color=color+V{253,145,55}*(l*.74f);
    color=color+V{248,108,39}*(l*.32f+glow(x*.48f)*glow(y*12.f)*.14f);
   }
   if(sonic&&j>720){
    int mirror=max(32,int(2*(822-.079f*(i-590))-j+4.2f*cosf(j*2.6f)));
    auto b=veh+(mirror*W+ii)*4;
    float a=sat((j-846+.079f*(i-590))/42.f);
    if(b[3])color=mix(color,rgb(b)*V{.40f,.61f,.71f},a*.55f);
   }
   if(mode==6 && i>0 && i<W-1 && j>0 && j<H-1){
     // A scanned boundary tracing the actual normals, depth discontinuities, texture edges and silhouette.
     float travel=u*2.f;
     float beam= -345+2640*sat(min(travel*1.85f,(2.f-travel)*1.95f));
     float qx=i+.187f*(j-520)-beam;
     if(qx<110){
      float z=0;
      for(int a:{-4,4,-4*W,4*W}){
       float e=abs(g[3]-g[a+3])+abs(g[0]-g[a])*6+abs(g[1]-g[a+1])*.71+abs(q[0]-q[a])*.7+abs(q[1]-q[a+1])*.7;
       z=max(e,z);
      }
      float attr=sat(z*.007f);
      float k=fmod((i+metres*26.f),48.f),h=fmodf(j,48.f);
      float grid=(k<=1||h<1)?.29f:.03f;
      float fine=(abs(h-24)<.7f||abs(k-24)<.7f)?.06f:.01f;
      V trace=V{10,24,38}+color*(q[3]?.24f:.085f)+ice*(grid+fine);
      trace=trace+V{104,236,247}*attr+V{225,174,65}*(.67f*sat(z*.003f));
      trace=trace+V{255,66,26}*glow((qx+102.f)/74.f)*.46f;
      color=mix(color,trace,sat(.5f-qx*.026f));
      color=color+V{255,138,76}*(.95f*glow(qx/18.)+2.2f*glow(qx/3.));
     }
   }
   color=(color+V{-6,-6,-5})*(vign*1.07f);
   byte8 *p=out+idx;
   p[0]=lum(color.b);p[1]=lum(color.g);p[2]=lum(color.r);p[3]=255;
  }
 }
}
