// 썸네일 편집기.
//   /thumbnails/editor.html?t=lang          15가지 형식 갤러리
//   /thumbnails/editor.html?t=lang&f=03-lead-emphasis   한 형식 편집 (끌기, 크기, 회전)
//   ...&clean=1                              편집 도구 없이 1920x1080만 (PNG 저장용)
// 옮긴 위치는 topic-<t>.json의 edits[형식][요소 번호]에 transform 문자열로 저장한다.
import Moveable from 'moveable';
import { buildFormats, EDITABLE } from './formats.js';

const qs = new URLSearchParams(location.search);
const t = qs.get('t') || 'lang';
const f = qs.get('f');
const clean = qs.has('clean');

const topic = await (await fetch(`topic-${t}.json?${Date.now()}`)).json();
const cardSvg = (await (await fetch(`assets/${topic.card}`)).text()).replace(/<\?xml.*?\?>/, '');
const formats = buildFormats(topic, cardSvg);
const ids = Object.keys(formats);

function loadThumbJs() {
  return new Promise((ok) => {
    const s = document.createElement('script');
    s.src = 'thumb.js';
    s.onload = ok;
    document.body.appendChild(s);
  });
}

async function api(path, body) {
  const r = await fetch(path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  const j = await r.json();
  if (!r.ok) throw new Error(j.error || r.statusText);
  return j;
}

function makeStage(id) {
  const stage = document.createElement('div');
  stage.className = 't';
  stage.innerHTML = formats[id];
  const edits = topic.edits?.[id] || {};
  stage.querySelectorAll(EDITABLE).forEach((el, i) => {
    el.dataset.idx = i;
    if (edits[i] !== undefined) el.style.transform = edits[i];
  });
  return stage;
}

if (!f) {
  // 갤러리
  document.body.className = 'gallery';
  document.body.insertAdjacentHTML('afterbegin', `<div class="gallery-top"><h1 style="font-size:24px;font-weight:900">썸네일 형식 15가지: topic-${t}.json</h1>
    <button id="all">전부 PNG로 저장</button><span id="msg"></span></div><div class="gallery-grid"></div>`);
  const grid = document.querySelector('.gallery-grid');
  for (const id of ids) {
    grid.insertAdjacentHTML('beforeend', `<a href="?t=${t}&f=${id}"><div class="thumb"><iframe src="?t=${t}&f=${id}&clean=1" loading="lazy"></iframe></div>${id}</a>`);
  }
  document.getElementById('all').onclick = async () => {
    const msg = document.getElementById('msg');
    msg.textContent = '저장 중...';
    try { const r = await api('/__thumb/render', { t, f: ids }); msg.textContent = `${r.files.length}장 저장: thumbnails/out/`; }
    catch (e) { msg.textContent = e.message; }
  };
} else if (clean) {
  document.body.appendChild(makeStage(f));
  await loadThumbJs();
  await document.fonts.ready;
  await Promise.all([...document.images].map((im) => im.complete ? 0 : new Promise((r) => { im.onload = im.onerror = r; })));
  setTimeout(() => { window.__ready = true; }, 300);
} else {
  // 한 형식 편집
  document.body.className = 'edit';
  document.body.innerHTML = `<div id="stagebox"><div id="stage"></div></div>
  <div id="panel">
    <h1>${f}</h1>
    <div class="row"><button id="back">갤러리</button><button id="prev">이전</button><button id="next">다음</button></div>
    <div>요소를 눌러 고르고 끌어서 옮긴다. 모서리는 크기, 위 동그라미는 회전.</div>
    <div class="row"><button id="resetEl">고른 요소 원위치</button><button id="resetAll">이 형식 원위치</button></div>
    <div class="row"><button id="save" class="main">위치 저장</button><button id="png" class="main">PNG 저장</button></div>
    <div id="msg"></div>
    <div>글귀와 색 (topic-${t}.json, 위치 제외)</div>
    <textarea id="json" spellcheck="false"></textarea>
    <button id="apply">글귀 적용</button>
  </div>`;
  const holder = document.getElementById('stage');
  const stage = makeStage(f);
  holder.appendChild(stage);
  await loadThumbJs();

  const box = document.getElementById('stagebox');
  const fit = () => {
    const s = Math.min((box.clientWidth - 40) / 1920, (box.clientHeight - 40) / 1080);
    holder.style.transform = `translate(20px,20px) scale(${s})`;
    if (moveable) { moveable.zoom = 1 / s; moveable.updateRect(); }
  };
  const msg = (s) => { document.getElementById('msg').textContent = s; };
  let dirty = false;
  const edits = (topic.edits ||= {})[f] ||= {};
  const record = (el) => { edits[el.dataset.idx] = el.style.transform; dirty = true; msg('저장 안 한 변경 있음'); };

  const moveable = new Moveable(stage, {
    target: null, draggable: true, scalable: true, rotatable: true, keepRatio: true,
    snappable: true, snapCenter: true, snapThreshold: 8,
    elementGuidelines: [stage],
    verticalGuidelines: [0, 960, 1920], horizontalGuidelines: [0, 540, 1080],
    origin: false,
  });
  moveable.on('drag', (e) => { e.target.style.transform = e.transform; })
    .on('scale', (e) => { e.target.style.transform = e.drag.transform; })
    .on('rotate', (e) => { e.target.style.transform = e.drag.transform; })
    .on('dragEnd', (e) => e.isDrag && record(e.target))
    .on('scaleEnd', (e) => record(e.target))
    .on('rotateEnd', (e) => record(e.target));

  const original = Object.fromEntries([...new DOMParser().parseFromString(`<div class="t">${formats[f]}</div>`, 'text/html')
    .querySelector('.t').querySelectorAll(EDITABLE)].map((el, i) => [i, el.style.transform || '']));

  stage.addEventListener('mousedown', (e) => {
    const el = e.target.closest('[data-idx]');
    if (el && el !== moveable.target) {
      moveable.target = el;
      moveable.dragStart(e);
    } else if (!el && !e.target.closest('.moveable-control-box')) {
      moveable.target = null;
    }
  });
  window.__mv = moveable;
  addEventListener('resize', fit);
  fit();

  document.getElementById('resetEl').onclick = () => {
    const el = moveable.target; if (!el) return;
    el.style.transform = original[el.dataset.idx]; delete edits[el.dataset.idx]; dirty = true; moveable.updateRect(); msg('저장 안 한 변경 있음');
  };
  document.getElementById('resetAll').onclick = () => {
    stage.querySelectorAll('[data-idx]').forEach((el) => { el.style.transform = original[el.dataset.idx]; });
    for (const k of Object.keys(edits)) delete edits[k];
    dirty = true; moveable.updateRect(); msg('저장 안 한 변경 있음');
  };
  const save = async () => { await api('/__thumb/save', { t, topic }); dirty = false; msg('저장함'); };
  document.getElementById('save').onclick = () => save().catch((e) => msg(e.message));
  document.getElementById('png').onclick = async () => {
    try { await save(); msg('PNG 만드는 중...'); const r = await api('/__thumb/render', { t, f: [f] }); msg(`저장: ${r.files[0]}`); }
    catch (e) { msg(e.message); }
  };
  const { edits: _e, ...plain } = topic;
  document.getElementById('json').value = JSON.stringify(plain, null, 2);
  document.getElementById('apply').onclick = async () => {
    try {
      const next = JSON.parse(document.getElementById('json').value);
      next.edits = topic.edits;
      await api('/__thumb/save', { t, topic: next });
      dirty = false; location.reload();
    } catch (e) { msg(e.message); }
  };
  const go = (id) => { if (dirty && !confirm('저장 안 한 변경이 있음. 버리고 이동할까?')) return; location.href = id ? `?t=${t}&f=${id}` : `?t=${t}`; };
  document.getElementById('back').onclick = () => go(null);
  document.getElementById('prev').onclick = () => go(ids[(ids.indexOf(f) + ids.length - 1) % ids.length]);
  document.getElementById('next').onclick = () => go(ids[(ids.indexOf(f) + 1) % ids.length]);
  addEventListener('keydown', (e) => { if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); save().catch((er) => msg(er.message)); } });
}
