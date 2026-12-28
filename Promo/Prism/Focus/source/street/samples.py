from PIL import Image
from pathlib import Path
import sys
d=Path(sys.argv[1])
pics=sorted(d.glob("f???.jpg"))
grid=Image.new("RGB",(1728,972))
for p in pics:
 i=int(p.stem[1:])//24
 im=Image.open(p)
 grid.paste(im.resize((432,243),Image.Resampling.LANCZOS),((i%4)*432,(i//4)*243))
grid.save(d/'board.jpg',quality=92)
