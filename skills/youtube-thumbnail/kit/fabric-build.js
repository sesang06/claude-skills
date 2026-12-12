// fabric-formats.js의 장면 설명을 Fabric 객체로 만든다. 제목 효과도 여기서 그린다.
import { FabricObject, FabricText, Textbox, Group, Rect, Circle, Path, FabricImage, Shadow, Gradient, filters, loadSVGFromString, util } from 'fabric';
import { W, H, YELLOW, FONTS } from './fabric-formats.js';

// Fabric 7은 기본 기준점이 가운데라서 왼쪽 위로 되돌린다
FabricObject.ownDefaults.originX = 'left';
FabricObject.ownDefaults.originY = 'top';

export async function loadFonts() {
  await Promise.all(Object.entries(FONTS).map(async ([family, [, src]]) => {
    const ff = new FontFace(family, `url(${src})`);
    document.fonts.add(await ff.load());
  }));
}

const imgCache = new Map();
function loadImg(src) {
  if (!imgCache.has(src)) {
    imgCache.set(src, new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; }));
  }
  return imgCache.get(src);
}

// ---------- 제목 ----------
function textAndStyles(L) {
  const lines = [L.segs, ...(L.line2 ? [L.line2] : [])];
  const styles = {};
  const text = lines.map((segs, li) => {
    let s = '', ci = 0;
    styles[li] = {};
    for (const [t, color] of segs) { for (const _ of t) styles[li][ci++] = { fill: color }; s += t; }
    return s;
  }).join('\n');
  return { text, styles };
}

function titleObject(L, font, style) {
  const { text, styles } = textAndStyles(L);
  const size = L.size;
  const base = { fontFamily: font, fontSize: size, charSpacing: -20, lineHeight: 1.08, textAlign: L.align || 'left', strokeLineJoin: 'round', strokeLineCap: 'round' };
  const face = (o = {}) => new FabricText(text, { ...base, fill: '#fff', styles: structuredClone(styles), ...o });
  const flat = (fill, stroke, w, o = {}) => new FabricText(text, { ...base, fill, stroke, strokeWidth: w, ...o });
  let obj;
  if (style === 'heavy') {
    obj = new Group([flat('#fff', '#fff', size * 0.34), flat('#000', '#000', size * 0.22), face()]);
  } else if (style === 'extrude') {
    const parts = [];
    for (let i = 8; i >= 1; i--) parts.push(flat(i === 8 ? '#000' : '#5a1f00', i === 8 ? '#000' : '#5a1f00', size * 0.1, { left: i * size * 0.008, top: i * size * 0.012, skewX: -10 }));
    parts.push(face({ stroke: '#000', strokeWidth: size * 0.08, paintFirst: 'stroke', skewX: -10 }));
    obj = new Group(parts);
  } else if (style === 'grad') {
    const grad = new Gradient({ type: 'linear', gradientUnits: 'percentage', coords: { x1: 0, y1: 0, x2: 0, y2: 1 },
      colorStops: [{ offset: 0, color: '#fff36b' }, { offset: 0.55, color: '#ffc400' }, { offset: 1, color: '#ff6a00' }] });
    obj = new Group([
      flat('#fff', '#fff', size * 0.3, { shadow: new Shadow({ color: 'rgba(0,0,0,.6)', offsetX: 0, offsetY: size * 0.08, blur: size * 0.1 }) }),
      flat('#000', '#000', size * 0.17),
      flat(grad, null, 0),
    ]);
  } else if (style === 'band') {
    const t = flat('#111', null, 0);
    const pad = size * 0.28;
    const band = new Rect({ left: -pad, top: size * 0.02, width: t.width + pad * 2, height: t.height + size * 0.04, fill: '#c8f73a', angle: -2 });
    obj = new Group([band, t]);
  } else {
    const clean = { stroke: '#000', strokeWidth: size * 0.12, paintFirst: 'stroke', shadow: new Shadow({ color: 'rgba(0,0,0,.85)', offsetX: size * 0.03, offsetY: size * 0.05, blur: 0 }) };
    if (style === 'arc' && !L.line2) {
      const probe = face();
      const w = probe.width, h = size * 0.5;
      const path = new Path(`M 0 ${h} Q ${w / 2} ${-h} ${w} ${h}`, { visible: false });
      obj = face({ ...clean, path, pathAlign: 'center' });
    } else {
      obj = face(clean);
    }
  }
  const w = obj.width;
  const left = L.align === 'center' ? L.x - w / 2 : L.align === 'right' ? L.x - w : L.x;
  obj.set({ left, top: L.y });
  return obj;
}

// ---------- 나머지 레이어 ----------
function chipObject(L, font) {
  const t = new FabricText(L.text, { fontFamily: font, fontSize: L.size, fill: ['#f0c419', '#ffe414', '#f7df1e'].includes(L.color.toLowerCase()) ? '#1a1a1a' : '#fff' });
  const padX = L.size * 0.6, padY = L.size * 0.22;
  const bw = L.size * 0.09;
  const r = new Rect({ left: -padX, top: -padY, width: t.width + padX * 2, height: t.height + padY * 2, rx: L.size * 0.5, ry: L.size * 0.5,
    fill: L.color, stroke: '#fff', strokeWidth: bw,
    shadow: new Shadow(L.glow ? { color: 'rgba(255,228,20,.9)', blur: 90, offsetX: 0, offsetY: 0 } : { color: 'rgba(0,0,0,.45)', blur: 30, offsetX: 0, offsetY: 14 }) });
  const g = new Group([r, t], { angle: L.angle || 0 });
  const left = L.center ? L.x - g.width / 2 : L.anchorRight ? L.x - g.width : L.x;
  const top = L.center ? L.y - g.height / 2 : L.y;
  g.set({ left, top });
  return g;
}

function chipsObject(L, font) {
  const cs = L.items.map(([text, color], i) => chipObject({ text, color, size: L.size, x: 0, y: L.wave && i % 2 ? -L.wave : 0 }, font));
  let x = 0;
  for (const c of cs) { c.set({ left: x }); x += c.width + L.gap; }
  const g = new Group(cs);
  g.set({ left: L.x - g.width / 2, top: L.y - g.height / 2 });
  return g;
}

async function imgObject(L) {
  let el = await loadImg(`assets/dev-${L.src}.png`);
  if (L.sil) {
    const cv = document.createElement('canvas');
    cv.width = el.naturalWidth; cv.height = el.naturalHeight;
    const cx = cv.getContext('2d');
    cx.drawImage(el, 0, 0);
    cx.globalCompositeOperation = 'source-in';
    cx.fillStyle = L.sil; cx.fillRect(0, 0, cv.width, cv.height);
    el = cv;
  }
  const o = new FabricImage(el, { flipX: !!L.flip, shadow: L.sil ? null : new Shadow({ color: 'rgba(0,0,0,.5)', blur: 40, offsetX: 0, offsetY: 18 }) });
  o.scaleToHeight(L.h);
  o.set({ left: L.x, top: L.bottom !== undefined ? H - L.bottom - L.h : L.y });
  return o;
}

async function cardObject(L, svgText) {
  const { objects, options } = await loadSVGFromString(svgText);
  const svg = util.groupSVGElements(objects.filter(Boolean), options);
  const border = L.border ?? 10;
  svg.scaleToWidth(L.w - border * 2);
  svg.set({ left: border, top: border });
  const back = new Rect({ left: 0, top: 0, width: L.w, height: svg.getScaledHeight() + border * 2, rx: border ? 22 : 0, ry: border ? 22 : 0, fill: '#fff',
    shadow: border ? new Shadow({ color: 'rgba(0,0,0,.55)', blur: 60, offsetX: 0, offsetY: 30 }) : null });
  const g = new Group([back, svg], { left: L.x, top: L.y, angle: L.angle || 0 });
  return g;
}

function pathObject(L) {
  const p = (stroke, width) => new Path(L.d, { stroke, strokeWidth: width, fill: L.fill || '', strokeLineCap: 'round', strokeLineJoin: 'round' });
  if (L.outline) return new Group([p(L.outline, L.width + 30), p(L.stroke, L.width)]);
  return p(L.stroke, L.width);
}

function zoomObject(L, font) {
  const ring = new Circle({ left: -L.r - 18, top: -L.r - 18, radius: L.r + 18, fill: '#000', shadow: new Shadow({ color: 'rgba(0,0,0,.6)', blur: 60, offsetY: 30 }) });
  const face = new Circle({ left: -L.r, top: -L.r, radius: L.r, fill: '#fff', stroke: YELLOW, strokeWidth: 22 });
  const t = new Textbox(L.text, { width: L.r * 1.5, fontFamily: font, fontSize: 92, textAlign: 'center', fill: '#1d1d1f', lineHeight: 1.05 });
  t.set({ left: -t.width / 2, top: -t.height / 2 });
  return new Group([ring, face, t], { left: L.x - L.r - 18, top: L.y - L.r - 18 });
}

function dotsObject(L) {
  const ds = Array.from({ length: 9 }, (_, i) => new Circle({ left: (i % 3) * 170, top: Math.floor(i / 3) * 170, radius: 22, fill: L.colors[i % L.colors.length], stroke: '#fff', strokeWidth: 8 }));
  return new Group(ds, { left: L.x, top: L.y });
}

function bandObject(L) {
  if (!L.stripes) return new Rect({ left: L.x, top: L.y, width: L.w, height: L.h, fill: L.color, angle: L.angle || 0 });
  const parts = [new Rect({ left: 0, top: 0, width: L.w, height: L.h, fill: '#111', stroke: L.color, strokeWidth: 18 })];
  for (let y = 0; y < L.h; y += 90) parts.push(new Rect({ left: 0, top: y, width: L.w, height: 60, fill: L.color }));
  return new Group(parts, { left: L.x, top: L.y, angle: L.angle || 0, opacity: 0.9 });
}

function bgObject(L) {
  const top = L.top || 0, height = L.height || H;
  let fill = L.colors[0];
  if (L.kind === 'radial') {
    const [ax, ay] = L.at;
    fill = new Gradient({ type: 'radial', gradientUnits: 'pixels', coords: { x1: ax * W, y1: ay * H, r1: 0, x2: ax * W, y2: ay * H, r2: W * 0.8 },
      colorStops: L.colors.map((c, i) => ({ offset: i / (L.colors.length - 1), color: c })) });
  } else if (L.kind === 'linear') {
    fill = new Gradient({ type: 'linear', gradientUnits: 'pixels', coords: L.horizontal ? { x1: 0, y1: 0, x2: W, y2: 0 } : { x1: 0, y1: 0, x2: 0, y2: height },
      colorStops: L.colors.map((c, i) => ({ offset: i / (L.colors.length - 1), color: c })) });
  }
  return new Rect({ left: 0, top, width: W, height, fill, selectable: false, evented: false });
}

function glowObject(L) {
  return new Circle({ left: L.x - L.r * 0.4, top: L.y - L.r * 0.4, radius: L.r * 0.4, fill: L.color, shadow: new Shadow({ color: L.color, blur: L.r * 1.5 }), selectable: false, evented: false });
}

// 장면 하나를 캔버스에 올린다. edits: { [id]: {left, top, scaleX, scaleY, angle} }
export async function build(canvas, layers, { font, style, svgText, edits = {} }) {
  canvas.clear();
  canvas.backgroundColor = '#000';
  for (const L of layers) {
    let o;
    if (L.type === 'bg') o = bgObject(L);
    else if (L.type === 'glow') o = glowObject(L);
    else if (L.type === 'title') o = titleObject(L, font, style);
    else if (L.type === 'chip') o = chipObject(L, font);
    else if (L.type === 'chips') o = chipsObject(L, font);
    else if (L.type === 'img') o = await imgObject(L);
    else if (L.type === 'card') o = await cardObject(L, svgText);
    else if (L.type === 'path') o = pathObject(L);
    else if (L.type === 'zoom') o = zoomObject(L, font);
    else if (L.type === 'dots') o = dotsObject(L);
    else if (L.type === 'band') o = bandObject(L);
    if (L.type === 'chip' && L.blur) {
      const el = o.toCanvasElement({ multiplier: 1 });
      const img = new FabricImage(el, { left: o.left, top: o.top });
      img.filters = [new filters.Blur({ blur: 0.35 })];
      img.applyFilters();
      o = img;
    }
    if (L.locked) o.set({ selectable: false, evented: false });
    if (L.id) { o.id = L.id; if (edits[L.id]) o.set(edits[L.id]); }
    canvas.add(o);
  }
  canvas.requestRenderAll();
}
