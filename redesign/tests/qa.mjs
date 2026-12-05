// Release QA (spec R07, 03 §3): every page at each viewport. Fails (exit 1) on any release-blocking defect:
// uncaught JS errors, 4xx/5xx same-origin assets, horizontal overflow, broken internal links,
// missing/duplicate title, description or H1, axe-core serious/critical violations.
//
//   node qa.mjs                         # builds nothing; serves ../dist locally on BASE
//   ORIGIN=https://orionterrametrics.com BASE=/company/ node qa.mjs   # against a deployed preview
//
// Env: ORIGIN (default: local server), BASE (/company/), DIST (../dist), VIEWPORTS ("1440x900,390x844"),
//      REPORT_DIR (../reports/qa), CHROME (browser executable; default: Playwright's cached headless shell),
//      BROWSER (chromium|firefox|webkit, default chromium),
//      SHOT_PAGES (comma list of routes to screenshot; default: one of each page type), AXE (1 = run axe, default 1).
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { start } from './serve.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const BASE = process.env.BASE || '/company/';
const DIST = path.resolve(here, process.env.DIST || '../dist');
const REPORT_DIR = path.resolve(here, process.env.REPORT_DIR || '../reports/qa');
const SHOTS = path.join(REPORT_DIR, 'shots');
const VIEWPORTS = (process.env.VIEWPORTS || '1440x900,390x844').split(',').map(v => v.split('x').map(Number));
const AXE = process.env.AXE !== '0';
fs.mkdirSync(SHOTS, { recursive: true });

function findChrome() {
  if (process.env.CHROME) return process.env.CHROME;
  const cache = path.join(os.homedir(), '.cache/ms-playwright');
  for (const d of fs.existsSync(cache) ? fs.readdirSync(cache).sort().reverse() : []) {
    for (const rel of ['chrome-headless-shell-linux64/chrome-headless-shell', 'chrome-linux/chrome', 'chrome-linux64/chrome']) {
      const p = path.join(cache, d, rel); if (fs.existsSync(p)) return p;
    }
  }
  return undefined; // let Playwright decide
}

let server, ORIGIN = process.env.ORIGIN;
if (!ORIGIN) { server = await start(0); ORIGIN = `http://127.0.0.1:${server.address().port}`; }
const index = JSON.parse(fs.readFileSync(path.join(DIST, 'search-index.json')));
const pages = index.map(p => p.u);
const defaultShots = ['', 'solutions.html', 'surveying.html', 'industries.html', 'health.html', 'portfolio.html', 'technology.html', 'careers.html', 'contact.html', 'about.html', 'blog/', 'privacy.html'];
const shotPages = new Set(process.env.SHOT_PAGES ? process.env.SHOT_PAGES.split(',') : defaultShots);
const axeSrc = AXE ? fs.readFileSync(path.join(here, 'node_modules/axe-core/axe.min.js'), 'utf8') : '';

// Engine (2026-12-03): BROWSER=chromium|firefox|webkit, same convention as interactions.mjs/keyboard.mjs.
// Firefox/WebKit come from PLAYWRIGHT_BROWSERS_PATH (default /root/.cache/ms-playwright-corp).
const ENGINE = process.env.BROWSER || 'chromium';
if (!['chromium', 'firefox', 'webkit'].includes(ENGINE)) { console.error('BROWSER must be chromium, firefox or webkit'); process.exit(2); }
if (ENGINE !== 'chromium') process.env.PLAYWRIGHT_BROWSERS_PATH ||= '/root/.cache/ms-playwright-corp';
const pw = await import('playwright-core');
const browser = await pw[ENGINE].launch(ENGINE === 'chromium' ? { executablePath: findChrome() } : {});
console.log(`engine ${ENGINE} ${browser.version()}`);
const problems = []; const results = []; const links = new Set(); const meta = { title: new Map(), desc: new Map() };
const add = (sev, where, msg) => problems.push({ sev, where, msg });

for (const [vw, vh] of VIEWPORTS) {
  const tag = `${vw}`;
  const ctx = await browser.newContext({ viewport: { width: vw, height: vh } });
  for (const p of pages) {
    const pg = await ctx.newPage(); const errs = [];
    pg.on('pageerror', e => errs.push('JS error: ' + e.message));
    pg.on('response', r => { if (r.status() >= 400 && r.url().startsWith(ORIGIN + BASE)) errs.push(`HTTP ${r.status()} ${r.url()}`); });
    const resp = await pg.goto(ORIGIN + BASE + p, { waitUntil: 'networkidle' });
    if (!resp || resp.status() !== 200) errs.push(`page status ${resp && resp.status()}`);
    // N03 budgets, measured at initial load (before lazy images are forced): transfer 1.5 MB, JS 100 KB, CSS 60 KB.
    const initial = await pg.evaluate(() => { const r = performance.getEntriesByType('resource'); const sum = f => r.filter(f).reduce((s, x) => s + (x.transferSize || x.encodedBodySize || 0), 0);
      return { total: sum(() => true) + (performance.getEntriesByType('navigation')[0]?.transferSize || 0), js: sum(x => x.initiatorType === 'script' || /\.js(\?|$)/.test(x.name)), css: sum(x => /\.css(\?|$)/.test(x.name)) }; });
    await pg.evaluate(() => document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager'));
    await pg.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 700) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } scrollTo(0, 0); });
    await pg.waitForLoadState('networkidle');
    const info = await pg.evaluate(() => ({
      overflow: document.documentElement.scrollWidth - innerWidth,
      title: document.title, desc: document.querySelector('meta[name=description]')?.content || '',
      h1: document.querySelectorAll('h1').length,
      deadLinks: [...document.querySelectorAll('a')].filter(a => !a.getAttribute('href') || a.getAttribute('href') === '#').length,
      bytes: performance.getEntriesByType('resource').reduce((s, r) => s + (r.transferSize || 0), 0) + (performance.getEntriesByType('navigation')[0]?.transferSize || 0),
    }));
    const where = `${tag} /${p}`;
    if (info.overflow > 1) add('blocker', where, `horizontal overflow ${info.overflow}px`);
    if (vw < 600) {
      if (initial.total > 1.5e6) add('blocker', where, `initial mobile transfer ${(initial.total / 1e6).toFixed(2)} MB > 1.5 MB budget`);
      if (initial.js > 100e3) add('blocker', where, `initial JS ${(initial.js / 1e3).toFixed(0)} KB > 100 KB budget`);
      if (initial.css > 60e3) add('blocker', where, `initial CSS ${(initial.css / 1e3).toFixed(0)} KB > 60 KB budget`);
    }
    errs.forEach(e => add('blocker', where, e));
    if (info.h1 !== 1) add('blocker', where, `${info.h1} h1 elements (expected 1)`);
    if (info.deadLinks) add('blocker', where, `${info.deadLinks} links without a real href`);
    if (tag === String(VIEWPORTS[0][0])) {
      if (!info.title || !info.desc) add('blocker', where, 'missing title or description');
      meta.title.set(info.title, [...(meta.title.get(info.title) || []), p]);
      meta.desc.set(info.desc, [...(meta.desc.get(info.desc) || []), p]);
      (await pg.$$eval('a[href]', as => as.map(a => a.href))).forEach(h => links.add(h));
    }
    let axe = [];
    if (AXE && tag === String(VIEWPORTS[0][0])) {
      await pg.addScriptTag({ content: axeSrc });
      axe = await pg.evaluate(async () => (await window.axe.run({ exclude: [['.pending-flag'], ['.preview-flag']] }, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length, help: v.help, target: v.nodes[0]?.target?.join(' ') })));
      axe.filter(v => v.impact === 'serious' || v.impact === 'critical').forEach(v => add('blocker', where, `axe ${v.impact} ${v.id} x${v.n}: ${v.help} (${v.target})`));
      axe.filter(v => v.impact !== 'serious' && v.impact !== 'critical').forEach(v => add('warning', where, `axe ${v.impact} ${v.id} x${v.n}: ${v.help}`));
    }
    if (shotPages.has(p)) {
      const name = `${tag}-${(p || 'index').replace(/\W+/g, '_')}`;
      await pg.screenshot({ path: `${SHOTS}/${name}-full.png`, fullPage: true });
      await pg.screenshot({ path: `${SHOTS}/${name}-first.png` });
    }
    results.push({ viewport: tag, page: p, ...info, initial, axe });
    await pg.close();
  }
  await ctx.close();
}
for (const [k, ps] of meta.title) if (ps.length > 1) add('blocker', ps.join(', '), `duplicate title "${k}"`);
for (const [k, ps] of meta.desc) if (ps.length > 1) add('blocker', ps.join(', '), `duplicate description "${k.slice(0, 60)}…"`);

const checked = new Set();
for (const h of links) {
  const url = h.split('#')[0].split('?')[0];
  if (!url.startsWith(ORIGIN + BASE) || checked.has(url)) continue; checked.add(url);
  const r = await fetch(url); if (r.status >= 400) add('blocker', url, `broken internal link (HTTP ${r.status})`);
}
await browser.close();
if (server) server.close();

const blockers = problems.filter(p => p.sev === 'blocker');
const report = { when: new Date().toISOString(), origin: ORIGIN, base: BASE, viewports: VIEWPORTS, pages: pages.length, internalLinks: checked.size, blockers: blockers.length, warnings: problems.length - blockers.length, problems, results };
fs.writeFileSync(path.join(REPORT_DIR, 'qa-report.json'), JSON.stringify(report, null, 1));
console.log(`pages ${pages.length} x ${VIEWPORTS.length} viewports, internal links ${checked.size}, blockers ${blockers.length}, warnings ${problems.length - blockers.length}`);
const summary = {}; blockers.forEach(b => { const k = b.msg.replace(/\(.*\)|x\d+|\d+px|https?:\S+/g, '').trim().slice(0, 90); summary[k] = (summary[k] || 0) + 1; });
Object.entries(summary).sort((a, b) => b[1] - a[1]).forEach(([k, n]) => console.log(`  ${String(n).padStart(4)}  ${k}`));
console.log(`report: ${path.join(REPORT_DIR, 'qa-report.json')}  screenshots: ${SHOTS}`);
process.exit(blockers.length ? 1 : 0);
