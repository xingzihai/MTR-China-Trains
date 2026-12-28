import moderngl as gl
import re,base64,json,sys,os,gzip,io,subprocess,time,ctypes
from pathlib import Path
from math import sin,cos
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[4]/'Fine'
clear=ctypes.CDLL('libGL.so.1').glClear
ctx=gl.create_standalone_context(backend='egl')
ctx.enable(gl.DEPTH_TEST|gl.BLEND)
ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
ctx.depth_func='<='
def movie(scene,test):
 t=time.time()
 out=Path(scene)
 d=json.loads((out/'active.json').read_text())
 states=json.loads((out/'states.json').read_text())
 gal=root/('Rail' if scene=='cruise' else 'Metro')/'gallery'
 def data(key):
  r=(gal/'3d'/(key+'.js')).read_text()
  return json.loads(r[r.index('{'):r.rindex('}')+1])
 model=data(d['key'])
 texs=data(model['atlas'])
 vs,fs=re.findall(r'`([^`]+)`',(gal/'light.js').read_text().replace('#version 300 es','#version 330').replace('precision highp float;',''))
 pr=ctx.program(vertex_shader=vs,fragment_shader=fs)
 def u(name,value):
  if name in pr:pr[name].value=value
 print(scene,list(pr))
 sz=(1600,900)
 ui=scene=='brake'
 if ui:
  hd=Image.open(out/'head.png').convert('RGB');ft=Image.open(out/'foot000.png')
  print('widths',hd.size,ft.size)
  w,h=sz[0],sz[1]-hd.height-ft.height
 else:w,h=sz
 samp=int(os.environ.get('SAMP','0'))
 fb=ctx.simple_framebuffer((w,h),components=4,samples=samp)
 target=ctx.simple_framebuffer((w,h),components=4) if samp else fb
 fb.use()
 sky=Image.new('RGBA',(w,h))
 dr=ImageDraw.Draw(sky)
 for y in range(h):
  a=y/h
  l,r,p=((112,156,197),(214,229,239),a/.22) if a<.22 else ((214,229,239),(226,235,237),min(1,(a-.22)/.48))
  dr.line([0,y,w,y],fill=tuple(round(x+(j-x)*p) for x,j in zip(l,r)))
 imgs=[]
 for idx,(name,src) in enumerate(zip(['atlas','details','skyMap'],[texs['albedo'],texs['response'],(gal/'env.js').read_text().split("'")[1]])):
  im=Image.open(io.BytesIO(base64.b64decode(src.split(',')[1]))).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  tex=ctx.texture(im.size,4,im.tobytes())
  tex.build_mipmaps(max_level=3 if idx<2 else 11)
  tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
  tex.repeat_x=idx==2;tex.repeat_y=False
  tex.use(idx);u(name,idx);imgs.append(tex);del im
 route=ctx.vertex_array(pr,[(ctx.buffer((out/'route.bin').read_bytes()),'3f 3f 4f','p','n','paint')])
 instances=[item for item in model['instances'] if not item['rail'] and item.get('car',0)==0]
 meshes={}
 for it in instances:
  k=it['mesh'];m=model['items'][k]
  if k not in meshes:meshes[k]=ctx.vertex_array(pr,[(ctx.buffer(gzip.decompress(base64.b64decode(m['geo']))),'3f 3f 2f','p','n','uv')])
 c=d['cab'];k=c['k'];base=c['controls']['drive']
 u('desk',(base[0]-.502*k,base[1]-.17,c['desk']-d['formation'][0]['length']/2,k))
 u('cab',True);u('subway',float(bool(d.get('tunnel'))));u('extent',sum(j['length'] for j in d['formation']))
 print('load',time.time()-t)
 t=time.time()
 for i in ([0,47,len(states)-1] if test else range(len(states))):
  meters,speed,notch,progress,pitch,yaw,fov,cx,cy,cz,cw,ch=states[i]
  fb.clear(0,0,0,0)
  sy,cyaw,sp,cp=sin(yaw),cos(yaw),sin(pitch),cos(pitch)
  u('eye',(sy*cp,sp,cyaw*cp));u('rightV',(cyaw,0,-sy));u('upV',(-sy*sp,cp,-cyaw*sp))
  u('focus',(cx,cy,cz))
  aspect=cw/ch;tv=fov*min(1.27,max(.832,1.02/aspect))
  u('dimension',(tv*aspect,tv))
  u('state',(speed*3.6,notch,c['vmax']))
  u('turn',1);u('spacing',0);u('move',(0,0,-meters));u('extra',(0,0,0));u('mode',5)
  route.render()
  clear(0x100)
  curve=model['curve'];span=progress*(len(curve)-1);a=int(span)
  x,z=[curve[a][j]+(curve[min(len(curve)-1,a+1)][j]-curve[a][j])*(span-a) for j in [0,1]]
  for glass in [False,True]:
   fb.depth_mask=not glass
   for it in instances:
    k=it['mesh'];turn=bool(it['turn'])
    u('turn',-1 if turn else 1);u('move',(0,0,it['z']));u('spacing',it.get('step',0))
    for p in model['items'][k]['parts']:
     stage=p['stage']
     if (stage in ['glass','pane'])!=glass:continue
     lamp=stage in ['cabopen','cabclosed']
     if lamp and (stage=='cabopen')!=(progress>0):continue
     bright=not turn if stage=='headlight' else turn if stage=='taillight' else None
     if bright is False:continue
     u('mode',1 if glass else 2 if stage=='light' or lamp or bright else 0)
     f=0 if (-p['dx'] if turn else p['dx'])>0 else 1
     u('extra',(p['dx']*x*f,0,p['dz']*z*f))
     meshes[k].render(vertices=p['count'],first=p['start'],instances=it.get('copies',1))
  fb.depth_mask=True
  if samp:ctx.copy_framebuffer(target,fb)
  im=Image.frombytes('RGBA',(w,h),target.read(components=4,alignment=1),'raw','RGBA',0,-1)
  # Browser framebuffer uses premultiplied alpha: add uncovered sky without multiplying twice.
  from PIL import ImageChops
  im=ImageChops.add(im.convert('RGB'),Image.composite(Image.new('RGB',(w,h)),sky.convert('RGB'),im.getchannel('A')))
  if ui:
   canvas=Image.new('RGB',sz);canvas.paste(hd);canvas.paste(im,(0,hd.height));canvas.paste(Image.open(out/f'foot{i:03}.png'),(0,hd.height+h));im=canvas
  im.save(out/f'{i:03}.jpg',quality=98,subsampling=0)
  if i%12==0 or test or i==len(states)-1:print(scene,i,round(time.time()-t,3))
 if not test:
  subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','2','-framerate','24','-i',str(out/'%03d.jpg'),'-vcodec','libx264','-threads','3','-preset','fast','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart','-an',scene+'.mp4'],check=True)
for name in sys.argv[2:]:movie(name,sys.argv[1]=='test')
