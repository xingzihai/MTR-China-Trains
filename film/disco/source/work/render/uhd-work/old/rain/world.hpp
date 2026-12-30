// Software z-pass of independent chunks. Build once per location, then
// move the three depth bands along the same camera path at different rates.
#include <vector>
#include <cstdio>
namespace square {
constexpr int width=4160,height=1292,aa=2,wide=width*aa,tall=height*aa;
static const V stone={204,148,96}, cream={255,215,161},amberLight={255,165,53},sun={255,226,125},cold={85,155,209},glass={19,46,71},tallBlue={44,86,122};
inline V hex(unsigned v){return {float((v>>16)&255),float((v>>8)&255),float(v&255)};}
struct Rand{
 unsigned int seed=345;
 unsigned int operator()(){seed=1664525u*seed+1013904223u;return seed;}
 int n(int lim){return int((*this)()>>9)%lim;}
 float f(){return ((*this)()>>9)*(1.f/8388607.f);}
};
struct Point{float x,y,w;};
struct Pixel {V color;float a;};
struct Glow {float x,y,w; V c;};
struct Capture {
 std::vector<Pixel> layers[3];
 std::vector<float> depth;
 std::vector<V> screen;
 std::vector<Glow> lamps;
 Rand rand;
 int city=-1,pass;
 float X,Z,ca,sa;
 int boxes=0;
 V fog;
 void group(float screenPos,float distance,float angle=0){
   X=(screenPos-960)*distance/2500;Z=distance;
   ca=cosf(angle);sa=sinf(angle);
 }
 Point project(float x,float y,float z)const{
   float w=1.f/(Z+sa*x+ca*z);
   return {(1040+2500*w*(X+ca*x-sa*z))*aa*2,(496+2500*w*(7.6f-y))*aa*2,w};
 }
 void glowAt(float x,float y,float z,float radius,V c){
    Point p=project(x,y,z);
    lamps.push_back({p.x/aa,p.y/aa,5000*p.w*radius,c});
 }
 void tri(Point p,Point q,Point r,V base,float ao){
   float x1=q.x-p.x,y1=q.y-p.y,x2=r.x-p.x,y2=r.y-p.y;
   float d=x1*y2-x2*y1;
   if(fabsf(d)<.01f)return;
   float X1=y2/d,Y1=-x2/d,X2=-y1/d,Y2=x1/d;
   int xa=max(0,(int)floorf(min({p.x,q.x,r.x}))),xb=min(wide-1,(int)ceilf(max({p.x,q.x,r.x})));
   int ya=max(0,(int)floorf(min({p.y,q.y,r.y}))),yb=min(tall-1,(int)ceilf(max({p.y,q.y,r.y})));
   float dz=q.w-p.w,dw=r.w-p.w;
   for(int y=ya;y<=yb;++y){
    float dy=y+.5f-p.y;
    float k=(y-ya)/float(yb-ya+1);
    V c=base*(1.f-ao*(.16f*k+.13f*sat(1.f-.125f*(y-ya))));
    int g=y*wide+xa;
    float u=(xa+.5f-p.x)*X1+dy*Y1,v=(xa+.5f-p.x)*X2+dy*Y2;
    for(int x=xa;x<=xb;++x,++g,u+=X1,v+=X2){
     if(u<-.00005f||v<-.00005f||u+v>1.00005f)continue;
     float z=p.w+dz*u+dw*v;
     if(z>depth[g]){depth[g]=z;screen[g]=c;}
    }
   }
 }
 void box(float x,float y,float z,float w,float h,float d,V c,float emit=0){
    ++boxes;
    float nx=x+w,ny=y+h,nz=z+d;
    Point p[8];
    for(int i=0;i<8;++i)p[i]=project((i&1)?nx:x,(i&2)?ny:y,(i&4)?nz:z);
    const float sea=pass==0?.16f:(pass==1?.024f:.008f);
    const float shade=1.f-.2f*sat((4-y)*.28f)*(1-emit);
    c=c*(.957f+.083f*rand.f());
    auto face=[&](int i,int j,int k,int l,V tint,float ao){
     V bc=mix(c*tint*shade,c*1.10f,emit);
     bc=mix(bc,fog,sea);
     tri(p[i],p[j],p[k],bc,ao*(1.f-emit));
     tri(p[l],p[j],p[k],bc,ao*(1.f-emit));
    };
    float eyeX=-X*ca-Z*sa;
    face(0,1,2,3,{1.01f,.94f,.91f},1.f);
    if(eyeX>nx)face(1,5,3,7,{.46f,.59f,.81f},.95f);
    if(eyeX<x)face(0,4,2,6,{.77f,.65f,.72f},.87f);
    if(ny<7.6f)face(2,3,6,7,{.91f,1.02f,1.15f},.2f);
    if(y>7.6f)face(0,1,4,5,{.38f,.35f,.52f},.15f);
 }
 void cube(float x,float y,float z,float s,V c){box(x,y,z,s,s,s,c);}
 void step(float y,float r,float h,float d,V c,float emit=0,float x=0,float z=0){
    box(x-r,y,z-d,2*r,h,2*d,c,emit);
 }
 void start(int i,int layer){
    pass=layer;
    layers[pass].resize(width*height);
    depth.assign(wide*tall,0);
    screen.resize(wide*tall);lamps.clear();
    if(layer==0){
       const V zenith[8]={{15,28,68},{30,35,74},{11,33,79},{20,31,69},{13,34,68},{32,24,75},{23,22,69},{10,39,80}};
       const V horizon[8]={{190,90,115},{139,78,147},{146,96,176},{193,92,99},{127,86,116},{247,116,82},{161,65,153},{120,143,189}};
       fog=mix(zenith[i],horizon[i],.63f);
       for(int y=0;y<tall;++y){
          float alt=sat(y/(aa*1080.f));
          V c=mix(zenith[i],horizon[i],alt*alt*(1.25f-.25f*alt));
          for(int x=0;x<wide;++x){
           float fade=.91f+.09f*sinf(.003f*x+alt*.6f+i);
           screen[y*wide+x]=c*fade;
          }
       }
    }
 }
 void done(){
    auto &pic=layers[pass];
    for(int y=0;y<height;y++)for(int x=0;x<width;x++){
      int e=(y*aa)*wide+x*aa;
      Pixel p={{0,0,0},0};
      for(int p0=0;p0<aa;p0++)for(int p1=0;p1<aa;p1++){
       int k=e+p0*wide+p1;
       if(pass==0||depth[k]){
         V c=screen[k];
         if(depth[k]&&pass){
          float occl=0;
          if(x>5&&x<width-5&&y>5&&y<height-5){
           // Ambient obscurance is strongest under eaves and window returns.
           for(int off:{-6*wide,7*wide,5,-5}){
              float z=depth[k+off]-depth[k];occl+=sat(z*95000)*sat(1.f-z*770.f);
           }
          }
          unsigned t=unsigned(x/2)*0x45d9f3bu+unsigned(y/2)*0x7c159e37u;
          t^=t>>16;t*=0x45d9f3bu;t^=t>>16;
          float grain=1.f+((t&31)-15.f)*.00135f;
          c=c*((1.f-.084f*occl)*grain);
         }
         p.color=p.color+c*(1.f/(aa*aa));
         p.a+=1.f/(aa*aa);
       }
      }
      pic[y*width+x]=p;
    }
    // Scatter the brightest windows in damp air before camera filtering.
    if(pass==1||pass==0){
       for(int y=3;y<height-4;y+=8)for(int x=2;x<width-4;x+=8){
         auto &pt=pic[y*width+x];
         float glow=sat((pt.color.r+pt.color.g+pt.color.b-385)/265.f);
         if(glow<.08f)continue;
         lamps.push_back({float(x),float(y),16.4f,pt.color*(glow*.017f)});
       }
    }
    for(auto &lamp:lamps) {
      int r=(int)(lamp.w*2.4f);
      for(int y=max(0,(int)lamp.y-r);y<min(height,(int)lamp.y+r);y++){
       for(int x=max(0,(int)lamp.x-r);x<min(width,(int)lamp.x+r);x++){
        float dx=(x-lamp.x)/lamp.w,dy=(y-lamp.y)/lamp.w;
        float a=max(0.f,1.f/(1.f+dx*dx+dy*dy)-.15f);
        Pixel &p=pic[y*width+x];p.color=p.color+lamp.c*(a*a*1.36f);
       }
      }
    }
 }
 void tree(float x,float y,float z,float s,bool autumn=false){
    V trunk=hex(0x503335), leaf=autumn?hex(0xcc5322):hex(0x246964);
    box(x-s*.43f,y,z-s*.47f,s*.87f,4.66f*s,s*.94f,trunk);
    for(int j=-1;j<=1;j++)box(x+j*.94f*s,y+s*(3+abs(j)),z,s*.78f,1.1f*s,s*.63f,trunk);
    // Block canopies with stepped crowns and occasional gaps for transmitted light.
    for(int h=0;h<4;h++){
     int r=h>2?1:(h==1?3:2);
     for(int u=-r;u<=r;u++)for(int v=-r;v<=r;v++){
      if(abs(u)+abs(v)>r+1||((u||v)&&rand.n(6)==0))continue;
      V mosaic=mix(leaf,autumn?hex(0xffb336):hex(0x68a65d),rand.f()*.68f);
      mosaic=mosaic*(.55f+.135f*h+.13f*rand.f());
      cube(x+(u-.5f)*s,y+(3.3f+h)*s,z+(v-.5f)*s,s,mosaic);
     }
    }
 }
 void lamp(float x,float y,float z){
    box(x-.115f,y,z,.23f,4.66f,.25f,hex(0x34405a));
    box(x-.25f,y,z-.12f,.5f,.82f,.5f,hex(0x465068));
    box(x-.39f,y+4.57f,z-.24f,.78f,.88f,.78f,sun,1);
    box(x-.57f,y+5.45f,z-.41f,1.14f,.18f,1.14f,hex(0x37405f));
    glowAt(x,y+5,z,1.65f,{127,83,33});
 }
 void apartments(float cx,float y,float z,int nx,int floors,float q,bool warm,int tag){
    float w=(nx+1)*q*1.75f, d=w*.67f,h=(floors*1.55f+1.1f)*q;
    float x=cx-w*.5f;
    V block=warm?hex(0x945548):hex(0x364365);
    V lip=warm?hex(0xe19862):hex(0x586491);
    box(x,y,z,w,h,d,block);box(x-.35f*q,y+h,z-.35f*q,w+.7f*q,.33f*q,d+.7f*q,lip);
    if(tag==0)box(x+.2f*w,y+h+.25f*q,z+.2f*d,.55f*w,1.5f*q,.6f*d,block);
    V fill=rand.n(3)?sun:ice;
    for(int j=0;j<floors;j++){
      float py=y+(1.55f*j+.62f)*q;
      if(j%3==2||warm){
       box(x-.09f*q,py-.25f*q,z-.17f*q,w+.18f*q,.10f*q,d+.30f*q,lip);
      }
      if(warm&&j==0)glowAt(cx,y+1.2f*q,z,3.5f*q,{43,21,4});
      for(int i=0;i<nx;i++){
        float px=x+q*(1.f+1.75f*i);
        bool lit=warm?rand.n(5)!=0:rand.n(6)<2;
        float b=.56f+.38f*rand.f();
        V t=lit?fill*b:glass;
        box(px,py,z-.08f*q,q*(i%2?.78f:1.07f),q*.87f,.12f*q,t,lit*.83f);
        if(i*1.75f*q<d-1.25f*q)box(x+w-.07f*q,py,z+q*(.95f+1.75f*i),.15f*q,.8f*q,.86f*q,t*.72f,lit*.78f);
      }
    }
 }
 void far(){
    // Suspended, low-contrast storm cloud slabs at different heights.
    for(int j=0;j<21;j++){
      group(rand.n(2260)-190,1640+rand.n(720),-.04f+.04f*rand.n(3));
      V shade=mix(hex(0x372c58),fog,.16f)*(.89f+rand.f()*.32f);
      float h=160+rand.n(165);
      for(int i=0;i<8;i++) box(-48+17*i,h+rand.n(7),rand.n(5),34+rand.n(66),4+rand.n(7),19,shade);
    }
    bool mountain=city==5||city==6;
    for(int j=0;j<2;j++){
      int pitch=city==5?7:13;
      for(int x=-80;x<2040;x+=pitch){
        float depth=1390-229*j;
        group(x,depth,-.06f);
        float h=54+27*cosf(.011f*x+city)+8*sinf(.034f*x)-24*j;
        if(city==5){
          float ridge=126.f-36.f*fabsf(sinf(.005f*x+.1f*j))-27.f*fabsf(cosf(.014f*x));
          h=ridge-20*j+9*cosf(.021f*x+1.5f)+5*sin(.043f*x+.58f)+rand.n(6);
        } else h+=(mountain?27:0)+rand.n(7);
        h=max(h,7.f);
        float w=pitch*depth/2500;
        V stone=hex(j?0x303968:0x535583);
        box(-.6f*w,-20,0,1.2f*w,h+20,9,stone);
        if(city==5){
           float snow=max(0.f,(h-83.f)*.43f+rand.n(7));
           if(snow>1)box(-.59f*w,h-snow,-.8f,1.22f*w,snow+.6f,9,hex(j?0x7981aa:0xb4b8d5));
           if(snow>3)box(-.56f*w,h-snow-2,-1.01f,.69f*w,snow*.76f,8,hex(j?0x696786:0x8398ae));
        }
      }
    }
    for(int j=0;j<30;j++){
      int x=-130+j*76+rand.n(31);group(x,630+rand.n(250),-.04f*(rand.n(7)-3));
      int floors=(x<460?3+rand.n(6):6+rand.n(17));
      if(city>=5||city==4)floors=(floors+1)/2;
      apartments(0,-13,0,4+rand.n(4),floors,2.5f,false,rand.n(2));
    }
    group(914,750,0);box(-380,-52,0,750,56,25,hex(0x172744));
 }
 void dome(float x,float y,float z,float size,V base,V trim,float q=1){
    int R=roundf(size/q);
    int H=roundf(R*1.08f);
    for(int j=0;j<H;j++){
      float rad=R*sqrtf(max(.02f,1.f-(j+.4f)*(j+.4f)/(H*H)));
      for(int i=-(int)rad;i<=(int)rad;i++){
       int rz=max(1,(int)roundf(sqrtf(rad*rad-i*i)));
       float exp=.70f+.32f*j/H+.15f*fabsf(i)/R;
       V c=(i%3?base:trim)*exp;
       float span=rz*q;
       box(x+(i-.5f)*q,y+j*q,z-span,q,q,span*2,c,.18f);
      }
    }
    box(x-.56f*q,y+H*q,z-.56f*q,1.12f*q,q,1.12f*q,trim,.35f);
    box(x-.19f*q,y+(H+1)*q,z-.2f*q,.38f*q,2.5f*q,.38f*q,trim,.4f);
    glowAt(x,y+(H+1)*q,z,1.5f*q,{105,64,22});
 }
 void arcade(float x,float y,float z,int count,float q,V body){
    float L=x-count*q*.5f;
    for(int i=0;i<count;i++){
     float xx=L+q*i;
     float w=q*.61f;
     box(xx,y,z,w,q*1.63f,.4f,glass);
     box(xx+.09f*w,y+.05f*q,z-.12f,w*.82f,q*1.4f,.24f,amberLight*(.74f+rand.f()*.34f),.8f);
     box(xx+.444f*w,y,z-.21f,w*.11f,q*1.54f,.2f,body);
     box(xx,y+.86f*q,z-.19f,w,q*.10f,.18f,body);
     box(xx+.61f*q,y-.16f*q,z-.48f*q,q*.3f,q*1.91f,.55f*q,body);
     for(int j=0;j<3;j++){
       float a=.29f+.06f*(2-j);
       box(xx+(.76f-.5f*a)*q,y-.19f*q+j*.11f*q,z-.59f*q+j*.04f*q,q*a,q*.125f,.62f*q,cream);
       box(xx+(.76f-.5f*a)*q,y+1.73f*q-j*.11f*q,z-.57f*q+j*.04f*q,q*a,q*.125f,.62f*q,cream);
     }
    }
    box(L-.15f*q,y+1.82f*q,z-.59f*q,q*(count+.33f),q*.155f,.86f*q,stone);
    box(L-.26f*q,y+1.975f*q,z-.66f*q,q*(count+.50f),q*.091f,.95f*q,cream,.28f);
 }
 void tianjin(){
    group(342,246,-.11f);
    for(int h=0;h<4;h++)step(.4f*h,17.f-h*.57f,.43f,15-h,stone);
    step(1.6f,14,11.9f,10,stone*.94f);
    step(13.5f,14.7f,.31f,10.55f,sun,.65f);
    step(13.81f,14.2f,.82f,10.25f,cream);
    arcade(0,2.9f,-10.04f,6,4.46f,cream);
    for(int i=0;i<5;i++){
      box(13.95f,3.3f,-8.7f+4*i,.14f,7.55f,2,glass);
      box(14.15f,3.55f,-8.39f+4*i,.15f,6.75f,1.28f,amberLight,.9f);
      box(14.2f,7.1f,-8.43f+4*i,.2f,.44f,1.5f,stone);
    }
    step(14.5f,8.9f,5.65f,7.8f,stone);
    arcade(.25f,15.12f,-7.8f,7,2.34f,cream);
    step(20.07f,9.36f,.62f,8.1f,cream);
    step(20.69f,8.55f,.29f,7.8f,sun,.85f);
    for(int i=0;i<8;i++){
      float u=13.8f-1.68f*i;
      box(-u,13.f+.65f*i,-13.7f,2*u,.70f,4.35f,stone*.79f);
      for(float s:{-1.f,1.f})box((u-.9f)*s-1.f,13.f+.65f*i,-13.82f,2.05f,.68f,4.45f,cream);
    }
    box(-.98f,14.16f,-13.92f,1.96f,1.99f,.34f,sun,.55f);
    dome(0,21,0,8,hex(0xff9c26),sun,.75f);
    glowAt(0,25,-4,6.5f,{43,20,3});
    glowAt(0,12,-12,6,{51,27,5});
 }
 void changchun(){
    group(296,249,-.24f);
    for(int j=0;j<6;j++)step(.48f*j,9-j*.86f,.49f,6.5f-j*.44f,j%2?cream:stone);
    step(2.85f,4.75f,3.1f,4.03f,stone);
    for(int j=-3;j<=3;j++){
      step(3.0f, .41f,3-fabsf(j)*.24f,.49f,hex(0xffc475),.0f,j*1.3f,-3.99f);
      step(5.93f, .58f,.55f,.58f,hex(0x925b3d),.0f,j*1.3f,-3.99f);
    }
    for(int j=0;j<7;j++){
      float w=2.72f-.191f*j;
      step(6.03f+j*4.2f,w,4.2f,w,hex(0xdbc3ac));
      step(6.03f+j*4.2f,w+.04f,.10f,w+.04f,stone*.81f);
    }
    step(10.18f,1.07f,5.3f,.14f,hex(0x886047),.0f,0,-2.57f);
    for(int j=0;j<5;j++)step(10.6f+j*1.f,.48f,.17f,.08f,sun,.7f,0,-2.73f);
    for(int j=0;j<4;j++)step(35.43f+.42f*j,1.68f-.38f*j,.43f,1.68f-.38f*j,cream);
    // Crown the memorial with a tiny bronze airframe.
    step(37.4f,2.97f,.33f,.54f,hex(0x925735),.1f,0,0);
    box(-.46f,37.05f,-2.64f,.92f,.89f,5.44f,hex(0xd78536));
    box(-.31f,37.91f,2.25f,.62f,1.03f,.65f,hex(0x995839));
    glowAt(0,9,-5,9,{53,27,13});
    for(float x:{-385.f,366.f}){group(287+x,440,.04f);apartments(0,0,0,19,5,2.3f,true,0);}
 }
 void zifeng(){
    group(256,298,-.15f);
    auto slab=[&](float x,float z,float w,float d,float h,V b){
      box(x,0,z,w,h,d,b);
      for(int i=0;i<=(int)(w/.86f);i++){
       float colX=x+i*.86f;
       box(colX,0,z-.14f,.091f,h,.18f,hex(0x5ba2bb));
       for(int j=1;j<=int(h/.69f)-1;j++){
         V wc=rand.n(5)?cold:cream;
         if(rand.n(3))wc=glass*(.82f+rand.f()*.42f);
         box(colX+.144f,j*.69f,z-.085f,.52f,.33f,.11f,wc,.54f);
       }
      }
      for(float yy:{6.f,14.f,24.f,34.f,h-.52f})if(yy<h){
       box(x-.14f,yy,z-.23f,w+.31f,.49f,d+.41f,glass);
       box(x-.14f,yy+.35f,z-.29f,w+.31f,.15f,d+.45f,ice,.72f);
      }
      box(x+w-.18f,0,z-.18f,.17f,h,.23f,cold,.80f);
      for(int j=1;j<h-1;j++)for(float r=.2f;r<d-.6f;r+=1.35f){
        box(x+w-.02f,j,z+r,.08f,.45f,.94f,rand.n(3)?tallBlue:ice*.75f,.72f);
      }
    };
    slab(-7.2f,-3.4f,5.7f,8.3f,27.6f,tallBlue);
    slab(-3.58f,-5.45f,4.1f,8.58f,33.5f,hex(0x1c4a89));
    slab(.46f,-4.7f,4.4f,7.3f,38.2f,tallBlue);
    slab(2.96f,-2.8f,3.5f,5.6f,42,hex(0x224b78));
    box(5.48f,42,-2.55f,.48f,2.7f,.46f,cold,.6f);
    box(5.58f,44.58f,-2.45f,.23f,2.4f,.25f,cream,.75f);
    cube(5.54f,46.9f,-2.45f,.34f,hex(0xff3921));glowAt(5.7f,47,-2,1.21f,{162,34,6});
    glowAt(-2,26,-6,7,{30,93,112});
    for(int s:{-1,1}){
     group(260+225*s,326,-.1f*s);apartments(0,.3f,0,7,9,1.42f,false,0);
    }
 }
 void hankou(){
   group(264,240,-.16f);
   step(0,20,2,8,stone*.85f);
   step(2,19.5f,12,7.3f,stone);
   for(float y:{2.5f,8.f})arcade(.4f,y,-7.31f,14,2.71f,cream);
   step(14,20.5f,.54f,7.96f,cream);
   step(14.55f,19.9f,.31f,7.7f,amberLight,.6f);
   step(14.82f,6,4.84f,5,stone);
   arcade(.5f,15.3f,-5,5,2.06f,cream);
   step(19.58f,5.98f,.48f,5.92f,cream);
   step(20.06f,4.8f,9,4.8f,stone);
   for(int l:{-1,1})for(int j:{-1,1}){
     step(20.06f,.47f,9,.47f,cream,.0f,l*4.69f,j*4.69f);
     step(29.1f,.76f,1.87f,.76f,hex(0x79594f),.0f,l*4.69f,j*4.69f);
   }
   for(int u=-5;u<=5;u++)for(int v=-5;v<=5;v++){
      int r=u*u+v*v;if(r>23)continue;
      V c=(r>17||(!u&&v<=0&&v>-4)||(v==-u&&u>0&&u<3))?hex(0x3d2c3a):cream;
      box((u-.5f)*.75f,24.46f-(v+.5f)*.75f,-4.97f,.755f,.755f,.32f,c,.91f);
      box(4.69f,24.46f-(v+.5f)*.75f,(u-.5f)*.75f,.32f,.755f,.755f,c,.68f);
   }
   step(29.06f,5.49f,.46f,5.47f,cream);step(29.53f,4.9f,.34f,4.9f,amberLight,.8f);
   step(29.94f,2.73f,3.01f,2.71f,amberLight,.84f);
   for(int k=-2;k<=2;k++)box(k*1.19f,29.94f,-2.87f,.38f,3.f,.48f,stone);
   dome(0,32.89f,0,2.84f,hex(0x51475a),stone,.56f);
   glowAt(0,24.2f,-5,5,{62,35,16});
 }
 void tiled(float x,float y,float z,int width,int depth,int count,float b,V c,V trim){
    // Interlocking square roof tiles, raised gable corners and ridge caps.
    for(int j=0;j<count;j++){
     int w=width-j,d=depth-j;
     float yp=y+j*.77f*b;
     step(yp,w*b,.81f*b,d*b,c,.0f,x,z);
     for(int k=-w;k<w;k++){
      float l=max(0.f,fabsf(k+.5f)-w+3.5f);
      float h=b*floorf(l*l/4)*.66f;
      V tone=mix(c,trim,rand.f()*.27f);
      box(x+k*b,yp,z-d*b-.34f*b,b*.98f,.84f*b+h,1.19f*b,tone);
      box(x+k*b,yp+.7f*b+h,z-d*b-.38f*b,b*.98f,.18f*b,.47f*b,trim,j?.12f:.38f);
      if(j==0){
       box(x+k*b,y-.44f*b+h,z-d*b-.45f*b,b,.29f*b,.8f*b,cream,.51f);
       if(k%2==0)box(x+k*b,y-1.13f*b,z-(d-.9f)*b,b*.63f,1.17f*b,b*.93f,hex(0x8e3931));
      }
     }
     for(int s:{-1,1})for(int k=-d;k<d;k++){
      int corner=max(0,abs(k)-d+3);
      box(x+s*w*b-.28f*b,yp,z+k*b,.56f*b,b*.84f+corner*.37f*b,b,c);
      box(x+s*w*b-.29f*b,yp+.71f*b+corner*.37f*b,z+k*b,.58f*b,b*.18f,b,trim,.19f);
     }
    }
    box(x-(width-count+1)*b,y+count*b*.77f,z-.55f*b,2*b*(width-count+1),.74f*b,1.1f*b,trim);
 }
 void chinese(bool coast){
   group(coast?327:277,coast?252:265,-.19f);
   V tile=coast?hex(0xa53a26):hex(0x11665d),stripe=coast?hex(0xe77029):hex(0x62c3af);
   for(int i:{-1,1}){
     float x=coast?i*18:i*19;
     apartments(x,0,2,8,coast?4:6,1.42f,true,1);
     tiled(x,coast?10.5f:15.1f,9,12,10,7,1.08f,tile,stripe);
   }
   int levels=coast?7:5;float q=coast?1.94f:2.23f;
   apartments(0,0,-6,coast?4:7,levels,q,true,1);
   int wd=coast?11:17;
   float height=(levels*1.55f+1.1f)*q;
   for(int j:{-1,1}){
    box(j*(wd-2.27f)-.62f,0,-6.48f,1.14f,height,1.31f,cream);
    box(j*(wd-2.27f)-.35f,.4f,-6.63f,.68f,height-.54f,.49f,stone);
   }
   if(!coast)arcade(.1f,1.12f,-6.69f,5,3.06f,cream);
   tiled(0,height,-.2f,wd,10,7,1.f,tile,stripe);
   if(!coast){
    step(height+5.55f,9.8f,2.05f,3.55f,hex(0x963530));
    for(int i=-5;i<=5;i++)box(i*1.78f-.41f,height+5.69f,-3.8f,.82f,1.6f,.37f,sun,.79f);
    tiled(0,height+7.6f,0,14,8,6,.91f,tile,stripe);
   }else{
    step(height+5.48f,5.2f,3.18f,3.64f,stone);
    arcade(.28f,height+5.57f,-3.72f,5,1.69f,cream);
    tiled(0,height+8.96f,0,9,7,6,.90f,tile,stripe);
   }
   glowAt(5,height-2,-7,5,{50,21,6});
 }
 void bazaar(){
    group(244,267,-.19f);
    V brick=hex(0xe19049),mosaic=hex(0x1a979a),shadow=hex(0x823b28);
    for(int i=0;i<32;i++){
     int r=i<7?5:(i<20?4:3);
     for(int x=-r;x<=r;x++){
       int z=roundf(sqrtf((r+.43f)*(r+.43f)-x*x));
       V c=(i%6==0)?shadow:(i%6==1?cream:((x+i)%4?brick:hex(0xc46729)));
       box(x-.51f,i,-z,1.f,1.f,2*z,c);
     }
     if(i==6||i==18||i==29){
      step(i,r+.32f,.65f,r+.34f,mosaic);
      step(i+.65f,r+.49f,.28f,r+.45f,sun,.72f);
     }
    }
    step(31.41f,4.72f,.76f,4.5f,cream);
    step(32.21f,4.04f,2.79f,3.81f,brick);
    for(int i=-2;i<=2;i++){
     box(1.4f*i-.43f,32.29f,-3.93f,.87f,1.94f,.34f,shadow);
     box(1.4f*i-.3f,32.51f,-4.01f,.56f,1.54f,.38f,sun,.8f);
    }
    step(35,4.3f,.62f,4.13f,mosaic);
    dome(0,35.64f,0,3.45f,mosaic,amberLight,.85f);
    for(int s:{-1,1}){
     float x=s*16;
     step(0,10.42f,10.2f,7.8f,shadow,0,x,4.4f);
     arcade(x+.41f,2,-3.5f,5,4.11f,brick);
     step(10.45f,10,.55f,7.6f,mosaic,.1f,x,4.4f);
     dome(x,11.09f,4.4f,7.4f,mosaic,hex(0x98d2a1),.79f);
    }
    glowAt(0,8,-6,8.6f,{93,39,6});
    glowAt(0,32.6f,-5,4.3f,{74,45,9});
 }
 void park(){
    group(300,235,-.13f);
    for(int j=0;j<5;j++)step(j*.59f,15.8f-j*.64f,.60f,6.88f-j*.38f,j==3?sun:stone,j==3?.81f:0);
    // Square steel fins trace two helices in actual depth around the plinth.
    for(int h=0;h<35;h++)for(int s:{-1,1}){
      float t=h/34.f,angle=4.31f*t+.38f;
      float r=11.f-5.7f*sinf(t*3.14159f);
      int x=roundf(s*r*cosf(angle)),z=roundf(s*r*.59f*sinf(angle));
      int w=roundf((1-.90f*t)*7.43f);
      V tone=(s==1?hex(0xed3217):hex(0xfe621a))*(.6f+.36f*sinf(1.1f+angle)+.55f*t);
      box(x-w*.5f,2.96f+h,z-1.7f,w,1.08f,3.5f,tone,.16f);
      box(x-w*.5f,2.96f+h,z-1.81f,.47f,1.08f,3.55f,amberLight,.64f);
      if(h%7==3)glowAt(x,3+h,z-2,3.43f,{69,18,2});
    }
    group(210,416,-.02f);
    for(int i=0;i<70;i++) {
      float h=9+8*sinf(i*.31f)+rand.n(3);
      box(i*5-100,-7,37,5,h+7,33,hex(0x284345));
      tree(i*5-100,h,38,1.45f,rand.n(10)>8);
    }
 }
 void bank() {
  group(966,271,0);box(-132,-55,0,265,55,41,hex(0x564657));
  // Building lights and lamplit facades on the opposite bank.
  for(int j=-1;j<14;j++){
   int sx=142*j+32;
   group(sx,365+rand.n(99),.29f-rand.f()*.54f);
   apartments(0,-1,0,7,(sx<474?4:9)+rand.n(7),1.3f,city!=2,j%2);
  }
  if (city==0) {
   // Banqiao promenade starlight tree, rings of snow-coloured lamps, blue glass municipal high-rise.
   group(488,545,-.12f);
   for(int j=0;j<40;++j){
     float y=j*2.08f;
     step(y,12,.25f,10,hex(0x888aab));
     step(y+.25f,11.85,1.83f,9.8,hex(0x3a4c6a));
     for(int k=-5;k<6;k++)box(k*2.11f,y+.57f,-9.9f,1.2,1.1,.23,rand.n(3)?hex(0x42578e):hex(0xffcd86),.8);
   }
   step(83,12.9f,3,11,hex(0x8592af));
   box(0,85,0,.55f,9,.55f,ice,1);
   group(299,318,-.2f);
   step(0,13,1.77,8,hex(0xbc7562));step(1.77,11,.24,7.2,cream,1);
   for(int j=0;j<34;++j) {
    float r=(34-j)*.275f+.42f+((j%5==0)?.73f:0);
    float y=1.99f+j*.963f;
    V c=j%5==0?hex(0xffc778):hex(0x27608e);
    for(int k=0;k<12;++k) {
     float a=k*.523599f;
     float x0=r*sinf(a),z0=r*cosf(a);
     box(x0-r*.275f,y,z0-r*.24f,r*.55f,.99f,r*.49f,c,.69f);
     V bulb=(j+k)%3?hex(0x7eefff):hex(0xffdda4);
     box(1.26f*x0-.22f,y,.24f+1.33f*z0,.56f,.56f,.56f,bulb,1);
    }
   }
   group(299,318,.07f);
   for(int j=-4;j<=4;j++){
    float h=1.2f*(5-abs(j));
    box(j*.58f-.29f,37-h*.5f,0,.59f,h,.5f,sun,1.f);
   }
   glowAt(0,37,-1,4,{179,122,45});
   for(int x=-29;x<=33;x++){
     float y=7+.124f*abs(x);
     box(x,y,2,1,.15f,.32f,cream,1);
     if(x%3==0){box(x,y-.66f,2,.54,.54,.54,rose,1);glowAt(x,y-.61f,2,1.1f,{69,32,67});}
   }
  }else if(city==2){
   // Songshan skyline and an arched span with a crossing fan of tension rods.
   group(425,536,-.32f);
   V glass=hex(0x217683);
   step(0,11,12,10,glass);
   for(int j=0;j<8;j++){
     float h=12+j*6.9f;
     for(int k=0;k<5;k++){
       float r=6.25f+.47f*k;
       step(h+k*1.39f,r,1.42,r*.84f,glass);
       step(h+k*1.39f,r+.13f,.22,r*.85f,hex(0x71ebeb),.9f);
       if(k==4){step(h+5.98f,8.78f,.59,7.32f,hex(0xf9d590),1);glowAt(0,h+5.98f,-7.36f,2.1,{59,35,12});}
     }
   }
   step(67,4,7,4,glass);step(74,2,4,2,cream,.78f);step(78,.44f,8.2,.44,ice,1);
   glowAt(0,86,-.16,2.9,{51,102,132});
   group(202,253,.26f);
   box(-50,5,0,114,2.18,5,hex(0xb73323));box(-50,7,0,114,.33,5,amberLight,1);
   for(int i=-38;i<=38;i++){
    float y=7+(1.f-i*i/1444.f)*17.6f;
    box(i-1,y,0,2,1.58,1.88,hex(0xdb3438),.62f);
    box(i-1,y+1.44,-.37,2,.35,.61,hex(0xff7b50),1);
    if(i%3==0){
     for(int k=0;k<int((y-7)*2.4);++k){
       float h=k*.42f;
       for(int sign:{-1,1})
         box(i-h*.58f*sign,7+h,.59f,.27f,.48f,.22f,hex(0xf1b5a8),.63f);
     }
    }
    if(i%4==0)glowAt(i,y+1.3,-1,2.1,{90,16,31});
   }
  } else {
   // Formosa Boulevard, luminous glass canopy on red ribs.
   group(267,247,.11f);
   V glass[] = {hex(0x2278d9),hex(0x40cce5),hex(0xffbe52),hex(0xff5744),hex(0xff9062),hex(0xffdf96),hex(0x5278da)};
   for(int x=-39;x<40;x++){
    box(x,36,-2,1.1,4,13,hex(0x303654));
    box(x,35.5,-2.1,1.1,.46f,1,cream,1);
   }
   for(int j=0;j<=21;++j){
    float y=13+j;
    float w=2.37f+j*.31f+.044f*j*j;
    V c=glass[(j/3+1)%7];
    for(int k=-29;k<=29;++k) {
     float x=w*k/29.f,z=-w*.36f*cosf(k*.051f);
     box(x-w*.0173f,y,z,w*.0346f,.95f,1.16f,glass[(j/3+1+abs(k)/7+int(.05f*j))%7],.83f);
     if(k%3==0)box(x,y,z-.13,.14f,.99f,.18f,hex(0x57353f));
     if((k+j)%7==0)glowAt(x,y,z-.3,1.4f,c*.22f);
    }
   }
   for(int j=0;j<17;j++) {
    float w=1.88f+.02f*j;
    step(j,w,1.18,w,hex(0xd43f28),.54,0,-1);
    box(-.49f,j,-3.26,.35f,1.11f,.18f,hex(0xff672e),1);
   }
   for(int sign:{-1,1}){
    box(27*sign,0,-2,1.5,33,2.5,hex(0xb83236));
    box(27*sign,0,-2.3,.45,33,.5,hex(0xf46037),1);
   }
  }
 }
 void front(){
    group(960,194,0);
    // Narrow illuminated embankment and waterfront rail, with discrete stone blocks.
    box(-86,-7,-.35f,173,7.56f,51,hex(0x564354));
    for(int i=0;i<85;i++){
      float x=2*i-85;
      box(x,-.34f,-.45f,1.94f,.83f,.92f,(i%3)?hex(0x756676):hex(0x6a6175));
      box(x,.48f,-.56f,1.99f,.29f,1.2f,hex(0xbf9b80));
      if(i%3==1)box(x+.14f,-.12f,-.57f,.93f,.21f,.93f,sun,.86f);
      if(i%3==0)box(x,.65f,-.2f,.13f,1.17f,.14f,hex(0x59473c));
    }
    box(-86,1.79f,-.22f,173,.1f,.1f,hex(0xe3af6a));
    if(city==0||city==1||city==3||city==4){
       for(int i=0;i<11;i++){
         float x=(i-5)*1.09f;
         box(-54+x,.48f,.2f,1.11f,.5f+rand.f()*.51f,1.f,hex(0x42764e));
         box(-84+x,.5f,.2f,1.13f,.7f+rand.f()*.52f,1.f,hex(0x426e49));
       }
    }
    int phase[]={40,90,84,73,87,101,94,52};
    for(int i=0;i<12;i++)lamp((-960+phase[city]+i*176)*194.f/2500,.6f,0);
    // Plane trees on the foreground edge and sculpted bushes along the curb.
    if(city==4||city==1){
       group(city==1?107:88,215,-.35f);tree(0,.44f,0,1.41f,city!=3);
    }
    // The open bay in front of the hero landmark is protected from trees.
    for(int j=0;j<31;j++){
       int aim=j*74-121+rand.n(28);
       if(aim>39&&aim<431)continue;
       group(aim,202+rand.n(12),-.29f+.59f*rand.f());
       if(city==7||city==5) {
         for(int i=0;i<10;i++)cube(0,i+.44f,.2f,.93f,stone*.57f);
         for(int d=0;d<6;d++){
           float th=d*1.0472f;
           for(int i=0;i<5;i++)cube(roundf(i*cosf(th)),10.5f+roundf(1.7f*sinf(1.f+i*.88f)),roundf(i*sinf(th)),1.3f,hex(0x2b796c));
         }
       }else tree(0,.43f,0,1+rand.f()*.97f,city==4||city==1);
    }
 }
 void init(int index){
    if(index==city)return;
    city=index;rand.seed=3214+city*124;boxes=0;
    start(index,0);far();done();
    start(index,1);bank();done();
    start(index,2);front();done();
    fprintf(stderr,"location %d: %d solid boxes\n",index,boxes);
 }
 inline Pixel get(int layer,float x,float v)const{ x*=2;int y=clamp(int(v*2),0,height-1);
    int i=(int)x;float t=x-i;const Pixel *s=&layers[layer][y*width+i];
    return {mix(s[0].color,s[1].color,t),s[0].a*(1.f-t)+s[1].a*t};
 }
};
static Capture view;
}
struct World{
  V lamp;
  float d0,d1,d2,delta;
  int city;
  World(float u){
    int frame=clamp((int)roundf(u*192),0,191);
    city=frame/24;
    square::view.init(city);
    delta=(frame%24-11.5f)/24.f;
    d0=80-24*delta;d1=80-69*delta;d2=80-106*delta;
    const V gold[8]={{255,183,110},{218,187,170},{147,216,247},{255,181,118},{241,122,72},{255,162,88},{255,98,78},{132,219,245}};
    lamp=gold[city];
  }
  inline V project(float x,float y,float ripple)const{
    const auto &s=square::view;
    float k=sat((y-595.f)*.052f);
    float row=y<=595.f?y:max(2.f,1189.f-y);
    x=clamp(x+k*ripple*.42f,-22.f,1940.f);
    V far=s.get(0,x+d0,row).color;
    auto bank=s.get(1,x+d1,row),front=s.get(2,x+d2,row);
    V c=front.color+(bank.color+far*(1.f-bank.a))*(1.f-front.a);
    c=mix(c,s.fog,.058f*sat((row-225.f)/340.f));
    c=c+V{4.3f,8.1f,18.f}*sat((462.f-row)/345.f);
    c=mix(c,c*V{.64f,.66f,.74f}+V{3,13,23},k);
    return c;
  }
  inline V radiance(float x,float y,int depth,int rz,float f)const{
    float u=fmodf(612.f-x*.24f+rz*.84f+depth*.92f+delta*75,557.f)+27.f;
    int v=clamp((int)(390+.64f*(y-455)+.091f*(x-856)),60,585);
    auto p=square::view.get(1,u+d1,v);
    V lit=p.color+square::view.get(0,u+d0,v).color*(1.f-p.a);
    return lit*(.25f*f);
  }
};
