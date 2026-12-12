// 덱의 슬라이드를 장마다 1920x1080 PNG로 찍는다 (최종본 내보내기, 발표자 노트와 이동 화살표는 빠짐).
//   node export-slides.mjs <덱 이름(index, game-feedback 등)> <출력 폴더>
// 프로젝트 루트에서 dev 서버(npm run dev, 5173)를 띄운 상태로 실행한다. playwright-core와 설치된 Chrome을 쓴다.
import { mkdirSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const { chromium } = await import(pathToFileURL(resolve('node_modules/playwright-core/index.mjs')).href);
const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome'].find(existsSync);
const [deck, out] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const b = await chromium.launch({ executablePath: CHROME });
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://localhost:5173/${deck}.html`);
await p.waitForFunction(() => document.querySelector('.reveal.ready'));
await p.evaluate(async () => { await document.fonts.ready; const st = document.createElement('style'); st.textContent = '.reveal .controls,.reveal .progress{display:none!important}.reveal .slides section{transition:none!important}'; document.head.appendChild(st); });
const n = await p.evaluate(() => document.querySelectorAll('.reveal .slides > section').length);
for (let i = 0; i < n; i++) {
  await p.evaluate((i) => { location.hash = '#/' + i; }, i);
  await p.waitForFunction((i) => [...document.querySelectorAll('.reveal .slides > section')].indexOf(document.querySelector('.reveal .slides > section.present')) === i, i);
  await p.evaluate(() => Promise.all([...document.querySelectorAll('.present img')].map((im) => im.complete ? 0 : new Promise((r) => { im.onload = im.onerror = r; }))));
  await p.waitForTimeout(900);
  await p.screenshot({ path: `${out}/${String(i + 1).padStart(2, '0')}.png` });
}
console.log(deck, n);
await b.close();
