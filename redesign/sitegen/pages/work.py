from ..core import *
from ..layout import *
from ..components import *

def clients():
    names = "".join(f'<div class="card" style="align-items:center;text-align:center"><figure style="margin:0 0 12px;height:90px;display:grid;place-items:center">{logo(f,n)}</figure><h4>{e(n)}</h4></div>' for f, n in CLIENTS)
    named = []
    page("clients.html","Clients and partners","Institutions Orion TerraMetrics works with: county governments, national agencies, health networks, universities and enterprises.", phero("Our work","Clients and partners","Public institutions, health networks, universities and enterprises that trust us with their data.",[("Our work","portfolio.html"),("Clients and partners",None)])+f'<section class="section"><div class="wrap"><div class="grid g4">{names}</div></div></section>'+cta("Partner with Orion","Technology, delivery and institutional partnerships.",("Become a partner","partners.html#become"),("Talk to us","contact.html?type=partnership")), "Our work", True)

def portfolio():
    filters = [("all","All work")] + [(k, s["name"]) for k, s in SOLUTIONS.items()]
    used = {i for p in PROJECTS for i in p[4]}
    filters += [(k, i["name"]) for k, i in INDUSTRIES.items() if k in used]
    fb = "".join(f'<button aria-pressed="{str(k=="all").lower()}" data-f="{k}">{e(l)}</button>' for k, l in filters)
    body = phero("Our work","Our work",f"{len(PROJECTS)} published projects for national agencies, counties, utilities, health networks and private clients.",[("Our work",None)],"lidar")
    body += f'<section class="section"><div class="wrap"><div class="filters" role="group" aria-label="Filter projects">{fb}</div><div class="xgrid">{"".join(pcard(p) for p in PROJECTS)}</div></div></section>' + cta()
    page("portfolio.html","Project portfolio","Projects delivered by Orion TerraMetrics: surveys, LiDAR, location analytics, Earth observation, digital operations and data platforms.", body, "Our work", True)
    for p in PROJECTS:
        slug,title,tag,svc,ind,image,summary,m,ml = p
        rel = [q for q in PROJECTS if q is not p and (set(q[3])&set(svc) or set(q[4])&set(ind))][:8]
        hero = f'''<section class="xh xh-img xh-case"><div class="xh-media">{img(pimg(p), title, eager=True)}</div><div class="wrap xh-body">{crumbs([("Our work","portfolio.html"),(title,None)])}<p class="hx-kicker">Case study · {e(tag)}</p><h1>{e(title)}</h1></div>
<div class="hx-proof"><div class="wrap case-facts"><a><b>{e(m)}</b><span>{e(ml)}</span></a><a><b style="font-size:1.05rem">{", ".join(e(SOLUTIONS[s]["name"]) for s in svc)}</b><span>Capabilities</span></a><a><b style="font-size:1.05rem">{", ".join(e(INDUSTRIES[i]["name"]) for i in ind)}</b><span>Sectors</span></a></div></div></section>'''
        body = hero
        body += f'''<section class="section"><div class="wrap case-grid"><div><h2 class="case-lead">{e(summary)}</h2>
<p>Delivered end to end by Orion TerraMetrics: planning, field capture, processing, quality checks and handover, with results the client can keep using.</p>
<div class="chips" style="margin-top:22px">{"".join(f"<a href={chr(34)+u(SOLUTIONS[s]["file"])+chr(34)}>{e(SOLUTIONS[s]["name"])}</a>" for s in svc)}{"".join(f"<a href={chr(34)+u(INDUSTRIES[i]["file"])+chr(34)}>{e(INDUSTRIES[i]["name"])}</a>" for i in ind)}</div></div>
<aside class="case-side"><h3>Have a similar challenge?</h3><p>Talk to the team that delivered this project.</p><a class="btn btn-primary" href="{u("contact.html?type=project")}">Discuss a similar project</a></aside></div></section>
<section class="section soft"><div class="wrap"><div class="xhead"><h2>The deliverable</h2><p>Project output, as delivered to the client.</p></div><figure class="deliv">{img(image, title+" deliverable")}</figure></div></section>'''
        if rel: body += rail(rel, "More work like this")
        body += cta()
        page(f"projects/{slug}.html", title, summary[:155], body, "Project", False, tag+" "+m+" "+ml)
