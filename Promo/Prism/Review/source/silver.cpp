// Pair the screen print and each negative with the camera-space geometry alpha.
#include "glass.cpp"
static C blockprint(C c,int x,int y,float grain,bool stock){
 float v=lum(c);
 const C navy={52,34,25}, scarlet={35,60,218}, buff={123,185,251},ivory={182,230,253},turquoise={152,148,42};
 float h=f((x+.4f*y)/7.5f)-.5f,j=f((y-.4f*x)/7.5f)-.5f;
 float dots=sat(14*(.092f-h*h-j*j));
 C mid=stock?scarlet:turquoise;
 C ink=v<62?navy:v<106?mid:v<165?buff:ivory;
 if(!stock&&c.r>c.g*1.29f)ink=scarlet;
 ink=mix(ink,navy,dots*(v>72?.23f:.49f));
 return mix(ink,c,.25f)+C{14,17,22}*grain;
}
extern "C" void expose(B *src,B *sky,const B *veh,int q,int pad){
 int k=q-24;
 bool film=q>=24&&q<96+pad;
 float z,roll,cx,cy;
 if(q<24){
  z=1.045+.35*powf(1.-sat(q/22.f),2);roll=-1.4*(1-q/24.f);cx=843;cy=512;
 }else if(film){
  z=1.015+.022*powf(sinf(k*.021f),2);roll=.14f*sinf(k*.052f);cx=860;cy=437;
 }else{
  float t=(q-96-pad)/96.f;
  z=1.05+.18*smooth(t)+.05*powf(1-sat((q%48)/9.f),2);roll=-.64f+2.2f*t;cx=790;cy=522;
 }
 const float cc=cosf(.017453293f*roll)/z,ss=sinf(.017453293f*roll)/z;
 float burn=2550.f*smooth(1.f-(96+pad-q)/13.f)-331.f;
 float jiggle=3.f*(rand2(k/3,17)-.5f);
 float printX=-400+2770.f*smooth((q-51-pad)/16.f);
 float dust=1313*rand2(q/12,16);
 float start=-390+2600*smooth((q-15)/9.f);
 int move=round((q%24-12)*1.64f);
 for(int y=0;y<803;y++){
  float jitter=film?jiggle+.2f*sinf(y*.015f+k*.07f):0;
  float bx=cx+ss*(y-cy)-cc*cx+jitter,by=cy+cc*(y-cy)+ss*cx+(film?1.1f*jiggle:0);
  float cut=burn+.22f*(y-540)+25*sinf(y*.008)+11*cosf(y*.05);
  float sk=film&&k%24>20&&k<60+pad?4+17*pow((k%24-20),2):-100;
  for(int x=0;x<W;x++){
   float a=1.-smooth((y+.067f*x-685.f)/96.f);
   if(a<.0001f)continue;
   int i=4*(x+W*y);
   C c=col(src+i);
   int vx=clamp((int)(bx+x*cc),0,W-1),vy=clamp((int)(by-x*ss),0,H-1);
   float train=veh[(vy*W+vx)*4+3]/255.f;
   // Suspended stock rides in the overhead box beam: the original camera
   // rendered that beam with its background, so restore the same ray hit.
   if((!pad&&q/24==3)||(pad&&(q/24==5||q/24==7))){
    float yaw=atanf(8.9f/11.7f)-atanf(335.f/2500.f), dx=cosf(yaw)*(vx-959.5f)/2500.f-sinf(yaw);
    float h=(596.5f-vy)/2500.f/dx;
    if(1.60f+(-.9f-8.9f)*h>=4.f&&1.60f+(.91f-8.9f)*h<=5.24f)train=1.f;
   }
   float dark=.45f+.55f*smooth(y/188.f);
   C background=col(sky+(y*2130+100+x-move)*3)*dark;
   if(film&&min(x,W-1-x)<59)continue;
   float grain=rand2(x,y+H*(q/2))-.5f;
   float old=film?1.-smooth((cut-x+87)/171):q<24?smooth((start-x+.245f*(y-540))/108):0;
   float wave=printX+.216f*(y-540)+grain*18.f;
   float graphic=q>=48&&q<96+pad?old*smooth((wave-x+73)/170):0.f;
   C gray=mix(C{17,17,17},C{200,229,246},sat((lum(background)-6)*.0048));
   gray=gray+C{16,18,20}*grain;
   C bg=mix(background,gray,old);
   if(graphic>.001)bg=mix(bg,blockprint(background,x,y,grain,false),graphic);
   if(film&&cut>-331)bg=bg+rust*(.98*glow((x-cut)*.005f))+cream*(.78*glow((x-cut)*.016f));
   C fg=c;
   if(graphic>.001f){
    C inked=blockprint(c,x,y,grain,true);
    if(vx>2&&vy>2&&vx<W-3&&vy<H-3){
     const B*p=veh+4*(vy*W+vx);
     float edge=fabsf(lum(col(p-8))-lum(col(p+8)))+fabsf(lum(col(p+8*W))-lum(col(p-8*W)));
     inked=mix(inked,C{52,25,17},sat(edge/145.f)*.73f);
    }
    fg=mix(c,inked,graphic*.89f);
   }
   if(!film&&old>0)fg=mix(c,mix(C{20,20,20},C{198,222,238},lum(c)*.004f),old);
   C comp=mix(bg,fg,train);
   if(film&&y>=sk&&y<sk+9)comp=C{16,10,6};
   if(q>50+pad&&q<70+pad)comp=comp+cream*(.88f*glow((x-wave)*.122f))+rust*(.67f*glow((x-wave)*.025f));
   if(q>14&&q<24)comp=comp+rust*(.75f*glow((x-start-.245f*(y-540))*.012f));
   if(q>184+pad){float wx=960+(q-193-pad)/40.f*6700;comp=mix(comp,c,1-smooth((fabsf(wx-x)-157)/139.f));}
   put(src+i,mix(c,comp,a));
  }
 }
}
