from ..core import *
from ..layout import *
from ..components import *

HOME_IMG = {"water-agency-asset-registry":"ph-dam"}  # mockup placeholder photography
HOME_IMG.update(PIMG)

def home():
    # Hero proof strip: real figures from published case studies + the live OrionGIS index.
    # Platform scale, verified against the live OrionGIS index on 2026-11-27 (published + indexable rows).
    proof = [("43,000+","Open datasets indexed and ready to map",None),("7M+","Mapped features across those datasets",None),
             ("1,400+","Data publishers worldwide",None),("200+","Countries and territories covered",None)]
    proofh = '<p class="proof-k">On the Orion platform today</p>' + "".join(f'<a href="{COM}/data" target="_blank" rel="noopener"><b>{e(n)}</b><span>{e(t)}</span></a>' for n, t, l in proof)
    # Logo carousel: two identical runs so the CSS loop is seamless; the second run is hidden from assistive tech.
    run = "".join(f'<li><img src="{u("assets/logos/"+f)}" alt="{e(n)}" loading="eager" height="64"></li>' for f, n in CLIENTS)
    runb = "".join(f'<li aria-hidden="true"><img src="{u("assets/logos/"+f)}" alt="" loading="eager" height="64"></li>' for f, n in CLIENTS)
    # Capability rows
    stages = [("","Field data and imagery","",["surveying","remote-sensing"],"Surveys, drone mapping and satellite monitoring that give you an accurate record of your land, assets and facilities."),
              ("","Analysis and AI","",["gis","data-infrastructure"],"Spatial analysis and OrionAI to work out where to invest, where risk is rising and which communities a service is missing."),
              ("","Systems your teams use every day","",["transformation","consulting"],"Field forms, registries and dashboards on OrionGIS, set up for your teams and supported after handover.")]
    stageh = "".join(f'<li><span class="num">{n}</span><div><h3>{t} <em>{e(s)}</em></h3><p>{e(d)}</p><p class="svc">' + " ".join(f'<a href="{u(SOLUTIONS[k]["file"])}">{e(SOLUTIONS[k]["name"])}</a>' for k in ks) + '</p></div></li>' for n, t, s, ks, d in stages)
    # Sector index, two groups, image swaps on hover/focus
    def sec(group):
        return "".join(f'<li><a href="{u(i["file"])}" data-img="{u("assets/img/"+i["img"]+".webp")}"><b>{e(i["name"])}</b><span>{e(i["short"])}</span></a></li>' for i in INDUSTRIES.values() if i["group"] == group)
    first = next(iter(INDUSTRIES.values()))
    # Project carousel
    feat = ["health-network-facility-reporting","education-department-school-reporting","water-agency-asset-registry","industrial-park-lidar","drone-land-administration","power-line-lidar-thermal","crop-health-monitoring","urban-road-corridor-assets","cement-stockpile-volumes","metropolitan-urban-expansion"]
    slides = "".join(f'<li><a href="{u("projects/"+P[s][0]+".html")}"><figure>{img(HOME_IMG.get(s, P[s][5]), P[s][1])}</figure>{"<span class=on-og>Built on OrionGIS</span>" if s in ON_ORIONGIS else ""}<div><span class="tag">{e(P[s][2])}</span><h3>{e(P[s][1])}</h3><p class="m"><b>{e(P[s][7])}</b> {e(P[s][8])}</p></div></a></li>' for s in feat)
    tabs = "".join(f'<button role="tab" id="t-{k}" aria-controls="p-{k}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}"><img src="{u("assets/logos/"+ic+".png")}" alt=""><span><b>{e(n)}</b><small>{e(d.split(":")[0].split(",")[0])}</small></span></button>' for i,(k,n,ic,sc,d,l) in enumerate(PRODUCTS))
    panels = "".join(f'<div class="show-panel" role="tabpanel" id="p-{k}" aria-labelledby="t-{k}"{"" if i==0 else " hidden"}><figure><img src="{u("assets/img/"+sc+".webp")}" alt="{e(n)} in OrionGIS" loading="eager" decoding="async"></figure><div class="txt"><p>{e(d)}</p><a class="btn btn-ghost btn-sm" href="{COM}{l}" target="_blank" rel="noopener">See {e(n)} ↗</a></div></div>' for i,(k,n,ic,sc,d,l) in enumerate(PRODUCTS))
    body = f'''
<section class="hx"><div class="hx-media">{img("ph-hero","Nairobi skyline at dusk",eager=True)}</div>
<div class="wrap hx-body"><p class="hx-kicker">Orion TerraMetrics Africa Limited</p>
<h1>The AI-native geospatial company.</h1>
<p class="hx-lead">We survey, map and analyse the physical world, and our AI platform OrionGIS turns that data into answers your teams can act on, for governments, utilities, banks, health networks and enterprises.</p>
<div class="hero-actions"><a class="btn btn-primary" href="{u('contact.html?type=project')}">Discuss a project</a><a class="btn btn-ghost" href="{u('portfolio.html')}">Explore our work</a></div></div>
<p class="hx-cap">Nairobi at dusk · placeholder photo: Nbi101, CC BY-SA 4.0</p></section>

<section class="marquee" aria-label="Clients and partners"><p>Trusted by</p><div class="marquee-view"><ul class="marquee-track">{run}{runb}</ul></div></section>

<section class="section stmt"><div class="wrap">
<h2 class="stmt-h">We are building the intelligence layer for land, infrastructure and services.</h2>
<div class="stmt-grid"><p class="stmt-p">Our surveyors, remote sensing analysts and software engineers work as one company. The data they collect feeds OrionGIS, where OrionAI combines it with more than 43,000 open datasets and returns answers with their sources attached.<br><br><a class="arrow-link" href="{u('solutions.html')}">All solutions</a></p>
<ol class="stages">{stageh}</ol></div></div></section>

<section class="sectors"><div class="wrap">
<div class="sectors-head"><h2>Trusted across the public and private sectors</h2><p>Governments, utilities, banks, insurers, retailers, health networks and development partners rely on us to decide where to invest, build and deliver services.</p></div>
<div class="sectors-grid"><figure class="sectors-img" aria-hidden="true"><img src="{u('assets/img/'+first['img']+'.webp')}" alt="" loading="eager"></figure>
<div class="sectors-lists"><div><h3>Public sector and infrastructure</h3><ul>{sec("public")}</ul></div><div><h3>Enterprise and markets</h3><ul>{sec("commercial")}</ul></div></div></div>
<p class="sectors-more">Working in another sector? <a href="{u('contact.html?type=consultation')}">Talk to us about your project.</a></p></div></section>

<section class="section work"><div class="wrap"><div class="work-head"><div><h2>Recent projects</h2><p>{len(PROJECTS)} published projects for national agencies, county governments, utilities, health networks and private companies.</p></div>
<div class="work-nav"><button class="icon-btn" data-scroll="-1" aria-label="Previous projects">←</button><button class="icon-btn" data-scroll="1" aria-label="Next projects">→</button><a class="arrow-link" href="{u('portfolio.html')}">All projects</a></div></div></div>
<ul class="rail" tabindex="0" aria-label="Selected projects">{slides}</ul></section>

<section class="platform"><div class="wrap">
<div class="platform-head"><img src="{u('assets/logos/oriongis-wordmark-tagline-white.png')}" alt="OrionGIS" height="44"><div><h2>The AI-powered geospatial workspace.</h2><p>Ask a question in plain words and get back a finished map, analysis or dashboard. Bring your own data or start from 43,000+ open datasets, collect from the field and share securely across your organisation. One workspace for analysts, field teams and leadership.</p></div><div class="platform-cta"><a class="btn btn-primary" href="{COM}" target="_blank" rel="noopener">Open OrionGIS ↗</a><a class="btn btn-ghost" href="{COM}/signup" target="_blank" rel="noopener">Start free ↗</a></div></div>
<div class="showcase"><div class="show-tabs" role="tablist" aria-label="OrionGIS products">{tabs}</div><div class="show-stage">{panels}</div></div></div></section>

<section class="spot2"><figure>{img("ph-health","Mother and child at a hospital (placeholder photo)")}</figure><div class="spot2-txt"><p class="hx-kicker">Case study · Health</p><h2>Every health facility in a county, live on one screen.</h2><p>We geo-mapped all 178 facilities across five primary care networks, then connected monthly inpatient and outpatient reporting from mobile forms to executive dashboards on OrionGIS.</p>
<dl><div><dt>178</dt><dd>Facilities mapped</dd></div><div><dt>5</dt><dd>Primary care networks</dd></div><div><dt>Live</dt><dd>Executive dashboards</dd></div></dl>
<a class="btn btn-primary" href="{u('projects/county-health-intelligence-platform.html')}">Read the case study</a></div></section>

<section class="section why"><div class="wrap why-grid"><div class="why-photo">{img("about-team","Orion TerraMetrics surveyor with a total station on an engineering survey")}</div>
<div><h2>Why leading organisations work with us</h2><ol class="why-list">
<li><h3>We collect the data ourselves</h3><p>Our surveyors and drone pilots capture it, so we can vouch for its accuracy and where it came from.</p></li>
<li><h3>Our engineers build the software</h3><p>When your programme needs a new capability, our own engineers add it to OrionGIS.</p></li>
<li><h3>AI your team can check</h3><p>OrionAI drafts maps, forms, dashboards and analysis, and each result lists the data it used.</p></li>
<li><h3>Your data stays private</h3><p>Access is limited to your organisation, and we can host it for you or install it in your own data centre.</p></li></ol>
<a class="arrow-link" href="{u('about.html')}">About Orion TerraMetrics</a></div></div></section>

<section class="section soft"><div class="wrap"><div class="section-head"><div><h2>From the blog</h2></div><a class="arrow-link" href="{u('blog/')}">All articles</a></div><div class="bgrid">{news_cards(3)}</div></div></section>

<section class="closer closer-ask"><div class="closer-media">{img("ph-space","The Rift Valley seen from the International Space Station")}</div><div class="wrap closer-ask-grid">
<div><h2>Start a conversation</h2><p>Describe what you need. We will point you to the right team and the most relevant project, or connect you with a specialist straight away.</p>{channels()}</div>
{concierge()}</div></section>
'''
    page("index.html", "Orion TerraMetrics | The AI-native geospatial company", "Orion TerraMetrics surveys, maps and analyses the physical world, and its AI platform OrionGIS turns that data into answers for governments, utilities, banks, health networks and enterprises.", body, "Home", True)
