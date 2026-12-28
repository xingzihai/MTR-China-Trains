// Prism second-unit close passes. Camera inertia follows the speed changes and the last platform hit.
// The camera moves behind independent typography. Input and output are BT.709 BGRA8.
#include "glass.cpp"
extern "C" void chase(B*out,const B*src,const float*p) {
 const float z=p[0],cx=p[1],cy=p[2],t=p[3]*.01745329f,dx=p[4],dy=p[5],r=p[6],wx=p[7],wy=p[8],roll=p[9],dark=p[10],st=p[11];
 const float cc=cosf(t)/z,ss=sinf(t)/z;
 float k=st>.01f?.19f:.07f;
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int y=0;y<H;++y){
  float v=(y-540.f)*.001852f;
  float x0=cx+ss*(y-cy-dy)-cc*(cx+dx),y0=cy+cc*(y-cy-dy)+ss*(cx+dx);
  float mast=wx+(y-540)*roll;
  float h=max(0.f,min(1.f,(y-729)*.004f));
  for(int x=0;x<W;x++) {
   const float u=(x-960.f)*.001041667f,rad=u*u+v*v;
   float a=x0+x*cc,b=y0-x*ss;
   C c=sample(src,a,b);
   float vig=.085f*rad+.08f*h;
   float edge=smooth((rad-.21f)*1.34f);
   float strength=(.07f+.67f*edge+.21f*h)*r;
   if(strength>.016f){
    // Outward exposure streaks, just long enough to sell the rapid changes in focal length.
    float l=(a-cx)*.005f*strength,m=(b-cy)*.005f*strength;
    C cover={0,0,0};
    for(int i=1;i<6;i++){
     int e=clamp(int(a-i*l+.5f),0,W-1),g=clamp(int(b-i*m+.5f),0,H-1);
     cover=cover+col(src+4*(g*W+e));
    }
    c=mix(c,cover*.2f,min(strength*.88f,.82f));
   }
   c=c*(1.044f-vig*(.40f+r*.73f)-dark);
   if(st>.02f) {
    // Pressure halo from the leading headlight.
    c=c+cream*(glow((y-655.f+x*.095f)*.022f)*.12f*st);
   }
   if(wy>0.f){
    // Steel near the lens. Rolling shutter widens the beam before the next shot.
    float q=(x-mast)/wy;
    float shell=smooth((1.64f-abs(q))*.947f);
    if(shell>0.001f){
     float tune=glow((q+.38f)*3.1f);
     C beam=night+C{33,15,12}*(.25f+tune)+cream*(.23f*glow((q+.93f)*9.f));
     beam=beam+cyan*(.57f*glow((y+12*q-715.f)*.025f)*glow((q-.46f)*2.4f));
     beam=beam+rust*(.27f*glow((q-.95f)*9));
     c=mix(c,beam,shell*.973f);
    }
   }
   put(out+(y*W+x)*4,c);
  }
 }
}
