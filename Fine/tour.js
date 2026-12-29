// Read-only inspection of the released meshes. This never controls Minecraft.
// SPDX-License-Identifier: AGPL-3.0-only
'use strict';
let lens='body',direction=0;
const landing=new URLSearchParams(location.search),initialKey=location.hash.slice(1);
let initialTour=true;
function inside(){return lens==='saloon'||lens==='desk'}
function tourReset(){
 lens='body';
 $('#lens').value=lens;
 document.body.classList.remove('inside','closeup','aisle');
}
function lightState(item){
 // Each instance retains the local MTR meanings. A turned vehicle reverses
 // the first two bits only. A depot has its own tail and console lights.
 const dir=driving?0:direction;
 return (dir===2?4:dir===item.turn?1:2)|(progress>0?8:16);
}
function showTour(){
 if(!ready||driving)return;
 const chosen=$('#lens').value;
 let i=Math.max(0,car);
 if(chosen==='saloon'&&!stock.cars[i].aisle){
  i=stock.cars.findIndex(v=>v.aisle);
  if(i<0){$('#lens').value=lens;return}
 }
 if(chosen==='desk'||chosen==='nose')i=0;
 auto(false);
 setFocus(i);
 lens=chosen;
 $('#lens').value=lens;
 const info=stock.cars[i];
 const aspect=canvas.clientWidth/Math.max(canvas.clientHeight,1);
 const line=active.trackKey;
 if(lens==='nose'){
  yaw=.566;pitch=.131;
  const fast=active.kind==='emu'||active.kind==='fast';
  cz=fast?-3.82:-2.17;
  distance=Math.max(fast?10.8:8.8,aspect*(active.key.startsWith('hkt')?6.7:5.1));
 }else if(lens==='roof'){
  yaw=1.03;pitch=.86;cy=3.6;
  distance=Math.max(7,Math.min(active.formation[i].length*.82,17),4*aspect);
 }else if(lens==='gear'){
  yaw=1.09;pitch=.105;cz=info.bogie;
  cy=line==='sky'?4.41:line==='saddle'?.08:.65;
  cx=.43;
  distance=Math.max(4.73,aspect*2.8);
 }else if(lens==='saloon'){
  const [x,y,a,b]=info.aisle;
  cx=x;cy=y;cz=a+.77*(b-a);
  pitch=.112;yaw=0;fov=1;
  $('#walk').value='77';
 }else if(lens==='desk'){
  driveView();pitch=.584;fov=.91;
 }
 document.body.classList.toggle('inside',inside());
 document.body.classList.toggle('aisle',lens==='saloon');
 document.body.classList.toggle('closeup',lens!=='body');
 dirty();
}
function focusCar(i){
 const old=lens;
 setFocus(i);
 if(!ready||i<0||old==='body'||old==='desk'||old==='nose')return;
 if(old==='saloon'&&!stock.cars[i].aisle)return;
 $('#lens').value=old;
 showTour();
}
function walkAlong(percent){
 if(lens!=='saloon'||!ready)return;
 const [, ,a,b]=stock.cars[car].aisle;
 $('#walk').value=String(cap(percent,0,100));
 cz=a+Number($('#walk').value)*.01*(b-a);
 dirty();
}
function tourStart(){
 const tools=$('#views');
 tools.hidden=false;
 $('#lens').querySelector('[value=saloon]').disabled=!stock.cars.some(v=>v.aisle);
 $('#lens').querySelector('[value=gear]').textContent=active.trackKey==='sky'?'悬挂装置':active.trackKey==='fast'||active.trackKey==='maglev'?'悬浮架':'走行部';
 if(!initialTour)return;
 initialTour=false;
 if(driving||active.key!==initialKey)return;
 const lensName=landing.get('view');
 if(!Array.from($('#lens').options).some(opt=>opt.value===lensName&&!opt.disabled))return;
 const target=active.formation.findIndex(v=>v.id===landing.get('vehicle'));
 if(target>=0)setFocus(target);
 $('#lens').value=lensName;
 if(lensName!=='body')showTour();
 const pct=Number(landing.get('walk'));
 if(landing.has('walk')&&Number.isFinite(pct))walkAlong(pct);
}
document.querySelector('#walk').oninput=e=>walkAlong(e.target.value);
document.querySelector('#lens').onchange=()=>{showTour();canvas.focus()};
document.querySelector('#direction').onchange=e=>{
 direction=Number(e.target.value);dirty();canvas.focus();
};
