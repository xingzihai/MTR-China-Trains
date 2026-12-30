#version 430
// One invocation grades and packs a complete 2 x 2 4:2:0 unit. Source and
// output coordinates have their origin at the top left. All processing is float.
layout(local_size_x=16,local_size_y=8) in;
layout(binding=0) uniform sampler2D Y;
layout(binding=1) uniform sampler2D UV;
layout(binding=2) uniform sampler2D art;
layout(binding=3) uniform sampler2D plate;
layout(std430,binding=0) writeonly buffer Image {uint outP[];};
layout(std430,binding=1) writeonly buffer Stats {vec4 measurements[];};
uniform int hud, nativeFrame;
uniform float boost,credit;
const vec2 size=vec2(1920,1080);
const vec3 weights=vec3(.2627,.6780,.0593);
const mat3 gamut=mat3(.627404,.069097,.0163916, .329283,.919540,.0880132, .043313,.011363,.8955952);
float vmax(vec3 c){return max(c.r,max(c.g,c.b));}
vec3 pq(vec3 c){
    vec3 p=pow(c*.0001,vec3(2610./16384.));
    return pow((.8359375+18.8515625*p)/(1.+18.6875*p),vec3(78.84375));
}
// A 5x5 source tile services four phases of a ringing-limited cubic filter.
// Moderate high-frequency recovery in flat artwork, edge limits at contrast cuts.
float l[25];
float at(int x,int y){return l[5*y+x+12];}
float up(int x,int y){
    const vec4 coef=vec4(-.08859375,.87721875,.24090625,-.02953125);
    vec4 h;
    for(int j=-1;j<=2;++j)
        h[1+j]=dot(coef,vec4(at(-x,j*y),at(0,j*y),at(x,j*y),at(2*x,j*y)));
    float c=at(0,0), w=at(x,0),v=at(0,y),k=at(x,y);
    float mn=min(min(c,k),min(w,v)),mx=max(max(c,k),max(w,v));
    float ridge=c-.25*(w+v+at(-x,0)+at(0,-y));
    float sharp=clamp(ridge*.14,-.013,.013)*(1.-smoothstep(.08,.46,mx-mn));
    float bound=min(.011,(mx-mn)*.08+.002);
    return clamp(dot(coef,h)+sharp,mn-bound,mx+bound);
}
vec3 source(ivec2 p,int x,int y){
    if(nativeFrame==1)return texelFetch(plate,p,0).rgb;
    float val=(up(x,y)*255.-16.)/219.;
    // MPEG left-sited 4:2:0 chroma at (+0.5,+1.0) in the 1080p pixel grid.
    vec2 pos=(vec2(p)+.5)*.5;
    vec2 tc=(pos+vec2(.5,0.))/size;
    vec2 uv=textureLod(UV,tc,0.).rg;
    vec2 ch=(255.*uv-128.)/224.;
    return clamp(val+vec3(1.5748*ch.y,-.187324*ch.x-.468124*ch.y,1.8556*ch.x),0.,1.);
}
vec3 grade(ivec2 p,int x,int y,out vec4 stats){
    vec3 s=source(p,x,y);
    vec2 pos=(vec2(p)+.5)*.5;
    vec4 a=vec4(0.);
    if(hud>0 && (p.y<424 || p.y>=1470))a=texelFetch(art,p,0);
    float white=1.;
    if(hud==1){
        // Keep the speed numerals, type and signatures at diffuse white.
        float low=smoothstep(762.,834.,pos.y), high=1.-smoothstep(115.,202.,pos.y);
        float side=max(1.-smoothstep(805.,945.,pos.x),smoothstep(1170.,1320.,pos.x));
        white=1.-max(low*side,high);
    }else if(hud==0){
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
    if(nativeFrame==0){
        for(int y=-2;y<=2;y++)
        for(int x=-2;x<=2;x++)
            l[(y+2)*5+x+2]=texelFetch(Y,clamp(g+ivec2(x,y),ivec2(0),ivec2(1919,1079)),0).r;
    }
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
