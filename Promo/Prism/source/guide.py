"""Build the stand-alone local Prism player. Run with Python 3 and Pillow."""
import base64
import csv
import io
import json
from pathlib import Path
from PIL import Image

out = Path(__file__).resolve().parents[1]
fine = out.parents[1] / 'Fine'
source = out.parent / 'Velocity' / '车型与速度来源.tsv'
with source.open(encoding="utf-8-sig") as f:
    rows = list(csv.reader(f, delimiter="\t"))[1:]
full = [row[-1] for row in rows]
assert full[41] == 'nn1' and full[75] == 'red'
full[41], full[75] = full[75], full[41]
short = [row[-1] for row in sorted((r for r in rows if r[2]), key=lambda r: float(r[2]))]
assert len(set(full)) == 154 and len(set(short)) == 48 and set(short) <= set(full)
if (out / '逐拍表.tsv').is_file():
    with (out / '逐拍表.tsv').open(encoding='utf-8-sig') as f:
        revised = list(csv.reader(f, delimiter='\t'))[1:]
    assert [row[-1] for row in revised] == full
    assert all(abs(float(r[1])-1.6-.4*i)<1e-5 for i,r in enumerate(revised))
    rows = revised
src = {}
for section, tag in [('Metro','地铁'), ('Rail','国铁'), ('Urban','城轨')]:
    data = (fine / section / 'gallery/catalog.js').read_text(encoding='utf8')
    for card in json.loads(data.split('=',1)[1].strip().rstrip(';')):
        target = fine / section / card['image']
        # Small embedded poster thumbnails keep the page usable next to just the four MP4s.
        with Image.open(target) as image:
            image.draft('RGB', (216,96))
            image.thumbnail((216,120), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            image.save(buffer, 'WEBP', quality=74)
            thumb = base64.b64encode(buffer.getvalue()).decode('ascii')
        src[card['key']] = [tag,card.get('train',card.get('category','')),thumb]
db = {}
for i, a, b, name, model, speed, basis, note, url, key in rows:
    assert url.startswith(('https://','http://'))
    db[key] = [name, model, int(speed), basis, note, url, *src[key]]
chapters = {
    "48": [[0,"冲镜"],[2,"胶片"],[4.8,"翻梁"],[6.4,"像素"],[8,"蓝图"],[11.2,"水墨"],[15.6,"追越"],[17.2,"漫画"],[22.4,"沙盘"]],
    "154": [[0,"冲镜"],[5.2,"街景"],[11.6,"像素"],[19.6,"出库"],[29.2,"驾驶"],[35.6,"夜航"],[38.8,"蓝图"],[50.4,"水墨"],[57.6,"漫画"],[64.8,"沙盘"]]
}
shots = {
    "48": [[0,"磁浮冲镜"],[1.6,"江畔云轨"],[2,"旧日银幕"],[4.8,"穿楼翻梁"],[6.4,"像素快车"],[8,"蓝图扫描"],[9.6,"车窗接力"],[11.2,"水墨山河"],[13.6,"落日镜桥"],[15.6,"并行追越"],[17.2,"网点漫画"],[19.2,"破框超车"],[20,"站台过车"],[20.4,"磁浮飞城"],[22.4,"桌上沙盘"],[24.4,"拉杆点灯"],[26,"片尾署名"]],
    "154":[[0,"磁浮冲镜"],[1.6,"江畔云轨"],[2,"旧日银幕"],[5.2,"电车街角"],[6.8,"套色印刷"],[11.6,"像素快车"],[13.2,"飞雪"],[16.4,"穿楼翻梁"],[18.8,"进隧道"],[19.6,"七线出库"],[26,"隧道"],[26.8,"停站开门"],[27.6,"熊猫吊环"],[29.2,"驾驶会车"],[32.4,"雨刷过场"],[35.6,"水上霓虹"],[38.8,"蓝图扫描"],[42,"微缩货场"],[48.8,"车窗接力"],[50.4,"水墨山河"],[53.2,"落日镜桥"],[54.8,"并行追越"],[57.6,"网点漫画"],[60,"破框超车"],[62.4,"站台过车"],[62.8,"磁浮飞城"],[64.8,"桌上沙盘"],[66.8,"拉杆点灯"],[68.4,"片尾署名"]]
}
page = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="x-dns-prefetch-control" content="off">
<title>轨变 · 万象 PRISM · 放映室 · MTR 中国列车</title>
<style>
*{box-sizing:border-box}html{color-scheme:dark;--ink:#f2f7ff;--gray:#9eafc0;--line:#243445;--mint:#66eadf;--sun:#ff8758;--panel:#0e1926;--font:'Noto Sans CJK SC','Microsoft YaHei',sans-serif;--mono:'SFMono-Regular',Consolas,'Liberation Mono',monospace}
body{margin:0;min-height:100vh;color:var(--ink);background:radial-gradient(ellipse at 15% -25%,#182c40 0,transparent 50%) no-repeat,#070e17;font:14px/1.5 var(--font)}
h1,h2,p{margin:0}button,input{background:none;color:inherit;font:inherit;margin:0;border:0;padding:0}button,a,input[type=range]{cursor:pointer}a{color:var(--mint);text-decoration:none}button:focus-visible,a:focus-visible,input:focus-visible{outline:2px solid var(--mint);outline-offset:-2px}button{transition:color .18s,background .18s,border-color .18s}button:hover,a:hover{color:white}button:disabled{opacity:.36;cursor:default}
[hidden]{display:none!important}svg{fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;width:20px;height:20px;flex:none}time,.counter{font:13px var(--mono);letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.wrap{max-width:1920px;width:95%;margin:0 auto;padding-bottom:18px}header,.brand,.actions,.tabs,.find,.ribbon,.row,.flex,.keys,.push,.detail,.transport,.control,.rates,footer{display:flex;align-items:center}.push,footer,header,.detail,.control{justify-content:space-between}
header{height:80px;gap:12px}.brand{gap:16px}.brand svg{width:45px;height:40px}.brand h1{transform:skew(-11deg);font-weight:900;font-size:29px;line-height:1;letter-spacing:.06em}.brand h1 span{font:italic 900 16px Arial,sans-serif;letter-spacing:.12em;color:var(--sun);margin-left:7px}.brand p{border-left:1px solid #47607a;padding-left:19px;color:#bfd1e2;font-size:13px;letter-spacing:.06em}
.actions,.transport,.flex{gap:14px}.tabs,.rates{background:#09121e;border:1px solid var(--line);padding:3px;border-radius:7px}.tabs button,.rates button{padding:7px 14px;border-radius:4px;line-height:1.5;font-weight:600;font-size:13px;color:#a4b7ca}.tabs button:hover,.rates button:hover{color:#fff;background:#1a2838}.tabs button[aria-pressed=true]{background:var(--ink);color:#0b1220}.tabs.sound button[aria-pressed=true],.rates button[aria-pressed=true]{background:#19333d;color:var(--mint)}.rates button{padding:3px 10px;font:600 14px/1.7 var(--mono)}
.ico{width:34px;height:36px;display:inline-grid;place-items:center;border-radius:6px;color:#bbcede}.ico:hover:not(:disabled){background:#203245;color:white}.ico[aria-pressed=true]{color:var(--mint);background:#183444}
main{display:grid;grid-template-columns:minmax(0,1fr) clamp(330px,25vw,430px);gap:clamp(15px,1.5vw,26px)}
.stage{min-width:0}.player{background:#04080d;border:1px solid #253141;border-radius:10px;overflow:hidden;box-shadow:0 12px 40px -24px #000;position:relative}.screen{position:relative;aspect-ratio:16/9;background:#020409;display:grid;place-items:center}
video{width:100%;display:block;object-fit:contain;aspect-ratio:16/9;cursor:pointer}
#error{background:#091723ef;position:absolute;inset:auto 0 0;padding:12px;text-align:center;color:#fec9b7}
#play{border-radius:50%;width:36px;height:36px;color:#08141f;background:var(--sun)}#play:hover{background:#ffa982;transform:scale(1.05)}#play svg{width:18px;height:18px}
.scrub{height:16px;position:relative;margin:-6px 0 -3px;z-index:1;--ratio:0%}.track{position:absolute;top:6px;width:100%;height:4px;background:#324457}.track i{position:absolute;width:2px;height:100%;background:#081321}
#fill{background:var(--sun);position:absolute;inset:0 auto 0 0;width:var(--ratio)}#seek{width:100%;height:100%;position:absolute;inset:0;opacity:0}.scrub:focus-within .track{outline:1px solid white}.scrub:after{content:'';position:absolute;width:11px;height:11px;left:var(--ratio);top:8px;transform:translate(-50%,-50%);background:var(--sun);border-radius:50%;pointer-events:none;opacity:0}.scrub:hover:after,.scrub:focus-within:after{opacity:1}
.control{padding:6px 15px 13px}.transport{gap:7px}.control time{margin-left:7px;color:#fff}.control time span{color:#8fa4b7}.chapter{color:#90a6bb;font:12px var(--mono)}.chapter:before{content:"";display:inline-block;background:var(--mint);border-radius:50%;width:6px;height:6px;vertical-align:middle;margin-right:9px;box-shadow:0 0 12px #62f8ef66}.ribbon{gap:5px;margin:19px 0 18px;overflow:auto;scrollbar-width:thin;scrollbar-color:#263c51 transparent}
.rack{flex:1;white-space:nowrap;padding:8px 6px 6px;text-align:left;border-top:2px solid #304054;color:#b5c7d8;font-size:13px;font-weight:600}.rack time{display:block;margin-bottom:3px;font-size:11px;color:#839bb2}.rack:hover{border-color:#f9b29b}.rack[aria-current=true]{border-color:var(--sun);background:linear-gradient(180deg,#ef64261c,transparent);color:var(--sun)}.rack[aria-current=true] time{color:var(--sun)}
.detail{gap:18px;padding:13px 2px 7px;border-top:1px solid var(--line);min-height:88px}.detail>div:last-child{text-align:right;white-space:nowrap}
#title{font-size:clamp(18px,1.7vw,25px);font-weight:800}#desc{font-size:13px;color:#adc0d2;margin-top:5px}#speed{font:italic 800 26px/1.2 Arial,sans-serif;color:var(--mint)}#basis,#reference{font-size:12px;color:var(--gray)}#reference{margin-left:8px;color:var(--mint)}.copy{max-width:72ch}
aside{background:var(--panel);border:1px solid var(--line);overflow:hidden;border-radius:10px;display:flex;flex-direction:column;height:0;min-height:100%}.panel{padding:15px 15px 11px;border-bottom:1px solid var(--line)}
h2{font-size:18px;letter-spacing:.04em}.counter{color:var(--mint)}.find{margin:12px 0;position:relative}.find svg{position:absolute;left:11px;color:var(--gray);width:16px}.find input{width:100%;font-size:13px;height:38px;border-radius:6px;border:1px solid #2b3c50;background:#06111d;padding:0 10px 0 34px}.find input::placeholder{color:#8c9db0}
.filters{display:flex;gap:10px}.filters button{color:var(--gray);flex:1;padding:5px 0;font-size:13px;border-radius:4px}.filters button[aria-pressed=true]{background:#1e3a46;color:var(--mint)}.filters button:hover{color:white}
#rows{overflow-y:auto;flex:1;scrollbar-width:thin;scrollbar-color:#33495e transparent;overscroll-behavior:contain}.row{width:100%;text-align:left;gap:11px;padding:12px;border-bottom:1px solid #203042;border-left:3px solid transparent}.row:hover{background:#172638}.row[aria-current=true]{background:linear-gradient(90deg,#1b4149,#102730);border-left-color:var(--mint)}.row img{width:clamp(76px,6.4vw,108px);aspect-ratio:2;object-fit:cover;border-radius:4px}.row .cap{flex:1;min-width:0}.row b,.row small{display:block;white-space:nowrap;text-overflow:ellipsis;overflow:hidden}.row b{font-size:14px}.row small{color:var(--gray);font-size:12px;margin-top:4px}.row time{text-align:right;color:var(--gray);font-size:12px}.row time span{display:block;color:#d3e4f5;font-size:13px;margin-bottom:5px}.row[aria-current=true] b,.row[aria-current=true] time span{color:var(--mint)}
#empty{text-align:center;color:var(--gray);padding:32px 10px}#empty button{display:block;color:var(--mint);margin:10px auto 0}
footer{padding:18px 0 3px;border-top:1px solid var(--line);margin-top:21px;gap:16px;color:var(--gray);font-size:12px;flex-wrap:wrap}footer strong{color:#d9e7f4}.keys{gap:9px}kbd{font:12px var(--mono);padding:3px 6px;border-radius:4px;background:#142232;border:1px solid #293c50;color:#ddf0ff}
body.wide{background:#010508}.wide .wrap{width:min(95%,calc((100dvh - 162px)*16 / 9));min-width:min(800px,96%)}.wide main{display:block}.wide aside,.wide footer,.wide .detail,.wide .ribbon{display:none}.wide header{height:68px}.wide .brand p{display:none}
@media(max-width:1160px){.brand p,.keys{display:none}.ribbon{gap:3px}.rack{font-size:12px}.chapter{display:none}.actions,.flex{gap:8px}.rates button{padding:3px 7px}.control{padding-inline:10px}}
@media(max-width:960px){main{display:block}.wrap{width:min(94vw,800px)}aside{margin-top:16px;min-height:0;height:min(72vh,630px)}.panel{padding:15px}header{height:72px}.row img{width:100px}.brand{gap:10px}.tabs button{padding:7px 11px}.brand h1{font-size:24px}.brand h1 span{font-size:14px}footer{margin-top:16px} .detail{padding-top:10px}.row b{white-space:normal}}
@media(max-width:680px){.wrap{width:94vw}.brand svg{width:31px;height:30px}header,.wide header{height:auto;padding:12px 0;flex-wrap:wrap;gap:10px}.brand h1{font-size:22px}.brand h1 span{font-size:13px}.brand p{display:none}.actions{width:100%;gap:6px}.tabs{flex:auto}.tabs button{font-size:12px;flex:auto;padding:7px 5px}.actions>.ico{position:absolute;top:10px;right:3vw}.control time{font-size:11px;margin-left:3px}.control time .total{display:none}.control{padding:5px 7px 9px}.transport,.flex{gap:1px}.ico{width:31px;height:34px}.ico svg{width:17px;height:17px}#play{width:29px;height:29px}#play svg{width:16px;height:16px}.rates button{padding:3px 6px;font-size:11px}.rates{padding:1px}.ribbon{margin:12px 0;gap:5px;padding-bottom:4px}.rack{min-width:70px;font-size:12px}.detail{align-items:flex-start;gap:9px;min-height:96px}.detail #speed{font-size:19px}.detail #desc{font-size:12px}.detail #title{font-size:17px}.detail #reference{display:block;margin-top:3px}.panel{padding:12px}.row{padding:11px 10px;gap:9px}.row img{width:80px}.row b{font-size:13px}footer{font-size:12px}#full{display:none}.wide .wrap{min-width:0;width:94%}}
@media(max-width:380px){.rates button{padding:3px 4px}.control{padding-inline:3px}.brand h1 span{display:none}}
.chapter select{border:none;color:#c5d9ed;padding:4px 0 4px 3px;border-radius:4px;background:#04080d;cursor:pointer;font:13px var(--font);max-width:150px;vertical-align:middle}.chapter select:focus-visible{outline:1px solid var(--mint)}#loop svg{width:18px}
@keyframes live{0%{transform:scale(.7);opacity:.35}60%{transform:scale(1.32)}100%{transform:scale(1);opacity:1}}
.live:before{animation:live .45s ease-out}
@media(min-width:681px) and (max-width:815px),(min-width:1161px) and (max-width:1260px){.chapter{display:none}}
@media(min-width:348px) and (max-width:680px){#full{display:inline-grid}}
@media(max-width:350px){.control time{font-size:10px;margin-left:1px}.rates button{padding:3px}.ico{width:29px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style>
</head>
<body>
<div class="wrap">
<header>
 <div class="brand"><svg aria-hidden="true" viewBox="0 0 45 40" stroke="none" style="stroke:none"><path d="M2 37 17 4H27L12 37Z" fill="#ff8758"/><path d="M16 37 31 4H41L29 30 22 30 19 37Z" fill="#e5f3ff"/><path d="M23 37 25 32H40L38 37Z" fill="#66eadf"/></svg><h1>轨变 · 万象<span>PRISM</span></h1><p>MTR 中国列车 · 放映室</p></div>
 <div class="actions">
  <div id="edit" class="tabs" role="group" aria-label="时长"><button aria-pressed="true">48 款精剪</button><button aria-pressed="false">154 款全片</button></div>
  <div id="sound" class="tabs sound" role="group" aria-label="音轨"><button aria-pressed="true">曼波配音</button><button aria-pressed="false">无配音</button></div>
  <button id="wide" class="ico" title="沉浸模式 · T" aria-label="沉浸模式" aria-pressed="false"></button>
 </div>
</header>
<main>
<section class="stage" aria-label="放映区">
 <div class="player">
  <div class="screen"><video id="film" playsinline preload="metadata" controls tabindex="-1" poster="万象-封面.jpg" src="Prism-48.mp4" aria-label="轨变 · 万象宣传片"></video><p id="error" hidden></p></div>
  <div class="scrub"><div class="track"><div id="fill"></div><div id="marks"></div></div><input id="seek" type="range" min="0" max="28.8" value="0" step="0.016666667" aria-label="影片进度"></div>
  <div class="control">
   <div class="transport"><button id="prev" class="ico" title="上一拍 · ←" aria-label="上一拍"></button><button id="play" class="ico" title="播放 · 空格" aria-label="播放"></button><button id="next" class="ico" title="下一拍 · →" aria-label="下一拍"></button><time id="clock"></time></div>
   <label class="chapter" title="跳到其他镜头"><select id="chapter" aria-label="跳到其他镜头"></select></label>
   <div class="flex"><div id="rates" class="rates" role="group" aria-label="播放速度"><button aria-pressed="true">1×</button><button aria-pressed="false">½×</button><button aria-pressed="false">¼×</button></div>
   <button id="loop" class="ico" title="循环当前镜头 · L" aria-label="循环当前镜头" aria-pressed="false"></button><button id="mute" class="ico" title="静音 · M" aria-label="静音"></button><button id="full" class="ico" title="全屏 · F" aria-label="全屏"></button></div>
  </div>
 </div>
 <nav class="ribbon" aria-label="精彩镜头"></nav>
 <section class="detail"><div class="copy"><div id="title"></div><p id="desc"></p></div>
 <div><div id="speed"></div><span id="basis"></span><a id="reference" href="#" target="_blank" rel="noopener noreferrer" hidden>依据 ↗</a></div></section>
</section>
<aside>
 <div class="panel">
  <div class="push"><h2>逐拍选车</h2><span id="count" class="counter"></span></div>
  <label class="find"><svg viewBox="0 0 24 24"><circle cx="10" cy="10" r="7"/><path d="M15 15 21 21"/></svg><input type="search" autocomplete="off" id="query" placeholder="搜索城市、线路、车型或时速" aria-label="搜索城市、线路、车型或时速"></label>
  <div id="filters" class="filters" role="group" aria-label="按系列筛选"><button aria-pressed="true">全部</button><button aria-pressed="false">国铁</button><button aria-pressed="false">地铁</button><button aria-pressed="false" title="有轨电车、单轨与磁浮">其他城轨</button></div>
 </div>
 <div id="rows"></div>
</aside>
</main>
<footer><span><strong>powered by xingzihai</strong>　·　追加包模型离线渲染<span id="credit">　·　曼波 AI 配音</span></span>
 <div class="keys"><kbd>Space</kbd>播放 <kbd>←</kbd><kbd>→</kbd>逐拍 <kbd>L</kbd>循环 <kbd>T</kbd>沉浸 <kbd>/</kbd>搜索</div>
 <a target="_blank" rel="noopener noreferrer" href="https://github.com/xingzihai/MTR-China-Trains/releases">免费下载追加包 ↗</a>
</footer>
</div>
<script>
const {full, short, chapters, shots, db} = __DATA__;

const $=id=>document.getElementById(id), v=$('film'), q=$('query'), rail=document.querySelector('.ribbon'), scrub=document.querySelector('.scrub'), rows=$('rows'), seek=$('seek');
const icon=(el,markup,fill=false)=>{$(el).innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" '+(fill?'style="fill:currentColor;stroke:none"':'')+'>'+markup+'</svg>'};
icon('loop','<path d="M3 10V8A3 3 0 0 1 6 5H20L16 1M20 5 16 9M21 14V16A3 3 0 0 1 18 19H4L8 23M4 19 8 15"/>');
icon('wide','<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M3 8H21M3 16H21"/>');
icon('full','<path d="M3 9V3H9M15 3H21V9M21 15V21H15M9 21H3V15"/>');
icon('prev','<path d="M19 5 9 12 19 19Z" fill="currentColor"/><path d="M5 5V19"/>');
icon('next','<path d="M5 5 15 12 5 19Z" fill="currentColor"/><path d="M19 5V19"/>');
const playMark='<path d="M6 3 21 12 6 21Z"/>', pauseMark='<rect x="5" y="4" width="5" height="16" rx="1"/><rect x="14" y="4" width="5" height="16" rx="1"/>';
const press=(id,i)=>[...$(id).children].forEach((b,j)=>b.setAttribute('aria-pressed',i===j));
const wire=(id,fn)=>[...$(id).children].forEach((b,j)=>b.onclick=()=>{press(id,j);fn(j)});
const norm=s=>s.normalize('NFKC').toLowerCase().replace(/[\s·–—-]+/g,'').replaceAll('線','线').replaceAll('綫','线').replaceAll('鐵','铁').replaceAll('島','岛').replaceAll('灣','湾').replaceAll('觀','观').replaceAll('車','车');
const pad=i=>String(i).padStart(2,'0');
const stamp=s=>{let k=Math.floor(s*10+.00001);return pad(Math.floor(k/600))+':'+pad(Math.floor(k/10)%60)+'.'+k%10};
const mark=i=>1.6+i*.4;
const duration=()=>seq.length===48?28.8:71.2;
let seq=short,sound=0,rate=1,filter=0,idx=-9,chapter=-1,buttons=[],pending=null,refresh=0,scrollOff=0,dragging=false,played=false;
let loop=false,shot=-1;
const currentShot=t=>shots[seq.length].reduce((j,item,i)=>item[0]<=t+.000001?i:j,0);
const set=(id,s)=>{$(id).textContent=s};
const view=()=>{if(window.innerWidth<=960&&v.getBoundingClientRect().top<-20)v.scrollIntoView({block:'start'})};
const button=(where,label,fn)=>{let b=document.createElement('button');b.textContent=label;b.onclick=fn;where.append(b);return b};
function ended(t){return t>=mark(seq.length-1)+2-.00001}
function indexAt(t){return t<1.599999?-1:ended(t)?seq.length:Math.min(seq.length-1,Math.floor((t-1.6)*2.5+.000001))}
function show(t,force=false,follow=true){
 let n=indexAt(t), subs=chapters[seq.length], scene=0;
 if(!dragging)seek.value=t;
 scrub.style.setProperty('--ratio',Math.max(0,Math.min(100,t/duration()*100))+'%');
 let text=stamp(t);
 if($('clock').dataset.at!==text||force){
   $('clock').dataset.at=text;
   $('clock').innerHTML=text+'<span class="total"> / '+stamp(duration())+'</span>';
   seek.setAttribute('aria-valuetext',text);
 }
 for(let j=1;j<subs.length;j++)if(subs[j][0]<=t+.000001)scene=j;
 if(chapter!==scene||force){
   chapter=scene;
   [...rail.children].forEach((b,j)=>b.setAttribute('aria-current',j===scene));
   let b=rail.children[scene],a=rail.getBoundingClientRect(),z=b.getBoundingClientRect();
   if((z.left<a.left||z.right>a.right)&&!rail.matches(':hover'))rail.scrollLeft+=z.left-a.left-8;
 }
 let shotIdx=currentShot(t);
 if(shot!==shotIdx||force){
   shot=shotIdx;$('chapter').selectedIndex=shot;
   let dot=$('chapter').parentElement;
   dot.classList.remove('live');void dot.offsetWidth;dot.classList.add('live');
 }
 if(n===idx&&!force)return;
 if(buttons[idx])buttons[idx].removeAttribute('aria-current');
 idx=n;
 $('prev').disabled=n<0&&t<=.001;
 $('next').disabled=n>=seq.length-1;
 let line=buttons[n],ref=$('reference');
 ref.hidden=!line;
 if(!line){
  set('title',n<0?'从 25 到 430 km/h':'轨变 · 万象　/　中国列车追加包');
  set('desc',n<0?'点镜头跳转播放，选列车定格查看。速度资料区分运营、设计和历史值。':'列车驶入桌上沙盘。扳下拉杆，点亮整座城。');
  set('speed',seq.length+' 款');
  set('basis','150 BPM　·　60 fps');
  return;
 }
 line.setAttribute('aria-current','true');
 const [name,model,speed,basis,note,url]=db[seq[n]];
 set('title',pad(n+1)+'　'+name);
 set('desc',model+'　·　'+note);
 set('speed',speed+' km/h');
 set('basis',basis);ref.href=url;
 if(follow&&!line.hidden&&!document.body.classList.contains('wide')&&performance.now()>=scrollOff&&document.activeElement!==q){
   const a=rows.getBoundingClientRect(),b=line.getBoundingClientRect();
   if(b.top<a.top||b.bottom>a.bottom)rows.scrollTop+=b.top-a.top-(a.height-b.height)*.32;
 }
}
function update(){
 if(loop&&!v.seeking&&shot>=0&&v.currentTime>=(shots[seq.length][shot+1]?.[0]??duration())-.002){
   jump(shots[seq.length][shot][0],true)
 }else show(v.currentTime);
 if(!v.paused&&!v.ended)refresh=requestAnimationFrame(update)
}
function playing(){
 const run=!v.ended&&!v.paused;
 icon('play',run?pauseMark:playMark,true);
 const label=run?'暂停':v.ended?'重播':'播放';
 $('play').setAttribute('aria-label',label);$('play').title=label+' · 空格';
 cancelAnimationFrame(refresh);
 if(run)refresh=requestAnimationFrame(update);
}
function soundIcon(){
 const m=v.muted||v.volume===0;
 icon('mute','<path d="M3 9H7L12 5V19L7 15H3Z"/>'+(m?'<path d="M16 9 22 15M22 9 16 15"/>':'<path d="M16 8Q20 12 16 16M19 5Q25 12 19 19"/>'));
 $('mute').title=(m?'取消静音':'静音')+' · M';$('mute').setAttribute('aria-label',m?'取消静音':'静音');
}
function start(){v.play().catch(e=>{if(e.name!=='AbortError'&&e.name!=='NotAllowedError')warning()})}
function jump(t,play=false){
 t=Math.min(duration(),Math.max(0,t));
 if(!play)v.pause();
 if(v.readyState===0){pending={t,play};return}
 pending=null;
 v.currentTime=t;
 show(t,true);
 if(play)start();
}
function toggle(){if(v.paused||v.ended){if(v.ended||v.currentTime>=duration()-.001)jump(0,true);else start()}else v.pause()}
function car(i){
 scrollOff=0;
 if(i<0)jump(0);else jump(mark(Math.min(seq.length-1,i))+.2);
 view()
}
function step(d){car(Math.max(-1,Math.min(seq.length-1,indexAt(v.currentTime)+d)))}
function apply(){
 let key=norm(q.value),count=0;
 for(let b of buttons){
  b.hidden=(filter>0&&b.tag!==['','国铁','地铁','城轨'][filter])||!b.search.includes(key);
  if(!b.hidden)count++;
 }
 $('empty').hidden=count>0;set('count',count+' / '+seq.length);
 rows.scrollTop=0;
}
function build(){
 rows.replaceChildren();rail.replaceChildren();$('marks').replaceChildren();
 buttons=seq.map((k,i)=>{
  let [name,model,speed,basis,note,url,tag,extra,pic]=db[k];
  let b=button(rows,'',()=>car(i)); b.className='row';b.dataset.key=k;
  b.innerHTML='<img alt="" loading="lazy"><span class="cap"><b></b><small></small></span><time><span></span>'+mark(i).toFixed(1)+' s</time>';
  b.querySelector('img').src='data:image/webp;base64,'+pic;
  b.querySelector('b').textContent=name;b.querySelector('small').textContent=model;
  b.querySelector('time span').textContent=speed+' km/h';
  b.title=name+' · '+model+' · '+basis+' '+speed+' km/h';
  b.search=norm([name,model,speed,k,tag,extra,basis].join(' '));b.tag=tag;
  return b;
 });
 const empty=document.createElement('div');empty.id='empty';empty.textContent='这版里没有匹配的列车';rows.append(empty);
 if(seq===short)button(empty,'在 154 款全片中查找',()=>$('edit').children[1].click());
 button(empty,'清除筛选',()=>{q.value='';$('filters').children[0].click()});
 seek.max=duration();
 $('chapter').replaceChildren();
 for(let [time,name] of shots[seq.length])$('chapter').append(new Option(stamp(time)+'  '+name,String(time)));
 for(let [time,label] of chapters[seq.length]){
   let b=button(rail,'',()=>{view();jump(time,true)});b.className='rack';b.innerHTML='<time>'+stamp(time)+'</time>'+label;
   let marker=document.createElement('i');marker.style.left=time/duration()*100+'%';$('marks').append(marker);
 }
 idx=-9;chapter=-1;apply();
}
function source(next,audio){
 if(next===seq&&audio===sound)return;
 let was=pending||{t:v.currentTime,play:!v.paused&&!v.ended},target=was.t;
 if(next!==seq){
  let active=indexAt(was.t),mapped=next.indexOf(seq[active]);
  if(mapped>=0)target=mark(mapped)+was.t-mark(active);
  else if(active>=seq.length)target=mark(next.length-1)+was.t-mark(seq.length-1);
  else if(active>=0){
    let nearest=next.findIndex(k=>db[k][2]>=db[seq[active]][2]);target=mark(Math.max(0,nearest))+.2;
  }
  seq=next;build();
 }
 sound=audio;pending={t:Math.min(duration()-.02,target),play:was.play};
 $('error').hidden=true;$('credit').hidden=!!sound;
 v.pause();
 v.src='Prism-'+seq.length+(sound?'-Music':'')+'.mp4';
 v.load();show(pending.t,true);
}
wire('edit',n=>source(n?full:short,sound));wire('sound',n=>source(seq,n));
wire('rates',n=>{rate=[1,.5,.25][n];v.playbackRate=rate});
wire('filters',n=>{filter=n;apply()});
v.addEventListener('loadedmetadata',()=>{
 v.playbackRate=rate;
 if(pending){const {t,play}=pending;pending=null;if(t>0||play)jump(t,play)}
 show(v.currentTime,true)
});
v.addEventListener('seeked',()=>{if(!pending)show(v.currentTime,true)});
v.addEventListener('timeupdate',()=>{if(v.paused&&!pending)show(v.currentTime)});
function warning(){let name=v.src.split('/').pop();$('error').hidden=false;set('error','无法加载 '+name+'。请将该文件放在放映室同目录，用支持 H.264 的浏览器打开。')}
v.addEventListener('error',()=>{if(v.error)warning()});
v.addEventListener('volumechange',soundIcon);
for(let event of ['play','pause','ended'])v.addEventListener(event,playing);
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);$('play').onclick=toggle;
$('chapter').onchange=()=>{const t=+$('chapter').value;$('chapter').blur();jump(t,true)};
$('loop').onclick=()=>{loop=!loop;$('loop').setAttribute('aria-pressed',loop);$('loop').title=(loop?'退出镜头循环':'循环当前镜头')+' · L'};
v.addEventListener('ended',()=>{if(loop)jump(shots[seq.length].at(-1)[0],true)});
$('mute').onclick=()=>{if(v.volume===0){v.volume=1;v.muted=false}else v.muted=!v.muted};
function wide(){
 let flag=document.body.classList.toggle('wide');
 $('wide').setAttribute('aria-pressed',flag);$('wide').title=(flag?'退出沉浸':'沉浸模式')+' · T';
 show(v.currentTime,true);window.scrollTo({top:0});
}
$('wide').onclick=wide;
function fullscreen(){
 if(document.fullscreenElement){document.exitFullscreen();return}
 if(v.requestFullscreen)v.requestFullscreen().catch(wide);
 else if(v.webkitEnterFullscreen)v.webkitEnterFullscreen();else wide();
}
document.addEventListener('fullscreenchange',()=>{v.controls=!!document.fullscreenElement});
$('full').onclick=fullscreen;
v.onclick=()=>{if(!v.controls)toggle()};
v.ondblclick=()=>{if(!v.controls)fullscreen()};
for(let event of ['wheel','touchmove'])rows.addEventListener(event,()=>{scrollOff=performance.now()+2100},{passive:true});
q.oninput=apply;
q.onkeydown=e=>{if(e.key==='Enter'){q.blur();buttons.find(b=>!b.hidden)?.click()}};
seek.oninput=()=>{if(!dragging){played=!v.paused;dragging=true;v.pause()}jump(+seek.value)};
seek.onchange=()=>{if(!dragging)return;dragging=false;jump(+seek.value,played)};
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return;
 if(e.target===$('chapter'))return;
 if(e.target===q){if(e.key==='Escape'){q.value='';apply();q.blur()}return}
 if(e.target===seek&&e.key.startsWith('Arrow'))return;
 if(e.target===v&&v.controls)return;
 if(e.key==='ArrowLeft')step(-1);
 else if(e.key==='ArrowRight')step(1);
 else if(e.key===' '||e.key.toLowerCase()==='k')toggle();
 else if(e.key.toLowerCase()==='l')$('loop').click();
 else if(e.key.toLowerCase()==='m')$('mute').click();
 else if(e.key.toLowerCase()==='t'||(e.key==='Escape'&&document.body.classList.contains('wide')))wide();
 else if(e.key.toLowerCase()==='f')fullscreen();
 else if(e.key==='/'){if(document.body.classList.contains('wide'))wide();q.focus();q.select()}
 else return;
 e.preventDefault();
});
v.controls=false;build();soundIcon();playing();show(0,true);
if(v.error)warning();
</script>
</body></html>
"""
data = json.dumps(dict(full=full, short=short, chapters=chapters, shots=shots, db=db),
                  ensure_ascii=False, separators=(',',':')).replace('<', r'\u003c')
(out / '万象放映室.html').write_text(page.replace('__DATA__',data), encoding='utf-8')
