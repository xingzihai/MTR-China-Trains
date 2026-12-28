#version 330
uniform mat4 vp;
uniform vec3 eye;
uniform float dist;
in vec3 point,local;
in vec4 albedo;
out vec3 uv;
out float hazed;
flat out vec4 paint;
void main(){
 vec3 p=point-vec3(0,0,dist);
 gl_Position=vp*vec4(p,1.);
 uv=local;
 hazed=clamp(length(p-eye)/425.,0.,1.);
 paint=albedo;
}
