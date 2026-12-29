/* Read the exact MTR vehicle entries in their original order. No network access. */
(() => {
  'use strict';
  const dialog = document.createElement('dialog');
  dialog.id = 'formation';
  dialog.setAttribute('aria-labelledby', 'formation-title');
  dialog.innerHTML = `
    <div class="formation-top">
      <div class="formation-heading">
        <div>
          <small id="formation-type"></small>
          <h2 id="formation-title"></h2>
        </div>
        <button type="button" id="formation-close" aria-label="关闭编组表" autofocus>×</button>
      </div>
      <div id="formation-size"></div>
      <p>在车厂的停车轨道里编辑车辆，从前往后逐节添加。相同车辆每出现一次就添加一节。 <a id="formation-pack">选这款打包 ↗</a></p>
    </div>
    <ol id="formation-cars" aria-label="车头至车尾" tabindex="0"></ol>
    <div class="formation-bottom">
      <span id="formation-status" role="status"></span>
      <button id="formation-copy" type="button">复制整列清单</button>
    </div>`;
  document.body.append(dialog);
  const find = selector => dialog.querySelector(selector);
  const list = find('#formation-cars'), status = find('#formation-status');
  const number = i => String(i + 1).padStart(2, '0');
  let summary;
  async function copy(text, success) {
    try {
      await navigator.clipboard.writeText(text);
      status.textContent = success;
      return;
    } catch {
      // Some file:// browsers require selection or manual copy.
      const field = document.createElement('textarea');
      field.className = 'formation-clipboard';
      field.setAttribute('aria-label', '待复制文本');
      field.readOnly = true;
      field.value = text;
      dialog.append(field);
      const back = document.activeElement;
      field.select();
      let copied = false;
      try { copied = document.execCommand('copy'); } catch {}
      field.remove();
      back?.focus({preventScroll:true});
      status.textContent = copied ? success : '请在下方文本框中手动复制';
      if (!copied) {
        field.className = 'formation-manual';
        dialog.append(field);
        field.focus();
        field.select();
      }
    }
  }
  function copyButton(text, label, cls) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = cls;
    button.title = '复制' + label;
    button.textContent = text;
    button.setAttribute('aria-label', button.title + ' ' + text);
    button.onclick = () => {
      find('.formation-manual')?.remove();
      copy(text, '已复制' + label);
    };
    return button;
  }
  function open(a) {
    const {formation,track} = a.c;
    const length = Math.round(formation.reduce((sum,v) => sum + v.length, 0)*1000);
    const siding = Math.ceil((length + 3000) / 5000) * 5;
    const size = formation.length + ' 节 · 全长 ' + length/1000 + ' 格 · 建议停车轨 ' + siding + ' 格';
    dialog.style.setProperty('--livery', '#' + a.c.color);
    find('#formation-title').textContent = a.label;
    find('#formation-type').textContent = a.type + '　/　' + track;
    find('#formation-size').textContent = size;
    find('#formation-pack').href = '../MTR-China-Trains-Select.html#' + a.key;
    status.textContent = '点车名或 ID 即可复制';
    summary = [a.label, track, size, ...formation.map((v, i) =>
      [number(i),v.name,v.id,v.length + ' 格'].join('  '))].join('\n');
    list.replaceChildren(...formation.map((v, i) => {
      const row = document.createElement('li'), n = document.createElement('span');
      const labels = document.createElement('div'), distance = document.createElement('span');
      n.textContent = number(i);
      labels.append(copyButton(v.name,'车辆名称','formation-name'),copyButton(v.id,'车辆 ID','formation-id'));
      distance.textContent = v.length + ' 格';
      row.append(n,labels,distance);
      return row;
    }));
    dialog.showModal();
    list.scrollTop = 0;
  }
  find('#formation-copy').onclick = () => {
    find('.formation-manual')?.remove();
    copy(summary, '已复制整列清单');
  };
  find('#formation-close').onclick = () => dialog.close();
  dialog.addEventListener('close', () => find('.formation-manual')?.remove());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const b = dialog.getBoundingClientRect();
    if (event.clientX < b.left || event.clientX > b.right ||
        event.clientY < b.top || event.clientY > b.bottom) dialog.close();
  });
  document.addEventListener('click', event => {
    const button = event.target.closest('.consist-open');
    if (!button) return;
    const view = button.parentElement.querySelector('a[href*="看车.html#"]')?.getAttribute('href');
    const entry = entries.find(a => a.view === view);
    if (entry) open(entry);
  });
})();
