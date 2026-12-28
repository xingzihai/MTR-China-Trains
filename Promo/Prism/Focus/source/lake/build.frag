#version 330
in vec3 uv;
in float hazed;
flat in vec4 paint;
uniform float ref;
out vec4 rgba;
float hash(vec2 a){
 vec3 t=fract(vec3(a.xyx)*vec3(.11369,.13787,.09987)); t+=dot(t,t.yzx+19.19);return fract((t.x+t.y)*t.z);
}
void main(){
 vec3 base=paint.rgb;
 int m=int(paint.a+.001);
 vec2 xy=vec2(uv.x+uv.z*.956,uv.y);
 if(m==1||m==2||m==3){
   vec2 q=xy*vec2(.97,1.21);
   vec2 k=fract(q);
   float tile=hash(floor(q));
   float glow=hash(vec2(floor(q.x*.31),floor(q.y)));
   vec3 window=vec3(.74,.49,.24);
   if(m==2)window=vec3(.23,.56,.75);
   else if(m==3)window=vec3(.92,.61,.24);
   if(tile>.91)window=vec3(.79,.74,.53);
   base+=vec3(.022,.032,.045)*(k.y-.5);
   float visible=step(.135,k.x)*step(k.x,.84)*step(.17,k.y)*step(k.y,.82);
   if(glow>.39&&tile>.36)base=mix(base,window*(.48+.48*glow),visible);
   else base*=1.+visible*(tile-.54)*.46;
 }else if(m==4){
   vec2 q=xy*vec2(1.4,2.5);
   q.x+=floor(q.y)*.5;
   base*=.875+.22*hash(floor(q));
   if(fract(q.y)<.063||fract(q.x)<.052)base*=.83;
 }else if(m==5||m==6){
   vec2 q=xy*vec2(1.4,2.);
   base*=.88+.216*hash(floor(q));
   base+=vec3(.009,.015,.024)*step(.91,fract(q.y));
 }
 float fog=(m==7?.06:.32)*hazed*hazed;
 vec3 c=mix(base,vec3(.125,.227,.427),fog);
 rgba=vec4(c,1.-ref*.75);
}
