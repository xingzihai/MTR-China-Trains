/* This local practice run never sends commands to a Minecraft instance. */
let driving=new URLSearchParams(location.search).get('cab')==='1';
let speed=0,meters=0,notch=0,fov=1,paused=false,memo='',expires=0;
let aim=null,tapping=null,lever=null,fitX=0,fitY=0;
let effort=0,profile;
const drag=.00035,rollingLoss=.024;
// The series script supplies a short offline exercise profile. This is
// independent of MTR's controls and is not a real train performance table.
function handling(card){
 const [family,traction,brake,slew,emergency,vmax]=practiceProfile(card);
 return {family,traction,brake,slew,emergency,vmax};
}
// Estimate distance to standstill if B5 were applied now, accounting for
// gradual brake build-up first, then integrating constant effort and drag.
function stoppingDistance(){
 let v=speed,f=effort,x=0;
 const target=-5*profile.brake;
 while(v>0 && Math.abs(f-target)>.000001){
  const dt=Math.min(.05,Math.abs(f-target)/profile.slew);
  const end=f+Math.sign(target-f)*profile.slew*dt;
  const after=cap(v+dt*((f+end)*.5-rollingLoss-drag*v*v),0,profile.vmax);
  x+=.5*(v+after)*dt;v=after;f=end;
 }
 return x+Math.log1p(drag*v*v/(rollingLoss-target))/(2*drag);
}
const targetStop=420;
function statusLine(text){
 memo=text;expires=performance.now()+2300;
}
// Keep projected touch targets coupled to the moving levers in light.js.
function controlPoint(name,anchor,step){
 let [x,y,z]=anchor;
 if(active.kind==='heritage'&&name!=='door'){
  const dir=Math.sign(x),ang=Math.max(0,dir*step)*.157,ix=dir*.536;
  const dx=x-ix,dz=z-active.cab.desk;
  x=ix+dx*Math.cos(ang)-dz*Math.sin(ang);
  z=active.cab.desk+dz*Math.cos(ang)+dx*Math.sin(ang);
 }else if(name==='drive'){
  const a=step*.063;
  y+=.094*(Math.cos(a)-1)+.032*Math.sin(a);
  z+=.094*Math.sin(a)-.032*(Math.cos(a)-1);
 }
 return [x-cx,y-cy,z-active.formation[0].length/2-cz];
}
function driveView(){
 [cx,cy,cz]=active.cab.eye;cz-=active.formation[0].length/2;
 if(active.kind==='fast')cy+=.105;
 yaw=Math.PI;pitch=active.kind==='fast'?.443:active.trackKey ? .495 : active.kind==='emu'?.397:.407;
 // Keep the rise in eye height from pushing the desk off the lower edge.
 pitch+=.45*(active.cab.eye[1]-2.59);
 aim=tapping=lever=null;fov=1;
 // Frame all three targets throughout the stroke. Compute once per home
 // view, not per frame, so changing notches never causes a camera jump.
 fitX=fitY=0;
 const sp=Math.sin(pitch),cp=Math.cos(pitch);
 for(const [name,anchor] of Object.entries(active.cab.controls)){
  for(let step=-8;step<=7;step++){
   const [a,b,c]=controlPoint(name,anchor,step);
   const depth=c*cp-b*sp;
   if(depth<.03)continue;
   fitX=Math.max(fitX,Math.abs(a)/depth);
   fitY=Math.max(fitY,Math.abs(b*cp+c*sp)/depth);
  }
 }
 dirty();
}
function optical(){
 const w=Math.max(canvas.clientWidth,1),h=Math.max(canvas.clientHeight,1),aspect=w/h;
 const tv=Math.min(1.27,Math.max(active.trackKey ? .711 : .832,1.02/aspect));
 // Preserve the original camera on landscape screens, and leave room to
 // reach both handles with a thumb even on a narrow portrait canvas.
 const v=fov*Math.max(tv,fitY/Math.max(.82,1-40/h),fitX/(aspect*Math.max(.82,1-40/w)));
 return [v*aspect,v];
}
function resetRun(){
 dest=progress=notch=speed=meters=expires=effort=0;paused=false;
 profile=handling(active);
 $('#practice').textContent=profile.family+' · 离线练习';
 $('#pause').textContent='暂停';
 signal($('#doors'),false,'关闭车门','打开车门');
 auto(false);
 if(driving){driveView();showSpeed()}else setFocus(0);
}
function viewMode(on){
 tourReset();driving=on;
 document.body.classList.toggle('cab',on);
 $('#enter').textContent=on?'看外观':'进驾驶室';
 $('#enter').setAttribute('aria-pressed',String(on));
 $('#panel').hidden=!on;
 $('.toolbar').hidden=on;
 $('#help').hidden=on;
 $('#tools').hidden=on;
 canvas.setAttribute('aria-label',on?'练习驾驶。上、下方向键调档，左方向键开关门，B 常用制动，空格紧急制动。拖动环视。':'三维列车。拖动旋转，滚轮缩放，按住 Shift 拖动平移，方向键旋转。');
 resetRun();
 if(on && ready)buildRoute();
}
function changeView(on){
 if(!ready)return;
 const href=new URL(location.href);
 for(const key of ['view','vehicle','walk'])href.searchParams.delete(key);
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
 const k=c.k??(old?-1:['cq2','cq2n','cq3'].includes(active.key)?.595:1);
 const y=old?1.702:c.controls.drive[1]-.17;
 gl.uniform4f(u.desk,old?0:c.controls.drive[0]-.502*k,y,c.desk-active.formation[0].length/2,k);
 const scale=old||y<1.7?0:active.kind==='fast'?500:active.kind==='maglev'?200:100;
 gl.uniform3f(u.state,speed*3.6,notch,c.vmax??scale);
}
function surroundings(){
 instruments();if(u.subway)gl.uniform1f(u.subway,active.tunnel?1:0);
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
  if(speed>0)statusLine('请先停车');
  else if(meters>5 && Math.abs(targetStop-meters)>5)statusLine('请在停车标前后 5 米内开门');
  else{notch=effort=0;dest=1-dest}
 }else if(key==='brake')notch=-8;
 else if(key==='service')notch=-5;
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
 if(!speed&&notch<=0){effort=0;return}
 const {traction,brake,slew,vmax,emergency}=profile;
 const request=notch>0?traction*(notch/7)*Math.min(1,11/Math.max(speed,.1)):notch*brake;
 // Limit jerk in normal use. Emergency braking bypasses the ramp.
 const previous=effort;
 effort=notch===-8?-emergency:effort+cap(request-effort,-dt*slew,dt*slew);
 const before=speed;
 const applied=notch===-8?effort:(previous+effort)*.5;
 speed=cap(speed+(applied-rollingLoss-drag*speed*speed)*dt,0,vmax);
 if(!speed&&notch<=0)effort=0;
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
 $('#travel').style.width=Math.min(100,100*meters/targetStop)+'%';
 const lamp=$('#lamp');
 lamp.textContent=progress===dest?dest?'车门已开':'车门锁闭':dest?'正在开门':'正在关门';
 lamp.classList.toggle('open',!!(dest||progress));
 $('#operate').textContent=dest?'← 关门':'← 开门';
 const stop=stoppingDistance(), margin=gap-stop;
 const hint=$('#b5');
 // The pale extension marks where the *front* of this train would
 // stop if the driver selected B5 now, including its current acceleration.
 const band=$('#forecast');
 band.style.left=Math.min(100,100*meters/targetStop)+'%';
 band.style.width=Math.max(0,100*Math.min(gap,stop)/targetStop)+'%';
 band.classList.toggle('over',margin< -5);
 band.classList.toggle('close',Math.abs(margin)<=5);
 hint.classList.toggle('suggest',speed>0&&notch>-5&&margin<Math.max(5,speed*.62)&&margin>=-5);
 hint.setAttribute('aria-pressed',String(notch===-5));
 let tip=meters>targetStop+5?'越过停车标，请重新练习':paused?'已暂停':performance.now()<expires?memo:
 Math.abs(gap)<=5 && !speed?(progress===1?'已到站，停车误差 '+Math.abs(gap).toFixed(2)+' m':'已对标，按 ← 开门'):
 dest||progress?'锁闭车门后可牵引':!speed?'按 ↑ 加档起步，拖动画面环视':
 notch===-8?'紧急制动中':
 margin< -5&&notch< -5?'加强制动中，注意停车标':
 margin< -5?'B5 预计越标，请加大制动':
 notch===-5?(margin>5?'将提前停下，可减弱制动':'预计停车误差 '+Math.abs(margin).toFixed(1)+' m'):
 margin<=5&&notch>-5?'按 B 制动，预计误差 '+Math.abs(margin).toFixed(1)+' m':
 margin<speed*1.4&&notch>-5?'接近制动点，准备按 B':
 'B5 制动距离约 '+Math.round(stop)+' m';
 $('#tip').textContent=tip;
}
function projectControls(){
 const sy=Math.sin(yaw),cyaw=Math.cos(yaw),sp=Math.sin(pitch),cp=Math.cos(pitch);
 const [tx,ty]=optical(),box=canvas.getBoundingClientRect();
 aim=[];
 for(const [name,anchor] of Object.entries(active.cab.controls)){
  const [a,b,c]=controlPoint(name,anchor,notch);
  const u=a*sy+c*cyaw,d=-u*cp-b*sp;
  if(d<.03)continue;
  const left=box.width*(.5+.5*(a*cyaw-c*sy)/(d*tx)),top=box.height*(.5-.5*(b*cp-u*sp)/(d*ty));
  aim.push({key:name==='drive'?'up':name,x:left+box.x,y:top+box.y,r:cap(box.height*.051/(d*ty),17,62)});
 }
}
function nearControl(e){
 if(!ready||!aim||!driving)return;
 let best=1,result;
 for(const a of aim){
  const distance=Math.hypot(e.clientX-a.x,e.clientY-a.y)/a.r;
  if(distance<best){result=a.key;best=distance}
 }
 return result;
}
function keyDown(e){
 if(!driving||!ready||e.ctrlKey||e.altKey||e.metaKey||e.target===choice)return;
 const key=({b:'service',B:'service',ArrowUp:'up',ArrowDown:'down',ArrowLeft:'door',Escape:'exit',' ':'brake','0':'coast',r:'reset',R:'reset',p:'pause',P:'pause',Home:'view'})[e.key];
 if(key){e.preventDefault();e.stopPropagation();if(!e.repeat)handleCommand(key)}
}
