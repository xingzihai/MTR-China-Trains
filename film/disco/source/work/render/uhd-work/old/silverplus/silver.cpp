// Pair the screen print and each negative with the camera-space geometry alpha.
#include "glass.cpp"
static C blockprint(C c,float x,float y,float grain,bool stock){
 float v=lum(c);
 const C navy={52,34,25}, scarlet={35,60,218}, buff={123,185,251},ivory={182,230,253},turquoise={152,148,42};
 float h=f((x+.4f*y)/7.5f)-.5f,j=f((y-.4f*x)/7.5f)-.5f;
 float dots=sat(14*(.092f-h*h-j*j));
 C mid=stock?scarlet:turquoise;
 C ink=mix(mix(mix(navy,mid,smooth((v-52.f)/20.f)),buff,smooth((v-85.f)/42.f)),ivory,smooth((v-149.f)/32.f));
 if(!stock&&c.r>c.g*1.29f)ink=scarlet;
 ink=mix(ink,navy,dots*(v>72?.23f:.49f));
 return mix(ink,c,.25f)+C{14,17,22}*grain;
}
inline C panel(const B*sky,int y,float x,C prior,bool far){
 x=clamp(x*2.f+.5f,0.f,4606.99f); int i=int(x);float u=x-i;
 auto p=sky+4*(y*4608+i);
 if(!far&&p[3]==0&&p[7]==0)return prior;
 if(p[3]==255&&p[7]==255)return mix(col(p),col(p+4),u);
 return mix(mix(prior,col(p),p[3]/255.f),mix(prior,col(p+4),p[7]/255.f),u);
}
extern "C" void expose(B *src,B *sky,const B *veh,float q,int pad,int cell){
 float k=q-24;
 bool film=q>=24&&q<96+pad;
 float z,roll,cx,cy;
 if(q<24){
  z=1.045+.35*powf(1.-sat(q/22.f),2);roll=-1.4*(1-q/24.f);cx=843;cy=512;
 }else if(film){
  z=1.015+.022*powf(sinf(k*.021f),2);roll=.14f*sinf(k*.052f);cx=860;cy=437;
 }else{
  float t=(q-96-pad)/96.f;
  z=1.05+.18*smooth(t)+.05*powf(1-sat((fmodf(q,48.f))/9.f),2);roll=-.64f+2.2f*t;cx=790;cy=522;
 }
 const float cc=cosf(.017453293f*roll)/z,ss=sinf(.017453293f*roll)/z;
 float burn=2550.f*smooth(1.f-(96+pad-q)/13.f)-331.f;
 float jiggle=3.f*(rand2(k/3,17)-.5f);
 float printX=-400+2770.f*smooth((q-51-pad)/16.f);
 float dust=1313*rand2(q/12,16);
 float start=-390+2600*smooth((q-15)/9.f);
 static constexpr float speed[12]={3.8,5.2,8.8,4.8,5.5,3.7,8.7,5.0,3.5,6.2,7.6,3.6};
 static constexpr float exposure[12]={1.04,.98,.94,1.08,1.04,1.03,.92,.93,1.01,.90,.91,.99};
 const float lux=exposure[cell];
 const float move=(fmodf(q,24.f)-11.5f)*speed[cell];
 float kick=powf(sat(1-(fmodf(q,24.f))/10.f),2);
 const C halo=(cell==10||cell==6||cell==9||cell==5)?C{74,181,246}:C{246,178,143};
 const float source=(cell==8?320:cell==10?208:cell==9?273:cell==6?333:cell==5?456:cell==11?318:cell==3?270:320);
 const float axis=source+move;
 #pragma omp parallel for num_threads(4) schedule(static)
 for(int Y=0;Y<1606;Y++){float y=Y*.5f-.25f;
  float jitter=film?jiggle+.2f*sinf(y*.015f+k*.07f):0;
  float bx=cx+ss*(y-cy)-cc*cx+jitter,by=cy+cc*(y-cy)+ss*cx+(film?1.1f*jiggle:0);
  float cut=burn+.22f*(y-540)+25*sinf(y*.008)+11*cosf(y*.05);
  float sk=film&&fmodf(k,24.f)>20&&k<60+pad?4+17*pow((fmodf(k,24.f)-20),2):-100;
  for(int X=0;X<W;X++){float x=X*.5f-.25f;
   float a=1.-smooth((y+.067f*x-685.f)/96.f);
   if(a<.0001f)continue;
   int i=4*(X+W*Y);
   C c=col(src+i);
   int vx=clamp((int)(2*(bx+x*cc)+1.f),0,W-1),vy=clamp((int)(2*(by-x*ss)+1.f),0,H-1);
   float train=veh[(vy*W+vx)*4+3]/255.f;
   // Suspended stock rides in the overhead box beam: the original camera
   // rendered that beam with its background, so restore the same ray hit.
   if((!pad&&cell==3)||(pad&&(cell==5||cell==7))){
    float yaw=atanf(8.9f/11.7f)-atanf(335.f/2500.f), dx=cosf(yaw)*(vx*.5f-959.75f)/2500.f-sinf(yaw);
    float h=(596.75f-vy*.5f)/2500.f/dx;
    if(1.60f+(-.9f-8.9f)*h>=4.f&&1.60f+(.91f-8.9f)*h<=5.24f)train=1.f;
   }
   // Distant plane rolls with the camera. Near the foot of the plate,
   // allow higher parallax; shutter trails are integrated sub-pixel.
   float near=smooth((y-522.f)/272.f);
   float tx=192+x+(x-645.f)*(.62f*(cc-1.f))+ss*(y-340.f)+jitter;
   int ty=int(1+2*clamp(y+(.44f*(cc-1.f))*(y-390.f)-ss*(x-655.f)+jitter*.62f,1.f,815.f));
   float rush=move*(1.f+.09f*near);
   constexpr int stride=4608*1640*4;
   C plate=panel(sky,ty,tx-rush*.26f,C{},true);
   plate=panel(sky+stride,ty,tx-rush,plate,false);
   plate=panel(sky+stride*2,ty,clamp(tx-rush*1.73f,0.f,2302.f),plate,false);
   float dark=(.37f+.63f*smooth(y/177.f))*(1.f-.36f*near);
   float grain=rand2(X,Y+H*(int(q)/2))-.5f;
   C background=plate*(dark*lux*1.02f)+C{15,9,8}+C{7,7,7}*grain;
   background=background+halo*(glow((x-axis)/293.f)*glow((y-196.f)/275.f)*(.14f+.11f*kick));
   if(film&&min(x,1919.f-x)<59)continue;
   float old=film?1.-smooth((cut-x+87)/171):q<24?smooth((start-x+.245f*(y-540))/108):0;
   float wave=printX+.216f*(y-540)+grain*18.f;
   float graphic=q>=48&&q<96+pad?old*smooth((wave-x+73)/170):0.f;
   C gray=mix(C{17,17,17},C{200,229,246},sat((lum(background)-6)*.0048));
   gray=gray+C{16,18,20}*grain;
   C bg=mix(background,gray,old);
   if(graphic>.001)bg=mix(bg,blockprint(background,x,y,grain,false),graphic*.74f);
   if(film&&cut>-331)bg=bg+rust*(.98*glow((x-cut)*.005f))+cream*(.78*glow((x-cut)*.016f));
   C fg=c;
   if(!film){
    // A low secondary exposure across window gloss and paint.
    float glint=glow((x-(axis+fmodf(q,24.f)*34))/154.f);
    fg=mix(fg,fg*C{.87f,.97f,1.04f},cell==10||cell==6?.79f:.21f);
    fg=fg+halo*(.12f*glint*glow((y-341.f)/180.f))+plate*((.024f+.022f*glint)*glow((y-393.f)/160.f));
   }
   if(graphic>.001f){
    C inked=blockprint(c,x,y,grain,true);
    if(vx>4&&vy>4&&vx<W-5&&vy<H-5){
     const B*p=veh+4*(vy*W+vx);
     float edge=fabsf(lum(col(p-16))-lum(col(p+16)))+fabsf(lum(col(p+16*W))-lum(col(p-16*W)));
     inked=mix(inked,C{52,25,17},sat(edge/145.f)*.73f);
    }
    fg=mix(c,inked,graphic*.89f);
   }
   if(!film&&old>0)fg=mix(c,mix(C{20,20,20},C{198,222,238},lum(c)*.004f),old);
   C comp=mix(bg,fg,train);
   if(film){
    comp=comp+cream*(.070f*glow((x-dust-jiggle)*1.3f))+rust*(.082f*glow((x-198.f)/116.f)*glow((y-319.f)/319.f));
   }
   if(film&&y>=sk&&y<sk+9)comp=C{16,10,6};
   if(q>50+pad&&q<70+pad)comp=comp+cream*(.88f*glow((x-wave)*.122f))+rust*(.67f*glow((x-wave)*.025f));
   if(q>14&&q<24)comp=comp+rust*(.75f*glow((x-start-.245f*(y-540))*.012f));
   if(q>184+pad){float wx=960+(q-193-pad)/40.f*6700;comp=mix(comp,c,1-smooth((fabsf(wx-x)-157)/139.f));}
   put(src+i,mix(c,comp,a));
  }
 }
}
