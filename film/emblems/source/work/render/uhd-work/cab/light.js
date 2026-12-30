/* Linear-light GGX highlights and filtered image-based reflections.
   Tangent space comes from actual colour UVs. Flat swatches have zero UV area. */
const vs=`#version 300 es
precision highp float;
layout(location=0) in vec3 p;
layout(location=1) in vec3 n;
layout(location=2) in vec2 uv;
layout(location=3) in vec4 paint;
uniform vec3 eye,rightV,upV,focus,move,extra;
uniform vec2 dimension;
uniform float turn,spacing;
uniform bool cab;
uniform vec4 desk;
uniform vec3 state; // km/h, requested notch, Vmax for the dial
out vec2 texCoord;
out vec3 normal,position;
out vec4 tint;
void main(){
 vec3 rot=vec3(turn,1.,turn);
 position=(p+extra)*rot+move+vec3(0.,0.,spacing*float(gl_InstanceID));
 normal=n*rot;
 if(cab&&spacing==0.){
  vec3 t=position-desk.xyz;
  if(desk.w>0.&&abs(t.x-.471*desk.w)<.155&&t.y>.074&&t.y<.212&&t.z>-.246&&t.z<-.075){
   float a=state.y*.063;
   mat2 m=mat2(cos(a),sin(a),-sin(a),cos(a));
   vec2 pivot=vec2(.076,-.129);
   position.yz=desk.yz+pivot+m*(t.yz-pivot);
   normal.yz=m*normal.yz;
  }else if(desk.w<0.&&t.y>.191&&t.y<.387&&abs(abs(t.x)-.536)<.209&&abs(t.z)<.23){
   float dir=sign(t.x);
   float a=max(0.,dir*state.y)*.157;
   mat2 m=mat2(cos(a),sin(a),-sin(a),cos(a));
   vec2 pivot=vec2(dir*.536,0.);
   position.xz=desk.xz+pivot+m*(t.xz-pivot);
   normal.xz=m*normal.xz;
  }
 }
 texCoord=uv;
 tint=paint;
 vec3 v=position-focus;
 float z=dot(eye,v);
 vec2 xy=vec2(dot(rightV,v),dot(upV,v));
 if(cab)gl_Position=vec4(xy/dimension,-1.00024*z-.068,-z);
 else{
  float w=1.-z/(dimension.x*2.9);
  gl_Position=vec4(xy*2./dimension-vec2(0.,.075*w),-z/320.,w);
 }
}`;
const fs=`#version 300 es
precision highp float;
in vec3 normal,position;
in vec2 texCoord;
in vec4 tint;
uniform vec3 eye,focus;
uniform vec2 dimension;
uniform sampler2D atlas,details,skyMap,signage;
uniform float mode,extent,subway;
uniform bool cab;
uniform vec4 desk;
uniform vec3 state; // km/h, requested notch, Vmax for the dial
out vec4 color;
const vec3 L=vec3(.4109,.7753,.4797);
const vec3 haze=vec3(.837,.898,.94);
const float PI=3.14159265;
float sat(float x){return clamp(x,0.,1.);}
// Digit segments live on the existing screen in local panel coordinates.
float digit(vec2 xy,int val){
 const int masks[10]=int[10](63,6,91,79,102,109,125,7,127,111);
 int m=masks[val];
 vec2 v=abs(xy);
 float stroke=40.;
 if(v.x<6.6){
  if((m&1)!=0)stroke=min(stroke,abs(xy.y+12.));
  if((m&8)!=0)stroke=min(stroke,abs(xy.y-12.));
  if((m&64)!=0)stroke=min(stroke,v.y);
 }
 if(abs(v.y-6.)<5.6){
  int bit=xy.y<0.?(xy.x>0.?2:32):(xy.x>0.?4:16);
  if((m&bit)!=0)stroke=min(stroke,abs(v.x-7.));
 }
 return 1.-smoothstep(1.35,2.78,stroke);
}
vec3 display(vec3 rgb){
 vec3 p=position-desk.xyz;
 vec2 xy=vec2(-p.x/(.303*desk.w),(.146-p.y)/.156533);
 if(abs(xy.x)>.5||abs(xy.y)>.5||abs(p.z-.1174+.11796*xy.y)>.006)return rgb;
 vec2 pixel=xy*vec2(288.,186.)+vec2(144.,93.);
 int s=int(round(state.x));
 if(abs(pixel.x-144.)<23.&&abs(pixel.y-92.)<16.){
  float d=digit(pixel-vec2(154.,92.),s%10);
  if(s>=10)d=max(d,digit(pixel-vec2(134.,92.),s/10));
  return mix(vec3(.052,.127,.181),vec3(.84,1.,1.),d);
 }
 vec2 v=pixel-vec2(144.,108.);
 float a=radians(144.+252.*state.x/state.z);
 vec2 dir=vec2(cos(a),sin(a));
 if(dot(v,dir)>44.&&dot(v,dir)<93.&&abs(dot(v,vec2(-dir.y,dir.x)))<2.3)return vec3(1.,.5,.12);
 float bar=pixel.x<48.?state.y:pixel.x>240.?-state.y:0.;
 if(bar>0.&&pixel.y>146.-bar*15.&&pixel.y<144.&&rgb.g>.249&&rgb.b>.31&&rgb.b<.52)
   return state.y>0.?vec3(.29,.96,.77):vec3(1.,.65,.23);
 return rgb;
}
vec3 env(vec3 r,float rough){
 vec2 uv=vec2(.61+atan(r.z,r.x)/6.2831853,.5+asin(clamp(r.y,-1.,1.))/PI);
 vec3 v=textureLod(skyMap,uv,clamp(rough*9.1,0.,9.3)).rgb;
 return v*v*1.31;
}
void main(){
 if(mode==4.){
  float q=max(abs(position.x)-1.,0.);
  float z=max(abs(position.z+extent*.5)-extent*.5,0.);
  float shape=length(vec2(q,z));
  float shadow=exp(-.84*shape)*.29+exp(-.125*shape)*.105;
  vec2 cell=position.xz*.5;
  vec2 lines=abs(fract(cell-.5)-.5)/max(vec2(.0001),fwidth(cell));
  float grid=1.-min(min(lines.x,lines.y),1.);
  float fade=clamp(1.-shape/24.,0.,1.);
  color=vec4(.24,.18,.38,(shadow+.072*grid)*fade*clamp(eye.y*8.,0.,1.));
  return;
 }
 vec3 N=normalize(normal);
 float dist=length(position-focus);
 float mist=cab?smoothstep(19.,175.,dist):0.;
 if(mode==6.){
   vec3 c=vec3(texCoord.x)+vec3(texCoord.y,.0,-texCoord.y);
   color=vec4(c*(.67+.13*N.y+.31*sat(dot(N,L))),1.);
   return;
 }
 if(mode==5.){
  float dl=.65+.15*N.y+.325*sat(dot(N,L));
  color=vec4(mix(tint.rgb*mix(dl,1.13,tint.a),mix(haze,vec3(.095,.132,.176),subway),mist),1.);
  return;
 }
 if(mode==7.){
   vec4 led=texture(signage,texCoord,-.55);
   if(led.a<.18)discard;
   color=vec4(led.rgb,led.a);
   return;
 }
 vec4 base=texture(atlas,texCoord,-.55);
 if(mode==2.){
   vec3 rgb=cab&&desk.w>0.&&state.z>0.?display(base.rgb):base.rgb;
   color=vec4(rgb*1.065,base.a);return;
 }
 vec3 M=texture(details,texCoord,-.42).rgb;
 vec3 V=normalize(focus-position+(cab?vec3(0.):eye*dimension.x*2.9));
 bool glass=mode==1.;
 vec3 a=dFdx(position),b=dFdy(position);
 vec2 c=dFdx(texCoord),d=dFdy(texCoord);
 float det=c.x*d.y-c.y*d.x;
 if(!glass && abs(det)>1e-13){
   vec3 T=normalize((a*d.y-b*c.y)*sign(det));
   vec3 B=normalize((b*c.x-a*d.x)*sign(det));
   vec2 xy=(M.xy*255.-128.)/127.;
   N=normalize(N+.64*(T*xy.x+B*xy.y));
 }
 if(dot(V,N)<0.)N=-N;
 float metal=step(128./255.,M.z);
 float rough=glass?.109:clamp((M.z*255.-6.-147.*metal)/94.,.16,.97);
 float nv=max(.02,dot(V,N)),nl=sat(dot(N,L));
 vec3 H=normalize(V+L);
 float nh=sat(dot(N,H)),vh=sat(dot(V,H));
 vec3 albedo=base.rgb*base.rgb;
 vec3 f0=mix(vec3(.038),albedo*.75,metal);
 float r2=max(rough*rough,.041), a2=r2*r2;
 float k=(rough+1.)*(rough+1.)/8.;
 float D=a2/(PI*pow(nh*nh*(a2-1.)+1.,2.));
 float G=nl/((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.);
 vec3 F=f0+(1.-f0)*pow(1.-vh,5.);
 vec3 R=reflect(-V,N);
 vec3 reflection=env(R,rough);
 vec3 fr=f0+(max(vec3(1.-rough),f0)-f0)*pow(1.-nv,5.);
 vec3 diffuse=mix(vec3(.245,.228,.27),vec3(.65,.70,.79),N.y*.5+.5)+.112*nv+vec3(.55,.51,.448)*nl;
 vec3 rgb=diffuse*albedo*(1.-metal*.76)*(1.-fr);
 rgb+=reflection*fr*(1.-rough*.42)+min(vec3(.77),D*G*F)*.52;
 if(glass){
   float edge=pow(1.-nv,3.);
   float weight=cab?.10:.36;
   rgb=mix(albedo*.62,reflection,weight+edge*.58);
   base.a=clamp(base.a+edge*.24,.09,.96)*(cab?.54:1.);
 }else if(cab){
   rgb+=albedo*.055;
 }
 color=vec4(mix(sqrt(max(rgb,vec3(0.))),haze,mist),base.a);
}`;
