// Re-project the tracks and render the painted scroll through the train camera.
#include <algorithm>
#include <cstdint>
#include <cmath>
using namespace std;
using U=uint8_t;
struct C{
 float r,g,b;
 C operator+(C d)const{return {r+d.r,g+d.g,b+d.b};}
 C operator-(C d)const{return {r-d.r,g-d.g,b-d.b};}
 C operator*(C d)const{return {r*d.r,g*d.g,b*d.b};}
 C operator*(float s)const{return {r*s,g*s,b*s};}
};
const C paper={243,237,214}, ivory={255,250,226}, ink={12,24,28},dark={25,44,48}, slate={52,75,76}, jade={78,115,110}, brow={173,123,78},cinn={202,47,31},sun={220,47,31},gold={245,154,57};
constexpr int W=1920,H=1080,M=3400,B=620;
inline float sat(float x){return min(1.f,max(0.f,x));}
inline float smooth(float x){x=sat(x);return x*x*(3-2*x);}
inline float lum(C c){return c.r*.298f+c.g*.55f+c.b*.152f;}
inline float sq(float x){return x*x;}
inline float gloss(float x){return 1/(1+x*x);}
inline float dist(float x,float pitch){return fabsf(x-roundf(x/pitch)*pitch);}
inline float gate(float d,float width,float ant){return sat(.5f+(width-d)/ant)*sat((width+width)/ant);}
inline C mix(C a,C b,float r){return a+(b-a)*r;}
inline C read(const U *p){return {float(p[0]),float(p[1]),float(p[2])};}
inline C mul(C c,float a){return c*C{a,a,a};}
inline void write(U *p,C s){
 p[0]=clamp(s.r,0.f,255.f);p[1]=clamp(s.g,0.f,255.f);p[2]=clamp(s.b,0.f,255.f);
}
// Static optical linework from the real train's texture, alpha coverage,
// reflection normal and depth. Tone is deliberately cool in dense passages.
extern "C" void develop(U *dest,const U *src,const U *fiber){
 const U *mat=src+W*H*4;
 #pragma omp parallel for num_threads(2)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int i=y*W+x;
  auto p=src+4*i,g=mat+4*i;
  U *q=dest+4*i;q[3]=p[3];
  if(!p[3]){q[0]=q[1]=q[2]=0;continue;}
  C a=read(p);
  float l=lum(a);
  float chroma=max({a.r,a.g,a.b})-min({a.r,a.g,a.b});
  float texture=(int(fiber[i])-128)/128.f;
  float edge=0;
  if(x>3&&x<W-4&&y>3&&y<H-4)for(int s:{-4,4,-4*W,4*W,-8,8,-8*W,8*W}){
    float e=abs(p[s+3]-p[3])*1.4f+fabs(lum(read(p+s))-l)+abs(g[s+1]-g[1])*.65f+abs(g[s]-g[0])*3;
    float weight=abs(s)==8||abs(s)==8*W?.68f:1.f;
    edge=max(edge,weight*e);
  }
  float v=sat((l-19+texture*12)/203.f);
  float qv=.69f*v+.31f*(int(v*6)/6.f);
  C body=mix(ink,ivory,qv);
  float color=sat((chroma-19)/75.f)*.71f+.075f;
  if(a.r>a.g+29 && a.r>a.b+20)color=.94f;
  color*=.83f+.17f*smooth((l-63)/55.f);
  C dye=mix(body,a*C{1.05,.98,.93},color);
  float border=smooth((edge-25)/117.f);
  if(l>115) dye=mix(dye,ink,border*.94f);
  else if(l>79)dye=mix(dye,ink,border*.81f);
  else dye=mix(dye,ivory,.26f*border*smooth((l-33)/58.f));
  if(g[2]>245)dye=mix(ink,ivory,smooth((l-54.f)/126.f));
  write(q,dye);
 }
}
struct col { float world,dx,dz,deckZ,deckD,barZ,barD;};
struct row {float fy,py,pd;};
extern "C" void paint(U *output,const U *car,const U *raw,const U *paperNoise,const U *mount,const U *birds,const U *boat,const U *brush,float d,float speed,float t,float phase,float prog,float run,float enter,float pop){
 float yaw=atanf(8.9f/11.7f)-atanf(335/2500.f);
 float sn=sin(yaw),cs=cos(yaw);
 float zoom=1.021f+.078f*sq(2*prog-1)+.008f*pop;
 float lift=(1-prog)*-10.f-3.6f*sinf(prog*5.68f);
 float X=8.9f,Z=11.7f;
 float mblur=speed*.008f+.003f;
 float sx=269+run*47,sy=256-.95f*sin(t*.7f),rr=125;
 float drift0=76-d*.46f,drift1=368-d*2.86f,drift2=1160-d*8.5f;
 col cols[W];row rows[H];
 for(int i=0;i<W;i++){
  float fx=(i-871)/zoom+871;
  float r=(fx-959.5f)/2500.f;
  float dx=r*cs-sn,dz=-cs-r*sn;
  float deck=(2.49f-X)/dx,bar=(-2.39f-X)/dx;
  cols[i]={fx,dx,dz,Z+deck*dz+d,deck,Z+bar*dz+d,bar};
 }
 for(int i=0;i<H;i++){
  float fy=(i-512-lift)/zoom+512;
  float v=(596.5f-fy)/2500.f;
  rows[i]={fy,v,-1.60f/min(-.00001f,v)};
 }
 float reflections[256][256];float streak[256];
 for(int i=0;i<256;i++){
  float a=d+1.f-48.f*i/255;
  streak[i]=gloss(dist(a+1,24.f)*.97f)*.077f;
  for(int j=0;j<256;j++){
   float b=a+(j-125)*.1f;
   reflections[i][j]=gloss(dist(b+3,17.f)*1.1f)*.16f+.065f*gloss(dist(b,8.5f)*2.2f);
  }
 }
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int y=0;y<H;y++){
  auto fy=rows[y].fy,py=rows[y].py,pd=rows[y].pd;
  int iy=clamp(int(fy),1,H-2);
  float dy=fy-iy;
  auto mf=mount+clamp(int(fy),0,B-1)*M;
  float wy=fy-580;
  float gap=max(0.f,wy);
  int yi=clamp(int(580-wy*.72f),0,B-1);
  auto mirror=mount+yi*M;
  float thread=sin(y*.15f+t*2.75f)*.91f+.28f*sin(y*.57f+t)+.61f*sin(y*1.778f+3*t);
  float wave=sinf(y*2.473f+t*3.2f)+.5f*cosf(y*5.01f-t*4.f);
  float pulse=sat((phase-.25f)*2.7f);
  for(int x=0;x<W;x++){
   int idx=y*W+x;auto out=output+3*idx;
   const auto& c=cols[x];
   float fx=c.world;
   int ix=clamp(int(fx),1,W-2);
   float dx=fx-ix;
   int k=iy*W+ix;
   auto p=car+k*4;
   auto g=raw+W*H*4+k*4;
   float n=(int(paperNoise[idx])-127)*.0078125f;
   float a1=p[3]+(int(p[7])-p[3])*dx;
   float a2=p[W*4+3]+(int(p[W*4+7])-p[W*4+3])*dx;
   float alpha=(a1+(a2-a1)*dy)/255.f;
   C shade={0,0,0};
   if(alpha<.999f){
    float ratio=1-.04f*sq((x-880)/960.f);
    shade=paper*ratio;
    if(fy<580){
      float dd=sqrt(sq(fx-sx)+sq(fy-sy))-rr;
      shade=mix(shade,C{246,187,100},.17f*gloss(dd*.007f));
      float edge=sat(.5f-.68f*dd+n*.37f);
      shade=mix(shade,mix(sun,C{247,105,55},sat((fy-125)/225.f))*(1+n*.045f),edge);
      auto sample=[&](int level,float pos){
        int a=pos;float k=pos-a;
        const U *p=mf+level*M*B+a;
        float g=p[0]+(int(p[1])-p[0])*k;
        float f=p[M]+(int(p[M+1])-p[M])*k;
        return (g+(f-g)*dy)/255.f;
      };
      float h0=sample(0,fx+drift0),h1=sample(1,fx+drift1),h2=sample(2,fx+drift2);
      float veil=.87f+.13f*gloss((fy-460)*.022f);
      shade=mix(shade,slate,sat(1.32f*h0*veil));
      shade=mix(shade,dark,sat(1.39f*h1*veil));
      shade=mix(shade,ink,sat(1.39f*h2*veil));
      if(fy>495)shade=mix(shade,paper,.21f*sat((fy-499)/86.f));
      if(y<430 && birds[idx])shade=mix(shade,ink,birds[idx]/255.f);
    }else{
     int ip=clamp(int(fx+drift2+(.37f*thread+.3f*wave)*gap*.43f),0,M-1);
     float value=mirror[2*M*B+ip]/255.f;
     shade=mix(shade,mix(jade,paper,.39f),value);
     float ripple=sat(sq(thread)*.78f+wave*.29f+n*.11f);
     float glit=gloss((fx-sx)/(.2f*gap+28))*(.42f+.66f*ripple);
     shade=mix(shade,jade,.09f*sat(wy*.018f)+.12f*ripple);
     shade=mix(shade,cinn,sat(glit*.64f-.055f));
     if(iy>=580&&iy<758){
      int xx=ix-int(68+run*194);
      if(xx>=0&&xx<264){
       int ai=(iy-580)*264+xx;
       if(boat[ai])shade=mix(shade,dark,boat[ai]/255.f);
      }
     }
    }
    float h=1.6f+py*c.barD;
    if(h>0&&h<.46f){
      float e=gate(dist(c.barZ,1.45f),.055f,mblur+.02f);
      if(h>.41f||h<.08f)e=1;
      shade=mix(shade,ink,e*.89f);
    }
    if(py<0){
      float xw=X+pd*c.dx;float z=Z+pd*c.dz+d;
      if(xw>-2.49f&&xw<2.49f){
       float pos=fabsf(xw),r=fabsf(pos-.75f);
       float tie=gate(dist(z,.62f),.123f,mblur+.026f);
       float shadow=sat((z-d+.69f)*.55f)+sat((pos-1.05f)*1.35f);
       shade=mix(ink,mix(slate,paper,.72f*shadow),.81f-.46f*tie);
       if(r<.158f)shade=ink;
       if(pos>1.94f)shade=mix(ink,paper,.28f+.47f*gate(dist(z,4.8f),1.84f,mblur));
       if(pos>2.32f)shade=dark;
       if(pos>2.409f)shade=cinn;
      }
      float rx=X-1.42f/py*c.dx;
      for(float a:{-.75f,.75f}){
        if(abs(rx-a)<.041f)shade=paper;
        else if(rx>a&&xw<a+.042f)shade=ink;
      }
      if(xw>2.49f){
       float q=-(1.6f+py*c.deckD);
       if(q>0){
        float joint=gate(dist(c.deckZ,4.8f),.046f,mblur+.16f);
        float gl=gate(dist(c.deckZ,4.8f),.345f,mblur+.14f);
        if(q<.057f)shade=ink;
        else if(q<.155f)shade=mix(ink,paper,.45f-joint*.31f);
        else if(q<.30f)shade=mix(ink,cinn,.56f+.36f*gl);
        else if(q<.60f)shade=mix(ink,slate,.58f-.4f*joint);
        else if(q<1.4f)shade=mix(ink,slate,.15f+.61f*gl);
        else if(q<1.7f)shade=ink;
        else if(dist(c.deckZ,18.2f)<1.74f)shade=dark;
       }
      }
    }
   }
   if(alpha>.001f){
    C v=mix(mix(read(p),read(p+4),dx),mix(read(p+W*4),read(p+W*4+4),dx),dy);
    float shine=reflections[g[0]][g[1]]*(g[2]/255.f);
    v=mix(v,ivory,shine);
    v=v*(1+streak[g[0]]*.57f+.043f*n);
    shade=mix(shade,v,alpha);
   }
   // Fibres and flying brush marks are foreground elements on the scroll.
   shade=shade+C{1,1,1}*(n*11.f);
   float vig=.975f+.04f*gloss((x-822)/521.f)-.091f*sq((y-508)/520.f);
   shade=shade*vig;
   if(enter>.001f){
    float h=enter*2770.f-(x-y*.14f)+n*33.f+thread*57.f +.0002f*sq(y-490.f);
    float field=(brush[idx]-127)/128.f;
    float x0=h+field*170.f;
    float veil=smooth((x0-4.f)/134.f)*sat(.95f+thread*.13f+n*.076f+field*.27f);
    if(x0>-20.f)shade=mix(shade,mix(ink,cinn,.86f*gloss((x0-84)*.012f)),veil);
   }
   write(out,shade);
  }
 }
}

// Flower petals tumble in the air displaced by the nose.
// Residual motion within an exposure softens the nearest petals.
extern "C" void petals(U *dest,float t,float d){
 constexpr float tau=6.2831853f;
 auto rand=[](int n)->float{
   uint32_t k=n*n+1588831u*n+19027;
   k^=k>>16;k*=0x7feb352du;k^=k>>15;k*=0x846ca68bu;k^=k>>16;
   return (k%(1<<16))/65536.f;
 };
 for(int n=1;n<=86;n++){
  float z=rand(n+112);
  float sx=rand(n+24)*2860.f-650.f;
  float c=rand(n+234)*tau;
  float x=fmodf((sx+(4+29*z*z)*d+18*sin(3*t+c)+3300.f),2870.f)-465.f;
  float y=fmodf((rand(n+515)*1560.f+89*t+64*cosf(t*3.f+c)),1560.f)-200.f;
  float rad=3.f+12*z*z;
  float ay=.34f+.46f*(1+sin(t*3.1+c))*.5f;
  float A=c+(1.7f+z)*t;
  float cx=cosf(A),cy=sinf(A);
  float sm=(.9f+6.f*sq(z))*.7f;
  float mask=(x<920.f&&x>350.f&&y>210.f&&y<758.f)?.33f:1.f;
  if(y<42||y>968||x<-35||x>1960)continue;
  float opacity=(.42f+.56f*z)*mask;
  C a=mix(C{142,25,32},C{244,85,34},rand(n));
  for(int j=max(0,int(y-rad-2));j<min(H,int(y+rad+3));j++)
   for(int i=max(0,int(x-rad-sm-2));i<min(W,int(x+rad+sm+3));i++){
    float m=0.f;
    int k=(j*W+i)*3;
    for(float dd:{-1.f,-.5f,0.f,.5f,1.f}){
      float u=(i-x+dd*sm)*cx+(j-y)*cy;
      float v=((j-y)*cx-(i-x+dd*sm)*cy)/ay;
      float dist=sqrtf(sq(u)+sq(v))-.21f*fabsf(v)*sat(u/rad);
      m+=sat(.5f+(rad*.78f-dist)*.62f);
    }
    write(dest+k,mix(read(dest+k),a,m*.2f*opacity));
   }
 }
}
