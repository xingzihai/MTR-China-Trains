#version 330
in vec3 coords,ax,ay,az;
in vec4 mat;
uniform mat4 vp;
uniform float dist;
uniform int stage;
out vec3 local;
out vec3 tint;
flat out int detail;
const vec2 normals[6]=vec2[](vec2(-1,-1),vec2(-1,1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(1,-1));
void main(){
 int j=gl_VertexID/6;
 mat3 M=mat3(ax,ay,az);
 vec3 n=vec3(0.);
 n[j/2]=j%2==0?-1.:1.;
 vec2 ab=normals[gl_VertexID%6];
 vec3 xyz=n+abs(n.zxy)*ab.x+abs(n.yzx)*ab.y;
 vec3 place=coords+M*(xyz*.5);
 vec3 pt=place-vec3(0,0,dist);
 vec3 N=normalize(M*n);
 local=xyz*vec3(length(ax),length(ay),length(az))*.5;
 detail=int(mat.w+.2);
 float fog=smoothstep(50.,385.,length(place));
 float sun=max(.0,dot(N,normalize(vec3(.92,.71,-.16))));
 float shadow=.87+.13*xyz.y;
 vec3 balance=vec3(.47,.52,.69)+vec3(.19,.22,.14)*N.y + vec3(.75,.52,.27)*sun;
 tint=mat.rgb*balance*shadow+vec3(.018,.018,.048);
 if(detail==1)tint=mat.rgb;
 if(detail==5)tint=mat.rgb*(.85+.12*N.y);
 float v=clamp(1.-float(stage)*.33,0.,1.);
 vec3 haze=mix(vec3(.27,.24,.47),vec3(.9,.45,.36),v);
 tint=mix(tint,haze,fog*(detail==1?.22:.58));
 gl_Position=vp*vec4(pt,1.);
}
