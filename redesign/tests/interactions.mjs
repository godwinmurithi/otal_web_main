// Interaction tests (R04, R05, D04, H06, P04). Exit 1 on any failure.  node interactions.mjs
import { chromium } from 'playwright-core';
import os from 'node:os'; import fs from 'node:fs'; import path from 'node:path';
import { start } from './serve.mjs';

const cache = path.join(os.homedir(), '.cache/ms-playwright');
const exe = process.env.CHROME || fs.readdirSync(cache).sort().reverse().map(d => path.join(cache, d, 'chrome-headless-shell-linux64/chrome-headless-shell')).find(fs.existsSync);
const srv = await start(0); const BASE = `http://127.0.0.1:${srv.address().port}${process.env.BASE || '/company/'}`;
const browser = await chromium.launch({ executablePath: exe });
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

await test('R04 rails: arrows scroll only their own rail', null, async pg => {
  await pg.goto(BASE + 'technology.html', { waitUntil: 'networkidle' });
  const rails = await pg.$$('.rail'); ok(rails.length >= 2, 'need two rails on the technology page');
  const sec = pg.locator('section:has([data-scroll])').first();
  await sec.locator('[data-scroll="1"]').click(); await pg.waitForTimeout(400);
  const lefts = await pg.$$eval('.rail', r => r.map(x => x.scrollLeft));
  ok(lefts.filter(l => l > 0).length === 1, 'expected exactly one rail to scroll, got ' + JSON.stringify(lefts));
});

await browser.close(); srv.close();
for (const [n, r] of results) console.log((r === 'pass' ? 'PASS ' : 'FAIL ') + n + (r === 'pass' ? '' : '\n     ' + r));
const failed = results.filter(r => r[1] !== 'pass').length;
console.log(`${results.length - failed}/${results.length} passed`);
process.exit(failed ? 1 : 0);
