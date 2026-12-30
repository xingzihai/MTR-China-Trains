"""Produce a contact sheet of decoded frames for SDR inspection. The MP4 remains HDR."""
from PIL import Image
import subprocess as sp
import sys
from pathlib import Path
def still(i,k,size):
 w,h=size
 cmd=['ffmpeg','-v','error','-threads','2','-i','bands/%02d.hevc'%i,'-filter_threads','1','-vf',f"select=eq(n\\,{k}),zscale=w={w}:h={h}:filter=lanczos:t=linear:npl=203,format=gbrpf32le,zscale=p=709,tonemap=mobius:param=0.73:desat=0:peak=3.6,zscale=t=iec61966-2-1:m=709:r=full,format=gbrp,format=rgb24",'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-']
 return Image.frombytes('RGB',size,sp.check_output(cmd))
def sheet(scenes,cols=2,w=640,path='screen.jpg'):
 h=w*9//16
 im=Image.new('RGB',(w*cols,((len(scenes)+cols-1)//cols)*h))
 for j,(i,k) in enumerate(scenes):im.paste(still(i,k,(w,h)),(j%cols*w,j//cols*h))
 im.save(path,quality=95,subsampling=0)
if __name__=='__main__':sheet([(5,104),(10,151),(15,56),(17,12)])
