// Visual regression for the corporate site (spec 03 §3 "visual regression baselines").
//   node visual.mjs            compare the current dist/ against tests/visual/baseline/  (exit 1 on a regression)
//   UPDATE=1 node visual.mjs   (re)write the baselines from the current dist/  (only after a reviewed, intended change)
// Env: BROWSER=chromium|firefox|webkit (default chromium; baselines are per browser), PAGES=comma routes,
//      THRESHOLD=0.005 (share of changed pixels allowed per shot), DELTA=40 (per-channel difference that counts as changed),
//      REPORT_DIR=../reports/visual (diff images + visual-report.json).
// Shots are the first screen (not the full page) at 1440x900 and 390x844, so the baselines stay small enough for git.
// The pixel comparison runs inside the browser (canvas getImageData), so no image library is needed.
import { chromium, firefox, webkit } from 'playwright-core';
import os from 'node:os'; import fs from 'node:fs'; import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { start } from './serve.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const ENGINE = process.env.BROWSER || 'chromium';
const UPDATE = process.env.UPDATE === '1';
const THRESHOLD = +(process.env.THRESHOLD || 0.005);
const DELTA = +(process.env.DELTA || 40);
const BASE_DIR = path.join(here, 'visual/baseline', ENGINE);
const REPORT_DIR = path.resolve(here, process.env.REPORT_DIR || '../reports/visual');
const PAGES = process.env.PAGES ? process.env.PAGES.split(',') :
  ['', 'solutions.html', 'surveying.html', 'industries.html', 'health.html', 'portfolio.html', 'technology.html',
   'careers.html', 'contact.html', 'about.html', 'blog/', 'blog/cloud-based-gis-solutions/', 'privacy.html', 'no-such-page.html'];
const VIEWPORTS = [{ name: 'desktop', width: 1440, height: 900 }, { name: 'mobile', width: 390, height: 844 }];

const cache = path.join(os.homedir(), '.cache/ms-playwright');
const chromeExe = process.env.CHROME || (fs.existsSync(cache) ? fs.readdirSync(cache).sort().reverse()
  .map(d => path.join(cache, d, 'chrome-headless-shell-linux64/chrome-headless-shell')).find(fs.existsSync) : undefined);
const launch = { chromium: () => chromium.launch({ executablePath: chromeExe }), firefox: () => firefox.launch(), webkit: () => webkit.launch() }[ENGINE];
if (!launch) { console.error(`unknown BROWSER ${ENGINE}`); process.exit(2); }

const slug = r => (r.replace(/\/$/, '').replace(/[^a-z0-9]+/gi, '-') || 'home');
fs.mkdirSync(BASE_DIR, { recursive: true }); fs.mkdirSync(REPORT_DIR, { recursive: true });

const srv = await start(0); const base = `http://127.0.0.1:${srv.address().port}${process.env.BASE || '/company/'}`;
const browser = await launch();
const results = []; let failed = 0;

async function capture(route, vp) {
  const ctx = await browser.newContext({ viewport: { width: vp.width, height: vp.height }, reducedMotion: 'reduce', deviceScaleFactor: 1 });
  const pg = await ctx.newPage();
  await pg.goto(base + route, { waitUntil: 'networkidle' });
  await pg.addStyleTag({ content: '*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}' });
  await pg.evaluate(async () => {
    document.querySelectorAll('img[loading=lazy]').forEach(i => { i.loading = 'eager'; });
    await document.fonts.ready;
    await Promise.all([...document.images].map(i => i.complete ? null : new Promise(r => { i.onload = i.onerror = r; })));
  });
  await pg.waitForTimeout(250);
  const png = await pg.screenshot();
  await ctx.close();
  return png;
}

// Compare two PNGs in a blank page: returns { changed, total, sizeMismatch, diffPng (base64) }.
const cmpCtx = await browser.newContext(); const cmp = await cmpCtx.newPage();
async function compare(a, b) {
  return cmp.evaluate(async ({ a, b, delta }) => {
    const load = src => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = 'data:image/png;base64,' + src; });
    const [ia, ib] = await Promise.all([load(a), load(b)]);
    if (ia.width !== ib.width || ia.height !== ib.height) return { sizeMismatch: `${ia.width}x${ia.height} vs ${ib.width}x${ib.height}`, changed: 1, total: 1 };
    const w = ia.width, h = ia.height;
    const px = img => { const c = new OffscreenCanvas(w, h); const x = c.getContext('2d'); x.drawImage(img, 0, 0); return x.getImageData(0, 0, w, h).data; };
    const da = px(ia), db = px(ib);
    const out = new OffscreenCanvas(w, h); const ox = out.getContext('2d'); const od = ox.createImageData(w, h);
    let changed = 0;
    for (let i = 0; i < da.length; i += 4) {
      const d = Math.max(Math.abs(da[i] - db[i]), Math.abs(da[i + 1] - db[i + 1]), Math.abs(da[i + 2] - db[i + 2]));
      if (d > delta) { changed++; od.data[i] = 255; od.data[i + 1] = 0; od.data[i + 2] = 64; od.data[i + 3] = 255; }
      else { const g = (da[i] + da[i + 1] + da[i + 2]) / 3; od.data[i] = od.data[i + 1] = od.data[i + 2] = 255 - (255 - g) * 0.25; od.data[i + 3] = 255; }
    }
    ox.putImageData(od, 0, 0);
    const blob = await out.convertToBlob({ type: 'image/png' });
    const buf = new Uint8Array(await blob.arrayBuffer()); let s = ''; for (const c of buf) s += String.fromCharCode(c);
    return { changed, total: w * h, diffPng: btoa(s) };
  }, { a: a.toString('base64'), b: b.toString('base64'), delta: DELTA });
}

for (const route of PAGES) {
  for (const vp of VIEWPORTS) {
    const name = `${slug(route)}-${vp.name}`;
    const file = path.join(BASE_DIR, `${name}.png`);
    const png = await capture(route, vp);
    if (UPDATE || !fs.existsSync(file)) {
      fs.writeFileSync(file, png);
      results.push({ name, route, status: UPDATE ? 'baseline-written' : 'baseline-missing-written' });
      console.log(`BASELINE ${name}`);
      continue;
    }
    const r = await compare(fs.readFileSync(file), png);
    const share = r.changed / r.total;
    const ok = !r.sizeMismatch && share <= THRESHOLD;
    if (!ok) {
      failed++;
      fs.writeFileSync(path.join(REPORT_DIR, `${name}-current.png`), png);
      if (r.diffPng) fs.writeFileSync(path.join(REPORT_DIR, `${name}-diff.png`), Buffer.from(r.diffPng, 'base64'));
    }
    results.push({ name, route, status: ok ? 'pass' : 'FAIL', changedShare: +share.toFixed(5), sizeMismatch: r.sizeMismatch });
    console.log(`${ok ? 'PASS' : 'FAIL'} ${name} ${r.sizeMismatch ? 'size ' + r.sizeMismatch : (share * 100).toFixed(3) + '% changed'}`);
  }
}
await browser.close(); srv.close();
fs.writeFileSync(path.join(REPORT_DIR, `visual-report-${ENGINE}.json`), JSON.stringify({ engine: ENGINE, threshold: THRESHOLD, delta: DELTA, release: fs.readFileSync(path.resolve(here, process.env.DIST || '../dist', 'RELEASE'), 'utf8').trim(), results }, null, 1));
console.log(`${results.length} shots, ${failed} regression(s)${failed ? ` — see ${REPORT_DIR}` : ''}`);
process.exit(failed ? 1 : 0);
