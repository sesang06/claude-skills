// Fabric.js 썸네일 편집기
//   fabric.html?t=lang          15가지 형식 모아보기
//   fabric.html?t=lang&f=03-..  한 형식 편집 (끌기, 크기, 회전, 글꼴, 제목 효과)
// 위치는 topic-<t>.json의 fedits[형식][레이어 id]에, 형식별 글꼴과 효과는 looks[형식]에 저장한다 (없으면 LOOKS 기본값).
import { Canvas, StaticCanvas } from 'fabric';
import { buildScenes, FONTS, STYLES, LOOKS, W, H } from './fabric-formats.js';
import { build, loadFonts } from './fabric-build.js';

const qs = new URLSearchParams(location.search);
const t = qs.get('t') || 'lang';
const f = qs.get('f');
const topic = await (await fetch(`topic-${t}.json?${Date.now()}`)).json();
topic.looks ||= {};
topic.fedits ||= {};
const svgText = topic.card ? await (await fetch(`assets/${topic.card}`)).text() : '';
await loadFonts();
const scenes = buildScenes(topic);
const ids = Object.keys(scenes);

const post = (url, body) => fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) }).then((r) => r.json());
// 다른 창(모아보기와 편집 창)이 같은 파일을 고쳐도 덮어쓰지 않게, 저장할 때마다 최신 파일에 이 창이 바꾼 것만 합친다
async function saveTopic(patch) {
  const latest = await (await fetch(`topic-${t}.json?${Date.now()}`)).json();
  Object.assign(latest, patch);
  Object.assign(topic, latest);
  return post('/__thumb/save', { t, topic: latest });
}
const look = (id) => ({ font: 'Gmarket', style: 'clean', ...LOOKS[id], ...topic.looks[id] });
const opts = (id) => ({ ...look(id), svgText, edits: topic.fedits[id] || {} });
const pick = (obj) => Object.entries(obj).map(([k, v]) => `<option value="${k}">${v[0] ?? v}</option>`).join('');

async function snapshot(id, multiplier = 1) {
  const el = document.createElement('canvas');
  const cv = new StaticCanvas(el, { width: W, height: H, enableRetinaScaling: false });
  await build(cv, scenes[id], opts(id));
  cv.renderAll();
  const url = cv.toDataURL({ format: 'png', multiplier });
  cv.dispose();
  return url;
}

if (!f) {
  // ---------- 모아보기 ----------
  document.body.innerHTML = `<div class="gallery"><div class="bar"><h2 style="margin:0">썸네일 15가지 형식: ${t}</h2>
    <select id="font"><option value="">글꼴: 형식별</option>${pick(FONTS)}</select><select id="style"><option value="">효과: 형식별</option>${pick(STYLES)}</select>
    <button class="main" id="all">전부 PNG로 저장</button><span class="msg" id="msg"></span></div><div class="grid" id="grid"></div></div>`;
  const font = document.getElementById('font'), style = document.getElementById('style'), msg = document.getElementById('msg');
  const draw = async () => {
    const grid = document.getElementById('grid');
    grid.innerHTML = '';
    for (const id of ids) {
      const a = document.createElement('a');
      a.href = `?t=${t}&f=${id}`;
      a.innerHTML = `<img src="${await snapshot(id, 0.25)}"><div>${id}</div>`;
      grid.appendChild(a);
    }
    window.__ready = true;
  };
  // 모아보기에서 고르면 15개 형식 모두에 적용한다. '형식별'을 고르면 기본값으로 돌린다.
  const change = async () => {
    const looks = {};
    for (const id of ids) {
      const l = { ...topic.looks[id] };
      if (font.value) l.font = font.value; else delete l.font;
      if (style.value) l.style = style.value; else delete l.style;
      looks[id] = l;
    }
    await saveTopic({ looks }); draw();
  };
  font.onchange = change; style.onchange = change;
  document.getElementById('all').onclick = async () => {
    for (const id of ids) { msg.textContent = `${id} 저장 중`; await post('/__thumb/png', { name: `thumb-${t}-${id}`, data: await snapshot(id) }); }
    msg.textContent = `thumbnails/out/thumb-${t}-*.png 15장 저장함`;
  };
  draw();
} else {
  // ---------- 한 형식 편집 ----------
  const i = ids.indexOf(f);
  document.body.innerHTML = `<div class="edit"><div class="stage" id="stage"><canvas id="c"></canvas></div><div class="panel">
    <h2>${f}</h2>
    <div class="row"><a href="?t=${t}"><button>모아보기</button></a><a href="?t=${t}&f=${ids[(i + ids.length - 1) % ids.length]}"><button>이전</button></a><a href="?t=${t}&f=${ids[(i + 1) % ids.length]}"><button>다음</button></a></div>
    <div><label>글꼴 (이 형식만)</label><select id="font">${pick(FONTS)}</select></div>
    <div><label>제목 효과 (이 형식만)</label><select id="style">${pick(STYLES)}</select></div>
    <div class="row"><button id="reset1">고른 것 원위치</button><button id="resetAll">이 형식 원위치</button></div>
    <div class="row"><button id="save">위치 저장 (Ctrl+S)</button><button class="main" id="png">PNG 저장</button></div>
    <div class="msg" id="msg"></div>
    <div class="hint">끌어서 옮기고, 모서리로 크기, 위 동그라미로 회전. Shift를 누르면 비율이 풀림. 방향키로 1px, Shift+방향키로 10px.</div>
    <div><label>글귀 (topic-${t}.json)</label><textarea id="json"></textarea></div>
    <button id="apply">글귀 적용</button></div></div>`;
  const msg = document.getElementById('msg');
  const say = (s) => { msg.textContent = s; setTimeout(() => { if (msg.textContent === s) msg.textContent = ''; }, 3000); };
  const canvas = new Canvas('c', { width: W, height: H, preserveObjectStacking: true, uniformScaling: true, enableRetinaScaling: true });
  const fit = () => {
    const box = document.getElementById('stage').getBoundingClientRect();
    const s = Math.min((box.width - 32) / W, (box.height - 32) / H);
    canvas.setDimensions({ width: W * s, height: H * s }, { cssOnly: true });
  };
  addEventListener('resize', fit);
  fit();
  const draw = async () => { await build(canvas, scenes[f], opts(f)); window.__ready = true; };
  await draw();

  const snapGuides = () => {
    canvas.on('object:moving', ({ target: o }) => {
      const b = o.getBoundingRect();
      const cx = b.left + b.width / 2, cy = b.top + b.height / 2;
      if (Math.abs(cx - W / 2) < 12) o.left += W / 2 - cx;
      if (Math.abs(cy - H / 2) < 12) o.top += H / 2 - cy;
    });
  };
  snapGuides();

  const record = () => {
    const e = {};
    for (const o of canvas.getObjects()) if (o.id && o.selectable !== false) e[o.id] = { left: Math.round(o.left), top: Math.round(o.top), scaleX: +o.scaleX.toFixed(4), scaleY: +o.scaleY.toFixed(4), angle: +o.angle.toFixed(2) };
    topic.fedits[f] = e;
    return e;
  };
  const saveEdits = async (e) => {
    const latest = await (await fetch(`topic-${t}.json?${Date.now()}`)).json();
    const fedits = { ...(latest.fedits || {}) };
    if (e) fedits[f] = e; else delete fedits[f];
    return saveTopic({ fedits });
  };
  const save = async () => { await saveEdits(record()); say('위치 저장함'); };
  document.getElementById('save').onclick = save;
  addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); save(); return; }
    const o = canvas.getActiveObject();
    if (!o || document.activeElement.tagName === 'TEXTAREA') return;
    const d = e.shiftKey ? 10 : 1;
    const mv = { ArrowLeft: [-d, 0], ArrowRight: [d, 0], ArrowUp: [0, -d], ArrowDown: [0, d] }[e.key];
    if (mv) { e.preventDefault(); o.set({ left: o.left + mv[0], top: o.top + mv[1] }); o.setCoords(); canvas.requestRenderAll(); }
  });
  const font = document.getElementById('font'), style = document.getElementById('style');
  font.value = look(f).font; style.value = look(f).style;
  const restyle = async () => { const e = record(); await saveEdits(e); await saveTopic({ looks: { ...topic.looks, [f]: { font: font.value, style: style.value } } }); await draw(); };
  font.onchange = restyle; style.onchange = restyle;
  document.getElementById('reset1').onclick = async () => {
    const o = canvas.getActiveObject();
    if (!o?.id) return say('먼저 요소를 고르세요');
    record(); delete topic.fedits[f][o.id]; await draw();
  };
  document.getElementById('resetAll').onclick = async () => { delete topic.fedits[f]; await saveEdits(null); await draw(); say('이 형식 원위치하고 저장함'); };
  document.getElementById('png').onclick = async () => {
    await save();
    canvas.discardActiveObject(); canvas.renderAll();
    const r = await post('/__thumb/png', { name: `thumb-${t}-${f}`, data: canvas.toDataURL({ format: 'png', multiplier: 1 / canvas.getRetinaScaling() }) });
    say(r.file ? `${r.file} 저장함` : r.error);
  };
  const ta = document.getElementById('json');
  const { fedits, ...words } = topic;
  ta.value = JSON.stringify(words, null, 2);
  document.getElementById('apply').onclick = async () => {
    try { const w = JSON.parse(ta.value); delete w.fedits; await saveEdits(record()); await saveTopic(w); location.reload(); } catch (e) { say(`JSON 오류: ${e.message}`); }
  };
  window.__canvas = canvas;
}
