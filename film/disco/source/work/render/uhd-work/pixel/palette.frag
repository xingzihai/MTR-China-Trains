#version 430
// The original ten-dot art cells are the stylistic guide. Every native dot
// is shaded with the current lit mesh, its material and fine reflected pass.
layout(binding=0) uniform sampler2D landscape;
layout(binding=1) uniform sampler2D reflections;
layout(binding=2) uniform sampler2D chip;
layout(binding=3) uniform sampler2D reflChip;
layout(binding=4) uniform sampler2D sky;
layout(binding=5) uniform sampler2D ripples;
layout(binding=6) uniform sampler2D track;
layout(binding=7) uniform sampler2D carInk;
layout(binding=8) uniform sampler2D stars;
layout(binding=9) uniform sampler2D train;
layout(binding=10) uniform sampler2D material;
layout(binding=11) uniform sampler2D carChip;
uniform ivec2 zoom;
uniform float frameid;
layout(location=0) out vec4 finalRGB;
vec3 over(vec3 base,vec4 layer) {return mix(base,layer.rgb,layer.a);}
vec3 lattice(vec4 detailed,vec4 ref,vec3 base,float gain){
 vec3 orig=over(base,ref);
 vec3 raw=over(base,detailed);
 return orig + clamp((raw-orig)*gain,vec3(-.16),vec3(.16));
}
void main(){
 ivec2 pix=ivec2(gl_FragCoord.xy);
 ivec2 sub=pix%10;
 ivec2 grain=ivec2(zoom+(vec2(pix/10)+.5)*(vec2(384,216)-2.*zoom)/vec2(384,216));
 ivec2 cam=ivec2(grain.x,215-grain.y);
 ivec2 within=ivec2(sub.x,9-sub.y);
 ivec2 ray=cam*10+within;
 vec3 base=texelFetch(sky,grain,0).rgb;
 if(grain.y>=121){
   float y=float(grain.y-121);
   int yy=clamp(int(121.+y+sin(y*2.+frameid*.21)*1.72),121,215);
   int xx=clamp(int(grain.x+sin(y*.45+grain.x*.142+frameid*.157)*3.5),0,383);
   vec3 inv=texelFetch(sky,ivec2(xx,clamp(int(121.-y),0,120)),0).rgb;
   ivec2 r=ivec2(xx,215-yy);
   vec3 lake=lattice(texelFetch(reflections,r*10+within,0),texelFetch(reflChip,r,0),inv,.16);
   base=lake*(.77-y*.005)*vec3(235.,199.,251.)/255.+vec3(6.,8.,70.)/255.;
   base=over(base,texelFetch(ripples,grain,0));
 }
 vec4 cell=texelFetch(chip,cam,0);
 vec4 direct=texelFetch(landscape,ray,0);
 vec3 lit=lattice(direct,cell,base,.27);
 vec3 val=(lit*255.-34.)*1.04+31.;
 vec3 avg=vec3(dot(val,vec3(1./3.)));
 vec3 color=clamp(round((avg+1.19*(val-avg))/7.)*7./255.,0.,1.);
 color=over(color,texelFetch(track,grain,0));
 vec4 paint=texelFetch(carInk,grain,0);
 ivec2 local=grain*10+sub;
 vec4 raw=texelFetch(train,local,0);
 vec4 tone=texelFetch(carChip,grain,0);
 vec4 props=texelFetch(material,local,0);
 if(paint.a>.5){
    vec3 lum=vec3(.2126,.7152,.0722);
    float led=smoothstep(.885,.97,props.b);
    float side=smoothstep(.66,.94,tone.a)*raw.a;
    vec3 edge=raw.rgb-tone.rgb;
    float contrast=dot(edge,lum);
    float lamps=led*smoothstep(.45,.89,dot(raw.rgb,lum));
    float strength=.32+.23*smoothstep(.66,.9,props.b);
    vec3 delta=mix(edge,vec3(contrast),.6)*strength;
    paint.rgb+=clamp(delta,vec3(-.18),vec3(.21))*side;
    paint.rgb=mix(paint.rgb,vec3(1.,.99,.84),lamps*.68);
 }
 color=over(color,paint);
 vec4 spark=texelFetch(stars,grain,0);
 color=over(color,spark);
 // Fine one-dot facets and emissive bands are aligned to the 4K panel.
 float bevel=((sub.x==0||sub.y==0)?.034:0.)-((sub.x==9||sub.y==9)?.040:0.);
 color*=1.+bevel*(.55+.45*max(cell.a,paint.a));
 color+=max(color-.58,vec3(0))*max(bevel,0.)*.37;
 finalRGB=vec4(color,1.);
}
