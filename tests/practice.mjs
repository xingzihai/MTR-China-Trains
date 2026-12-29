// SPDX-License-Identifier: AGPL-3.0-only
// Exercise the same scripts that run in the static catalogue. No browser or GPU.
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const fine=join(dirname(fileURLToPath(import.meta.url)), '../Fine');
const read=path=>readFileSync(join(fine,path),'utf8');
const counts={Rail:54,Metro:66,Urban:50};
let worst=0, runs=0;

for (const [folder,count] of Object.entries(counts)){
  const raw=read(folder+'/gallery/catalog.js');
  const cards=JSON.parse(raw.slice(raw.indexOf('=')+1).trim().replace(/;$/,''));
  assert.equal(cards.length,count,folder+' catalogue');
  // Keep simulated UI state across commands so a rejected action is detectable.
  const nodes=new Map();
  function $(name){
    if(!nodes.has(name))nodes.set(name,{
      style:{},classList:{toggle(){}},dataset:{},setAttribute(){}
    });
    return nodes.get(name);
  }
  const env={location:{search:'?cab=1'},performance,URLSearchParams,assert,cap:(x,a,b)=>Math.min(b,Math.max(a,x)),
    $,ready:true,signal(){},auto(){},dirty(){},progress:0,dest:0,active:null,cz:0,cy:0,cx:0,yaw:0,pitch:0,tick:0};
  const script=read(folder+'/gallery/drive.js')+'\n'+read('drive.js')+`
  (card,dt)=>{
    active=card;
    resetRun();
    handleCommand('door');
    handleCommand('up');
    assert.equal(notch,0);
    assert.equal(dest,1);
    progress=1;
    handleCommand('door');
    handleCommand('up');
    assert.equal(notch,0);
    progress=0;
    for(let k=0;k<8;k++)handleCommand('up');
    assert.equal(notch,7);
    stepRun(.12);
    assert(effort>0&&effort<=profile.slew*.12+.00001);
    stepRun(.12);assert(speed>0);
    handleCommand('door');
    assert.equal(dest,0);
    const at=meters,v=speed;
    handleCommand('pause');
    stepRun(.12);
    assert.equal(meters,at);assert.equal(speed,v);
    handleCommand('pause');
    let applied=false;
    for(let i=0;i<120/dt;i++){
      if(!applied&&meters+stoppingDistance()>=targetStop){
        handleCommand('service');
        assert.equal(notch,-5);applied=true;
      }
      stepRun(dt);
      if(applied&&!speed)break;
    }
    assert(applied&&speed===0,card.key+' did not brake');
    const error=Math.abs(targetStop-meters);
    assert(error<5,card.key+' outside the stopping zone: '+error);
    handleCommand('door');
    assert.equal(dest,1);
    resetRun();
    handleCommand('up');
    for(let i=0;i<200;i++)stepRun(dt);
    assert(speed>0);
    handleCommand('brake');
    stepRun(dt);
    assert.equal(notch,-8);assert(effort===-profile.emergency||!speed);
    for(let i=0;i<300;i++)stepRun(dt);
    assert.equal(speed,0);
    return error;
  }`;
  const exercise=runInNewContext(script,env);
  for(const card of cards){
    for(const dt of [1/60,1/24,.12]){
      worst=Math.max(worst,exercise(card,dt));runs++;
    }
  }
  console.log(folder+' · '+count+' formations');
}
console.log(runs+' runs, largest B5 stop error '+worst.toFixed(3)+' m');
