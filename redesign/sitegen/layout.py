"""Site chrome: navigation, header, footer, contact channels and the page() document shell."""
from .core import *

# ------------------------------------------------------------------ navigation (spec 02 §3; only destinations with content)
S, I = SOLUTIONS, INDUSTRIES
def _s(k, d=None): return (S[k]["name"], d or S[k]["short"], S[k]["file"])
def _i(label, k, d=None): return (label, d or I[k]["short"], I[k]["file"])
NAV = [
 ("Solutions", "Engineering, intelligence and professional services, delivered by one team.", "solutions.html", [
   ("Engineering and acquisition", [_s("surveying"), _s("remote-sensing")]),
   ("Intelligence and systems", [_s("gis"), _s("transformation"), _s("data-infrastructure")]),
   ("Professional services", [_s("consulting"), ("Training & capacity building", "Professional and corporate geospatial training.", "courses.html")])]),
 ("Industries", "Sector pages describe proven work where we have it, and potential applications where we do not yet.", "industries.html", [
   ("Public sector", [_i("Government", "government"), _i("Infrastructure & engineering", "infrastructure"), _i("Health", "health"), _i("Development", "development"), _i("Education", "education")]),
   ("Commercial", [_i("Banking & insurance", "banking"), _i("Retail", "retail"), _i("Real estate", "real-estate"), _i("Telecommunications", "telecoms")]),
   ("Natural resources", [_i("Agriculture", "agriculture"), _i("Energy & utilities", "energy"), _i("Environment", "environment"), _i("Mining", "mining"), _i("Transport & logistics", "logistics")])]),
 ("Technology", "OrionGIS and the technology Orion engineers in-house.", "technology.html", [
   ("OrionGIS ecosystem", [("Orion AI", "AI-assisted spatial discovery, analysis and map creation.", "technology.html#orionai"), ("Map Studio", "Create, analyse and share spatial projects.", "technology.html#map-studio"), ("Orion Collect", "Collect, validate and synchronise field information.", "technology.html#forms"), ("Orion Insights", "Monitor performance through interactive dashboards.", "technology.html#insights"), ("Orion SDH", "Discover and access spatial datasets.", "technology.html#data-hub")]),
   ("Enterprise technology", [("Spatial data infrastructure", "Catalogues, metadata, interoperability and governance.", "data-infrastructure.html"), ("Enterprise integration", "QGIS, OGC services, APIs and deployment options.", "technology.html#integration")]),
   ("Innovation", [("Research & development", "GeoAI, cartography and open data at scale.", "research.html")])]),
 ("Our work", "Projects delivered for public institutions, utilities, health networks and companies.", "portfolio.html", [
   ("Project experience", [("All projects", "Every published project, filterable.", "portfolio.html"), ("Featured case studies", "Selected engagements in depth.", "portfolio.html#featured")]),
   ("Explore by capability", [("Engineering", "Surveying and UAV LiDAR projects.", "portfolio.html#surveying"), ("Digital transformation", "Registries, reporting and dashboards.", "portfolio.html#transformation"), ("Earth observation", "Satellite and drone monitoring.", "portfolio.html#remote-sensing")]),
   ("Relationships", [("Clients", "Institutions we work with.", "clients.html"), ("Partners", "Technology, delivery and institutional partners.", "partners.html")])]),
 ("Insights", "Articles, research, news and training from Orion.", "insights.html", [
   ("Knowledge", [("Articles", "Writing from the people who do the work.", "blog/"), ("Research & publications", "Published research by our people.", "research.html#publications")]),
   ("Corporate updates", [("Newsroom", "Company announcements.", "newsroom.html"), ("Events & webinars", "Where to meet our team.", "insights.html#events"), ("Media enquiries", "Interviews, comment and speakers.", "newsroom.html#media")]),
   ("Professional development", [("Orion Academy", "Geospatial training.", "courses.html"), ("Available courses", "Courses open for enrolment.", "courses.html#courses")])]),
 ("Company", "Who we are and how to work with us.", "about.html", [
   ("About Orion", [("Company overview", "What we do and how we work.", "about.html"), ("Our story", "Where we came from.", "about.html#story"), ("Leadership", "The people accountable for our work.", "leadership.html"), ("Mission & values", "What we stand for.", "about.html#mission")]),
   ("Work with us", [("Careers", "Roles and career pathways.", "careers.html"), ("Internships & attachments", "Placements for students and graduates.", "internships.html"), ("Strategic partnerships", "Collaborate with Orion.", "partners.html")]),
   ("Corporate information", [("Responsibility", "Open data, skills and public-interest work.", "responsibility.html"), ("Trust & governance", "Security, privacy and ethics.", "trust.html"), ("Office & contact", "Head office and contact details.", "contact.html#office")])]),
]

def _href(x): return x if x.startswith("http") else u(x)
def _section_of(path):
    """Top-level menu that owns the current page, for aria-current on the menu button."""
    for i, (label, intro, hub, groups) in enumerate(NAV):
        targets = {hub} | {it[2].split("#")[0] for g, items in groups for it in items}
        if path in targets or (path.startswith("projects/") and hub == "portfolio.html") or (path.startswith("blog/") and hub == "insights.html"): return i
    return None

def mega(i, label, intro, hub, groups, path):
    cols = "".join(f'<div class="mega-col"><p class="mega-group" id="mg{i}-{j}">{e(g)}</p><ul aria-labelledby="mg{i}-{j}">' + "".join(
        f'<li><a href="{_href(it[2])}"{" aria-current=page" if it[2] == path else ""}><b>{e(it[0])}</b><span>{e(it[1])}</span></a></li>' for it in items) + "</ul></div>" for j, (g, items) in enumerate(groups))
    cur = ' data-current="true"' if _section_of(path) == i else ""
    return f'''<li><button class="nav-top" type="button" aria-expanded="false" aria-controls="mega{i}"{cur}>{e(label)}</button>
<div class="mega" id="mega{i}"><div class="wrap mega-inner"><div class="mega-intro"><p class="mega-title">{e(label)}</p><p>{e(intro)}</p><a class="text-link" href="{u(hub)}"{" aria-current=page" if hub == path else ""}>{e(label)} overview</a></div><div class="mega-cols">{cols}</div></div></div></li>'''

def header(path=""):
    menus = "".join(mega(i, *n, path) for i, n in enumerate(NAV))
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="utility"><div class="wrap"><ul><li><a href="{u('careers.html')}">Careers</a></li><li><a href="{u('newsroom.html')}">Newsroom</a></li><li><a href="{u('partners.html')}">Partners</a></li><li><a href="{u('contact.html')}">Contact</a></li><li><a class="ext" href="{COM}" target="_blank" rel="noopener">OrionGIS<span class="sr-only"> (opens in a new tab)</span></a></li></ul></div></div>
<header class="site-header"><div class="wrap header-row">
<a class="brand" href="{u('')}"><img src="{u('assets/OrionLogo.svg')}" alt="Orion TerraMetrics home" width="104" height="40"></a>
<nav class="main-nav" id="main-nav" aria-label="Main"><ul class="nav">{menus}</ul><a class="btn btn-primary drawer-cta" href="{u('contact.html')}">Talk to an expert</a></nav>
<div class="header-actions"><button class="icon-btn" type="button" data-search aria-label="Search the site">{ico('search')}</button><a class="btn btn-primary btn-sm header-cta" href="{u('contact.html')}">Talk to an expert</a><button class="icon-btn menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="main-nav">{ico('menu')}</button></div>
</div></header>
<div class="search-panel" role="dialog" aria-modal="true" aria-labelledby="q-label" hidden><div class="search-box"><div class="search-top"><label for="q" id="q-label">Search Orion TerraMetrics</label><button type="button" class="search-close" data-search-close>Close</button></div><input id="q" type="search" placeholder="Services, sectors, projects, careers…" autocomplete="off" aria-describedby="q-count"><p class="search-count" id="q-count" role="status" aria-live="polite"></p><ul class="search-results"></ul></div></div>'''

def footer():
    col = lambda t, items: f'<div class="foot-col"><h2>{t}</h2><ul>' + "".join(f'<li><a href="{_href(x)}">{e(l)}</a></li>' for l, x in items) + "</ul></div>"
    return f'''<footer class="site-footer"><div class="wrap"><div class="foot-top">
<div class="foot-brand"><img src="{u('assets/OrionLogo.svg')}" alt="Orion TerraMetrics" width="110" height="42" loading="lazy"><p>Orion TerraMetrics Africa Limited is a geospatial technology and engineering company headquartered in Nairobi, and the developer of OrionGIS.</p></div>
{col("Company",[("About us","about.html"),("Leadership","leadership.html"),("Responsibility","responsibility.html"),("Trust & governance","trust.html")])}
{col("Capabilities",[(s["name"],s["file"]) for s in SOLUTIONS.values()])}
{col("Industries",[("Government","government.html"),("Infrastructure","Civil-Engineering.html"),("Health","health.html"),("Energy & utilities","energy-utilities.html"),("Agriculture","agriculture.html"),("All industries","industries.html")])}
{col("Work",[("All projects","portfolio.html"),("Clients","clients.html"),("Partners","partners.html"),("Technology","technology.html")])}
{col("Resources",[("Articles","blog/"),("Research","research.html"),("Newsroom","newsroom.html"),("Events","insights.html#events"),("Site directory","directory.html")])}
{col("Careers & Academy",[("Careers","careers.html"),("Internships","internships.html"),("Orion Academy","courses.html")])}
<div class="foot-col"><h2>Contact</h2><address><p>{e(ADDRESS)}</p><p><a href="tel:+254799882124">{PHONE1}</a><br><a href="tel:+254729212061">{PHONE2}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></address><p><a href="{u('contact.html?type=project')}">Discuss your project</a></p><p><a href="{COM}" target="_blank" rel="noopener">OrionGIS<span class="sr-only"> (opens in a new tab)</span></a></p></div>
</div><div class="foot-bottom"><p>© 2026 Orion TerraMetrics Africa Limited. All rights reserved.</p><ul><li><a href="{u('privacy.html')}">Privacy</a></li><li><a href="{u('cookies.html')}">Cookies</a></li><li><a href="{u('terms.html')}">Terms</a></li><li><a href="{u('accessibility.html')}">Accessibility</a></li><li><a href="{u('security.html')}">Security</a></li><li><a href="{u('ethics.html')}">Ethics</a></li></ul></div></div></footer>'''

# ------------------------------------------------------------------ contact channels + solution finder concierge
WA = "254799882124"
def channels(cls="channels"):
    return f'<p class="{cls}"><span>Or reach us now:</span> <a href="https://wa.me/{WA}?text=Hello%20Orion%20TerraMetrics" target="_blank" rel="noopener">WhatsApp</a> <a href="tel:+254799882124">Call {PHONE1}</a> <a href="mailto:{EMAIL}">Email</a></p>'
def contact_launcher():
    return f"""<div class="launch"><button class="launch-btn" aria-expanded="false" aria-controls="launch-panel"><span>Talk to us</span></button>
<div class="launch-panel" id="launch-panel" hidden><p class="lp-h">How would you like to reach us?</p>
<a href="https://wa.me/{WA}?text=Hello%20Orion%20TerraMetrics%2C%20I%27d%20like%20to%20talk%20about%20" target="_blank" rel="noopener"><b>WhatsApp</b><span>Chat with our team now</span></a>
<a href="tel:+254799882124"><b>Call</b><span>{PHONE1} · Mon to Fri, 8:00 to 17:00 EAT</span></a>
<a href="{u('contact.html?type=consultation')}"><b>Book a consultation</b><span>45 minutes with a specialist</span></a>
<a href="{u('contact.html?type=proposal')}"><b>Request a proposal</b><span>Send terms of reference or an RFP</span></a>
<a href="mailto:{EMAIL}"><b>Email</b><span>{EMAIL}</span></a></div></div>"""

# ------------------------------------------------------------------ document shell
def canonical_path(path):
    return "" if path == "index.html" else (path[:-10] if path.endswith("/index.html") else path)

_CRUMB = re.compile(r'<nav class="crumbs" aria-label="Breadcrumb">(.*?)</nav>', re.S)
_HERO = re.compile(r'assets/img/([\w-]+)\.webp')
def _breadcrumb_ld(body, canonical):
    m = _CRUMB.search(body)
    if not m: return None
    items, pos = [], 1
    for href, label in re.findall(r'(?:<a href="([^"]+)">|<span>)(.*?)(?:</a>|</span>)', m.group(1)):
        url = SITE + href[len(BASE):] if href else canonical
        items.append({"@type":"ListItem","position":pos,"name":H.unescape(label),"item":url}); pos += 1
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":items}

def og_image(body):
    """Page-specific social image: the 1200x630 crop of the page's own hero image when one exists (R06)."""
    m = _HERO.search(body)
    name = m.group(1) if m and (ROOT/"assets/og"/(m.group(1)+".jpg")).exists() else "default"
    return SITE + "assets/og/" + name + ".jpg"

def page(path, title, desc, body, cat="Page", featured=False, keywords="", index=True, ld_extra=None):
    """Render one page. index=False marks internal, error and confirmation pages: noindex and out of the sitemap."""
    canonical = SITE + canonical_path(path)
    full = title if path == "index.html" else f"{title} | Orion TerraMetrics"
    org = {"@context":"https://schema.org","@type":"Organization","name":"Orion TerraMetrics Africa Limited","url":SITE,"logo":SITE+"assets/OrionLogo.png","email":EMAIL,"telephone":PHONE1,"address":{"@type":"PostalAddress","streetAddress":"GMC Mansion, 1st Floor, Mukhtar Dadah Street","addressLocality":"Nairobi","addressCountry":"KE"},"sameAs":[COM]}
    lds = [org] if path == "index.html" else [{"@context":"https://schema.org","@type":"WebPage","name":title,"description":desc,"url":canonical,"isPartOf":{"@type":"WebSite","name":"Orion TerraMetrics","url":SITE}}]
    bc = _breadcrumb_ld(body, canonical)
    if bc: lds.append(bc)
    if ld_extra: lds.append(ld_extra)
    robots = '<meta name="robots" content="noindex,nofollow">' if (PREVIEW or not index) else ''
    ldh = "".join(f'<script type="application/ld+json">{json.dumps(x).replace("</","<\\/")}</script>' for x in lds)
    doc = f'''<!doctype html><html lang="en-KE" data-base="{BASE}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canonical}">
{robots}<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="{"article" if cat=="Article" else "website"}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{og_image(body)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{u('assets/favicon.png')}"><link rel="apple-touch-icon" href="{u('assets/apple-touch-icon.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@600;700;800&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{u('assets/site.css')}">{ldh}</head>
<body>{header(path)}<main id="main">{body}</main>{footer()}{contact_launcher()}{'<a class="preview-flag" href="'+u('proposal.html')+'">Preview · read the proposal</a>' if PREVIEW else ''}<script src="{u('assets/site.js')}" defer></script></body></html>'''
    PAGES.append((path, title, desc, cat, featured, keywords, doc, index))
