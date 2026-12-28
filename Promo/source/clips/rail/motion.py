"""Render three original vehicle-following camera shots using dual shadow maps."""
import os, sys, json,time, math,random
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1', LP_NUM_THREADS='3',OMP_NUM_THREADS='1')
sys.path.insert(0,str(Path('Fine/Rail/tools').resolve()))
import moderngl as gl
import numpy as np
from PIL import Image
import preview, gallery
import subprocess as sp
from math import sin,cos,radians,tan,pi
config=json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text())
vehicles={v['id']:v for v in config['vehicles']}
cards={c['key']:c for c in json.loads((preview.ROOT/'gallery/catalog.js').read_text().split('=',1)[1].strip()[:-1])}
def norm(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-15)
def geometry(data,train=True):
    v=np.empty((len(data),3,12),'f')
    v[:,:,:5]=data[:,:15].reshape(-1,3,5)
    if train:
        p=data[:,15:18].astype(np.int32)-1
        x,z=(p>>12)/2047.5-1,(p&4095)/2047.5-1
        y=1-abs(x)-abs(z)
        f=np.maximum(0,-y)
        v[:,:,5:8]=norm(np.stack([x-np.copysign(f,x),y,z-np.copysign(f,z)],2))
        v[:,:,8:11]=0
    else:
        a,b,c=[v[:,i,:3] for i in range(3)]
        v[:,:,5:8]=norm(np.cross(b-a,c-a))[:,None,:]
        v[:,:,8:11]=data[:,None,15:18]/255.
    v[:,:,11]=data[:,None,18]
    return v
def landscape(kind,d):
    s=preview.Scenery(d)
    mode={'cr400af':'city','hxd3d':'autumn','cr400bf':'river'}[kind]
    gallery.landscape(s,mode)
    rng=random.Random(1989)
    tr=preview.Scenery(d)
    preview.tracks(tr,mode!='autumn')
    for x,y,z,w,h,depth,r,g,b,m in tr.cubes:
        if z>-155:
            s.cubes.append((x,y,z-234,w,h,depth,r,g,b,m))
    for o,tint,c in tr.beams:
        if o[2]>-155:s.beams.append((o-[0,0,234],tint,c))
    s.cubes=[(x,y,-132,w,h,520,r,g,b,m) if w==320 else (x,y,z,w,h,depth,r,g,b,m) for x,y,z,w,h,depth,r,g,b,m in s.cubes]
    for z in range(-370,8,3):
        x=rng.uniform(25,28) if mode=='city' else rng.uniform(21,24)
        h=rng.randint(6,12) if mode=='city' else rng.randint(4,8)
        y=-4 if mode!='autumn' else -.27
        s.box(x,h/2+y,z,9,h,3,(86,113,68),3)
        s.box(x,h+y,z,9.3,1.6,3.13,(108,138,80),4)
        if mode=='river':
            s.box(-33,h/2+y,z,15,h,3,(86,113,68),3)
            s.box(-33,h+y,z,15.4,1.6,3.13,(91,137,80),4)
        if mode=='city':
            x=rng.uniform(13,17)
            s.box(x,h/2+y,z,.72,h,.72,(92,72,49))
            s.box(x,y+h-2.2,z,4,3.9,4,(81,124,71),4)
            s.box(x,y+h-.1,z,3,2.5,3,(101,138,82),4)
    if mode=='city':
        for z in range(-343,16,13):
            for i in range(2):
                x=-rng.uniform(20+26*i,39+26*i)
                cols=[(221,222,216),(196,208,220),(109,147,180),(162,170,187)]
                c=rng.choice(cols)
                glass=rng.choice([(67,106,139),(67,86,112),(40,96,147)])
                w=rng.randrange(7,12)
                h=rng.randrange(9+i*10,24+i*19)
                s.box(x,h/2-4,z,w,h,w,c)
                s.box(x,h-3.6,z,w*.63,1.34,w*.58,glass)
                for y in np.arange(-2,h-4.25,1.94):
                    s.box(x,y,z,w+.13,1.32,w+.13,glass)
                for j in range(1,w,2):
                    s.box(x+w/2+.09,h/2-4,z-w/2+j,.15,h,.23,c)
                    s.box(x-w/2+j,h/2-4,z+w/2+.09,.23,h,.15,c)
    if mode!='river':
        for z in range(-350,19,3):
            x=rng.uniform(-18,-7)
            y=-4 if mode=='city' else -.27
            h=rng.randint(4,9)
            tint=[(89,126,70),(104,138,87),(121,154,85),(97,142,99)] if mode=='city' else [(160,119,50),(143,146,49),(191,104,32),(189,131,50),(138,126,42),(116,141,56)]
            col=rng.choice(tint)
            s.box(x,h/2+y,z,.55,h,.55,(99,80,53))
            for j in range(3):
                s.box(x+rng.randint(-1,1),y+h-j*.94,z+rng.randint(-1,1),2+j,2,2+j,col,4)
    if mode=='autumn':
        for i in range(1400):
            z=rng.uniform(-215,-35);x=rng.uniform(3,11)
            h=rng.uniform(.17,.6)
            s.box(x,h/2-.27,z,.11,h,.12,rng.choice([(135,152,80),(160,148,62),(185,146,53)]),3)
            if rng.random()<.18:s.box(x,h-.26,z,.2,.21,.19,rng.choice([(255,235,182),(229,123,58)]))
    if mode=='river':
        for z in range(-340,20,4):
            h=rng.uniform(2,5)
            s.box(-24,h/2-4,z,11,h,4,(122,151,80),3)
            s.box(-25,h-3.6,z,9,1.3,4,(88,120,68),4)
        for i in range(350):
            s.box(rng.uniform(-17,19),-3.974,rng.uniform(-222,24),rng.uniform(.15,1.5),.02,.21,rng.choice([(163,213,218),(89,173,184),(74,142,181)]),1)
    return s.triangles()
vert="""#version 330
in vec3 pos;
in vec2 tex;
in vec3 nor;
in vec4 tint;
uniform mat4 projection;
uniform float offset;
out vec3 p,n;
out vec2 uv;
flat out vec4 col;
void main(){
 p=pos+vec3(0,0,offset);
 gl_Position=projection*vec4(p,1);
 n=nor;
 uv=tex;
 col=tint;
}
"""
sh_formula="""
uniform vec3 sun;
vec3 sm(vec3 p,vec2 dims,float center){
 vec2 loc = p.xz-sun.xz*(p.y/sun.y);
 return vec3((loc-vec2(0,center))/dims+.5,.80-p.y*.014);
}
vec3 cart(vec3 p){return sm(p,vec2(12,152),-73.);}
vec3 region(vec3 p){return sm(p,vec2(55,252),-105.);}
"""
shadow_vert="""#version 330
in vec3 pos;
uniform int rolling;
"""+sh_formula+"""
void main(){
 vec3 sp=rolling==1?cart(pos):region(pos);
 gl_Position=vec4(sp*2.-1.,1.);
}"""
shadow_frag="""#version 330
void main(){}
"""
frag="""#version 330
in vec3 p,n;
in vec2 uv;
flat in vec4 col;
uniform vec3 eye, forward, skyHi, skyLo, light;
uniform sampler2D diffuse,city,water;
uniform vec2 screenSize;
uniform float base;
uniform sampler2DShadow sh_train, sh_world;
out vec4 pixel;
"""+sh_formula+"""
float sat(float a){return clamp(a,0.,1.);}
float occ(sampler2DShadow sh,vec3 ndc){
 if(any(lessThan(ndc,vec3(0)))||any(greaterThan(ndc,vec3(1)))) return 1.;
 vec2 dx=vec2(.88,0.)/vec2(textureSize(sh,0));
 vec2 dy=vec2(0.,.88)/vec2(textureSize(sh,0));
 return .25*(texture(sh,ndc+vec3(dx,0))+texture(sh,ndc-vec3(dx,0))+texture(sh,ndc+vec3(dy,0))+texture(sh,ndc-vec3(dy,0)));
}
vec3 env(vec3 r,float gloss){
 vec2 a=vec2(atan(r.z,r.x)*.15915+.51,asin(clamp(r.y,-1.,1.))*.31831+.50);
 vec3 c=textureLod(city,a,gloss).rgb;
 vec3 b=mix(vec3(.2,.26,.27),mix(skyLo,skyHi,sat(r.y*3.)),sat(1.+r.y*4.));
 return c*.63+b*.49;
}
float noise(vec3 v){
 vec3 vv=fract(v*vec3(.11369,.10399,.13787));
 vv+=dot(vv,vv.zyx+19.19);
 return fract((vv.x+vv.y)*vv.z);
}
void main(){
 int mat=int(col.a+.5);
 bool train=mat>=10;
 vec3 view=normalize(eye-p);
 vec3 N=normalize(n);
 if(dot(view,N)<0.)N=-N;
 vec4 color=train?texture(diffuse,uv):vec4(col.rgb,1.);
 if(color.a<.005)discard;
 vec3 c=color.rgb;
 float depth=dot(p-eye,forward);
 float field=train?0.:clamp(4./(4.+depth),0.,1.);
 if(mat==6){pixel=vec4(mix(skyLo,c,N.y<-.4?.27:.70),field);return;}
 if(mat==11){pixel=vec4(c*1.22,field);return;}
 float incidence=sat(dot(N,view));
 float lambert=sat(dot(N,sun));
 vec3 pp=p+N*(train?.009:.016)+sun*(train?.006:.013);
 float vis;
 if(train)vis=occ(sh_train,cart(pp-vec3(0,0,base)))*occ(sh_world,region(pp));
 else{
    vec3 a=cart(pp-vec3(0,0,base));
    vec3 b=region(pp);
    float av=all(lessThan(abs(a-.5),vec3(.5)))?texture(sh_train,a):1.;
    float bv=all(lessThan(abs(b-.5),vec3(.5)))?texture(sh_world,b):1.;
    vis=av*bv;
 }
 vec3 amb=mix(vec3(.26,.28,.32),vec3(.60,.67,.79),.55+N.y*.45);
 if(mat==12)amb+=vec3(.34,.31,.275);
 if(!train){
    if(mat>=2&&mat<=4){
       float scale=mat==2?10.:mat==3?5.:2.;
       c*=.90+.20*noise(floor(p*scale));
    }
    float d=abs(p.x);
    if(p.y<.51&&p.z<base-1.&&p.z>base-120.) amb*=.6+.40*smoothstep(.5,2.,d);
 }else if(mat==14)amb*=.87;
 vec3 result=c*(amb+light*sqrt(lambert)*vis);
 float fog=sat(1.-exp(-max(length(eye-p)-14.,0.)*(train?.0029:.0077)));
 if(mat==1 && p.y< -3.8){
    vec2 st=gl_FragCoord.xy/screenSize;
    float tm=base*.019;
    float wind=sin(p.x*6.8+sin(p.z*2.+tm)+tm)+sin(p.x*11.8-p.z*2.+tm*.8)+sin(p.z*8.9+p.x*3.8+tm);
    float fine=noise(floor(vec3(p.x*8.,30.,p.z*3.)))-.45;
    st.y+=(wind+fine*.7)*.0033;
    st.x+=fine*.0042;
    vec3 ray=texture(water,st).rgb;
    float shade=pow(1.-incidence,2.);
    float wave=wind*.024+fine*.073;
    float caustics=.08*pow(max(0.,wind/3.),6.)*vis;
    vec3 pool=vec3(.113,.47,.60)*(.52+.48*vis)*(1.+wave);
    result=mix(result,pool,.78)+caustics;
    result=mix(result,ray,.29+shade*.47);
 }else if(train||mat==1){
    vec3 refl=reflect(-view,N);
    bool window=(mat==13)||(c.b>c.r*1.27&&c.b<.46&&c.r<.25&&p.y>1.6&&p.y<3.38);
    float fres=.033+.72*pow(1.-incidence,5.);
    vec3 reflCol=env(refl,window?1.85:4.3);
    if(mat==13){
       vec3 a=mix(c*.63,reflCol*.90,.5+.34*fres);
       pixel=vec4(mix(a,skyLo,fog),clamp(.16+.72*color.a+fres*.5,.18,.85));return;
    }
    if(window)fres=.31+.53*fres;
    else if(mat==14)fres*=1.65;
    else if(mat==12)fres*=.21;
    else fres*=.62;
    float spec=pow(sat(dot(refl,sun)),window?224.:67.)*vis;
    result=sqrt(max(vec3(0.),mix(result*result,reflCol*reflCol,min(.8,fres))))+spec*vec3(.7,.59,.47);
 }
 vec3 graded=(result-.43)*1.045+.43;
 pixel=vec4(mix(graded,skyLo,fog),field);
}
"""
screen_vert="""#version 330
out vec2 v;
void main(){v=vec2(gl_VertexID%2,gl_VertexID/2)*2.;gl_Position=vec4(v*2.-1.,0.,1.);}
"""
sky_frag="""#version 330
in vec2 v;
uniform vec3 skyLo,skyHi,right,up,forward;
out vec4 pixel;
void main(){
 vec3 dir=forward+(2.*v.x-1.)*right+(2.*v.y-1.)*up;
 pixel=vec4(mix(skyLo,skyHi,smoothstep(-.065,.22,normalize(dir).y)),0.);
}
"""
post_frag="""#version 330
in vec2 v;
uniform vec3 velocity;
uniform sampler2D raw;
out vec4 final;
void main(){
 vec4 pix=texture(raw,v);
 vec3 c=pix.rgb;
 if(pix.a>.012){
    vec2 blur=(velocity.xy-(v-.5)*velocity.z)*(pix.a/(4.*(1.-pix.a+.0001)));
    blur*=min(1.,.065/(length(blur)+.00001));
    float cnt=1.;
    for(int i=-6;i<=6;++i){
       vec4 s=texture(raw,v+blur*(float(i)/6.));
       float weight=smoothstep(.0,.51,s.a/pix.a);
       c+=s.rgb*weight;
       cnt+=weight;
    }
    c/=cnt;
 }
 vec2 q=v-.5;
 float vig=dot(q,q);
 c*=1.014-.22*vig;
 c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.094);
 c=mix(c,vec3(.021,.055,.102),.035);
 final=vec4(c,1.);
}
"""
# Reflected bridge and moving train, rasterized in a second camera below the waterline.
mirror_vert="""#version 330
uniform mat4 projection;
uniform float offset;
in vec3 pos;
in vec2 tex;
in vec4 tint;
out vec2 uv;
flat out vec4 col;
void main(){
 vec3 m=vec3(pos.x,-8.-pos.y,pos.z+offset);
 gl_Position=projection*vec4(m,1.);
 uv=tex; col=tint;
}
"""
mirror_frag="""#version 330
uniform sampler2D diffuse;
in vec2 uv;
flat in vec4 col;
out vec4 pixel;
void main(){
 vec3 c=col.a>=10.?texture(diffuse,uv).rgb:col.rgb;
 pixel=vec4(c*vec3(.72,.79,.86),1.);
}
"""
def camera(key,i):
    t=i/95
    if key=='cr400af':
        z=-166+t*138
        eye=[9.3-5.9*t,1.4+1.78*t,20.8-27.9*t*t]
        target=[0,1.82+.33*t,-6.1-6.*t-1.7*t*t]
        angle=35+30*t*t
    elif key=='hxd3d':
        z=-157+t*103
        eye=[-14.4+5.7*t,4.97-3.6*t,7.9+11*t]
        target=[0,1.98,-7.6+3.*t]
        angle=51-17*t
    else:
        z=-150+t*125
        eye=[18+14*t,13.5+19*t,7.1-19*t]
        target=[0,1.6,-10-11*t]
        angle=58+9*t
    return z,np.array(eye)+[0,0,z],np.array(target)+[0,0,z],angle
def render(key,W,H,aa,choice):
    start=time.time()
    glctx=gl.create_standalone_context(backend='egl')
    c=glctx
    c.gc_mode='auto'
    p=c.program(vertex_shader=vert,fragment_shader=frag)
    simple=c.program(vertex_shader=vert,fragment_shader=frag.replace('if(color.a<.005)discard;',''))
    shadow=c.program(vertex_shader=shadow_vert,fragment_shader=shadow_frag)
    sky=c.program(vertex_shader=screen_vert,fragment_shader=sky_frag)
    screen=c.program(vertex_shader=screen_vert,fragment_shader=post_frag)
    skybox=c.vertex_array(sky,[])
    post=c.vertex_array(screen,[])
    side=-1 if key=='hxd3d' else 1
    consist=[v['id'] for v in cards[key]['formation'][:5]]
    train,atlas=preview.train(vehicles,consist)
    texture=c.texture(atlas.size,4,atlas.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
    texture.build_mipmaps(0,3)
    texture.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    texture.use(0)
    p['diffuse']=0
    env=Image.open(preview.ROOT.parent/'assets/textures/env.jpg').convert('RGB')
    tex=c.texture(env.size,3,env.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
    tex.build_mipmaps()
    tex.use(1)
    p['city']=1
    world=landscape(key,side)
    def mesh(d,train,glass=False):
        a=geometry(d,train);vbo=c.buffer(a)
        visible=c.vertex_array(p if train else simple,[(vbo,'3f 2f 3f 4f','pos','tex','nor','tint')])
        cast=c.vertex_array(shadow,[(vbo,'3f 36x','pos')])
        return visible,cast
    solid,carshadow=mesh(train[train[:,18]!=13],True)
    p['water']=5
    p['screenSize'].value=(W,H)
    if key=='cr400bf':
        mirror=c.program(vertex_shader=mirror_vert,fragment_shader=mirror_frag)
        mirror['diffuse']=0
        def mirrored(d,is_train):
            buf=c.buffer(geometry(d,is_train))
            return c.vertex_array(mirror,[(buf,'3f 2f 12x 4f','pos','tex','tint')])
        otherTrain=mirrored(train[(train[:,18]!=13)&(train[:,18]!=12)],True)
        otherLand=mirrored(world[(world[:,1]>-3.94)&(world[:,18]!=6)],False)
        pool=c.framebuffer([c.texture((W//3,H//3),4)],c.depth_renderbuffer((W//3,H//3)))
        water=pool.color_attachments[0]
        water.repeat_x=water.repeat_y=False
        water.use(5)
    else:
        tex.use(5)
    panes,_=mesh(train[train[:,18]==13],True)
    ground,bgshadow=mesh(world,False)
    lights=gallery.LIGHTS[{'cr400af':'azure','hxd3d':'honey','cr400bf':'dusk'}[key]]
    sun=norm(np.array(lights[0])*[side,1,1])
    p['sun'].value=tuple(sun);shadow['sun'].value=tuple(sun)
    p['light'].value=lights[-1]
    simple['screenSize'].value=(W,H)
    simple['sun'].value=tuple(sun)
    simple['light'].value=lights[-1]
    simple['offset']=0.
    for sampler,slot in [('diffuse',0),('city',1),('sh_world',2),('sh_train',3),('water',5)]:
        simple[sampler]=slot
    for program in [p,sky,simple]:
        program['skyHi'].value=tuple(np.array(lights[2])/255.)
        program['skyLo'].value=tuple(np.array(lights[1])/255.)
    c.enable(gl.DEPTH_TEST)
    shadow_maps=[]
    for n,dims,vao,slot in [(1,(2048,8192),carshadow,'sh_train'),(0,(2048,4096),bgshadow,'sh_world')]:
        shadow['rolling'].value=n
        zmap=c.depth_texture(dims)
        zmap.repeat_x=zmap.repeat_y=False
        zmap.filter=gl.LINEAR,gl.LINEAR
        zmap.compare_func='<='
        buf=c.framebuffer([],depth_attachment=zmap)
        buf.use();buf.clear(depth=1.)
        vao.render()
        zmap.use(2+n);p[slot]=2+n
        shadow_maps.append((buf,zmap))
    fbo=c.simple_framebuffer((W,H),components=4,samples=aa)
    res=c.framebuffer([c.texture((W,H),4)])
    final=c.simple_framebuffer((W,H),components=4)
    raw=res.color_attachments[0]
    raw.repeat_x=raw.repeat_y=False
    raw.use(4);screen['raw']=4
    def shot(i):
        base,eye,target,ang=camera(key,i)
        forward=norm(target-eye)
        right=norm(np.cross(forward,[0,1,0]))
        up=np.cross(right,forward)
        fx=1/tan(radians(ang/2));fy=fx*W/H
        R=np.array([right,up,forward])
        k=np.array([[fx,0,0,0],[0,fy,0,0],[0,0,1.0016,-.401],[0,0,1,0]])
        view=np.eye(4);view[:3,:3]=R;view[:3,3]=-R@eye
        p['projection'].write(np.array((k@view).T,dtype='f').tobytes())
        p['forward'].value=tuple(forward);p['eye'].value=tuple(eye);p['base']=base
        sky['forward'].value=tuple(forward);sky['right'].value=tuple(right/fx);sky['up'].value=tuple(up/fy)
        speed=(camera(key,i+1)[0]-base)*.215
        screen['velocity'].value=(right[2]*speed*.5*fx,up[2]*speed*.5*fy,forward[2]*speed)
        if key=='cr400bf':
            mirror['projection'].write(np.array((k@view).T,dtype='f').tobytes())
            pool.use();pool.clear(.93,.79,.69,1.,depth=1.)
            c.enable(gl.DEPTH_TEST)
            mirror['offset']=base;otherTrain.render()
            mirror['offset']=0;otherLand.render()
        fbo.use();fbo.clear(depth=1.)
        c.disable(gl.DEPTH_TEST)
        skybox.render(vertices=3)
        c.enable(gl.DEPTH_TEST)
        p['offset']=base;solid.render()
        p['offset']=0
        simple['projection'].write(np.array((k@view).T,dtype='f').tobytes())
        simple['forward'].value=tuple(forward);simple['eye'].value=tuple(eye);simple['base']=base
        ground.render()
        c.enable(gl.BLEND)
        c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE_MINUS_SRC_ALPHA)
        p['offset']=base;panes.render()
        c.disable(gl.BLEND|gl.DEPTH_TEST)
        c.copy_framebuffer(res,fbo)
        final.use()
        post.render(vertices=3)
        return final.read(components=3)
    print(key,'setup',round(time.time()-start,3),flush=True)
    if choice=='movie':
        enc=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','24','-i','-','-filter_threads','1','-vf','vflip,scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','veryfast','-crf','13','-movflags','+faststart',str(ROOT/f'{key}.mp4')],stdin=sp.PIPE)
        for i in range(96):
            frame=shot(i)
            enc.stdin.write(frame)
            if i in [0,35,77,95]:
                Image.frombytes('RGB',(W,H),frame).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((896,504),Image.Resampling.LANCZOS).save(ROOT/f'{key}-movie-{i}.jpg',quality=95)
            if i%8==0:print(key,i,round(time.time()-start,2),flush=True)
        enc.stdin.close();assert enc.wait()==0
    else:
        for i in map(int,choice.split(',')):
            frame=shot(i)
            Image.frombytes('RGB',(W,H),frame).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(ROOT/f'{key}-{i}.jpg',quality=95)
            print(key,i,round(time.time()-start,2),flush=True)
    print(key,'done',round(time.time()-start,2),flush=True)
if __name__=='__main__':
    key,w,samples,choice=sys.argv[1:5]
    if key=='cr400af':
        import stable
        stable.render(key,int(w),int(w)*9//16,int(samples),choice)
    else:
        render(key,int(w),int(w)*9//16,int(samples),choice)
