import json,sys,subprocess,io
from pathlib import Path
from PIL import Image,ImageStat,ImageChops
for scene in sys.argv[1:]:
 f=scene+'.mp4'
 r=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',f]))
 assert len(r['streams'])==1
 s=r['streams'][0]
 meta={t:s[t] for t in ('codec_name','width','height','r_frame_rate','pix_fmt','duration','nb_frames')}
 frames=144 if scene=='brake' else 96
 assert list(meta.values())==['h264',1600,900,'24/1','yuv420p','6.000000' if scene=='brake' else '4.000000',str(frames)]
 print(scene,meta)
 stream=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-i',f,'-vf','scale=320:180:flags=area','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
 n=320*180*3;assert len(stream)==frames*n
 sheet=Image.new('RGB',(1280,540))
 last=None;st=[]
 for i in range(frames):
  im=Image.frombytes('RGB',(320,180),stream[i*n:(i+1)*n])
  if i%(frames//12)==0:
   j=i//(frames//12);sheet.paste(im,((j%4)*320,(j//4)*180))
  bg=ImageStat.Stat(im.convert('L'))
  assert bg.stddev[0]>15
  if last is not None:st.append(ImageStat.Stat(ImageChops.difference(im,last).convert('L')).mean[0])
  last=im
 print('max frame diff',max(st),'@',1+st.index(max(st)),'near static frames',sum(x<.15 for x in st))
 sheet.save(scene+'/sheet.jpg',quality=94)
