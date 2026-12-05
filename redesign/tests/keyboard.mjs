// Automated keyboard checks (keyboard only, real key events). NOT a screen-reader pass: that stays a human check.
//   node keyboard.mjs              (chromium)      BROWSER=firefox|webkit node keyboard.mjs
// Widths: 1440 (desktop mega menu), 1180 and 1024 (drawer breakpoint is max-width:1180px). Exit 1 on any failure.
import os from 'node:os'; import fs from 'node:fs'; import path from 'node:path';
import { start } from './serve.mjs';

const ENGINE = process.env.BROWSER || 'chromium';
if (ENGINE !== 'chromium') process.env.PLAYWRIGHT_BROWSERS_PATH ||= '/root/.cache/ms-playwright-corp';
const pw = await import('playwright-core');
let launchOpts = {};
if (ENGINE === 'chromium') {
  const cache = path.join(os.homedir(), '.cache/ms-playwright');
  launchOpts = { executablePath: process.env.CHROME || fs.readdirSync(cache).sort().reverse().map(d => path.join(cache, d, 'chrome-headless-shell-linux64/chrome-headless-shell')).find(fs.existsSync) };
}
const srv = await start(0); const BASE = `http://127.0.0.1:${srv.address().port}${process.env.BASE || '/company/'}`;
const browser = await pw[ENGINE].launch(launchOpts);
console.log(`engine ${ENGINE} ${browser.version()}`);
const WIDTHS = (process.env.WIDTHS || '1440,1180,1024').split(',').map(Number);
const results = []; const notes = [];
const ok = (c, m) => { if (!c) throw new Error(m); };
const TAB = 'Tab';

// Description of the focused element plus whether it shows a visible focus indicator.
const focused = pg => pg.evaluate(() => {
  const a = document.activeElement; if (!a || a === document.body) return { d: 'body', vis: true, ring: true };
  const cs = getComputedStyle(a); const r = a.getBoundingClientRect();
  const ring = (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2) || (cs.boxShadow && cs.boxShadow !== 'none');
  const vis = r.width > 0 && r.height > 0 && cs.visibility !== 'hidden';
  const d = (a.id ? '#' + a.id : '') + '<' + a.tagName.toLowerCase() + '>' + (a.getAttribute('aria-label') || (a.textContent || '').trim() || (a.querySelector('img[alt]') || {}).alt || a.value || '').trim().replace(/\s+/g, ' ').slice(0, 40);
  return { d, vis, ring, inHeader: !!a.closest('.site-header, .utility'), inMain: !!a.closest('main'), inDrawer: !!a.closest('#main-nav') };
});
async function tabUntil(pg, pred, max = 80, key = TAB) {
  const seen = [];
  for (let i = 0; i < max; i++) { await pg.keyboard.press(key); const f = await focused(pg); seen.push(f); if (await pred(f)) return seen; }
  throw new Error('target not reached in ' + max + ' presses; last: ' + seen.slice(-3).map(f => f.d).join(' > '));
}
async function test(name, w, fn) {
  const ctx = await browser.newContext({ viewport: { width: w, height: 900 } }); const pg = await ctx.newPage(); const errs = [];
  pg.on('pageerror', e => errs.push(e.message));
  try { await fn(pg, w); if (errs.length) throw new Error('JS error: ' + errs.join(' | ')); results.push([`${name} @${w}`, 'pass']); }
  catch (e) { results.push([`${name} @${w}`, 'FAIL: ' + e.message.split('\n')[0]]); }
  await ctx.close();
}
const drawerMode = w => w <= 1180;

for (const w of WIDTHS) {
  await test('K1 skip link is first stop, visible on focus, moves focus to main', w, async pg => {
    await pg.goto(BASE, { waitUntil: 'networkidle' });
    await pg.keyboard.press(TAB);
    const f = await focused(pg); ok(/Skip to content/.test(f.d), 'first Tab stop is ' + f.d);
    ok(await pg.evaluate(() => document.activeElement.getBoundingClientRect().top >= 0), 'skip link not on screen when focused');
    await pg.keyboard.press('Enter');
    ok(await pg.waitForFunction(() => location.hash === '#main', null, { timeout: 2000 }).then(() => true, () => false), 'skip link did not target #main');
    await pg.keyboard.press(TAB); const n = await focused(pg);
    ok(n.inMain, 'Tab after skip link should land inside main, got ' + n.d);
  });

  await test('K2 header tab order follows visual order, every stop visible with a focus ring', w, async pg => {
    await pg.goto(BASE, { waitUntil: 'networkidle' });
    const stops = []; for (let i = 0; i < 30; i++) { await pg.keyboard.press(TAB); const f = await focused(pg); if (!f.inHeader && !/Skip/.test(f.d)) break; stops.push(f); }
    ok(stops.length >= 5, 'too few header stops: ' + stops.length);
    const bad = stops.filter(s => !s.vis || !s.ring); ok(!bad.length, 'stop without visible focus ring: ' + bad.map(b => b.d).join(', '));
    const labels = stops.map(s => s.d);
    const want = drawerMode(w) ? ['Skip', 'Careers', 'home', 'Search', 'Open menu'] : ['Skip', 'Careers', 'home', 'Solutions', 'Company', 'Search', 'Talk to an expert'];
    let at = -1; for (const k of want) { const j = labels.findIndex((l, i) => i > at && l.includes(k)); ok(j > at, `"${k}" missing or out of order in header: ${labels.join(' > ')}`); at = j; }
    if (drawerMode(w)) ok(!labels.some(l => /Solutions/.test(l)), 'hidden drawer items are in the tab order while the drawer is closed');
  });

  if (!drawerMode(w)) {
    await test('K3 mega menu by keyboard: Enter opens, Tab enters links, Escape closes to button, Tab out closes', w, async pg => {
      await pg.goto(BASE, { waitUntil: 'networkidle' });
      await tabUntil(pg, f => /Solutions/.test(f.d));
      await pg.keyboard.press('Enter'); ok(await pg.getAttribute('#main-nav .nav-top >> nth=0', 'aria-expanded') === 'true', 'Enter did not open Solutions');
      await pg.keyboard.press(TAB); const f = await focused(pg);
      ok(await pg.evaluate(() => !!document.activeElement.closest('#mega0')), 'Tab after opening did not enter the menu, got ' + f.d);
      ok(f.ring && f.vis, 'menu link has no visible focus ring');
      await pg.keyboard.press('Escape');
      ok(await pg.evaluate(() => document.activeElement.textContent.trim() === 'Solutions'), 'Escape did not return focus to Solutions');
      ok(await pg.getAttribute('#main-nav .nav-top >> nth=0', 'aria-expanded') === 'false', 'Escape did not close');
      await pg.keyboard.press('Space'); ok(await pg.getAttribute('#main-nav .nav-top >> nth=0', 'aria-expanded') === 'true', 'Space did not open');
      await tabUntil(pg, () => pg.evaluate(() => !document.activeElement.closest('#mega0')), 60);
      ok(await pg.getAttribute('#main-nav .nav-top >> nth=0', 'aria-expanded') === 'false', 'tabbing out of the menu left it open');
    });
  } else {
    await test('K3 drawer by keyboard: Enter opens, focus moves in, items reachable, sub-menu opens, Escape returns focus', w, async pg => {
      await pg.goto(BASE, { waitUntil: 'networkidle' });
      await tabUntil(pg, f => /Open menu/.test(f.d));
      await pg.keyboard.press('Enter');
      ok(await pg.evaluate(() => document.getElementById('main-nav').classList.contains('open')), 'Enter did not open the drawer');
      let f = await focused(pg); ok(f.inDrawer && /Solutions/.test(f.d), 'focus did not move into the drawer, got ' + f.d);
      await pg.keyboard.press('Enter'); await pg.keyboard.press(TAB); f = await focused(pg);
      ok(await pg.evaluate(() => !!document.activeElement.closest('#mega0')), 'sub-menu link not reachable after opening Solutions, got ' + f.d);
      ok(f.vis && f.ring, 'drawer link has no visible focus ring');
      const seen = await tabUntil(pg, f => /Talk to an expert/.test(f.d) && f.inDrawer, 120);
      ok(seen.every(s => s.vis), 'invisible element in drawer tab order: ' + seen.filter(s => !s.vis).map(s => s.d).join(', '));
      await pg.keyboard.press('Escape');
      ok(await pg.evaluate(() => !document.getElementById('main-nav').classList.contains('open')), 'Escape did not close the drawer');
      ok(/Open menu/.test((await focused(pg)).d), 'focus not returned to the menu toggle');
    });
  }

  await test('K4 search dialog by keyboard: Enter opens, focus in input, results reachable, trap, Escape returns', w, async pg => {
    await pg.goto(BASE, { waitUntil: 'networkidle' });
    await tabUntil(pg, f => /Search the site/.test(f.d));
    await pg.keyboard.press('Enter'); ok((await focused(pg)).d.startsWith('#q'), 'focus not in search input');
    await pg.keyboard.type('lidar'); await pg.waitForFunction(() => /result/.test(document.querySelector('.search-count').textContent));
    const inside = []; for (let i = 0; i < 20; i++) { await pg.keyboard.press(TAB); inside.push(await pg.evaluate(() => !!document.activeElement.closest('.search-panel'))); }
    ok(inside.every(Boolean), 'Tab escaped the search dialog');
    await pg.keyboard.press('Shift+Tab'); ok(await pg.evaluate(() => !!document.activeElement.closest('.search-panel')), 'Shift+Tab escaped the dialog');
    await pg.focus('#q'); await pg.keyboard.press(TAB); await pg.keyboard.press(TAB);
    ok(await pg.evaluate(() => !!document.activeElement.closest('.search-results a')), 'result link not reachable by Tab');
    await pg.keyboard.press('Escape'); ok(/Search the site/.test((await focused(pg)).d), 'Escape did not return focus to the search button');
  });

  await test('K5 contact form by keyboard: every field reachable with label, arrow keys pick type, empty submit focuses first invalid', w, async pg => {
    await pg.goto(BASE + 'contact.html', { waitUntil: 'networkidle' });
    await pg.focus('input[data-k=project]'); await pg.keyboard.press('ArrowDown');
    ok(await pg.isChecked('input[data-k=proposal]'), 'ArrowDown did not move the enquiry type');
    const fields = await pg.$$eval('form[data-enquiry] :is(input,select,textarea,button):not([type=hidden])', els => els.filter(e => e.tabIndex >= 0 && !e.closest('.hp') && !(e.type === 'radio' && !e.checked)).map(e => e.id || e.name || e.type));
    const reached = new Set(); await pg.focus('input[data-k=proposal]');
    for (let i = 0; i < fields.length + 3; i++) { await pg.keyboard.press(TAB); const id = await pg.evaluate(() => document.activeElement.closest('form[data-enquiry]') ? (document.activeElement.id || document.activeElement.name || document.activeElement.type) : null); if (id) reached.add(id); }
    const miss = fields.filter(f => !reached.has(f) && f !== 'type'); ok(!miss.length, 'fields not reachable by Tab: ' + miss.join(', '));
    ok(!reached.has('website'), 'honeypot field is in the tab order');
    const unlabelled = await pg.$$eval('form[data-enquiry] :is(input,select,textarea)', els => els.filter(e => !e.closest('.hp') && e.type !== 'radio' && !(e.labels && e.labels.length) && !e.getAttribute('aria-label')).map(e => e.id || e.name));
    ok(!unlabelled.length, 'fields without a label: ' + unlabelled.join(', '));
    await pg.focus('form[data-enquiry] button[type=submit]'); await pg.keyboard.press('Enter');
    ok((await focused(pg)).d.startsWith('#f-name'), 'empty submit did not focus the first invalid field, got ' + (await focused(pg)).d);
    ok(/highlighted/.test(await pg.textContent('form[data-enquiry] .form-status')), 'no error summary after empty submit');
  });

  await test('K6 portfolio filters by keyboard: Space toggles, URL updates, clear-all reachable', w, async pg => {
    await pg.goto(BASE + 'portfolio.html', { waitUntil: 'networkidle' });
    await pg.focus('input[name=cap]'); const f = await focused(pg); ok(f.vis, 'first filter checkbox not visible when focused');
    const val = await pg.evaluate(() => document.activeElement.value);
    await pg.keyboard.press('Space'); ok(await pg.evaluate(() => document.activeElement.checked), 'Space did not check the filter');
    ok(pg.url().includes('cap=' + val), 'filter not written to URL');
    const ring = await pg.evaluate(() => { const a = document.activeElement, l = a.closest('label') || a; const c = getComputedStyle(a), cl = getComputedStyle(l); return (c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) >= 2) || (cl.outlineStyle !== 'none' && parseFloat(cl.outlineWidth) >= 2) || cl.boxShadow !== 'none' || c.boxShadow !== 'none'; });
    ok(ring, 'focused filter checkbox (or its label) shows no focus ring');
    await tabUntil(pg, f => /Clear all/i.test(f.d), 80);
    await pg.keyboard.press('Enter'); ok(!/\?/.test(pg.url()), 'Clear all by Enter did not clear filters');
  });

  await test('K7 tabs by keyboard: Tab lands on the selected tab only, arrows switch, Tab moves into the panel', w, async pg => {
    await pg.goto(BASE + 'styleguide.html', { waitUntil: 'networkidle' });
    await tabUntil(pg, f => f.d.startsWith('#sgt-'), 200);
    ok((await focused(pg)).d.startsWith('#sgt-1'), 'Tab did not land on the selected tab');
    await pg.keyboard.press('ArrowRight'); ok((await focused(pg)).d.startsWith('#sgt-2'), 'ArrowRight did not move to tab 2');
    await pg.keyboard.press(TAB); ok((await focused(pg)).d.startsWith('#sgp-2'), 'Tab from the tablist should go to the visible panel, got ' + (await focused(pg)).d);
    await pg.keyboard.press('Shift+Tab'); ok((await focused(pg)).d.startsWith('#sgt-2'), 'Shift+Tab from panel should return to the selected tab');
  });

  await test('K8 rails by keyboard: arrows and rail reachable, Enter scrolls only that rail, arrows hidden when it fits', w, async pg => {
    await pg.goto(BASE + 'surveying.html', { waitUntil: 'networkidle' });
    await tabUntil(pg, f => /^<button>Next/.test(f.d), 200);
    const f = await focused(pg); ok(f.vis && f.ring, 'Next button has no visible focus ring');
    const own = () => pg.evaluate(() => document.querySelector('section.work .rail').scrollLeft);
    const all0 = await pg.$$eval('.rail', r => r.map(x => x.scrollLeft));
    await pg.keyboard.press('Enter'); await pg.waitForTimeout(900);
    ok(await own() > 100, 'Enter on Next did not scroll its rail');
    const all1 = await pg.$$eval('.rail', r => r.map(x => x.scrollLeft)); ok(all1.filter((l, k) => l !== all0[k]).length === 1, 'more than one rail moved');
    ok(/Next/.test((await focused(pg)).d), 'focus left the Next button after activation');
    await tabUntil(pg, f => /<ul>/.test(f.d), 10);
    ok(await pg.evaluate(() => document.activeElement.classList.contains('rail') && !!document.activeElement.getAttribute('aria-label')), 'focused rail is not a named, focusable region');
    const before = await own(); await pg.keyboard.press('ArrowRight'); await pg.waitForTimeout(600);
    ok(await own() > before, 'ArrowRight on the focused rail did not scroll it');
    await pg.goto(BASE + 'technology.html', { waitUntil: 'networkidle' });
    ok(await pg.$$eval('section.work [data-scroll]', b => b.every(x => x.hidden)), 'arrows in the tab order on a rail that does not overflow');
  });

  await test('K9 no keyboard trap: Tab walks the whole home page and wraps without getting stuck', w, async pg => {
    await pg.goto(BASE, { waitUntil: 'networkidle' });
    const seen = []; let last = null, same = 0, endNote = '';
    for (let i = 0; i < 400; i++) { await pg.keyboard.press(TAB); const f = await focused(pg); if (f.d === last) same++; else same = 0; last = f.d; seen.push(f); if (same > 3) { const atEnd = await pg.evaluate(() => { const t = [...document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')].filter(e => e.tabIndex >= 0 && e.getClientRects().length && !e.disabled); return t.at(-1) === document.activeElement; }); if (!atEnd) throw new Error('focus stuck on ' + f.d); endNote = 'stopped on last tabbable element (engine hands focus to browser chrome)'; break; } if (i > 5 && /Skip to content/.test(f.d)) break; }
    ok(endNote || seen.some(f => /Skip to content/.test(f.d)) || seen.length >= 400, 'tab order never wrapped');
    if (endNote) { for (let i = 0; i < 5; i++) await pg.keyboard.press('Shift+Tab'); ok((await focused(pg)).d !== last, 'Shift+Tab from the last element did not move focus back'); notes.push(`K9 @${w}: ${endNote}`); }
    const invisible = seen.filter(s => !s.vis && s.d !== 'body'); ok(!invisible.length, 'invisible focus stops: ' + invisible.slice(0, 5).map(s => s.d).join(', '));
    const noRing = seen.filter(s => !s.ring && s.d !== 'body'); ok(!noRing.length, 'stops without focus ring: ' + noRing.slice(0, 5).map(s => s.d).join(', '));
  });
}

await browser.close(); srv.close();
for (const [n, r] of results) console.log((r === 'pass' ? 'PASS ' : 'FAIL ') + n + (r === 'pass' ? '' : '\n     ' + r));
for (const n of notes) console.log('NOTE ' + n);
const failed = results.filter(r => r[1] !== 'pass').length;
console.log(`${ENGINE} keyboard: ${results.length - failed}/${results.length} passed`);
process.exit(failed ? 1 : 0);
