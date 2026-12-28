import subprocess as sp,sys
from cut import *
def mux(ver,clean=False):
 number=len(sheets[ver])
 silent=tmp/(ver+'.mp4')
 voice='beat' if clean else 'mambo'
 if clean:
  # The audio-only master has a separate opening through frame 95.
  manifest=tmp/(ver+'-head.txt')
  manifest.write_text("file 'cold.mp4'\nfile '"+silent.name+"'\ninpoint 1.600000\n")
  files=['-f','concat','-safe','0','-i',str(manifest)]
 else:files=['-i',str(silent)]
 output=root/(f'Velocity-{number}'+('-Music' if clean else '')+'.mp4')
 sp.run(['ffmpeg','-nostdin','-v','error','-y',*files,'-i',str(tmp/f'{ver}-{voice}.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','288k','-ar','48000','-movflags','+faststart','-metadata',f'title=逐速  /  {number} 款中国列车 · MTR','-metadata','artist=xingzihai','-metadata','comment=模型离线渲染  /  https://github.com/xingzihai/MTR-China-Trains',str(output)],check=True)
 print(output,output.stat().st_size,flush=True)
def cleanintro():
 import cut
 _txt=cut.txt
 def text(word,*a,**kw):
  if word=='AI 配音  /  曼波':return _txt('powered by xingzihai',960,983,28,F,.93,1,0,.5)
  return _txt(word,*a,**kw)
 cut.txt=text
 cut.length=lambda v:96
 cut.sheets['cold']=sheets['short']
 cut.video('cold')
def export():
 header=['全版拍号','全版切入秒','精剪切入秒','编组','车型与特征','公里每小时','速度依据','选取说明','来源','图鉴编号']
 data=[header]
 for i,k in enumerate(full):
  c=catalog[k]
  data.append([str(i+1),f'{1.6+i*.4:.1f}',f'{1.6+short.index(k)*.4:.1f}' if k in short else '',c['label'],c['model'],str(c['speed']),'园区限速' if k=='byd' else c['basis'],c['note2'],c['url'],k])
 (root/'车型与速度来源.tsv').write_text('\n'.join('\t'.join(l) for l in data)+'\n',encoding='utf-8-sig')
if __name__=='__main__':
 export()
 for v in sys.argv[1:]:
  mux(v)
  if not (tmp/'cold.mp4').exists():cleanintro()
  mux(v,True)
