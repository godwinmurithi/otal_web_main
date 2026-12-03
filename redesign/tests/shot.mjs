// Quick screenshots for design review:  node shot.mjs <route> [width] [out.png] [--full]
import { chromium } from 'playwright-core';
import os from 'node:os'; import fs from 'node:fs'; import path from 'node:path';
import { start } from './serve.mjs';
const [route = '', width = '1440', out = 'shot.png'] = process.argv.slice(2).filter(a => !a.startsWith('--'));
const full = process.argv.includes('--full');
const cache = path.join(os.homedir(), '.cache/ms-playwright');
const exe = process.env.CHROME || fs.readdirSync(cache).sort().reverse().map(d => path.join(cache, d, 'chrome-headless-shell-linux64/chrome-headless-shell')).find(fs.existsSync);
const srv = await start(0); const base = `http://127.0.0.1:${srv.address().port}${process.env.BASE || '/company/'}`;
const b = await chromium.launch({ executablePath: exe });
const pg = await b.newPage({ viewport: { width: +width, height: +width < 600 ? 844 : 900 } });
const errs = []; pg.on('pageerror', e => errs.push(e.message));
await pg.goto(base + route, { waitUntil: 'networkidle' });
await pg.evaluate(() => document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager'));
await pg.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 50)); } scrollTo(0, 0); }); await pg.waitForLoadState('networkidle'); await pg.waitForTimeout(300);
await pg.screenshot({ path: out, fullPage: full });
console.log(out, errs.length ? 'JS errors: ' + errs.join(' | ') : 'no JS errors');
await b.close(); srv.close();
