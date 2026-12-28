"""Contact sheet from the distributed H.264, without mockups."""
from pathlib import Path
import av
from PIL import Image
from av.video.reformatter import Colorspace
root=Path(__file__).resolve().parents[1]
frames=[65,323,1098,1329,1617,1763,2391,2780,3083,3595,3779,3948]
out=Image.new('RGB',(1932,1458),'#080D15')
with av.open(str(root/'Shift-154.mp4')) as file:
 st=file.streams.video[0];st.thread_count=3;st.thread_type='AUTO'
 for idx,n in enumerate(frames):
  file.seek(round(n/60/st.time_base),stream=st)
  frame=next(f for f in file.decode(video=0) if round(f.time*60)==n)
  view=Image.fromarray(frame.to_ndarray(format='rgb24',src_colorspace=Colorspace.ITU709))
  out.paste(view.resize((640,360),Image.Resampling.LANCZOS),((idx%3)*646,(idx//3)*366))
out.save(root/'全版镜头.jpg',quality=95,subsampling=0)
