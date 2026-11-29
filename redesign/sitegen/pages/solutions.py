from ..core import *
from ..layout import *
from ..components import *

SOL_HOOK = {"surveying":"Accurate survey data for design, permits, land transactions and construction.",
            "gis":"Analysis that shows where to build, invest or deliver services, and who is affected.",
            "remote-sensing":"Regular monitoring of sites, farms, forests and corridors from satellite and drone imagery.",
            "transformation":"Field reporting, asset registers and dashboards moved off paper and onto one live system.",
            "data-infrastructure":"A single, well-governed source of location data for every department and partner.",
            "consulting":"Advice on where location data will pay back first, and how to buy and run it."}
def solutions():
    rows = "".join(f'''<a class="srow" href="{u(s["file"])}"><figure>{img(s["img"], s["name"])}</figure><div><span class="num">{i+1:02d}</span><h2>{e(s["name"])}</h2><p class="hook">{e(SOL_HOOK[k])}</p><p>{e(s["short"])}</p><span class="arrow-link">Explore {e(s["name"].lower())}</span></div></a>''' for i,(k,s) in enumerate(SOLUTIONS.items()))
    body = phero("Solutions","What we do","Survey, location analytics, Earth observation, digital operations, enterprise data platforms and advisory, delivered by one team and connected through OrionGIS.",[("Solutions",None)],"ph-hero")
    body += f'<section class="section"><div class="wrap srows">{rows}</div></section>' + platform_band() + cta()
    page("solutions.html","Solutions","Survey, location analytics, Earth observation, digital operations, enterprise data platforms and advisory from Orion TerraMetrics.", body, "Solutions", True)
    for k, s in SOLUTIONS.items():
        rel = projects_for(k, "svc")
        inds = [INDUSTRIES[i] for i in INDUSTRIES if i in {x for p in rel for x in p[4]}] or list(INDUSTRIES.values())[:6]
        body = phero("Solutions", s["name"], s["lead"], [("Solutions","solutions.html"),(s["name"],None)], s["img"], f'<div class="hero-actions"><a class="btn btn-primary" href="{u("contact.html?type=project")}">Discuss a project</a><a class="btn btn-ghost" href="{u("contact.html?type=proposal")}">Request a proposal</a></div>')
        body += statement(e(SOL_HOOK[k]), s["short"])
        body += f'<section class="section soft"><div class="wrap"><div class="xhead"><h2>What we deliver</h2><p>Each engagement is scoped to your programme and delivered by one team.</p></div>{ruled(s["offers"])}</div></section>'
        if rel: body += rail(rel[:8], f"{s['name']} in practice", "", ("All related projects","portfolio.html#"+k))
        body += f'<section class="section soft"><div class="wrap"><div class="xhead"><h2>Sectors</h2></div><div class="chips">{"".join(f"<a href={chr(34)+u(i["file"])+chr(34)}>{e(i["name"])}</a>" for i in inds)}<a href="{u("industries.html")}">All industries →</a></div></div></section>'
        body += platform_band() + cta(f"Talk to our {s['name'].lower()} team", "Tell us about your requirements and the right specialist will get back to you.")
        page(s["file"], s["name"], s["lead"][:155], body, "Solution", True, " ".join(a for a,_ in s["offers"]))
