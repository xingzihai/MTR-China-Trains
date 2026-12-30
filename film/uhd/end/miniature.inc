# The world is viewed from hundreds of metres above, so merge sub-pixel
# vertices before instancing each car. UV, colours and positions come from the pack.
candidates={d['key']:d for d in json.loads((p.ROOT/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))}
def micropack(key,desk=False):
 card=candidates[key]
 ids=[c['id'] for c in card['formation']]
 parts=[ids] if desk else [[ids[0]],[ids[1]],[ids[-1]]]
 output=[None]
 for sub in parts:
  tris,maps=p.train(v,sub,card=card)
  if output[0] is None:
   if not desk:maps.thumbnail((1024,1024),Image.Resampling.LANCZOS)
   else:maps.thumbnail((2048,2048),Image.Resampling.LANCZOS)
   tex=ctx.texture(maps.size,4,maps.tobytes())
   tex.build_mipmaps();tex.anisotropy=4.
   output[0]=tex
  del maps
  xyz=tris[:,:15].reshape(-1,3,5)[:,:,:3]
  length=sum(v[id]['length'] for id in sub)
  xyz[:,:,2]+=length*.5
  # Equal scaling along all axes, no deformation of the model.
  scale=(36.3 if desk else 12.39)/length
  xyz*=scale
  xyz[:,:,1]-=xyz[:,:,1].min()
  if not desk:xyz[:,:,1]+=.48
  grid=.038 if desk else .112
  xyz[:]=np.rint(xyz/grid)*grid
  area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
  keep=(area>grid*grid*.51)&(tris[:,18]!=12)
  tris=tris[keep]
  print('mini',key,sub,'triangles',len(tris),'scale',round(scale,4),flush=True)
  tris[:,18]=np.choose(tris[:,18].astype(int)-10,[16,17,16,18,19])
  output.append(stock(tris))
 return output
sets=[micropack(k) for k in ['lj','byd','nh','wu1','tpbr']]
desk=micropack('qd',True) if str(__file__).endswith('table.py') else None
