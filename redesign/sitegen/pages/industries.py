from ..core import *
from ..layout import *
from ..components import *

def industries():
    def tile(k, i):
        n = len(projects_for(k, "ind"))
        note = f"{n} published project{'s' if n != 1 else ''}" if n else "Potential applications"
        return f'<li><a class="tile" href="{u(i["file"])}">{img(i["img"], "")}<div><h3>{e(i["name"])}</h3><p>{e(note)}</p></div></a></li>'
    groups = [("public", "Public sector and infrastructure", "Sectors where we have delivered published projects."),
              ("commercial", "Commercial and natural resources", "Most of these pages describe how our capabilities apply. Where we have delivered work, the page links to it.")]
    sections = "".join(f'<section class="section{" section-soft" if g == "commercial" else ""}" id="{g}" aria-labelledby="ig-{g}"><div class="wrap"><div class="sec-head"><h2 id="ig-{g}">{e(t)}</h2><p>{e(d)}</p></div><ul class="tiles">{"".join(tile(k, i) for k, i in INDUSTRIES.items() if i["group"] == g)}</ul></div></section>' for g, t, d in groups)
    body = phero("Industries","Industries","Where location shapes decisions, from ministries and utilities to health networks and farms.",[("Industries",None)],"ph-space")
    body += sections + f'<section class="section"><div class="wrap"><p>Working in another sector? <a href="{u("contact.html?type=consultation")}">Talk to a sector specialist.</a></p></div></section>' + cta()
    page("industries.html","Industries","Location intelligence for every sector: government, banking, insurance, retail, real estate, telecoms, mining, logistics, utilities, health, agriculture, environment and more.", body, "Industry", True)
    for k, i in INDUSTRIES.items():
        rel = projects_for(k, "ind")
        svcs = i.get("svcs") or sorted({s for p in rel for s in p[3]}) or ["gis","consulting"]
        body = phero("Industries", i["name"], i["lead"], [("Industries","industries.html"),(i["name"],None)], i["img"], f'<div class="hero-actions"><a class="btn btn-primary" href="{u("contact.html?type=consultation")}">Talk to a sector specialist</a><a class="btn btn-ghost" href="{u("portfolio.html")}">See our work</a></div>')
        body += statement(e(i["short"]), "We combine field data, analysis and OrionGIS so that each recommendation comes with the evidence behind it.")
        body += f'<section class="section soft"><div class="wrap"><div class="xhead"><h2>{"Where we help" if rel else "Potential applications"}</h2><p>{f"Work we are asked to do most often in {e(i['name'].lower())}." if rel else f"How our capabilities apply in {e(i['name'].lower())}. We have not yet published a project in this sector."}</p></div>{ruled([(n, "") for n in i["needs"]], 2)}</div></section>'
        svch = "".join(f'<a class="srow srow-sm" href="{u(SOLUTIONS[s]["file"])}"><figure>{img(SOLUTIONS[s]["img"], "")}</figure><div><h3>{e(SOLUTIONS[s]["name"])}</h3><p>{e(SOLUTIONS[s]["short"])}</p><span class="arrow-link">Explore</span></div></a>' for s in svcs)
        body += f'<section class="section"><div class="wrap"><div class="xhead"><h2>Services involved</h2></div><div class="srows3">{svch}</div></div></section>'
        if rel: body += rail(rel[:8], f"Projects in {i['name'].lower()}", "", ("Filter the portfolio","portfolio.html#"+k))
        body += platform_band() + cta(f"Working in {i['name'].lower()}?", "Tell us about your programme and a sector specialist will get back to you.", ("Talk to a sector specialist","contact.html?type=consultation"), image=i["img"])
        page(i["file"], i["name"], i["lead"][:155], body, "Industry", True, " ".join(i["needs"]))
