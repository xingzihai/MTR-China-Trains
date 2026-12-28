#version 330
uniform vec3 D,X,Y,sun;
uniform float segment;
in vec2 uv;
out vec4 rgba;
void main(){
 vec3 v=normalize(D+X*(uv.x*2.-1.)+Y*(uv.y*2.-1.));
 bool down=v.y<0.;
 v.y=abs(v.y);
 float u=atan(v.x,-v.z);
 float k=segment*.2;
 vec3 horizon=mix(vec3(1.,.67,.35),vec3(1.,.42,.36),k);
 vec3 amber=mix(vec3(.99,.36,.22),vec3(.64,.21,.42),k);
 vec3 violet=mix(vec3(.29,.155,.36),vec3(.05,.082,.27),k);
 vec3 col=mix(horizon,amber,smoothstep(.01,.187,v.y));
 col=mix(col,violet,smoothstep(.04,.332,v.y));
 float s=length(v-sun);
 col+=vec3(1.,.65,.25)*(.21/(1.+55.*s*s)+.53/(1.+480.*s*s));
 float sd=max(abs(v.y-sun.y),abs(u-atan(sun.x,-sun.z)));
 col+=vec3(1.,.95,.82)*(1.-smoothstep(.022,.023,sd));
 rgba=vec4(col,down?.41:.59);
}
