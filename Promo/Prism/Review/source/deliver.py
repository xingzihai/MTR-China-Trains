"""Two listening tests. B keeps A's H.264 stream. C keeps B's exact AAC packets."""
import os,sys,subprocess as sp
from pathlib import Path
base=Path(__file__).resolve().parents[1]
A=base.parent/'Prism-48.mp4'
B=base/'Prism-48-Theme.mp4'
C=base/'Prism-48-Impact.mp4'
d=Path(os.getenv('TRIAL_TMP','/tmp/prism-firstwatch'))
def trans(args):sp.run(['ffmpeg','-nostdin','-hide_banner','-v','error','-y',*map(str,args)],check=True)
def finish(name,title):
 return ['-metadata','artist=xingzihai','-metadata','title=轨变 · 万象 / 48 款精剪 · '+title,'-metadata','comment=追加包模型离线渲染 | AI 配音 曼波 | https://github.com/xingzihai/MTR-China-Trains','-movflags','+faststart',name]
def audio():
 trans(['-i',A,'-i',d/'theme.wav','-map','0:v:0','-map','1:a:0','-map_chapters',0,'-c:v','copy','-c:a','aac','-b:a','320k','-ar',48000]+finish(B,'旋律试听'))
def video():
 from journey import process
 process(False)
if __name__=='__main__':
 if len(sys.argv)<2 or 'B' in sys.argv:audio()
 if len(sys.argv)<2 or 'C' in sys.argv:video()
