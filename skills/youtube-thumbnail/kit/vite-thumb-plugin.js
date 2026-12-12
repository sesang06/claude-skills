// 썸네일 편집기용 dev 서버 기능. vite.config.js의 plugins에 thumbPlugin()을 넣는다.
//   POST /__thumb/save   { t, topic }   → thumbnails/topic-<t>.json 저장
//   POST /__thumb/render { t, f: [형식] } → thumbnails/out/thumb-<t>-<형식>.png (Playwright + 설치된 Chrome)
//   POST /__thumb/png    { name, data }  → thumbnails/out/<name>.png (Fabric 편집기가 캔버스 그림을 보낸다)
import { mkdir, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';

const CHROME = [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
].find(existsSync);

export function thumbPlugin({ dir = 'thumbnails' } = {}) {
  return {
    name: 'thumb-editor',
    apply: 'serve',
    configureServer(server) {
      const root = resolve(server.config.root, dir);
      const body = (req) => new Promise((ok, no) => {
        let s = ''; req.on('data', (c) => { s += c; }); req.on('end', () => { try { ok(JSON.parse(s)); } catch (e) { no(e); } });
      });
      const send = (res, code, obj) => { res.statusCode = code; res.setHeader('content-type', 'application/json'); res.end(JSON.stringify(obj)); };
      const safe = (s) => /^[\w-]+$/.test(s);

      server.middlewares.use('/__thumb/save', async (req, res) => {
        try {
          const { t, topic } = await body(req);
          if (!safe(t)) return send(res, 400, { error: 'bad topic name' });
          await writeFile(resolve(root, `topic-${t}.json`), JSON.stringify(topic, null, 2) + '\n', 'utf8');
          send(res, 200, { ok: true });
        } catch (e) { send(res, 500, { error: e.message }); }
      });

      server.middlewares.use('/__thumb/png', async (req, res) => {
        try {
          const { name, data } = await body(req);
          if (!safe(name) || !data.startsWith('data:image/png;base64,')) return send(res, 400, { error: 'bad name' });
          await mkdir(resolve(root, 'out'), { recursive: true });
          const file = `${dir}/out/${name}.png`;
          await writeFile(resolve(server.config.root, file), Buffer.from(data.split(',')[1], 'base64'));
          send(res, 200, { file });
        } catch (e) { send(res, 500, { error: e.message }); }
      });

      server.middlewares.use('/__thumb/render', async (req, res) => {
        let browser;
        try {
          const { t, f } = await body(req);
          if (!safe(t) || !f.every(safe)) return send(res, 400, { error: 'bad name' });
          const { chromium } = await import('playwright-core');
          browser = await chromium.launch({ executablePath: CHROME });
          const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
          await mkdir(resolve(root, 'out'), { recursive: true });
          const base = `http://${req.headers.host}/${dir}/editor.html`;
          const files = [];
          for (const id of f) {
            await page.goto(`${base}?t=${t}&f=${id}&clean=1`);
            await page.waitForFunction(() => window.__ready === true, null, { timeout: 20000 });
            const file = `${dir}/out/thumb-${t}-${id}.png`;
            await page.screenshot({ path: resolve(server.config.root, file) });
            files.push(file);
          }
          send(res, 200, { files });
        } catch (e) { send(res, 500, { error: e.message }); }
        finally { await browser?.close(); }
      });
    },
  };
}
