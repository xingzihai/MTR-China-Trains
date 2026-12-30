// The station art lightbox, entirely 3D. Camera and directional depth pass share a cuboid rasterizer.
// Coordinates are in building blocks, +Y up. Each station keeps a continuous 24-frame camera arc.
#include <cmath>
#include <algorithm>
#include <vector>
#include <random>
#include <cstdint>
using namespace std;
namespace {
struct V {
 float x=0,y=0,z=0;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(float b)const{return{x*b,y*b,z*b};}
};
V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V unit(V a){return a*(1.f/sqrt(dot(a,a)));}
V rgb(unsigned c){return {float((c>>16)&255),float((c>>8)&255),float(c&255)};}
using C=unsigned;
C pack(V c){return clamp(int(c.x),0,255)*65536+clamp(int(c.y),0,255)*256+clamp(int(c.z),0,255)+0xff000000u;}
C shade(C c,float x){return pack(rgb(c)*x);}
struct Cell{V o,e; C c; float hot;};
vector<Cell> grid;
minstd_rand rng;
float R(){return rng()*(1.f/2147483647.f);}
C choice(C a,C b){return R()<.5?a:b;}
void cube(float x,float y,float z,float sx,float sy,float sz,C c,float light=0){
 if(min({sx,sy,sz})<=.001)return;
 grid.push_back({{x,y+sy*.5f,z},{sx*.5f,sy*.5f,sz*.5f},c,light});
}
constexpr C paper=0xf9e5c6,gold=0xf9ab48,pine=0x244949,ivory=0xfff4d8,red=0xc33827,brick=0x843626,
 stone=0xafa7a2,slate=0x273953,roof=0x324863,glass=0x345e88,iron=0x47526e,copper=0xb96932,amber=0xffcf70;
void strip(float x,float y,float z,float w,float d,C c=amber){cube(x,y,z,w,.34,d,c,.86);}
void lamp(float x,float y,float z,float h=4){
 cube(x,y,z,.24,h,.24,slate);
 cube(x,y+h-.8,z,.74,1.2,.74,0xffdc98,1.1);
 cube(x,y+h+.4,z,1.02,.29,1.02,roof);
}
void tree(float x,float y,float z,float h,float warm=0){
 C a=R()<warm?choice(0xdf8f28,0xbd442c):choice(0x417648,0x23644f);
 cube(x,y,z,.78,h*.82,.78,0x6a392c);
 for(int i=0;i<9;i++){
  float sz=round(h*(.24+R()*.25));
  cube(x+round((R()-.5)*h*.53),y+h*(.27+.4*R()),z+round((R()-.5)*h*.50),
   sz,sz*(.76+.33*R()),sz,shade(a,.72+.6*R()));
 }
}
void shrub(float x,float y,float z,float w,float d,int n,float warm,float h=6){
 for(int i=0;i<n;i++)tree(x+(R()-.5)*w,y,z+(R()-.5)*d,h*(.65+.55*R()),warm);
}
void highrise(float x,float y,float z,float w,float h,float d,bool far=false){
 C c=choice(0x577799,0x4d5374);
 cube(x,y,z,w,h,d,c);cube(x,y+h,z,w*.66,.84,d*.8,iron);
 float f=z+d*.5;
 float ws=far?2.7:1.75,hs=far?2.:1.55;
 for(float a=ws*.5;a<w;a+=ws){
  for(float b=1;b<h-.5;b+=hs){
   bool on=R()>.51;
   cube(x-w*.5+a,y+b,f,ws*.64,hs*.54,.21,on?choice(0xffc782,0x95e5ff):0x253953,on?.85:0);
  }
 }
 for(float b=1;b<h-.5;b+=hs)
  cube(x+w/2,y+b,z,.18,hs*.49,d*.77,R()>.54?glass:0x39668a,.27);
 if(R()>.5)strip(x,y+h-.4,z,w+.36,d+.36,choice(0xff8864,0xc7f6f6));
}
void boat(float x,float z,float h){
 for(int i=0;i<4;i++)cube(x,.3f*i,z,4+i*.8,.3,1+i*.22,choice(0x994431,0x863023));
 for(int k=0;k<h;k++){
  float w=(h-k)*.39;
  cube(x-w*.5,1.28f+k,z,w,1,.28,paper,.12);
 }
 cube(x+.15,1,z,.26,h+1,.3,slate);
}
void platform(float x,float y,float z,float w,float d,C c){
 cube(x,-1,z,w,y+1,d,c);
 cube(x,y-.47,z,w+.52,.47,d+.45,shade(c,1.22));
 for(float a=x-w*.5+1;a<x+w*.5;a+=4)
  cube(a,y-1,z+d*.5,.88,.27,.27,amber,1);
}
void dome(float x,float y,float z,float r,C c){
 for(int k=-int(r);k<=int(r);k++){
  int n=int(sqrtf(max(0.f,r*r-k*k)));
  for(int j=-n;j<=n;j++){
   float a=2*sqrtf(max(0.f,r*r-k*k-j*j));
   cube(x+j,y+k,z,1,1,max(.96f,round(a)),c);
  }
 }
}
void chineseRoof(float x,float y,float z,float w,float d,C c,float h=3){
 // Beam, soffit, glazed ceramic tiers and rising corner tiles
 cube(x,y-.8,z,w-.2,.76,d-.2,brick);
 strip(x,y-.25,z,w+.4,d+.4);
 for(int j=0;j<h;j++){
  float f=1.-j/h*.69;
  cube(x,y+j,z,w*f,1,d*f,c);
  cube(x,y+j+.86,z,w*f,.16,d*f,shade(c,1.35));
 }
 for(int u:{-1,1})for(int v:{-1,1})
  for(int j=0;j<3;j++){
   float a=x+u*(w*.5+j*.72-1),b=z+v*(d*.5+j*.40-1);
   cube(a,y+j*.64-.5,b,1.7,1.0,1.63,c);
   cube(a,y+j*.64-.65,b,1.74,.25,1.66,gold,.65);
  }
}
void hall(float x,float y,float z,float w,float d,float h,C c){
 cube(x,y,z,w,h,d,c);
 for(float a=-w*.5+1;a<=w*.5;a+=2.3){
  cube(x+a,y+.76,z+d/2,1.43,h*.67,.26,choice(0xffb642,0xffd27e),.83);
  cube(x+a-.9,y,z+d/2+.31,.4,h,.54,red);
 }
 for(int s:{-1,1})for(float a=-d*.5+1;a<d*.5;a+=2.4)
  cube(x+s*w/2,y+.9,z+a,.4,h*.65,1.48,gold,.4);
 for(float a=-w*.5;a<=w*.5;a+=2)
  cube(x+a,y-.5,z+d/2+.8,.35,1.32,.31,paper);
 cube(x,y+.6,z+d/2+.8,w,.35,.34,paper);
}
void pagoda(float x,float y,float z,int floors,float w,float hs,C tile,C body){
 float h=hs*floors;
 for(int i=0;i<floors;i++){
  float yy=y+i*hs,ww=w*(1-.39*i/floors);
  hall(x,yy,z,ww,ww*.8,hs-1,body);
  chineseRoof(x,yy+hs-1.75,z,ww+3.5,ww*.8+3.5,tile,hs>5?3:2);
 }
 cube(x,y+h,z,.62,4,.62,gold);cube(x,y+h+2,z,1.44,1.3,1.44,gold,.7);
}
void clockface(float x,float y,float z,float r){
 cube(x,y-r*1.22,z,r*2.44,r*2.44,.38,0x523829);
 for(int i=-5;i<=5;i++){
  cube(x,y+i*r*.18-.13,z+.35,2*r*sqrtf(1.-i*i*.032),r*.202,.41,ivory,1);
 }
 cube(x,y,z+.66,.38,r*.82,.3,slate);
 cube(x+r*.31,y-.32,z+.66,r*.62,.38,.3,slate);
}
void bank(float x,float y,float z,float w,float h,float d){
 C c=0xc5a889;
 cube(x,y,z,w,h,d,c);cube(x,y+h,z,w+1.3,.78,d+1,c);
 strip(x,y+h-.2,z,w+1.3,d+1.1);
 float f=z+d*.5;
 for(float a=-w*.5+1.7;a<w*.5;a+=4.4){
  for(float b=.9;b<h-1;b+=5.2){
   cube(x+a,y+b,f,2.4,3.8,.4,slate);
   cube(x+a,y+b+.32,f+.3,1.75,3.2,.26,choice(0xffcb67,0x74a1be),.75);
   cube(x+a,y+b+.21,f+.42,.23,3.46,.24,iron);
  }
  cube(x+a-1.92,y,f+.45,.98,h,1.04,paper);
  cube(x+a-1.92,y+h-1,f+.45,1.72,1,1.62,paper);
  cube(x+a-1.92,y,f+.45,1.58,.86,1.65,stone);
 }
 for(float a=2;a<d-1;a+=3.8)cube(x+w*.5,y+1,z+a-d*.5,.3,h*.77,1.9,0x44627d);
 for(float a=0;a<h;a+=5.2)cube(x,y+a,z,w+1,.49,d+2.16,c);
}
void slowBridge(float x,float z,float w,int arches,C c,float rise){
 int n=int(w);
 for(int a=0;a<n;a++){
  float b=fmodf((a+.5)/w*arches,1)*2-1;
  float base=floor(sqrtf(max(0.f,1-b*b))*rise);
  float q=x+a+.5-w*.5;
  float h=rise+1.58+floor(sin((a+.5)*M_PI/w)*2);
  cube(q,base-.6,z,1,h-base+.6,5,c);
  cube(q,base,z+2.56,1,.37,.28,amber,.81);
  for(int s:{-1,1}){
   if(!(a%3))cube(q,h,z+s*2,.43,1.55,.6,c);
   cube(q,h+.9,z+s*2,1,.39,.49,c);
  }
  if(!(a%16))lamp(q,h,z-1,3);
 }
}
void lane(float x,float y,float z,int n){
 for(int i=0;i<n;i++){
  float h=5.+int(R()*4);
  float X=x+i*11;
  hall(X,y,z,10.93,8,h,paper);
  chineseRoof(X,y+h-.5,z,11,10,roof);
  if(i%2)lamp(X-5,y,z+6);
 }
}
void mountain(float x,float z,float w,float h,C c){
 for(int i=0;i<w;i+=3){
  float q=(i-w*.5)/(w*.5),a=round((h+R()*2)*expf(-q*q*3));
  cube(x+i-w*.5,0,z+round(1.8*R()),3,a,7,shade(c,.9+.13*R()));
 }
}
bool paved(int j){return j==2||j==3||j==6||j==9||j==11||j==12||j==15;}
bool land;
void landmarks(int city){
 land=paved(city);
 if(land){
  cube(0,-1.6,4,211,1.6,116,0x706466);
  for(int z=0;z<10;z++){
   for(int i=-19;i<20;i++)
    cube(i*4.1,0,25+z*4,4.02,.19,3.9,shade(0x877e89,.83+.26*R()));
   if(z==4||z==8)strip(0,.14,25+z*4,169,.19,amber);
  }
  for(int i=-8;i<9;i++)lamp(i*9.5,.1,39,6.6);
 }
 if(city==0){
  platform(0,3,0,52,17,stone);strip(0,3,0,19,12);
  for(int i=0;i<23;i++){
   float t=i/22.f,r=(9.5+5.8*sin(t*6-1.24))*(1-t*t*t*t*.86);
   float xx=round(3*sin(t*6)),zz=round(4*cos(t*6));
   for(int k=int(-r);k<=r;k++){
    float b=float(k)/r;
    cube(xx+k,3.5+i*1.47+round(b*cos(t*5)*2)*.6,zz,1,1.76,1+2*round(r*.64*sqrt(1-b*b)),choice(0xfc301e,0xea3024),.23);
   }
  }
  boat(34,7,12);boat(46,1,8);boat(-34,-15,17);shrub(18,3,0,9,8,7,.19);
 } else if(city==1){
  slowBridge(-6,-31,192,8,0x968d82,8);
  for(int j=0;j<17;j++){
   float z=j*3-23;
   float w=round(27+15*cos(j*.19)+4*cos(j*.81));
   float x=round(10*sin(j*.23)-4);
   platform(x,2,z,w,3,0x9b9765);shrub(x,2,z,w-4,2.5,6,.29,7.5);
  }
  pagoda(0,1,2,2,11,6,roof,red);boat(33,22,9);boat(-36,10,11);
 } else if(city==2){
  platform(0,2.5,0,118,54,stone);
  for(float x:{-7.5f,7.5f}){
   cube(x,2,0,12.4,30,11,0xac6642);
   for(int j=0;j<10;j++){
    float y=3+j*2.67;
    for(int u=-4;u<=4;u+=2)cube(x+u,y,5.6,1.2,1.5,.32,0xfaa436,.85);
    cube(x,y+1.65,0,13.6,.55,13.5,slate);
    strip(x,y+1.55,0,13.8,13.7);
   }
   cube(x,29,0,10,6,10,0xbe7448);clockface(x,32,5.3,2.95);
   chineseRoof(x,35,0,13.5,13.5,roof);cube(x,37,0,.36,3,.36,gold);cube(x,39,0,1.6,1.6,1.6,red,.66);
  }
  for(int s:{-1,1})shrub(37*s,2.5,8,25,18,16,.4,9);
 } else if(city==3||city==12){
  platform(0,2,0,132,60,stone);
  if(city==3){
   for(int s:{1,-1})for(int j=0;j<5;j++)
    bank((26+14*j)*s,2,j*5-9,14,17+R()*10,14);
   bank(0,2,0,32,20,18);bank(0,22,0,13,8,12);
   dome(0,30,0,6,0xbb7241);clockface(0,26,6,3.25);
   cube(0,35,0,2,3,2,iron);cube(0,36,0,.5,4,.5,iron);
  }else{
   bank(0,2,-6,68,17,17);bank(0,2,1,33,19,15);bank(0,21,2,10,9,12);
   cube(0,30,2,9,3,9,slate);dome(0,32,2,3,0x5f696c);
   clockface(0,25,8,3.4);cube(0,35,2,.3,4,.3,iron);
  }
  for(int i=-46;i<=46;i+=6)lamp(i,2,11,6);
  for(int k=0;k<64;k++){
   float x=k*1.5-48;
   cube(x,2.12,21-x*x*.004,1.5,.19,.52,k%5!=0?gold:red,.87);
  }
  for(int s:{-1,1})shrub(35*s,2,15,21,11,12,.1,8.2);
 } else if(city==4){
  platform(0,2,0,42,18,stone);
  for(int i=0;i<4;i++)cube(0,2+i,0,19-2*i,1,10-i,slate);
  for(int i=0;i<28;i++){
   float f=i/28.f;
   float x=round(sin(6.1*f)*4.);
   cube(x,5+i,0,3+round(3*sin(f*3)),1,4,choice(gold,copper),.24);
   if(i>8)for(int s:{-1,1}){
    float w=2+floor(5*sin(f*3));
    for(int b=0;b<3;b++)cube(round((i-8)*.86*s)+s*(4+b*2),2+i*.91-2*b+floor(f*f*5),b-1,w,1.4,2,choice(0xd68836,0xedb654),.26);
   }
  }
  cube(0,32,0,7,2,4,gold);cube(5,32,0,4,.8,1,copper);
  shrub(-31,0,-10,19,10,12,.41,11);boat(31,3,8);
 } else if(city==5||city==14){
  for(int i=-3;i<=3;i++)mountain(i*42,-35-R()*8,80,9+R()*12,choice(0x497468,0x386461));
  if(city==5){
   for(int j=0;j<16;j++){
    float x=round(4+sin(j*.41)*10),z=j*3.-19;
    for(int s:{-1,1}){cube(x+4*s,0,z,1,4,1,copper);cube(x+4*s,4,z,1,1,1,gold,.89);}
    cube(x,1.5,z,12,1.2,3.15,copper);
   }
   platform(36,1,-5,48,37,0x354839);shrub(36,1,-4,52,37,78,.14,12);
   platform(-34,1,-9,49,36,0x48573a);shrub(-34,1,-8,48,31,58,.23,11);
   pagoda(-3,0,-21,2,9,5,roof,brick);
  } else{
   slowBridge(-16,5,62,1,paper,7);
   pagoda(10,8,-33,5,8,4.65,gold,brick);
   for(int z:{-22,-16})shrub(4,0,z,99,6,45,.14,8);
   boat(24,13,10);
   for(int s:{-1,1})for(int i=0;i<36;i++){
    float x=42*s+(R()-.5)*15;
    cube(x,5+R()*10,16,.7+R(),11+R()*6,1,choice(0x4e932f,0x346b3d));
   }
  }
 } else if(city==6){
  platform(0,2,0,87,25,0x5e7b57);
  for(int i=0;i<37;i++){
   float u=i/37.f,q=round(12*pow(1-u,2))+.75;
   for(int s:{1,-1})for(int p:{1,-1}){
    cube(s*q,i+2,p*q*.68,2.1,1.05,1.9,gold,.24);
    cube(s*q,i+2,p*q*.68+.98,.6,.77,.21,ivory,.95);
   }
   if(i>7&&i%2==1)cube(0,i+2,0,q*2,.58,q*1.44,copper);
   if(i==8||i==16||i==34)cube(0,i+2,0,2*q+6,1.54,q*1.36+5,amber,.74);
  }
  cube(0,37,0,.59,4,.65,ivory,.84);
  for(int s:{1,-1})shrub(s*33,2,4,27,10,22,.15,7);
 } else if(city==7||city==8||city==10){
  float base=city==8?8:3;
  for(int i=0;i<base;i++)cube(0,i,0,78-5*i,1,25-i,city==8?0x47602b:stone);
  for(int s:{1,-1})shrub(s*27,base*.84,0,26,12,35,city==8?.88:.22,10);
  int n=city==8?7:5;
  pagoda(0,base,0,n,city==8?9:16,city==8?3.86:6.3,city==7?0xe1a139:roof,city==10?0xe4d0a0:brick);
  if(city==10){for(int s:{1,-1})lane(s*40-22,1,14,5);slowBridge(0,16,32,1,stone,4);}
 } else if(city==9||city==11){
  platform(0,2,0,122,59,stone);
  if(city==9){
   hall(0,2,0,65,15,15,stone);chineseRoof(0,16,0,70,19,roof,7);
   for(int i=-35;i<=35;i++) {
    float h=3+round(4*pow(sin(i*.175),6));
    cube(i,19,0,1,h+3,2.11,choice(0xadb59e,slate));
    for(int m=0;m<4;m++)cube(i,23+m,1.2,1,1,.63,choice(amber,choice(0x2f8787,0xcf573a)),.22);
   }
   for(int s:{-1,1}){
    cube(s*30,2,0,6,23,14,paper);cube(31*s,24,0,4,4,14,slate);
    for(int i=0;i<7;i++)cube(s*(20+2*i),23+i,0,3,2,3,0x417770);
   }
   cube(0,2,8,11,11,2,brick);
   for(int x=-20;x<=20;x+=10)if(x)dome(x,12,10,2,0xe7380a);
  }else{
   slowBridge(0,0,32,1,stone,9);
   hall(0,11,0,26,15,8,red);chineseRoof(0,19,0,30,18,gold);
   hall(0,22,0,19,13,7,red);chineseRoof(0,28,0,23,18,gold,5);
  }
  for(int s:{-1,1}){
   if(city==11)lane(35*s-11,2,9,4);
   for(int i=0;i<5;i++){
    float x=s*(24+5*i),z=i*5+9;
    lamp(x,2,z,12);dome(x,11,z,1.7,0xe7290f);strip(x,9,z,1,1);
   }
  }
 } else if(city==13){
  platform(0,2,0,99,10,iron);
  for(int k:{-1,0,1})cube(-10+k*1.4,2,0,.9,29,1,stone);
  for(int i=0;i<10;i++)for(int k:{-1,1})cube(-10+k*(8-i*.76),2+i,0,1.7,1.5,1,stone);
  dome(-10,13,0,5.3,0xe73561);dome(-10,27,0,3.71,0xe73561);
  cube(-10,28,0,1,11,1,ivory);cube(-10,36,0,.54,6,.5,red,.55);
  highrise(6,2,0,8,23,7);
  for(int j:{-1,1})cube(6+j*3.45,24,0,1.27,6,5,0x65c0ea,.34);
  strip(6,30,0,8.55,5.5,0x57dbfa);
  for(int i=0;i<9;i++)highrise(19+(i/3)*.54,2+4*i,0,10-.56*i,4,7);
  highrise(33,2,0,7,18,6);
 } else {
  for(int i=-4;i<6;i++)highrise(i*11,0,-23,10,22+R()*16,12);
  platform(0,3,0,88,31,iron);
  for(int i=0;i<9;i++)cube(-i*.92,3+i,0,44+i*2,1,14+i*.36,i==0?red:paper);
  for(int j=0;j<3;j++){
   float w=47-j*4,yy=12+j*3.5;
   cube(-4+j*3,yy,0,w,3.5,14,ivory);
   cube(-4+j*3,yy+.7,0,w,1.72,14.5,glass);
   for(float k=1;k<w;k+=2)cube(-4+j*3-w*.5+k,yy+.7,7.5,.24,1.88,.35,paper);
   strip(-4+j*3,yy+3.1,0,w+.76,15.6,amber);
  }
  for(float a:{1.f,10.f}){
   cube(a,22,0,5,5,5,red);cube(a,27,0,5,1.75,5,slate);
  }
  cube(-15,19,0,.65,10,.65,stone);cube(-15,27,0,4,.43,.43,paper);
  shrub(-38,3,9,14,3,14,.2);
 }
}
struct Lens{
 V X,Y,Z;
 float cx,cy,s;
 int w,h;
 vector<float> dep;vector<C> col;
 Lens(int width,int height,V dir,float x,float y,float scale,bool color):cx(x),cy(y),s(scale),w(width),h(height),dep(w*h,-10000),col(color?w*h:0){
  Z=unit(dir);X=unit(cross({0,1,0},Z));Y=cross(X,Z);
 }
 V at(V v){return{dot(v,X)*s+cx,dot(v,Y)*s+cy,dot(v,Z)};}
 V delta(V v){return{dot(v,X)*s,dot(v,Y)*s,dot(v,Z)};}
};
void paint(Lens &cam,Lens *shadow=nullptr){
 for(auto &b:grid){
  const V centre=cam.at(b.o);
  V axis[3]={{cam.Z.x>0?b.e.x:-b.e.x,0,0},{0,b.e.y,0},{0,0,b.e.z}};
  for(int i=0;i<3;i++){
   V a=axis[(i+1)%3],d=axis[(i+2)%3],offset=axis[i]-a-d;
   V p=centre+cam.delta(offset),u=cam.delta(a*2),v=cam.delta(d*2);
   float det=u.x*v.y-u.y*v.x;
   if(abs(det)<.00001)continue;
   int x1=max(0,int(p.x+min(0.f,u.x)+min(0.f,v.x))),
    x2=min(cam.w,int(p.x+max(0.f,u.x)+max(0.f,v.x)+1)),
    y1=max(0,int(p.y+min(0.f,u.y)+min(0.f,v.y))),
    y2=min(cam.h,int(p.y+max(0.f,u.y)+max(0.f,v.y)+1));
   float ik=1.f/det; V p1,u1,v1;
   if(shadow){
    p1=shadow->at(b.o+offset);u1=shadow->delta(a*2);v1=shadow->delta(d*2);
   }
   V col=rgb(b.c);
   // Indirect blue ambience and a warm key reflection, blocked by actual geometry.
   V low={col.x*.47f,col.y*.57f,col.z*.75f};
   V high=i==1?V{col.x*1.19f,col.y*1.08f,col.z*1.03f}:V{col.x*1.08f,col.y*.94f,col.z*.8f};
   if(i==0)high=low;
   if(i==1)low=low*1.29f;
   float haze=std::clamp((-b.o.z-2)*.0041f,0.f,.59f);
   auto tone=[&](V c){return (c*(1-b.hot)+col*b.hot)*(1-haze)+V{119,119,161}*haze;};
   C c0=pack(tone(low)),c1=pack(tone(high));
   for(int y=y1;y<y2;y++){
    for(int x=x1;x<x2;x++){
     float dx=x+.5-p.x,dy=y+.5-p.y;
     float f=(v.y*dx-v.x*dy)*ik,g=(u.x*dy-u.y*dx)*ik;
     if(f<0||f>1||g<0||g>1)continue;
     float z=p.z+f*u.z+g*v.z;
     int at=y*cam.w+x;if(z<cam.dep[at])continue;cam.dep[at]=z;
     if(shadow){
      V ray=p1+u1*f+v1*g;
      int a=int(ray.x),b=int(ray.y);
      bool dark=a>=0&&a<shadow->w&&b>=0&&b<shadow->h&&shadow->dep[b*shadow->w+a]>ray.z+.43;
      cam.col[at]=dark?c0:c1;
     }
    }
   }
  }
 }
}
// Both image planes are sampled at twice the original density. Preserve the
// geometry in block-space; supersample each UHD pixel with a 2x2 grid.
constexpr int raster=2,aa=2,ss=raster*aa;
void downsample(Lens& scene,C* dest){
 int w=scene.w/aa,h=scene.h/aa;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  V col;int n=0;
  for(int dy=0;dy<aa;dy++)for(int dx=0;dx<aa;dx++){
   C c=scene.col[(y*aa+dy)*scene.w+x*aa+dx];
   if(c){col=col+rgb(c);n++;}
  }
  if(!n)dest[y*w+x]=0;
  else dest[y*w+x]=(pack(col*(1.f/n))&0xffffff)|((255u*n/(aa*aa))<<24);
 }
}
}
extern "C" void precompute(int j,C* bg,C* fg){
 rng.seed(17+j*17);
 float angle=.205f+.043f*(j%4);
 float ydrive=.196f;
 if(j==1||j==5||j==14)ydrive=.286f;
 Lens light(5360,1720,{-.76f,1,.81f},2680,940,10,false);
 {
  grid.clear();
  bool rural=j==5||j==7||j==8||j==10||j==14;
  if(rural){
   for(int i=-10;i<10;i++)
    mountain(i*37,-69,90,12+R()*13,choice(0x51716d,0x576283));
  }
  for(int i=-23;i<=22;i++){
   float x=16*i,h=11+R()*18;
   if(rural)h*=.45;
   if(abs(x+angle*75)<37)h*=.38;
   highrise(x,0,-67-R()*9,10+R()*7,h,11,true);
  }
  for(int i=-19;i<=18;i++){
   float x=18*i;
   if(abs(x+10)<50)continue;
   highrise(x,0,-41+8*R(),14+R()*4,(rural?.6:1)*(12+R()*22),14,true);
  }
  Lens far(2144*ss,256*ss,{angle,ydrive,1},1220*ss,190*ss,4.45f*ss,true);
  // The long low ceiling reflects subtle shifts of blue hour across the network.
  V low=rgb(C(0xffbf88)),top=rgb(j%2?0x384988:0x304880),mid=rgb(j%3?0xc67e95:0x9387b7);
  float sun=(j%2?1338:1010)+28*sin(j*8.f);
  for(int y=0;y<far.h;y++)for(int x=0;x<far.w;x++){
   float f=y/(155.f*ss);
   V col=f<.7f?(top*(1-f/.7f)+mid*(f/.7f)):(mid*max(0.f,(1-f)/.3f)+low*clamp((f-.7f)/.3f,0.f,1.f));
   float a=(x/(float)ss-sun),b=y/(float)ss-100,dd=a*a+b*b;
   col=col+V{116,72,34}*(1.f/(1+dd/7400.f));
   if(dd<25*25)col={255,232,176};
   far.col[y*far.w+x]=pack(col);
  }
  cube(0,-5,-65,800,5,92,rural?0x3a4840:0x3b4253);
  for(int x=-304;x<=304;x+=9)cube(x,0,-35,8.65,.35,7,rural?0x485d5c:0x4f5865);
  paint(light);paint(far,&light);
  downsample(far,bg);
 }
 grid.clear();
 landmarks(j);
 if(j!=15){
  for(int s:{-1,1}){
   int cur=29+rng()%5;
   for(int k=0;k<11;k++){
    float x=cur+5*k;
    if(j!=1&&j!=14&&j!=0){
     if(!land)cube(s*x,-1,-9,6,1.95,16,0x494534);
     tree(s*x,land?0:.95,-11+R()*9,4+R()*8,j==8?.86:.21);
    }
   }
  }
 }
 Lens main(976*ss,256*ss,{angle,ydrive,1},488*ss,191*ss,4.43f*ss,true);
 fill(light.dep.begin(),light.dep.end(),-10000);
 paint(light);paint(main,&light);
 downsample(main,fg);
}
extern "C" void project(C* out,const C* bg,const C *fg,float xmid,float travel,float t){
 // Parallel camera travelling past two depth planes. Ripples reflect the full miniature,
 // including ground, lamps and colored storefronts.
 // Camera positions and wave phases are still in the original composition
 // coordinates. The sample lattices and all intermediate buffers are UHD.
 constexpr int W=3840,BG=4288,FG=1952,H=512;
 for(int Y=0;Y<H;Y++){
  const float y=.5f*Y-.25f;
  const bool water=!land && Y>=404;
  const int sample=water?805-Y:Y;
  const float yf=.5f*sample-.25f;
  const bool farReflection=sample>=310;
  const int bgRow=farReflection?617-sample:sample;
  const float f=min(1.5f,(yf-154.f)*.032f);
  const auto sky=bg+bgRow*BG;
  const auto near=fg+sample*FG;
  const float wave=.52f+.08f*sinf(1.18f*y+t);
  for(int X=0;X<W;X++){
   const float x=.5f*X-.25f;
   const float ripple=water?(sinf(.82f*y+.017f*x+t*3)+.69f*sinf(2.38f*y+.041f*x+t*6.2f))*(y-194.f)*.1f:0.f;
   const float xc=x-xmid+ripple;
   const float u=clamp(X+2.f*(112.f+travel+ripple),0.f,float(BG-1));
   const int ib=min(int(u),BG-2);
   V b=rgb(sky[ib])*(1.f-(u-ib))+rgb(sky[ib+1])*(u-ib);
   if(farReflection)b=land?V{66,64,89}+b*.09f:V{37,81,125}+b*(.35f-.09f*f);
   const float v=(xc+488.f)*2.f+.5f;
   if(v>=0.f&&v<float(FG-1)){
    const int ip=int(v);
    auto over=[&](C c){float a=(c>>24)*(1.f/255);return b*(1-a)+rgb(c)*a;};
    const float phase=v-ip;
    V q=over(near[ip])*(1-phase)+over(near[ip+1])*phase;
    float fade=clamp((475.f-abs(xc))/94.f,0.f,1.f);
    b=b*(1-fade)+q*fade;
   }
   if(water)b=b*wave+V{6,19,43};
   out[Y*W+X]=pack(b);
  }
 }
}
