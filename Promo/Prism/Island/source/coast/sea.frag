#version 330
in vec2 uv;
uniform vec3 D,X,Y,viewpoint,zenith,horizon,sunDir;
uniform float openSea;
out vec4 rgba;
void main(){
 vec3 v=normalize(D+(uv.x*2.-1.)*X+(uv.y*2.-1.)*Y);
 float h=v.y;
 vec3 color=mix(horizon,zenith,smoothstep(-.04,.28,h));
 color=mix(color,zenith*.59,smoothstep(.26,.61,h));
 float s=length(v-sunDir);float disk=max(abs(v.y-sunDir.y),abs(dot(v.xz,vec2(sunDir.z,-sunDir.x))));
 float u=clamp(1.3-1.4*zenith.b+.5*horizon.r,.17,.89);
 color+=vec3(1.,.68,.34)*u*(.53/(1.+49.*s*s)+.66/(1.+1950.*s*s)+.72*(1.-smoothstep(.025,.026,disk)));
 if(h<-.001){
  vec2 p=viewpoint.xz+v.xz*(viewpoint.y+10.)/-h;
  vec2 q=floor(p*vec2(1.75,2.5));
  float l=sin(dot(q,vec2(1.47,14.6)))+sin(dot(q,vec2(6.58,.37)));
  float a=length(v.xz-sunDir.xz);
  float r=1./(1.+128.*a*a);
  float tx=sin(3.7*p.y+.41*sin(p.x*3.))*.5+.5*sin(p.y*6.1+3.*sin(p.x*2.));
  vec3 lake=mix(horizon*.65,vec3(.06,.276,.376)+zenith*.24,smoothstep(.04,.55,-h));
  lake+=vec3(.04,.062,.10)*(.38*l+.8*tx);
  lake+=r*(.4+.35*l+.14*tx)*vec3(1.,.68,.38);
  lake=mix(lake,mix(vec3(.22,.64,.79),vec3(.039,.33,.49),smoothstep(.04,.26,-h))+vec3(.14,.18,.2)*(.33*l+.48*tx)+r*vec3(.316,.18,.09),openSea*.83);
  color=mix(color,lake,smoothstep(.003,.035,-h));
 }
 rgba=vec4(color,0.);
}
