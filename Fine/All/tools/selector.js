// SPDX-License-Identifier: AGPL-3.0-only
'use strict';
const data=JSON.parse(document.getElementById('data').textContent);
const $=id=>document.getElementById(id);
const buttons=[...document.querySelectorAll('[data-group]')];
const selected=new Set(),items=new Map();
let group='',archive=null,url=null;
const normalize=s=>s.normalize('NFKC').toLowerCase().replace(/[\s._/-]+/g,'');
const format=n=>(n/1048576).toFixed(1)+' MiB';
function status(text,bad=false){
 $('status').textContent=text;
 $('status').classList.toggle('error',bad);
}
function item(tag,text){
 const node=document.createElement(tag);node.textContent=text;return node;
}
function selection(){
 const keys=new Set(),tracks=new Set(),entries=new Set();
 for(const key of selected){
  const {ids,track}=items.get(key).info;
  for(const id of ids)keys.add(id);
  if(track)tracks.add(track);
 }
 for(const id of [...keys,...tracks]){
  for(const f of data.deps[id])entries.add(f);
 }
 const cfg={vehicles:data.cfg.vehicles.filter(v=>keys.has(v.id)),rails:data.cfg.rails.filter(r=>tracks.has(r.id))};
 const files=data.shared.concat([...entries].sort((a,b)=>a-b).map(i=>data.files[i]));
 return {cfg,files};
}
function discard(){
 if(url){URL.revokeObjectURL(url);url=null}
 $('download').hidden=true;$('download').removeAttribute('href');
}
function summary(){
 discard();
 $('picked').replaceChildren();
 for(const [key,rec] of items){
  rec.node.classList.toggle('chosen',selected.has(key));
  rec.box.checked=selected.has(key);
 }
 for(const key of selected){
  const label=items.get(key).info.label;
  const chip=item('button',label+' ×');
  chip.setAttribute('aria-label','移除 '+label);
  chip.onclick=()=>{selected.delete(key);summary()};
  $('picked').append(chip);
 }
 const {cfg,files}=selection();
 const n=selected.size;
 $('total').textContent=n+' 款';
 $('stats').textContent=n?cfg.vehicles.length+' 个车辆条目 · '+cfg.rails.length+' 种专用轨道':'在目录中勾选车型，可跨系列选择。';
 $('clear').disabled=!n;
 $('make').disabled=!n||!archive;
 $('make').textContent=!n?'保存自选包':n===data.cards.length?'保存完整包':'保存自选包 · 约 '+format(files.reduce((sum,f)=>sum+f[2],0));
}
function filter(){
 const q=normalize($('query').value);
 let count=0;
 for(const {node,info,words} of items.values()){
  node.hidden=!!(group&&group!==info.group)||!words.includes(q);
  if(!node.hidden)count++;
 }
 $('empty').hidden=!!count;
 $('matches').textContent='显示 '+count+' 款';
 $('table').scrollTop=0;
 for(const b of buttons)b.setAttribute('aria-pressed',String(group===b.dataset.group));
 $('add').disabled=$('remove').disabled=!count;
}
for(const info of data.cards){
 const {key,label,model,color,series,city,ids,meters}=info;
 const node=item('label','');node.className='item';
 const box=item('input','');box.type='checkbox';box.value=key;
 const mark=item('i','');mark.style.background='#'+color;
 const name=item('div','');name.append(item('strong',label),item('small',model+' · '+key));
 const size=item('em',ids.length+' 节');size.append(item('small',meters+' 格'));
 box.onchange=()=>{if(box.checked)selected.add(key);else selected.delete(key);summary()};
 node.append(box,mark,name,size);$('table').append(node);
 const words=normalize([label,model,key,city,series,...new Set(ids)].join('　'));
 items.set(key,{node,box,info,words});
}
$('query').oninput=filter;
for(const b of buttons)b.onclick=()=>{group=b.dataset.group;filter()};
for(const id of ['add','remove']){
 $(id).onclick=()=>{
  for(const [key,rec] of items)if(!rec.node.hidden){
   if(id==='add')selected.add(key);else selected.delete(key);
  }
  summary();
 };
}
$('clear').onclick=()=>{selected.clear();summary()};
$('hash').textContent=data.sha;
$('choose').onclick=()=>$('file').click();
$('file').onchange=async()=>{
 const file=$('file').files[0];if(!file)return;
 archive=null;$('file').value='';$('choose').disabled=true;summary();
 try{
  if(!window.crypto?.subtle)throw Error('请用新版 Chrome、Edge 或 Firefox 在本机打开本页。');
  if(file.size!==data.total)throw Error('文件大小不符。请使用与本页配套的完整包。');
  // Standard Web Crypto digests in bounded chunks keep the entire ZIP out of RAM.
  for(let i=0;i<data.blocks.length;i++){
   status('正在核对完整包 '+Math.floor(100*i/data.blocks.length)+'%');
   const block=await file.slice(i*data.step,(i+1)*data.step).arrayBuffer();
   const sum=await crypto.subtle.digest('SHA-256',block);
   const hex=Array.from(new Uint8Array(sum),n=>n.toString(16).padStart(2,'0')).join('');
   if(hex!==data.blocks[i])throw Error('文件不完整或版本不同，请重新下载配套的完整包。');
  }
  archive=file;status('校验通过 · '+format(file.size));
 }catch(e){status(e.message,true)}
 finally{$('choose').disabled=false;summary()}
};

// Only the two newly written, uncompressed JSON members need fresh checksums.
const text=new TextEncoder();
const table=Uint32Array.from({length:256},(_,n)=>{
 for(let j=0;j<8;j++)n=(n>>>1)^((n&1)?0xedb88320:0);
 return n;
});
function jsonFile(name,value){
 const bytes=text.encode(JSON.stringify(value));
 let crc=-1;
 for(const n of bytes)crc=(crc>>>8)^table[(crc^n)&255];
 return [name,0,bytes.length,bytes.length,(~crc)>>>0,0,bytes];
}
function header(n){
 const v=new DataView(new ArrayBuffer(n));
 return {bytes:new Uint8Array(v.buffer),u16:(k,x)=>v.setUint16(k,x,true),u32:(k,x)=>v.setUint32(k,x,true)};
}
function pack(){
 if(selected.size===data.cards.length)return archive;
 const {cfg,files}=selection();
 const meta={pack:{pack_format:46,description:'中国列车 · 自选 '+selected.size+' 款 · 1.2.0\npowered by xingzihai'}};
 const manifest=[jsonFile('pack.mcmeta',meta),jsonFile(data.index,cfg),...files];
 const parts=[],directory=[];
 let offset=0,size=0;
 // The official pack is ZIP32 with ASCII file names. All names and offsets
 // come from the build-time manifest, never from an unverified user file.
 for(const [path,start,length,raw,crc,method,body] of manifest){
  const name=text.encode(path);
  const local=header(30),entry=header(46);
  local.u32(0,0x04034b50);local.u16(4,20);local.u16(8,method);
  local.u16(12,((2026-1980)<<9)|33);
  local.u32(14,crc);local.u32(18,length);local.u32(22,raw);local.u16(26,name.length);
  entry.u32(0,0x02014b50);entry.u16(4,0x0314);
  entry.bytes.set(local.bytes.subarray(4),6);entry.u32(38,0x81a40000);entry.u32(42,offset);
  parts.push(local.bytes,name,body??archive.slice(start,start+length));
  directory.push(entry.bytes,name);
  size+=46+name.length;offset+=30+name.length+length;
 }
 const end=header(22);
 end.u32(0,0x06054b50);end.u16(8,manifest.length);end.u16(10,manifest.length);
 end.u32(12,size);end.u32(16,offset);
 return new Blob([...parts,...directory,end.bytes],{type:'application/zip'});
}
$('make').onclick=()=>{
 if(!archive||!selected.size)return;
 discard();
 const out=pack(),link=$('download');
 url=URL.createObjectURL(out);
 link.href=url;
 link.download=selected.size===data.cards.length?'ChinaTrains-All-MTR4-1.21.4.zip':
  'MTR-China-Trains-'+selected.size+'-1.2.0.zip';
 link.textContent='再次下载 · '+format(out.size);link.hidden=false;link.click();
};
for(const key of location.hash.slice(1).split(','))if(items.has(key))selected.add(key);
filter();summary();status('等待读取 · '+format(data.total));
