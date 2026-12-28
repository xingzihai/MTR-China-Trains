#version 330
in vec3 p,n,ink;
flat in int m;
uniform sampler2DShadow depth;
uniform mat4 light;
uniform vec3 eye,horizon,key,beam;
uniform float z;
uniform int shot;
out vec4 outColor;
float sat(float x){return clamp(x,0.,1.);}
float grain(vec2 uv){
 return fract(dot(fract(floor(uv)*vec2(.1747,.2415)),vec2(32.493,51.247)));
}
void main(){
 vec3 V=eye-p;
 float dist=length(V);
 vec3 N=normalize(n);
 if(dot(V,N)<0.)N=-N;
 V/=dist;
 float sun=max(0.,dot(N,beam));
 float ndot=abs(dot(N,V));
 float grazing=(1.-ndot)*(1.-ndot);
 vec3 R=reflect(-V,N);
 vec3 S=(light*vec4(p+N*.038,1.)).xyz*.5+.5;
 S.z-=.00024;
 float lit=1.;
 if(max(abs(S.x-.5),abs(S.y-.5))<.499)lit=texture(depth,S);
 vec3 rgb=ink;
 vec2 uv=abs(N.y)>.64?p.xz:vec2(abs(N.z)>.7?p.x:p.z,p.y);
 float pixel=length(fwidth(uv));
 float g=grain(uv*4.);
 float t=grain(uv*19.);
 float pat=(g-.5)*.124+(t-.5)*.078*sat(1.-pixel*10.);
 vec3 fill=vec3(.50,.57,.67)+(N.y*.123+N.x*.082-N.z*.025);
 float direct=(.87*lit+.13)*sun;
 if(shot==12){
  float lamp=1.-abs(2.*fract(p.z/6.6)-1.);
  fill=vec3(.79,.81,.846)+.079*lamp-abs(N.y)*.048;
  direct=0.;
 }
 vec3 exposure=fill+vec3(.73,.62,.41)*key*direct;
 float contact=1.-(1.-smoothstep(1.28,2.44,abs(p.x+.43)))*(1.-smoothstep(-.16,.66,p.z-z));
 float darken=1.-.52*(1.-contact);
 if(p.y>1.15)darken=1.;
 if(m==12 && abs(N.y)<.5){
  vec2 cell=vec2(uv.x*.636,uv.y/3.);
  vec2 a=abs(fract(cell)-.5);
  float h=grain(floor(cell)*4.87);
  float win= max(a.x*.96,a.y*1.04);
  float wi=1.-smoothstep(.353,.386,win);
  vec3 glass=mix(vec3(.128,.221,.327),vec3(.66,.79,.87),grazing*.34+sat(p.y*.018)*.58);
  if(h<(shot==15?.65:.24))glass=vec3(1.27,.89,.53);
  rgb=mix(rgb,glass,wi);
  if(win>.39&&win<.416)rgb*=.68;
 }
 if(m==0||m==9){
  vec2 q=abs(fract(uv*vec2(1.16,1.37))-.5);
  float seam=smoothstep(.467,.493,max(q.x,q.y))*sat(1.-pixel*5.);
  rgb*=1.+pat*.69-.124*seam;
  if(m==9)rgb+=grazing*.165+pat*.28;
 }else if(m==1){
  rgb+=vec3(.41,.48,.52)*grazing;
 }else if(m==2){
  rgb+=.077*grazing;
  float hi=max(0.,dot(R,beam));
  hi*=hi;hi*=hi;hi*=hi;hi*=hi;
  rgb+=key*hi*hi*lit*.42;
 }else if(m==4){
  vec2 wave=p.xz*vec2(1.7,5.6);
  float k=grain(wave+floor(wave.yx)*.427);
  rgb=mix(rgb*.98,vec3(.427,.68,.77),sat(k*.245+.59*grazing));
  rgb+=.31*step(.93,k);
 }else if(m==5){
  float detail=grain(uv*8.15);
  if (detail>.923 && dist<38.)rgb*=.65;
  rgb*=.85+.18*grain(uv*3.1)+pat+.208*(detail-.44);
 }else if(m==7){
  rgb*=.84+.164*step(.18,fract(uv.x*3.43))+pat*.53;
 }else if(m==3){
  rgb*=1.+pat+.108*(grain(uv*1.5)-.5);
  if(abs(N.y)<.65)rgb*=vec3(.96,.85,.79);
 }else if(m==10||m==11)rgb*=1.+pat*1.095;
 if(shot==12&&m==0&&N.y>.79){
  float led=abs(fract((p.x-.124)*.281)-.5);
  rgb+=.23*vec3(1.,.941,.84)*max(.0,1.-led*7.5);
  float x=abs(fract((p.z+.25)/6.60)-.5);
  rgb*=.84+.16*smoothstep(.03,.2,x);
 }
 vec3 col=rgb*exposure*darken;
 if(m==6)col=rgb*1.18;
 if(m==8)col=rgb*.91;
 if(m==13)col=mix(rgb,horizon,.26);
 float haze=dist*(shot==12?.00425:.0064);
 haze=haze*haze/(1.+haze*haze);
 col=mix(col,horizon,min(.80,haze));
 col=(col-.414)*1.066+.414;
 vec2 edge=gl_FragCoord.xy/vec2(960.,540.)-1.;
 col*=1.028-.088*dot(edge,edge);
 outColor=vec4(col.bgr,1.);
}
