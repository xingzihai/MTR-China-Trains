"""Sample the finished 60p movies at exact presentation times."""
from deliver_atlas import *
from stills import sample
from PIL import Image
def draw(file,cols,width,items):
 gap=5
 h=width*9//16
 pic=Image.new('RGB',((width+gap)*cols-gap,(h+gap)*((len(items)+cols-1)//cols)-gap),'#0c1623')
 for i,(path,n) in enumerate(items):
  img=sample(path,n,width,h)
  pic.paste(img,(i%cols*(width+gap),i//cols*(h+gap)))
 pic.save(home/file,quality=93,subsampling=0)
s=title('short',False);f=title('all',False)
def beat(i):return 96+24*(i-1)+11
old=prior/'Prism-154-Impact-Music.mp4'
draw('新旧对照.jpg',2,672,[(v,beat(b)) for b in [10,77+1,88,106,139] for v in [old,f]])
draw('沿线镜头.jpg',3,576,[(f,beat(k)) for k in [2,10,22,42,54,62,64,70,78,85,88,95,106,124,151]])
draw('精剪镜头.jpg',3,560,[(s,k) for k in [10,154,274,396,444,482,550,638,688,754,845,994,1083,1189,1264]])
draw('全版选帧.jpg',4,544,[(f,beat(k)) for k in [4,12,18,20,27,34,37,41,46,55,65,66,73,80,81,82,83,86,90,93,94,96,102,107,110,113,116,120,123,126,132,135,137,139,142,151]])
