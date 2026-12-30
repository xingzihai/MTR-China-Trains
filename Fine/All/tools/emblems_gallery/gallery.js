// SPDX-License-Identifier: AGPL-3.0-only
'use strict';
const $=id=>document.getElementById(id), cards=JSON.parse($('cards').textContent);
const text=(id,value)=>$(id).textContent=value;
function add(parent,tag,label) {
  const el=document.createElement(tag);
  if(label!=null)el.textContent=label;
  parent.append(el);
  return el;
}
const pad=n=>String(n).padStart(3,'0'),norm=s=>s.toLowerCase().normalize('NFKC').replace(/[\s·-]/g,'');
const lookup=new Map(), index=$('index'), zoom=$('zoom'), pane=$('pane');
let list=cards,current,view,meta,version=0,category='',scale=1;
let requested=location.hash.slice(1)||'hxd3d';
for(const c of cards) {
  const btn=add(index,'button');
  btn.className='item';btn.id='item-'+c.k;
  const img=add(btn,'img');img.loading='lazy';img.src=c.thumb;img.alt='';
  const label=add(btn,'span');
  add(label,'strong',c.name);
  add(label,'small',c.series+'　·　'+c.count+' 节　·　'+c.k.toUpperCase());
  const place=c.series==='地铁'?c.name.replace(/\s+/,'地铁'):'';
  lookup.set(c,norm([c.k,c.name,place,c.model,c.maker,...c.cars,...c.ids].join(' ')));
  btn.onclick=()=>{toggleIndex(false);selectCar(c,true)};
}
function toggleIndex(open) {
  $('rail').classList.toggle('open',open);
  if(open){
    $('query').focus();
    if(current&&list.includes(current))$('item-'+current.k).scrollIntoView({block:'nearest'});
  }
}
$('show').onclick=()=>toggleIndex(true);
$('hide').onclick=()=>toggleIndex(false);
function exactMatch() {
  const q=norm($('query').value);
  return list.find(c=>norm(c.k)===q||norm(c.name)===q);
}
function filter() {
  const query=norm($('query').value.trim());
  list=cards.filter(c=>(!category||c.series===category)&&lookup.get(c).includes(query));
  cards.forEach(c=>$('item-'+c.k).hidden=!list.includes(c));
  text('total',list.length+' / 170');
  $('empty').hidden=!!list.length;
  document.querySelector('article').hidden=!list.length;
  if(list.length)selectCar(exactMatch()||(list.includes(current)?current:list.find(c=>c.k===requested)||list[0]),false);
}
$('query').oninput=filter;
$('query').onkeydown=e=>{
  if(e.key==='Enter'&&list.length){toggleIndex(false);e.target.blur();selectCar(exactMatch()||list[0],true)}
  if(e.key==='Escape')toggleIndex(false);
};
const tabs=Array.from($('filters').children);
tabs.forEach((b,i)=>b.onclick=()=>{
  category=i?b.textContent:'';
  tabs.forEach(t=>t.setAttribute('aria-pressed',String(t===b)));
  filter();
});
$('reset').onclick=()=>{$('query').value='';tabs[0].click()};
function move(dir) {
  if(list.length)selectCar(list[(list.indexOf(current)+dir+list.length)%list.length],true);
}
$('prev').onclick=()=>move(-1);
$('next').onclick=()=>move(1);
function selectCar(c,scroll) {
  if(current)$('item-'+current.k).removeAttribute('aria-current');
  current=c;
  const item=$('item-'+c.k);
  item.setAttribute('aria-current','true');
  const box=item.getBoundingClientRect(),container=index.getBoundingClientRect();
  if(box.height&&(box.top<container.top||box.bottom>container.bottom))index.scrollTop+=box.top-container.top-Math.floor(container.height*.37/box.height)*box.height;
  if(scroll)window.scrollTo(0,0);
  if(location.hash!=='#'+c.k)history.replaceState(null,'','#'+c.k);
  document.title=c.name+' · MTR 中国列车图鉴';
  text('name',c.name);
  text('identity',[c.series,c.k.toUpperCase(),c.model].filter(Boolean).join('　/　'));
  text('position',pad(list.indexOf(c)+1)+' / '+pad(list.length));
  $('metrics').replaceChildren();
  for(const [title,n,unit] of [['编组',c.count,'节'],['MTR 4 总长',c.length,'格'],['MTR 3 停车轨建议',c.parking,'格'],['动态显示屏',c.display,'节'],['NTE 数字速度表',c.dial,'节']]) {
    const card=add($('metrics'),'div');
    add(card,'small',title);add(add(card,'strong',n),'em',unit);
  }
  text('changes',c.diff);
  text('notes',c.note||'暂无更多字形资料。');
  $('links').replaceChildren();
  for(const [link,label] of c.refs) {
    let u;
    try{u=new URL(link)}catch{continue}
    if(!['https:','http:'].includes(u.protocol))continue;
    const a=add($('links'),'a',label+'　'+u.hostname.replace(/^www\./,'')+' ↗');
    a.href=u.href;a.target='_blank';a.rel='noopener noreferrer';
  }
  text('maker','制造资料参考　'+(c.maker||'未标注'));
  text('info','贯通接口 '+c.joints+' 处　·　MTR 4 音效 '+c.s4+'　·　MTR 3 音效 '+c.s3+'　·　MTR 3 车长偏差 '+c.dev+'%');
  $('train').replaceChildren();
  c.cars.forEach((name,i)=>add(add($('train'),'li',name),'code',c.ids[i]));
  $('front').disabled=!c.views.front;
  setView(c.views.front&&(!c.changed||c.views.front.box)?'front':'side');
}
async function decode(name) {
  const image=new Image();
  image.src='data:image/webp;base64,'+$('bin-'+name+'.webp').textContent;
  await image.decode();
  return image;
}
function canvas(id,w,h) {
  const c=$(id);c.width=w;c.height=h;return c.getContext('2d');
}
async function setView(which) {
  const token=++version;
  view=which;meta=current.views[view];
  for(const v of ['front','side'])$(v).setAttribute('aria-pressed',String(view===v));
  $('stage').classList.toggle('side',view==='side');
  $('stage').dataset.ready='0';
  const stem=current.k+'-'+view;
  const [base,oldPatch,newPatch]=await Promise.all([decode(stem),...(meta.box?[decode(stem+'-old'),decode(stem+'-new')]:[])]);
  if(token!==version)return;
  for(const [id,img] of [['base',oldPatch],['now',newPatch]]){
    const ctx=canvas(id,...meta.size);
    ctx.drawImage(base,0,0);
    if(img)ctx.drawImage(img,meta.box[0],meta.box[1]);
  }
  $('split').value=28;
  slide();
  const focus=$('focus');focus.replaceChildren();
  const count=meta.focus.length;
  focus.disabled=count<2;
  for(let i=0;i<Math.max(1,count);i++)
    focus.add(new Option(count?'观察点　'+(i+1)+' / '+count:'此视角无明显差异',i));
  $('stage').dataset.ready='1';drawFocus();
}
$('front').onclick=()=>setView('front');
$('side').onclick=()=>setView('side');
function slide(){$('stage').style.setProperty('--pct',$('split').value+'%')}
$('split').oninput=slide;
const clamp=(v,a,b)=>Math.max(a,Math.min(v,b));
function region() {
  const [w,h]=meta.size;
  return meta.focus[$('focus').selectedIndex]||[w*.36,h*.4,w*.64,h*.6];
}
function drawFocus() {
  if($('stage').dataset.ready!=='1')return;
  const [w,h]=meta.size,[x,y,right,bottom]=region();
  for(const [id,src] of [['oldDetail','base'],['newDetail','now']]){
    const dest=$(id),cw=dest.clientWidth,ch=dest.clientHeight;
    if(!cw||!ch)return;
    const ratio=cw/ch;
    const width=Math.min(w,h*ratio,Math.max(295,(right-x)*1.26,(bottom-y)*ratio*1.48));
    const height=width/ratio;
    const left=clamp((x+right-width)/2,0,w-width);
    const top=clamp((y+bottom-height)/2-.052*height,0,h-height);
    const ctx=canvas(id,cw*2,ch*2);
    ctx.drawImage($(src),left,top,width,height,0,0,cw*2,ch*2);
  }
}
$('focus').onchange=drawFocus;
new ResizeObserver(drawFocus).observe($('details'));
function zoomPaint() {
  const [w,h]=meta.size,c=$('magnified'),ctx=c.getContext('2d');
  const ix=Math.round(w*Number($('compare').value)/100);
  ctx.drawImage($('now'),0,0);
  if(ix)ctx.drawImage($('base'),0,0,ix,h,0,0,ix,h);
  if(ix>0&&ix<w){ctx.fillStyle='#fff';ctx.fillRect(ix,0,Math.max(1,2/scale),h)}
}
function zoomScale(next,cx=pane.clientWidth/2,cy=pane.clientHeight/2) {
  const [w,h]=meta.size;
  const sx=(pane.scrollLeft+cx-Math.max(0,pane.clientWidth-w*scale)/2)/scale;
  const sy=(pane.scrollTop+cy-Math.max(0,pane.clientHeight-h*scale)/2)/scale;
  scale=clamp(next,.05,5);
  const img=$('magnified');
  img.style.width=w*scale+'px';img.style.height=h*scale+'px';
  pane.scrollLeft=sx*scale-cx;pane.scrollTop=sy*scale-cy;
  text('level',Math.round(scale*100)+'%');
  zoomPaint();
}
function enlarge(detail) {
  if($('stage').dataset.ready!=='1')return;
  text('zoomTitle',current.name);
  $('compare').value=detail==='old'?100:detail==='new'?0:$('split').value;
  canvas('magnified',...meta.size);
  zoom.showModal();
  const [x,y,r,b]=region();
  zoomScale(detail?Math.min(4,pane.clientWidth/(r-x)/1.46,pane.clientHeight/(b-y)/1.46):1);
  pane.scrollLeft=(x+r)*scale/2-pane.clientWidth/2;
  pane.scrollTop=(y+b)*scale/2-pane.clientHeight/2;
}
$('enlarge').onclick=()=>enlarge();
$('oldDetail').parentNode.onclick=()=>enlarge('old');
$('newDetail').parentNode.onclick=()=>enlarge('new');
$('compare').oninput=zoomPaint;
$('in').onclick=()=>zoomScale(scale*1.5);
$('out').onclick=()=>zoomScale(scale/1.5);
$('level').onclick=()=>zoomScale(1);
$('close').onclick=()=>zoom.close();
pane.onwheel=e=>{e.preventDefault();const b=pane.getBoundingClientRect();zoomScale(scale*(e.deltaY<0?1.2:1/1.2),e.clientX-b.left,e.clientY-b.top)};
let drag;
pane.onpointerdown=e=>{e.preventDefault();pane.setPointerCapture(e.pointerId);drag=[pane.scrollLeft+e.clientX,pane.scrollTop+e.clientY]};
pane.onpointermove=e=>{if(drag){pane.scrollLeft=drag[0]-e.clientX;pane.scrollTop=drag[1]-e.clientY}};
pane.onlostpointercapture=()=>{drag=null};
document.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey)return;
  if(zoom.open){
    if(['=','+'].includes(e.key))$('in').click();
    if(e.key==='-')$('out').click();
    if(e.key==='0')$('level').click();
    return;
  }
  if(e.target===$('query'))return;
  if(e.key==='/'){e.preventDefault();toggleIndex(true);$('query').select();return}
  if(e.key==='Escape'){toggleIndex(false);return}
  if(!list.length)return;
  if(e.key.toLowerCase()==='f')enlarge();
  if(['INPUT','SELECT'].includes(e.target.tagName))return;
  if(e.key==='ArrowLeft')move(-1);
  if(e.key==='ArrowRight')move(1);
});
filter();
