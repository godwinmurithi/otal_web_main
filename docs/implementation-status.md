# Implementation status: corporate website upgrade

Spec: `docs/specs/website-upgrade-2026-11-29/` (01 engineering baseline, 02 design and page contracts, 03 operations and acceptance).
Branch: `spec-implementation` (not merged; nothing deployed to orionterrametrics.co.ke). Preview: https://orionterrametrics.com/company/ (noindex).
Baseline evidence: `docs/w0-baseline.md`. Strategy alignment (Brand & Voice Guide v2 and the March marketing documents): `docs/strategy/positioning-digest.md`.

**Latest QA (3 Dec 2026, 21:03-21:12 UTC, build 20261203T210300675703Z, published to the preview):** `qa.mjs` 89 pages x 2 viewports, 109 internal links, **0 blockers, 0 warnings**; interactions and keyboard pass. Firefox 141 / WebKit 26 crawl: 0 blockers each. Visual baselines written from this build. Earlier detail follows.

**Latest QA (29 Nov 2026, 19:07-19:40 UTC, build 20261129T190720745592Z from 251a4bf7):** `node qa.mjs` (Chromium, 1440 and 390 px): 89 public pages x 2 viewports, 109 internal links, **0 blockers, 0 warnings** (baseline on master: 164). `node interactions.mjs`: **9/9** in Chromium, Firefox and WebKit. `node keyboard.mjs`: **27/27** in all three. Extra viewports 320/768/1024/1920: 0 blockers (`reports/qa-viewports/`). Matrix: `redesign/reports/matrix/README.md`. Page weights (18:02 UTC run, not re-measured since): homepage initial mobile load 816 KB, 19 KB JS and 38 KB CSS; heaviest page (technology) 1.09 MB. Budgets: 1.5 MB, 100 KB, 60 KB. (The 7.55 MB baseline was measured after forcing every lazy image at desktop width, so the two figures are not like for like.) Reports: `redesign/reports/qa/qa-report.json`.

## At a glance (29 Nov 2026, ~19:30 UTC)

**Complete (checked, evidence below)**
- Release-safe build: one renderer per page type, atomic releases with rollback command, portable QA that fails on blockers (R01, R07). Production build refuses while policies or placeholder photos are unapproved.
- Spec homepage, navigation, solution, industry, portfolio, events and vacancy templates are built. Preview: https://orionterrametrics.com/company/ (noindex), republished 19:55 UTC (release 20261129T194806401456Z, from ccfd3364; pipeline QA 0 blockers, interactions 9/9, keyboard 27/27).
- QA: 89 pages at all six spec viewports (320, 390, 768, 1024, 1440, 1920), **0 blockers**, axe WCAG 2.2 AA on every page (Chromium only).
- **Cross-browser:** interaction tests 9/9 in **Chromium 153, Firefox 141 and WebKit 26** (`redesign/reports/matrix/`).
- **Automated keyboard checks** (not a screen-reader pass): 27/27 in all three engines at 1440, 1180 and 1024 px. They found and fixed 6 bugs: mega menu stayed open on Tab, dead rail arrows, rail misaligned at ≥1320 px (it also made an old test pass falsely), Firefox rail arrow keys, unnamed rails, no Home/End on tabs.
- Query-parameter allowlist and scoped rails (R04) are tested, including malformed URLs.
- Style guide has every component type the spec lists.
- CMS plan written (`docs/cms-plan.md`). Founder decision recorded: own CMS for everything, including the blog.

**Not complete (engineering)**
- **Screen-reader pass (NVDA/VoiceOver) — human**, and a real-device check (Safari on macOS/iOS, Windows browsers). Headless engines only so far.
- Visual regression **baselines** are built (`tests/visual.mjs`, 3 Dec). Human design approval of those references is still needed (W2).
- 500 page (needs host config).
- Done 3 Dec: rollback rehearsal on the served preview (R08), content schema validation in the generator (T01), and the `qa.mjs` crawl in Firefox and WebKit.
- Pages still to write: Responsible AI, sector buyer problems, leadership photo strip; 21 of 23 case studies have no write-up yet (they show "Case write-up to come" in preview), and the project teams must supply the evidence.
- Backend (forms stored durably, CV upload, admin, CMS): **not built**, waits for the T02 decision.
- Analytics: not started (consent decision).

**Needs founder or management**
- **T02: where the CMS/corporate API lives.** Recommendation: a separate small service with its own database (`docs/cms-plan.md` §5).
- Sign-offs in `redesign/content/approvals.json` (all 12 items are draft or review): logos and display permissions, case metrics (incl. 41 vs 42 facilities), differentiation and brand claims, mission, policies (legal), recruitment process (HR), solution copy (technical leads), case write-ups (project leads), real photography incl. an authentic 1920 px+ aerial hero (marketing).
- Verified equipment list (operations); OrionGIS product naming; analytics and consent choice; attribution audit of named projects (P04).
- Note: `clients.html` listed client names without a gate. It is now gated by `home.logos`, and five image URLs that identified clients were renamed.
- Approval to merge PR #2, then staging (W7) and production (W8). Nothing is merged and orionterrametrics.co.ke is untouched.

Status values: **pass** (evidence recorded), **partial** (some parts done; what remains is listed), **blocked** (owner or dependency named), **not started**, **n/a** (rationale given). Nothing is marked pass on the strength of an automated scan alone where the spec asks for manual or human checks.

How to reproduce:

```
cd redesign
python3 tools/make_variants.py && python3 tools/make_og.py      # only after adding images
BASE=/company/ PREVIEW=1 python3 build.py                         # validated, atomic release into dist -> releases/<id>
cd tests && npm ci && node qa.mjs                                 # strict QA; exit 1 on any blocker; report in reports/qa/
python3 tools/route_inventory.py                                  # legacy route coverage vs live .co.ke
python3 build.py --rollback                                       # switch dist back to the previous release
```

## Corrective backlog (01 §2)

| ID | Requirement | Files | Test / evidence | Status | Blocker |
|---|---|---|---|---|---|
| R01 | One renderer per page type | `build.py`, `sitegen/` | Preview and production `dist/` byte-identical to master after the split (`diff -rq`), commit 2f46409d | pass | |
| R02 | Tokens, no override layers, gold #D4AF37, section padding | `src/site.css` | Single layer; tokens on `:root`; `--gold:#d4af37`; `--section` 32-64 px. Dead rules removed: 74 classes no longer used. Visual review in screenshots, `reports/qa/shots/` | partial | Human visual approval against W0 screenshots (03 §3 visual regression needs human sign-off) |
| R03 | Product names | `data.py`, `sitegen/` | `grep -rn 'OrionForms\|OrionInsights' sitegen data.py` returns nothing | pass | Note: OrionGIS itself still says "OrionAI", "OrionForms", "Data Explorer". Founder to decide whether the product site follows. |
| R04 | Allowlisted query params, scoped carousels | `src/site.js`, `sitegen/pages/contact.py` | `?type=` compared to the form's own radio values; rails, filters and portfolio filters bound per section. Tests: `interactions.mjs` R04 contact prefill (malformed, unknown, injected values ignored), P04 (unknown filter values ignored), R04 rails (own rail moves, others do not, arrows hidden when the rail fits). 9/9 in Chromium, Firefox and WebKit (251a4bf7). The old rails test was a false positive (a 60 px snap offset) and was rewritten | pass | |
| R05 | Accessible search dialog | `sitegen/layout.py`, `src/site.js` | `hidden` when closed, initial focus, Tab trap, Escape, focus return, live count, empty state, close button. `interactions.mjs` R05 and `keyboard.mjs` K4 (Enter opens, results reachable by Tab, Tab/Shift+Tab contained, Escape returns focus) pass in 3 engines at 1440/1180/1024 | partial | Screen-reader pass (human) |
| R06 | Page-specific social images; sitemap exclusions | `tools/make_og.py`, `sitegen/layout.py`, `sitegen/release.py` | Each page's og:image = 1200x630 crop of its own hero; proposal + 404 noindex, out of sitemap and search | partial | Social images use placeholder photos where the page does (A01) |
| R07 | Portable QA, nonzero exit, reports | `tests/qa.mjs`, `tests/serve.mjs`, `tests/package.json` | Exit 1 on blockers; JSON report + screenshots; no hardcoded paths | pass | |
| R08 | Atomic build with rollback | `sitegen/release.py`, `build.py --rollback` | Build into `releases/<id>`, validate, symlink switch; a failed validation leaves `dist` unchanged | pass | **Rehearsed 2026-12-03 on the served preview:** release 20261203T210300675703Z (QA 0 blockers) was live. `build.py --rollback` (twice) took `dist` to 20261129T194806401456Z, and `corp-publish.sh` served it in 1.3 s; the live `/company/RELEASE` read 20261129T194806401456Z and /, solutions, blog and careers returned 200. Rolling forward (switch to 20261203T210300675703Z, then publish) took 0.8 s; the live RELEASE was verified and noindex kept. Each publish took a backup in `/opt/orion/backups/company-site-*`. |
| R09 | Separate corporate form workflow; no "AI" label on keyword routing | `src/site.js`, `sitegen/components.py` | Concierge renamed Solution finder and removed from home; note no longer mentions Orion AI | partial / blocked | Forms still post to OrionGIS `/api/contact` (email only). Corporate API needs an architecture decision (T02): founder |
| R10 | Resolve unverified claims | `content/approvals.json`, `gate()` in `sitegen/core.py` | Response-time promises removed. Logos, case metrics and differentiation are gated: shown with "Pending approval" in preview, omitted when `PREVIEW=0` | blocked | Management sign-off on every row of `content/approvals.json` and `VERIFY.md`; 18 placeholder photos (marketing) |

## Design (01 §3, 02 §2-3)

| ID | Requirement | Status | Evidence / blocker |
|---|---|---|---|
| D01 | Tokens, type scale, self-hosted fonts | partial | Tokens and clamp scale in `site.css`; fonts self-hosted from `assets/fonts` (variable Nunito Sans 700-800, Roboto 400-700, latin). Contrast verified by axe on every page (see QA). Remaining: contrast check of every interactive state |
| D02 | Layout grid, spacing, radius, no gratuitous effects | partial | 1320 px max, 4 px spacing tokens, 4 px radius, shadows on overlays only, no marquee or auto-slider. Remaining: human visual approval |
| D03 | Component states and style guide page | partial | `styleguide.html` (preview only, noindex, never in production): colour, type, buttons (hover/focus/disabled/loading), fields (error/disabled), radios, notices, approval marker, accordion, **tabs, filters, pagination, table, file upload, dialog**, empty state (fd281029). Style guide tabs tested (`interactions.mjs` D05: arrows, Home/End, one panel, scoped per tablist; `keyboard.mjs` K7) in 3 engines. Remaining: interaction tests for the style guide's filter, pagination, upload and dialog examples; human design acceptance |
| D04 | Header, mega menus, drawer, footer | partial | Utility bar 34 px; 6 menus per 02 §3; drawer at ≤1180 px with scroll lock. `keyboard.mjs` K1-K3, K9 pass in 3 engines: skip link first and into main; header order matches visual order with focus rings; mega menu at 1440 (Enter/Space, Tab in, Escape back, Tab out closes; the bug where it stayed open is fixed in 251a4bf7); drawer at 1180 and 1024 (focus in, sub-menus, every item reachable, Escape back); no trap. Remaining: screen-reader pass (human) |

## Homepage (01 §4, 02 §4)

| ID | Status | Evidence / blocker |
|---|---|---|
| H01 hero | partial | Copy, eyebrow and CTAs exactly as specified. Image: no authentic high-resolution aerial photo in the repository (largest real photo 1493 px). Uses NASA public-domain Rift Valley image, captioned as illustrative. Blocked on A01 (marketing) |
| H02 logos | blocked | Static strip labelled "Clients and partners" directly after the hero; gated `home.logos` until relationships and permissions are confirmed (management). The name and logo grid on `clients.html` was **not** gated before; it now sits behind the same key, and production shows a one-line pointer to the portfolio instead. Five image files whose names identified clients or programmes were renamed to neutral names (URLs and OG images included) |
| H03 capabilities | pass | Four cards, 4/2/1 columns, images from project work, links to solution pages |
| H04 sectors | pass | Six tiles; each shows published-project count or "Potential applications"; all-industries link |
| H05 cases | partial | Featured split (challenge, outcome) + two cards. Metrics gated `project.metrics` (unverified) |
| H06 technology | pass | Five tabs, spec copy, real screenshots, arrow keys, no autoplay, verified deep links (`/product/orion-ai`, `map-studio`, `orion-collect`, `orion-insights`, `data-explorer` all HTTP 200 on 2026-11-29), Explore OrionGIS |
| H07 differentiation | partial | Three points with evidence links; gated `home.differentiation` |
| H08 company | partial | Real team photo and intro; no leadership photo strip yet |
| H09 insights | pass | Three latest migrated articles with category and date |
| H10 careers / H11 partners / H12 band / H13 footer | pass | As specified |

## Interior pages (01 §5, 02 §5)

| ID | Status | Notes |
|---|---|---|
| P01 Company | partial | About has story (`#story`), mission (`#mission`, gated draft), leadership. Verified history milestones, responsibility detail and locations hours to be confirmed |
| P02 Solutions | partial | Six pages in the 02 §5 order: challenges, capabilities, method guidance (survey method selection; GIS, EO, transformation, SDI and advisory methods), deliverables, case studies, related industries, FAQs, "Discuss your requirements". New copy in `content/solutions.json`, gated `solutions.copy` (technical leads). **Verified equipment omitted** until the equipment list is confirmed (operations) |
| P03 Industries | partial | Hub grouped; proven vs potential labelled; unproven pages headed "Potential applications"; sector CTA "Talk to a sector specialist". Sector-specific buyer problems per 02 §5 to write |
| P04 Our work | partial | Featured section; multi-select capability, sector, technology filters in the URL; count; clear all; empty state. Geography filter blocked: projects have no location field (data). Case-study structure built (`content/cases.json`, gated `case.<slug>`, fd281029): 2 of 23 projects have write-ups (challenge, approach, deliverables, results), tested in `interactions.mjs` W2. The other 21 show "Case write-up to come" in preview, and the project teams must supply the content. Attribution audit (Outer Ring Road, NaMSIP, World Vision, industrial park, water utilities, Trans Nzoia) open: management |
| P05 Technology | partial | Products with real screenshots and external links. Responsible AI page not written |
| P06 Insights | partial | 16 WordPress posts migrated with original URLs; migrated article markup repaired (tel links, empty links, table overflow). Three real past events (Geospatial for Africa Series, Apr-May 2026) migrated to `content/events.json` with Event JSON-LD; each old event URL 301s to its own anchor. **Canonical blog = Orion's own CMS (founder decision 2026-11-29)**; WordPress retired as the blog source; `content/blog/*.json` stays the source of truth until the CMS exports it (`docs/cms-plan.md` §4, §7). Open: final WordPress diff/import at cutover, then WordPress read-only and archived; article reading-time JSON-LD |
| P07 Careers | partial / blocked | `content/vacancies.json` (empty = honest no-vacancies state). Open roles get a page with all spec fields, JobPosting JSON-LD, an application form and a candidate privacy notice; roles past their deadline build as closed pages (noindex, no form, out of listing, sitemap and search). Verified with `tests/fixtures/vacancies.json`. **Blocked:** private CV upload and server-side rejection of expired applications need the backend (W5). Recruitment process gated `careers.process` (HR) |
| P08 Partners / P09 Academy | partial | Partner types and enquiry; academy catalogue. Course syllabus "verify against the live course" open |
| P10 Contact | partial | Routes by enquiry type, verified office details from the current site |
| P11 Trust | blocked | Policies are drafts, gated `policies`; legal review |
| P12 System | partial | 404 noindex; proposal noindex; search; HTML directory. 500 page and server-level status codes depend on the host config at cutover |

## Assets, conversion, architecture, non-functional

| ID | Status | Notes |
|---|---|---|
| A01 assets | partial | Responsive variants (480/800/1200) with `srcset`, `sizes`, width and height; only the hero is high priority. Asset register beyond PLACEHOLDER-IMAGES.md not yet built |
| A02 content register | partial | `content/approvals.json` with states and gating in builds; items await owners |
| C01 forms | partial | Validation, input kept on failure, duplicate guard, loading state, reference shown after a 2xx from the mail endpoint. Not "durable acceptance": nothing is stored (needs T02) |
| C02 lead / recruitment workflow | blocked | Planned in `docs/cms-plan.md` §2 (operational records) and phase 2: lead new → assigned → qualified → proposal → closed, private CVs, retention. Not built. Blocked on T02 decision and legal (candidate notice, retention) |
| C03 analytics | not started | Event list defined in spec; needs consent decision and analytics property choice |
| T01 generator | pass | Modular `sitegen/`; pinned test deps. **Schema validation** (`sitegen/validate.py`, run first in every build) covers approvals, gate keys, cases, solutions, events, vacancies and blog: unique slugs, required fields, ISO dates, end ≥ start, relationships, cover images, approval states. Negative tests: `tests/validate_test.py` 8/8 |
| T02 corporate API / CMS home | decided, not built | **Founder decided 2026-12-03: Wagtail, as a separate small service** (option (a) in `docs/cms-plan.md` §5: its own Postgres container and compose project; staff work in Orion Central through the Wagtail API). The build has not started: the unattended session's file writes for the CMS were refused by the safety check on 2026-12-03, so it needs the founder to allow it or an attended session |
| T03 / T04 data model and admin | blocked | Content model, roles, editor workflow with the approvals gate, export to `content/*.json`, migration and phases written in `docs/cms-plan.md` (plan only, nothing built). Build follows the T02 decision |
| N01 SEO | partial | Unique titles/descriptions (QA-checked), canonicals, BreadcrumbList, page-specific OG, sitemap of indexable pages, legacy redirects incl. 35 WordPress routes (`redirects.json` + `redirects.nginx`). BlogPosting (with original WordPress authors), JobPosting and Event structured data added. Search Console cutover plan in `docs/deploy-runbook.md` |
| N02 accessibility | partial | axe WCAG 2.2 AA scan on every page (Chromium, 1440 and 390): 0 blockers. **Automated keyboard checks** (`keyboard.mjs`, 27 checks x 3 engines: skip link, header order, focus rings, mega menu, drawer, search, contact form, portfolio filters, tabs, rails, no trap) pass. **Screen-reader pass not done (human)**; zoom/reflow at 200-400% not checked; no conformance claimed |
| N03 performance | partial | Fonts self-hosted; responsive images with srcset/sizes/width/height; `qa.mjs` fails any page over the mobile initial budgets (1.5 MB transfer, 100 KB JS, 60 KB CSS), measured before lazy images load. Field data is only possible after launch |
| N04 security | partial | `deploy/corporate-site.nginx.conf` (not applied): HSTS, CSP with `script-src 'self'`, nosniff, referrer, frame and permissions policies, internal files hidden. Inline JS and handlers removed. Remaining: backend controls (CSRF, rate limits, uploads, MFA), dependency audit, backup/restore test |

## Release gates (01 §10, 03 §4)

| Gate | Status |
|---|---|
| W0 baseline | pass: `docs/w0-baseline.md` |
| W1 refactor and defect fixes | partial: R01, R03, R04, R07 pass; R02, R05, R06 partial; R08 pass (rehearsed 3 Dec); R09, R10 blocked (see R rows) |
| W2 design system and homepage | partial: built; awaiting human design acceptance |
| W3 interior pages | partial |
| W4 content and asset approvals | blocked: management, marketing, legal |
| W5 backend | blocked: architecture decision |
| W6 full QA | partial. **Done:** `qa.mjs` (links, metadata, overflow, JS errors, axe, budgets) 0 blockers at all six spec viewports in Chromium: 1440/390 (pipeline 19:07 UTC) and 320/768/1024/1920 (19:20-19:40 UTC, `redesign/reports/qa-viewports/qa-report.json`); interactions 9/9 and keyboard 27/27 in Chromium 153, Firefox 141 and WebKit 26 (`redesign/reports/matrix/`). **Done 3 Dec:** `qa.mjs` crawl and axe in Firefox 141 and WebKit 26, 89 pages × 2 viewports, 0 blockers and 0 warnings in each (`redesign/reports/matrix/qa-firefox.txt`, `qa-webkit.txt`). Visual regression baselines: 14 page types × 1440/390 px in Chromium (`tests/visual.mjs`). It gates the corp pipeline, re-runs show 0.000% drift, and a deliberate CSS change was caught at 5-32% changed pixels. **Open:** real-device Safari/iOS, screen-reader pass, human approval of the visual references, security tests that need the backend, backup/restore rehearsal |
| W7 staging, W8 production | not started: need explicit approval. Runbook: `docs/deploy-runbook.md`. `BASE=/ PREVIEW=0 python3 build.py` **refuses to run** while `policies` or `placeholder.images` are unapproved, and omits every other unapproved item (verified: 0 pending markers, style guide absent, only 404 and proposal noindex) |
