// thumbnails/<주제>/*.html 을 모두 1920x1080 PNG로 찍고 모아보기를 만든다.
//   node thumbnails/render.mjs <주제> [형식 파일 이름 일부...]
// dev 서버(npm run dev, 5173)가 떠 있어야 한다(글꼴이 /fonts/에서 나온다).
// 결과: thumbnails/out/<주제>/<파일>.png, thumbnails/out/<주제>/contact.png
import { readdirSync, mkdirSync, readFileSync, existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const { chromium } = await import(pathToFileURL(resolve(here, '../node_modules/playwright-core/index.mjs')).href);
const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome'].find(existsSync);
const [t, ...only] = process.argv.slice(2);
if (!t) { console.error('usage: node thumbnails/render.mjs <주제> [형식...]'); process.exit(1); }
const base = process.env.THUMB_BASE || 'http://localhost:5173';
const out = resolve(here, 'out', t);
mkdirSync(out, { recursive: true });
const files = readdirSync(resolve(here, t)).filter((f) => f.endsWith('.html')).sort();
const pick = only.length ? files.filter((f) => only.some((o) => f.includes(o))) : files;

const browser = await chromium.launch({ executablePath: CHROME });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
page.on('pageerror', (e) => console.log('PAGEERR', e.message));
for (const f of pick) {
  await page.goto(`${base}/thumbnails/${t}/${f}`);
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 30000 });
  await page.screenshot({ path: resolve(out, f.replace('.html', '.png')) });
  console.log('saved', `thumbnails/out/${t}/${f.replace('.html', '.png')}`);
}
// 모아보기 (3열)
const imgs = files.map((f) => resolve(out, f.replace('.html', '.png'))).filter(existsSync);
const cells = imgs.map((p) => `<figure><img src="data:image/png;base64,${readFileSync(p).toString('base64')}"><figcaption>${p.split(/[\\/]/).pop()}</figcaption></figure>`).join('');
await page.setViewportSize({ width: 1920, height: 400 });
await page.setContent(`<style>body{margin:0;background:#111;display:grid;grid-template-columns:repeat(3,640px)}figure{margin:0;position:relative}img{width:640px;height:360px;display:block}figcaption{position:absolute;left:6px;top:4px;font:14px sans-serif;color:#fff;background:rgba(0,0,0,.6);padding:1px 6px}</style>${cells}`);
await page.screenshot({ path: resolve(out, 'contact.png'), fullPage: true });
console.log('saved', `thumbnails/out/${t}/contact.png`);
await browser.close();
