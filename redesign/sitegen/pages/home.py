"""Homepage: spec 01 §4 (H01-H13) and 02 §4, in that order. No marquee, no auto-slider,
no invented statistics; unverified logos and metrics go through gate() (A02)."""
from ..core import *
from ..layout import *
from ..components import *

# H03 / 02 §4.4: four capability cards (heading, outcome, solution page, image from real project work)
CAPABILITIES = [
    ("Surveying & field intelligence", "Centimetre-accurate topographic, cadastral, engineering and UAV LiDAR surveys that designers, lenders and regulators can rely on.", "surveying", "roads", "LiDAR point cloud of a road interchange"),
    ("Earth observation", "Satellite and drone imagery turned into regular, validated measurements of land, crops, water and change over time.", "remote-sensing", "remote-sensing", "Satellite image of farmland and settlements"),
    ("GIS & spatial analytics", "Analysis that shows where to build, invest or deliver services, and who is affected, with the evidence attached.", "gis", "satellite", "Parcel boundaries mapped over aerial imagery"),
    ("Digital transformation", "Field reporting, asset registers and dashboards moved off paper and onto one live system your teams keep using.", "transformation", "prod-insights-qa", "Live reporting dashboard in Orion Insights"),
]
# H04 / 02 §4.5: six sectors. Proven = we have published projects in the sector.
SECTORS = [("Government", "government"), ("Infrastructure", "infrastructure"), ("Utilities", "energy"), ("Health", "health"), ("Agriculture", "agriculture"), ("Enterprise", None)]
# H05: featured case first (split), then two more
CASES = ["water-agency-asset-registry", "health-network-facility-reporting", "industrial-park-lidar"]
# H06 / 02 §4.7: tab copy exactly as specified
TECH_COPY = {"orionai": "AI-assisted spatial discovery, analysis and map creation.",
             "map-studio": "Create, analyse and share spatial projects.",
             "forms": "Collect, validate and synchronise field information.",
             "insights": "Monitor performance through interactive dashboards.",
             "data-hub": "Open and premium datasets, indexed and profiled for your projects."}
TECH_ORDER = ["orionai", "map-studio", "forms", "insights", "data-hub"]

def metric(p):
    return gate("project.metrics", f'<p class="case-metric"><b>{e(p[7])}</b> {e(p[8])}</p>')

def home():
    # H01 hero
    hero = f'''<section class="h-hero"><div class="h-hero-media">{img("ph-space", "The East African Rift Valley in Kenya seen from orbit", eager=True)}</div>
<div class="wrap h-hero-body"><p class="eyebrow-k">Orion TerraMetrics Africa Limited</p>
<h1>Spatial intelligence. Real-world impact.</h1>
<p class="h-lead">We combine geospatial engineering, Earth observation, artificial intelligence and enterprise technology to help organisations understand their world, manage complex operations and make better decisions.</p>
<div class="actions"><a class="btn btn-primary" href="{u('contact.html?type=project')}">Discuss your project</a><a class="btn btn-secondary btn-on-dark" href="{u('portfolio.html')}">Explore our work</a></div></div>
<p class="h-hero-cap">East African Rift Valley, Kenya. Illustrative image: NASA, public domain.</p></section>'''
    # H02 clients and partners: static, balanced, directly after the hero
    logos = "".join(f'<li><img src="{u("assets/logos/"+f)}" alt="{e(n)}" loading="lazy" height="56"></li>' for f, n in CLIENTS)
    logos_sec = gate("home.logos", f'<section class="h-logos" aria-labelledby="h-logos-h"><div class="wrap"><h2 id="h-logos-h" class="label">Clients and partners</h2><ul>{logos}</ul></div></section>')
    # H03 capabilities
    caps = "".join(f'<li class="cap"><a href="{u(SOLUTIONS[k]["file"])}"><figure>{img(im, alt)}</figure><h3>{e(t)}</h3><p>{e(d)}</p><span class="text-link">Explore {e(t[0].lower() + t[1:] if not t.startswith("GIS") else t)}</span></a></li>' for t, d, k, im, alt in CAPABILITIES)
    caps_sec = f'<section class="section" aria-labelledby="h-caps"><div class="wrap"><div class="sec-head"><h2 id="h-caps">From the field to the decision</h2><p>One team captures the data, analyses it and builds the systems that put it to work.</p></div><ul class="caps">{caps}</ul></div></section>'
    # H04 sectors
    def tile(name, key):
        if key:
            i = INDUSTRIES[key]; n = len(projects_for(key, "ind"))
            note = f"{n} published project{'s' if n != 1 else ''}" if n else "Potential applications"
            return f'<li><a class="stile" href="{u(i["file"])}">{img(i["img"], "")}<span class="stile-body"><b>{e(name)}</b><small>{e(note)}</small></span></a></li>'
        return f'<li><a class="stile" href="{u("industries.html#commercial")}">{img("ph-retail", "")}<span class="stile-body"><b>{e(name)}</b><small>Potential applications</small></span></a></li>'
    sectors_sec = f'<section class="section section-soft" aria-labelledby="h-sec"><div class="wrap"><div class="sec-head"><h2 id="h-sec">Solutions across industries</h2><p>Published projects show where we have delivered; other sectors describe how the same capabilities apply.</p><a class="text-link" href="{u("industries.html")}">All industries</a></div><ul class="stiles">{"".join(tile(n, k) for n, k in SECTORS)}</ul></div></section>'
    # H05 cases
    c0 = P[CASES[0]]
    feat = f'''<article class="case-feature"><figure>{img(c0[5], c0[1] + " deliverable")}</figure><div class="case-feature-body"><p class="meta">{e(INDUSTRIES[c0[4][0]]["name"])} · {e(SOLUTIONS[c0[3][0]]["name"])}</p><h3>{e(c0[1])}</h3>{metric(c0)}
<dl class="cdl"><dt>Challenge</dt><dd>A national agency needed one reliable record of its dams, treatment plants and service connections to plan maintenance and operations.</dd><dt>Outcome</dt><dd>A GIS asset registry and utility network model that now feeds the agency's dashboards and field operations.</dd></dl>
<a class="btn btn-secondary" href="{u("projects/"+c0[0]+".html")}">Read case study</a></div></article>'''
    more = "".join(f'<li><a class="case-card" href="{u("projects/"+P[s][0]+".html")}"><figure>{img(pimg(P[s]), P[s][1])}</figure><p class="meta">{e(INDUSTRIES[P[s][4][0]]["name"])}</p><h3>{e(P[s][1])}</h3>{metric(P[s])}<span class="text-link">Read case study</span></a></li>' for s in CASES[1:])
    cases_sec = f'<section class="section" aria-labelledby="h-cases"><div class="wrap"><div class="sec-head"><h2 id="h-cases">Engineering measurable impact</h2><a class="text-link" href="{u("portfolio.html")}">All projects</a></div>{feat}<ul class="case-more">{more}</ul></div></section>'
    # H06 technology tabs (accessible tablist, arrow keys, no autoplay)
    prods = {p[0]: p for p in PRODUCTS}
    tabs = "".join(f'<button role="tab" id="t-{k}" aria-controls="p-{k}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}">{e(prods[k][1])}</button>' for i, k in enumerate(TECH_ORDER))
    panels = "".join(f'<div class="tech-panel" role="tabpanel" id="p-{k}" aria-labelledby="t-{k}" tabindex="0"{"" if i==0 else " hidden"}><div class="tech-copy"><h3>{e(prods[k][1])}</h3><p class="tech-line">{e(TECH_COPY[k])}</p><p>{e(prods[k][4])}</p><a class="text-link on-dark" href="{COM}{prods[k][5]}" target="_blank" rel="noopener">{e(prods[k][1])} on OrionGIS<span class="sr-only"> (opens in a new tab)</span></a></div><figure class="tech-shot"><img src="{u("assets/img/"+prods[k][3]+".webp")}" alt="{e(prods[k][1])} screen in OrionGIS" loading="lazy" decoding="async"></figure></div>' for i, k in enumerate(TECH_ORDER))
    tech_sec = f'''<section class="section section-navy" aria-labelledby="h-tech"><div class="wrap"><div class="sec-head on-dark"><h2 id="h-tech">Technology built by Orion</h2><p>OrionGIS is the platform our engineers build and our projects are delivered on.</p><a class="btn btn-primary" href="{COM}" target="_blank" rel="noopener">Explore OrionGIS<span class="sr-only"> (opens in a new tab)</span></a></div>
<div class="tech" data-tabs><div class="tech-tabs" role="tablist" aria-label="OrionGIS products">{tabs}</div>{panels}</div></div></section>'''
    # H07 differentiation, each with evidence
    diff = gate("home.differentiation", f'''<ul class="diff">
<li><h3>Field-to-enterprise delivery</h3><p>The surveyors who capture the data and the engineers who build the system are one team, so accuracy carries through to the dashboard.</p><a class="text-link" href="{u("projects/county-health-intelligence-platform.html")}">Evidence: facility mapping to live dashboards</a></li>
<li><h3>Documented methodology</h3><p>Every engagement follows a defined sequence from site assessment and capture to quality checks and certified deliverables.</p><a class="text-link" href="{u("surveying.html")}">Evidence: our survey method</a></li>
<li><h3>Proprietary technology</h3><p>We design and engineer OrionGIS ourselves, so client programmes are not limited by someone else's product roadmap.</p><a class="text-link" href="{u("technology.html")}">Evidence: the OrionGIS platform</a></li>
<li><h3>Global standards, African context</h3><p>Open OGC standards (WMS, WFS) that work with QGIS and ArcGIS, combined with knowledge of how African institutions plan, procure and operate.</p><a class="text-link" href="{u("data-infrastructure.html")}">Evidence: our approach to spatial data infrastructure</a></li></ul>''')
    diff_sec = f'<section class="section" aria-labelledby="h-diff"><div class="wrap"><div class="sec-head"><h2 id="h-diff">Why organisations choose Orion</h2></div>{diff}</div></section>'
    # H08 company introduction
    about_sec = f'''<section class="section section-soft" aria-labelledby="h-about"><div class="wrap split-media"><figure>{img("about-team", "Orion TerraMetrics surveyor with a total station on an engineering survey")}</figure>
<div><h2 id="h-about">African expertise. Global perspective.</h2><p>Orion TerraMetrics Africa Limited is a geospatial technology and engineering company headquartered in Nairobi. Our surveyors, remote sensing analysts and software engineers work as one company, from field acquisition to the enterprise systems our clients run on.</p><p>Led by Godwin Murithi, Chief Executive Officer, and Nicholas Mutethia, Chief Operations Officer.</p>{gate("brand.claims", CREDENTIALS)}<a class="btn btn-secondary" href="{u("about.html")}">About our company</a></div></div></section>'''
    # H09 insights
    def post(r):
        cover = f'<img src="{u(r["cover"])}" alt="" loading="lazy">' if r["cover"] else ""
        return f'<li><a class="post-card" href="{u("blog/"+r["slug"]+"/")}"><figure>{cover}</figure><p class="meta">{e((r["categories"] or ["Article"])[0])} · <time datetime="{r["date"]}">{fdate(r["date"])}</time></p><h3>{e(r["title"])}</h3></a></li>'
    posts = "".join(post(r) for r in POSTS[:3])
    insights_sec = f'<section class="section" aria-labelledby="h-ins"><div class="wrap"><div class="sec-head"><h2 id="h-ins">Insights and perspectives</h2><a class="text-link" href="{u("blog/")}">All articles</a></div><ul class="posts">{posts}</ul></div></section>'
    # H10 careers, H11 partnerships
    pair = f'''<section class="section section-soft" aria-label="Careers and partnerships"><div class="wrap pair">
<div><h2>Build what matters</h2><p>We hire surveyors, GIS analysts, software engineers and AI specialists who want their work used on real projects, and we take students on attachment every year.</p><a class="btn btn-secondary" href="{u("careers.html")}">Explore careers</a></div>
<div><h2>Partner with Orion</h2><p>Technology firms, delivery partners, universities and development organisations work with us to reach new programmes and markets.</p><a class="btn btn-secondary" href="{u("partners.html#become")}">Become a partner</a></div></div></section>'''
    # H12 final conversion band
    band = f'''<section class="band" aria-labelledby="h-band"><div class="wrap band-grid"><div><h2 id="h-band">Let's discuss your next project</h2><p>From a single site survey to a national programme, tell us what you need to achieve.</p></div>
<div class="actions"><a class="btn btn-primary" href="{u("contact.html?type=project")}">Discuss your project</a><a class="btn btn-secondary btn-on-dark" href="{u("contact.html?type=proposal")}">Request a proposal</a></div></div></section>'''
    body = hero + logos_sec + caps_sec + sectors_sec + cases_sec + tech_sec + diff_sec + about_sec + insights_sec + pair + band
    page("index.html", "Orion TerraMetrics | Spatial intelligence. Real-world impact.", "Orion TerraMetrics combines geospatial engineering, Earth observation, artificial intelligence and enterprise technology for governments, enterprises and development institutions.", body, "Home", True)
