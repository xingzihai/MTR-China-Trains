// Hand-built cuboid diorama. Independent orthographic shadow map per perspective layer.
// Four area samples per pixel. Edges and AO derive from actual geometry depth.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using std::min;using std::max;using std::clamp;
using U=uint8_t;
struct rgb {
 float r,g,b;
 rgb operator+(rgb a)const{return {r+a.r,g+a.g,b+a.b};}
 rgb operator-(rgb a)const{return {r-a.r,g-a.g,b-a.b};}
 rgb operator*(rgb a)const{return {r*a.r,g*a.g,b*a.b};}
 rgb operator*(float f)const{return {r*f,g*f,b*f};}
};
struct p3{
 float x,y,z;
 p3 operator+(p3 a)const{return{x+a.x,y+a.y,z+a.z};}
 p3 operator-(p3 a)const{return{x-a.x,y-a.y,z-a.z};}
 p3 operator*(float f)const{return{x*f,y*f,z*f};}
};
struct Box{p3 o;float w,h,d,s,c;rgb color;float emit;};
static inline float sat(float f){return clamp(f,0.f,1.f);}
static inline float sq(float f){return f*f;}
static inline float curve(float f){f=sat(f);return f*f*(3-2*f);}
static inline float bell(float f){return 1.f/(1.f+f*f);}
static inline float randp(unsigned x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return float(x&65535)*.000015258789f;}
static inline rgb mix(rgb a,rgb b,float f){return a+(b-a)*f;}
static inline float lum(rgb a){return .32f*a.r+.53f*a.g+.15f*a.b;}
static inline U clip(float f){return (U)clamp(f,0.f,255.f);}
static inline void put(U*p,rgb v){p[0]=clip(v.r);p[1]=clip(v.g);p[2]=clip(v.b);}
static inline rgb read(const U*p){return {float(p[0]),float(p[1]),float(p[2])};}
constexpr int W=4608,H=1504,R=W*H,S=2,WW=W*S,HH=H*S,SW=3072,SH=1650;
struct scene {
 std::vector<float> depth,shadow;
 std::vector<uint32_t> tex;
 bool night;float pitch,haze,contrast;rgb fog;int layer;
 float hy;
 float lightx=-.72f,lightz=.48f;
 scene():depth(WW*HH,99999),shadow(SW*SH,-99999),tex(WW*HH){}
 template<bool light> p3 view(p3 p){
  if(light)return {p.x+390-p.y*lightx,p.z+780-p.y*lightz,p.y};
  return {(p.x+192)*S*2,(hy-p.y-p.z*pitch)*S*2,p.z-p.y*pitch};
 }
 template<bool light> void face(p3 o,p3 u,p3 v,rgb col,float e){
  auto p=view<light>(o),a=view<light>(o+u)-p,b=view<light>(o+v)-p;
  float det=a.x*b.y-a.y*b.x;
  if(fabsf(det)<.2f)return;
  int w=light?SW:WW,h=light?SH:HH;
  int x0=max(0,int(p.x+min(a.x,0.f)+min(b.x,0.f))),x1=min(w,int(p.x+max(0.f,a.x)+max(0.f,b.x))+1);
  int y0=max(0,int(p.y+min(a.y,0.f)+min(b.y,0.f))),y1=min(h,int(p.y+max(0.f,a.y)+max(0.f,b.y))+1);
  if(x1<=x0||y1<=y0)return;
  float du=b.y/det,dv=-a.y/det,duy=-b.x/det,dvy=a.x/det;
  float us=min(850.f,1.f/max(.0001f,fabsf(du)+fabsf(duy)));
  float vs=min(850.f,1.f/max(.0001f,fabsf(dv)+fabsf(dvy)));
  for(int y=y0;y<y1;y++){
   float q=(x0+.5f-p.x)*du+(y+.5f-p.y)*duy;
   float t=(x0+.5f-p.x)*dv+(y+.5f-p.y)*dvy;
   for(int x=x0;x<x1;x++,q+=du,t+=dv){
    if(min(q,t)<0||max(q,t)>=1)continue;
    int i=y*w+x;float z=p.z+q*a.z+t*b.z;
    if(light){shadow[i]=max(shadow[i],z);continue;}
    if(z>=depth[i])continue;
    depth[i]=z;
    p3 world=o+u*q+v*t;
    float shade=0;
    if(e<.9f){
     auto uv=view<true>(world);int xx=int(uv.x),yy=int(uv.y);
     if(xx>=1&&yy>=1&&xx<SW-1&&yy<SH-1){
      int j=yy*SW+xx;
      float eps=world.y+2.1f;
      shade=((shadow[j]>eps)+(shadow[j+1]>eps)+(shadow[j-SW]>eps)+(shadow[j-SW+1]>eps))*.25f;
     }
    }
    us*=.5f;vs*=.5f;float edge=min(min(q,1.f-q)*us,min(t,1.f-t)*vs);
    float dry=randp(int(world.x*.63f+800)+1973*int((world.y+40)*.75f)+17837*int(world.z*.6f+490))-.5f;
    float rim=sat((1.38f-edge)*.81f)*min(1.f,min(us,vs)*.09f);
    float lit=sat((1.25f-min(q*us,(1.f-t)*vs))*.78f)*min(1.f,min(us,vs)*.057f);
    rgb base=col*(1.f+.061f*dry-rim*.083f)+rgb{27,21,14}*lit;
    rgb sh=night?rgb{.58,.67,.81}:rgb{.58,.66,.71};
    base=mix(base,base*sh,shade*(1-e));
    base=mix(base,fog,sat(haze+world.z*.00022f)*(1-.61f*e));
    U* dst=(U*)&tex[i];put(dst,base);dst[3]=clip(e*255);
   }
  }
 }
 template<bool L> void cube(Box b){
  p3 a={b.w*b.c,0,-b.w*b.s},f={b.d*b.s,0,b.d*b.c},h={0,b.h,0};
  p3 o=b.o-(a+f)*.5f;
  float x=L?b.c*lightx-b.s*lightz:b.s;
  float z=L?b.s*lightx+b.c*lightz:-b.c;
  auto tint=[&](float d,bool top){
   float k=night?.64f:.70f;
   rgb c=b.color;
   rgb shaded=c*rgb{k*.89f,k,k*1.12f};
   rgb lit=night?rgb{.20,.38,.60}:rgb{.54,.41,.27};
   rgb f=shaded+c*lit*max(0.f,d);
   if(top)f=f+(night?rgb{7,11,21}:rgb{15,11,4});
   return mix(f,c,b.emit);
  };
  if(fabsf(x)>.000001f)face<L>(x>0?o+a:o,f,h,tint((x>0?1:-1)*(b.c*lightx-b.s*lightz),false),b.emit);
  if(fabsf(z)>.000001f)face<L>(z>0?o+f:o,a,h,tint((z>0?1:-1)*(b.s*lightx+b.c*lightz),false),b.emit);
  face<L>(o+h,a,f,tint(1,true),b.emit);
 }
 void resolve(U*dst){
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   rgb sum{0,0,0};int n=0;float dep=99999;float hot=0;
   int j=(2*y)*WW+x*2;
   for(int i:{j,j+1,j+WW,j+WW+1}){
    if(depth[i]>9999)continue;
    ++n;
    U*cc=(U*)&tex[i];hot+=cc[3];
    sum=sum+read(cc);dep=min(dep,depth[i]);
   }
   int id=(y*W+x)*4;
   dst[id+3]=int(n*63.75f+.5f);
   if(!n){dst[id]=dst[id+1]=dst[id+2]=0;continue;}
   float oc=0,ed=0;
   if(x>=8&&y>=8&&x<W-8&&y<H-8){
    for(int stride:{4,-4,4*WW,-4*WW}){
     float d=depth[j+stride]-dep,r=depth[j+stride*3]-dep;
     ed+=sat((d-5.f)*.042f);oc+=sat((-r-5)*.058f)*sat((r+108)*.018f);
    }
   }
   float edge=sat(ed*.58f)*contrast;
   float fact=(1.f-.064f*oc-.32f*edge);
   put(dst+id,sum*(fact*.25f));
  }
 }
};
extern "C" void build(U*output,Box*boxes,int count,int layer,float pitch,float y,float haze,float darkness,float lightx,float lightz,float* fog){
 scene sc;
 sc.night=darkness>.5f;sc.pitch=pitch;sc.hy=y;sc.haze=haze;sc.contrast=sc.night?.41f:1.f;
 sc.lightx=lightx;sc.lightz=lightz;sc.fog={fog[0],fog[1],fog[2]};
 for(int n=0;n<count;n++)sc.cube<true>(boxes[n]);
 for(int n=0;n<count;n++)sc.cube<false>(boxes[n]);
 sc.resolve(output);
}

// Soft sky and paper overhead, with a block-cut solar disc. Only the sky is
// untextured geometry. Floating glints are evaluated on the water in camera space.
static inline float noise(float x,float y){
 int i=(int)floorf(x),j=(int)floorf(y);x=curve(x-i);y=curve(y-j);
 unsigned k=211*i+j*17813+71;
 float a=randp(k)+(randp(k+211)-randp(k))*x;
 float b=randp(k+17813)+(randp(k+18024)-randp(k+17813))*x;
 return a+(b-a)*y;
}
extern "C" void sky(U*dst,float*color,int key,float sx,float sy,float radius){
 const rgb* c=(rgb*)color;
 bool night=key<4;
 for(int yy=0;yy<H;yy++){float y=yy*.5f-.25f;
  float h=curve((y+20)/555.f);
  rgb g=mix(c[0],c[1],h);
  for(int xx2=0;xx2<W;xx2++){float x=xx2*.5f-.25f;
   float xx=x-192;
   float fx=(xx-sx),fy=y-sy;
   float edge=(sq(roundf(fx/5.f)*5.f)+sq(roundf(fy/5.f)*5.f)-radius*radius)/(2*radius);
   float f=noise((x+key*613)*.004f,y*.009f)*.49f+noise(x*.009f,y*.038f)*.31f+noise(x*.034f,y*.106f)*.14f+noise(x*.18f,y*.21f)*.06f;
   float m=curve((f-.42f)*4.f);
   rgb base=mix(g,c[1],m*(night?.12f:.23f));
   float glow=bell(fx/(radius*2.3f))*bell(fy/(radius*1.94f));
   if(sx>0){
    base=mix(base,c[2],glow*(night?.25f:.23f));
    base=mix(base,c[2],sat(.52f-.78f*edge));
   }
   float paper=(randp(yy*93493+xx2)-.5f);
   if(night&&paper>.4989f&&y<310)base=base+rgb{56,74,96};
   put(dst+(yy*W+xx2)*3,base+rgb{1,1,1}*((f-.5f)*(night?8:15)+paper*4.f));
  }
 }
}
static inline rgb plate(const U*p,int x,float f){
 auto a=p+x*3;
 return mix(read(a),read(a+3),f);
}
static inline rgb lay(rgb b,const U*p,int x,float f){
 auto a=p+x*4;
 if(!(a[3]|a[7]))return b;
 float alpha=(a[3]+f*(int(a[7])-int(a[3])))*.0039215686f;
 return b*(1.f-alpha)+mix(read(a),read(a+4),f);
}
extern "C" void render(U*dst,U*sk,U*geo,float*pal,float phase,float speed,float t,int key,float sunset,float sunx){
 const rgb *c=(rgb*)pal;
 const bool night=key<4;
 float d=(.5f-phase)*speed*.4f;
 int dx[4];float f[4];
 float v[]={.31f,1.56f,3.52f,8.13f};
 for(int k=0;k<4;k++){
  float p=2*(192+d*v[k]);
  dx[k]=int(p);f[k]=p-dx[k];
 }
 constexpr int width=3840;
 #pragma omp parallel for num_threads(4) schedule(static)
 for(int yy=0;yy<2160;yy++){float y=yy*.5f-.25f;
  float wy=max(0.f,y-617.f);
  float iy=y-1.81f*wy;
  float wr=curve(wy*.046f);
  float swell=sinf(1.91f*y+1.22f*t)+.44f*sinf(2.11f*y-1.62f*t);
  float side=wr*(1.5f+.035f*wy)*(swell+.73f*sinf(4.20f*y-2.23f*t));
  float power=sat(1.f-wy*.001f);
  int n=clamp(int(2*iy+.5f),0,H-1)*W;
  auto ss=sk+n*3;
  auto p0=geo+4*n;auto p1=p0+R*4;auto p2=p1+R*4;
  auto fore=geo+4*(R*2+min(yy,H-1)*W);
  for(int xx=0;xx<width;xx++){int x=xx/2;
   int sx=xx;
   if(y>=618)sx+=int(2*(side+wr*4.2f*(randp(x/54+int(y)*71)-.5f)));
   sx=clamp(sx,-90,3918);
   rgb b=plate(ss,sx+dx[0],f[0]);
   if(key==9||key==13){
    float r=key==9?87.f:83.f;
    float cx=sunx+(215-sunx)*sunset,cy=(key==9?216:280)+sunset*(391.f-(key==9?216:280));
    float a=curve((r*r-sq(roundf((.5f*sx-cx)/5)*5)-sq(roundf((iy-cy)/5)*5))*.005f+.5f);
    b=mix(b,mix(c[2],rgb{255,243,191},sunset),a);
   }
   b=lay(b,p0,sx+dx[1],f[1]);
   b=lay(b,p1,sx+dx[2],f[2]);
   if(y>617){
    float k=sat(.34f*randp((x+int(d*9.f)+230)/12+y*332)+.48f*randp(x/46+y*97)+.19f*swell);
    float glint=bell((.5f*sx-sunx)/(40+.36f*wy))*sat((k-.16f)*1.26f);
    if(night)b=b*.59f;
    b=mix(b,c[3],sat((.27f+.29f*k)*wr+.13f*sat(wy/144.f)));
    b=mix(b,c[2],glint*wr*.54f);
    float li=randp((x+int(d*10)+143)/32+y*613);
    if(li>.925f)b=mix(b,c[1],.23f*wr);
   }
   if(yy<H)b=lay(b,fore,xx+dx[3],f[3]);
   if(sunset>.001f && !night){
    float q=bell((y-363.f)/226.f),v=sat(lum(b)/225);
    rgb hue=mix(rgb{56,29,70},rgb{255,83,44},q);
    rgb tide=hue*(v*.96f)+rgb{16,7,30}+rgb{94,47,18}*(bell((x-216.f)/138.f)*q);
    float sun=curve((sunset-.82f)*7.f)*curve((1.03f-(sq((x-215.f)/76.f)+sq((y-391.f)/76.f)))*19.f);
    tide=mix(tide,rgb{255,246,189},sun);
    b=mix(b,tide,sunset*.90f);
   }
   put(dst+3*(yy*width+xx),b);
  }
 }
}
