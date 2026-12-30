def run():
 t=time.monotonic()
 for i,key in enumerate(camera.keys[:5]):
  if '--only' in sys.argv and not key in sys.argv: continue
  set_=camera.set_dress(i)
  folder=out/'frames'/key
  folder.mkdir(exist_ok=True)
  mesh=np.memmap(out/'frames'/(key+'.buf'),mode='r',dtype='u1')
  assert mesh.size==3840*2160*8
  for q in ([11] if '--samples' in sys.argv else range(24)):
   dest=folder/f'{q:03d}.png'
   if dest.exists() and '--force' not in sys.argv:continue
   world=np.frombuffer(render_land(i,q,set_),dtype='u1')
   assert world.size==3840*2160*4
   p=(q-11.5)*130/216
   m=19.2*58-.7+p
   lib.frame(pix,mesh,world,0,m,130.,max(0,1-q/9)**2,.78,51+i*.8+q/60,0,2,0.,0.,10,(q+.5)/24.)
   im=camera.Image.frombuffer('RGBA',(3840,2160),pix,'raw','BGRA',0,1).convert('RGB')
   im.save(dest.with_suffix('.part'),'PNG',compress_level=1)
   dest.with_suffix('.part').replace(dest)
   if q in (0,11,23):
    im.resize((960,540),camera.Image.Resampling.LANCZOS).save(out/f'{key}-{q:02d}.png')
    print(key,q,round(time.monotonic()-t,1),flush=True)
  for item in [set_[0],set_[3]]:item.release()
if __name__=='__main__':run()
