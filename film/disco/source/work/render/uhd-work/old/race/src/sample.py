from PIL import Image
from pathlib import Path
p=Path("frames")
ims=Image.new("RGB",(1280,720))
for i,f in enumerate((12,36,60,84)):
 if (p/f"{f:03d}.png").exists():
  with Image.open(p/f"{f:03d}.png") as im:
   ims.paste(im.resize((640,360),Image.Resampling.LANCZOS),(640*(i%2),360*(i//2)))
   im.crop((990,600,2130,1230)).save(f"crop{f}.png")
ims.save('now.jpg',quality=96,subsampling=0)
