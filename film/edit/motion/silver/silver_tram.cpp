// SPDX-License-Identifier: AGPL-3.0-only
// 24-frame insert between two shots of the same travelling block print.
#include "silver.cpp"
#include <cstdio>
#include <cassert>
#include <vector>
int main(){
 std::vector<B> src(4*W*H),out(src.size()),alpha(W*H);
 FILE* mask=fopen("train.mask","rb"); assert(mask);
 assert(fread(alpha.data(),1,alpha.size(),mask)==alpha.size());fclose(mask);
 for(int i=0;i<24;++i){
  char name[80];sprintf(name,"frame-%02d.rgba",i);
  FILE* fp=fopen(name,"rb");assert(fp);
  assert(fread(src.data(),1,src.size(),fp)==src.size());fclose(fp);
  for(int j=0;j<W*H;++j)swap(src[j*4],src[j*4+2]);
  // Match the previous shot's optical gate at k=71 and the next one at 72.
  // Feed two complete perforations so the original sprocket cadence lands on time.
  int k=72+i;
  float phase=71.5f+sin((i+.5f)*3.14159265f/24.f)*2.7f;
  float z=1.015f+.022f*powf(sinf(phase*.021f),2);
  float roll=.14f*sinf(phase*.052f);
  optics(out.data(),src.data(),1,k,153,z,roll,860,437,1.,2);
  float cc=cosf(.017453293f*roll)/z,ss=sinf(.017453293f*roll)/z;
  float jiggle=3.f*(rand2(k/3,17)-.5f);
  #pragma omp parallel for num_threads(2) schedule(static)
  for(int y=0;y<H;++y){
   float jitter=jiggle+.2f*sinf(y*.015f+k*.07f);
   float bx=860+ss*(y-437)-cc*860+jitter;
   float by=437+cc*(y-437)+ss*860+1.1f*jiggle;
   for(int x=0;x<W;++x){
    int j=x+y*W;
    B* o=out.data()+j*4;
    float l=min(x,W-1-x);
    float grain=rand2(x,y+H*(k/2))-.5f;
    if(l<58.f){
     float t=abs(f((y+72*7+i*(225.f/25.f))/109.f)-.5f)*109;
     float hole=smooth((16-abs(l-28))*.53)*smooth((20-t)*.73);
     C c=mix(C{8,12,15},C{134,203,245},hole*(.59f+grain*.024f));
     put(o,c+rust*(.52f*glow((l-50)/5.7f)));
     continue;
    }
    float vx=bx+x*cc,vy=by-x*ss;
    C raw=sample(src.data(),vx,vy);
    int px=clamp(int(vx),2,W-3),py=clamp(int(vy),2,H-3);
    float a=alpha[py*W+px]*(1.f/255);
    C orig=col(o);
    // The surrounding screen-printed cars have black shadows, warm ivory and red inks.
    C stock=blockprint(orig,x,y,grain,true);
    const B* ptr=src.data()+(px+py*W)*4;
    float edge=abs(lum(col(ptr-8))-lum(col(ptr+8)))+abs(lum(col(ptr-8*W))-lum(col(ptr+8*W)));
    stock=mix(stock,C{52,25,17},sat(edge/145.f)*.73f);
    stock=mix(orig,stock,.88f);
    // Keep the distinctive yellow-green stripe in the amber register.
    float lime=sat((raw.g-raw.b-38.f)*.024f)*sat((raw.g-90)*.02f);
    stock=mix(stock,mix(raw,C{74,175,169},.35f),.55f*lime);
    C base=raw*(1.05f-.26f*smooth((y-475.f)/245.f))+C{15,9,8};
    C bg=mix(C{17,17,17},C{200,229,246},sat((lum(base)-6)*.0048f))+C{16,18,20}*grain;
    bg=mix(bg,blockprint(base,x,y,grain,false),.74f);
    C print=mix(bg,stock,a);
    float shade=1.f-smooth((y+.067f*x-685.f)/96.f);
    print=print+cream*(.070f*glow((x-1313*rand2(k/12,16)-jiggle)*1.3f))+rust*(.082f*glow((x-198.f)/116.f)*glow((y-319.f)/319.f));
    put(o,mix(orig,print,shade));
   }
  }
  assert(fwrite(out.data(),1,out.size(),stdout)==out.size());
 }
}
