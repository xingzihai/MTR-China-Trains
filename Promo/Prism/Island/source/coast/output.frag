#version 330
in vec2 uv;
uniform sampler2D raw;
uniform vec3 flow;
uniform vec2 sun;
uniform float flare,impact;
out vec4 rgba;
void main(){
 vec4 a=texture(raw,uv);
 vec3 c=a.rgb;
 vec2 q=uv-.5;
 if(a.a<.002){
  vec2 m=vec2(.43)/vec2(textureSize(raw,0));
  vec3 b=texture(raw,uv+vec2(m.x,m.y)).rgb+texture(raw,uv-vec2(m.x,m.y)).rgb;
  vec3 d=texture(raw,uv+vec2(m.x,-m.y)).rgb+texture(raw,uv-vec2(m.x,-m.y)).rgb;
  c=c*.48+(b+d)*.13;
 }
 if(a.a>.006){
  vec2 dir=(flow.xy-flow.z*q)*a.a;
  dir*=min(1.,.086/(length(dir)+.00001));
  float cnt=1.;
  for(int i=-3;i<=3;++i){
    vec4 b=texture(raw,uv+dir*(float(i)/3.));
    float w=clamp(200.*b.a,0.,1.);
    c+=b.rgb*w;
    cnt+=w;
  }
  c/=cnt;
 }
 vec2 e=(uv-sun)*vec2(1.778,1.);
 float z=dot(e,e);
 c+=vec3(.43,.195,.057)*flare*(1./(1.+z*29.)+.66/(1.+z*14.+e.y*e.y*14000.));
 c*=1.066-.66*dot(q,q);
 c=(c-.36)*1.085+.36;
 c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.106);
 c+=vec3(.011,.021,.04);
 c+=.138*max(vec3(0.),c-.69);
 c+=impact*vec3(.24,.39,.74)*(.3+1./(1.+abs(q.y)*40.));
 rgba=vec4(c,1.);
}