// Sky panels sampled in lens space, with the yaw and own travelling distance of the camera.
// UVs inside each painting are guarded across all four edges to avoid cross-talk.
struct Atlas {
 const byte8 *source;
 int plate;
 float ox,oy,rx,ry;
 Atlas(const byte8 *s,int p,float u):source(s),plate(p){
   const float scale[]={.251,.249,.240,.247,.237,.249,.241,.250,.252,.247};
   const float h[]={.328f,.31f,.322f,.325f,.317f,.346f,.305f,.294f,.307f,.299f};
   const int left[]={5,10,8,9,11,9,15,12,10,10};
   const int top[]={4,9,6,15,9,6,8,10,8,8};
   const int y[]={0,306,613,921,1229};
   ox=(p%2)*512+left[p]+11.f*u;
   oy=y[p/2]+top[p];rx=scale[p];ry=h[p];
 }
 V read(float x,float y)const{
  int ix=int(x),iy=int(y);
  float f=x-ix,g=y-iy;
  const byte8 *p=source+(ix+iy*1024)*3;
  return mix(mix(rgb(p),rgb(p+3),f),mix(rgb(p+3072),rgb(p+3075),f),g);
 }
 V skyat(int i,int j)const{
   float x=ox+rx*i;
   float y=min(oy+ry*j,float(plate/2*307+302));
   V b=read(x,y);
   float d=sat((j-570)*.0028f);
   return b*V{.96f,.965f,.989f}*(1-d*.57f)+V{5,9,16}*d;
 }
 V sample(int x,int y,float u)const{
   float i=ox+(.5f+.48f*sinf(x*.003f+y*.007f-1.6f*u))*450;
   float j=oy+67+82*sat((y-93)*.0018f);
   return read(i,j);
 }
};
