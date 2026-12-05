# W0 baseline: corporate website, 29 November 2026

Spec: `docs/specs/website-upgrade-2026-11-29/` (01 §10 W0, 03 §4 W0). Review branch: `spec-implementation`, from `master` at `c7162118` (merge of PR #1).

## Repository state at start

- `git status` on the previous worktree (`enterprise-redesign`): one modified tracked file (`redesign/__pycache__/data.cpython-312.pyc`, a compiled file that should never have been tracked) and one untracked folder (`redesign/content/blog-src/`, 1.3 MB of WordPress export used by `tools/migrate_wp.py`). Neither was carried over or deleted. The `.pyc` is now untracked and ignored.
- Build: `BASE=/company/ PREVIEW=1 python3 build.py` produced 91 pages and 7 legacy redirect stubs (98 HTML files, 14 MB) in 0.5 s. Python 3.12.3, standard library only.
- The live preview at https://orionterrametrics.com/company/ is byte-identical to the local `master` build (compared with hashes stripped), so the preview QA run below counts as the HEAD baseline.

## Sites reviewed

| Site | What it is | Status |
|---|---|---|
| https://orionterrametrics.co.ke | Current corporate site: static template + WordPress blog under `/blog/` | 200 for browsers. **Returns 403 to non-browser user agents** (curl's default UA), so any monitoring or tool that does not send a browser UA sees it as down. |
| https://orionterrametrics.com/company/ | Redesign preview (this repo's `redesign/`), noindex | 200, `X-Robots-Tag: noindex, nofollow` |

## Route inventory (`python3 tools/route_inventory.py`, report `redesign/reports/routes.json`)

- Live .co.ke crawl: 80 URLs, 67 returned 200. The repository root holds 16 legacy HTML files.
- **Defects on the live site:** the sitemap lists `Civil-Engineering.html`, which returns 404. `service-details.html`, `orion-gis-course.html` and `CloudGIS` (no extension) also 404. The blog emits unrendered template links (`/${post.link}`, `/${categoryLink}`, `/${authorLink}`, all 404).
- **35 legacy routes had no destination in the new build.** All are WordPress: 10 category archives, 10 tag archives, 2 author archives, paging (`/blog/page/2/`, `/blog/latest/…`), 3 renamed post slugs, an attachment page, and the events calendar (`/blog/events/…` plus 3 event pages: *AutoCAD training*, *Automating GIS workflows in QGIS*, *Editing TIN surfaces with boundaries and breaklines*). **Fixed in W1** with redirects (see implementation status, N01). The three past events still need migrating as content (P06).

## Baseline QA

| Run | Command | Result |
|---|---|---|
| Existing `tests/qa.mjs` against the live preview | `node tests/qa.mjs` (old script, hardcoded paths) | "pages 91 x2 viewports, internal links 110, problems 0". The old script **always exits 0** and checks only JS errors, 4xx, overflow and broken links. |
| Strict QA (new `tests/qa.mjs`, same pages, same build) | `cd redesign/tests && REPORT_DIR=../reports/w0/strict node qa.mjs` | **164 release blockers**, exit 1. Report: `redesign/reports/w0/strict/qa-report.json`, log `redesign/reports/w0/qa-strict.txt` |

Strict baseline blockers by type:

| Count | Defect |
|---:|---|
| 91 | axe serious `color-contrast` (every page) |
| 48 | links without a real `href`: case-study hero facts were `<a>` elements with no href (46 pages × 3, plus 2 × 2) |
| 22 | axe serious `link-in-text-block` (links distinguished by colour alone) |
| 2 | axe serious `link-name` |
| 1 | axe serious `scrollable-region-focusable` (project rail) |

Performance proxy: the homepage transferred **7.55 MB** on first load at 1440 px. The budget is 1.5 MB (N03).

Screenshots (first viewport, 1440 and 390 px, 12 page types): `redesign/reports/w0/strict/shots/`.

## Source-audit findings reproduced against HEAD

| ID | Finding | Reproduced |
|---|---|---|
| R01 | Duplicate page generators | Yes: `phero`, `cta`, `pcard`, `news_cards`, `solutions`, `industries`, `portfolio`, `technology`, `company`, `careers`, `contact` each defined twice; the v2 versions called v1 and filtered `PAGES[:]` |
| R02 | Layered CSS and oversized padding | Yes: 741 lines in 12 dated layers (v1, home v2, inner v2, AI hero, brand, blog, de-template); paddings of 110, 120, 130 and 150 px; `--gold` remapped to green `#0e9637` |
| R03 | Product naming | Yes: OrionForms ×4, OrionInsights ×5, OrionAI ×16, Spatial Data Hub ×4 |
| R04 | Query string interpolated into a selector; global carousel controls | Yes: `document.querySelector('input[data-k="'+t+'"]')` on contact; one `.rail` bound to every `[data-scroll]` button on the page |
| R05 | Search dialog accessibility | Yes: no focus trap, no focus return, no live count, hidden only by class |
| R06 | Shared social image, sitemap contents | Yes: every page used `og:image` `lidar.webp`; sitemap included `proposal.html` and `404.html` |
| R07 | QA portability | Yes: hardcoded `/root/shots/...` and browser paths, fixed base, exit 0 on failure |
| R08 | Non-atomic build | Yes: `shutil.rmtree(DIST)` before writing anything |
| R09 | Generic contact endpoint; concierge labelled as AI | Yes: every form posts to OrionGIS `/api/contact` (email only: no storage, no reference ID, no rate limit); "Ask Orion… At launch this connects to OrionAI" |
| R10 | Unverified claims | Yes: see `redesign/VERIFY.md` and `redesign/PLACEHOLDER-IMAGES.md` (18 placeholder photos; 41 vs 42 facilities; logos; policies; response-time promises) |

## Tooling available on this host

Chromium headless shell 1243 via playwright-core 1.55.0 (now pinned in `redesign/tests/package.json`, with axe-core 4.10.2). **Firefox and WebKit are not installed**, so the cross-browser part of the QA matrix is blocked until they are added (`npx playwright install firefox webkit`, about 200 MB).
