#include "glass.cpp"
// Pixel colour → two-colour technical pen. Snap to the integer pixel grid.
extern "C" void digital(B*o, const B*s, float a){
 for(int y=0;y<H;y+=5){
  for(int x=0;x<W;x+=5){
   int u=x/5,v=y/5;
   float split=a*545-79-(u+.19f*v+22.f*rand2(u/4,v/4)+4*rand2(u/2,v/2));
   float sweep=smooth((split+14)/23);
   C c=col(s+4*((y+2)*W+x+2));
   if(split < -14)continue;
   auto e=[&](int j,int k){
    C b=col(s+4*((y+2+5*k)*W+x+2+j*5));return abs(b.b-c.b)*.31f+abs(b.g-c.g)*.56f+abs(b.r-c.r)*.28f;
   };
   float ed=0;
   if(v>0&&u>0&&v<215&&u<383)ed=max(e(0,-1),e(-1,0));
   float v1=lum(c)/255;
   C ink=C{40,20,7}+C{79,48,16}*v1+cyan*sat((ed-11)*.009f);
   if(ed>103)ink=mix(ink,paper,.68);
   float q=glow(split*.22f);
   C clr=mix(c,ink,sweep)+(rand2(u/3,v/3)>.8?cream:cyan)*q*.97f;
   if(split>0&&split<29&&rand2(u/2,v/2)>.966)clr=paper*.95;
   for(int k=0;k<5;k++)for(int j=0;j<5;j++){
    int i=4*((y+k)*W+x+j);
    float g=(((x+j)%48<=1||(y+k)%48<=1)?.213f:.0f)*sweep;
    put(o+i,clr+cyan*g);
   }
  }
 }
}
extern "C" void reveal(B*o,const B*s,float a){
 // A blocky scan clears on the new locomotive. Keep the HUD out of this pass.
 for(int y=100;y<957;y++){
   float f=smooth((y-101)/56.f)*smooth((942-y)/83.f);
   for(int x=0;x<W;x++){
     int i=4*(W*y+x);
     float q=x+y*.22f-a*2570.f+120.f+62.f*rand2(x/26,y/26);
     if(q<-72)continue;
     auto u=[&](int offset){return lum(col(s+i+offset));};
     C c=col(s+i);float d=u(0);
     float edge=max(abs(u(W*8)-d),abs(u(-W*8)-d));
     if(x>=3&&x<W-3)edge=max(edge,max(abs(u(12)-d),abs(u(-12)-d)));
     C b=blue+c*.205f+C{215,207,154}*sat(edge*.017f)+cyan*(((x%48)<2||(y%48)<2)?.19f:.0f);
     put(o+i,mix(c,b+cream*glow(q*.027f),f*smooth((q+72)*.009f)));
   }
 }
}
