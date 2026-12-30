"""Render an unmodified vehicle from an MTR 4 or China Trains MTR 3 + NTE ZIP.

Requirements beyond build.py: moderngl, glcontext, and an EGL driver.
Positions are metres in the local coordinates of the vehicle. Front is +Z.
NTE inspection uses the unpacked single car at its original size, before the
consist's pitch adjustment. No in-game scripting or physics is simulated.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from argparse import ArgumentParser
from io import BytesIO
import json
import sys
import math
from pathlib import Path
from zipfile import ZipFile
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(HERE))
from detail import signs
import instances
from motion import part_pose, pose_metres

VS="""#version 330
in vec3 pos,n;
in vec2 uv;
in float kind;
out vec3 point,normal;
out vec2 tex;
flat out float mat;
uniform mat4 view;
void main(){
 point=pos; normal=n; tex=vec2(uv.x,1.-uv.y); mat=kind;
 gl_Position=view*vec4(pos,1.);
}
"""
FS="""#version 330
in vec3 point,normal;
in vec2 tex;
flat in float mat;
uniform vec3 eye;
uniform sampler2D atlas,env,signage;
uniform bool studio;
out vec4 color;
void main(){
 if(mat>3.5){
   vec4 led=texture(signage,tex);
   if(led.a<.45)discard;
   color=vec4(led.rgb,1.);
   return;
 }
 vec4 a=texture(atlas,tex);
 if(a.a<.012)discard;
 vec3 n=normalize(normal);
 vec3 v=normalize(eye-point);
 vec3 sun=normalize(vec3(.51,.77,.34));
 float k=max(dot(n,sun),0.);
 float sun2=max(dot(n,normalize(vec3(-.71,.4,-.56))),0.);
 float ambient=mat==1. ? .88:.79;
 vec3 light=vec3(ambient+.16*k+.07*sun2+.048*n.y);
 vec3 c=a.rgb*light;
 if(mat==2.)c=a.rgb;
 if(studio && mat!=2.){
   vec3 r=reflect(-v,n);
   float NV=max(.0,dot(n,v)),f=pow(1.-NV,5.);
   float rough=mat==3.?.075:mat==1.?.55:point.y<.9?.47:.24;
   vec2 p=vec2(.5+atan(r.x,r.z)/6.2831853,.5-asin(clamp(r.y,-1.,1.))/3.1415926);
   vec3 sky=textureLod(env,p,rough*7.).rgb;
   float key=pow(max(dot(n,normalize(sun+v)),0.),14./rough);
   float rim=pow(max(dot(n,normalize(vec3(-.55,.63,-.8)+v)),0.),7./rough);
   vec3 strip=vec3(.72,.83,.99)*.17*exp(-220.*pow(abs(r.y-.63),2.));
   float spec=mat==3.?.24+.42*f:mat==1.?.016+.062*f:.036+.28*f;
   c=mix(c,sky+strip,spec)+vec3(1.,.94,.87)*key*.18+vec3(.7,.83,1.)*.12*rim;
   if(mat==3.)a.a=min(.97,a.a+.12*f);
   c=(c-.42)*1.06+.42;
 }
 color=vec4(c,a.a);
}
"""
BG="""#version 330
out vec4 color;
in vec2 coord;
uniform bool studio;
void main(){
 float h=coord.y;
 vec3 c=mix(vec3(.102,.14,.18),vec3(.25,.32,.409),h*.56+.48);
 c+=vec3(.42,.46,.54)*.26*exp(-pow(abs(h+.22),2.)*7.);
 color=vec4(studio?c:vec3(.68,.77,.84),1.);
}
"""
BGVS="""#version 330
out vec2 coord;
void main(){
 coord=gl_VertexID==0?vec2(-1.,-1.):gl_VertexID==1?vec2(3.,-1.):vec2(-1.,3.);
 gl_Position=vec4(coord,0.,1.);
}
"""


def normalize(t):
    return t/np.linalg.norm(t)


def camera(eye, target, hfov, aspect):
    f=normalize(np.array(target)-eye)
    x=normalize(np.cross(f,[0.,1.,0.]))
    y=np.cross(x,f)
    T=np.eye(4)
    T[:3,:3]=[x,y,-f]
    T[:3,3]=-T[:3,:3]@eye
    scale=1/math.tan(math.radians(hfov)/2)
    near,far=.015,190.
    P=np.array([[scale,0,0,0],[0,scale*aspect,0,0],
                [0,0,-(far+near)/(far-near),-2*near*far/(far-near)],[0,0,-1.,0]])
    return (P@T).T.astype('f4').tobytes()


parse=instances.parse
CT3='assets/mtr/ct3/'


def nte_catalog(z):
    """Find individual stock via the packaged train plans, including infills."""
    cars={}
    for path in z.namelist():
        if not path.startswith(CT3+'trains/') or not path.endswith('.json'):continue
        plan=json.loads(z.read(path))
        for key,length in zip(plan['cars'],plan['lengths'],strict=True):
            cars[key]=dict(id=key,length=length)
        if plan.get('infill'):
            key=plan['infill']
            cars[key]=dict(id=key,length=plan['lengths'][0])
    if not cars:raise ValueError('Expected MTR 4 vehicles or China Trains NTE plans')
    return cars


def nte_panel(raw):
    """Parse the small interleaved PIS and instrument meshes (V points down)."""
    rows=raw.decode('ascii').splitlines()
    def col(prefix):
        return np.array([s.split()[1:] for s in rows if s.startswith(prefix)],dtype='f4')
    idx=np.array([i.split('/') for row in rows if row.startswith('f ')
                  for i in row.split()[1:]],dtype='i4')-1
    uv=col('vt ')[idx[:,1]]
    uv[:,1]=1.-uv[:,1]
    return np.column_stack((col('v ')[idx[:,0]],col('vn ')[idx[:,2]],uv,np.full(len(idx),4,'f4')))


def door_progress(x,doors,side):
    # Positive X opens on the left in train.js. Account for flipped tails
    # before choosing a side, even on doors without a lateral stroke.
    return doors if side=='both' or (x>0)==(side=='left') else 0.


class Inspector:
    def __init__(self,filename,route='',destination='',station=''):
        self.z=ZipFile(filename)
        data=json.loads(self.z.read('assets/mtr/mtr_custom_resources.json'))
        self.nte='vehicles' not in data
        self.cars=nte_catalog(self.z) if self.nte else {v['id']:v for v in data['vehicles']}
        self.ctx=gl.create_standalone_context(backend='egl')
        self.prog=self.ctx.program(vertex_shader=VS,fragment_shader=FS)
        self.background=self.ctx.program(vertex_shader=BGVS,fragment_shader=BG)
        self.back=self.ctx.vertex_array(self.background,[])
        sky=Image.open(HERE/'assets/textures/env.jpg').convert('RGB')
        self.sky=self.ctx.texture(sky.size,3,sky.tobytes())
        self.sky.build_mipmaps()
        self.prog['atlas']=0
        self.prog['env']=1
        self.prog['signage']=2
        self.signs=None
        self.message(route,destination,station)
        self.key=self.atlas=None
        self.memo={}

    def message(self,route='',destination='',station='',car=None,speed=None,manual=False):
        self.example=(route,destination,station)
        if self.signs is not None:self.signs.release()
        self.show_text=bool(route or destination or station)
        im=signs.examples(route,destination,station,car,self.read)
        if speed is not None:
            # The script uses a separate 216x160 texture. Pack its mock into
            # one extra row in the inspection texture for a single draw call.
            dial=Image.new('RGBA',(216,160),'#0e2234')
            g=ImageDraw.Draw(dial)
            g.rounded_rectangle((46,119,170,155),5,'#254256')
            signs.label(g,108,78,str(speed),88,'#f4fffd',206,anchor='ms')
            signs.label(g,108,111,'km/h',27,'#8adbeb',bold=False,anchor='ms')
            signs.label(g,108,146,'MAN' if manual else 'AUTO',25,
                        '#ffd381' if manual else '#78efd1',anchor='ms')
            merged=Image.new('RGBA',(im.width,im.height+160))
            merged.paste(im)
            merged.paste(dial,(0,im.height))
            im=merged
        self.signs=self.ctx.texture(im.size,4,im.tobytes())

    def read(self,path):
        return self.z.read('assets/'+path.replace(':','/'))

    def _atlas(self,key):
        if key==self.key:return
        im=Image.open(BytesIO(self.read(key))).convert('RGBA')
        if self.atlas is not None:self.atlas.release()
        self.atlas=self.ctx.texture(im.size,4,im.tobytes())
        self.atlas.filter=(gl.LINEAR,gl.LINEAR)
        self.key=key
        self.memo.clear()

    def _nte_car(self,vehicle,doors,route,side,elsewhere,speed,manual):
        cid=vehicle['id']
        info=json.loads(self.z.read(CT3+'cars/'+cid+'.json'))
        mode=info.get('motion','PLUG_FAST')
        enabled={'',route,'DOORS_OPENED' if doors else 'DOORS_CLOSED',
                 'DOORS_OPENED_ALL' if doors or elsewhere else 'DOORS_CLOSED_ALL'}
        if doors and side!='right':enabled.add('DOORS_OPENED_LEFT')
        if doors and side!='left':enabled.add('DOORS_OPENED_RIGHT')
        result=[]
        for i,(path,tex,parts) in enumerate(info['shapes']):
            if tex!=info['shapes'][0][1]:raise ValueError('Expected a shared atlas for '+cid)
            self._atlas('mtr:ct3/'+tex)
            if path not in self.memo:
                if len(self.memo)>9:self.memo.clear()
                self.memo[path]=dict(parse(self.z.read(CT3+path)))
            if i:vehicle['bogie%dPosition'%i]=-parts[0][5][0][3]
            for names,stage,cond,dx,dz,mounts in parts:
                if cond not in enabled:continue
                x,z=pose_metres(dx,dz,door_progress(dx,doors,side),mode)
                for group in names:
                    raw=self.memo[path][group]
                    k=(3 if group.startswith('pane_') or stage=='interiortranslucent' else
                       2 if stage=='light' else 1 if stage=='interior' and not dx else 0)
                    a=np.empty((len(mounts),len(raw),9),dtype='f4')
                    a[:,:,:8]=raw
                    a[:,:,8]=k
                    for b,(turn,ox,oy,oz) in zip(a,mounts):
                        if turn<0:b[:,[0,2,3,5]]*=-1
                        b[:,:3]+=[x+ox,oy,z+oz]
                    result.append(a.reshape(-1,9))
        dial=info.get('dial') and speed is not None
        pis=self.show_text and info['screen']
        if dial or pis:
            self.message(*self.example,speed=speed if dial else None,manual=manual)
            path=CT3+'pis/'+cid
            height=signs.SLOTS*96
            if pis:
                a=nte_panel(self.z.read(path+'.obj'))
                if dial:a[:,7]=1.-(1.-a[:,7])*height/(height+160)
                result.append(a)
            if dial:
                a=nte_panel(self.z.read(path+'_dmi.obj'))
                a[:,6]*=216/512
                a[:,7]*=160/(height+160)
                result.append(a)
        return np.concatenate(result)

    def car(self,vehicle,doors=0.,rear=False,depot=False,side='both',elsewhere=False,speed=None,manual=False):
        if side not in ('both','left','right') or not 0<=doors<=1:raise ValueError('Invalid door controls')
        route='AT_DEPOT' if depot else ('ON_ROUTE_BACKWARDS' if rear else 'ON_ROUTE_FORWARDS')
        if self.nte:return self._nte_car(vehicle,doors,route,side,elsewhere,speed,manual)
        if speed is not None or elsewhere or manual:raise ValueError('NTE only: speed, manual, other car doors')
        result=[]
        for kind,pivot in [('models',0),('bogie1Models',vehicle['bogie1Position']),('bogie2Models',vehicle['bogie2Position'])]:
            model=vehicle[kind][0]
            self._atlas(model['textureResource'])
            path=(model['modelResource'],model['modelPropertiesResource'],model['positionDefinitionsResource'])
            if path not in self.memo:
                if len(self.memo)>9:self.memo.clear()
                props=json.loads(self.read(model['modelPropertiesResource']))
                table=json.loads(self.read(model['positionDefinitionsResource']))
                arrays={g:data.reshape(-1,3,8) for g,data in parse(self.read(path[0]))}
                self.memo[path]=[(g,data.reshape(-1,8)) for g,data in instances.expanded(arrays,props,table).items()]
            props=json.loads(self.read(model['modelPropertiesResource']))
            aperture='DOORS_OPENED' if doors else 'DOORS_CLOSED'
            parts={name:p for p in props['parts'] if p.get('condition') in (None,route,aperture)
                   for name in p['names']}
            for group,raw in self.memo[path]:
                if group not in parts:continue
                part=parts[group]
                k=(3 if group=='glass' or group.startswith('pane_') else
                   2 if part.get('renderStage') in ('ALWAYS_ON_LIGHT','LIGHT') else
                   1 if group=='interior' else 0)
                a=np.empty((len(raw),9),dtype='f4')
                a[:,:8]=raw
                a[:,8]=k
                flipped=(parts['body'] if 'doorAnimationType' in part else part)['positionDefinitions']==['back']
                if 'doorXMultiplier' in part:
                    direction=part['doorXMultiplier']*(-1 if flipped else 1)
                    dx,dz=part_pose(part,door_progress(direction,doors,side))
                    a[:,0]+=dx
                    a[:,2]+=dz
                if flipped:
                    a[:,[0,2,3,5]]*=-1
                a[:,2]-=pivot
                result.append(a)
        if self.show_text or any('_front_' in q['modelResource'] for q in vehicle['models']):
            self.message(*self.example,vehicle)
            a=signs.geometry(vehicle,self.read)
            if len(a):result.append(np.column_stack((a,np.full(len(a),4,'f4'))))
        return np.concatenate(result)

    def frame(self,mesh,eye,target,hfov,width=1200,height=680,ss=2,studio=False):
        eye=np.array(eye)
        c=self.ctx
        fbo=c.simple_framebuffer((width*ss,height*ss))
        fbo.use()
        fbo.clear(.04,.1,.16,1.)
        c.disable(gl.BLEND | gl.CULL_FACE | gl.DEPTH_TEST)
        self.background['studio']=studio
        self.back.render(vertices=3)
        self.atlas.use(0)
        self.sky.use(1)
        self.signs.use(2)
        self.prog['view'].write(camera(eye,target,hfov,width/height))
        self.prog['eye']=tuple(eye)
        self.prog['studio']=studio
        # MTR has separately drawn opaque and translucent render stages.
        c.enable(gl.CULL_FACE | gl.DEPTH_TEST)
        for i in (False,True):
            a=mesh[(mesh[:,8]==3)==i]
            if not len(a):continue
            if i:
                c.enable(gl.BLEND)
                c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
                t=a.reshape(-1,3,9)
                order=np.argsort(-np.linalg.norm(t[:,:,:3].mean(1)-eye,axis=1))
                a=t[order].reshape(-1,9)
            buf=c.buffer(a.tobytes())
            vao=c.vertex_array(self.prog,[(buf,'3f 3f 2f 1f','pos','n','uv','kind')])
            vao.render()
            vao.release()
            buf.release()
        raw=fbo.read(components=3,alignment=1)
        fbo.release()
        im=Image.frombytes('RGB',(width*ss,height*ss),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        return im.resize((width,height),Image.Resampling.LANCZOS)


def aim(car,location):
    h=car['length']*.5
    express=car['id'].startswith(('cn_cr','cn_tw','cn_temu'))
    if location=='front':
        if express:return (7,3.4,h+11),(0,1.91,h-4.6),41
        return (6,3.0,h+9.5),(0,1.98,h-3.56),42
    if location=='side':return (7,2.02,2.3),(0,1.9,0),78
    if location=='cab':return (0,2.49,h-4.),(0,1.86,h),82
    if location=='bogie':
        z=-car['bogie1Position']
        return (3.9,.82,z+1.6),(.92,.62,z),78
    if location=='roof':return (4.75,7.5,5.5),(0,3.7,1),71
    if location=='aisle':return (0,2.35,min(h*.49,5)),(0,2.13,-1),88
    raise ValueError(location)


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('zip',type=Path)
    p.add_argument('vehicle')
    p.add_argument('output',type=Path)
    p.add_argument('--location',default='front')
    p.add_argument('--camera',type=float,nargs=7,metavar=('X','Y','Z','U','V','W','FOV'))
    p.add_argument('--doors',type=float,default=0,help='Normalized stroke, 0 closed to 1 fully open')
    p.add_argument('--door-side',choices=('both','left','right'),default='both')
    p.add_argument('--other-car-open',action='store_true',help='NTE: mock another car with open doors')
    p.add_argument('--speed',type=int,metavar='KMH',help='NTE: demonstration value on an existing DMI')
    p.add_argument('--manual',action='store_true',help='NTE: mock manual mode on the DMI')
    direction=p.add_mutually_exclusive_group()
    direction.add_argument('--rear',action='store_true')
    direction.add_argument('--depot',action='store_true')
    p.add_argument('--studio',action='store_true')
    p.add_argument('--size',type=int,nargs=2,default=(1440,810))
    p.add_argument('--ss',type=int,choices=range(1,5),default=2)
    for flag in ('--route','--destination','--next-stop'):
        p.add_argument(flag,default='',help='Mock timetable text on existing MTR displays only')
    args=p.parse_args()
    inspector=Inspector(args.zip,args.route,args.destination,args.next_stop)
    car=inspector.cars[args.vehicle]
    if args.speed is not None and not 0<=args.speed<=999:p.error('Speed must be 0..999')
    if args.manual and args.speed is None:p.error('--manual needs --speed')
    mesh=inspector.car(car,args.doors,args.rear,args.depot,args.door_side,args.other_car_open,args.speed,args.manual)
    c=args.camera
    view=(c[:3],c[3:6],c[6]) if c else aim(car,args.location)
    inspector.frame(mesh,*view,*args.size,args.ss,args.studio).save(args.output,quality=97)


if __name__=='__main__':main()
