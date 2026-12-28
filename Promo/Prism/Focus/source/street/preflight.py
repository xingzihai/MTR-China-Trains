from crane import *
import subprocess as sp
from PIL import Image
ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((W,H),components=4);fb.use()
stock=Stock(ctx)
source=Path(os.getenv("SHIFT_TMP","/tmp/shift"))/'street/all.mp4'
sheet=Image.new("RGB",(4*384,4*216))
for j,k in enumerate(seq):
 t=(j*24+12)/60
 neg=sp.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(t),'-i',str(source),'-frames:v','1','-filter_threads','1','-vf','scale=in_color_matrix=bt709','-threads','1','-f','rawvideo','-pix_fmt','bgra','-'])
 fb.clear(.22,.16,.12,0)
 stock.draw(j*24+12,neg)
 buf=fb.read(components=4,alignment=1)
 img=Image.frombytes('RGB',(W,H),buf,'raw','BGRX')
 sheet.paste(img.resize((384,216),Image.Resampling.LANCZOS),((j%4)*384,(j//4)*216))
 print(j,k,flush=True)
sheet.save(work/'matte-check.jpg',quality=92)
