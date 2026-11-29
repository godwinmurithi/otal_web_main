// Interaction tests (R04, R05, D04, H06, P04, D05 tabs, W2 case pages). Exit 1 on any failure.
//   node interactions.mjs                 (chromium headless shell from the shared cache)
//   BROWSER=firefox node interactions.mjs (firefox/webkit from PLAYWRIGHT_BROWSERS_PATH, default /root/.cache/ms-playwright-corp)
// Never run `playwright install` into the shared ~/.cache/ms-playwright from these tests: it deletes other versions' browsers.
import os from 'node:os'; import fs from 'node:fs'; import path from 'node:path';
import { start } from './serve.mjs';

const ENGINE = process.env.BROWSER || 'chromium';
if (!['chromium', 'firefox', 'webkit'].includes(ENGINE)) { console.error('BROWSER must be chromium, firefox or webkit'); process.exit(2); }
if (ENGINE !== 'chromium') process.env.PLAYWRIGHT_BROWSERS_PATH ||= '/root/.cache/ms-playwright-corp';
const pw = await import('playwright-core');
let launchOpts = {};
if (ENGINE === 'chromium') {
  const cache = path.join(os.homedir(), '.cache/ms-playwright');
  const exe = process.env.CHROME || fs.readdirSync(cache).sort().reverse().map(d => path.join(cache, d, 'chrome-headless-shell-linux64/chrome-headless-shell')).find(fs.existsSync);
  launchOpts = { executablePath: exe };
}
const srv = await start(0); const BASE = `http://127.0.0.1:${srv.address().port}${process.env.BASE || '/company/'}`;
const browser = await pw[ENGINE].launch(launchOpts);
console.log(`engine ${ENGINE} ${browser.version()}`);
const results = [];
async function test(name, vp, fn) {
  const ctx = await browser.newContext({ viewport: vp || { width: 1440, height: 900 } }); const pg = await ctx.newPage(); const errs = [];
  pg.on('pageerror', e => errs.push(e.message));
  try { await fn(pg); if (errs.length) throw new Error('JS error: ' + errs.join(' | ')); results.push([name, 'pass']); }
  catch (e) { results.push([name, 'FAIL: ' + e.message.split('\n')[0]]); }
  await ctx.close();
}
const ok = (c, m) => { if (!c) throw new Error(m); };
const active = pg => pg.evaluate(() => (document.activeElement.id || '') + '|' + (document.activeElement.getAttribute('aria-controls') || document.activeElement.getAttribute('data-search') !== null && 'search' || document.activeElement.tagName));

await test('R05 search: focus, live count, empty state, trap, Escape returns focus', null, async pg => {
  await pg.goto(BASE, { waitUntil: 'networkidle' });
  await pg.click('[data-search]');
  ok(await pg.evaluate(() => document.activeElement.id === 'q'), 'focus not in search input');
  await pg.keyboard.type('survey'); await pg.waitForFunction(() => /result/.test(document.querySelector('.search-count').textContent));
  const n = await pg.$$eval('.search-results li', l => l.length); ok(n > 0, 'no results for survey');
  await pg.fill('#q', 'zzqxv'); await pg.waitForFunction(() => /No pages match/.test(document.querySelector('.search-count').textContent));
  for (let i = 0; i < 6; i++) await pg.keyboard.press('Tab');
  ok(await pg.evaluate(() => !!document.activeElement.closest('.search-panel')), 'focus escaped the dialog');
  await pg.keyboard.press('Escape');
  ok(await pg.evaluate(() => document.querySelector('.search-panel').hidden), 'dialog not hidden after Escape');
  ok(await pg.evaluate(() => document.activeElement.hasAttribute('data-search')), 'focus not returned to search button');
});

await test('D04 mega menu: opens by click, Escape closes and returns focus, current section marked', null, async pg => {
  await pg.goto(BASE + 'surveying.html', { waitUntil: 'networkidle' });
  const btn = pg.locator('.nav-top', { hasText: 'Solutions' });
  ok(await btn.getAttribute('data-current') === 'true', 'Solutions not marked current on a solution page');
  await btn.click(); ok(await btn.getAttribute('aria-expanded') === 'true', 'menu did not open');
  ok(await pg.locator('#mega0 a[aria-current=page]').count() === 1, 'current page not marked in menu');
  await pg.keyboard.press('Escape'); ok(await btn.getAttribute('aria-expanded') === 'false', 'Escape did not close');
  ok(await pg.evaluate(() => document.activeElement.textContent.trim() === 'Solutions'), 'focus not returned to menu button');
  await btn.click(); await pg.mouse.click(5, 600); ok(await btn.getAttribute('aria-expanded') === 'false', 'outside click did not close');
});

await test('D04 mobile drawer: opens, locks scroll, Escape closes', { width: 390, height: 844 }, async pg => {
  await pg.goto(BASE, { waitUntil: 'networkidle' });
  await pg.click('.menu-toggle');
  ok(await pg.evaluate(() => document.getElementById('main-nav').classList.contains('open') && document.body.classList.contains('no-scroll')), 'drawer not open or scroll not locked');
  await pg.keyboard.press('Escape');
  ok(await pg.evaluate(() => !document.getElementById('main-nav').classList.contains('open') && !document.body.classList.contains('no-scroll')), 'drawer not closed');
  ok(await pg.evaluate(() => document.activeElement.classList.contains('menu-toggle')), 'focus not returned to toggle');
  const ov = await pg.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(ov <= 1, 'horizontal overflow ' + ov);
});

await test('H06 technology tabs: arrow keys move selection, one panel visible, no autoplay', null, async pg => {
  await pg.goto(BASE, { waitUntil: 'networkidle' });
  await pg.focus('#t-orionai'); await pg.keyboard.press('ArrowRight');
  ok(await pg.getAttribute('#t-map-studio', 'aria-selected') === 'true', 'ArrowRight did not select Map Studio');
  ok(await pg.evaluate(() => document.activeElement.id === 't-map-studio'), 'focus did not move');
  ok(await pg.$$eval('.tech-panel:not([hidden])', p => p.length) === 1, 'not exactly one visible panel');
  await pg.keyboard.press('ArrowLeft'); await pg.keyboard.press('ArrowLeft');
  ok(await pg.getAttribute('#t-data-hub', 'aria-selected') === 'true', 'ArrowLeft did not wrap to last tab');
  await pg.waitForTimeout(3000); ok(await pg.getAttribute('#t-data-hub', 'aria-selected') === 'true', 'tabs changed by themselves');
});

await test('R04 contact prefill: allowlisted value selects, malformed and unknown values are ignored', null, async pg => {
  await pg.goto(BASE + 'contact.html?type=proposal&msg=Hello', { waitUntil: 'networkidle' });
  ok(await pg.isChecked('input[data-k=proposal]'), 'proposal not preselected');
  ok(await pg.inputValue('textarea[name=message]') === 'Hello', 'message not prefilled');
  await pg.goto(BASE + 'contact.html?type=%22%5D%2Cbody%5Bx%3D%22&msg=%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E', { waitUntil: 'networkidle' });
  ok(await pg.isChecked('input[data-k=project]'), 'default type lost on malformed value');
  ok(await pg.$$eval('img[src=x]', i => i.length) === 0, 'message was injected as HTML');
  await pg.goto(BASE + 'contact.html?type=%E0%A4%A', { waitUntil: 'networkidle' });
});

await test('P04 portfolio filters: URL state, count, AND across groups, empty state, clear all', null, async pg => {
  await pg.goto(BASE + 'portfolio.html?cap=surveying', { waitUntil: 'networkidle' });
  const visible = () => pg.$$eval('[data-pf-grid] > a:not([hidden])', a => a.length);
  const n1 = await visible(); const label = await pg.textContent('.pf-count');
  ok(n1 > 0 && label.startsWith(String(n1)), `count "${label}" does not match ${n1} visible cards`);
  await pg.check('input[name=sector][value=health]');
  ok(/sector=health/.test(pg.url()), 'sector not written to URL');
  ok(await visible() === 0 && await pg.isVisible('.pf-empty'), 'surveying AND health should be empty with empty state');
  await pg.click('[data-pf-clear]');
  ok(await visible() === await pg.$$eval('[data-pf-grid] > a', a => a.length), 'clear all did not restore every project');
  ok(!/\?/.test(pg.url()), 'query not cleared');
  await pg.goto(BASE + 'portfolio.html?cap=%3Cscript%3E,nonsense', { waitUntil: 'networkidle' });
  ok(await visible() === await pg.$$eval('[data-pf-grid] > a', a => a.length), 'unknown filter values should be ignored');
});

await test('R04 rails: arrows scroll only their own rail; arrows hidden when the rail fits', null, async pg => {
  await pg.goto(BASE + 'surveying.html', { waitUntil: 'networkidle' });
  const sec = pg.locator('section.work').first();
  const all0 = await pg.$$eval('.rail', r => r.map(x => x.scrollLeft));
  ok(await sec.locator('.rail').evaluate(r => r.scrollLeft) === 0, 'rail does not start at its first card');
  ok(await sec.locator('[data-scroll="-1"]').getAttribute('aria-disabled') === 'true', 'Previous should be aria-disabled at the start');
  await sec.locator('[data-scroll="1"]').click(); await pg.waitForTimeout(900);
  const own = await sec.locator('.rail').evaluate(r => r.scrollLeft); ok(own > 100, 'Next did not scroll its own rail: ' + own);
  const all1 = await pg.$$eval('.rail', r => r.map(x => x.scrollLeft));
  ok(all1.filter((l, k) => l !== all0[k]).length === 1, 'expected exactly one rail to move: ' + JSON.stringify([all0, all1]));
  ok(await sec.locator('[data-scroll="-1"]').getAttribute('aria-disabled') === 'false', 'Previous still disabled after scrolling');
  await pg.goto(BASE + 'technology.html', { waitUntil: 'networkidle' });
  ok(await pg.$$eval('section.work [data-scroll]', b => b.every(x => x.hidden)), 'arrows shown on a rail that does not overflow');
});

await test('D05 style guide tabs: arrow keys, Home/End, one panel visible, scoped to its tablist', null, async pg => {
  await pg.goto(BASE + 'styleguide.html', { waitUntil: 'networkidle' });
  const sel = () => pg.$$eval('#sgt-1, #sgt-2, #sgt-3', b => b.map(x => x.getAttribute('aria-selected')).join());
  const panels = () => pg.$$eval('#sgp-1, #sgp-2, #sgp-3', p => p.filter(x => !x.hidden && getComputedStyle(x).display !== 'none').map(x => x.id).join());
  const techBefore = await pg.$$eval('[role=tab][aria-selected=true]', b => b.length);
  await pg.focus('#sgt-1'); await pg.keyboard.press('ArrowRight');
  ok(await sel() === 'false,true,false', 'ArrowRight did not select tab 2: ' + await sel());
  ok(await pg.evaluate(() => document.activeElement.id === 'sgt-2'), 'focus did not move to tab 2');
  ok(await panels() === 'sgp-2', 'expected only panel 2 visible, got ' + await panels());
  ok(await pg.getAttribute('#sgt-2', 'tabindex') !== '-1' && await pg.getAttribute('#sgt-1', 'tabindex') === '-1', 'roving tabindex not updated');
  await pg.keyboard.press('ArrowLeft'); await pg.keyboard.press('ArrowLeft');
  ok(await sel() === 'false,false,true' && await panels() === 'sgp-3', 'ArrowLeft did not wrap to the last tab');
  await pg.keyboard.press('Home'); ok(await sel() === 'true,false,false', 'Home did not select the first tab');
  await pg.keyboard.press('End'); ok(await sel() === 'false,false,true', 'End did not select the last tab');
  ok(await pg.$$eval('[role=tab][aria-selected=true]', b => b.length) === techBefore, 'another tablist on the page changed selection');
});

await test('W2 case pages: full write-up renders; unwritten case shows "Case write-up to come" in preview', null, async pg => {
  await pg.goto(BASE + 'projects/health-network-facility-reporting.html', { waitUntil: 'networkidle' });
  const h2 = await pg.$$eval('main h2', h => h.map(x => x.textContent.trim()));
  for (const want of ['The challenge', 'Our approach', 'Deliverables', 'Results'])
    ok(h2.includes(want), `section "${want}" missing on health-network-facility-reporting`);
  ok(!h2.includes('Case write-up to come'), 'written case still shows the placeholder');
  for (const want of ['The challenge', 'Our approach']) {
    const body = await pg.evaluate(t => { const h = [...document.querySelectorAll('main h2')].find(x => x.textContent.trim() === t); const n = h && (h.nextElementSibling || h.parentElement.nextElementSibling); return n ? n.textContent.trim().length : 0; }, want);
    ok(body > 20, `section "${want}" has no body text`);
  }
  await pg.goto(BASE + 'projects/industrial-park-lidar.html', { waitUntil: 'networkidle' });
  const h2b = await pg.$$eval('main h2', h => h.map(x => x.textContent.trim()));
  ok(h2b.includes('Case write-up to come'), 'industrial-park-lidar should show "Case write-up to come" in preview');
  ok(!h2b.includes('The challenge') && !h2b.includes('Results'), 'unwritten case renders empty challenge/results sections');
});

await browser.close(); srv.close();
for (const [n, r] of results) console.log((r === 'pass' ? 'PASS ' : 'FAIL ') + n + (r === 'pass' ? '' : '\n     ' + r));
const failed = results.filter(r => r[1] !== 'pass').length;
console.log(`${ENGINE}: ${results.length - failed}/${results.length} passed`);
process.exit(failed ? 1 : 0);
