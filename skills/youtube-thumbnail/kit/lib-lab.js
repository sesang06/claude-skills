// Fabric.js와 PixiJS로 제목 효과를 그려 비교한다.
import { StaticCanvas, FabricText, Shadow, Gradient, Path, FabricObject } from 'fabric';
// Fabric 7은 기본 기준점이 가운데라서 왼쪽 위로 되돌린다
FabricObject.ownDefaults.originX = 'left';
FabricObject.ownDefaults.originY = 'top';
import { Application, Text, TextStyle, FillGradient, Container } from 'pixi.js';
import { GlowFilter, BevelFilter, OutlineFilter, DropShadowFilter, AdvancedBloomFilter } from 'pixi-filters';

const FONTS = [['G마켓 산스', 'Gmarket'], ['SB 어그로', 'SBAggro']];
await Promise.all(FONTS.map(([, f]) => document.fonts.load(`80px ${f}`, '프로그래밍 언어 주력하나면될까?')));

const HEAD = 80, SUB = 38, X = 34, Y1 = 96, Y2 = 206;
const TITLE = '프로그래밍 언어', LEAD = '프로그래밍 ', SUBT = '주력 언어 하나면 될까?';
const grid = document.querySelector('.grid');
function cell(label) {
  const c = document.createElement('div');
  c.className = 'cell';
  c.innerHTML = `<img src="assets/dev-point.png"><div class="lab">${label}</div>`;
  grid.appendChild(c);
  return c;
}
// 앞말은 흰색, 강조어는 노랑 (글자별 스타일)
const accentStyles = (color = '#ffe414') => ({ 0: Object.fromEntries([...TITLE].map((_, i) => [i, i >= LEAD.length ? { fill: color } : {}])) });

// ---------- Fabric.js ----------
function fabricCell(label, build) {
  const c = cell(`Fabric / ${label}`);
  const el = document.createElement('canvas');
  c.appendChild(el);
  const cv = new StaticCanvas(el, { width: 640, height: 360, enableRetinaScaling: false });
  cv.setDimensions({ width: 1280, height: 720 }, { backingStoreOnly: true });
  cv.setZoom(2);
  build(cv);
  cv.renderAll();
}
const sub = (family, extra = {}) => new FabricText(SUBT, { left: X, top: Y2, fontFamily: family, fontSize: SUB, fill: '#fff',
  stroke: '#000', strokeWidth: 6, paintFirst: 'stroke', strokeLineJoin: 'round', charSpacing: -20,
  shadow: new Shadow({ color: 'rgba(0,0,0,.8)', offsetX: 2, offsetY: 4, blur: 0 }), ...extra });

for (const [fname, family] of FONTS) {
  // F1: 흰+노랑, 바깥쪽 테두리(paintFirst stroke) + 딱딱한 그림자
  fabricCell(`${fname} / 흰+노랑 테두리 그림자`, (cv) => {
    cv.add(new FabricText(TITLE, { left: X, top: Y1, fontFamily: family, fontSize: HEAD, fill: '#fff', styles: accentStyles(),
      stroke: '#000', strokeWidth: 12, paintFirst: 'stroke', strokeLineJoin: 'round', charSpacing: -30,
      shadow: new Shadow({ color: '#000', offsetX: 4, offsetY: 6, blur: 0 }) }), sub(family));
  });
  // F2: 곡선 위 글자 (path)
  fabricCell(`${fname} / 곡선 위 글자`, (cv) => {
    const path = new Path('M 20 200 Q 300 40 600 190', { visible: false });
    cv.add(new FabricText(TITLE, { left: 20, top: 40, fontFamily: family, fontSize: HEAD, fill: '#fff', styles: accentStyles(),
      stroke: '#000', strokeWidth: 12, paintFirst: 'stroke', strokeLineJoin: 'round', path, pathAlign: 'center',
      shadow: new Shadow({ color: '#000', offsetX: 3, offsetY: 6, blur: 0 }) }), sub(family, { top: 240 }));
  });
  // F3: 기울임 + 입체 돌출 (같은 글자를 겹겹이)
  fabricCell(`${fname} / 기울임 입체`, (cv) => {
    for (let i = 8; i >= 1; i--) {
      cv.add(new FabricText(TITLE, { left: X + i * 0.8, top: Y1 + i * 1.1, fontFamily: family, fontSize: HEAD, skewX: -10, charSpacing: -30,
        fill: i === 8 ? '#000' : '#7a2e00', stroke: i === 8 ? '#000' : '#7a2e00', strokeWidth: 12, strokeLineJoin: 'round' }));
    }
    cv.add(new FabricText(TITLE, { left: X, top: Y1, fontFamily: family, fontSize: HEAD, skewX: -10, charSpacing: -30, fill: '#fff', styles: accentStyles('#ffb000'),
      stroke: '#000', strokeWidth: 8, paintFirst: 'stroke', strokeLineJoin: 'round' }), sub(family, { skewX: -10 }));
  });
  // F4: 그라데이션 채움 + 두 겹 테두리(흰, 검정)
  fabricCell(`${fname} / 그라데이션 두 겹 테두리`, (cv) => {
    const grad = new Gradient({ type: 'linear', gradientUnits: 'percentage', coords: { x1: 0, y1: 0, x2: 0, y2: 1 },
      colorStops: [{ offset: 0, color: '#fff36b' }, { offset: 0.55, color: '#ffc400' }, { offset: 1, color: '#ff6a00' }] });
    const base = { left: X, top: Y1, fontFamily: family, fontSize: HEAD, charSpacing: -30, strokeLineJoin: 'round' };
    cv.add(new FabricText(TITLE, { ...base, fill: '#fff', stroke: '#fff', strokeWidth: 26, shadow: new Shadow({ color: 'rgba(0,0,0,.6)', offsetX: 0, offsetY: 8, blur: 10 }) }),
      new FabricText(TITLE, { ...base, fill: '#000', stroke: '#000', strokeWidth: 14 }),
      new FabricText(TITLE, { ...base, fill: grad }), sub(family));
  });
}

// ---------- PixiJS + pixi-filters ----------
async function pixiCell(label, build) {
  const c = cell(`Pixi / ${label}`);
  const app = new Application();
  await app.init({ width: 640, height: 360, backgroundAlpha: 0, resolution: 2, antialias: true, preference: 'webgl' });
  c.appendChild(app.canvas);
  const stage = new Container();
  app.stage.addChild(stage);
  build(stage);
  app.render();
}
const pstyle = (family, o = {}) => new TextStyle({ fontFamily: family, fontSize: HEAD, fill: '#fff', letterSpacing: -2, ...o });
const psub = (family) => Object.assign(new Text({ text: SUBT, style: pstyle(family, { fontSize: SUB,
  stroke: { color: '#000', width: 8, join: 'round' }, dropShadow: { color: '#000', alpha: 0.8, blur: 0, angle: Math.PI / 3, distance: 4 } }) }), { x: X, y: Y2 });
const twoTone = (family, o, accent = '#ffe414') => {
  const a = new Text({ text: LEAD, style: pstyle(family, o) });
  const b = new Text({ text: '언어', style: pstyle(family, { ...o, fill: accent }) });
  a.position.set(X, Y1); b.position.set(X + a.width - 4, Y1);
  const g = new Container(); g.addChild(a, b);
  return g;
};

for (const [fname, family] of FONTS) {
  // P1: 네온 빛
  await pixiCell(`${fname} / 네온`, (s) => {
    const t = twoTone(family, { fill: '#e9fbff' }, '#fff59a');
    t.filters = [new GlowFilter({ distance: 18, outerStrength: 3.5, innerStrength: 0.4, color: 0x29d3ff, quality: 0.4 })];
    s.addChild(t, psub(family));
  });
  // P2: 금속 금색 (그라데이션 + 경사면 + 그림자)
  await pixiCell(`${fname} / 금색 경사면`, (s) => {
    const fill = new FillGradient({ type: 'linear', start: { x: 0, y: 0 }, end: { x: 0, y: 1 }, textureSpace: 'local',
      colorStops: [{ offset: 0, color: '#fffbd0' }, { offset: 0.45, color: '#ffd23f' }, { offset: 0.55, color: '#e59a00' }, { offset: 1, color: '#ffcf4a' }] });
    const t = new Text({ text: TITLE, style: pstyle(family, { fill, stroke: { color: '#3a1d00', width: 8, join: 'round' } }) });
    t.position.set(X, Y1);
    t.filters = [new BevelFilter({ rotation: 225, thickness: 3, lightColor: 0xffffff, lightAlpha: 0.8, shadowColor: 0x000000, shadowAlpha: 0.6 }),
      new DropShadowFilter({ offset: { x: 4, y: 8 }, blur: 2, alpha: 0.8, color: 0x000000 })];
    s.addChild(t, psub(family));
  });
  // P3: 바깥 테두리 필터(글자 모양 그대로 두꺼워짐) 두 겹
  await pixiCell(`${fname} / 바깥 테두리 두 겹`, (s) => {
    const t = twoTone(family, {});
    t.filters = [new OutlineFilter({ thickness: 7, color: 0x000000, quality: 0.3 }), new OutlineFilter({ thickness: 4, color: 0xffffff, quality: 0.3 }),
      new DropShadowFilter({ offset: { x: 0, y: 7 }, blur: 0, alpha: 0.7 })];
    s.addChild(t, psub(family));
  });
  // P4: 번쩍임 (bloom)
  await pixiCell(`${fname} / 번쩍임`, (s) => {
    const t = twoTone(family, { stroke: { color: '#000', width: 10, join: 'round' } }, '#ffe414');
    t.filters = [new AdvancedBloomFilter({ threshold: 0.6, bloomScale: 1.2, brightness: 1.1, blur: 6, quality: 6 })];
    s.addChild(t, psub(family));
  });
}
setTimeout(() => { window.__ready = true; }, 800);
