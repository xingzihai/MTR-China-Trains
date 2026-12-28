// Project the 2 × 7 AI-painted plates into the moving camera; preserve
// the geometry, shutter, paper, optical lights and vehicle normal maps.
constexpr int AS=1254;
static inline C art(const U* atlas,int p,float x,float y){
 static constexpr int y0[]={0,179,357,537,716,895,1074,1254};
 float u=clamp(x,0.f,1.f)*620+3.f+(p&1)*627;
 float v=clamp(y,0.f,1.f)*(y0[p/2+1]-y0[p/2]-6)+2.f+y0[p/2];
 int xx=int(u),yy=int(v); u-=xx;v-=yy;
 const U *a=atlas+(xx+yy*AS)*3;
 auto b=a+AS*3;
 return mix(mix(read(a),read(a+3),u),mix(read(b),read(b+3),u),v);
}
extern "C" void plate(U *dest,const U *atlas,int p,int start){
 float top=p==2 ? 292:p==1 ? 304:196;
 for(int y=0;y<H;y++){
  const float dy=(y-top)/(658.f-top);
  const float a=std::max(0.f,dy-1.f);
  const float ripple=sinf(y*.81f)+.64f*cosf(y*.41f)+.3f*cosf(y*2.361f);
  for(int x=0;x<2016;x++){
   int j=y*8192+((x+start)&8191);
   float yk=dy-std::min(dy,0.f)*1.29f;
   if(dy>1)yk=1.f-(dy-1.f)*.64f;
   float u=x/2016.f+.002f*ripple*a;
   if(p==2) u=(x-227.f)/1252.f;
   if(p==1) u=(x-261.f)/1488.f;
   if(p==3) u=(x-127.f)/2016.f;
   if(u>1)u=2-u;
   C base=art(atlas,p,fabsf(u),yk);
   if(u<0)base=mix(base,C{27,45,75},sat(-u*9));
   if(dy<0)base=mix(base,C{20,27,64},smooth(-dy*5));
   if(dy>1)base=base*(.54f+.12f*ripple)+C{0,9,26};
   if(p==2)base=base*C{1.12f,1.05f,1.11f};
   write(dest+j*3,base);
  }
 }
}
inline C backdrop(const U* atlas, int place, float x,float y, float phase,float t,float speed, float wave,float thread,float n,float dirt){
 // Larger displacements for the river and reeds. Vertical offsets keep the
 // upper corners of the skyline clear of the watermark and cool roof lights.
 const float top=(place==7||place==8||place==11||place==12)?96.f:56.f;
 const float a=(y-top)/(613-top);
 float zf=1.f+.014f*(phase-.5f);
 const float d=(phase-.5f)*speed*.40f;
 float u=(x+90-d*4.15f)/2120.f;
 float v=(a-.73f)/zf+.73f;
 if(v<0.f)v=0.f;
 C base;
 if(y<612){
  base=art(atlas,place,u,v);
  if(a<0){
   C hue=place==11?C{200,132,124}:place==12?C{232,173,105}:place==8?C{203,209,196}:paper;
   base=mix(base,hue,smooth(-a*10.f));
  }
  float veil=gloss((y-538.f+dirt*.138f)/44.f);
  base=mix(base,paper,veil*.063f);
 }else{
  float q=y-612;
  float w=.0017f*(1.f+q*.006f);
  float rx=u+w*(thread+.71f*wave+.257f*n);
  float ry=1.f-q*.00125f+wave*.0037f;
  base=art(atlas,place,rx,ry);
  const C fog=place==10?C{64,138,170}:C{125,138,134};
  base=mix(base,fog,smooth(q*.013f)*sat(.38f+wave*.086f+thread*.046f));
  float spec=gloss((x-345.f)/(57.f+q*.13f))*sat(.30f+wave*.30f+n*.35f);
  base=mix(base,ivory,spec*.21);
 }
 const float vig=gloss((y-375.f)/715.f);
 C dye=mix(C{14,30,29},base,sat(lum(base)/73.f+.45f));
 return (dye*1.06f+C{2,0,0})*(.83f+.17f*vig);
}
