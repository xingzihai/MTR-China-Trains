#version 330
uniform vec3 D,X,Y,sun;
uniform float dist,reference,segment,pan,latitude;
uniform vec4 plate;
uniform sampler2D sky;
in vec2 uv;
out vec4 rgba;
void main(){
 vec3 v=normalize(D+X*(uv.x*2.-1.)+Y*(uv.y*2.-1.));
 bool down=v.y<0.;
 v.y=abs(v.y);
 float u=atan(v.x,-v.z);
 float h=asin(v.y);
 float x=plate.z+(u-pan-(dist-reference)*.00089)*latitude;
 float y=(plate.y-h*plate.w)/1254.;
 // Extend sky with the same clouds, faded gradually into the high atmosphere.
 vec2 p=vec2(clamp(x,.002,.998),clamp(y,(plate.x+1.)/1254.,plate.y/1254.));
 vec3 b=textureLod(sky,p,0.).rgb;
 vec3 high=textureLod(sky,vec2(.67+x*.29,(plate.x+2.+.30*abs(plate.x-1254.*y))/1254.),0.).rgb;
 float rise=smoothstep(-.042,.002,(plate.x-1254.*y)/plate.w);
 vec3 a=mix(b,high,rise);
 vec3 space=mix(vec3(.36,.15,.33),vec3(.083,.10,.30),segment*.2);
 a=mix(a,space,smoothstep(-.04,.23,(plate.x-1254.*y)/plate.w));
 a=mix(a,vec3(.57,.36,.48),.13);
 a=vec3(.024,.025,.052)+a*vec3(.941,.91,.93);
 float s=length(v-sun);
 a+=vec3(1.,.50,.20)*(.195/(1.+78.*s*s)+.39/(1.+508.*s*s));
 a+=vec3(.95,.95,.72)*(1.-smoothstep(.026,.027,s));
 rgba=vec4(a,down?.41:.59);
}
