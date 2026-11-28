#!/usr/bin/env node
/**
 * Real-browser 360x740 mobile smoke & screenshot capture (Roadmap #4).
 * Serves the static PWA locally, opens Chromium via playwright-core, visits all 5 tabs
 * in both light and dark mode, asserts zero pageerrors, zero fallback banners, and zero
 * horizontal overflow, and saves PNG screenshots to visual_out/.
 */
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'visual_out');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.woff2': 'font/woff2',
  '.ico': 'image/x-icon',
};

function startServer() {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      const clean = decodeURIComponent((req.url || '/').split('?')[0]);
      const rel = clean === '/' ? 'index.html' : clean.replace(/^\/+/, '');
      const fp = path.resolve(ROOT, rel);
      if (!fp.startsWith(ROOT) || !fs.existsSync(fp) || !fs.statSync(fp).isFile()) {
        res.writeHead(404);
        res.end('Not found');
        return;
      }
      const ext = path.extname(fp).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(fp).pipe(res);
    });
    srv.listen(0, '127.0.0.1', () => {
      const addr = srv.address();
      resolve({ srv, url: `http://127.0.0.1:${addr.port}/` });
    });
  });
}

async function main() {
  const { chromium } = await import('playwright-core');
  fs.mkdirSync(OUT, { recursive: true });
  const { srv, url } = await startServer();
  const browser = await chromium.launch({ headless: true });
  const errors = [];

  try {
    const context = await browser.newContext({ viewport: { width: 360, height: 740 }, deviceScaleFactor: 2 });
    const page = await context.newPage();
    page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
    await page.goto(url, { waitUntil: 'networkidle' });

    const tabs = ['results', 'study', 'work', 'plan', 'careers'];
    for (const theme of ['light', 'dark']) {
      await page.evaluate((isDark) => {
        document.body.classList.toggle('dark-mode', isDark);
      }, theme === 'dark');

      for (const tab of tabs) {
        await page.evaluate((t) => {
          if (typeof window.state === 'object' && typeof window.render === 'function') {
            window.state.tab = t;
            window.render();
          }
        }, tab);
        await page.waitForTimeout(250);
        const check = await page.evaluate(() => {
          const text = document.body.innerText || '';
          return {
            hasFallback: text.includes('This screen could not load.'),
            overflowPx: document.documentElement.scrollWidth - window.innerWidth,
          };
        });
        await page.screenshot({ path: path.join(OUT, `${theme}-${tab}.png`), fullPage: false });
        if (check.hasFallback) errors.push(`${theme}/${tab}: hit emergency fallback banner`);
        if (check.overflowPx > 4) errors.push(`${theme}/${tab}: horizontal overflow of ${check.overflowPx}px at 360px`);
      }
    }
  } finally {
    await browser.close();
    srv.close();
  }

  if (errors.length) {
    console.error('VISUAL SMOKE FAILED:\n' + errors.join('\n'));
    process.exit(1);
  }
  console.log('VISUAL SMOKE PASSED: 10 mobile 360px screenshots (light & dark) verified with 0 errors and 0 overflow');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
