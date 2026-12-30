"""Eight SDR proof stills decoded from the new HDR final on the integrated GPU."""
from pathlib import Path
from PIL import Image
from package import filename
from retime import frame
import subprocess
nlist=[frame(n) for n in (69,756,1568,1800,1934,2965,4187,4512)]

def grab(n):
 vf='hwdownload,format=p010le,format=yuv420p10le,zscale=w=800:h=450:filter=lanczos:t=linear:npl=203,format=gbrpf32le,zscale=p=709,tonemap=mobius:param=0.73:desat=0:peak=3.6,zscale=t=iec61966-2-1:m=709:r=full,format=gbrp,format=rgb24'
 data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-ss',f'{(n-0.1)/60:.8f}','-hwaccel','vaapi','-hwaccel_output_format','vaapi','-hwaccel_device','/dev/dri/renderD128','-i',filename,'-map','0:v:0','-an','-filter_threads','1','-vf',vf,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
 assert len(data)==800*450*3
 return Image.frombytes('RGB',(800,450),data)
if __name__=='__main__':
 dst=filename.parent/'制作记录'
 dst.mkdir(exist_ok=True)
 out=Image.new('RGB',(1606,1818),'#11141b')
 for i,n in enumerate(nlist):out.paste(grab(n),(806*(i%2),456*(i//2)))
 out.save(dst/'精修版抽帧-SDR.jpg',quality=95,subsampling=0)
 out.thumbnail((920,1100));out.save('readback.jpg',quality=90)
 print('Readback frames',nlist)
