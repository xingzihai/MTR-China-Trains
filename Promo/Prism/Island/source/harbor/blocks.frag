#version 330
uniform float ref;
in vec3 local;
in vec3 tint;
flat in int detail;
out vec4 rgba;
float rnd(vec2 p){
 vec3 f=fract(p.xyx*vec3(.1031,.103,.0973));
 f+=dot(f,f.yzx+32.81);
 return fract((f.x+f.y)*f.z);
}
void main(){
 vec3 c=tint;
 vec2 v=vec2(local.x+.979*local.z,local.y);
 if(detail==2||detail==3){
  vec2 pixel=v*vec2(1.11,.67);
  vec2 q=fract(pixel);
  float n=rnd(floor(pixel));
  float u=rnd(floor(pixel*vec2(.24,1.)));
  float m=step(.16,q.x)*step(q.x,.87)*step(.21,q.y)*step(q.y,.79);
  vec3 lit=(detail==2?vec3(1.,.62,.29):vec3(.33,.76,.95))*(.46+.52*n);
  if(n>.96)lit=vec3(1.,.89,.62);
  if(n>.42&&u>.37)c=mix(c,lit,m*.91);
  else c*=1.+m*(n-.5)*.41;
 }else if(detail==4){
  vec2 p=v*vec2(1.27,2.52);
  p.x+=floor(p.y)*.5;
  c*=.81+.32*rnd(floor(p));
  c*=fract(p.x)<.044||fract(p.y)<.083?.82:1.;
 }else if(detail==0){
  c*=.96+.08*rnd(floor(local.xz*2.+local.y*2.1));
 }
 rgba=vec4(c,1.-ref*.75);
}
