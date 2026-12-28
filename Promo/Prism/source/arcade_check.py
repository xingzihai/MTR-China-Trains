"""Verify every output frame and sample each beat against the original renderer."""
from arcade import *
import av,csv
rows=list(csv.reader((src.parents[1]/'Shift/逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
sheet=Image.new('RGB',(384*4,216*6))
for n,ver in enumerate(['short','all']):
 column=[2,1][n];first=[6.4,11.6][n]
 roster=[next(row[-1]for row in rows if row[column]==f'{(first+beat*.4):.1f}') for beat in range(4)]
 assert roster==keys[ver],roster
 back=scene(ver=='short')
 measures=[]
 with av.open(str(target/(ver+'.mp4'))) as f:
  st=f.streams.video[0]
  assert not f.streams.audio
  st.thread_count=1
  assert (st.width,st.height,st.average_rate,st.frames,st.colorspace,st.format.name)==(1920,1080,60,96,1,'yuv420p')
  motion=[]
  for i,fr in enumerate(f.decode(video=0)):
   assert fr.pts*fr.time_base*60==i
   plane=np.frombuffer(fr.planes[0],np.uint8,count=fr.planes[0].line_size*1080).reshape(1080,-1)[2::5,2:1920:5].astype('i2')
   if i:motion.append(float(abs(plane-prev).mean()))
   prev=plane
   if i%24 in (0,12,23):
    idx=(0,12,23).index(i%24)
    im=fr.to_ndarray(format='rgb24',src_colorspace=av.video.reformatter.Colorspace.ITU709)[2::5,2::5]
    ref=np.asarray(render(back,ver,i),dtype='i2')
    measures.append(float(abs(ref-im).mean()))
    sheet.paste(Image.fromarray(im),(384*(i//24),216*(n*3+idx)))
  assert i==95 and min(motion)>.5 and max(measures)<6,(i,motion,measures)
  print(ver,roster,'96 frames, 60fps, 1080p, BT709, yuv420p; min luma movement %.2f, max MAE %.2f'%(min(motion),max(measures)),flush=True)
sheet.save(target/'check.png')
