#version 330
in vec3 pos,sz;
in vec4 pigment;
uniform vec3 eye,sky,haze,solar;
uniform mat4 vp;
uniform float mirror;
uniform mat3 basis;
uniform vec3 origin;
out vec3 tint;flat out float glow;
out vec3 coord;
out vec3 loc;
const vec2 T[6]=vec2[](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(1,1),vec2(-1,1),vec2(-1,-1));
void main(){
 int j=gl_VertexID/6;
 vec3 n=vec3(0);n[j]=1.;
 vec3 r=transpose(basis)*(eye-origin)-pos;
 if(mirror<0.)r.y=-24.-eye.y-pos.y;
 n*=sign(dot(n,r));
 vec2 st=T[gl_VertexID%6];
 vec3 o=n+abs(n.yzx)*st.x+abs(n.zxy)*st.y;
 vec3 q=pos+o*sz*.5;
 coord=basis*q+origin;
 coord.y=(coord.y+12.)*mirror-12.;
 gl_Position=vp*vec4(coord,1.);
 vec3 norm=basis*n;
 float direct=clamp(dot(norm,solar),0.,1.);
 vec3 lit=sky*.40+vec3(.35,.35,.44)+vec3(.19,.19,.19)*norm.y+vec3(.7,.50,.31)*direct;
 glow=pigment.w; tint=mix(pigment.rgb*lit,pigment.rgb,clamp(pigment.w,0.,1.));
 float dist=length(eye-coord);
 float fog=smoothstep(35.,354.,dist);
 tint=mix(tint,haze,.41*fog*(1.-.29*pigment.w));
 loc=q;
}
