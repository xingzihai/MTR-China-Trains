// Same lens and lighting on both editions. The pictures live in the gallery ZIP.
// SPDX-License-Identifier: AGPL-3.0-only
'use strict';
const $=s=>document.querySelector(s);
const range=$('input'),figure=$('figure'),tabs=[...document.querySelectorAll('[data-scene]')];
const missing=document.createElement('p');
missing.id='unavailable';missing.hidden=true;
missing.setAttribute('role','status');
missing.textContent='找不到对比图。请解压完整的离线图鉴，保留 gallery/compare 文件夹。';
figure.before(missing);
function compare(value){
 range.value=value;
 const width=figure.getBoundingClientRect().width;
 const p=Number(range.value);
 figure.style.setProperty('--cut',p+'%');
 range.setAttribute('aria-valuetext','v1.1.1 占 '+p+'%，v1.2.0 占 '+(100-p)+'%');
 $('figure strong:first-of-type').hidden=width*p/100<98;
 $('figure strong:last-of-type').hidden=width*(100-p)/100<98;
 $('#divider').style.visibility=p>0&&p<100?'visible':'hidden';
 document.querySelectorAll('[data-value]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.value===range.value));
}
range.oninput=()=>compare(range.value);
window.addEventListener('resize',()=>compare(range.value));
for(const btn of document.querySelectorAll('[data-value]'))btn.onclick=()=>compare(btn.dataset.value);
let revision=0;
function select(){
 const current=++revision;
 const tab=tabs.find(t=>t.dataset.scene===location.hash.slice(1))||tabs[0];
 const {scene,name,tip,tour}=tab.dataset;
 $('h1').textContent=name;
 $('section p').textContent=tip;
 $('#tour').textContent=tour.includes('?cab=1')?'进驾驶室 ↗':tour.includes('view=saloon')?'进入客室 ↗':'三维看车 ↗';
 $('#tour').href=tour;
 for(const btn of tabs)btn.setAttribute('aria-pressed',tab===btn);
 // Swap only when both pictures have loaded so a slow disk cannot momentarily
 // put a coach interior over a view of another train.
 const a=new Image(),b=new Image();
 a.id='before';b.id='after';
 a.alt='v1.1.1 · '+name+' · '+tab.textContent;
 b.alt='v1.2.0 · '+name+' · '+tab.textContent;
 missing.hidden=true;figure.setAttribute('aria-busy','true');
 figure.style.visibility='hidden';
 a.src='gallery/compare/'+scene+'-old.jpg';
 b.src='gallery/compare/'+scene+'-new.jpg';
 Promise.all([a.decode(),b.decode()]).then(()=>{
  if(current!==revision)return;
  $('#before').replaceWith(a);$('#after').replaceWith(b);
  figure.style.visibility='';figure.hidden=false;figure.removeAttribute('aria-busy');
  compare(range.value);
 }).catch(()=>{
  if(current!==revision)return;
  figure.removeAttribute('aria-busy');figure.hidden=true;missing.hidden=false;
 });
}
for(const tab of tabs){
 tab.onclick=()=>{
  if(location.hash==='#'+tab.dataset.scene)select();
  else location.hash=tab.dataset.scene;
 };
}
window.addEventListener('hashchange',select);
compare(50);
select();
