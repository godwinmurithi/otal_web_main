from ..core import *
from ..layout import *
from ..components import *

def proposal():
    rows = [("Bentley Systems","Behind the world's infrastructure","Products · Industries · Company; trust portal","Named case studies with hard numbers; trust centre as a destination"),
            ("Esri","Comprehensive geospatial platform","AI assistant above the hero","AI up front; frank trust statements"),
            ("Fugro","Creating a safe and liveable world","Industries · Expertise · Careers · Investors · News · About","Purpose-led identity; dated case studies; leadership, history and careers on the home page"),
            ("Woolpert","Global resources. End-to-end solutions.","About · Industries · Solutions · Products · Projects · Careers · Regions","Services firm with its own products; an Africa region; industries and solutions as two menus"),
            ("Trimble","Confidence at every turn","Platform · Customer stories · About","Platform-first; numbers tied to named customers; 'Experts lead, AI accelerates'; partner and support CTAs"),
            ("Leica Geosystems (Hexagon)","When it has to be right","Industries · Products · Services · About","Compliance and standards hub; events and newsroom; core values"),
            ("Planet, Palantir, Accenture","(benchmarked by Codex)","Careers subsystems, R&D, responsible AI","Mission-led recruitment; research and responsible AI pages")]
    tr = "".join(f"<tr><td><b>{e(a)}</b></td><td>“{e(b)}”</td><td>{e(c)}</td><td>{e(d)}</td></tr>" for a,b,c,d in rows)
    body = phero("Proposal · 27 November 2026","The Orion TerraMetrics corporate website, for the next five years.","Research, structure and engineering choices behind this preview. Everything here is a working page; nothing is live on orionterrametrics.co.ke yet.",[("Proposal",None)])
    body += f'''<section class="section"><div class="wrap prose" style="max-width:980px">
<h2>The recommendation in one paragraph</h2><p>Orion TerraMetrics is unusual: it delivers survey, GIS and data programmes in the field <i>and</i> builds its own AI-native platform, OrionGIS. Fugro and Woolpert win on delivery; Trimble and Esri win on platform. The corporate site should show both, with OrionGIS presented as Orion's own technology and every product journey handed to orionterrametrics.com. It must read as a company that will still make sense at five times its size: sector teams, regions, a careers engine and a trust centre, without claiming anything it cannot support.</p>
<h2>What the leading enterprise sites do (opened 24 and 27 November 2026)</h2>
<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.92rem"><thead><tr style="text-align:left;border-bottom:2px solid var(--line)"><th>Company</th><th>Hero line</th><th>Navigation</th><th>What we adopt</th></tr></thead><tbody>{tr}</tbody></table></div>
<p class="muted">hexagon.com and palantir.com refused automated reading; Leica Geosystems stands in for Hexagon.</p>
<h2>Decisions built into this preview</h2><ul class="checks">
<li><b>Identity first.</b> One line about who Orion is (“The AI-native geospatial company”), two calls to action, audience paths in the hero.</li>
<li><b>Six menus</b> that scale: Solutions, Industries, Technology, Our work, Insights, Company, plus a utility bar (Careers, Newsroom, Partners, Contact, OrionGIS ↗) and one constant “Talk to an expert”.</li>
<li><b>Proof as named client + number</b> on every case study, kept exactly as the current site states them.</li>
<li><b>OrionGIS is our technology, not a second product site.</b> No sign-up, pricing or dashboards here; every product link goes to orionterrametrics.com.</li>
<li><b>Careers, partners, Academy and trust are subsystems</b>, each with its own form, ready for vacancies and policies without redesign.</li>
<li><b>Nothing invented.</b> No vacancies, events, certificates, testimonials or staff counts. The ISO claim, the 5 vs 20 years and 500 vs 5,000 projects conflicts, and the template testimonials are removed.</li></ul>
<h2>Built to convert</h2><table style="width:100%;border-collapse:collapse;font-size:.92rem"><tbody>
<tr><td><b>Government</b></td><td>Industry page → case study → Book a consultation</td></tr><tr><td><b>Enterprise and utilities</b></td><td>Solution page → projects → Request a proposal</td></tr><tr><td><b>NGOs and donors</b></td><td>Health and development → county health spotlight → Discuss a project</td></tr><tr><td><b>Partners and universities</b></td><td>Partners → Become a partner form</td></tr><tr><td><b>Job seekers and students</b></td><td>Careers → pathways → talent pool or internship form</td></tr><tr><td><b>Learners</b></td><td>Academy → free QGIS course → Enrol</td></tr><tr><td><b>Software users</b></td><td>Hero, Technology and footer → OrionGIS ↗</td></tr></tbody></table>
<p>Every form sends a real message to {EMAIL} through the OrionGIS mail service, with a honeypot spam guard and a confirmation on screen. The form chooses its type from the link that opened it, so analytics can measure each journey.</p>
<h2>Built to stay up</h2><ul class="checks"><li>Static pages served straight from nginx: no database or container to fail, and an OrionGIS deploy cannot take the company site down.</li><li>Light pages: system-independent fonts with swap, WebP images with lazy loading, about 10 KB of JavaScript.</li><li>WCAG 2.2 AA target: keyboard menus, visible focus, skip link, labelled forms, reduced-motion support.</li><li>SEO carried over: every indexed URL (index.html, surveying.html, GIS.html, Remote-Sensing.html, Civil-Engineering.html, Utilities.html, portfolio.html, courses.html, enroll.html, Godwin-Murithi.html…) keeps its address; retired template pages redirect.</li></ul>
<h2>What comes after the design is approved</h2><ol><li>Content sign-off: the verification register in the repository lists every claim that needs management approval.</li><li>Administration: a Company site editor in Orion Central for news, projects, vacancies and enquiries, with roles and an audit log, instead of a separate CMS.</li><li>Recruitment: vacancies with closing dates and secure CV upload.</li><li>Cutover to orionterrametrics.co.ke, with the WordPress blog migrated and 301 redirects.</li></ol>
</div></section>'''
    page("proposal.html","Website proposal","Research, structure and engineering decisions behind the new Orion TerraMetrics corporate website.", body, "Proposal", index=False)

def directory():
    groups = {}
    for p in PAGES:
        if not p[7]: continue
        groups.setdefault(p[3], []).append(p)
    out = "".join(f'<div><h3>{e(g)}</h3><ul>' + "".join(f'<li><a href="{u(p[0])}">{e(p[1])}</a></li>' for p in sorted(ps, key=lambda x: x[1])) + "</ul></div>" for g, ps in groups.items())
    page("directory.html","Site directory","Every page on the Orion TerraMetrics website.", phero("Directory","Site directory","Every page on this website.",[("Directory",None)])+f'<section class="section"><div class="wrap grid g4">{out}</div></section>', "Directory")

def notfound():
    page("404.html","Page not found","The page you were looking for is not here.", phero("Error 404","We could not find that page.","It may have moved when we rebuilt the site. Try search, the site directory or one of these.",[("Not found",None)])+f'<section class="section"><div class="wrap grid g4"><a class="card" href="{u("solutions.html")}"><h3>Solutions</h3></a><a class="card" href="{u("portfolio.html")}"><h3>Our work</h3></a><a class="card" href="{u("directory.html")}"><h3>Site directory</h3></a><a class="card" href="{u("contact.html")}"><h3>Contact us</h3></a></div></section>', "Error", index=False)

def styleguide():
    """D03 component reference: preview builds only, noindex, never in production or the sitemap."""
    if not PREVIEW: return
    sw = "".join(f'<li><span style="display:block;height:64px;border-radius:4px;border:1px solid var(--border);background:{v}"></span><b>{n}</b><br><code>{v}</code></li>' for n, v in [("Navy","#07334f"),("Deep navy","#04253a"),("Brand green","#0e9637"),("Action green","#0a7a2c"),("Gold","#d4af37"),("Surface","#f4f7f9"),("Border","#dfe5eb"),("White","#ffffff")])
    body = phero("System", "Style guide", "Tokens and components with their states (D03). Preview only: excluded from production and search.", [("Style guide", None)])
    body += f'''<section class="section"><div class="wrap">
<h2>Colour</h2><ul class="g4 grid" style="list-style:none;padding:0">{sw}</ul>
<h2 style="margin-top:var(--s10)">Type</h2><p style="font:800 var(--h1-home)/1.1 var(--font-h);color:var(--text);margin:0">Homepage H1</p><p style="font:800 var(--h1)/1.15 var(--font-h);color:var(--text)">Interior H1</p><p style="font:800 var(--h2)/1.2 var(--font-h);color:var(--text)">Heading 2</p><p style="font:700 var(--h3)/1.3 var(--font-h);color:var(--text)">Heading 3</p><p style="font-size:var(--intro)">Intro paragraph, 17 to 19 px.</p><p>Body text, 16 px with 1.6 line height. <a href="#buttons">An inline link</a> is underlined.</p><p class="meta">Metadata, 13 px</p>
<h2 id="buttons" style="margin-top:var(--s10)">Buttons and links</h2>
<div class="actions"><a class="btn btn-primary" href="#buttons">Primary</a><a class="btn btn-secondary" href="#buttons">Secondary</a><button class="btn btn-primary" disabled>Disabled</button><button class="btn btn-primary" aria-busy="true" disabled>Sending…</button><a class="text-link" href="#buttons">Text link</a></div>
<p class="muted" style="margin-top:var(--s3)">States: hover darkens or fills; keyboard focus shows a 3 px gold outline; disabled is 60% opacity with a progress cursor.</p>
<div style="background:var(--navy);padding:var(--s6);margin-top:var(--s4);border-radius:4px" class="actions"><a class="btn btn-primary" href="#buttons">Primary on dark</a><a class="btn btn-secondary btn-on-dark" href="#buttons">Secondary on dark</a></div>
<h2 style="margin-top:var(--s10)">Form controls</h2>
<form class="form" novalidate><div class="field"><label for="sg-a">Default field</label><input id="sg-a"></div><div class="field invalid"><label for="sg-b">Field with error</label><input id="sg-b" aria-invalid="true" aria-describedby="sg-b-e"><div class="err" id="sg-b-e">Enter a valid email address.</div></div>
<div class="field"><label for="sg-c">Select</label><select id="sg-c"><option>Option</option></select></div><div class="field"><label for="sg-d">Disabled</label><input id="sg-d" disabled value="Not editable"></div>
<fieldset class="full" style="border:0;padding:0;margin:0"><legend>Radio choice</legend><div class="choice"><label><input type="radio" name="sg" checked> Selected</label><label><input type="radio" name="sg"> Option</label></div></fieldset>
<div class="form-status ok full">Success message after the server accepts a submission.</div><div class="form-status bad full">Error message that says what to do next.</div></form>
<h2 style="margin-top:var(--s10)">Notices and approvals</h2><p class="notice">Notice: information the reader should not miss.</p>{gate("styleguide.demo", "<p>Unapproved content: dashed gold outline in preview, omitted in production.</p>")}
<h2 style="margin-top:var(--s10)">Accordion</h2><details class="faq"><summary>Question</summary><p>Answer.</p></details>
<h2 style="margin-top:var(--s10)">Tabs</h2>
<div class="sg-tabs" data-tabs><div role="tablist" aria-label="Example tabs"><button type="button" role="tab" id="sgt-1" aria-controls="sgp-1" aria-selected="true">Overview</button><button type="button" role="tab" id="sgt-2" aria-controls="sgp-2" aria-selected="false" tabindex="-1">Deliverables</button><button type="button" role="tab" id="sgt-3" aria-controls="sgp-3" aria-selected="false" tabindex="-1">FAQs</button></div>
<div role="tabpanel" id="sgp-1" aria-labelledby="sgt-1" tabindex="0"><p>Arrow keys move between tabs; only the selected tab is in the Tab order.</p></div><div role="tabpanel" id="sgp-2" aria-labelledby="sgt-2" tabindex="0" hidden><p>Second panel.</p></div><div role="tabpanel" id="sgp-3" aria-labelledby="sgt-3" tabindex="0" hidden><p>Third panel.</p></div></div>
<h2 style="margin-top:var(--s10)">Filters</h2>
<form class="sg-filters"><fieldset class="pf-group"><legend>Sector</legend><label><input type="checkbox" checked> Health <span class="n">(4)</span></label><label><input type="checkbox"> Infrastructure <span class="n">(9)</span></label><label><input type="checkbox" disabled> Mining <span class="n">(0)</span></label></fieldset>
<div class="pf-bar"><p class="pf-count" role="status">4 projects</p><button type="button" class="btn btn-secondary btn-sm">Clear all filters</button></div></form>
<h2 style="margin-top:var(--s10)">Pagination</h2>
<nav class="pager" aria-label="Pagination example"><a href="#sg-pager" rel="prev">Previous</a><a href="#sg-pager">1</a><a href="#sg-pager" aria-current="page">2</a><a href="#sg-pager">3</a><a href="#sg-pager" rel="next">Next</a></nav>
<p class="muted" id="sg-pager">For long archives only. Directories with few items (portfolio, vacancies) show everything with filters instead.</p>
<h2 style="margin-top:var(--s10)">Table</h2>
<div class="table-wrap" role="region" aria-label="Example table" tabindex="0"><table class="data-table"><caption>Deliverables by method (example)</caption><thead><tr><th scope="col">Method</th><th scope="col">Typical output</th><th scope="col">Format</th></tr></thead><tbody><tr><th scope="row">UAV photogrammetry</th><td>Orthomosaic</td><td>GeoTIFF</td></tr><tr><th scope="row">LiDAR</th><td>DSM, DTM</td><td>LAS, GeoTIFF</td></tr><tr><th scope="row">Topographic survey</th><td>Contours, features</td><td>DWG, SHP</td></tr></tbody></table></div>
<h2 style="margin-top:var(--s10)">File upload</h2>
<form class="form" novalidate><div class="field full"><label for="sg-f">CV (PDF or Word, up to 5 MB)</label><input id="sg-f" type="file" accept=".pdf,.doc,.docx" aria-describedby="sg-f-h"><p class="hint" id="sg-f-h">Stored privately and seen only by the hiring team. Upload needs the corporate backend (T02), so the live forms do not offer it yet.</p></div><div class="field full invalid"><label for="sg-g">Upload with error</label><input id="sg-g" type="file" aria-invalid="true" aria-describedby="sg-g-e"><div class="err" id="sg-g-e">That file is over 5 MB. Choose a smaller file.</div></div></form>
<h2 style="margin-top:var(--s10)">Dialog</h2>
<p>Dialogs trap focus, close on Escape and return focus to the control that opened them. <button type="button" class="btn btn-secondary btn-sm" data-search>Open the search dialog</button></p>
<h2 style="margin-top:var(--s10)">Empty state</h2><div class="card"><p style="margin:0"><b>No vacancies are open right now.</b> An empty state says what is missing and what to do instead.</p></div>
</div></section>'''
    page("styleguide.html", "Style guide", "Design tokens and component states for the Orion TerraMetrics corporate site (preview only).", body, "System", index=False)
