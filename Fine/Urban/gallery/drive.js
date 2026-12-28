/* This local practice run never sends commands to a Minecraft instance. */
let driving=new URLSearchParams(location.search).get('cab')==='1';
let speed=0,meters=0,notch=0,fov=1,paused=false,memo='',expires=0;
let aim=null,tapping=null,lever=null;
const targetStop=420;
function statusLine(text){
 memo=text;expires=performance.now()+2300;
}
function driveView(){
 [cx,cy,cz]=active.cab.eye;cz-=active.formation[0].length/2;
 if(active.kind==='fast')cy+=.105;
 yaw=Math.PI;pitch=active.kind==='fast'?.443:.495;
 fov=1;dirty();
}
function optical(){
 let aspect=canvas.clientWidth/Math.max(canvas.clientHeight,1);
 let tv=fov*Math.min(1.27,Math.max(.711,1.02/aspect));
 return [tv*aspect,tv];
}
function resetRun(){
 dest=progress=notch=speed=meters=expires=0;paused=false;
 $('#pause').textContent='暂停';
 signal($('#doors'),false,'关闭车门','打开车门');
 auto(false);
 if(driving){driveView();showSpeed()}else setFocus(0);
}
function viewMode(on){
 driving=on;
 document.body.classList.toggle('cab',on);
 $('#enter').textContent=on?'看外观':'进驾驶室';
 $('#enter').setAttribute('aria-pressed',String(on));
 $('#panel').hidden=!on;
 $('.toolbar').hidden=on;
 $('#help').hidden=on;
 $('#tools').hidden=on;
 canvas.setAttribute('aria-label',on?'练习驾驶。上、下方向键调档，左键开关门，空格紧急制动。拖动环视。':'三维列车。拖动旋转，滚轮缩放，按住 Shift 拖动平移，方向键旋转。');
 resetRun();
 if(on && ready)buildRoute();
}
function changeView(on){
 if(!ready)return;
 const href=new URL(location.href);
 if(on)href.searchParams.set('cab','1');else href.searchParams.delete('cab');
 try{history.replaceState(null,'',href.href)}catch{}
 viewMode(on);canvas.focus();
}
function buildRoute(){
 if(stock.route)return;
 const path=window.cityRoute(active);
 const vao=gl.createVertexArray(),buf=gl.createBuffer();
 gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,path,gl.STATIC_DRAW);
 for(const i of [0,1,3]){
  gl.enableVertexAttribArray(i);
  gl.vertexAttribPointer(i,i===3?4:3,gl.FLOAT,false,40,i===3?24:i*12);
 }
 stock.route={vao,buf,count:path.length/10};
}
function instruments(){
 const c=active.cab,old=active.kind==='heritage';
 const k=old?-1:['cq2','cq2n','cq3'].includes(active.key)?.595:1;
 const y=old?1.702:c.controls.drive[1]-.17;
 gl.uniform4f(u.desk,old?0:c.controls.drive[0]-.502*k,y,c.desk-active.formation[0].length/2,k);
 gl.uniform3f(u.state,speed*3.6,notch,old||y<1.7?0:active.kind==='fast'?500:active.kind==='maglev'?200:100);
}
function surroundings(){
 instruments();
 gl.uniform1f(u.turn,1);gl.uniform1f(u.spacing,0);
 gl.uniform3f(u.move,0,0,-meters);gl.uniform3f(u.extra,0,0,0);
 gl.uniform1f(u.mode,5);gl.bindVertexArray(stock.route.vao);
 gl.drawArrays(gl.TRIANGLES,0,stock.route.count);
}
function handleCommand(key){
 if(!ready||!driving)return;
 expires=0;
 if(key==='exit'){changeView(false);return}
 if(key==='reset'){resetRun();return}
 if(key==='view'){driveView();return}
 if(key==='pause'){
  paused=!paused;$('#pause').textContent=paused?'继续':'暂停';
  tick=performance.now();
 }else if(paused){statusLine('请先继续练习')}
 else if(key==='door'){
  if(speed>.001)statusLine('请先停车');
  else if(meters>5 && Math.abs(targetStop-meters)>5)statusLine('请在停车标前后 5 米内开门');
  else{notch=0;dest=1-dest}
 }else if(key==='brake')notch=-8;
 else if(key==='coast')notch=0;
 else if(key==='up'||key==='down'){
  const next=cap(notch+(key==='up'?1:-1),-8,7);
  if(next>0&&(dest||progress))statusLine('车门未锁闭，请先关门');
  else if(next>0&&meters>targetStop+5)statusLine('已越过站台，请重新练习');
  else notch=next;
 }
 showSpeed();dirty();
}
function stepRun(dt){
 if(paused)return;
 const vmax=active.kind==='heritage'?9.8:active.kind==='tram'?16.7:22.2;
 const roll=.024+speed*speed*.00035;
 const force=notch>0?1.24*(notch/7)*Math.min(1,11/Math.max(speed,.1)):notch===-8?-1.8:notch*.185;
 const before=speed;
 speed=cap(speed+(force-roll)*dt,0,vmax);
 meters+=.5*(before+speed)*dt;
 if(meters>targetStop+5&&speed>0)notch=-8;
 if(meters>=targetStop+45){speed=0;meters=targetStop+45}
}
function showSpeed(){
 const gap=targetStop-meters;
 $('#km').textContent=(speed*3.6).toFixed(1);
 const shift=$('#shift');
 shift.textContent=notch>0?'牵引 P'+notch:notch===-8?'紧急制动':notch<0?'制动 B'+(-notch):speed?'惰行':'零位';
 shift.dataset.mode=notch<0?'brake':notch>0?'power':'coast';
 $('#metre').textContent=(gap<0?'越标 ':'距停车标 ')+Math.abs(gap).toFixed(gap<20?1:0)+' m';
 $('#travel').style.width=Math.min(100,meters/4.2)+'%';
 const lamp=$('#lamp');
 lamp.textContent=progress===dest?dest?'车门已开':'车门锁闭':dest?'正在开门':'正在关门';
 lamp.classList.toggle('open',!!(dest||progress));
 $('#operate').textContent=dest?'← 关门':'← 开门';
 const stop=Math.log1p(.00035*speed*speed/(.185*5+.024))/.0007;
 let tip=meters>targetStop+5?'越过停车标，请重新练习':paused?'已暂停':performance.now()<expires?memo:
 Math.abs(gap)<=5 && !speed?(progress===1?'已到站，停车误差 '+Math.abs(gap).toFixed(2)+' m':'已对标，按 ← 开门'):
 dest||progress?'锁闭车门后可牵引':!speed?'按 ↑ 加档起步，拖动画面环视':
 (gap<stop+speed*1.65 && speed>1.3 && notch>-5)?'接近站台，按 ↓ 逐级制动':
 gap<stop*.84&&speed>1?'请加大制动':'预计制动距离 '+Math.round(stop)+' m（B5 档）';
 $('#tip').textContent=tip;
}
function projectControls(){
 const sy=Math.sin(yaw),cyaw=Math.cos(yaw),sp=Math.sin(pitch),cp=Math.cos(pitch);
 const [tx,ty]=optical(),box=canvas.getBoundingClientRect();
 aim=[];
 for(const [name,anchor] of Object.entries(active.cab.controls)){
  let [x,y,z]=anchor;
  if(active.kind==='heritage'&&name!=='door'){
   const dir=Math.sign(x),ang=Math.max(0,dir*notch)*.157,ix=dir*.536;
   const dx=x-ix,dz=z-active.cab.desk;
   x=ix+dx*Math.cos(ang)-dz*Math.sin(ang);
   z=active.cab.desk+dz*Math.cos(ang)+dx*Math.sin(ang);
  }else if(name==='drive'){
   const a=notch*.063;
   y+=.094*(Math.cos(a)-1)+.032*Math.sin(a);
   z+=.094*Math.sin(a)-.032*(Math.cos(a)-1);
  }
  const a=x-cx,b=y-cy,c=z-active.formation[0].length/2-cz;
  const u=a*sy+c*cyaw,d=-u*cp-b*sp;
  if(d<.03)continue;
  const left=box.width*(.5+.5*(a*cyaw-c*sy)/(d*tx)),top=box.height*(.5-.5*(b*cp-u*sp)/(d*ty));
  aim.push({key:name==='drive'?'up':name,x:left+box.x,y:top+box.y,r:cap(box.height*.051/(d*ty),17,62)});
 }
}
function nearControl(e){
 if(!aim||!driving)return;
 let best=1,result;
 for(const a of aim){
  const distance=Math.hypot(e.clientX-a.x,e.clientY-a.y)/a.r;
  if(distance<best){result=a.key;best=distance}
 }
 return result;
}
function keyDown(e){
 if(!driving||!ready||e.ctrlKey||e.altKey||e.metaKey||e.target===choice)return;
 const key=({ArrowUp:'up',ArrowDown:'down',ArrowLeft:'door',Escape:'exit',' ':'brake','0':'coast',r:'reset',p:'pause',Home:'view'})[e.key];
 if(key){e.preventDefault();e.stopPropagation();if(!e.repeat)handleCommand(key)}
}
