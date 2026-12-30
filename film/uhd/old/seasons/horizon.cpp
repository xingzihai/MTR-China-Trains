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
extern "C" void frame(byte8 *out,const byte8 *veh,const byte8 *sky,int track,float metres,float kph,float strike,float heat,float phase,int deck,int nth, float tunnel, float exhaust){
 const float focus=2500, yaw=atanf(8.9f/11.7f)-atanf(335.f/focus), sn=sinf(yaw),cs=cosf(yaw);
 const float eyeX=8.9f*(deck?1.2f:1.f),eyeZ=11.7f*(deck?1.2f:1.f);
 const float w=kph/3.6f,blur=w*.010f+.015f;
 V hue=mix(ice,amber,sat((heat-.40f)*2.1f)),accent=mix(rose,ice,sat((heat-.45f)*2));

 const int tile=int(tunnel);
 tunnel=0;
 // Landscape planes follow the 3D camera. A separate reflection card turns
 // in the opposite direction, indexed by window normal and carriage depth.
 const float metresHere=(phase-11.5f)*w/60.f;
 constexpr int tw=3840,th=1760;
 const float offx[8]={0};
 const int offy[8]={0};
 const float xtex=0;
 const float tx[8]={360,542,127,157,426,157,338,263};
 const float ty[8]={170,265,125,141,174,178,152,465};
 const float gain[8]={1,.42f,1,.65f,1,.84f,.89f,1.f};
 const V sun[8]={{255,181,89},{255,219,197},{255,209,120},{255,234,184},{255,180,67},{255,159,80},{255,193,95},{255,144,62}};
 const V day=sun[tile];
 const float lumx=tx[tile]+offx[tile]-xtex;
 const V whiteBalance[8]={{1.04,.975,.92},{.988,1,1.02},{1.03,.997,.92},{.979,1.00,1.02},{1.06,.964,.865},{1.085,.94,.86},{1.07,.973,.902},{1.06,.873,.91}};
 float sunx[3840];
 for(int i=0;i<W;i++)sunx[i]=glow((i*.5f-.25f-lumx)*.0038f)*gain[tile];
 V bounce[256];
 for(int z=0;z<256;z++){
  int rx=clamp(int(2*(750-4.45f*(z-128)+metresHere*44.f)),2,tw-3);
  bounce[z]=rgb(sky+3*(rx+th/2*tw))*.48f+rgb(sky+3*(rx+th/3*tw))*.52f;
 }

 const float cruise=metres;
 const float beam=track==2?.42:track==4?1.28:track==5?1.18f:2.49f;
 const float level=track==2?.25:track==5?.47:track==4?.35:track==1?.25:0.;
 const int length=track==3?0:1;
 const V haze={87,97,153};
 const byte8 *data=veh+W*H*4;
 struct Column{float dx,dz,fac,farZ,pole,spot,nearDist,nearY,zPlane,trackZ,extra,tower,uvz;};
 Column cols[W];
 for(int i=0;i<W;i++){
  float u=(i*.5f-.25f-959.5f)/focus;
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
 for(int jy=0;jy<H;jy++){ float j=jy*.5f-.25f;
  float pY=(596.5f-j)/focus,floorD=(level-1.6f)/min(-.00001f,pY);
  float vignY=(j-540)*.00140f;
  int row=clamp(jy+2*offy[tile],0,th-1);
  float aa=1.f;

  auto scn=sky+row*tw*3;
  const float suny=glow((j-ty[tile])*.0038f);
  const float ray=glow((j-ty[tile])*.043f);
  int windowY=clamp(int(2*((j-267.f)*1.39f+113.f)),2,th-3);
  const byte8 *env=sky+tw*windowY*3;

  for(int px=0;px<W;px++){float i=px*.5f-.25f;
   int idx=(jy*W+px)*4;
   auto q=veh+idx; auto g=data+idx;
   const auto &v=cols[px];
   float xi=(i-960.f)/960.f;
   V base={0,0,0};
   if(q[3]!=255){
    // Moist air, water, then two rows of bridge and track-side lamps at different distances.
    int ix=px;

    V plate=rgb(scn+ix*3);
    if (row>0 && row<th-1 && ix>0 && ix<tw-1){
     auto t=scn+ix*3;
     V avg=(rgb(t-3)+rgb(t+3)+rgb(t-tw*3)+rgb(t+tw*3))*.25f;
     plate=mix(plate,avg,.33f);
    }
    base=plate*V{.934f,.961f,.982f}+V{4.f,4.f,7.f};
    base=base+day*(.041f*sunx[px]*suny); base=mix(base,V{8.f,14.f,29.f},sat((j-768.f)*.0115f));

    if(exhaust>.001f){
     V ghost=rgb(scn+((ix+5)&8191)*3)+rgb(scn+((ix+10)&8191)*3)+rgb(scn+((ix+15)&8191)*3);
     base=mix(base,ghost*.32f,.45f*exhaust);
    }
    float ht=1.6f+pY*v.extra;
    if(ht>-.95f&&ht<.48f){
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
    if(h>-1.45&&h<7.4f){
     float e=v.spot;
     if(h<.64&&track!=3){
      float a=h<.1?1.f:gate(line(z,1.6f),.042f,blur+.01f);
      if(h>.50f)a=1.f;
      base=mix(base,V{22,32,52},a*.95f);
      base=base+hue*(glow((h-.61f)*39)*(.27f+.44f*glow(line(z,3.2f))));
     }
     if(track!=3 && h<2.5f) {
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

      base=(V{65,78,105}+day*.119f)*(b*shade);
      if((tile==6||tile==4||tile==2)&&fabsf(k-.751f)>.162f){
       float m=(.42f+.31f*glow(line(zz,2.4f)*1.91f)+.18f*glow(line(x,.24f)*21.f));
       base=(V{67,103,61}+day*.087f)*(shade*m);
      }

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
    if(track<2 && (tile==0||tile==1)){
     float h=1.6f+(-eyeX/v.dx)*pY;
     float a=gate(fabsf(h-5.389f),.013f,.012f);
     base=mix(base,V{18,26,49},.94f*a);
    }
    base=base*(1.f-.11f*xi*xi);
   }
   V color=base;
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

    float glass=sat((material-.35f)*2.1f)*sat((.95f-material)*11.f);
    float distance=cruise+1.f-z*(48.f/255.f);
    float shade=glow(line(distance+1.1f,4.6f)*3.f);
    float canopy=(tile==4||tile==6||tile==2||tile==7)?1.f:.25f;
    float reflectX=1344.f-6.94f*(b-128.f)+metresHere*27.f-(z-23)*3.75f+(i-864.f)*.19f;
    reflectX*=2; int ex=clamp(int(reflectX),1,tw-3);
    V skycol=mix(rgb(env+ex*3),rgb(env+(ex+1)*3),fract(reflectX));
    skycol=skycol*V{.92f,.97f,1.f};
    V lighting=whiteBalance[tile];
    car=car*(lighting*(trans[z]*(1.063f-.105f*shade*canopy)))+spec*.72f+V{.15,.14,.117}*(L*car.r);
    car=mix(car,skycol*V{.72f,.81f,.89f}*cover,.269f*glass);
    car=car+bounce[b]*(.052f*refl*cover);
    car=car+day*(refl*cover*.37f*sunx[px]*glow((j-355.f)*.0057f));

    color=base*(1-cover)+car;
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

   // Anamorphic scattering from each district's key light.
   float diffr=glow((i-lumx)*.00175f)*glow((j-ty[tile])*.184f);
   color=color+day*(.144f*suny*sunx[px]+.051f*sunx[px]*ray+.084f*gain[tile]*diffr);
   color=(color+V{-6,-6,-5})*(vign*1.052f);

   byte8 *p=out+idx;
   p[0]=lum(color.b);p[1]=lum(color.g);p[2]=lum(color.r);p[3]=255;
  }
 }
}
// Sky and lake for an RGBA geometry pass. Spaces left open below the horizon
// see inverted silhouettes with moving, quantized specular waves.
extern "C" void horizon(const byte8 *fbo,byte8 *result,int tile,float phase){
 const V zen[]={{49,80,139},{66,137,202},{85,168,185},{36,139,202},{67,151,199},{116,115,173},{65,159,211},{104,71,143}};
 const V horiz[]={{254,191,153},{255,222,202},{254,224,166},{208,232,231},{255,212,143},{255,175,109},{255,221,148},{255,129,83}};
 const V water[]={{27,67,82},{85,142,194},{44,135,133},{32,123,168},{81,121,122},{62,103,144},{45,134,106},{108,64,116}};
 const int lampx[]={360,542,127,157,426,157,338,263};
 const int lampy[]={170,265,125,141,174,178,152,465};
 const int radius[]={38,44,56,40,47,63,61,61};
 int sx=lampx[tile],sy=lampy[tile],r=radius[tile];
 const float off=(phase-11.5f)*2.1f;
 for(int py=0;py<1760;py++){float y=py*.5f-.25f;
   float t=sat(1.f-y/596.f);
   V sky=mix(horiz[tile],zen[tile],sqrtf(t));
   bool lower=y>596;
   int yr=py;
   float crest=0;int dx=0;
   if(lower){
    float d=float(y-596);
    yr=clamp(2385-py+int(12.f*sinf(y*1.1f+phase*.053f)),1,1182);
    dx=int((3.f+.012f*d)*sinf(y*.91f+phase*.079f));
    crest=glow(cosf(.521f*y-phase*.07f)*4.35f);
   }
   for(int px=0;px<3840;px++){float x=px*.5f-.25f;
    const byte8 *p=fbo+4*((1759-py)*3840+px);
    byte8 *out=result+3*(py*3840+px);
    float alpha=p[3]/255.f;
    V v=rgb(p);
    if(alpha<.999f){
     V base;
     if(!lower){
      float a=abs(x-sx),b=abs(y-sy);
      float gleam=glow(a*.0056f)*glow(b*.0056f);
      base=sky+V{105,94,52}*gleam;
      if(a<r&&b<r)base=V{255,255,199};
     }else{
      float spec=glow((x-sx+dx*21)*.0071f)*(.19f+crest*.61f);
      int xx=clamp(px+2*dx,1,3838);
      V reflection=rgb(result+3*(yr*3840+xx));
      float rip=.048f*sinf(y*2.12f+x*.064f-phase*.083f);
      base=mix(water[tile]*(1.f+rip),reflection,.42f+crest*.17f)+horiz[tile]*(spec*.56f);
     }
     v=v+base*(1.f-alpha);
    }
    out[0]=min(255.f,v.r);out[1]=min(255.f,v.g);out[2]=min(255.f,v.b);
   }
 }
}
