// Atlas: eight independent panoramas in a two-column, four-row production sheet.
// The visible skyline lives in screen-space yaw at effectively infinity.
// Track furniture, wet ballast and moving trains are solved separately by lens.cpp.
struct World {
 const byte8* src;
 const int pitch=1254*3;
 int city;
 float scale,offsetX,offsetY,delta;
 V lamp,skyTint;
 World(const byte8 *data,float u):src(data){
   int frame=clamp((int)roundf(u*192),0,191);
   city=frame/24;
   src+=((city/2)*313*pitch+(city%2)*627*3);
   const float factor[8]={1.43f,1.43f,1.39f,1.48f,1.48f,1.44f,1.68f,1.75f};
   const float feet[8]={278,282,292,270,272,278,249,223};
   const float centre[8]={182,150,155,145,165,120,165,122};
   const float aim[8]={331,284,270,265,275,276,282,327};
   const float glide[8]={73,56,49,82,84,54,78,59};
   const V tint[8]={{1.03,.90,.95},{.98,.93,1.08},{.88,.98,1.1},{1.12,.92,.89},{1.03,.86,.86},{1.10,.91,.90},{1.,.89,1.05},{.81,1.01,1.03}};
   skyTint=tint[city];
   const V gold[8]={{255,183,110},{218,187,170},{147,216,247},{255,181,118},{241,122,72},{255,162,88},{255,98,78},{132,219,245}};
   lamp=gold[city];
   delta=(frame%24-11.5f)/24.f;
   scale=factor[city];
   offsetX=aim[city]-scale*centre[city]-glide[city]*delta;
   offsetY=573-scale*feet[city];
 }
 inline V light(float x,float y)const{
   x=clamp(x,4.f,619.8f);y=clamp(y,4.f,307.8f);
   const byte8 *p=src+int(y)*pitch+3*int(x);
   float fx=x-int(x),fy=y-int(y);
   return mix(mix(rgb(p),rgb(p+3),fx),mix(rgb(p+pitch),rgb(p+pitch+3),fx),fy);
 }
 inline V project(float x,float y,float ripple)const{
   // Tangential compression of the skyline on the receding right-hand side.
   float a=(x-offsetX)/scale;
   if(a>372.f) {
     float d=a-372;
     a=372+241*(d/(d+241));
     // Tangential compression only affects surfaces behind the carriage.
   }
   if(a<4.f)a=8.f-a;
   float b=(y-offsetY)/scale;
   V c;
   if(b<4.f){
      // Extend the sky above the original matte from the local storm clouds.
      float d=4.f-b;
      V cloud=light(436.f+74.f*sinf(.0047f*x-.002f*d),d*.66f+5.f);
      c=mix(light(a,4.f),cloud,sat(d*.12f));
      c=c*(1.f-.29f*sat(d*.009f));
   } else if(b>307.f) {
      float d=b-307;
      float t=sat(d*.029f);
      V reflection=light(a+t*ripple,307.-fmodf(d*.9f,242.f));
      c=reflection*(1.f-.71f*t)+V{11.f,26.f,44.f}*t;
   } else {
      c=light(a+ripple*.11f*sat((y-576.f)/29.f),b);
   }
   // Separate cloud bank for the upper right. Sample only clear cloud
   // columns in the same city matte, never extend a building facade.
   if(x>575.f&&y<536.f){
      const float cloudH[8]={42,137,147,150,111,133,104,143};
      float u=473.f+111.f*sinf(.0043f*x+delta*.043f+city+1.f);
      float v=5.4f+cloudH[city]*sat(y/479.f);
      V sky=light(u,v)*(.66f+.41f*sat(y/340.f))+V{20,24,33}*sat((y-235.f)/220.f);
      c=mix(c,sky,sat((x-575.f)/190.f)*sat((536.f-y)/107.f));
   }
   return (c*V{.89f,.84f,.88f}+V{8,9,16})*skyTint;
 }
 inline V radiance(float x,float y,int depth,int rz,float f)const{
   // Shift specular texture through the train's per-pixel reflection direction.
   float axis=rz*.84f+depth*.92f;
   float u=fmodf((590.f-x*.23f)+axis+delta*83,532.f)+48.f;
   float v=clamp(204.f+.47f*(y-465.f)+.088f*(x-820.f),9.f,289.f);
   return light(u,v)*V{.92f,.84f,.80f}*(f*.235f);
 }
};
