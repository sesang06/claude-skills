// HyperFrames 미리보기 페이지에서 장면별 움직임 기록을 뽑아 JSON으로 쓴다(효과음 배치용).
// - 장면 타임라인에 tl.__hfm(HFM motion.js 기록)이 있으면 그것을 쓴다.
// - 없으면 GSAP 트윈을 직접 훑어 분류한다: 작게+투명에서 커지며 나타남 = enter:pop, 0.6초 이상 위치 이동 = move.
// 사용: node extract-motion-events.cjs <미리보기 URL> <출력 json> [puppeteer-core 경로] [chrome 경로]
// 경로를 생략하면 npx 캐시의 puppeteer-core와 ~/.cache/hyperframes의 chrome-headless-shell을 찾는다.
const fs = require('fs');
const path = require('path');
const os = require('os');

function newest(globDir, test) {
  if (!fs.existsSync(globDir)) return null;
  const hits = [];
  const walk = (d, depth) => {
    if (depth < 0) return;
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      const p = path.join(d, e.name);
      if (test(p, e)) hits.push(p);
      else if (e.isDirectory()) walk(p, depth - 1);
    }
  };
  walk(globDir, 4);
  hits.sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
  return hits[0] || null;
}

const [url, out, ppArg, chromeArg] = process.argv.slice(2);
if (!url || !out) { console.error('usage: node extract-motion-events.cjs <url> <out.json> [puppeteer-core] [chrome]'); process.exit(2); }
const home = os.homedir();
const ppPath = ppArg || newest(path.join(home, 'AppData/Local/npm-cache/_npx'), (p, e) => e.isDirectory() && p.endsWith(path.join('node_modules', 'puppeteer-core')));
const chrome = chromeArg || newest(path.join(home, '.cache/hyperframes/chrome'), (p, e) => e.isFile() && /chrome-headless-shell(\.exe)?$/.test(e.name));
if (!ppPath || !chrome) { console.error('puppeteer-core 또는 chrome-headless-shell을 못 찾음. 경로를 인자로 주세요.', ppPath, chrome); process.exit(1); }

(async () => {
  const pp = require(ppPath);
  const b = await pp.launch({ executablePath: chrome, headless: true });
  const p = await b.newPage();
  p.on('pageerror', (e) => console.error('pageerror', e.message));
  await p.goto(url, { waitUntil: 'networkidle2', timeout: 180000 });
  await p.waitForFunction(() => {
    const hosts = [...document.querySelectorAll('[data-composition-id][data-start]')].filter((el) => el.id === el.getAttribute('data-composition-id'));
    return window.__timelines && hosts.every((el) => window.__timelines[el.id]);
  }, { timeout: 120000 }).catch(() => console.error('일부 장면 타임라인이 늦게 등록됨(있는 것만 기록)'));
  await new Promise((r) => setTimeout(r, 2000));
  const res = await p.evaluate(() => {
    const MOVE_KEYS = ['x', 'y', 'left', 'top', 'xPercent', 'yPercent'];
    const num = (v) => (typeof v === 'number' ? v : parseFloat(v));
    function scan(tl) {
      const ev = [];
      const walk = (t, off) => {
        for (const c of t.getChildren(false, true, true)) {
          const st = off + c.startTime();
          if (typeof c.getChildren === 'function') { walk(c, st); continue; }
          const v = c.vars || {};
          const from = v.startAt || (v.runBackwards ? v : null);
          const dur = c.duration();
          const fromScale = from && from.scale !== undefined ? num(from.scale) : undefined;
          const fromOp = from ? (from.opacity !== undefined ? num(from.opacity) : from.autoAlpha !== undefined ? num(from.autoAlpha) : undefined) : undefined;
          if (fromScale !== undefined && fromScale < 0.85 && (fromOp === 0 || fromScale <= 0.5)) ev.push({ t: +st.toFixed(3), kind: 'enter:pop', dur });
          else if (!from && dur >= 0.6 && MOVE_KEYS.some((k) => k in v) && !('opacity' in v) && !('autoAlpha' in v)) ev.push({ t: +st.toFixed(3), kind: 'move', dur });
        }
      };
      walk(tl, 0);
      return ev;
    }
    const out = { scenes: {} };
    document.querySelectorAll('[data-composition-id][data-start]').forEach((el) => {
      const id = el.getAttribute('data-composition-id');
      if (el.id !== id) return; // 루트의 장면 호스트만
      const tl = window.__timelines[id];
      const ev = !tl ? [] : tl.__hfm ? tl.__hfm : scan(tl);
      out.scenes[id] = { start: parseFloat(el.getAttribute('data-start')), dur: parseFloat(el.getAttribute('data-duration')), source: tl && tl.__hfm ? 'hfm' : 'gsap', ev };
    });
    return out;
  });
  fs.writeFileSync(out, JSON.stringify(res, null, 1));
  console.log(Object.entries(res.scenes).map(([k, v]) => `${k}:${v.ev.length}(${v.source})`).join(' '));
  await b.close();
})();
