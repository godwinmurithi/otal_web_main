# Cross-browser interaction matrix and automated keyboard checks

In `redesign/tests`:
- `BROWSER=chromium|firefox|webkit node interactions.mjs` (`npm run matrix` runs all three).
- `BROWSER=... node keyboard.mjs` (`WIDTHS=1440,1180,1024` is the default).

Firefox and WebKit come from `PLAYWRIGHT_BROWSERS_PATH=/root/.cache/ms-playwright-corp` (playwright-core 1.55.0: firefox-1490, webkit-2203).
Never run `playwright install` into the shared `~/.cache/ms-playwright`.

Run 2026-11-29 ~19:00 UTC: headless, Linux (Ubuntu 24.04), build with `BASE=/company/ PREVIEW=1`.

| Engine | Version | interactions.mjs | keyboard.mjs (1440/1180/1024) | Output |
|---|---|---|---|---|
| Chromium (headless shell) | 153.0.8010.12 | 9/9 pass | 27/27 pass | interactions-chromium.txt, keyboard-chromium.txt |
| Firefox | 141.0 | 9/9 pass | 27/27 pass (see note) | interactions-firefox.txt, keyboard-firefox.txt |
| WebKit | 26.0 | 9/9 pass | 27/27 pass | interactions-webkit.txt, keyboard-webkit.txt |

## What the keyboard checks cover ("automated keyboard checks", NOT a screen-reader pass)
- K1: the skip link is the first Tab stop, is visible on focus, and moves focus into `main`.
- K2: header tab order matches visual order. Every stop is visible and has a focus ring. Hidden drawer items are not in the tab order.
- K3: at 1440, the mega menu opens with Enter and Space, Tab goes into its links, Escape returns focus, and tabbing out closes it. At 1180 and 1024, the drawer opens with Enter, focus moves in, sub-menus open, every item can be reached, and Escape returns focus to the toggle.
- K4: the search dialog opens with Enter, focus goes to the input, results can be reached by Tab, Tab and Shift+Tab stay inside the dialog, and Escape returns focus.
- K5: on the contact form, arrow keys change the enquiry type, every field can be reached and has a label, the honeypot is not in the tab order, and an empty submit focuses the first invalid field and shows the summary.
- K6: portfolio filters toggle with Space, the URL updates, a focus ring shows, and "Clear all" works with Enter.
- K7: Tab lands only on the selected tab, arrow keys switch tabs, and Tab goes to the visible panel. Shift+Tab goes back.
- K8: rail Next/Previous can be reached and show focus rings. Enter scrolls only their own rail and keeps focus. The rail is a named, focusable region, and ArrowRight moves it one card. Arrows are hidden when the rail fits.
- K9: Tab walks the whole home page with no trap, no invisible stops, and no stop without a focus ring.

## Bugs found and fixed by these checks
1. Tabs had no Home/End keys (all engines; WAI-ARIA tabs pattern). Fixed in `src/site.js`.
2. Mega menu: tabbing from the last Solutions link to the "Industries" button left Solutions open, so two menus overlapped (all engines). The focusin handler now closes any other open menu.
3. Rail arrows did nothing when the rail fits the viewport, for example on technology.html (3 cards) at 1024 px and above. They are now hidden when the rail does not overflow and `aria-disabled` at either end (still focusable, so focus is not lost). The check also re-runs on load and resize (ResizeObserver), because WebKit settled layout after the first check.
4. Rails at 1320 px and above rested at scrollLeft 60, not at the first card. `scroll-padding-left` was smaller than `padding-left` under mandatory snap. Both now use the same value. The old R04 test passed only because of that 60 px offset, which was a false positive. It now measures the rail that owns the buttons against its starting position.
5. Arrow keys on a focused rail did not advance in Firefox at 1180 px: the nudge snapped back to the same card under mandatory snap. ArrowLeft/Right on the focused rail now move one card in every engine.
6. Rails had no accessible name. The generator now adds `aria-label` with the rail's heading.

## Engine quirks recorded, not hidden
- Firefox, K9: at the end of the document, headless Firefox hands Tab focus to the (absent) browser chrome and leaves `document.activeElement` on the last tabbable element (the preview flag), where Chromium and WebKit wrap to the top. The check confirms that element is the last tabbable one and that Shift+Tab moves back. It is logged as a NOTE in keyboard-firefox.txt. It is not a trap.
- WebKit needed Ubuntu runtime libraries (gstreamer, gtk4, flite, libavif, libx264, etc.), which were apt-installed. This is the host environment, not an engine bug.

## Limits
These are headless engines on Linux. They are not real Safari on macOS or iOS, Firefox or Chrome on Windows, or touch devices. A real-device check and a **screen-reader pass (NVDA/VoiceOver) are still open and need a human**.

## Test flake fixed (2026-11-29 19:36 UTC)
In one run of 8, under load straight after QA, K1 at 1180 px failed with "skip link did not target #main": the test read the URL right after Enter, before the hash had updated. The check now waits up to 2 s for `location.hash === '#main'`. The check that focus lands inside `main` is unchanged. Six reruns before the change all passed.

## qa.mjs crawl + axe in Firefox and WebKit (2026-12-03)
`qa.mjs` now takes `BROWSER=chromium|firefox|webkit` like the other suites. Full crawl, 89 pages x 2 viewports (1440x900, 390x844), links, metadata, overflow, JS errors, axe serious/critical, budgets:
- Firefox 141: **0 blockers, 0 warnings** (`qa-firefox.txt`, `qa-firefox/qa-report.json`)
- WebKit 26: **0 blockers, 0 warnings** (`qa-webkit.txt`, `qa-webkit/qa-report.json`)
Screenshots are kept locally under `qa-*/shots/` (not committed, ~140 MB).
