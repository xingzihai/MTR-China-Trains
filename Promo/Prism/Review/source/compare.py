"""Prism short comparison room. Opens locally with its three MP4 files."""
import base64, json, subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
chapters=[(0,1.6,"车灯冲镜",0.18),(8,9.6,"蓝图扫描",8.42),(11.2,15.6,"水墨与镜桥",12.58),(15.6,22.4,"竞速与磁浮",17.78),(22.4,28.8,"沙盘点灯",25.63)]
for i,(lo,hi,title,t) in enumerate(chapters):
    src=root/"Prism-48-Impact.mp4"
    if not src.exists():src=root.parent/"Prism-48.mp4"
    jpg=subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-ss',str(t),'-i',str(src),'-frames:v','1','-filter_threads','1','-vf','scale=240:135:flags=lanczos','-q:v','4','-f','image2pipe','-c:v','mjpeg','-'])
    chapters[i]=(lo,hi,title,base64.b64encode(jpg).decode('ascii'))
template=r'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>轨变 · 万象　/　精剪对照</title>
<style>
*{box-sizing:border-box}html{background:#090d14;color-scheme:dark;--c:#65ebf3;--ink:#eef5ff;--dim:#96a8bd;--line:#253244;--mono:"SFMono-Regular",Consolas,"Liberation Mono",monospace}
body{margin:0;color:var(--ink);font:14px/1.5 "Noto Sans CJK SC","Microsoft YaHei",sans-serif;background:radial-gradient(ellipse at 16% 0%,#142839,transparent 55%) no-repeat;min-height:100vh}
h1,h2,p{margin:0}button,input{color:inherit;background:transparent;border:0;font:inherit;cursor:pointer;padding:0;min-height:34px;touch-action:manipulation}button{transition:background .12s,border-color .12s,color .12s}button:hover{color:white;background:#243348}button:focus-visible,input:focus-visible{outline:2px solid var(--c);outline-offset:1px}svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linejoin:round;stroke-linecap:round;flex:none}
main{max-width:1860px;width:94%;margin:auto;padding-bottom:16px}
header,h1,.row,.brand,.toolbar,.transport,.right,.box,footer,.hints{display:flex;align-items:center}header,.toolbar,.box,footer{justify-content:space-between}
header{height:80px}.brand{gap:17px}.slashes{display:flex;transform:skew(-24deg);gap:3px;margin:0 6px}.slashes i{width:8px;height:29px;background:#ff703d}.slashes i+i{background:white}.slashes i+i+i{background:var(--c)}h1{font-weight:900;font-size:26px;line-height:1.2;letter-spacing:.03em;transform:skew(-10deg)}h1 em{font:bold italic 15px Arial,sans-serif;color:#fa8957;letter-spacing:.10em;margin-left:10px}
.brand p{color:#c0d5e7;border-left:1px solid #475669;padding-left:17px;font-weight:500}
.spec{font:13px var(--mono);color:var(--dim);letter-spacing:.03em}
.versions{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-bottom:18px}
.choice{border:1px solid #304155;background:#111c29;border-radius:10px;padding:13px 17px;text-align:left;display:flex;align-items:center;gap:14px;position:relative}
.choice b{display:grid;place-items:center;color:#abc0d9;font:bold italic 21px var(--mono);background:#243345;width:38px;height:38px;flex:none;border-radius:7px}
.choice strong{display:block;line-height:1.55;font-size:16px;font-weight:700}.choice small{font-size:13px;color:var(--dim)}.choice[aria-pressed=true]{background:linear-gradient(108deg,#143b45,#0e242f);border-color:#55d6dc}
.choice[aria-pressed=true] b,#play{background:var(--c);color:#091a23}.choice[aria-pressed=true] small{color:#afdee6}
.choice[aria-pressed=true]::after{content:"";width:6px;height:6px;background:var(--c);box-shadow:0 0 8px #14efdf77;border-radius:50%;position:absolute;top:14px;right:14px}
.grid{display:grid;grid-template-columns:minmax(0,1fr) clamp(298px,24vw,405px);gap:18px}
#player,aside{border:1px solid var(--line);background:#101a27;border-radius:11px;overflow:hidden}
#screen{position:relative;aspect-ratio:16/9;background:#03050a;cursor:pointer}video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;opacity:0;pointer-events:none}
video.active{opacity:1}#note{position:absolute;inset:auto 0 0;text-align:center;color:#ffcf98;background:#080f1ef2;padding:12px}
#bar{position:relative;height:24px;margin:-3px 17px 0;--pct:0%}#track,#range,#progress,#ticks,#ticks i{position:absolute;inset:0;border-radius:6px}
#track{top:10px;height:5px;background:#38465b}#range{background:#4d9caa;display:none}#progress{width:var(--pct);background:var(--c)}#ticks i{background:#091320;width:2px;border-radius:0}#seek{position:absolute;inset:0;width:100%;height:100%;min-height:0;margin:0;opacity:0}#bar:after{content:"";position:absolute;left:var(--pct);top:12px;transform:translate(-50%,-50%);width:12px;height:12px;border-radius:50%;background:#d3faff;pointer-events:none}#bar:focus-within{outline:1px solid var(--c)}
.toolbar{gap:6px;padding:0 13px 12px}.transport,.right{gap:6px}
.ico{display:grid;place-items:center;width:34px;border-radius:6px;color:#bdd0e5}.ico[aria-pressed=true]{color:var(--c);background:#1e3945}#play{border-radius:50%;width:36px;height:36px;margin-right:4px}#play:hover{background:#bdffff}
time,.code{font:13px var(--mono);font-variant-numeric:tabular-nums}.code{margin-left:6px}.code span{color:var(--dim)}
.speeds{display:flex;padding:2px;background:#08111e;border-radius:6px;margin-right:3px}.speeds button{font:600 13px var(--mono);min-height:29px;width:39px;color:var(--dim);border-radius:4px}.speeds button[aria-pressed=true]{color:var(--c);background:#183844}
#player:fullscreen{border:0;display:flex;flex-direction:column;border-radius:0}#player:fullscreen #screen{flex:1;aspect-ratio:auto}#fullChoice{display:none}#player:fullscreen #fullChoice{display:block;color:var(--c);font:700 15px var(--mono);min-width:29px;border:1px solid var(--line);border-radius:5px}
aside{display:flex;flex-direction:column;gap:7px;padding:12px}
.box{padding:0 5px 5px}h2{font-size:16px;font-weight:700}.all{display:flex;align-items:center;gap:6px;color:#bfd4e8;border:1px solid var(--line);padding:0 10px;border-radius:6px;font-size:13px}.all svg{width:15px;height:15px}.all[aria-pressed=true]{color:var(--c);background:#16343f;border-color:#2e5261}
#chapters{flex:1;display:grid;grid-template-rows:repeat(5,1fr);gap:4px}
.row{width:100%;text-align:left;gap:14px;padding:7px;border:1px solid transparent;border-radius:7px;position:relative}.row img{width:clamp(94px,8vw,150px);border-radius:5px;aspect-ratio:16/9}.row strong{font-size:15px;font-weight:600;display:block}
.row time{color:var(--dim);display:block;font-size:12px;margin-top:5px}.row svg{width:17px;color:#8193aa;margin-left:auto}
.row[data-now=true]{background:#192938}.row[aria-pressed=true]{border-color:#40808b;background:#173641;color:#92f8fc}.row[aria-pressed=true] svg{color:var(--c)}
.scrim{font-size:12px;color:var(--dim);padding:7px 3px 1px;border-top:1px solid var(--line)}
footer{margin-top:18px;border-top:1px solid var(--line);padding:14px 0 5px;font-size:12px;color:var(--dim);gap:8px;flex-wrap:wrap}.hints{gap:7px}kbd{font:12px var(--mono);background:#182430;color:#cfe1f6;padding:4px 6px;border-radius:4px}footer b{color:#cddbea}
@media(min-width:961px) and (max-height:870px){header{height:61px}.choice{padding:9px 12px}.versions{margin-bottom:13px}.row{padding:4px;gap:9px}.scrim{display:none}main{max-width:max(1040px,calc((100vh - 302px)*1.78 + 24vw + 20px))}footer{padding-top:11px;margin-top:12px}}
@media(max-width:1230px){.row{padding:5px;gap:10px}.row img{width:88px}.row strong{font-size:14px}.row time{font-size:11px}.scrim,.hints{display:none}.grid{gap:12px}aside{padding:8px}.choice{gap:10px;padding:10px}.choice small{font-size:12px}.choice strong{font-size:15px}}
@media(max-width:1060px){.grid{display:block}aside{margin-top:15px;padding:12px}#chapters{display:flex;justify-content:space-between;gap:6px}.row{display:block;flex:1}.row img{width:100%}.row svg{display:none}.row time{margin:2px 0 3px}.spec{font-size:11px}.brand p{display:none}.choice[aria-pressed=true]::after{display:none}header{height:64px}}
@media(max-width:845px){.choice small{display:none}.choice{padding:10px;justify-content:center}.choice b{width:27px;height:27px;font-size:17px}.choice strong{font-size:14px}.versions{gap:6px;margin-bottom:10px}.toolbar{padding:0 8px 10px}.row{padding:4px}}
@media(max-width:680px){main{width:95%}h1{font-size:20px}h1 em{font-size:12px;margin-left:7px}.slashes{gap:2px;margin:0 4px}.slashes i{height:21px;width:6px}.brand{gap:10px}header{height:53px}.spec{font-size:11px}.spec span{display:none}.choice{gap:5px;padding:8px 2px}.choice strong{font-size:13px}.choice b{font-size:15px;width:22px;height:24px}.code span{display:none}.toolbar,.right,.transport{gap:2px}.ico{width:31px}.speeds button{width:29px;font-size:12px}.speeds{margin:0}#play{width:32px;height:32px;min-height:32px;margin:0}.code{font-size:11px;margin-left:2px}.ico svg{width:17px}.toolbar{padding:0 5px 7px}.scrim{display:block;padding-top:8px}aside{padding:8px;margin-top:10px}.box{padding:0 4px}#chapters{display:grid;grid-template-columns:1fr;gap:1px}.row{display:flex;gap:13px;padding:6px}.row time{font-size:12px}.row strong{font-size:15px}.row img{width:90px}.row svg{display:block}footer{margin-top:10px;padding:7px 2px;font-size:11px}}
@media(max-width:410px){#back,#next{display:none}.spec{font-size:10px}.choice strong{font-size:12px}.choice{gap:3px}.row img{width:82px}h1 em{display:none}footer{font-size:10px}.row time{font-size:11px}}
</style>
<body><main>
<header><div class="brand"><div class="slashes"><i></i><i></i><i></i></div><h1>轨变 · 万象 <em>PRISM</em></h1><p>精剪对照</p></div><a class="spec" style="color:var(--c)" href="城市放映室.html">154 款城市放映室 ↗</a></header>
<div class="versions" role="group" aria-label="同一时码切换版本">
<button class="choice" data-id="0"><b>A</b><span><strong>原版</strong><small>原画面与原配乐</small></span></button>
<button class="choice" data-id="1"><b>B</b><span><strong>新配乐</strong><small>原画面，加入旋律与新混音</small></span></button>
<button class="choice" data-id="2" aria-pressed="true"><b>C</b><span><strong>城市追速</strong><small>新配乐、城市换景与破框追越</small></span></button>
</div>
<div class="grid">
<div id="player"><div id="screen"><video playsinline preload="metadata" src="../Prism-48.mp4" poster="../万象-封面.jpg"></video><video playsinline preload="metadata" src="Prism-48-Theme.mp4" poster="../万象-封面.jpg"></video><video class="active" playsinline preload="auto" src="Prism-48-Impact.mp4" poster="../万象-封面.jpg"></video><p id="note" hidden></p></div>
<div id="bar"><div id="track"><div id="range"></div><div id="progress"></div><div id="ticks"></div></div><input id="seek" type="range" value="0" step="0.016666667" min="0" max="28.8" aria-label="播放进度"></div>
<div class="toolbar">
<div class="transport"><button id="fullChoice" title="切换版本 · A/B/C">C</button><button id="play" class="ico" aria-label="播放"></button><button class="ico" id="back" title="上一帧 · ←"></button><button class="ico" id="next" title="下一帧 · →"></button><div class="code"><time id="pos">00.00</time><span> / 28.80</span></div></div>
<div class="right"><div class="speeds"><button aria-pressed="true">1×</button><button>½×</button><button>¼×</button></div><button class="ico" id="loop" title="循环区间 · L"></button><button class="ico" id="mute" title="静音 · M"></button><button class="ico" id="full" title="全屏 · F"></button></div></div></div>
<aside><div class="box"><h2>选段循环</h2><button id="all" class="all" aria-pressed="true">全片 28.8 秒</button></div><div id="chapters"></div><p class="scrim">点选片段循环播放，切换版本保留进度。</p></aside>
</div>
<footer><span><b>powered by xingzihai</b>　·　模型离线渲染<span class="note2">　·　曼波 AI 配音</span></span><div class="hints"><kbd>A</kbd><kbd>B</kbd><kbd>C</kbd>切换　<kbd>←</kbd><kbd>→</kbd>逐帧　<kbd>L</kbd>循环　<kbd>Space</kbd>播放</div></footer>
</main>
<script>
const $=s=>document.getElementById(s), list=s=>[...document.querySelectorAll(s)];
const buttons=list('.choice'),films=list('video'),rates=list('.speeds button'),chapters=__DATA__;
const play='<path fill="currentColor" stroke="none" d="M6 3L21 12L6 21Z"/>',pause='<path fill="currentColor" stroke="none" d="M5 4H10V20H5ZM14 4H19V20H14Z"/>';
const svg=d=>'<svg aria-hidden="true" viewBox="0 0 24 24">'+d+'</svg>';
const rep=svg('<path d="M3 11V9Q3 5 7 5H20 M17 2L20 5L17 8 M21 13V15Q21 19 17 19H4 M7 16L4 19L7 22"/>');
$('loop').innerHTML=rep;
$('back').innerHTML=svg('<path d="M6 5V19M18 6L10 12L18 18Z"/>');
$('next').innerHTML=svg('<path d="M18 5V19M6 6L14 12L6 18Z"/>');
$('full').innerHTML=svg('<path d="M3 9V4H9M15 4H21V9 M21 15V20H15M9 20H3V15"/>');
for(const b of list('button[title]'))b.setAttribute('aria-label',b.title);
function stamp(t){return t.toFixed(2).padStart(5,'0')}
let id=2,v=films[id],loop=-1,rate=1,drag=false,restore=false,requested=null,prior=-2;
function press(b,value){b.setAttribute('aria-pressed',String(value))}
function rows(){
 chapters.forEach(([a,b,s,img],i)=>{
  const r=document.createElement('button');r.className='row';
  r.innerHTML='<img alt="" src="data:image/jpeg;base64,'+img+'"><div><strong>'+s+'</strong><time>'+a.toFixed(1)+' – '+b.toFixed(1)+' s</time></div>'+rep;
  r.onclick=()=>{setloop(i);jump(a,true)};$('chapters').append(r);
  let line=document.createElement('i');line.style.left=a/28.8*100+'%';$('ticks').append(line)
 });
}
rows();
const clips=list('.row'),current=t=>chapters.findIndex(([a,b])=>t>=a-.00001&&t<b-.00001);
chapters.push([1.6,8],[9.6,11.2]);
function setloop(i){
 loop=i;press($('loop'),i>=0);press($('all'),i<0);
 clips.forEach((b,j)=>press(b,i===j));
 const band=$('range');band.style.display=i<0?'none':'block';
 if(i>=0){const [a,b]=chapters[i];band.style.left=a/28.8*100+'%';band.style.width=(b-a)/28.8*100+'%'}
}
function icons(){
 $('fullChoice').textContent='ABC'[id];
 buttons.forEach((b,i)=>press(b,i===id));rates.forEach((b,i)=>press(b,rate===[1,.5,.25][i]));
 $('mute').innerHTML=svg('<path d="M3 9H7L12 4V20L7 15H3Z"/>'+(v.muted?'<path d="M16 9L22 15M22 9L16 15"/>':'<path d="M16 8Q20 12 16 16 M19 5Q26 12 19 19"/>'));
 $('play').innerHTML=svg(v.paused?play:pause);$('play').title=v.paused?'播放 · Space':'暂停 · Space';
 $('play').setAttribute('aria-label',$('play').title);
 press($('mute'),v.muted);
}
function update(t){
 $('pos').textContent=stamp(t);if(!drag)$('seek').value=t;
 $('bar').style.setProperty('--pct',t/28.8*100+'%');
 let n=current(t);if(prior!==n){prior=n;clips.forEach((c,i)=>c.dataset.now=i===n)}
}
function showError(){if(v.error){$('note').hidden=false;$('note').textContent='无法播放 '+v.getAttribute('src')+'，请检查文件和 MP4 播放支持。'}}
function start(){v.play().catch(e=>{if(e.name!=='AbortError')showError()})}
function jump(t,running=false){
 t=Math.max(0,Math.min(28.8,t));if(!running)v.pause();
 if(!v.readyState){requested=[t,running];update(t);showError();return}
 requested=null;v.currentTime=t;update(t);if(running)start()
}
function change(n){
 if(id===n)return;
 const [t,run]=requested||[v.currentTime,!v.paused&&!v.ended],muted=v.muted;
 v.pause();id=n;v=films[n];v.preload='auto';v.muted=muted;v.playbackRate=rate;
 films.forEach((f,i)=>f.classList.toggle('active',i===id));$('note').hidden=true;
 jump(t,run);icons()
}
function frame(){
 if(!v.paused&&!v.seeking&&!drag&&!requested){
  if(loop>=0&&v.currentTime>=chapters[loop][1]-.003)jump(chapters[loop][0],true);
  else update(v.currentTime)
 }
 requestAnimationFrame(frame)
}
films.forEach(f=>{
 f.onloadedmetadata=()=>{if(f===v&&requested)jump(...requested)};
 f.onpause=f.onplay=f.onvolumechange=()=>{if(v===f)icons()};
 f.onseeked=()=>{if(f===v&&!drag&&!requested)update(v.currentTime)};
 f.onerror=()=>{if(f===v)showError()};
 f.onended=()=>{if(f!==v)return;if(loop>=0)jump(chapters[loop][0],true);else update(28.8)}
});
$('fullChoice').onclick=()=>change((id+1)%3);
buttons.forEach((b,i)=>b.onclick=()=>change(i));
rates.forEach((b,i)=>b.onclick=()=>{rate=[1,.5,.25][i];v.playbackRate=rate;icons()});
$('play').onclick=$('screen').onclick=()=>{if(v.ended||v.currentTime>=28.795)jump(loop>=0?chapters[loop][0]:0,true);else if(v.paused)start();else v.pause()};
function step(d){
 let n=Math.round((requested?.[0]??v.currentTime)*60)+d;
 if(loop>=0&&(n<chapters[loop][0]*60-.01||n>=chapters[loop][1]*60-.01))setloop(-1);
 jump(Math.min(n,1727)/60)
}
$('back').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('all').onclick=()=>{setloop(-1);jump(0,true)};
$('loop').onclick=()=>{const n=current(v.currentTime);if(loop>=0)setloop(-1);else if(n>=0)setloop(n);else{setloop(0);jump(0,!v.paused)}};
$('mute').onclick=()=>{v.muted=!v.muted;icons()};
$('full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else if($('player').requestFullscreen)$('player').requestFullscreen().catch(()=>{});else if(v.webkitEnterFullscreen)v.webkitEnterFullscreen()};
$('seek').oninput=()=>{if(!drag){restore=!v.paused;drag=true}if(current(+$('seek').value)!==loop)setloop(-1);jump(+$('seek').value)};
$('seek').onchange=()=>{if(drag){drag=false;jump(+$('seek').value,restore)}};
addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return;
 let k=e.key.toLowerCase(),i='abc123'.indexOf(k);
 let action={' ':'play',k:'play',arrowleft:'back',arrowright:'next',m:'mute',l:'loop',f:'full'}[k];
 if(i>=0)change(i%3);else if(action)$(action).click();else return;e.preventDefault();
});
setloop(-1);icons();update(0);frame();showError();
</script></body></html>'''
(root/'对照放映.html').write_text(template.replace('__DATA__',json.dumps(chapters,separators=(',',':'),ensure_ascii=False)),encoding='utf-8')
