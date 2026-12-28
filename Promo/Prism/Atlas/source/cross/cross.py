"""Render line-specific locations using animated 3D scenes and original matte materials."""
import os,sys,time
from pathlib import Path
import numpy as np
from PIL import Image
import subprocess as sp
base=Path(__file__).resolve().parent
src=base.parents[3]/'Shift/source/gravity.py'
out=Path(os.getenv('CROSS_TMP','/tmp/patlas/cross'));out.mkdir(parents=True,exist_ok=True)
code=src.read_text().split("if __name__=='__main__':")[0]
def replace(a,b):
 global code
 assert a in code,a
 code=code.replace(a,b,1)
replace('LP_NUM_THREADS="2"','LP_NUM_THREADS="1"')
replace('samples=4','samples=0')
replace('out=Path(os.getenv(\'SHIFT_TMP\',\'/tmp/shift\'))/\'gravity\'','out=stage')
replace("red ly1'.split()","red ly1 hkm nc1'.split()")
replace('sky=ctx.program', '''plates=Image.open(source/'environment.png').convert('RGB')
atlas=ctx.texture(plates.size,3,plates.tobytes());atlas.build_mipmaps(0,4)
sky=ctx.program''')
replace('uniform mat4 inv;', '''uniform mat4 inv;
uniform sampler2D matte;
uniform int site;
uniform float phase,bank;
vec3 plate(int id,vec2 Co) {
 vec2 t=vec2(float(id%2),float(id/2));
 return texture(matte,(t+clamp(Co,vec2(.019),vec2(.979)))*vec2(.5,.25)).rgb;
}''')
replace('color=vec4(s,1.);', '''vec2 p=(q-.5)*vec2(1.77778,1.);
 p=mat2(cos(bank),sin(bank),-sin(bank),cos(bank))*p;
 vec2 u=p*vec2(.50,-.771)+vec2(.46+.024*phase,.49);
 if(site==2)u.y+=.128*phase;
 if(site==3)u.y+=.11;
 if(site==0)u.y-=.02;
 u.x+=.013*r.x;
 vec3 bg=plate(site>3?1:site,u);
 vec3 mist=site==2?vec3(.96,.86,.69):vec3(.68,.74,.91);
 bg=mix(bg,mist,.07);
 if(site>3)bg=vec3(.06,.10,.17);
 color=vec4(bg,1.);''')
replace('skyvao=ctx.vertex_array','sky["matte"]=2\nskyvao=ctx.vertex_array')
replace('uniform sampler2D tex,env;', '''uniform sampler2D tex,env;
uniform sampler2D matte;
uniform int site;
vec3 wall(vec2 uv) {
 vec2 t=vec2(float(site%2),float(site/2));
 return textureLod(matte,(t+clamp(uv,vec2(.020),vec2(.976)))*vec2(.5,.25),.20).rgb;
}''')
replace('float s=1.-smoothstep(-1.,3.2,p.z);','''float s=site>3?.98:site==1?1.-smoothstep(-1.,3.2,p.z):.16;
 vec3 accent=site==0?vec3(1.,.54,.24):site==2?vec3(1.,.81,.31):site==3?vec3(1.,.53,.72):site==5?vec3(1.,.53,.22):site==6?vec3(.29,1.,.76):site==7?vec3(1.,.35,.14):site==8?vec3(1.,.87,.31):vec3(.4,.71,1.);''')
replace('b=tint;', '''b=tint;
   b+=accent*vec3(.177,.121,.127)*(.36+fr)*pow(max(0.,1.-abs(p.y-2.93)*.30),2.);
   if(site==2)b=b*vec3(.97,.98,.84)+vec3(.05,.04,.012);
   if(site==0||site==3)b=b*vec3(1.02,.955,.942)+vec3(.052,.012,.004);
   if(site==8)b+=accent*.06*(.2+fr)*pulse;''')
replace('}else if(m==1){','''}else if(m==6){
    vec2 uv=vec2(fract((p.z+3.)/12.),1.-clamp((p.y-.84)/5.11,0.,1.));
    b=wall(uv)*(.89+.19*g((p.y-5.)*2.));
    float ridges=1.-smoothstep(0.,.011,line(p.z,1.5));
    b*=.9+.085*hash(floor(vec2(p.z,p.y)*42.));
    b+=accent*.08*pow(max(0.,dot(R,normalize(vec3(.4,.2,-.7)))),12.);
    b*=1.-ridges*.2;
    if(uv.x<.007||uv.x>.993)b=c*.78;
 }else if(m==7){
    vec2 xy=vec2(abs(N.x)>.9?p.z:p.x,p.y);
    vec2 grids=xy*19.5;
    vec2 cut=abs(fract(grids)-.5);
    float tile=1.-smoothstep(.432,.499,max(cut.x,cut.y));
    b=c*(.74+.15*hash(floor(grids)))*(.84+.19*lamp);
    b+=vec3(.37,.36,.30)*g(line(p.z+R.z*13.,7.)*4.)*(.42+fr);
    b=mix(vec3(.21,.20,.18),b,.65+.35*tile);
 }else if(m==8){
    float d2=line(p.z,2.);
    b=c*(.32+.3*max(N.y,0.));
    b+=accent*.18*g((abs(p.x)-2.42)*2.);
    b+=accent*.07*hash(floor(p.xz*vec2(.8,1.35)));
    b*=.92+.11*hash(floor(p.xz*130.));
    if(d2<.015||line(p.x,1.)<.016)b*=.56;
 }else if(m==1){''')
replace("prog['tex']=0;","prog['matte']=2;prog['tex']=0;")
replace('world=mesh(sc.triangles(),True)', '''liziba=mesh(sc.triangles(),True)
def station(site,fill,led):
 sc=preview.Scenery(1);b=sc.box
 b(0,-1.72,-3,50,.55,164,dark,8)
 b(-4.94,.23,-3,6.24,1.18,164,silver,8)
 b(-1.94,.825,-3,.15,.06,164,(255,201,71),4)
 b(-2.32,.84,-3,.28,.032,164,(255,204,54))
 b(-5.13,3.4,-3,.12,5.13,164,fill,7 if site==8 else 6)
 b(-5.01,1.,-3,.14,.17,164,dark)
 b(-5.01,5.79,-3,.14,.08,164,led,4)
 b(-5.12,5.97,-3,.61,.2,164,fill,7)
 b(-5.24,3.,-3,.1,14.,164,dark,2)
 b(1.3,2.8,-69,34,22,.8,dark,2)
 for j in range(-6,6):
  b(j*2.1,2.6,-68.4,.25,9.,.42,(34,54,65),2)
  b(j*2.1-.18,3.14,-68.23,.042,3.7,.24,led,4)
 for j in range(-2,3):
  b(0,2.76+j*.94,-68.,24,.055,.15,dark,2)
 b(7.90,2.,-34,.5,11.,67.,(42,66,78),2)
 if site==7:
  b(10.1,2.2,33.,.65,13.,76.,(60,59,87),2)
  for j in range(-1,14):
   z=j*5.4
   b(9.35,2.52,z,.92,7.95,.41,(90,44,27),7)
   b(8.87,2.52,z,.065,6.59,.1,(204,60,22),4)
   b(9.81,2.98,z+2.63,.61,5.49,4.71,(32,40,59),2)
   for y in (.37,5.59):b(9.26,y,z+2.52,.08,.085,4.88,(250,132,72),4)
  for y in (1.3,1.48,1.66): b(9.5,y,33,.18,.095,72,(168,100,80),2)
 for j in range(-10,0):
  b(7.54,3.21,j*6,.74,5.6,.32,fill,2)
  b(7.12,3.21,j*6,.04,5.6,.11,led,4)
 b(1.,6.64,-3,30,.28,164,(50,60,84),2)
 b(0,6.33,-3,4,.13,164,dark,2)
 for j in range(-11,11):
  z=j*6.+3.
  b(-4.61,3.32,z,.74,5.4,.44,fill,7)
  b(-4.2,3.32,z,.06,5.4,.063,led,4)
  b(-4.58,1.41,z,.91,.15,.55,dark,2)
  b(-4.56,5.92,z,.92,.23,1.1,fill,2)
  b(-3.25,6.15,z,3.62,.3,.59,fill,2)
  b(0,6.43,z,14,.57,.23,dark,2)
  for a in [-1.95,2.15,4.46]:
   b(a,6.,z,.28,.12,5.9,(38,49,63),2)
   b(a,5.91,z,.15,.065,5.38,led,4)
  if site==5:
   for u in range(4):
    b(-4.39+.61*u,5.21+.22*u,z,1.42,.22,.71,(137,48,29))
    b(-4.35+.61*u,5.18+.22*u,z,1.43,.026,.77,(235,161,63),4)
  if site==8:
   b(-3.95,3.15,z,1.24,5.8,.94,(255,203,20),7)
   b(-3.94,2.15,z,1.26,.17,.98,(183,36,38),7)
   b(-3.94,1.,z,1.26,.38,.97,(37,43,54),2)
  if site==7:
   b(-4.16,5.31,z-.9,.16,.93,.56,(215,22,13),7)
   b(-4.16,5.31,z+.9,.16,.93,.56,(215,22,13),7)
 if site==8:
  b(-5.03,3.3,-3,.11,.27,164,(188,27,35),7)
  b(-5.03,3.63,-3,.11,.15,164,(242,244,246),7)
  b(-5.03,2.98,-3,.11,.15,164,(242,244,246),7)
 return mesh(sc.triangles(),True)
def outside(site):
 sc=preview.Scenery(1);b=sc.box
 if site==0:
  for u in range(-4,5):
   z=-3+u*16
   b(0,-2.31,z,5.,1.25,2.2,(156,165,169),8)
   b(0,-1.50,z,.85,.85,1.22,(163,174,188),8)
   b(0,-20.,z,2.5,35,1.9,(137,166,171),8)
   b(-4.61,-1.69,z,.98,.39,16,(153,176,184),8)
   b(-4.61,-.82,z,.16,1.21,.17,silver,2)
  b(-4.61,-.21,-3.,.14,.1,129,(132,171,189),2)
  for j in range(-16,17):b(-4.61,-.85,-3+j*4,.08,1.25,.12,(132,171,189),2)
 if site==2:
  for u in range(-4,5):
   z=-6.+u*15
   b(-3.47,-48.74,z,.71,108.34,.84,(143,162,180),3)
   b(-1.19,5.44,z,5.48,.34,.74,(173,184,195),3)
   sc.beam((-3.47,3.32,z),(-1.57,5.44,z),.22,(133,169,189))
   b(-3.47,5.74,z,.47,.15,.38,orange,4)
 if site==3:
  b(-2.65,.26,0,.35,1.03,138,silver,3)
  b(-2.65,-.6,0,.28,.84,138,(106,122,145),3)
  b(-2.65,.85,0,.18,.11,138,orange,4)
  for j in range(-5,6):
   z=10.5*j
   b(-2.67,2.62,z,.2,5.2,.25,(169,182,188),2)
   b(-.36,5.11,z,5.,.22,.21,(181,194,212),2)
   b(.66,4.92,z,.34,.11,.28,dark)
   b(0,-8.,z,1.88,14.,1.35,(115,134,153),3)
  b(.66,4.84,0,.03,.03,138,dark)
 return mesh(sc.triangles(),True)
sites={'cq3':0,'cq2':1,'red':2,'hkq':3,'bj2':4,'ly1':5,'cq2n':6,'nc1':7,'hkm':8}
worlds=[outside(0),liziba,outside(2),outside(3),station(4,(51,103,175),(196,222,255)),station(5,(138,63,38),(246,186,99)),station(6,(18,118,106),(96,232,203)),station(7,(173,45,33),(255,178,128)),station(8,(231,214,159),(255,230,171))]
''')
replace(' eye=np.array([x,y,z+dz])',''' if t>=.4:
  x=7.62+(x-7.62)*.57;y=1.74+(y-1.74)*.41
  f=1740.+(f-1740.)*.45
  if t>=.8:
   a=step(.8,1.6,t);x=8.252-3.49*a;f=2055.-478.*a;y=1.74-.95*a
 if k=='cq3' and t>-.81:
  center+=.019
 site=sites[k]
 eye=np.array([x,y,z+dz])''')
replace("write(sky,'inv',","""atlas.use(2);prog['site'].value=site;sky['site'].value=site;sky['phase'].value=float(i%24)/24.;sky['bank'].value=roll
 write(sky,'inv',""")
replace('world.render()', 'worlds[site].render()')
G={'__file__':str(src),'__name__':'gravity','source':base,'stage':out}
exec(compile(code,str(src),'exec'),G)
import prism
def main(ver,probe):
 start=time.monotonic();seq=G['keys'][ver];n=len(seq)*24
 first=288 if ver=='short' else 984
 if not probe:
  cmd='ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  pipe=sp.Popen(cmd+[str(out/(ver+'.mp4'))],stdin=sp.PIPE)
 for i in range(168 if "tail" in sys.argv else 0,n):
  if probe and i%24!=12: continue
  assert prism.detail(ver,i+first)[0]==seq[i//24]
  if ver=='short' and 48<=i<72 and (out/f'red{i-48}.rgb').exists():
   rgb=(out/f'red{i-48}.rgb').read_bytes()
  else:
   rgb=G['draw'](seq,i)
   if ver=='all' and 96<=i<120:(out/f'red{i-96}.rgb').write_bytes(rgb)
  prism.pix[:,:,:3]=np.frombuffer(rgb,'u1').reshape((1080,1920,3))[::-1,:,::-1]
  prism.pix[:,:,3]=255
  prism.stamp(ver,'gravity',first+i,first,first+n,True)
  if i%24 in [0,12,23]:
   prism.save(out/(ver+str(i)+'.jpg'),724)
   print(ver,i,round(time.monotonic()-start,2),flush=True)
  if not probe:pipe.stdin.write(memoryview(prism.pix))
 if not probe:pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':
 for v in (['all'] if 'tail' in sys.argv else ['all','short']):main(v,'test' in sys.argv)
