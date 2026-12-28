#version 330
in vec3 tint,coord,loc;flat in float glow;uniform sampler2DShadow shadows;
uniform float mirror;
uniform vec3 eye,sky;
layout(location=0)out vec4 rgba;
layout(location=1)out float id;
void main(){
 if(abs(coord.x+2.9)<10.1 && abs(coord.z-eye.z)<113.)discard;
 vec3 c=tint;
 vec3 sh=vec3((loc.x-1.1*loc.y)/204.,(loc.z-.62*loc.y+158.)/200.,-loc.y/99.)*.5+.5;
 float occl=texture(shadows,sh-vec3(0.,0.,.00175));
 c*=mix(vec3(.56,.66,.84),vec3(1.),max(occl,glow));
 c+=vec3(.051,.022,.011)*glow;
 vec3 t=floor(loc*2.0);
 float rnd=fract(52.982*fract(dot(t,vec3(.06711056,.00583715,.016372))));
 c*=.956+.087*rnd;
 if(mirror<0.){
  vec2 w=eye.xz+(coord.xz-eye.xz)*((eye.y+12.)/(eye.y-coord.y));
  float a=sin(w.y*3.79+sin(3.*w.x))+sin(1.5*w.y+5.*sin(.59*w.x-w.y));
  c=mix(vec3(.045,.146,.23)+.17*sky,c*vec3(.77,.77,.93),.49+.102*a);
  c+=vec3(.037,.043,.056)*(rnd+a*.42);
 }
 rgba=vec4(c,0.);
 id=0.;
}
