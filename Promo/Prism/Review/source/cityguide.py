"""Build the city edition without touching the previous offline player."""
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'source/guide.py'
s=p.read_text()
s=s.replace("(out / '万象放映室.html')","(out / 'Review' / '城市放映室.html')").replace('poster="万象-封面.jpg"','poster="../万象-封面.jpg"').replace('src="Prism-48.mp4"','src="Prism-48-Impact.mp4"').replace("v.src='Prism-'+seq.length+(sound?'-Music':'')+'.mp4';","v.src='Prism-'+seq.length+'-Impact'+(sound?'-Music':'')+'.mp4';")
s=s.replace('MTR 中国列车 · 放映室','MTR 中国列车 · 城市追速').replace('PRISM · 放映室','PRISM · 城市放映室').replace('江畔云轨','银川云轨').replace('旧日银幕','城市银幕').replace('像素快车','像素四城').replace('飞雪','八城一瞬').replace('七线出库','七线十六城').replace('雨刷过场','八城骤雨').replace('水上霓虹','倒影入夜').replace('微缩货场','货场灯箱').replace('[11.6,"像素"],[19.6','[11.6,"像素"],[13.2,"八城"],[19.6').replace('[29.2,"驾驶"],[35.6','[29.2,"驾驶"],[32.4,"骤雨"],[35.6')
s=s.replace('jump(mark(Math.min(seq.length-1,i))+.2)',"jump(mark(Math.min(seq.length-1,i))+(seq[i]==='cr400af' ? .15 : .2))").replace('<div class="keys"><kbd>Space','<a href="对照放映.html">精剪对照 ↗</a><div class="keys"><kbd>Space').replace('追加包模型离线渲染','模型离线渲染 · 城市意象')
assert "v.src='Prism-'+seq.length+'-Impact'+(sound?'-Music':'')+'.mp4'" in s
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
