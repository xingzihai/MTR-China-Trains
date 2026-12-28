#version 330
uniform vec3 D,X,Y,sun;
uniform int stage;
in vec2 uv;
out vec4 rgba;
void main(){
 vec3 v=normalize(D+X*(uv.x*2.-1.)+Y*(uv.y*2.-1.));
 bool down=v.y<0.;
 v.y=abs(v.y);
 vec3 horizon[4]=vec3[4](vec3(1.,.73,.37),vec3(1.,.69,.54),vec3(.96,.49,.48),vec3(.61,.33,.58));
 vec3 sky[4]=vec3[4](vec3(.96,.32,.20),vec3(.88,.24,.38),vec3(.48,.28,.52),vec3(.18,.17,.4));
 vec3 deep[4]=vec3[4](vec3(.34,.16,.47),vec3(.22,.11,.36),vec3(.08,.11,.29),vec3(.024,.052,.18));
 vec3 c=mix(horizon[stage],sky[stage],smoothstep(.0,.17,v.y));
 c=mix(c,deep[stage],smoothstep(.06,.29,v.y));
 float s=length(v-sun);
 float sx=dot(v.xz,vec2(-sun.z,sun.x));
 float q=max(abs(sx),abs(v.y-sun.y));
 float warm=clamp(1.-float(stage)*.33,0.,1.);
 c+=mix(vec3(.15,.45,.98),vec3(1.,.51,.14),warm)*(.23/(1.+55.*s*s)+.54/(1.+811.*s*s));
 float scale=stage==3?.019:.024;
 c+=mix(vec3(.41,.79,1.),vec3(1.,.91,.81),warm)*(1.-smoothstep(scale,scale+.001,q));
 if(stage>=2){
  vec2 r=floor(vec2(atan(v.x,-v.z),v.y)*330.);
  float noise=fract(sin(dot(r,vec2(.934,35.028)))*913.32);
  c+=.34*smoothstep(.075,.24,v.y)*step(.998,noise);
 }
 rgba=vec4(c,down?.41:.59);
}
