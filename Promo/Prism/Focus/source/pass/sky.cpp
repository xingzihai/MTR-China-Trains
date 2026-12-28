// Sky and lake for an RGBA geometry pass. Spaces left open below the horizon
// see inverted silhouettes with moving, quantized specular waves.
extern "C" void horizon(const byte8 *fbo,byte8 *result,int tile,float phase){
 const V zen[]={{49,80,139},{66,137,202},{85,168,185},{36,139,202},{67,151,199},{116,115,173},{65,159,211},{104,71,143}};
 const V horiz[]={{254,191,153},{255,222,202},{254,224,166},{208,232,231},{255,212,143},{255,175,109},{255,221,148},{255,129,83}};
 const V water[]={{27,67,82},{85,142,194},{44,135,133},{32,123,168},{81,121,122},{62,103,144},{45,134,106},{108,64,116}};
 const int lampx[]={360,542,127,157,426,157,338,263};
 const int lampy[]={170,265,125,141,174,178,152,465};
 const int radius[]={38,44,56,40,47,63,61,61};
 int sx=lampx[tile],sy=lampy[tile],r=radius[tile];
 const float off=(phase-11.5f)*2.1f;
 for(int y=0;y<880;y++){
   float t=sat(1.f-y/596.f);
   V sky=mix(horiz[tile],zen[tile],sqrtf(t));
   bool lower=y>596;
   int yr=y;
   float crest=0;int dx=0;
   if(lower){
    float d=float(y-596);
    yr=clamp(1192-y+int(6.f*sinf(y*1.1f+phase*.053f)),1,591);
    dx=int((3.f+.012f*d)*sinf(y*.91f+phase*.079f));
    crest=glow(cosf(.521f*y-phase*.07f)*4.35f);
   }
   for(int x=0;x<1920;x++){
    const byte8 *p=fbo+4*((879-y)*1920+x);
    byte8 *out=result+3*(y*1920+x);
    float alpha=p[3]/255.f;
    V v=rgb(p);
    if(alpha<.999f){
     V base;
     if(!lower){
      float a=abs(x-sx),b=abs(y-sy);
      float gleam=glow(a*.0056f)*glow(b*.0056f);
      base=sky+V{105,94,52}*gleam;
      if(a<r&&b<r)base=V{255,255,199};
     }else{
      float spec=glow((x-sx+dx*21)*.0071f)*(.19f+crest*.61f);
      int xx=clamp(x+dx,1,1918);
      V reflection=rgb(result+3*(yr*1920+xx));
      float rip=.048f*sinf(y*2.12f+x*.064f-phase*.083f);
      base=mix(water[tile]*(1.f+rip),reflection,.42f+crest*.17f)+horiz[tile]*(spec*.56f);
     }
     v=v+base*(1.f-alpha);
    }
    out[0]=min(255.f,v.r);out[1]=min(255.f,v.g);out[2]=min(255.f,v.b);
   }
 }
}
