from ..core import *
from ..layout import *
from ..components import *

SOL_CONTENT = json.loads((ROOT/"content/solutions.json").read_text())

SOL_HOOK = {"surveying":"Accurate survey data for design, permits, land transactions and construction.",
            "gis":"Analysis that shows where to build, invest or deliver services, and who is affected.",
            "remote-sensing":"Regular monitoring of sites, farms, forests and corridors from satellite and drone imagery.",
            "transformation":"Field reporting, asset registers and dashboards moved off paper and onto one live system.",
            "data-infrastructure":"A single, well-governed source of location data for every department and partner.",
            "consulting":"Advice on where location data will pay back first, and how to buy and run it."}
def solutions():
    rows = "".join(f'''<a class="srow" href="{u(s["file"])}"><figure>{img(s["img"], s["name"])}</figure><div><span class="num">{i+1:02d}</span><h2>{e(s["name"])}</h2><p class="hook">{e(SOL_HOOK[k])}</p><p>{e(s["short"])}</p><span class="arrow-link">Explore {e(s["name"].lower())}</span></div></a>''' for i,(k,s) in enumerate(SOLUTIONS.items()))
    body = phero("Solutions","What we do","Surveying, GIS and spatial analytics, Earth observation, digital transformation, spatial data infrastructure and advisory, delivered by one team.",[("Solutions",None)],"ph-hero")
    body += f'<section class="section"><div class="wrap srows">{rows}</div></section>' + platform_band() + cta()
    page("solutions.html","Solutions","Surveying, GIS and spatial analytics, remote sensing, geospatial digital transformation, spatial data infrastructure and consulting from Orion TerraMetrics.", body, "Solutions", True)
    for k, s in SOLUTIONS.items():
        rel = projects_for(k, "svc")
        inds = [INDUSTRIES[i] for i in INDUSTRIES if i in {x for p in rel for x in p[4]}] or list(INDUSTRIES.values())[:6]
        body = phero("Solutions", s["name"], s["lead"], [("Solutions","solutions.html"),(s["name"],None)], s["img"], f'<div class="hero-actions"><a class="btn btn-primary" href="{u("contact.html?type=project")}">Discuss your requirements</a><a class="btn btn-ghost" href="{u("contact.html?type=proposal")}">Request a proposal</a></div>')
        sc = SOL_CONTENT.get(k, {})
        body += statement(e(SOL_HOOK[k]), s["short"])
        if sc.get("challenges"):
            body += gate("solutions.copy", f'<section class="section" aria-labelledby="ch-{k}"><div class="wrap"><div class="xhead"><h2 id="ch-{k}">Challenges we solve</h2></div>{ruled(sc["challenges"], 3, False)}</div></section>')
        body += f'<section class="section soft"><div class="wrap"><div class="xhead"><h2>Capabilities</h2><p>Each engagement is scoped to your programme and delivered by one team.</p></div>{ruled(s["offers"])}</div></section>'
        if sc.get("methods"):
            q = f'<p class="notice" style="margin-top:var(--s6)">{e(sc["quality"])}</p>' if sc.get("quality") else ""
            body += gate("solutions.copy", f'<section class="section" aria-labelledby="me-{k}"><div class="wrap"><div class="xhead"><h2 id="me-{k}">{e(sc["methods_title"])}</h2></div>{ruled(sc["methods"], 2, False)}{q}</div></section>')
        if sc.get("deliverables"):
            body += gate("solutions.copy", f'<section class="section soft" aria-labelledby="de-{k}"><div class="wrap split" style="align-items:start"><div><h2 id="de-{k}">What you receive</h2><p>Typical deliverables. The exact list is agreed in the scope for each project.</p></div><ul class="checks">{"".join(f"<li>{e(d)}</li>" for d in sc["deliverables"])}</ul></div></section>')
        if rel: body += rail(rel[:8], "Case studies", "", ("All related projects","portfolio.html#"+k))
        body += f'<section class="section soft"><div class="wrap"><div class="xhead"><h2>Related industries</h2></div><div class="chips">{"".join(f"<a href={chr(34)+u(i["file"])+chr(34)}>{e(i["name"])}</a>" for i in inds)}<a href="{u("industries.html")}">All industries</a></div></div></section>'
        if sc.get("faqs"):
            faqs = "".join(f'<details class="faq"><summary>{e(qq)}</summary><p>{e(aa)}</p></details>' for qq, aa in sc["faqs"])
            body += gate("solutions.copy", f'<section class="section" aria-labelledby="fq-{k}"><div class="wrap prose"><h2 id="fq-{k}">Questions</h2>{faqs}</div></section>')
        body += cta(f"Discuss your {s['name'].split(' &')[0].lower()} requirements", "Tell us about your requirements and the right specialist will get back to you.", ("Discuss your requirements","contact.html?type=project"))
        page(s["file"], s["name"], s["lead"][:155], body, "Solution", True, " ".join(a for a,_ in s["offers"]))
