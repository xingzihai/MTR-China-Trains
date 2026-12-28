#version 330
in vec2 uv;
uniform vec3 D,X,Y;
uniform float base;
uniform vec4 tile;
uniform vec2 turn;
uniform sampler2D sky;
out vec4 rgba;
vec3 land(float x,float y){
 float q=mod(x,2.);
 return textureLod(sky,tile.xy+vec2(1.-abs(q-1.),clamp(y,.003,.994))*tile.zw,0.).rgb;
}
void main(){
 vec3 v=normalize(D+(uv.x*2.-1.)*X+(uv.y*2.-1.)*Y);
 float h=v.y;
 float u=(atan(v.x,-v.z)-turn.x)*.72+.5-turn.y*.00135;
 float d=clamp(-h,.012,.9);
 float line=0.775;
 vec3 color=land(u,line-3.16*(h+.041));
 if(h>.181){
   float f=smoothstep(.18,.32,h);
   color=mix(color,land(u,.028)*vec3(.65,.69,.88),f);
 }
 if(h<-.031){
   float zz=base+15.8*v.z/d;
   float xx=15.8*v.x/d;
   float s=sin(zz*1.29+xx*2.4+sin(xx*3.53-zz*1.9))+.52*sin(6.*xx+2.3*zz+3.*sin(zz*2.1));
   float f=sin(xx*.39+zz*.8)+.44*sin(zz*2.1+sin(2.*xx));
   float k=u+(s*.007+f*.003)*smoothstep(.03,.109,d);
   float t=min(.975,.794+1.03*(d-.037)+.014*s);
   vec3 lake=land(k,t)*vec3(.90,.90,1.07);
   vec3 reflection=land(k,line-max(d-.043,0.)*1.33+.024*s+.013*f);
   float amt=smoothstep(.032,.119,d);
   lake=mix(lake,reflection*vec3(.62,.66,.79),.62*amt);
   lake+=vec3(.03,.045,.098)*amt+vec3(.010,.012,.016)*f*amt;
   lake+=smoothstep(1.,1.38,s)*amt*vec3(.12,.105,.067)*(.24+reflection*.75);
   color=mix(color,lake,smoothstep(.031,.056,d));
 }
 color=.90*color+vec3(.045,.032,.066);
 rgba=vec4(color,0.);
}
