#version 430
// One invocation grades and packs a complete 2 x 2 4:2:0 unit. Source and
// output coordinates have their origin at the top left. All processing is float.
layout(local_size_x=16,local_size_y=8) in;
layout(binding=2) uniform sampler2D art;
layout(binding=3) uniform sampler2D plate;
layout(std430,binding=0) writeonly buffer Image {uint outP[];};
layout(std430,binding=1) writeonly buffer Stats {vec4 measurements[];};
uniform int hud;
uniform float boost,credit;
const vec2 size=vec2(1920,1080);
const vec3 weights=vec3(.2627,.6780,.0593);
const mat3 gamut=mat3(.627404,.069097,.0163916, .329283,.919540,.0880132, .043313,.011363,.8955952);
float vmax(vec3 c){return max(c.r,max(c.g,c.b));}
vec3 pq(vec3 c){
    vec3 p=pow(c*.0001,vec3(2610./16384.));
    return pow((.8359375+18.8515625*p)/(1.+18.6875*p),vec3(78.84375));
}
vec3 grade(ivec2 p,int x,int y,out vec4 stats){
    vec3 s=texelFetch(plate,p,0).rgb;
    vec2 pos=(vec2(p)+.5)*.5;
    vec4 a=vec4(0.);
    if(hud>0 && (p.y<424 || p.y>=1470))a=texelFetch(art,p,0);
    float white=1.;
if(hud==0){
        white=(1.-smoothstep(590.,708.,pos.y))*(1.-credit*(1.-smoothstep(1030.,1210.,pos.x)));
    }
    // Scene-preserving inverse tone curve: R'G'B' -> display light -> Rec.2020.
    // Treat a saturated LED separately from a sunlit or specular white.
    float exposure=dot(s,vec3(.2126,.7152,.0722));
    float shoulder=smoothstep(.675,1.04,.65*exposure+.35*vmax(s));
    float energy=203.+white*boost*shoulder*shoulder*shoulder;
    vec3 light=pow(s,vec3(2.32))*energy;
    if(a.a>0.){
        vec3 base=mix(s,a.rgb,a.a);
        light=pow(base,vec3(2.32))*mix(energy,203.,a.a);
    }
    vec3 wide=gamut*light;
    vec3 st=pq(wide);
    float peak=vmax(st);
    stats=vec4(peak,peak,peak,vmax(wide));
    float v=dot(st,weights);
    return vec3(v,(st.b-v)/1.8814,(st.r-v)/1.4746);
}
float dither(vec2 uv){
    return fract(52.9829189*fract(dot(uv,vec2(.06711056,.00583715))))-.5;
}
uint pair10(vec2 v){uvec2 z=uvec2(floor(v+.5));return (z.x<<6)|(z.y<<22);}
shared vec4 bins[128];
vec4 add(vec4 a,vec4 b){return vec4(min(a.x,b.x),max(a.y,b.y),a.zw+b.zw);}
void main(){
    ivec2 g=ivec2(gl_GlobalInvocationID.xy), p=g*2;
    vec4 a,b,c,d;
    vec3 v0=grade(p,-1,-1,a),v1=grade(p+ivec2(1,0),1,-1,b);
    vec3 v2=grade(p+ivec2(0,1),-1,1,c),v3=grade(p+ivec2(1,1),1,1,d);
    vec4 q=vec4(v0.x,v1.x,v2.x,v3.x)*876.+64.;
    q+=.82*vec4(dither(p),dither(p+ivec2(1,0)),dither(p+ivec2(0,1)),dither(p+ivec2(1,1)));
    int off=g.y*3840+g.x;
    outP[off]=pair10(q.xy);
    outP[off+1920]=pair10(q.zw);
    outP[4147200+1920*g.y+g.x]=pair10(512.+224.*(v0+v1+v2+v3).yz);
    uint id=gl_LocalInvocationIndex;
    bins[id]=add(add(a,b),add(c,d));
    barrier();
    for(uint len=64u;len>0u;len>>=1u){
        if(id<len)bins[id]=add(bins[id],bins[id+len]);
        barrier();
    }
    if(id==0u)measurements[gl_WorkGroupID.x+120u*gl_WorkGroupID.y]=bins[0];
}
