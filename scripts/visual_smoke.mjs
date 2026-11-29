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
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  const errors = [];

  try {
    const context = await browser.newContext({ viewport: { width: 360, height: 740 }, deviceScaleFactor: 2 });
    const page = await context.newPage();
    page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
    await page.goto(url, { waitUntil: 'networkidle' });

    // `state` lives inside app.js (not on window), so switch tabs the way a learner does: by clicking a tab button.
    const tabs = ['results', 'study', 'work', 'plan', 'careers', 'vault'];
    let shots = 0;
    for (const theme of ['light', 'dark']) {
      await page.evaluate((isDark) => {
        document.body.classList.toggle('dark-mode', isDark);
      }, theme === 'dark');

      for (const tab of tabs) {
        const switched = await page.evaluate((t) => {
          const btn = document.querySelector(`[data-tab="${t}"]`);
          if (!btn) return false;
          btn.click();
          window.scrollTo(0, 0);
          return true;
        }, tab);
        if (!switched) { errors.push(`${theme}/${tab}: no tab button found`); continue; }
        await page.waitForTimeout(300);
        const check = await page.evaluate((t) => {
          const text = document.body.innerText || '';
          const active = document.querySelector(`.tab-btn.active[data-tab="${t}"]`);
          // <html> uses overflow-x: clip, so scrollWidth never grows. Find elements that really stick out instead,
          // ignoring anything inside a sideways-scrolling container (tables, chip rows) or fixed to the screen.
          const vw = window.innerWidth;
          const scrolls = (el) => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { const ox = getComputedStyle(p).overflowX; if (ox === 'auto' || ox === 'scroll' || ox === 'hidden' || ox === 'clip') return true; } return false; };
          const wide = [...document.querySelectorAll('#app-main *')].filter((el) => {
            const r = el.getBoundingClientRect();
            if (r.width === 0 || r.right <= vw + 2) return false;
            if (getComputedStyle(el).position === 'fixed') return false;
            return !scrolls(el);
          }).slice(0, 3).map((el) => `${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''} (right edge ${Math.round(el.getBoundingClientRect().right)}px)`);
          return { hasFallback: text.includes('This screen could not load.'), isActive: !!active, wide };
        }, tab);
        await page.screenshot({ path: path.join(OUT, `${theme}-${tab}.png`), fullPage: false });
        shots++;
        if (!check.isActive) errors.push(`${theme}/${tab}: tab did not become active`);
        if (check.hasFallback) errors.push(`${theme}/${tab}: hit emergency fallback banner`);
        if (check.wide.length) errors.push(`${theme}/${tab}: content wider than 360px: ${check.wide.join(', ')}`);
      }
    }
    console.log(`captured ${shots} screenshots`);
  } finally {
    await browser.close();
    srv.close();
  }

  if (errors.length) {
    console.error('VISUAL SMOKE FAILED:\n' + errors.join('\n'));
    process.exit(1);
  }
  console.log('VISUAL SMOKE PASSED: 12 mobile 360px screenshots (6 tabs, light & dark) verified with 0 errors and 0 overflow');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
