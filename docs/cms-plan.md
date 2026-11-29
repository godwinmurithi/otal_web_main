# Orion corporate CMS: plan

Status: **plan only. Nothing here is built.** Written 2026-11-29 for the founder's review.
Decision recorded 2026-11-29 (founder): Orion uses **its own CMS for everything on the corporate site, including the blog**. WordPress is retired as the blog source.
Spec references: 01 §7 (C01-C03), §8 (T01-T04), 03 §2 (architecture, admin modules, workflows), 03 §3 (admin tests), 03 §4 (W5 gate).
Still open: **where the CMS lives (T02)**. This document recommends an answer, but it is the founder's decision.

## 1. What the CMS must do

1. Edit every piece of corporate site content in one place: pages, solutions, industries, projects and case studies, blog posts, events, vacancies, courses, partner and client records, media, and the approvals register.
2. Keep the **approvals gate** as a server-side rule. Unapproved claims, logos, metrics, policies and photos never reach a production build.
3. Publish by **exporting to the `content/*.json` files the static generator already reads**, then running the existing validated, atomic build. The generator and its tests stay as they are.
4. Store enquiries, proposals, partnership requests, job applications (with private CVs) and enrolments durably. This replaces today's email-only `/api/contact` (C01, C02).
5. Enforce roles on the server (T04). Editors cannot read CVs. Every approval and publish is in the audit log.

Out of scope for the CMS: OrionGIS product content and accounts, analytics (C03 has its own consent decision), and anything in the OrionGIS database.

## 2. Content model

Every content record has: `id` (UUID), `slug` (unique per type), `status` (`draft | review | approved | published | archived`), `owner` (user), `created_at`, `updated_at`, `published_at`, and a **revision history** (every save is a revision; preview and rollback work on revisions). Text fields are plain text or a restricted rich-text subset. The subset is the same allow-list as `tools/migrate_wp.py` (p, h2-h4, lists, strong/em, a, blockquote, figure/img, table, code), sanitised on save and again on export.

| Type | Main fields | Exports to (generator stays unchanged) | Today's source |
|---|---|---|---|
| Page | title, description, hero (media ref), sections (ordered blocks: text, cards, CTA, FAQ), nav placement, noindex | new `content/pages/*.json`, read by `sitegen/pages/*` during phase 3 | copy in `sitegen/pages/*.py` |
| Solution | slug, name, summary, challenges, capabilities, method guidance, deliverables, FAQs, related industries, related projects | `content/solutions.json` (same shape) | `content/solutions.json` + `data.py SOLUTIONS` |
| Industry | slug, name, group (public/commercial/natural resources), buyer problems, **proven vs potential** (derived from linked published projects, never typed in), CTA | `content/industries.json` | `data.py INDUSTRIES` |
| Project / case | slug, title (**client described by type, never named**), capability, sector, technology, region (country or region only), engagement, challenge, approach, methodology, deliverables, results, metrics (each metric is its own approval item), images, "Built on OrionGIS" flag | `content/projects.json` + `content/cases.json` (same shape) | `data.py PROJECTS`, `content/cases.json` |
| Organisation | name, type (client / technology partner / institutional collaborator / academic), logo (media ref), **display permission** (none / logo / logo+name, with evidence and date), internal notes | `content/organisations.json` | `data.py CLIENTS` |
| Blog post | slug, title, excerpt, cover, categories, author, date, modified, reading minutes (computed), body | `content/blog/<slug>.json` (same shape: slug, title, date, modified, excerpt, cover, categories, minutes, html, source, author) | `content/blog/*.json` (16 migrated posts) |
| Event | slug, title, series, start, end, format, cost, summary, source, registration link | `content/events.json` (same shape) | `content/events.json` |
| Vacancy | title, department, location, employment type, responsibilities, qualifications, deadline, instructions, status | `content/vacancies.json` (same shape) | `content/vacancies.json` (empty) |
| Course | title, level, cost, modules, mode, certificate, summary, enrol link | `content/courses.json` | `data.py COURSES` |
| Product link | name, description, screenshot, verified destination URL, last checked | `content/products.json` | `data.py PRODUCTS` |
| Approval item | key (e.g. `home.logos`, `case.<slug>`, `project.metrics`), claim, evidence, owner role, needs, status, decided_by, decided_at, note | `content/approvals.json` (same shape) | `content/approvals.json` |
| Media | file, alt text, caption, credit, licence or source, **real / placeholder / illustrative**, sign-off, variants (480/800/1200 via `tools/make_variants.py`), focal point for OG crops | files into `assets/`, plus `content/media.json` (the asset register, spec A01) | `assets/`, `PLACEHOLDER-IMAGES.md` |

Operational records (never exported, never public):

| Type | Fields | Workflow |
|---|---|---|
| Enquiry / proposal / partnership | reference, type, name, work email, organisation, interest, message, phone, location/scope/timeline (proposal), attachment (private), source page, CTA ID, campaign, idempotency key, request ID | new → assigned → qualified → proposal → closed, with assignment, notes, activity history and restricted export (C02) |
| Application | vacancy, candidate contact, answers, CV (private storage, type/size/signature checked, malware scan), consent to the candidate notice | received → review → decision. Retention and deletion follow an approved schedule. Server rejects expired vacancies, including direct API calls |
| Enrolment | course, contact, notes | request → review → confirmation |
| Audit log | actor, action, record, before/after hash (no sensitive payloads), time, IP | append-only |

## 3. Editor workflow and the approvals gate

1. An **editor** creates or edits a record (draft). Saving makes a revision. "Preview" builds a preview release (`PREVIEW=1`, noindex) from the current revisions, like today's `/company/` preview, so the editor sees the real page.
2. The editor submits for **review**. Any field linked to an approval item (logo display, case metrics, differentiation claims, policies, solution copy, placeholder photos, recruitment process) puts that item in the **approver's** queue, with the claim and evidence.
3. The **approver** (the owner role named on the item: management, technical lead, HR, legal, marketing) approves or rejects, with a note. The decision is recorded with name and time, and the item can be re-opened. **Approvers cannot approve their own edits.**
4. **Publish** = export → `BASE=/ PREVIEW=0 python3 build.py` → `qa.mjs`, `interactions.mjs`, `keyboard.mjs` → atomic release switch. If any step fails, the previous release stays live and the publisher sees the failure. Production export **omits** every non-approved item, as `gate()` does now. The build already refuses to run while `policies` or `placeholder.images` are unapproved, and that rule stays.
5. **Rollback** = select a previous release (`build.py --rollback`) or revert a record to an earlier revision and publish again.
6. The CMS adds two server-side guards on top of the generator. It refuses to publish a project whose title, slug, summary or alt text matches a name on the organisation register (the **never name clients** rule). It refuses a logo whose organisation has no recorded display permission.

## 4. How the static build reads from the CMS

- The generator does **not** call the CMS at build time. A CMS command `export --target <dir>` writes the same `content/*.json` (and `content/blog/*.json`, `assets/...`) the generator reads today, then the existing commands run unchanged.
- Phase 1 exports only the types that are already JSON (approvals, blog, events, vacancies, solutions, cases). Phase 3 moves `data.py` lists and page copy into JSON. The generator gets a small JSON loader for them, and each step is proven by building before and after the move and comparing the `dist/` output byte for byte (the method used for R01).
- Export is deterministic: sorted keys, stable ordering, UTF-8, no timestamps inside files. That gives a reviewable diff in git, so every publish can also be committed to `otal_web_main` as an audit trail and an offline backup.
- Schema validation (T01) runs on export **and** in the generator: unique slugs, valid references (project → sector, solution, technology), images exist, approval keys exist.

## 5. Where it lives (T02): recommendation

Two options remain open from earlier sessions.

| | (a) Separate small service (recommended) | (b) Module in Orion Central (OrionGIS web) |
|---|---|---|
| Isolation from OrionGIS (spec 03 §2: logically separate, no change to OrionGIS auth or DB without approval) | Own container, own database, own credentials. An OrionGIS outage or deploy does not touch it | Lives in the OrionGIS app and the `orion_platform` database. Needs explicit approval and an isolation review first |
| Candidate CVs and leads | Kept apart from product customer data | Stored next to product customer data, so the blast radius is larger |
| Deploys | Corporate content and CMS releases are independent of OrionGIS releases | Every CMS change is an OrionGIS web release (versioning, `go-ph.sh`, tags) |
| Staff login | Separate accounts with TOTP MFA (an OIDC link to OrionGIS could be added later, after approval) | One login for staff already on Central |
| Effort | New codebase, but a framework with built-in auth, permissions, migrations and admin covers most of T03/T04 | Reuses Central's UI patterns, but needs new tables, roles, uploads and an export job inside a large product app |
| Host cost | One extra container plus a small Postgres. The host has ~3 GB RAM free and 83% disk used, so it fits, but watch it | No new container |

**Recommendation: (a), a separate small service.** Reasons:
1. The spec requires logical separation from OrionGIS and forbids changing its authentication or database without explicit approval. Option (a) meets that by design. Option (b) needs an isolation review before work can start.
2. CVs and lead data are the most sensitive records on the corporate side. Keeping them out of the product database limits exposure and simplifies the Kenya Data Protection Act assessment and retention rules.
3. Corporate publishing should not wait on, or risk, OrionGIS releases.

A link to the CMS from the Orion Central menu is the only OrionGIS change option (a) would ever need, and it stays optional and needs separate approval.

Suggested shape for (a), for the founder to confirm or change:
- **Django + PostgreSQL** in one container (`corp-cms`) with its own Postgres container and volume. The generator and tools are already Python. Django provides authentication, per-object permissions, migrations with rollback, CSRF, session security, an admin with real data, and mature MFA (TOTP) and revision libraries. Most of T03/T04 is configuration rather than new code.
- **Public API** under `/api/corporate/` (POST enquiries, proposals, partnerships, applications, enrolments; GET vacancies, vacancies/{id}): structured field errors, request IDs, correct status codes, idempotency keys, rate limits, honeypot plus a server-side spam check.
- **Admin** on its own hostname (e.g. `cms.` on the corporate domain), not on the public site, behind MFA. Private uploads live in a volume outside any webroot and download only through an authorised view.
- **Publish job**: an isolated worker runs export → build → tests → release switch, the same steps as `/root/.claude-jobs/corp-pipeline.sh` today.
- **Backups**: nightly `pg_dump` plus the uploads volume to `/opt/orion/backups`, with a restore rehearsal before launch (N04).

## 6. Auth and roles (T04, 03 §2)

| Role | Can | Cannot |
|---|---|---|
| Administrator | users, roles, settings, everything below; read the audit log | approve their own edits; skip the approval queue |
| Editor | create and edit content and media; request preview; submit for review | approve; publish; read enquiries, applications or CVs |
| Approver | approve or reject approval items for their owner role; publish approved content | edit the content they approve in the same revision |
| Business development | read and work enquiries, proposals and partnerships; assign; notes; restricted export | read applications or CVs |
| Recruitment | manage vacancies; read applications and CVs; decisions; retention and deletion | edit site content other than vacancies |
| Analyst | read aggregate reports (counts, conversion) | read personal data or CVs |

All privileged accounts require MFA. Permissions are checked on the server for every record and every file download. Tests cover unauthenticated access, cross-role denial (for example, editor → CV returns 403), the approve → publish → rollback path, and audit entries (03 §3 "Admin").

## 7. Migration

1. **From `content/*.json`** (phase 1): an import command loads approvals, blog, events, vacancies, solutions and cases as revision 1 of each record, keeping slugs, dates and authors. Proof: export straight after import, then `diff -r` against the current `content/`. It must be identical.
2. **From `data.py` and `sitegen/pages/*.py`** (phase 3): move `PROJECTS`, `INDUSTRIES`, `PRODUCTS`, `COURSES` and `CLIENTS` into JSON first (a generator change, proven byte-identical), then import. Page copy moves page by page, each with a byte-identical build check.
3. **From WordPress**: the 16 posts were already migrated by `tools/migrate_wp.py`, with sanitised HTML, local images and original URLs, and `content/blog/*.json` is the source of truth now. The plan is to take a **final WordPress export (WXR plus the REST JSON) on the day of the cutover**, re-run the migration in dry-run mode to catch posts or edits made since 27 Nov, import any differences, and then set WordPress read-only. The 35 WordPress routes already 301 (`redirects.json`, `redirects.nginx`). The WordPress site is switched off only after the cutover has been checked and with management approval. Its database and uploads are archived to `/opt/orion/backups`.
4. **Media**: import `assets/` with the register from `PLACEHOLDER-IMAGES.md`. Every placeholder stays flagged as a placeholder until marketing replaces it.

## 8. Phases

| Phase | Delivers | Gate before the next phase |
|---|---|---|
| 0. Decide | Founder picks T02 (this document recommends (a)); hosting name for the admin; who holds each approver role | Written decision recorded in `docs/implementation-status.md` T02 |
| 1. Core CMS + blog | Service, DB, auth with MFA, roles, revisions, approvals queue, audit log; content types already in JSON (approvals, blog, events, vacancies, solutions, cases, media); export → existing build → preview; import proven identical | Admin tests (unauthenticated, cross-role, approve/publish/rollback, audit) pass; editors can publish a blog post end to end in preview |
| 2. Durable forms and recruitment (C01, C02) | `/api/corporate/*` endpoints, enquiry and lead workflow, applications with private CVs, enrolments, acknowledgement email, retention jobs; the site forms switch from `/api/contact` to these | Form tests (valid, invalid, network failure, duplicate, server rejection, expired vacancy via direct API, bad file type/size/signature, unauthorised download); DPA assessment by legal |
| 3. Everything else into the CMS | Projects, industries, products, courses, organisations, then page copy, each moved with a byte-identical build check | Every page is built from CMS export; `data.py` content lists removed |
| 4. Cutover | Final WordPress diff and import, WordPress read-only then archived; CMS-driven production publish on the corporate host (W7 staging first) | W7 staging sign-off, rollback rehearsal, management approval (W8) |

## 9. Risks and open questions

- Host capacity: about 3 GB RAM free and 83% disk used on the shared host. A separate corporate host (preferred by spec W7) would remove the contention.
- Who approves what: the owner roles in `content/approvals.json` (management, technical leads, HR, legal, marketing) need named people.
- Email sending for acknowledgements: reuse the current mail path or a transactional provider (decision, plus DNS records).
- Legal: candidate privacy notice, retention periods and subject-request procedure need approval before phase 2 goes live.
