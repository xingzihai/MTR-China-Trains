"""Build the previous player's layout with a searchable database of scenes and provenance."""
from linebook import *
import json
p=home.parent/'source/guide.py'
s=p.read_text()
def swap(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
swap("(out / '万象放映室.html')","(out / 'Atlas' / '沿线放映室.html')")
swap('poster="万象-封面.jpg"','poster="封面.jpg"')
swap('src="Prism-48.mp4"','src="Atlas-48.mp4"')
swap("v.src='Prism-'+seq.length","v.src='Atlas-'+seq.length")
swap('MTR 中国列车 · 放映室','MTR 中国列车 · 沿线放映室')
swap('PRISM · 放映室','PRISM · 沿线放映室')
swap('搜索城市、线路、车型或时速','搜车站、线路、城市或车型')
swap('追加包模型离线渲染','模型离线渲染 · 沿线艺术取景')
swap('点镜头跳转播放，选列车定格查看。速度资料区分运营、设计和历史值。','点车型定格，按 / 搜车站或线路。沿线景色为艺术合成，含历史交路、试验线与运输题材。')
swap('jump(mark(Math.min(seq.length-1,i))+.2)',"jump(mark(Math.min(seq.length-1,i))+(seq[i]==='cr400af' ? .15 : .2))")
for a,b in [('江畔云轨','花博园云轨'),('旧日银幕','沿线银幕'),('像素快车','像素四城'),('飞雪','沿线四季'),('七线出库','十六站出库'),('雨刷过场','八站骤雨'),('水上霓虹','镜桥入夜'),('蓝图扫描','蓝图剖面'),('微缩货场','工业与海港'),('[11.6,"像素"],[19.6','[11.6,"像素"],[13.2,"四季"],[19.6'),('[29.2,"驾驶"],[35.6','[29.2,"驾驶"],[32.4,"骤雨"],[35.6')]:swap(a,b)
db_keys=json.dumps({'48':{k:node('short',k) for k in keys['short']},'154':routes},ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
swap('const mark=i=>','const places='+db_keys+';\nconst place=k=>places[seq.length][k];\nconst mark=i=>')
swap('<div id="title"></div>','<div id="title"></div><p id="routeLine" hidden><a id="stationRef" rel="noopener noreferrer" target="_blank"></a><span id="siteNote"></span></p>')
swap('</style>','#routeLine{font-size:13px;color:#d9e9f5;margin-top:4px}#stationRef{font-weight:700;margin-right:10px;white-space:nowrap}#desc{line-height:1.4}.row small{line-height:1.65}.detail{min-height:108px}</style>')
swap('ref.hidden=!line;',"""ref.hidden=!line;$('routeLine').hidden=!line;""")
swap("set('desc',model+'　·　'+note);","""let [site,sourceURL,extra]=place(seq[n]);
 set('stationRef',site+' ↗');$('stationRef').href=sourceURL;
 set('siteNote',extra);
 set('desc',model+'　·　'+note);""")
swap("b.querySelector('small').textContent=model;","b.querySelector('small').textContent=place(k)[0]+' · '+model;")
swap('norm([name,model,speed,k,tag,extra,basis]',"norm([name,model,speed,k,tag,extra,basis,place(k)[0],place(k)[0]+'站']")
swap('const norm=s=>s.normalize', 'const norm=s=>s.normalize')
swap(".replaceAll('車','车');",".replaceAll('車','车').replaceAll('環','环').replaceAll('黃','黄').replaceAll('龍','龙').replaceAll('銅','铜').replaceAll('鑼','锣').replaceAll('門','门').replaceAll('頭','头').replaceAll('碼','码');")
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
