"""Overview from the real distribution file. Keep decoding in BT.709."""
from pathlib import Path
from PIL import Image
import sys,subprocess
root=Path(__file__).resolve().parents[1]
def sample(movie,n,x,y):
 cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(n/60),'-i',str(movie),'-frames:v','1','-filter_threads','1','-vf',f'scale={x}:{y}:in_color_matrix=bt709:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-']
 return Image.frombytes('RGB',(x,y),subprocess.check_output(cmd))
def sheet(frames,cols,w,src,dest):
 h=w*9//16;rows=(len(frames)+cols-1)//cols
 out=Image.new('RGB',((w+6)*cols-6,(h+6)*rows-6),'#080D15')
 for idx,n in enumerate(frames):
  out.paste(sample(src,n,w,h),((idx%cols)*(w+6),(idx//cols)*(h+6)))
 out.save(dest,quality=94,subsampling=0)
if __name__=='__main__':
 sheet([137,460,732,1097,1329,1632,1705,1771,1989,2209,2401,2699,3108,3215,3538,3596,4008,4155],3,640,root/'Prism-154.mp4',root/'全版镜头.jpg')

 sheet([13,154,349,418,505,603,756,836,953,1067,1130,1212,1256,1464,1630],3,560,root/'Prism-48.mp4',root/'精剪镜头.jpg')
