// Mechanical screentones, split panels and animated radial burst lines for Prism.
#include <cmath>
#include <cstdint>
#include <algorithm>
using namespace std;
using U=unsigned char;
constexpr int W=1920,H=1080;
inline float sat(float x){return min(max(x,0.f),1.f);}
inline float smooth(float x){x=sat(x);return x*x*(3.f-2.f*x);}
inline float sm(float a,float b,float x){return smooth((x-a)/(b-a));}
inline float sq(float a){return a*a;}
inline float glow(float a){return 1/(1+a*a);}
inline float fract(float x){return x-floorf(x);}
struct V{
 float r,g,b;
 V operator*(float q) const{return {r*q,g*q,b*q};}
 V operator+(V y)const{return {r+y.r,g+y.g,b+y.b};}
 V operator-(V y)const{return {r-y.r,g-y.g,b-y.b};}
 V operator*(V q)const{return {r*q.r,g*q.g,b*q.b};}
};
V mix(V x,V y,float a){return x+(y-x)*a;}
V read(const U *p){return {float(*p),float(p[1]),float(p[2])};}
float lum(const U *p){return (p[0]*65+p[1]*157+p[2]*34)*(1.f/256);}
float luma(V p){return p.r*.25f+p.g*.62f+p.b*.13f;}
inline U clip(float x){return (U)min(255.f,max(0.f,x+.5f));}
inline void write(U *p,V c){p[0]=clip(c.r);p[1]=clip(c.g);p[2]=clip(c.b);}
const V black={12,17,40},blue={24,51,76},teal={23,166,188},cold={119,222,229},mist={214,238,246},red={238,37,47},orange={255,111,28},yellow={255,209,60},paper={255,241,207},white={255,255,248};
inline float hash(uint32_t x){x^=x>>13;x*=0x12d687u;x^=x>>16;x*=0xade1c932u;x^=x>>9;return (float)(x&65535)/65536;}
inline float screen(float x,float y,float s,float k,float r=.8){
 // 27 degree elliptical dots on a rotated grid.
 float a=fract((x*.885f+y*.466f)/s)-.5f,b=fract((x*.466f-y*.885f)/s)-.5f;
 return sat(.5f+(k-(a*a+r*b*b))*14);
}
inline float angle8(float x,float y){
 float a=abs(x),b=abs(y);
 float r=min(a,b)/(max(a,b)+.0001f);
 float t=r*(1.335f-.335f*r);
 if(b>a)t=2-t;
 if(x<0)t=4-t;
 if(y<0)t=8-t;
 return t;
}
struct Ray{float start,len,width;V col;};
inline float light(const float *p,float x,float y,float side,int i,float top){
 float dx=x-p[0],dy=y-p[1],s=dx*p[2]+dy*p[3],h=abs(dx*p[3]-dy*p[2]);
 float mag=1.f+s*p[5];
 if(mag<.17f||mag>12.f)return 0.f;
 float u=s/mag,w=mag*min(8.f,max(2.4f,p[4]*1.15f));
 float roll=(.5f-abs(fract((u*.0027f+i*.043f))-.5f))*2;
 float l=glow(h/(w*.55f+.45f))+.38f*glow(h/(w*2.65f+.35f))+.11f*glow(h/(w*7+.5f));
 float ext=side<0?sm(-61.f,176.f,u):sm(-1310.f,-480.f,u);
 return l*ext*sat(.92f+mag*.08f)*(.79f+.34f*roll*roll)*top;
}
struct Transform{
 float s,c,bx,by;
 void set(float sx,float sy,float dx,float dy,float scale,float angle){
  s=sinf(angle)/scale;c=cosf(angle)/scale;
  bx=sx-dx*c+dy*s;by=sy-dx*s-dy*c;
 }
};
extern "C" void draw(U *output,const U* pic,const U*mat,const float* g,int i,int full){
 int base=full?168:96,end=full?288:192,station=full?456:264;
 int k=i-base,n=i-end;
 int match=full?240:120;
 bool style=k>=-5&&n<31;
 float rr=sm(-5,4,k)*(1-sm(20,30,n));
 float pulse=sq(1-sat((i%24)/9.f));
 float split=sm(-5,1,i-match)*(1-sm(26.f,36.f,i-match));
 float t=(i-match)/24.f;
 float shock=k>=0&&n>=0?1-sm(1,15,n):0;

 float fade=1-sm(station-6,station,i);
 float boom=sm(-6,0,n)*(1-sm(3,9,n));
 float rx=g[0],ry=g[1],lx=g[2],ly=g[3];
 float mag=(.032f+.016f*pulse)*rr+.095f*shock;
 float jerk=shock*sin(i*2.65f)*7;
 Transform pass[2];
 // A paired cut matches left and right front lights while the trains run in parallel.
 float tilt=split*(.072f-.03f*t);
 float cut=898+87*sm(0,1,t);
 for(int s=0;s<2;s++){
  float cx=s?rx:lx,cy=s?ry:ly;
  float ax=960+split*(cx-960),ay=530+split*(cy-530);
  float bx=960+split*((s?1440:376)-960),by=530+split*((s?540:510)-530);
  float zoom=1+mag+split*(s?.21f+.14f*sm(0,1,t):.28f-.15f*sm(0,1,t));
  pass[s].set(ax,ay,bx+jerk,by-jerk*.52f,zoom,(s?-tilt:tilt)+shock*.025f);
 }
 Ray table[2048];
 if(style){
  for(unsigned m=0;m<2048;m++){
   float r=hash(m+428),e=hash(m*631+115),velocity=fract((i/3)*.172f+hash(m*31+4031));
   Ray &a=table[m];
   a.start=69.f+265.f*r+314.f*velocity;
   a.width= .018f+ .55f*sq(hash(m*5+631));
   a.len=427.f*e;
   a.col=r<.26f?paper:(r>.74f?black:(e>.64f?red:yellow));
  }
 }
 // Pixel-local output allows processing the two encodes without a large intermediate.
 for(int v=0;v<H;v++){
  for(int u=0;u<W;u++){
   U *dst=output+3*(v*W+u);
   if(i>=station){write(dst,read(pic+3*(v*W+u)));continue;}
   float gap=u+(v-524)*.36f-cut;
   const auto &xf=pass[gap>0];
   float x=xf.c*u-xf.s*v+xf.bx;
   float y=xf.s*u+xf.c*v+xf.by;
   x=clamp(x,.0f,float(W-1.01f));y=clamp(y,.0f,float(H-1.01f));
   int a=int(x),b=int(y);
   auto q=pic+3*(b*W+a);
   auto mask=mat+(H-b-1)*W+a;
   float main=(*mask>207);
   float rival=(*mask>0 && !main);
   float train=main+rival;
   V col=read(q);
   if(style){
    col=mix(mix(col,read(q+3),x-a),mix(read(q+3*W),read(q+3*W+3),x-a),y-b);
   }
   // The moving train on the right gets a warm edge. The rival has colder shadows.
   if(rival)col=col*V{.77f,.844f,.902f}+V{2,3,6};
   if(main)col=col*V{1.035,1.01,.971}+V{1.0,.6,2};
   float strip=0;
   if(!train)strip=light(g+4,x,y,1,i,1)+light(g+10,x,y,-1,i,.53f);
   if(!style){
    write(dst,col+V{204,80,8}*(strip*fade*(.81f+.21f*pulse)));
    continue;
   }
   float powe=rr;
   if(k<5)powe=sm(-180,180,((k+5)/10.f*2400)-u-320.f+v*.24f);
   if(n>=14)powe=sm(-200,200,u-((n-14.f)/17.f*2600.f-230.f)+280-.47f*v);
   float l=luma(col);
   int sx=clamp(a,5,W-6),sy=clamp(b,5,H-6);
   const U *s=pic+3*(sy*W+sx);
   const U *m=mat+(H-sy-1)*W+sx;
   float gx=abs(lum(s-6)-lum(s+6)),gy=abs(lum(s-6*W)-lum(s+6*W));
   float edge=sat((gx+gy-21)*.039f);
   float contour=(*m!=m[3])||(*m!=m[-3])||(*m!=m[W*3])||(*m!=m[-W*3]);
   float value=sat((l-18)*.0047f);
   float dot=screen(u,v,9.85f,.191f-.185f*value);
   float stripe=sat((fract((u+v*.51f)/9.47f)-.79f)*12.f);
   float corex=930+170*shock;
   float corey=490-159*sm(match,end,i);
   float X=u-corex,Y=v-corey;
   float d=sqrtf(X*X+Y*Y);
   float theta=angle8(X,Y)*176.f;
   int key=int(theta);
   auto line=table[key];
   float streak=sm(line.start,line.start+58,d)*sm(line.start+line.len+90,line.start+line.len,d)*sat((line.width-abs((theta-key)-.5f))*9);
   V ink;
   if(train){
    float b0=sm(32,53,l), b1=sm(82,99,l), b2=sm(117,131,l), b3=sm(150,174,l), b4=sm(195,218,l);
    if(rival){
     ink=mix(black,blue,b0);
     ink=mix(ink,V{34,106,145},b1);
     ink=mix(ink,V{73,166,184},b2);
     ink=mix(ink,V{171,222,218},b3);
     ink=mix(ink,mist,b4);
    }else{
     ink=mix(black,V{32,59,88},b0);
     ink=mix(ink,V{115,137,162},b1);
     ink=mix(ink,V{240,169,118},b2);
     ink=mix(ink,paper,b3);
     ink=mix(ink,white,b4);
     float z=sat((col.r-max(col.g,col.b)-7)*.048f);
     ink=mix(ink,red,z);
    }
    ink=mix(ink,black,dot*.42f*(1-.85f*b3)+stripe*.32f*(1-b2));
    ink=mix(ink,black,edge*.93f);
    if(contour)ink=black;
   }else{
    float side=sat(.29f+.0014f*(u-900)+.00026f*(v-430)+split*((gap>0?1:-1)*2));
    float building=sm(25,172,l);
    V back=mix(blue,V{38,25,58},side);
    V hue=mix(cold,orange,side),hot=mix(mist,yellow,side);
    ink=mix(back,hue,sm(.16f,.73f,building));
    ink=mix(ink,hot,sm(.78f,1.f,building));
    ink=mix(ink,black,edge*.78f);
    ink=mix(ink,black,dot*.59f+stripe*.23f*(1-building));
    float radial=sm(250.f,1130.f,d);
    float big=sm(.65,.99,hash((unsigned)(theta*.084f)*7+51));
    ink=mix(ink,line.col,streak*(.27+.51f*radial));
    ink=mix(ink,hue,radial*big*.66f);
    if(contour)ink=mix(black,paper,.92f);
   }
   if(boom>.0f){
    // Two-tone burst timed to the first 350 km/h beat, no white-out.
    float blade=hash((unsigned)(theta*.135f)+88);
    V crush=blade<.52f?red:blade<.70f?black:blade<.91f?yellow:paper;
    if(!train)ink=mix(ink,crush,(.58f+.25f*streak)*boom);
    else{
     V toner=mix(black,main?paper:cold,sm(104,136,l));
     if(main)toner=mix(toner,red,sm(12,51,col.r-col.b));
     ink=mix(ink,toner,boom*.52f*(1-edge)*(1-contour));
    }
   }
   if(split>0.f){
    float width=(11+40*sm(.42,1,abs(v-540.f)/540.f))*split;
    float dd=abs(gap);
    ink=mix(ink,paper,sat((width+8-dd)*.65f)*split);
    ink=mix(ink,black,sat((width+3-dd)*.85f)*split);
    ink=mix(ink,yellow,sat((width*.36f-abs(gap-4))*.85f)*split);
   }
   float sr=sm(1000,1294,d);
   ink=mix(ink,black,sr*.15f);
   // Sharp graphic speed strokes live in the margins.
   float outside=sm(180,2,min(min(u,W-1-u),min(v,H-v-1)));
   ink=mix(ink,line.col,streak*outside*.94f);
   float grain=(hash(u*4519+v*9575)-.5f)*7;
   ink=ink+V{grain,grain,grain};
   V result=mix(col,ink,powe);
   result=result+V{221,93,11}*(strip*(.93f+.31f*pulse));
   write(dst,result);
  }
 }
}
