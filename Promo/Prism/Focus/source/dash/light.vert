#version 330
in vec3 pos,sz;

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
 vec2 st=T[gl_VertexID%6];
 vec3 q=pos+.5*sz*(n+n.yzx*st.x+n.zxy*st.y);
 gl_Position=vec4((q.x-1.1*q.y)/204.,(q.z-.62*q.y+158.)/200.,-q.y/99.,1.);
}
