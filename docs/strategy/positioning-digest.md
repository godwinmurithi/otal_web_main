# Strategy documents: digest for the corporate website

Source: founder's Drive folder `1zMZRg8uXfWjPILSMkBslgEwJrPT8nvtk` (read 29 Nov 2026). The documents are confidential and are not copied into this repository. This digest records what the website takes from them.

| Document | Date | Authority for the website |
| --- | --- | --- |
| Orion Brand & Voice Guide, Comprehensive v2.0 | May 2026 | **Authoritative.** It says it supersedes all earlier versions and governs all content. Where documents conflict, this one wins. |
| Orion Brand & Voice Guide v1 | earlier | Superseded by v2. |
| 01 Comprehensive Marketing Report | March 2026 | Background: market, competitors, audiences. Some of its claims are prohibited by v2 (see below). |
| 02 Strategic Marketing Plan (Apr 2026 to Mar 2027) | March 2026 | Objectives, pillars (v1 wording), channels, KPIs. |
| 03 Marketing Implementation Roadmap | March 2026 | Phased actions: blog, case studies, product page, webinars, procurement registration. |

The website specification (`docs/specs/website-upgrade-2026-11-29/`) still governs the build. In particular, every claim needs evidence and sign-off, so the brand guide's "approved claims" go through `content/approvals.json` and are not published unconditionally.

## Positioning the site now carries

- **Positioning statement (v2 §2.1):** the African geospatial technology company, combining on-the-ground expertise with technology it builds itself, to help governments, businesses and professionals make better decisions with spatial data. Used in the About hero, without unverified figures.
- **"Global standards, African context" (Pillar 2):** fourth homepage differentiator. OrionGIS uses open OGC services (WMS, WFS) and works with QGIS and ArcGIS. The GIS and spatial data infrastructure FAQs say OrionGIS works *alongside* QGIS and ArcGIS (v2 §2.4: complementary, not competing).
- **"From data to decisions" / the data-silo story (Pillar 3):** the first challenge on the GIS page names the silo problem (spreadsheets, imagery, records, flash drives, no full picture).
- **Africa correction (v2 §2.3):** no "offline-first" or connectivity framing. The one offline mention (Orion Collect) says "when field conditions require it".
- **Founding story (v2 §1.1):** the About page tells the real story (incorporated April 2025; founding team with 20+ years combined across Kenya, Somalia, Somaliland and Zimbabwe; "practitioners who built the tools they needed"). This replaces the earlier copy, which said Orion "began as a surveying and GIS practice". That was inaccurate.
- **Credentials (v2 §9.1):** 250+ projects since April 2025, 20+ years combined founding-team expertise, 4 countries, 50+ organisations digitised. All gated as `brand.claims` (review): they show in the preview and are omitted in production until management confirms the May 2026 figures are still current. The ISO claim stays off the page until the certificate details exist.
- **Prohibited language (v2 §9.2, §6):** an audit of all page copy found none of "world-class", "state-of-the-art", "cutting-edge", "offline-first", "connectivity challenges", "empowering", "marketplace", or "5,000 projects" attributed to Orion.
- **Clients by type, never by name** (v2 §9.2, plus the founder rule): unchanged. The guide's proof points that name clients or programmes are not used.

## Conflicts between the documents (management to settle)

1. **5,000 projects.** The March report and plan attribute 5,000 projects to Orion. Guide v2 prohibits this: 5,000+ is founding-team career history, and Orion has 250+. The site follows v2. Proposals and decks built from the March documents should be corrected.
2. **"Technology That Works Here" / offline-first (March plan, Pillar 2).** Replaced in v2 by "Global Standards, African Context". The site follows v2.
3. **Product names.** v2 uses OrionGIS, OrionSpatial Data Hub (OrionSDH) and Mobile Field Apps, and gives the old `CloudGIS.html` and `courses.html` URLs. The website spec uses Orion AI, Orion SDH, Orion Collect and Orion Insights. The site follows the newer spec. The old URLs redirect.
4. **Dataset count.** v2 says "850+ datasets". The live OrionGIS catalogue is far larger now. The site states no count until a current figure is confirmed.
5. **"Africa's first free cloud spatial data infrastructure"** is approved in v2, with a qualifier for when it is challenged. It is not used on the site yet. It would need the qualifier and sign-off.

## Recommendations from the roadmap not yet on the site

| Recommendation | Status / next step |
| --- | --- |
| Five detailed case studies (context, challenge, approach, outputs, measurable outcomes) | Same structure as spec P05. Needs per-project content from delivery leads. Metrics stay gated under `project.metrics`. |
| "Geospatial for Africa" webinar series | Three real past sessions migrated (Insights → Events). Future sessions go in `content/events.json`. |
| OrionGIS product page with free trial | Lives on orionterrametrics.com. The corporate site links to it. |
| Procurement credibility (e-GP Kenya, UNGM, ISK membership) | Add to the Trust page once registrations are confirmed. Nothing is claimed until then. |
| Newsletter (2nd and last Monday, opened by the CEO) | Needs a subscription endpoint: part of the corporate API decision (T02). |
| Transactional keywords ("GIS services Kenya", "surveying company Nairobi", "drone mapping Kenya", "cloud GIS platform Africa") | Work them into existing titles, descriptions and copy (no separate keyword pages). Next copy pass, alongside the Search Console plan. |
| Academy | Value proposition only, with no course names or prices until verified (v2 §3). The current page complies. |
