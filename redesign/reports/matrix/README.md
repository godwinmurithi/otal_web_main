# Cross-browser interaction matrix

`BROWSER=chromium|firefox|webkit node interactions.mjs` (or `npm run matrix`) in `redesign/tests`.
Firefox and WebKit come from `PLAYWRIGHT_BROWSERS_PATH=/root/.cache/ms-playwright-corp` (playwright-core 1.55.0 builds firefox-1490, webkit-2203).
Never `playwright install` into the shared `~/.cache/ms-playwright`.

Run 2026-11-29 ~18:48 UTC, headless, Linux (Ubuntu 24.04), build with BASE=/company/ PREVIEW=1:

| Engine | Version | Result | Output |
|---|---|---|---|
| Chromium (headless shell) | 153.0.8010.12 | 9/9 pass | interactions-chromium.txt |
| Firefox | 141.0 | 9/9 pass | interactions-firefox.txt |
| WebKit | 26.0 | 9/9 pass | interactions-webkit.txt |

Cross-browser bugs found: none in any engine. One gap was found while the new tests were being written, and it affected all engines: the tabs had no Home/End keys (WAI-ARIA tabs pattern). It is fixed in `src/site.js`.
Environment notes: WebKit needed Ubuntu runtime libraries (gstreamer, gtk4, flite, libavif, libx264, etc.), which were apt-installed; it is not an engine bug.
Limits: these are headless engines on Linux. They are not real Safari on macOS or iOS, and not Firefox or Chrome on Windows. A real-device check is still open.
