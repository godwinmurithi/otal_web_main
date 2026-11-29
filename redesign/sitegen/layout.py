"""Site chrome: navigation, header, footer, contact channels and the page() document shell."""
from .core import *

# ------------------------------------------------------------------ navigation
NAV = [
 ("Solutions","Field data, analysis and platforms, delivered end to end.","solutions.html",[("Services",[(s["name"],s["short"],s["file"]) for s in SOLUTIONS.values()])]),
 ("Industries","Any organisation whose decisions depend on place.","industries.html",[("Public sector and infrastructure",[(i["name"],i["short"],i["file"]) for i in INDUSTRIES.values() if i["group"]=="public"]),("Enterprise and markets",[(i["name"],i["short"],i["file"]) for i in INDUSTRIES.values() if i["group"]=="commercial"])]),
 ("Technology","OrionGIS: the AI-powered geospatial workspace.","technology.html",[("Platform",[("OrionGIS workspace","Ask, map, collect and report in one AI-powered workspace.","technology.html"),("OrionAI and GeoAI","Plain-language questions, finished and explained answers.","technology.html#orionai"),("Spatial data infrastructure","Geoportals, registries and open data at scale.","data-infrastructure.html")]),("Engineering",[("Integration","QGIS, OGC services, APIs and Orion Collect.","technology.html#integration"),("Research and innovation","What our R&D team is working on.","research.html"),("Visit OrionGIS ↗","Sign in or start free at orionterrametrics.com.",COM)])]),
 ("Our work","Projects delivered for governments, utilities, health networks and businesses.","portfolio.html",[("Evidence",[("Project portfolio","Every published project, filterable by service and sector.","portfolio.html"),("Case study: national water agency","Asset registry and network model for 5 dams and 12 treatment plants.","projects/water-agency-asset-registry.html"),("Case study: county health services","178 facilities mapped into live executive dashboards.","projects/county-health-intelligence-platform.html")]),("Relationships",[("Clients and partners","Institutions we work with.","clients.html"),("Partner with us","Technology, delivery and institutional partnerships.","partners.html")])]),
 ("Insights","News, perspectives, research and events from Orion.","insights.html",[("Read",[("Newsroom","Company and product news.","newsroom.html"),("Blog","Articles from the people who do the work.","blog/"),("Research and publications","Published research by our people.","research.html#publications")]),("Learn",[("Orion Academy","Professional and corporate geospatial training.","courses.html"),("Events and webinars","Where to meet our team.","insights.html#events")])]),
 ("Company","Who we are, how we work and where we are going.","about.html",[("Who we are",[("About Orion TerraMetrics","Our story, mission and values.","about.html"),("Leadership","The people accountable for our work.","leadership.html"),("Locations","Nairobi head office and where we work.","contact.html#office")]),("Beyond business",[("Careers","Build technology that shapes how the world sees itself.","careers.html"),("Corporate responsibility","Open data, skills and public-interest work.","responsibility.html"),("Trust and governance","Security, privacy, ethics and policies.","trust.html")])]),
]

def mega(i, label, intro, hub, groups):
    cols = ""
    for g, items in groups:
        cols += f'<div><div class="mega-group">{e(g)}</div>' + "".join(
            f'<a href="{it[2] if it[2].startswith("http") else u(it[2])}"{" target=_blank rel=noopener" if it[2].startswith("http") else ""}><b>{e(it[0])}</b><span>{e(it[1])}</span></a>' for it in items) + "</div>"
    return f'''<li><button class="nav-top" aria-expanded="false" aria-controls="mega{i}">{e(label)}</button>
<div class="mega" id="mega{i}"><div class="wrap"><div class="mega-intro"><h3>{e(label)}</h3><p>{e(intro)}</p><a class="arrow-link" href="{u(hub)}">{e(label)} overview</a></div><div class="mega-cols">{cols}</div></div></div></li>'''

def header():
    menus = "".join(mega(i, *n) for i, n in enumerate(NAV))
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="utility"><div class="wrap"><a href="{u('careers.html')}">Careers</a><a href="{u('newsroom.html')}" class="hide-sm">Newsroom</a><a href="{u('partners.html')}" class="hide-sm">Partners</a><a href="{u('contact.html')}">Contact</a><a class="ext" href="{COM}" target="_blank" rel="noopener">OrionGIS ↗</a></div></div>
<header class="site-header"><div class="wrap">
<a class="brand" href="{u('')}" aria-label="Orion TerraMetrics home"><img src="{u('assets/OrionLogo.svg')}" alt="Orion TerraMetrics" width="104" height="40"></a>
<nav aria-label="Main"><ul class="nav">{menus}<li class="mobile-only"><a class="btn btn-primary" href="{u('contact.html')}">Talk to an expert</a></li></ul></nav>
<div class="header-actions"><button class="icon-btn" data-search aria-label="Search the site">{ico('search')}</button><a class="btn btn-primary btn-sm" href="{u('contact.html')}">Talk to an expert</a><button class="icon-btn menu-toggle" aria-label="Menu" aria-expanded="false">{ico('menu')}</button></div>
</div></header>
<div class="search-panel" role="dialog" aria-modal="true" aria-label="Search"><div class="search-box"><label for="q" class="eyebrow">Search Orion TerraMetrics</label><input id="q" type="search" placeholder="Services, sectors, projects, careers…" autocomplete="off"><ul class="search-results"></ul></div></div>'''

def footer():
    col = lambda t, items: f'<div><h4>{t}</h4><ul>' + "".join(f'<li><a href="{x if x.startswith("http") else u(x)}">{e(l)}</a></li>' for l, x in items) + "</ul></div>"
    return f'''<footer class="site-footer"><div class="wrap"><div class="foot-top">
<div class="foot-brand"><img src="{u('assets/OrionLogo.svg')}" alt="Orion TerraMetrics" width="110" height="42"><p>Orion TerraMetrics Africa Limited is an AI-native geospatial company headquartered in Nairobi and maker of OrionGIS, the AI-powered geospatial workspace.</p><p>{e(ADDRESS)}<br><a href="tel:+254799882124">{PHONE1}</a> · <a href="tel:+254729212061">{PHONE2}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
<a class="foot-oriongis" href="{COM}" target="_blank" rel="noopener"><img src="{u('assets/logos/oriongis-icon.png')}" alt="" width="30" height="30"><span><b style="color:#fff">OrionGIS</b><br>The AI-powered geospatial workspace ↗</span></a></div>
{col("Solutions",[(s["name"].split(" and ")[0] if len(s["name"])>30 else s["name"],s["file"]) for s in SOLUTIONS.values()])}
{col("Industries",[(INDUSTRIES[k]["name"],INDUSTRIES[k]["file"]) for k in ["government","banking","retail","insurance","energy","health","agriculture"]]+[("All industries","industries.html")])}
{col("Our work",[("Project portfolio","portfolio.html"),("Clients and partners","clients.html"),("Technology","technology.html"),("Research","research.html"),("Blog","blog/"),("Newsroom","newsroom.html")])}
{col("Company",[("About us","about.html"),("Leadership","leadership.html"),("Careers","careers.html"),("Internships","internships.html"),("Academy","courses.html"),("Responsibility","responsibility.html")])}
{col("Get in touch",[("Discuss a project","contact.html?type=project"),("Request a proposal","contact.html?type=proposal"),("Become a partner","partners.html#become"),("Training enquiries","courses.html#enquire"),("Media enquiries","newsroom.html#media"),("Site directory","directory.html")])}
</div><div class="foot-bottom"><span>© 2026 Orion TerraMetrics Africa Limited. All rights reserved.</span><ul><li><a href="{u('privacy.html')}">Privacy</a></li><li><a href="{u('cookies.html')}">Cookies</a></li><li><a href="{u('terms.html')}">Terms</a></li><li><a href="{u('accessibility.html')}">Accessibility</a></li><li><a href="{u('security.html')}">Security</a></li><li><a href="{u('ethics.html')}">Ethics</a></li></ul></div></div></footer>'''

# ------------------------------------------------------------------ contact channels + Ask Orion concierge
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
def page(path, title, desc, body, cat="Page", featured=False, keywords=""):
    canonical = SITE + ("" if path == "index.html" else (path[:-10] if path.endswith("/index.html") else path))
    full = title if path == "index.html" else f"{title} | Orion TerraMetrics"
    ld = {"@context":"https://schema.org","@type":"Organization","name":"Orion TerraMetrics Africa Limited","url":SITE,"logo":SITE+"assets/OrionLogo.png","email":EMAIL,"telephone":PHONE1,"address":{"@type":"PostalAddress","streetAddress":"GMC Mansion, 1st Floor, Mukhtar Dadah Street","addressLocality":"Nairobi","addressCountry":"KE"},"sameAs":[COM]} if path=="index.html" else {"@context":"https://schema.org","@type":"WebPage","name":title,"description":desc,"url":canonical,"isPartOf":{"@type":"WebSite","name":"Orion TerraMetrics","url":SITE}}
    doc = f'''<!doctype html><html lang="en-KE" data-base="{BASE}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canonical}">
{'<meta name="robots" content="noindex,nofollow">' if PREVIEW else ''}<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{SITE}assets/img/lidar.webp">
<link rel="icon" href="{u('assets/favicon.png')}"><link rel="apple-touch-icon" href="{u('assets/apple-touch-icon.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@600;700;800&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{u('assets/site.css')}"><script type="application/ld+json">{json.dumps(ld)}</script></head>
<body>{header()}<main id="main">{body}</main>{footer()}{contact_launcher()}{'<a class="preview-flag" href="'+u('proposal.html')+'">Preview · read the proposal</a>' if PREVIEW else ''}<script src="{u('assets/site.js')}" defer></script></body></html>'''
    PAGES.append((path, title, desc, cat, featured, keywords, doc))
