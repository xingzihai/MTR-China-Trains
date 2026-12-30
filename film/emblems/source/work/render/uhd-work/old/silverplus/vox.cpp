// A small orthogonal-block modeller with perspective raster, supersampling and deferred solar lighting.
#include <cmath>
#include <algorithm>
#include <vector>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string>
using namespace std;
constexpr int W=4608,H=1640,K=2,T=3072;
constexpr float F=1180,X=1152;
float Y=490,eye=6.7; int cell=0;
unsigned seed = 98;
unsigned shuffle(unsigned v){v^=v>>16;v*=0x7feb352dU;v^=v>>15;v*=0x846ca68bU;return v^(v>>16);}
float randomf(){return (shuffle(++seed)&65535)/65535.f;}
int rng(int n){return shuffle(++seed)%n;}
float sat(float x){return min(1.f,max(0.f,x));}
float sq(float x){return x*x;}
float smooth(float u){float a=sat(u);return (3-2*a)*a*a;}
float lg(float a){return 1/(1+a*a);}
float noise(int x,int z){return ((shuffle(z*4239U+x*19537U)&65535)/65535.f)-.5f;}
struct C{
 float r,g,b;
 C operator+(C a)const{return {r+a.r,g+a.g,b+a.b};}
 C operator*(C a)const{return {r*a.r,g*a.g,b*a.b};}
 C operator*(float a)const{return {r*a,g*a,b*a};}
};
C mix(C a,C b,float x){return a*(1-x)+b*x;}
C col(int a){return {float(a>>16&255),float(a>>8&255),float(a&255)};}
int cv(float x){return int(max(0.f,min(255.f,x)));}
int pack(C a){return cv(a.b)+256*cv(a.g)+65536*cv(a.r);}
struct V{float x,y,z;};
struct Box {float x,y,z,w,h,d;int c;};
vector<Box> scene[3];int layer=0;
void B(float x,float y,float z,float w,float h,float d,int c){scene[layer].push_back({x,y,z,w,h,d,c});}
constexpr int GLOW=1<<24,GLASS=2<<24,LEAF=3<<24;
int varied(int c,float f=.11f){return pack(col(c)*(1+(2*randomf()-1)*f))|(c&0x0f000000);}
vector<float> sun(T*T,-100),depth(W*K*H*K);
vector<int> surface(W*K*H*K);
vector<uint8_t> texture(4*W*H);
constexpr float sunx=.78f,sunz=.58f,sc=18;
V ls(V p){return {T*.5f+sc*(p.x+sunx*p.y),sc*(p.z+sunz*p.y-4),p.y};}
V proj(V p){return {2*K*(X+F*p.x/p.z),2*K*(Y+F*(eye-p.y)/p.z),1/p.z};}
template<int width,int height>
inline void tri(V a,V b,V c,int face,float*buffer,int*material){
 int xmin=max(0,(int)ceilf(min({a.x,b.x,c.x}))),ymin=max(0,(int)ceilf(min({a.y,b.y,c.y})));
 int xmax=min(width-1,(int)max({a.x,b.x,c.x})),ymax=min(height-1,(int)max({a.y,b.y,c.y}));
 if(xmin>xmax||ymin>ymax)return;
 float dx=b.x-a.x,dy=b.y-a.y,ex=c.x-a.x,ey=c.y-a.y;
 float den=(dx*ey-dy*ex);if(fabs(den)<1e-5f)return;
 float u0=ey/den,v0=-dy/den,u1=-ex/den,v1=dx/den;
 for(int y=ymin;y<=ymax;y++){
  int pos=xmin+y*width;float u=u0*(xmin-a.x)+u1*(y-a.y),v=v0*(xmin-a.x)+v1*(y-a.y);
  for(int x=xmin;x<=xmax;x++,pos++,u+=u0,v+=v0){
   if(u<-.0001f||v<-.0001f||u+v>1.0001f)continue;
   float z=a.z+(b.z-a.z)*u+(c.z-a.z)*v;
   if(buffer[pos]<z){buffer[pos]=z;if(material)material[pos]=face;}
  }
 }
}
template<bool shadow>
void draw(const Box &b){
 V q[8];float nearz=max(2.f,b.z-.5f*b.d);
 if(shadow&&(b.z>173||abs(b.x)>130||b.z<4))return;
 if(!shadow&&((abs(b.x)-.5f*b.w)*F>X*(b.z+b.d*.5f)||b.z+b.d*.5f<3))return;
 for(int i=0;i<8;i++){
  V p={b.x+(i&1?.5f:-.5f)*b.w,b.y+(i&2?b.h:0),i&4?b.z+.5f*b.d:nearz};
  q[i]=shadow?ls(p):proj(p);
 }
 auto quad=[&](int a,int d,int e,int f,int n){
  if(shadow){tri<T,T>(q[a],q[d],q[e],0,sun.data(),nullptr);tri<T,T>(q[e],q[f],q[a],0,sun.data(),nullptr);}
  else {
   int c=b.c+(n<<27);
   tri<W*K,H*K>(q[a],q[d],q[e],c,depth.data(),surface.data());
   tri<W*K,H*K>(q[e],q[f],q[a],c,depth.data(),surface.data());
  }
 };
 quad(0,1,3,2,0);
 if(shadow||b.x-b.w*.5f>0)quad(0,2,6,4,1);
 if(!shadow&&b.x+b.w*.5f<0)quad(1,3,7,5,2);
 if(shadow||b.y+b.h<eye)quad(2,3,7,6,3);
 if(!shadow&&b.y>eye)quad(0,1,5,4,4);
}
C top,horizon,sunTint;
float sunU=331,sunV=186;
C ambient(float x,float y){
 float a=1.4f+noise(int(x/14),int(y/8))*.2f;
 float d=sq((x-sunU)/371.f)+sq((y-sunV)/266.f);
 float sunDisc=(sq((floorf(x/5)*5-sunU)*.020f)+sq((floorf(y/5)*5-sunV)*.020f)<1)?1:0;
 return mix(top,horizon,sat(y/Y)) + sunTint*(.38f/(1.f+3*d)+sunDisc*.87f)+C{2,2,2}*noise(x,y);
}
C lit(int pos,int u,int v,float iz){
 int m=surface[pos],face=m>>27,mat=(m>>24)&7;float z=1/iz;
 float x=(u/float(2*K)-X)*z/F,y=eye-(v/float(2*K)-Y)*z/F;
 V l=ls({x,y,z});
 float light=1;
 int sx=int(l.x+.5f),sy=int(l.y+.5f);
 if(sx>1&&sy>1&&sx<T-2&&sy<T-2&&face!=4&&face!=2){
  float av0=0;
  for(int i:{-1,0,1})for(int j:{-1,0,1})av0+=sun[(sy+j)*T+sx+i]<l.z+.133f;
  light=.12f+.88f*av0/9;
 }
 float f=face==3?1.16f:face==0?.91f:face==1?1.06f:face==2?.62f:.54f;
 float illum=(face==4||face==2)?.0f:light;
 float A=.0f;
 if(u>24&&u<W*K-26&&v>24&&v<H*K-26){
  for(int step:{8,-8,8*W*K,-8*W*K,22,-22,22*W*K,-22*W*K}){
   float d=depth[pos+step]*z-1;
   A+=sat((d-.002f)*80)*(1-sat((d-.012f)*4));
  }
 }
 float uu=(face==1||face==2)?z:x,vv=face>=3?z:y;
 int i=floorf(uu*2),j=floorf(vv*2);
 float tex=noise(i,j)+.49f*noise(floorf(uu*8),floorf(vv*8));
 float d=1+.052f*tex;
 if(z<84&&mat!=LEAF&&mat!=GLOW)d-=.060f*(min(uu*2-i,vv*2-j)<.040f);
 C base=col(m);
 C ans=base*(C{.61f,.68f,.83f}+sunTint*(illum*.00233f))*(f*d*(1-.055f*A));
 if(mat==LEAF)ans=ans+sunTint*(illum*.082f);
 if(mat==GLASS){
  float a=sat(.32f+.19f*sinf(uu*.77f+vv*.355f)+.035f*vv+.13f*tex);
  ans=mix(ans,mix(top,horizon,sat(v/Y/K*.5f)),a*.71f)+sunTint*(.29f*lg((u/(2*K)-sunU)/123.f));
 }
 if(mat==GLOW)ans=base*(1.11f+.05f*tex);
 float atmos=min(.74f,(1-expf(-max(0.f,z-42)*.0062f)));
 return mix(ans,mix(C{102,134,192},horizon,.27f),atmos);
}
void render(int index,FILE*fp){
 fill(depth.begin(),depth.end(),0.f);
 for(const Box&b:scene[index])draw<false>(b);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int i=4*(y*W+x),alpha=0;
  C c{0,0,0};
  for(int iy=0;iy<K;iy++)for(int ix=0;ix<K;ix++){
   int u=x*K+ix,v=y*K+iy,pos=u+W*K*v;
   float dep=depth[pos];
   if(dep>.000001f){
    c=c+lit(pos,u,v,dep);alpha++;
   }else if(!index){c=c+ambient(x*.5f-192,y*.5f);alpha++;}
  }
  C pix=c*(1.f/max(1,alpha));
  texture[i]=cv(pix.b);texture[i+1]=cv(pix.g);texture[i+2]=cv(pix.r);texture[i+3]=255*alpha/(K*K);
 }
 fwrite(texture.data(),1,texture.size(),fp);
}
constexpr int aWhite=0xffecc4,aDark=0x283451,frame=0x343450,wall=0xc7ab95;
float at(float x,float z){return (x-960)*z/F;}
void terrain(bool white=false){
 for(int pass=0;pass<2;pass++){
  const float z0=pass==0?360:190;
  const float size=pass==0?4.5:2.5;
  float shift=rng(6);
  for(int i=-94;i<94;i++){
   float e=shift+(i*.043f);
   float h=(.28+.087*cos(e*4)+.042*sin(e*7.5)+.026*sin(e*11)+.024*noise(i,11)+.035f*(pass==0))*z0;
   for(int j=0;j<4;j++){
    float h0=round(h*(cell==0?.63f:cell==7?.6f:cell==9?.76f:.83f)/size-j*(.6f+randomf()*3))*size;
    int color=white&&h0/z0>.295f?0xfff3e8:pass==0?0x896281:0x453551;
    B(i*size,-10,z0-2*j*size,size+0.05f,h0+10,2*size,varied(color));
   }
  }
 }
}
void build(float x,float z,int levels,int windows,int c,int glow=0xffce70,float w=1.66f,float h=2.4f,float deep=11){
 float height=levels*h,width=w*windows;
 B(x,-.3,z+deep*.5f,width,height+.3f,deep,c);
 B(x,height,z+deep*.5f,width+.54f,.21f,deep+.32f,varied(0x6e6b74));
 B(x,height+.21f,z+deep*.49f,width*.6f,1+rng(4),deep*.7f,aDark);
 if(levels>10)B(x,height+.1f,z+deep*.5f,.3f,5,.3f,0xd6b6aa);
 for(int j=0;j<levels;j++){
  float y=j*h;
  int base=0x234161;
  for(int i=0;i<windows;i++){
   int light=rng(6)==0?varied(glow|GLOW,.2f):varied(base|GLASS);
   B(x+(i+.5f-windows*.5f)*w,y+.45f,z-.06f,w*.74f,h*.68f,.13f,light);
  }
  float edge=x+copysignf(-width*.5f-.02f,x);
  for(int i=0;i<int(deep/w);i++)B(edge,y+.43f,z+w*(i+.59f),.1f,h*.63f,w*.72f,rng(8)==0?(glow|GLOW):0x193454);
 }
}
void skyline(int count=35,int minheight=4,int n=13){
 for(int i=0;i<count;i++){
  float z=114+randomf()*51;
  int style[]={0x47527c,0x845263,0x596d81,0xb0a4aa};
  build(at(-205+i*(2390.f/count),z),z,minheight+rng(n),4+rng(4),style[rng(4)]);
 }
}
void cloud(float x,float y,float w,float z=218){
 int c=0xffb99c|GLOW;
 auto m=[&](float u){return u*z/F;};
 for(int i=0;i<12;i++){
  float a=w*randomf(),h=6*(1+rng(4));
  B(at(x+a,z),eye+m(Y-y+3*rng(8)),z,m(randomf()*.44f*w+5),m(h),m(6),varied(c,.035f));
 }
}
void ground(int c=0x746965){
 layer=0;
 B(0,-3.f,66,200,2.84f,126,c);
 for(int k=0;k<65;k++){
  float z=k*1.65f+16;
  B(0,-.31f,z,180,.315f,1.64f,varied(c,.09f));
 }
 layer=1;
}
void tree(float x,float y,float z,float h,int leaves=0x5e893e,bool snow=false){
 float s=h/11;
 int bark=0x553738;
 B(x,y,z,.7*s,h*.8f,.7*s,bark);
 for(int side:{-1,1}){
  B(x+side*.72f*s,y+4.3*s,z,1.45*s,.51*s,.48*s,bark);
  B(x+side*1.6*s,y+4.3*s,z,.5*s,3.35*s,.51*s,bark);
 }
 const float step=.82f*s;
 for(int i=-4;i<=4;i++)for(int j=-3;j<=3;j++)for(int k=-3;k<=3;k++){
  if(sq(i*.254f)+sq(j*.304f)+sq(k*.29f)>.83f+randomf()*.46f)continue;
  if(abs(i)+abs(j)+abs(k)<3)continue;
  int color=varied(leaves|LEAF,.29f);
  if(j<=-1)color=pack(col(color)*.75f)|LEAF;
  const float a=x+(i+.08f)*step,b=y+.71f*h+j*step,d=z+k*step;
  B(a,b,d,step,step,step,color);
  if(snow&&j>=1)B(a,b+.99f*step,d,step+.01f,.27f*step,step,0xf5ecf4);
 }
}
void pine(float x,float z,float h,bool snow=false){
 B(x,0,z,.4f,h,.4f,0x4b392a);
 for(int j=0;j<6;j++){
  float size=h*(.41f-.04*j+.03f*randomf());
  for(int k=0;k<2;k++){
   B(x,h*(.155f+j*.143f),z,k==0?size:size*.69f,h*.14f,k==0?size*.68f:size,varied(LEAF|0x19524c,.26f));
   if(snow)B(x,h*(.274f+j*.143f),z,k==0?size:size*.69f,h*.07f,k==0?size*.68f:size,0xf2e9e0);
  }
 }
}
void railing(float x,float z,int count,float y=0,float gap=2.1f,int c=0x453340){
 for(int i=0;i<=count;i++){
  B(x+gap*i,y,z,.13f,1.25f,.13f,c);
  B(x+gap*i,y+1.23f,z,.19f,.08f,.19f,0xf2bf69);
 }
 for(float k:{.22f,.68f,1.15f})B(x+.5f*gap*count,y+k,z,count*gap+.1f,.058f,.11f,c);
}
void lamp(float x,float z,float h,bool cold=false){
 int pole=0x252a40;
 B(x,0,z,.15f,h,.15f,pole);
 B(x,0,z,.41f,.7f,.41f,pole);
 for(int s:{-1,1}){
  B(x+s*.45f,h-.89f,z,1.02f,.12f,.14f,pole);
  B(x+s*.78f,h-.76f,z,.48f,.73f,.48f,(cold?0xd4fcff:0xffce81)|GLOW);
  B(x+s*.78f,h-.03f,z,.61f,.19f,.61f,pole);
  B(x+s*.78f,h+.16f,z,.35f,.14f,.35f,pole);
  for(int k:{-1,1})B(x+s*.78f+k*.24f,h-.76f,z-.22f,.05f,.73f,.065f,pole);
 }
}
void harbor(){
 // Large-scale water mesh with stepped depth ripples. Reflected blocks are
 // inserted before the foreground span, the near railing then occludes it.
 size_t n=scene[0].size();
 for(size_t k=0;k<n;k++){
  auto b=scene[0][k];if(b.y<-.8f)continue;
  b.y=-b.y-b.h;
  b.c=pack(mix(col(b.c)*.62f,C{46,100,150},.40f))|GLOW;
  scene[0].push_back(b);
 }
 B(0,-142,196,460,142,3,0x924d82|GLOW);
 for(int j=0;j<5200;j++){
  float z=26+randomf()*86;
  float x=at(-220+2410*randomf(),z);
  float p=x/z*F+960;
  int c=fabsf(p-sunU)<65+rng(79)?(rng(3)?0xf19b6d:0xffe09c):(rng(2)?0x445799:0x142453);
  B(x,-.135f,z,randomf()*2.12f+.24f,.123f,.125f,varied(c,.26f)|GLOW);
 }
}
void pavilion(float x,float z,float h,float w,int glass){
 // Glazed exhibition halls with overlapping stepped petals and recessed mullions.
 const int cols=27;
 float s=w/cols;
 B(x,-.2f,z,w+.65f,.7f,7.2f,0x643456);
 for(int i=0;i<cols;i++) {
  float a=(i+.5f)/cols,step=floorf((sqrt(a)*(1.2f-a*.68f))*h*1.63f/.44f)*.44f;
  step=max(1.8f,step+1.5f);
  float u=x+(a-.5f)*w;
  float toward=z-sinf(a*3.14159f)*1.9f;
  B(u,.5f,toward,s+.01f,step,4,0x343461);
  for(int j=0;j<20;j++){
   float y=j*1.11f+.57f;
   if(y+.8f>step+.5f)break;
   float heat=sat((7-y)/5.f);
   int c=heat>.1f&&rng(7)>0?pack(mix(C{137,69,97},C{255,190,81},heat*randomf()+.35f))|GLOW:varied(glass|GLASS,.34f);
   B(u,y,toward-2.06f,s*.91f,.97f,.125f,c);
  }
  if(i%4==0)B(u,.53f,toward-2.3f,s*.34f,step,.4f,0xc2b9bb);
  B(u,step+.49f,toward,s+.05f,.24f,4.32f,0xffd4a6);
  B(u,step+.24f,toward-2.12f,s+.05f,.135f,.1f,0xffc273|GLOW);
 }
}
void flower(float x,float z,int n,int color){
 for(int j=0;j<n;j++) {
  float u=x+randomf()*5,v=z+randomf()*1.5f,h=(cell==0?2.01f:.24f)+.83f*randomf();
  B(u,0,v,.166f,h,.166f,varied(LEAF|0x32582b));
  B(u,h,v,.21f,.22f,.21f,varied(GLOW|color,.24f));
 }
}
void silverLake(){
 terrain();
 for(int j=0;j<6;j++)cloud(-170+randomf()*2110,90+randomf()*193,167);
 for(int i=0;i<8;i++)build(22+8*i,110+rng(10),6+rng(6),5,0x715b63);
 harbor();
 layer=1;
 B(-25,-.64f,60,58,1,16,0x343c4d);
 B(-25,.22f,51.6f,58,.23f,.8f,0xe69442|GLOW);
 for(int i=0;i<6;i++)pavilion(-54+i*9,59+1.12f*abs(i-2),14+1.9f*(i%3),11.6f,0x644c93);
 for(int i=0;i<44;i++)pine(-56+i*1.33f,52.3f,2.8f+randomf()*2.8f);
 for(int i=-54;i<2;i+=2)B(i,.53,51.4,.3,.4,.3,GLOW|0xff8e38);
 layer=2;
 B(0,-.51f,30,86,2.53f,4,0x172e41);
 for(int j=0;j<16;j++)flower(-40+5*j,28.2f,94,j%3==0?0xff877c:j%3==1?0xe0407a:0xad5295);
 railing(-40,27.6f,37,1.37f,2.23f,0x324260);
}
void columns(float x,float z,int n,float step,float h,int color){
 for(int i=0;i<n;i++){
  float u=x+step*i;
  B(u,0,z,.87f,h,.87f,color);
  for(float a:{0.f,h-.87f}) {
   B(u,a,z,1.15f,.87f,1.15f,0xdac7a2);
   B(u,a+.63f,z,1.42f,.20f,1.42f,0x89675b);
  }
  B(u-.32f,.99f,z-.44f,.121f,h-1.93f,.07f,0xffedc3);
 }
}
void hkCourt(){
 skyline(32,9,23);
 ground();
 float z=49,x=at(262,z);
 B(x,0,z+7,31,10,14,0x725343);
 for(int j=-8;j<=8;j++){
  B(x+1.76f*j,1,z-.04f,1.12f,4.21f,.23f,varied(GLOW|0xc59063));
  B(x+1.76f*j,5.96f,z-.04f,1.12f,2.41f,.23f,varied(GLOW|0xffbe75));
 }
 columns(x-12,46.1f,11,2.4f,9.78f,0xd4b28a);
 for(float h:{9.5f,10.2f,11.1f})B(x,h,z+4.37f,29,.34f,16.23f,0xffebc6);
 for(int k=0;k<12;k++)B(x,11.4f+k*.27f,z+1,16-k*1.22f,.28f,9.91f,k%2==0?0x865038:0xd1a573);
 for(int j=0;j<22;j++){
  float sz=sqrtf(1-sq(j/22.f))*6.41f,thick=.34f;
  for(int i=-10;i<=10;i++){
   float r=i/10.5f;
   int c=j%5==0||i%4==0?0xfde096:0x435560;
   B(x+r*sz,12+j*.34f,z+4,sz*.097f,thick,sz*2*sqrtf(1-r*r),c);
  }
 }
 B(x,19.35f,z+4,2.51f,1.67f,2.51f,0xffdfb7);B(x,21,z+4,1.2f,1.2f,1.2f,aDark);
 B(x,22,z+4,.34f,1.23f,.34f,0xf3cd86);
 for(int i=1;i<=4;i++)B(x,.2f*(4-i),45-.56f*i,26,.21f,.57f,0xa79381);
 layer=2;
 railing(-40,38,49);lamp(-12.4,28,7.6);
 for(int i=0;i<7;i++)tree(14+i*6,0,39,8+rng(6));
}
void shop(){
 skyline(27,10,25);
 ground(0x453149);
 for(int i=0;i<10;i++){
  float z=57+(.5f-randomf())*7,x=-60+12.43f*i;
  build(x,z,13,6,0x635674,0xffd49a,2.1f,2.92f,14);
  B(x,0,z-.65f,12,6,1,0x2d1928);
  for(int k=0;k<6;k++){
   B(x+(k-2.5f)*2,0,z-1.23f,1.87f,4,.29f,varied((k%2?0xffc87c:0x8d5354)|GLOW));
   B(x+(k-2.5f)*2,1,z-1.51f,.24f,3,.24f,0x553441);
  }
  B(x,4.4f,z-1.12f,12,.3f,2.51f,0xffde85|GLOW);
  for(int k=0;k<4;k++) {
   int colors[]={0xfb4083,0x3bffde,0x7934ed,0xffac46};
   int c=colors[rng(4)]|GLOW;
   float u=x+2.88f*(k-1.5f),m=z-2-randomf()*2,h=6+rng(8);
   B(u,h,m,1.53f,8,.38f,aDark);
   B(u,h,m+2,.3f,.4f,4.43f,aDark);
   B(u,h+7.61f,m+2,.3f,.4f,4.43f,aDark);
   for(int s:{-1,1})B(u+.68f*s,h,m-.21f,.12f,8,.12f,c);
   for(int j=0;j<5;j++){
    B(u,h+.31f+j*1.58f,m-.21f,.8f,.2f,.1f,c);
    B(u-.32f*(j%2?1:-1),h+.51f+j*1.58f,m-.21f,.16f,.52f,.1f,c);
    B(u,h+1.12f+j*1.58f,m-.21f,.8f,.2f,.1f,c);
   }
  }
 }
 layer=2;
 for(int j=-2;j<=2;j++)lamp(j*14.93f,31.2f,8.8f,true);
 B(0,0,42,100,.16f,3,0x736366);
 railing(-43,41,42);
}
void station(){
 skyline(29,6,8);ground(0x746961);
 float x=at(267,49),z=52;int c=0xccaa86;
 B(x,0,z+5,85,9.2f,10,c);B(x,8.7,z+5,86,.5,11,0xffe488);
 for(int i=-20;i<21;i++){
  float u=x+i*1.97f;
  B(u,0,z,1.41f,7.75f,.16f,0x151c35);
  for(int j=0;j<6;j++){
   B(u,.42f+j*1.21f,z-.093f,1.32f,1.03f,.1f,(rng(3)?0x1a4261|GLASS:0xfba77e|GLOW));
  }
  B(u+.93f,0,z-.41f,.35,8.32,.94,0xbf925d);
 }
 B(x,0,z+2,9.4f,17.4f,15,0xf1d6af);
 B(x,17.4f,z+2,8.54f,.52f,14,c);
 B(x,17.92f,z+2,7.7f,.63f,13,0xffce99);
 B(x,18.55f,z+2,6.82f,.43f,12,0x643338);
 for(int j:{-4,-3,-2,-1,0,1,2,3,4}){
  float u=x+.967f*j;
  B(u,.7,z-5.61,.79,8,.18,0x1d3745);
  for(int k=0;k<6;k++)B(u,.65+k*1.28f,z-5.69f,.7,.15,.13,0xe08257);
  B(u,15,z-5.59,.79,1.87,.14,0x392e34);
 }
 // A fully stepped clock with a brass bezel and two hands.
 for(int a=-9;a<=9;a++)for(int b=-9;b<=9;b++){
  int d=a*a+b*b;
  if(d<=89){
   int c=d>67?(d>79?0x213343:0x9c6140):(abs(a*b)<4&&d>35?0x262947:GLOW|0xffde87);
   B(x+a*.24,11.75f+b*.24,z-5.61f,.245,.245,.24,c);
  }
 }
 for(int i=0;i<6;i++)B(x+i*.183f,11.82f+i*.12f,z-5.83f,.27,.23,.2,aDark);
 for(int i=0;i<8;i++)B(x-i*.165f,11.82f+i*.18f,z-5.87f,.21,.26,.21,aDark);
 B(x,4.45f,z-6.1f,58,.36f,3.81f,0x725e51);
 B(x,4.34f,z-8.05f,58,.12f,.26f,GLOW|0xffde72);
 for(int i=-7;i<8;i++)B(x+i*3.7f,0,z-7.5f,.26f,4.48f,.36f,0x322731);
 layer=2;railing(-43,34,43);lamp(-24.5f,31,6.53f);
 for(int k:{5,16,35})tree(k,0,43,8+rng(4));
}
void studio(){
 skyline(20,3,5);ground(0xe3e6e5);
 float x=at(251,45),z=51;
 B(x,0,z+8,66,10.8,16,0xddd1bc);
 B(x,8.73,z+5,67,.62,12,0xae9186);
 for(int i=-13;i<=13;i++){
  B(x+i*2.41,2.13,z-.2,1.64,5.09,.45,0x5c4246);
  B(x+i*2.41,4.2,z-.41,1.56,2.74,.22,0xa07d64|GLASS);
 }
 columns(x-10,z-3,9,2.5,10,0xead8c3);
 B(x,9.86,z,23,4.8,9,0xc7a083);
 B(x,14.5,z,23.84,.71,10.86,0x9e7167);
 B(x,15.21,z,24.35,.46,11.23,0xf6ebec);
 B(x,10.22,z,22.62,.53,11.2,0x87604b);
 for(int k=0;k<6;k++)B(x,.2f*k,z-5.24f+.315*k,22,.24,1.72,0xf3ede7);
 // Vintage film camera sculpted into the frieze.
 B(x-1.04,11.16,z-4.66,3.2,1.71,.48,0x654137);
 for(int i=0;i<4;i++)B(x+.56f+i*.36f,11.74f-.24f*i,z-4.66,.37,.46+.456*i,.48,0x603635);
 for(int i=0;i<2;i++)for(int j=-4;j<=4;j++){
  float ht=sqrtf(21.f-j*j)*.143f;
  B(x-1.8+i*1.57+j*.15f,13.51f-ht,z-4.77f,.15f,ht*2,.48f,0x603d35);
  if(j<3&&j>-3)B(x-1.8+i*1.57+j*.15f,13.22f,z-5,.152f,.54f,.13f,0xe8b687);
 }
 layer=2;tree(-26,0,35,11.6f,0x404361,true);pine(-23,35,6,true);tree(-7,0,40,12,0x567482,true);
 for(int j=0;j<10;j++)tree(2+j*4.91f,0,41.5f,9+rng(8),0x245453,true);
 lamp(-19,36,6);
}
void jiufeng(){
 terrain();
 for(int i=0;i<8;i++)build(34+i*11,121+rng(13),9+rng(9),6,0x537e8d);
 for(int i=-60;i<60;i++){
  float z=96,x=i*1.77;
  float h=floorf(13+5*sinf(i*.13f)+2*sin(i*.17f)+1.92f*noise(i,3));
  B(x,-2,z,1.79,h+2,6.1f,varied(0x234b34));
  pine(x,z,h+5+rng(8));
 }
 for(int j=0;j<9;j++)cloud(-66+randomf()*2079,94+randomf()*222,242);
 layer=1;
 B(0,-4,78.f,135,4,63,0x173622);
 for(int i=0;i<29;i++){
  float x=4.69f*(i-14),z=58+randomf()*16,h=10+3*randomf();
  tree(x,0,z,h,rng(2)?0x559337:0x457b34);
 }
 layer=2;
 for(int i=-11;i<12;i++)tree(3.31f*i,0,33.3f+randomf()*6,4.5+randomf()*2.9f,rng(2)?0x648c2d:0x286536);
}
void autumn(){
 skyline(22,5,10);ground(0x565551);
 for(int k=-2;k<3;k++) {
  float x=k*24.4,z=47;
  B(x,0,z+7,24,6.1,14,0x90462e);
  for(int i=-6;i<6;i++){
   for(int j=0;j<13;j++)if(rng(3)==0)B(x+i*2+.99,j*.453,z-.04,1.98,.42,.12,varied(0x9b4c31,.28f));
   B(x+i*2+.95f,1.2,z-.2,1.4,3.1,.33,0xd4996d);
   B(x+i*2+.95f,1.42,z-.37,1.15,2.68,.13,rng(3)?0x334757|GLASS:0xffc68b|GLOW);
   B(x+i*2+.95f,3.35,z-.46,1.21,.088,.09,0x452a26);
   B(x+i*2+.95f,1.42,z-.46,.084,2.78,.09,0x452a26);
  }
  for(int i=0;i<7;i++)B(x,5.77f+i*.42f,z+6,24.4,.44,14.2f-i*2,0x373746);
 }
 for(int i=-5;i<=5;i++){
  float x=i*9.4+4.54f;
  tree(x,0,36.7+randomf()*4,14+randomf()*2,rng(2)?0xe78815:0xebac18);
 }
 layer=2;
 for(int i=-5;i<=5;i++)tree(i*8+3.9f,0,29.6f,11.6f+randomf()*2,rng(2)?0xfabc1d:0xb14612);
 lamp(-16.3f,27.3f,6.2f);
 for(int i=0;i<1000;i++){
  B(randomf()*55-27,.06,26+randomf()*8,.19,.03,.2,varied(0xd99126));
 }
}
void airfield(){
 terrain();sunU=373;
 for(int j=0;j<9;j++)cloud(-184+randomf()*1909,83+randomf()*200,250);
 ground(0x62616d);
 for(int k=-2;k<3;k++){
  float x=k*25.71f,z=61;
  B(x,0,z+7,25,8.8,14,0xbabac2);
  for(int step=0;step<6;step++)B(x,8.8+.43f*step,z+7,25.5f-step*3.92f,.44,15,0x687081);
  B(x,0,z-.1f,20,7,.4,0x332947);
  for(int i=-7;i<7;i++)for(int j=0;j<5;j++){
   int c=rng(4)?varied(0xf69030,.19f)|GLOW:0xd77347;
   B(x+(i+.5f)*1.37f,.23f+1.32f*j,z-.33f,1.26f,1.22f,.14f,c);
  }
 }
 float x=at(213,55);
 B(x,0,55,2.35,16,2.35,0xcdab94);
 for(int a=0;a<3;a++)B(x,15.16f+.55f*a,55,3.65f+1.2f*a,.58f,3.6f+1.2f*a,0x765d57);
 B(x,16.9f,55,6.5f,2.2f,6.5f,0x296688|GLASS);
 B(x,19.1f,55,7,.53f,7,0x303950);
 B(x,19.02f,55,7.19f,.12f,7.19f,GLOW|0xff9155);
 B(x,19.62f,55,.21,3.81,.21,0x15182c);
 for(int i=-3;i<=3;i++)B(x+i,16.88f,51.62f,.17f,2.44f,.21f,0x24293c);
 layer=2;
 for(int i=-24;i<=24;i++){B(i*1.68,0,36,.127,.28,.127,0x273457);B(i*1.68,.28,36,.155,.19,.155,GLOW|0x4bcaff);}
}
void bridge(){
 sunU=434;sunV=214;
 skyline(26,5,9);
 const float z=109;float x=at(210,z);
 B(0,10,z,270,2,7,0xb38474);
 B(0,11.82,z-3.5,270,.42,.34,0xffc764|GLOW);
 for(int i=-8;i<9;i++)B(x+i*14,0,z,1.72,10,4,0x59414b);
 for(float s:{0.f,85.f}){
  for(int i:{-1,1})B(x+s+i*4.8,0,z,2.15f,39,6,0xcca895);
  for(float h:{18.f,30.f,36.f})B(x+s,h,z,9.62f,2.1f,5.29f,0xba7c68);
  for(int i=-60;i<=60;i++){
   float y=16+21.5f*sq(1-fabs(i/60.f));
   B(x+s+i*.706f,y,z-3.5,.77f,.63f,.28f,0xffbe8c|GLOW);
   if(i%4==0)B(x+s+i*.706f,12,z-3.5,.147f,y-12,.32f,0xffceb1|GLOW);
  }
 }
 harbor();
 layer=1;
 for(int i=-5;i<7;i++){
  float x=i*13+2.21f;
  B(x,0,62,1.4f,.91f,1.4f,0x122a3a);B(x,.91f,62,1.4f,.24f,1.4f,0xff8624|GLOW);
 }
 layer=2;railing(-31,32,32);
}
void field(){
 terrain(true);
 for(int j=0;j<4;j++)cloud(-157+randomf()*1607,114+randomf()*113,121);
 ground(0xb8ae39);
 for(int j=-2;j<=2;j++){
  float x=j*24-4,z=58+rng(4);
  B(x,.12f,z+6,16,6,12,0xffedbe);
  for(int i=-3;i<=3;i++){
   B(x+i*2,0,z-.14,1.25,4,.41,0x432d34);
   for(int k=0;k<3;k++)B(x+i*2+(k-1)*.39f,1.33f,z-.38f,.27f,2.21f,.12f,0x9b6443);
  }
  for(int i=0;i<7;i++)B(x,5.81f+i*.58f,z+6,18,.61,14-i*1.84f,0x333046);
  for(int s:{-1,1})for(int i=-2;i<2;i++)B(x+s*(8.73f-.12f*i),6+1.2f*i,z+6,.84f,.92,14,0xc8bd99);
  tree(x+9,0,z+3,12,0x738a3a);
 }
 for(int i=0;i<24;i++)flower(i*4.96f-59,52,110,0xffdc0e);
 for(int i=0;i<21;i++)flower(i*4.96f-55,45,84,0xfcb616);
 layer=2;
 tree(-21.95f,0,31,12.67f,0xf2a194);
 for(int i=0;i<16;i++)flower(i*4.85f-40,33,91,0xffca19);
}
void platform(){
 eye=2.31f;Y=492;
 B(0,-.4f,22,64,.48f,32,0x897a7a);
 B(0,6.21f,22,64,.4f,32,0x554438);
 B(0,0,26,64,6.4,1.3,0x533720);
 for(int i=-22;i<23;i++)for(int j=0;j<8;j++)B(i*1.43f,.75f*j,25.23,1.412,.73,.23,varied(0xddb885,.049f));
 B(0,.41f,25,64,.18f,.24f,0xbb342b);
 B(0,4.41f,25,64,.27f,.24f,0xbb342b);
 for(int j=0;j<55;j++) {
  float z=9.3f+j*.29f;
  B(0,5.83f,z,63,.42f,.23f,j%11==0?0xffe8a1|GLOW:0x775743);
 }
 layer=1;
 for(int i=-5;i<=5;i++){
  float x=i*5.41f+1.8f;
  for(int j=0;j<4;j++){
   float d=sqrtf(1-sq((j+.5f)/4.f));
   for(int k:{-1,1})B(x+k*(j+.5f)*.19f,0,16.5,.19f,6.15f,d*1.5f,0xd32a1b);
  }
  for(float y:{.18f,.61f,4.77f,5.21f})B(x,y,16.5f,1.65f,.14f,1.63f,0xfcbe49|GLOW);
  B(x,0,16.5f,1.79f,.45f,1.79f,0x403530);B(x,.08f,16.5f,2.42f,.05f,2.35f,0x493738);B(x,.14f,16.5f,2.14f,.03f,2.21f,0x241831);
  B(x,5.35f,16.5f,1.95f,.46f,1.95f,0x8d4c2c);
  for(float y:{.7f,4.33f})for(int j=-3;j<=3;j++)B(x+j*.185f,y+.045f*(j&1),15.7,.144f,.16f,.096f,0xffcb72|GLOW);
  for(int j=-2;j<=2;j++)B(x+j*.31f,5.28f,15.34,.28f,.21f,.12f,0xffcd81|GLOW);
  B(x+1.4f,5.42f,12.43f,2.41f,.15f,.55f,0xffe7ae|GLOW);
  B(x+1.4f,5.56f,12.43f,2.82f,.13f,.65f,0x803035);

 }
 layer=2;
 for(int j=-40;j<=40;j++)B(j*.38f,.08f,12,.358f,.073f,.51f,0xf8c06c|GLOW);
 B(0,.05f,11.22f,49,.18f,.39f,0x5f514f);
 B(0,4.56f,13.54f,49,.32f,.42f,0x975337);
 B(0,4.44f,13.54f,49,.12f,.42f,0xffeaaf|GLOW);
}
void tower(){
 skyline(22,4,6);
 sunU=475;sunV=259;const float z=125,x=at(323,z);
 for(int j=0;j<89;j++){
  float t=j/88.f;
  float w=1.1f+8*sq(t-.59f),y=j*.43f;
  int c=t<.24?0xf05b85:t<.56?0xe856bb:t<.8?0x784de5:0x5bebff;
  B(x,y,z,w*1.85f,.437f,w*1.85f,c|GLOW);
  for(int i=0;i<9;i++){
   float th=t*4.16f+i*6.2832f/9;
   B(x+w*cosf(th),y,z+w*sinf(th),.24f,.45f,.23f,0xffd4fd|GLOW);
  }
 }
 B(x,37.89f,z,1.18,4.33,1.18,0xd7634b);
 B(x,42,z,.51,3.12,.51,0xffdcb8|GLOW);
 for(int i=-20;i<=18;i++){
  B(i*6,0,86,6,.87f,3,0x254577);
  B(i*6,.87,84.3,6,.26,.26,0xffa43a|GLOW);
 }
 harbor();layer=1;
 railing(-46,58,45);
 for(int i=0;i<21;i++)B(-42+i*4,1.1f,58,.17f,.25f,.17f,0xffcf90|GLOW);
 layer=2;
 B(0,-.5f,38.4f,95,2.42f,3.4f,0x282d41); B(0,1.84f,36.56f,95,.13f,.23f,0xef9444|GLOW);
 for(int i=-6;i<=6;i++)tree(i*6.4f,1.84f,38.5f,4.28f,0xb32b52);
}
#define COMPLETE
#include "main.h"
