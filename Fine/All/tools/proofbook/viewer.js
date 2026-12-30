'use strict';
(() => {
  const $=id=>document.getElementById(id), payload=JSON.parse($('data').textContent);
  const icons=id=>{
    const icon=document.createElementNS('http://www.w3.org/2000/svg','svg');
    const use=document.createElementNS(icon.namespaceURI,'use');
    icon.setAttribute('aria-hidden','true');use.setAttribute('href','#i-'+id);icon.append(use);return icon;
  };
  const el=(tag,cl,s)=>{const n=document.createElement(tag); if(cl)n.className=cl;if(s!=null)n.textContent=s;return n};
  const pad=n=>String(n).padStart(3,'0');
  const norm=s=>s.normalize('NFKC').toLowerCase().replace(/[\s·._\-/]/g,'');
  const modes={review:'局部对照',delta:'前后对比',sideDelta:'侧面对比',new:'新版模型',orig:'原包模型',side:'原包侧面',sideNew:'新版侧面'};
  const comparison={delta:['orig','new'],sideDelta:['side','sideNew']};
  const groupNames={All:'全部',Rail:'铁路',Metro:'地铁',Urban:'其他城轨'};
  const cars=payload.cards;
  for(const c of cars){
    const {key,label,model,city,line,series,number,type}=c;
    c.search=norm([key,label,model,city,line,series,number,type,pad(c.idx),city+type+line+'号线',city+type+line+'线',series+model].join('|'));
    c.edited=!!c.fixes.length;c.sourced=c.evidence.some(d=>d.ref.length);
    c.state=c.edited?'edited':c.sourced?'done':'waiting';
    if(c.sideMain&&!c.files.side&&!c.files.sideNew){
      c.files.side=c.files.orig;c.files.sideNew=c.files.new;
      delete c.files.orig;delete c.files.new;
    }
    c.modes=Object.keys(modes).filter(f=>comparison[f]?comparison[f].every(k=>c.files[k]):c.files[f]);
  }
  const hash=location.hash.slice(1);
  let group='All',list=[],index=0,active=null,mode='review',ideal='review',ratio=50;
  const dialog=$('lightbox'),frame=$('frame'),canvas=$('canvas'),query=$('query');
  const mobile=matchMedia('(max-width:760px)');
  $('total').textContent=cars.length;$('pictures').textContent=cars.filter(c=>c.files.review).length;
  $('updates').textContent=cars.filter(c=>c.edited).length;
  const statuses={
    all:()=>true,changed:c=>c.edited,nochange:c=>!c.edited,
    review:c=>c.files.review,side:c=>c.modes.includes('sideDelta'),ready:c=>c.files.new||c.files.sideNew,
    waiting:c=>!c.sourced||!c.files.review
  };
  for(const item of $('scope').options){
    item.textContent+='  ·  '+cars.filter(statuses[item.value]).length;
  }
  for(const [g,name] of Object.entries(groupNames)){
    const b=el('button','',name);b.dataset.group=g;
    b.onclick=()=>{group=g;filter()};$('groups').append(b);
  }
  function menu(open){
    document.body.classList.toggle('menu',open);
    $('shade').hidden=!open;$('show-index').setAttribute('aria-expanded',String(open));
    $('main').inert=open&&mobile.matches;
    if(open) {focusEntry();query.focus()}else if(mobile.matches)$('show-index').focus();
  }
  $('show-index').onclick=()=>menu(true);
  $('hide-index').onclick=$('shade').onclick=()=>menu(false);
  mobile.addEventListener('change',()=>menu(false));
  function filter(prefer){
    for(const b of $('groups').children)b.setAttribute('aria-pressed',String(b.dataset.group===group));
    const terms=query.value.trim().split(/\s+/).map(norm);
    list=cars.filter(c=>(group==='All'||group===c.group)&&statuses[$('scope').value](c)&&terms.every(t=>c.search.includes(t)));
    $('results').textContent=list.length+' / '+cars.length;
    $('empty').hidden=!!list.length;$('record').hidden=!list.length;
    const rows=$('cars');rows.replaceChildren();
    for(const g of Object.keys(groupNames).slice(1)){
      const subset=list.filter(c=>c.group===g);if(!subset.length)continue;
      const title=el('div','groupcap',groupNames[g]);title.append(el('span','mono',subset.length));rows.append(title);
      for(const c of subset){
        const b=el('button','entry');b.id='item-'+c.key;
        const block=el('span','entry-text');
        block.append(el('span','entry-name',c.label),el('span','entry-detail',c.model||c.key));
        const mark=el('i','dot '+c.state);mark.title=c.edited?'有修改记录':c.sourced?'有核查资料':'待补资料';
        b.append(el('span','entry-id mono',pad(c.idx)),block,mark);
        b.title=[c.label,c.model,c.number,mark.title].filter(Boolean).join(' · ');
        b.onclick=()=>{activate(list.indexOf(c));if(mobile.matches)menu(false)};
        rows.append(b);
      }
    }
    if(!list.length){rows.append(el('div','placeholder','试试其他关键词或分类'));return}
    const n=list.findIndex(c=>c.key===(prefer||active?.key));
    activate(n===-1?0:n);
  }
  query.oninput=()=>filter();
  query.onkeydown=e=>{if(e.key==='Enter'&&list.length){query.blur();menu(false)}};
  $('scope').onchange=()=>filter();
  $('reset').onclick=()=>{group='All';query.value='';$('scope').value='all';filter()};
  function focusEntry(){
    const nav=$('cars'),button=$('item-'+active?.key);if(!button)return;
    const a=nav.getBoundingClientRect(),b=button.getBoundingClientRect();
    if(b.top<a.top+34||b.bottom>a.bottom-6)nav.scrollTop+=b.top-a.top-(a.height-b.height)/2;
  }
  function activate(n){
    if(!list.length)return;
    index=(n+list.length)%list.length;
    const last=active;active=list[index];
    if(last)$('item-'+last.key)?.removeAttribute('aria-current');
    $('item-'+active.key).setAttribute('aria-current','true');
    $('classification').textContent=active.type+'  /  '+pad(active.idx);
    $('code').textContent=active.key;
    $('title').textContent=active.label;
    const extras=[active.model,active.number&&'图鉴车号 '+active.number].filter(Boolean);
    $('model').replaceChildren(...extras.map(m=>el('span','',m)));
    $('at').textContent=pad(index+1);$('pages').textContent='/ '+pad(list.length);
    for(const b of ['prev','next','slide-prev','slide-next'])$(b).disabled=list.length<=1;
    focusEntry();
    if(!dialog.open)$('main').scrollTop=0;
    document.title=active.label+' · 车徽与字形审校册';
    try{history.replaceState(null,'','#'+active.key)}catch{}
    audit();
    const wish=active.sideMain?({delta:'sideDelta',orig:'side',new:'sideNew'}[ideal]||ideal):ideal;
    setMode(active.modes.includes(wish)?wish:active.modes[0]);
  }
  $('prev').onclick=$('slide-prev').onclick=()=>activate(index-1);
  $('next').onclick=$('slide-next').onclick=()=>activate(index+1);
  function links(parent,refs){
    const out=el('div','refs');
    for(const [i,url] of refs.entries()){
      let u;try{u=new URL(url)}catch{continue}
      if(!['http:','https:'].includes(u.protocol))continue;
      const pg=u.hash.match(/^#page=(\d+)$/);
      const label=(refs.length>1?(i+1)+' · ':'')+u.hostname.replace(/^www\./,'')+(pg?' 第 '+pg[1]+' 页':'');
      const a=el('a','',label);
      a.target='_blank';a.rel='noreferrer noopener';a.href=u.href;a.title=u.href;
      a.append(icons('link'));out.append(a);
    }
    if(out.childElementCount)parent.append(out);
  }
  function block(root,name,css=''){
    const section=el('div','block '+css);section.append(el('h3','',name));root.append(section);return section;
  }
  function audit(){
    const host=$('audit-data'),a=active;
    host.replaceChildren();const status=$('status');
    status.className=a.edited?'has':'';
    status.replaceChildren(el('i','dot '+a.state),document.createTextNode(a.edited?'有修改记录':a.sourced?'有核查资料':'需核实'));
    if(a.evidence.length){
      for(const [i,d] of a.evidence.entries()){
        const first=block(host,'实车特征'+(a.evidence.length>1?' '+(i+1):''));
        if(d.detail)first.append(el('p','',d.detail));
        if(d.confidence)first.append(el('p','confidence','资料可信度　'+d.confidence));
        if(d.ref.length)links(first,d.ref);else first.append(el('p','small','尚未登记可复核的来源链接。'));
        if(d.advice){
          const remark=block(host,'v1.3.0 差异与核查笔记','suggest');
          remark.append(el('p','',d.advice));
          if(/已将|已改|已补|已撤|已移|已换|已按|已在|已把|已更新/.test(d.advice))remark.append(el('p','small','以上为核查时的记录，实际改动以“本次修改”为准。'));
        }
      }
    }else block(host,'实车特征').append(el('p','small','尚未收录逐车核查资料，需核实外观与车号。'));
    const fix=block(host,'本次修改',a.edited?'modified':'');
    if(a.edited){for(const s of a.fixes)fix.append(el('p','',s))}
    else fix.append(el('p','small','暂无本次修改记录。'));
    if(a.typeNotes?.length){
      const sec=block(host,'字形核查');
      for(const note of a.typeNotes){
        if(note.text)sec.append(el('p','',note.text));
        if(note.ref.length)links(sec,note.ref);
      }
    }
    if(a.images.length){
      const sources=el('details','block references');
      sources.append(el('summary','','补充图片来源 · '+a.images.length));
      links(sources,a.images);host.append(sources);
    }
    if(a.art.length){
      const extra=el('details','block references');
      extra.append(el('summary','','标识参考资料 · '+a.art.length));
      function showMark(parent,src){
        if(!src)return;
        const anchor=el('a');anchor.href=src;anchor.target='_blank';anchor.rel='noopener';
        const img=el('img','preview-mark');img.alt=a.label+' 的参考图形';img.src=src;
        anchor.append(img);parent.append(anchor);
      }
      extra.append(el('p','small','图形仅供参考。装车情况请看本次修改记录。'));
      showMark(extra,a.files.logo);
      for(const src of a.art){
        const row=el('div','reference-row');if(src.text)row.append(el('p','small',src.text));
        showMark(row,a.files[src.imageKey]);links(row,src.ref);extra.append(row);
      }
      host.append(extra);
    }
  }
  function setMode(m){
    mode=m;ratio=50;
    $('tabs').replaceChildren(...active.modes.map(name=>{
      const b=el('button','',modes[name]);b.setAttribute('aria-pressed',String(name===m));b.title=modes[name]+'（'+(active.modes.indexOf(name)+1)+'）';
      b.onclick=()=>{ideal=name;setMode(name)};return b;
    }));
    $('expand').disabled=!m;
    const hints={review:'参考图可能来自同型不同车号，详见核查记录。点击图片放大。',orig:'v1.3.0 原包模型',new:'本轮模型预览',side:'v1.3.0 原包侧面',sideNew:'本轮侧面预览'};
    if(comparison[m])hints[m]='左右拖动分界线比对。按 F 放大。';
    $('hint').textContent=(!active.files.review&&mode?'未收录局部对照图。':'')+(hints[m]||'还需补充图像资料。');
    const link=$('original');
    link.hidden=!active.files[m];if(active.files[m])link.href=active.files[m];else link.removeAttribute('href');
    paint(frame);
    if(dialog.open){paint(canvas);resetZoom()}
  }
  function placeholder(root,text){
    const p=el('div','placeholder',text);p.prepend(icons('picture'));root.replaceChildren(p);root.style.cursor='default';
  }
  function paint(root){
    root.replaceChildren();root.style.cursor='';
    if(root===canvas){$('slide-title').textContent=active.label;$('slide-mode').textContent=modes[mode]||'待补图'}
    if(!mode){placeholder(root,'尚无这款车的图片');return}
    const surface=el('div','surface');root.append(surface);
    function picture(token,cls){
      const img=el('img',cls);img.alt=active.label+' · '+modes[token];img.draggable=false;
      img.onerror=()=>{if(surface.isConnected)placeholder(root,'未能加载图像，请确认 assets 文件夹与本页在一起。')};
      img.src=active.files[token];surface.append(img);return img;
    }
    if(mode==='review' && active.group==='Metro' && active.files.new){
      // Show the reference sheet beside an optical crop of the actual PNG.
      // Keep the full renderer output for the slider and the single-car view.
      const k=active.key;
      const ys={bj2:1.55,gz1:2.55,sh1:1.99,hkm:1.73,sh11:1.45,hz19:1.76,
        sjz1:1.30,sx1:1.7,bj14:1.35,cd18:1.14,cq10:1.2,sy1:1.3,cs2:1.25,
        qd3:1.3,wzs1:1.20,wx1:1.12,xm1:1.30,tyexp:1.40,tyloc:1.40,khred:1.78,
        tp301:1.75,tcgreen:1.48,wh2:1.27,bj19:1.56,cc1:1.33,dl2:1.37,nc1:1.34};
      const center=k==='bj2'?22:50,cy=50+(1.95-(ys[k]||1.48))/3.6*100;
      const wide=['bj2','bj1','tyexp','tyloc','cs2','fs2','hkm','gz18'].includes(k);
      surface.classList.add('review-layout');
      const row=el('div','review-grid'),first=el('div','review-original'),second=el('div','review-current');
      const detail=picture('new');
      detail.style.cssText='left:50%;top:50%;height:auto;width:'+(wide?'min(225cqw,228cqh)':'min(310cqw,288cqh)')+
        ';transform:translate(-'+center+'%,-'+cy+'%);';
      first.append(picture('review'));second.append(detail,el('strong','','校正版 · 车头局部'));
      row.append(first,second);surface.append(row);return;
    }
    if(!comparison[mode]){picture(mode);return}
    const [first,second]=comparison[mode];
    picture(second);picture(first,'slide-top');
    const drag=el('div','scrub'),line=el('span','split-line');
    const slider=el('input');slider.type='range';slider.min=0;slider.max=100;slider.value=ratio;
    slider.setAttribute('aria-label','原版与新版分界线');slider.oninput=()=>setRatio(+slider.value);
    drag.append(slider,line,el('span','badge left','原包 v1.3.0'),el('span','badge right','本轮模型'));
    root.append(drag);root.style.cursor='ew-resize';setRatio(ratio);
    if(root===canvas)line.onpointerdown=e=>{
      e.preventDefault();e.stopPropagation();line.setPointerCapture(e.pointerId);
      line.onpointermove=ev=>{if(line.hasPointerCapture(ev.pointerId)){const b=canvas.getBoundingClientRect();setRatio(100*(ev.clientX-b.left)/b.width)}};
    };
  }
  function setRatio(r){
    ratio=Math.max(0,Math.min(100,r));
    if(dialog.open)transform();
    for(const root of [frame,canvas]){
      root.style.setProperty('--at',ratio+'%');
      const slider=root.querySelector('input');if(slider)slider.value=ratio;
    }
  }
  $('expand').onclick=()=>{if(!mode)return;dialog.showModal();paint(canvas);resetZoom()};
  frame.onclick=()=>{if(mode&&!comparison[mode]&&frame.querySelector('img'))$('expand').click()};
  $('close').onclick=()=>dialog.close();
  dialog.onclose=()=>{canvas.replaceChildren();pointers.clear()};
  let scale=1,dx=0,dy=0;
  const pointers=new Map();
  function resetZoom(){scale=1;dx=dy=0;pointers.clear();transform()}
  function transform(){
    const box=canvas.querySelector('.surface');
    if(!box)return;
    dx=Math.max(-box.clientWidth*(scale-1),Math.min(0,dx));
    dy=Math.max(-box.clientHeight*(scale-1),Math.min(0,dy));
    box.style.transform='translate('+dx+'px,'+dy+'px) scale('+scale+')';
    const over=canvas.querySelector('.slide-top');
    if(over){const split=(canvas.clientWidth*ratio/100-dx)/scale;over.style.clipPath='inset(0 '+Math.max(0,canvas.clientWidth-split)+'px 0 0)'}
    canvas.style.cursor=scale>1?'grab':'zoom-in';
    $('scale').textContent=Math.round(scale*100)+'%';
    $('smaller').disabled=scale<=1;$('larger').disabled=scale>=10;
  }
  function zoom(f,x=canvas.clientWidth/2,y=canvas.clientHeight/2){
    const z=Math.max(1,Math.min(10,scale*f));
    dx=x-(x-dx)*z/scale;dy=y-(y-dy)*z/scale;scale=z;transform();
  }
  function point(e){const b=canvas.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top]}
  $('larger').onclick=()=>zoom(1.5);$('smaller').onclick=()=>zoom(1/1.5);$('scale').onclick=resetZoom;
  canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0018),...point(e))},{passive:false});
  canvas.ondblclick=e=>{if(scale>1)resetZoom();else zoom(2.6,...point(e))};
  canvas.onpointerdown=e=>{if(e.button!==0)return;canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,point(e))};
  canvas.onpointermove=e=>{
    if(!pointers.has(e.pointerId))return;
    const before=pointers.get(e.pointerId),after=point(e);pointers.set(e.pointerId,after);
    if(pointers.size===2){
      const other=Array.from(pointers.values()).find(p=>p!==after);
      const dist=p=>Math.hypot(p[0]-other[0],p[1]-other[1]);
      if(dist(before)>0)zoom(dist(after)/dist(before),(after[0]+other[0])/2,(after[1]+other[1])/2);
    }else{dx+=after[0]-before[0];dy+=after[1]-before[1];transform()}
  };
  canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
  window.addEventListener('resize',()=>{if(dialog.open)transform()});
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||e.isComposing)return;
    const key=e.key.toLowerCase();
    if(key==='escape'){
      if(!dialog.open&&query.value){query.value='';filter()}
      else if(!dialog.open&&mobile.matches)menu(false);
      return;
    }
    if(e.target.matches('input,select,textarea')&&!(dialog.open&&e.target.type==='range'&&key==='f'))return;
    if(key==='/'&&!dialog.open){if(mobile.matches)menu(true);query.focus();query.select()}
    else if(/^[1-7]$/.test(key)&&list.length&&active.modes[+key-1]){ideal=active.modes[+key-1];setMode(ideal)}
    else if(key==='arrowleft'||key==='k')activate(index-1);
    else if(key==='arrowright'||key==='j')activate(index+1);
    else if(key==='f'&&list.length){if(dialog.open)dialog.close();else $('expand').click()}
    else if((key==='='||key==='+')&&dialog.open)zoom(1.5);
    else if(key==='-'&&dialog.open)zoom(1/1.5);
    else if(key==='0'&&dialog.open)resetZoom();
    else return;
    e.preventDefault();
  });
  filter(cars.some(c=>c.key===hash)?hash:payload.start);
})();
