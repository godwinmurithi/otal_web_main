from ..core import *
from ..layout import *
from ..components import *

CASES = {k: v for k, v in json.loads((ROOT/"content/cases.json").read_text()).items() if not k.startswith("_")}

def case_sections(slug, title, image):
    """Case detail per 02 §5: challenge, approach, methodology, deliverables, verified results.
    Write-ups come from content/cases.json and are gated per project; a project without one shows,
    in preview only, what is missing."""
    c = CASES.get(slug)
    if not c:
        return gate("case.writeups", '<section class="section"><div class="wrap"><div class="case-missing"><h2>Case write-up to come</h2><p>Challenge, approach, methodology, deliverables and results for this project are waiting for the project team (content/cases.json).</p></div></div></section>')
    li = lambda xs: "<ul class=\"case-list\">" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    html = f'''<section class="section"><div class="wrap case-story">
<div class="case-block"><h2>The challenge</h2><p>{e(c["challenge"])}</p></div>
<div class="case-block"><h2>Our approach</h2><p>{e(c["approach"])}</p><h3>Methodology</h3>{li(c["methodology"])}</div>
<div class="case-block"><h2>Deliverables</h2>{li(c["deliverables"])}</div>
<div class="case-block case-results"><h2>Results</h2><p>{e(c["results"])}</p></div></div></section>'''
    return gate("case." + slug, html)

def case_meta(slug):
    c = CASES.get(slug, {})
    tech = "OrionGIS" if slug in ON_ORIONGIS else "Field and desktop delivery"
    out = f'<div><b style="font-size:1.05rem">{e(tech)}</b><span>Technology</span></div>'
    for k, lab in (("location", "Location"), ("engagement", "Engagement")):
        if c.get(k): out += gate("case." + slug, f'<div><b style="font-size:1.05rem">{e(c[k])}</b><span>{lab}</span></div>')
    return out

def clients():
    names = "".join(f'<div class="card" style="align-items:center;text-align:center"><figure style="margin:0 0 12px;height:90px;display:grid;place-items:center">{logo(f,n)}</figure><h4>{e(n)}</h4></div>' for f, n in CLIENTS)
    named = []
    page("clients.html","Clients and partners","Institutions Orion TerraMetrics works with: county governments, national agencies, health networks, universities and enterprises.", phero("Our work","Clients and partners","Public institutions, health networks, universities and enterprises that trust us with their data.",[("Our work","portfolio.html"),("Clients and partners",None)])+(gate("home.logos", f'<section class="section"><div class="wrap"><div class="grid g4">{names}</div></div></section>') or f'<section class="section"><div class="wrap prose"><p>Our case studies describe each client by type. <a href="{u("portfolio.html")}">See our work</a>.</p></div></section>')+cta("Partner with Orion","Technology, delivery and institutional partnerships.",("Become a partner","partners.html#become"),("Talk to us","contact.html?type=partnership")), "Our work", True)

def portfolio():
    used = {i for p in PROJECTS for i in p[4]}
    def group(name, legend, opts):
        boxes = "".join(f'<label><input type="checkbox" name="{name}" value="{e(k)}"> {e(l)} <span class="n">({n})</span></label>' for k, l, n in opts if n)
        return f'<fieldset class="pf-group"><legend>{e(legend)}</legend>{boxes}</fieldset>'
    caps = [(k, s["name"], sum(1 for p in PROJECTS if k in p[3])) for k, s in SOLUTIONS.items()]
    secs = [(k, i["name"], sum(1 for p in PROJECTS if k in p[4])) for k, i in INDUSTRIES.items() if k in used]
    tech = [("oriongis", "Built on OrionGIS", sum(1 for p in PROJECTS if p[0] in ON_ORIONGIS)), ("other", "Other delivery", sum(1 for p in PROJECTS if p[0] not in ON_ORIONGIS))]
    panel = f'''<form class="pfilters" data-pfilters aria-label="Filter projects">{group("cap","Capability",caps)}{group("sector","Sector",secs)}{group("tech","Technology",tech)}
<div class="pf-bar"><p class="pf-count" role="status" aria-live="polite">{len(PROJECTS)} projects</p><button type="button" class="btn btn-secondary btn-sm" data-pf-clear>Clear all filters</button></div></form>'''
    feat = ["water-agency-asset-registry", "health-network-facility-reporting", "industrial-park-lidar"]
    featured = f'<section class="section" id="featured" aria-labelledby="pf-feat"><div class="wrap"><div class="sec-head"><h2 id="pf-feat">Featured case studies</h2></div><div class="xgrid">{"".join(pcard(P[s]) for s in feat)}</div></div></section>'
    body = phero("Our work","Our work",f"{len(PROJECTS)} published projects for national agencies, counties, utilities, health networks and private clients.",[("Our work",None)],"lidar")
    body += featured
    body += f'''<section class="section section-soft" aria-labelledby="pf-all"><div class="wrap"><div class="sec-head"><h2 id="pf-all">All projects</h2><p>Filter by capability, sector and technology. Your selection is kept in the page address so it can be shared.</p></div>{panel}
<div class="xgrid" data-pf-grid>{"".join(pcard(p) for p in PROJECTS)}</div><div class="pf-empty" hidden><p><b>No projects match these filters.</b> Remove a filter or <a href="{u("contact.html?type=project")}">tell us about your project</a>.</p></div></div></section>''' + cta()
    page("portfolio.html","Project portfolio","Projects delivered by Orion TerraMetrics: surveys, LiDAR, location analytics, Earth observation, digital operations and data platforms.", body, "Our work", True)
    for p in PROJECTS:
        slug,title,tag,svc,ind,image,summary,m,ml = p
        rel = [q for q in PROJECTS if q is not p and (set(q[3])&set(svc) or set(q[4])&set(ind))][:8]
        hero = f'''<section class="xh xh-img xh-case"><div class="xh-media">{img(pimg(p), title, eager=True)}</div><div class="wrap xh-body">{crumbs([("Our work","portfolio.html"),(title,None)])}<p class="hx-kicker">Case study · {e(tag)}</p><h1>{e(title)}</h1></div>
<div class="hx-proof"><div class="wrap case-facts">{gate("project.metrics", f"<div><b>{e(m)}</b><span>{e(ml)}</span></div>")}<div><b style="font-size:1.05rem">{", ".join(e(SOLUTIONS[s]["name"]) for s in svc)}</b><span>Capabilities</span></div><div><b style="font-size:1.05rem">{", ".join(e(INDUSTRIES[i]["name"]) for i in ind)}</b><span>Sectors</span></div>{case_meta(slug)}</div></div></section>'''
        body = hero
        body += f'''<section class="section"><div class="wrap case-grid"><div><h2 class="case-lead">{e(summary)}</h2>
<p>Delivered end to end by Orion TerraMetrics: planning, field capture, processing, quality checks and handover, with results the client can keep using.</p>
<div class="chips" style="margin-top:22px">{"".join(f"<a href={chr(34)+u(SOLUTIONS[s]["file"])+chr(34)}>{e(SOLUTIONS[s]["name"])}</a>" for s in svc)}{"".join(f"<a href={chr(34)+u(INDUSTRIES[i]["file"])+chr(34)}>{e(INDUSTRIES[i]["name"])}</a>" for i in ind)}</div></div>
<aside class="case-side"><h3>Have a similar challenge?</h3><p>Talk to the team that delivered this project.</p><a class="btn btn-primary" href="{u("contact.html?type=project")}">Discuss a similar project</a></aside></div></section>
''' + case_sections(slug, title, image) + f'''<section class="section soft"><div class="wrap"><div class="xhead"><h2>Project output</h2><p>Project output, as delivered to the client.</p></div><figure class="deliv">{img(image, title+" deliverable")}</figure></div></section>'''
        if rel: body += rail(rel, "More work like this")
        body += cta()
        page(f"projects/{slug}.html", title, summary[:155], body, "Project", False, tag+" "+m+" "+ml)
