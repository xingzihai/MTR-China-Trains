"""SHIFT · QUAYSIDE | moving miniature, 42.000–48.800, one exposure per beat.
Call from project root with PYTHONPATH extended to Promo/Velocity/source.
Geometry and shading conventions shared with Promo/source/clips/rail/motion.py.
"""
from pathlib import Path
import os,sys,subprocess as sp,random,json,importlib.util,time
from math import *
import moderngl as gl
import numpy as np
from PIL import Image
import cut

target=Path(os.getenv('SHIFT_TMP','/tmp/shift'))/'freight'
target.mkdir(exist_ok=True,parents=True)
fleet=cut.full[101:118]
assert fleet=='c70 hxd3 25b hxd3c sz11 hz19 dg2 hxd2 hxd1 25g nx70 gq70 wzs1 p70 hxd1c gz3 x70'.split()
scenes={}
for kind in ['Rail','Metro']:
    spec=importlib.util.spec_from_file_location(kind,cut.base/'Fine'/kind/'tools/preview.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    scenes[kind]=mod,{v['id']:v for v in json.loads(mod.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}

def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-15)
def geo(data,train=True):
    v=np.empty((len(data),3,12),'f')
    v[:,:,:5]=data[:,:15].reshape(-1,3,5)
    if train:
        p=data[:,15:18].astype(np.int32)-1
        x,z=(p>>12)/2047.5-1,(p&4095)/2047.5-1
        y=1-abs(x)-abs(z)
        f=np.maximum(0,-y)
        v[:,:,5:8]=unit(np.stack([x-np.copysign(f,x),y,z-np.copysign(f,z)],2))
        v[:,:,8:11]=0
    else:
        a,b,c=[v[:,i,:3] for i in range(3)]
        v[:,:,5:8]=unit(np.cross(b-a,c-a))[:,None,:]
        v[:,:,8:11]=data[:,None,15:18]/255.
    v[:,:,11]=data[:,None,18]
    return v
def port():
    rng=random.Random(522)
    s=scenes['Rail'][0].Scenery(1)
    box=s.box;beam=s.beam
    oxide=(190,64,43);gold=(251,175,38);iron=(51,67,85);midnight=(32,41,55);cement=(132,140,149)
    cyan=(80,222,255);amber=(255,126,41);white=(250,243,214)
    mix=[(33,105,133),(28,55,91),(12,137,138),(205,66,39),(118,45,27),(168,57,36),(207,216,207),(237,148,42)]
    def boxcar(x,y,z,paint,n=12.2):
        box(x,y+1.31,z,2.44,2.59,n,paint,3)
        for i in [-1,1]:
            box(x,y+2.57,z+i*(n/2-.06),2.49,.17,.15,cement)
            box(x+1.22*i,y+2.54,z,.06,.12,n,paint)
            for u in [-1,1]:box(x+u*.65,y+1.37,z+n*.5,.055,2.33,.07,cement)
    box(0,-.68,-40,150,.95,520,(74,86,112),2)
    for x in [-12,-6,0,6,12]:
        box(x,-.163,-40,4.2,.18,370,midnight,2)
        box(x,-.075,-40,2.65,.14,370,cement,7)
        for e in [-1,1]:
            box(x+e*.75,.03,-40,.14,.20,370,(64,58,63))
            box(x+e*.75,.149,-40,.085,.056,370,(203,193,182),1)
            box(x+e*1.88,-.026,-40,.072,.095,370,amber if x==0 else iron,5 if not x else 0)
            for z in range(-213,139,6):
                box(x+e*2,-.015,z,.14,.08,.35,cyan if not x else amber,5)
        if not x:
            box(0,5.389,-40,.021,.021,370,midnight)
            for z in range(-205,140,32):
                box(-3.2,3.37,z,.21,7.32,.24,iron)
                beam((-3.21,5.24,z),(-.80,6.49,z),.083,iron)
                beam((-3.21,6.97,z),(.38,6.35,z),.091,iron)
                beam((-1.58,5.77,z),(.04,5.41,z),.049,iron)
                box(-3.21,4.66,z,.29,.97,.29,cyan,5)
    for x in [-12,12]:
        for z in range(-180,145,14):
            if x>0 and z<8:continue
            if -23<z<8:continue
            box(x,.62,z,2.9,.42,13.96,midnight)
            for u in [-5,5]:box(x,.27,z+u,2.52,.58,1.9,iron)
            boxcar(x,.85,z,rng.choice(mix))
    # Stock on shore, openings kept in a line along the service roads.
    for x in [-42,-39,-36,-29,-26,-23,-20,20,23,26,36,39,42]:
        for z in range(-200,147,13):
            if x>0 and z<-21:continue
            if (z+200)%78==0 or rng.random()<.07:continue
            for n in range(rng.randint(1,4 if abs(x)>23 else 2)):
                boxcar(x,-.18+2.65*n,z,rng.choice(mix))
        box(x-1.45,-.19,-40,.09,.04,370,gold)
    for x in [-16.4,16.4,-32,32]:
        for z in range(-220,140,6):
            box(x,-.189,z,.16,.04,2.55,white)
        for z in range(-190,145,22):
            if x>0 and z<-30:continue
            box(x-1,4.65,z,.19,9.8,.2,iron)
            box(x-1,9.64,z,2.5,.30,.64,iron)
            box(x-1,9.55,z,2.41,.18,.72,white,5)
            box(x-1,5.8,z,.23,3,.23,amber,5)
    # Container port cranes with lattice trusses, cable stays, lift spreaders, and obstruction lamps.
    def crane(x,z,h):
        for e in (-1,1):
            for u in (-1,1):
                xx=x+9*e;zz=z+4*u
                beam((xx,-.1,zz),(x+e*6,h,z+u*1.35),1.47,oxide)
                box(xx,1,zz,2,2.3,3,midnight)
                beam((xx,2,zz),(x+e*7,h*.72,z-u*1.4),.39,oxide)
            box(x+9*e,1,z,1.61,1.4,13,oxide)
            box(x+9*e,1.77,z,1.55,.19,12.9,amber,5)
            beam((x+6*e,h,z),(x-6*e,h,z),.7,iron)
            box(x+e*7.8,h*.5,z,1.66,1.3,6,oxide)
            for u in [0,8,13]:
                beam((x+e*u,h+2,z),(x+3,h+13,z),.16,midnight)
        for u in [-1,1]:
            box(x-5,h,z+u*1.3,54,1.46,.94,oxide)
            box(x-5,h+.95,z+u*1.3,54,.42,.94,white)
            box(x-5,h-.65,z+u*1.77,54,.15,.11,amber,5)
            box(x+3,h+6,z+u*1.3,1.27,13,1.12,oxide)
            box(x+3,h+11,z+u*1.3,1.35,2,1.22,white)
            beam((x-31,h+1,z+u*1.3),(x+3,h+12,z+u*1.3),.14,iron)
            beam((x+21,h+1,z+u*1.3),(x+3,h+12,z+u*1.3),.19,iron)
            for a in range(-30,19,3):
                beam((x+a,h+1.1,z+u*1.3),(x+a+1.5,h+2.23,z+u*1.3),.13,oxide)
                beam((x+a+3,h+1.1,z+u*1.3),(x+a+1.5,h+2.23,z+u*1.3),.13,oxide)
            box(x-6,h+2.23,z+u*1.3,52,.16,.23,oxide)
            for a in [-31,20]:box(x+a,h+2.5,z+u*1.3,.39,.63,.42,(255,38,33),5)
        for e in [-1,1]:
            box(x+3,h+12.76,z+e*1.3,.45,.63,.48,(255,54,37),5)
        box(x+14,h-2.1,z,6.3,3.83,4.84,white)
        box(x+14,h-2.33,z,6.4,1.05,4.92,iron)
        box(x+14,h-4.1,z,6.45,.30,4.98,cyan,5)
        box(x-16,h-1,z,4.4,1.75,6,gold)
        for e in [-1,1]:
            for u in [-1,1]:box(x-16+e,h-5,z+u*2.9,.096,8,.096,iron)
        box(x-16,h-9,z,3.1,.81,6.25,gold)
        boxcar(x-16,h-12,z,rng.choice(mix),6.1)
    for z in range(-240,160,39):
        crane(-31,z,rng.randint(17,25))
    for z in range(-200,175,16):
        x=rng.uniform(-144,-83);h=rng.uniform(12,58)
        box(x,h/2,z,13,h,13,iron,6)
    for z in [-135,-83,-16,30,89]:
        for e in [-1,1]:
            if z<-20 and e>0:continue
            x=17*e
            box(x,8,z,.71,17,.85,iron)
            box(x,8,z+.43,.5,15,.08,cyan,5)
        box(-.35,16,z,35,1.57,1.3,oxide)
        box(-.35,15.4,z,35,.15,1.42,amber,5)
        for a in range(-15,16,2):
            box(a,15.14,z,1,.21,.73,white,5)
    return s.triangles()


geometry_shader="""#version 330
in vec3 pos,nor;
in vec2 tex;
in vec4 tint;
uniform mat4 proj;
uniform float base;
out vec3 p,n;
out vec2 uv;
flat out vec4 col;
void main(){
 p=pos+vec3(0.,0.,tint.a>=10.?base:0.);
 gl_Position=proj*vec4(p,1.);
 n=nor;
 uv=vec2(tex.x,1.-tex.y);
 col=tint;
}
"""
sh="""
const vec3 sun=vec3(.653,.468,.594);
vec3 sw(vec3 p){return vec3((p.xz-sun.xz*(p.y/sun.y)+vec2(0.,57.))/vec2(101.,326.)+.5,.9-p.y*.013);}
vec3 st(vec3 p){return vec3((p.xz-sun.xz*(p.y/sun.y)+vec2(3.,36.))/vec2(14.,83.)+.5,.87-p.y*.074);}
"""
cast_v="""#version 330
in vec3 pos;
uniform int rolling;
"""+sh+"""
void main(){
 vec3 s=rolling==1?st(pos):sw(pos);
 gl_Position=vec4(2.*s-1.,1.);
}"""
cast_f="""#version 330
void main(){}
"""
common="""
float sat(float v){return clamp(v,0.,1.);}
float glow(float v){return 1./(1.+v*v);}
float hash(vec3 p) {
 p=fract(p*vec3(.11369,.10399,.13787));
 p+=dot(p,p.zyx+19.19);
 return fract((p.x+p.y)*p.z);
}
float loop(float x,float p){return p*abs(fract(x/p+.5)-.5);}
const vec3 peach=vec3(1.0,.47,.155);
const vec3 violet=vec3(.27,.24,.46);
const vec3 steel=vec3(.20,.37,.62);
const vec3 aqua=vec3(.03,.69,1.07);
const vec3 flare=vec3(1.05,.69,.45);
"""
shader="""#version 330
uniform sampler2D colorTex,city;
uniform sampler2DShadow ash,bsh;
uniform vec3 eye,forward;
uniform float base;
in vec3 p,n;
in vec2 uv;
flat in vec4 col;
out vec4 pixel;
"""+common+sh+"""
float occ(sampler2DShadow s, vec3 v){
 if(any(greaterThan(abs(v-.5),vec3(.5))))return 1.;
 return texture(s,v);
}
void main(){
 int mat=int(.5+col.a);
 bool train=mat>=10;
 vec3 V=normalize(eye-p);
 vec3 N=normalize(n);
 if(dot(V,N)<0.)N=-N;
 float depth=dot(forward,p-eye);
 float bias=train?.009:.039;
 float vel=train?0.:4./(4.+depth);
 vec3 probe=p+N*bias+sun*bias;
 float shade=occ(ash,sw(probe))*occ(bsh,st(probe-vec3(0.,0.,base)));
 float fr=1.-sat(dot(V,N));
 float lam=sat(dot(N,sun));
 float l=loop(p.z+190.,22.);
 float l2=loop(p.z+195.,32.);
 float lamp=glow(l*.68);
 float cold=glow(l2*.62);
 vec3 ambient=vec3(.315,.396,.575)+N.y*vec3(.22,.23,.20);
 vec3 key=vec3(.735,.577,.444)*sqrt(lam)*shade;
 vec3 c=col.rgb;
 vec3 color;
 float alpha=vel;
 if(train){
    vec4 t=texture(colorTex,uv);

    c=t.rgb;
    vec3 R=reflect(-V,N);
    bool glass=mat==13;
    bool window=glass||(p.y>1.60&&p.y<3.48&&c.b>1.35*c.r&&c.b<.5&&c.r<.208);
    float shine=window?.74:.15+.52*pow(fr,3.);
    float wave=glow(loop(p.z+R.z*7.-4.,17.)*1.91);
    vec3 env=textureLod(city,vec2(atan(R.x,R.z)*.159+.51,.5-asin(clamp(R.y,-1.,1.))*.315),window?1.85:4.).rgb;
    env=env*vec3(.41,.65,.84)+mix(.37*peach,.35*steel,smoothstep(-.21,.33,R.y));
    env+=.19*aqua*glow(R.y*26.);
    color=c*(ambient+key+vec3(.071,.060,.026));
    if(mat==12)color=c*vec3(.98,.84,.64);
    if(mat==14)color*=.63;
    if(window){
       color=mix(c*vec3(.6,.76,.92),env,.34+.31*fr);
       if(glass)alpha=.64+.25*fr;
    }else color=mix(color,env,.025+.27*pow(fr,4.));
    color+=shine*(peach*(.42*lamp+.53*wave)+aqua*.51*cold);
    color+=vec3(.86,.60,.37)*pow(sat(dot(R,sun)),85.)*shade;
    color+=peach*(pow(sat(dot(R,normalize(vec3(-.9,.43,-.16)))),11.)*.68);
    color+=aqua*.24*pow(fr,2.);
    color=min(color,vec3(.64))+max(vec3(0.),color-.64)*.48;
    if(mat==11)color=c*1.42+vec3(.1);
 }else{
    if(mat==2){
      c*=.88+.18*hash(floor(p*5.));
      c*=1.-.28*max(step(.975,fract(p.z*.415)),step(.98,fract(p.x*.415)));
      c+=.15*steel*hash(floor(p*vec3(11.,9.,4.)));
    }
    if(mat==7){
       float tie=smoothstep(.123,.159,loop(p.z,.62));
       c*=1.-.58*tie;
    }
    if(mat==3){
       float span=abs(N.x)>.4?p.z:p.x;
       if(N.y>.5)span=p.z;
       float dist=loop(span,.255);
       float roll=smoothstep(.021,.061,dist);
       c*=mix(.66,1.04,roll);
       c+=.037*step(.059,dist)*step(dist,.082);
       if(N.z>.5)c*=.7+.25*step(.06,loop(p.y,.51));
    }
    color=c*(ambient+key);
    if(mat==6){
       float a=hash(floor(p*vec3(.66,.43,.66)));
       float s=step(.36,fract(p.y*.43))*step(.27,fract((p.x+p.z)*.66))*step(.76,a);
       color+=s*mix(aqua,flare,step(.83,a))*.86;
    }
    if(p.y<.45){
      color*=1.-.64*sat(2.4-abs(p.x))*sat((base-p.z+1.)*.73);
      color+=.12*peach*glow((abs(p.x)-1.94)*3.);
      color+=glow((abs(p.x)-16.)*.72)*(.075+.67*lamp)*peach;
      color+=.32*cold*aqua*glow((p.x+3.2)*.97);
    }
    if(mat==1)color=vec3(.49,.52,.59)+flare*.16*shade;
    if(mat==5)color=c*1.37+vec3(.015);
 }
 float fog=1.-exp(-max(0.,depth-11.)*(train?.003:.009));
 vec3 sky=mix(vec3(.47,.46,.66),vec3(.93,.51,.41),sat(-V.x*.86+.08))*1.02;
 sky=mix(sky,vec3(.17,.23,.38),smoothstep(.0,.67,V.y));
 color=mix(color,sky,fog);
 pixel=vec4(color,alpha);
}"""
quad="""#version 330
out vec2 uv;
void main(){
 uv=vec2(gl_VertexID%2,gl_VertexID/2)*2.;
 gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
sky_frag="""#version 330
in vec2 uv;
out vec4 pixel;
uniform vec3 right,up,forward;
"""+common+"""
void main(){
 vec3 ray=normalize(forward+(2.*uv.x-1.)*right+(2.*uv.y-1.)*up);
 vec3 light=normalize(vec3(-.85,.18,-.45));
 float d=length(ray-light);
 vec3 color=mix(vec3(.98,.518,.36),vec3(.29,.28,.49),smoothstep(.03,.48,ray.y));
 color=mix(color,vec3(.092,.181,.337),smoothstep(.29,.78,ray.y));
 float off=sin(ray.z*7.)*.035+sin(ray.z*27.)*.007;
 float stripe=(hash(floor(vec3(ray.z*9.,(ray.y+off)*97.,0.)))-.5)*.10;
 color+=stripe+.022*sin((ray.y+off)*130.);
 color+=peach*.55*glow(d*4.)+vec3(.74,.9,.74)*glow(d*15.);
 color+=vec3(.51)*(1.-smoothstep(.037,.038,d));
 pixel=vec4(color,.0);
}
"""
down_frag="""#version 330
in vec2 uv;
uniform sampler2D raw;
out vec4 light;
void main(){
 vec3 c=texture(raw,uv).rgb;
 vec3 b=max(vec3(0.),(c-.54)*1.8);
 light=vec4(c*(b.r+b.g+b.b)*.54,1.);
}
"""
finish="""#version 330
in vec2 uv;
uniform sampler2D raw,lp;
uniform vec3 speed;
uniform float miniature;
out vec4 final;
void main(){
 vec4 f=texture(raw,uv);
 vec3 col=f.rgb;
 if(f.a>.005){
   vec2 blur=(speed.xy-(uv-.5)*speed.z)*(f.a/(4.*(1.-f.a+.0001)));
   blur*=min(1.,.084/(length(blur)+1.e-5));
   float n=1.;
   for(int k=-3;k<=3;k++){
      vec4 s=texture(raw,uv+blur*(float(k)/3.));
      float w=smoothstep(.015,.38,s.a/f.a);
      col+=s.rgb*w;n+=w;
   }
   col/=n;
 }
 float s=abs(uv.y-.53);
 float m=miniature*smoothstep(.21,.52,s);
 if(m>.001){
   vec2 a=vec2(.003,.0054)*m;
   vec3 av=texture(raw,uv+a).rgb+texture(raw,uv-a).rgb;
   a.x*=-1.;
   av+=texture(raw,uv+a).rgb+texture(raw,uv-a).rgb;
   col=mix(col,av*.25,.7*m);
 }
 vec3 bloom=textureLod(lp,uv,1.).rgb*.11+textureLod(lp,uv,2.4).rgb*.14+textureLod(lp,uv,4.).rgb*.18;
 col+=bloom*.69;
 vec2 q=uv-.5;
 col*=1.067-.53*dot(q,q);
 col=(col-.4)*1.08+.4;
 col=mix(vec3(dot(col,vec3(.2126,.7152,.0722))),col,1.123);
 col+=vec3(.009,.017,.034);
 final=vec4(col,1.);
}
"""


def wipe():
    s=scenes['Rail'][0].Scenery(1)
    box=s.box
    oxide=(221,61,24); iron=(76,53,54); gold=(247,164,28); white=(235,216,162)
    box(0,0,-.50,4.7,2.60,.96,oxide)
    for x in np.arange(-2.23,2.30,.17):
        box(x,0,-.012,.074,2.38,.044,(182,56,26))
        box(x-.02,0,.009,.025,2.38,.027,(250,90,55))
    for e in [-1,1]:
        box(e*2.263,0,.036,.19,2.59,.11,oxide)
        box(e*2.286,0,.112,.041,2.55,.056,gold,5)
        box(0,e*1.21,.030,4.62,.17,.11,oxide)
        box(e*1.78,0,.055,.054,2.42,.073,white)
        for a in [-1,1]:
            box(e*1.78,a*.51,.100,.16,.10,.11,iron)
            box(e*1.52,a*.51,.124,.36,.061,.073,white)
    box(.68,.64,.05,.42,.41,.033,white)
    for j in range(4):box(.71,.51+j*.066,.083,.25,.023,.009,iron)
    return s.triangles()
def dolly(i):
    origin=-160+i*(120/3.6/60)
    if i<240:
        u=i/240
        orbit=sin(u*pi)**2
        v=u*u*(3.-2*u)
        eye=[8.32+4.86*orbit-.79*v,1.27+6.45*orbit+1.10*v,12.67-11.81*v]
        aim=[0,1.89+.19*orbit,-3.41-1.21*orbit+.91*v]
        deg=40.8+17.8*v
        roll=4.51*sin(2*pi*u)
        lens=0.
    else:
        u=(i-240)/168
        v=u*u*(3.-2*u)
        arc=sin(pi*u)
        eye=[12.6+4.5*arc-5.2*v,9.11+27.8*arc-7.5*v,1+11.56*v+5*arc]
        # Slip below the near gantry before the camera rises above the next one.
        if 243<i<267:eye[1]-=3.65*sin(pi*(i-243)/24)**2
        aim=[0,1.79,-4.19-3.1*arc+1.4*v]
        deg=52.5-10.*v+7.39*arc
        roll=-6.+9.*v+12.9*arc
        lens=arc
    camera=np.array(eye)+[0,0,origin]
    target=np.array(aim)+[0,0,origin]
    return origin,camera,target,deg,roll,lens
def axes(eye,aim,deg,roll):
    v=unit(aim-eye);h=unit(np.cross(v,[0,1,0]));t=np.cross(h,v)
    a=radians(roll);h,t=h*cos(a)+t*sin(a),t*cos(a)-h*sin(a)
    fx=1/tan(radians(deg/2));fy=fx*16/9
    R=np.array([h,t,v])
    k=np.array([[fx,0,0,0],[0,fy,0,0],[0,0,1.0008,-.20],[0,0,1,0]])
    view=np.eye(4);view[:3,:3]=R;view[:3,3]=-R@eye
    return np.array((k@view).T,'f').tobytes(),h,t,v,fx,fy
class Studio:
    def __init__(self,w=1920,aa=4):
        self.w=w;self.h=w*9//16
        ctx=self.c=gl.create_standalone_context(backend='egl');ctx.gc_mode='auto'
        self.cam=ctx.program(vertex_shader=geometry_shader,fragment_shader=shader)
        self.cast=ctx.program(vertex_shader=cast_v,fragment_shader=cast_f)
        self.pan=ctx.program(vertex_shader=quad,fragment_shader=sky_frag)
        self.blur=ctx.program(vertex_shader=quad,fragment_shader=finish)
        self.ds=ctx.program(vertex_shader=quad,fragment_shader=down_frag)
        self.sky,self.screen,self.reduce=[ctx.vertex_array(p,[]) for p in (self.pan,self.blur,self.ds)]
        for sampler,slot in [('colorTex',0),('city',1),('ash',2),('bsh',3)]:
            self.cam[sampler]=slot
        self.blur['raw']=4;self.blur['lp']=5;self.ds['raw']=4
        env=Image.open(cut.base/'Fine/assets/textures/env.jpg').convert('RGB')
        self.env=ctx.texture(env.size,3,env.tobytes());self.env.build_mipmaps();self.env.use(1)
        self.buffers=[]
        for j,dims in enumerate([(2048,4096),(1024,4096)]):
            z=ctx.depth_texture(dims);z.repeat_x=z.repeat_y=False
            z.filter=gl.LINEAR,gl.LINEAR;z.compare_func='<='
            b=ctx.framebuffer([],depth_attachment=z)
            z.use(2+j);self.buffers.append((b,z))
        self.fbo=ctx.simple_framebuffer((self.w,self.h),components=4,samples=aa)
        self.res=ctx.framebuffer([ctx.texture((self.w,self.h),4)])
        self.low=ctx.framebuffer([ctx.texture((self.w//4,self.h//4),4)])
        self.final=ctx.simple_framebuffer((self.w,self.h),components=4)
        for slot,fb in enumerate((self.res,self.low)):
            tex=fb.color_attachments[0];tex.repeat_x=tex.repeat_y=False;tex.use(4+slot)
        self.ground,self.gs=self.mesh(port(),False)
        self.wiper,_=self.mesh(wipe(),False)
        self.shadow(0,self.gs)
        self.key=None
    def mesh(self,data,train=True):
        vbo=self.c.buffer(geo(data,train))
        visible=self.c.vertex_array(self.cam,[(vbo,'3f 2f 3f 4f','pos','tex','nor','tint')])
        cast=self.c.vertex_array(self.cast,[(vbo,'3f 36x','pos')])
        return visible,cast
    def shadow(self,j,obj):
        self.c.enable_only(gl.DEPTH_TEST)
        f=self.buffers[j][0]
        f.use();f.clear(depth=1.)
        self.cast['rolling']=j
        obj.render()
    def keyframe(self,k):
        if k==self.key:return
        self.key=k
        c=cut.catalog[k];pack,vehicles=scenes[c['section']]
        names=[x['id']for x in c['formation']]
        if k in ['25b','25g','nx70','c70','x70','p70','gq70']:
            while names[0].startswith(('cn_df','cn_hxd','cn_ss')):names.pop(0)
        use=[];length=0.
        for name in names:
            use.append(name);length+=vehicles[name]['length']
            if length>(53 if k in ("p70","wzs1","gq70","hxd1c","x70","c70") else 37):break
        data,img=pack.train(vehicles,use)
        data=data[(data[:,18]!=12)|(data[:,2]>-18)]
        pack.obj.cache_clear()
        self.texture=self.c.texture(img.size,4,img.tobytes())
        img.close();self.texture.build_mipmaps(0,4);self.texture.use(0)
        self.texture.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        self.solid,self.cs=self.mesh(data[data[:,18]!=13])
        self.shadow(1,self.cs)
        self.glass=self.mesh(data[data[:,18]==13])[0] if (data[:,18]==13).any() else None
    def render(self,i):
        self.keyframe(fleet[i//24])
        base,eye,aim,ang,roll,lens=dolly(i)
        mat,h,t,f,fx,fy=axes(eye,aim,ang,roll)
        p=self.cam;c=self.c
        p['proj'].write(mat);p['forward'].value=tuple(f);p['eye'].value=tuple(eye);p['base']=base
        self.pan['forward'].value=tuple(f);self.pan['right'].value=tuple(h/fx);self.pan['up'].value=tuple(t/fy)
        vel=.122
        self.blur['speed'].value=(h[2]*vel*.5*fx,t[2]*vel*.5*fy,f[2]*vel)
        self.blur['miniature']=lens
        self.fbo.use();self.fbo.clear(depth=1.)
        c.disable(gl.DEPTH_TEST);self.sky.render(vertices=3)
        c.enable_only(gl.DEPTH_TEST)
        self.solid.render();self.ground.render()
        if self.glass:
            c.enable(gl.BLEND)
            c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE_MINUS_SRC_ALPHA)
            self.glass.render();c.disable(gl.BLEND)
        if 233<=i<=246:
            offset=(239.2-i)*.622
            eye=np.array([offset,.03,2.74]);aim=np.array([offset+.19,0,0])
            mat,h,t,f,fx,fy=axes(eye,aim,67,4.5)
            p['proj'].write(mat);p['forward'].value=tuple(f);p['eye'].value=tuple(eye)
            p['base']=-15
            self.wiper.render()
            self.blur['speed'].value=(.139,0.,0.)
        c.disable(gl.DEPTH_TEST)
        c.copy_framebuffer(self.res,self.fbo)
        self.low.use();self.reduce.render(vertices=3)
        self.low.color_attachments[0].build_mipmaps(0,4)
        self.final.use();self.screen.render(vertices=3)
        return self.final.read(components=3)
def main():
    start=time.time()
    args=sys.argv[1:]
    movie=not args
    w=int(os.getenv('WIDTH','1920' if movie else '960'));aa=int(os.getenv('MSAA','0' if movie else '4'))
    rig=Studio(w,aa)
    print('setup',time.time()-start,flush=True)
    if movie:
        enc=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{rig.h}','-framerate','60','-i','-','-an','-filter_threads','1','-vf','vflip,scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','veryfast','-crf','12','-movflags','+faststart',str(target/'all.mp4')],stdin=sp.PIPE)
    for i in (range(408) if movie else map(int,args)):
        frame=rig.render(i)
        if movie:enc.stdin.write(frame)
        if not movie or i%24==11:
            image=Image.frombytes('RGB',(w,rig.h),frame).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            image.save(target/f'f{i:03}.jpg',quality=96)
            print(i,fleet[i//24],round(time.time()-start,3),flush=True)
    if movie:
        enc.stdin.close()
        assert enc.wait()==0
if __name__=='__main__':main()
