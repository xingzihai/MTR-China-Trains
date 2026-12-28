"""Contact sheets taken from the finished files during verification. No retouching."""
from linebook import *
from PIL import Image
import av
pairs=[10,62,78,86,107,151]
pick=[2,10,13,26,37,41,50,62,64,78,83,86,87,102,106,107,125,131,137,151]
def pos(i):return 96+24*(i-1)+11
def readframe(movie,i):
 with av.open(str(movie)) as c:
  v=c.streams.video[0];v.thread_count=2
  c.seek(int(i/(60*v.time_base)),stream=v)
  for f in c.decode(video=0):
   if f.pts*f.time_base*60==i:return f
 raise RuntimeError((movie,i))
def rgb(f,w):
 return f.reformat(width=w,height=w*9//16,format="rgb24",src_colorspace='ITU709',interpolation='LANCZOS').to_image()
def grid(file,columns,ims):
 w,h=ims[0].size
 gap=6
 rows=(len(ims)+columns-1)//columns
 pic=Image.new('RGB',((w+gap)*columns-gap,(h+gap)*rows-gap),'#091421')
 for i,im in enumerate(ims):
  pic.paste(im,((i%columns)*(w+gap),(i//columns)*(h+gap)))
 pic.save(home/file,quality=94,subsampling=0,compress_level=3)
class Plates:
 def __init__(self,v):
  self.v=v
  self.shots=[];self.best=[];self.compare=[];self.detail=[]
 def add(self,f,num):
  size=352 if self.v=='all' else 480
  self.shots.append(rgb(f,size))
  if self.v=='short':return
  if num in pick:self.best.append(rgb(f,624))
  if num not in pairs:return
  orig=readframe(home.parent/'Atlas/Atlas-154-Music.mp4',pos(num))
  self.compare.extend([rgb(orig,784),rgb(f,784)])
  if num in (78,86,107,151):
   x=8;y=115
   for v in (orig,f):self.detail.append(rgb(v,1920).crop((x,y,x+524,y+452)))
 def save(self):
  assert len(self.shots)==len(keys[self.v])
  if self.v=='all':
   grid('全版154款.jpg',7,self.shots)
   grid('沿线镜头.jpg',4,self.best)
   grid('新旧对照.jpg',2,self.compare)
   grid('原大细节.png',2,self.detail)
  else:grid('精剪48款.jpg',6,self.shots)
if __name__=='__main__':
 for v in ['short','all']:
  test=Plates(v)
  for n in range(1,len(keys[v])+1):
   test.add(readframe(home/f'Focus-{len(keys[v])}-Music.mp4',pos(n)),n)
  test.save()
