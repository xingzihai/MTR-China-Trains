from PIL import Image
from layout import *
import sys
def show(ns,name,w=480):
 h=w*9//16
 sheet=Image.new('RGB',(2*w,h*len(ns)))
 for j,n in enumerate(ns):
  a=Image.open(f'ref/{n:04}.jpg').convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
  b=Image.open(path(n)).convert('RGBA')
  if card(n):b.alpha_composite(Image.open(card(n)))
  b=b.convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
  sheet.paste(a,(0,h*j));sheet.paste(b,(w,h*j))
 sheet.save(name,quality=92)
if __name__=='__main__':show([int(i) for i in sys.argv[2:]],sys.argv[1])
