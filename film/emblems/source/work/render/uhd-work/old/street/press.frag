// SPDX-License-Identifier: AGPL-3.0-only
// UHD equivalent of Prism glass.cpp, optics mode 2. BGRA channel order.
#version 430
uniform sampler2D plate;
uniform vec2 rotation;
uniform vec2 centre;
uniform float amount;
out vec4 paperout;
float shade(vec3 c){return dot(c,vec3(.101,.608,.291));}
float noise2d(uvec2 p){
 uint u=p.x*10232389u+p.y*23147909u;
 u^=u>>16;u*=0x7feb352du;u^=u>>15;u*=0x846ca68bu;u^=u>>16;
 return float(u&65535u)/65535.-.5;
}
vec3 pic(vec2 pos){
 vec2 p=clamp(pos,vec2(0.),vec2(3838.99,2158.99));
 ivec2 a=ivec2(p);vec2 t=fract(p);
 vec3 l=texelFetch(plate,a,0).rgb*255.,r=texelFetch(plate,a+ivec2(1,0),0).rgb*255.;
 vec3 u=texelFetch(plate,a+ivec2(0,1),0).rgb*255.,v=texelFetch(plate,a+ivec2(1,1),0).rgb*255.;
 vec3 s=l+(r-l)*t.x, h=u+(v-u)*t.x;
 return s+(h-s)*t.y;
}
void main(){
 vec2 xy=floor(gl_FragCoord.xy);
 float x=xy.x,y=xy.y;
 float cc=rotation.x,ss=rotation.y;
 vec2 b=vec2(centre.x+ss*(y-centre.y)-cc*centre.x,centre.y+cc*(y-centre.y)+ss*centre.x);
 vec2 p=b+vec2(x*cc,-x*ss);
 vec3 c=pic(p);
 float L=shade(c),l=L/255.;
 float h=abs(fract((x+y*.48)/16.)-.5),j=abs(fract((y-x*.48)/16.)-.5);
 float halftone=clamp((.12-l*.23-h*h-j*j)*34.,0.,1.);
 float e=abs(L-shade(pic(p+vec2(4.4,4.))))+abs(L-shade(pic(p+vec2(4.4,-4.))));
 vec3 ink=vec3(42,18,16),paper=vec3(198,226,236);
 vec3 tint=l<.17?ink:l<.31?vec3(83,52,24):l<.49?vec3(141,114,46):l<.64?vec3(195,186,87):paper;
 if(c.z>c.x*1.05||(c.z>c.y*1.16&&c.x<c.z))
  tint=l<.17?ink:l<.32?vec3(57,41,134):l<.59?vec3(49,92,242):l<.78?vec3(66,185,255):paper;
 tint+=(ink-tint)*(.57*halftone+.42*clamp(e/155.,0.,1.));
 tint+=vec3(8,12,13)*noise2d(uvec2(xy));
 paperout=vec4(floor(clamp(c+(tint-c)*amount,0.,255.))/255.,1.);
}
