from ..core import *
from ..layout import *
from ..components import *

def industries():
    tiles = "".join(f'<a class="tile" href="{u(i["file"])}">{img(i["img"], "")}<div><h3>{e(i["name"])}</h3><p>{e(i["short"])}</p></div></a>' for i in INDUSTRIES.values())
    body = phero("Industries","Industries","We serve every sector where location shapes decisions, from ministries and utilities to banks, insurers and retailers.",[("Industries",None)],"ph-space")
    body += f'<section class="section"><div class="wrap"><div class="tiles">{tiles}</div><p class="sectors-more" style="color:var(--body)">Working in another sector? <a href="{u("contact.html?type=consultation")}" style="color:var(--green-dark)">Talk to us about your project.</a></p></div></section>' + cta()
    page("industries.html","Industries","Location intelligence for every sector: government, banking, insurance, retail, real estate, telecoms, mining, logistics, utilities, health, agriculture, environment and more.", body, "Industry", True)
    for k, i in INDUSTRIES.items():
        rel = projects_for(k, "ind")
        svcs = i.get("svcs") or sorted({s for p in rel for s in p[3]}) or ["gis","consulting"]
        body = phero("Industries", i["name"], i["lead"], [("Industries","industries.html"),(i["name"],None)], i["img"], f'<div class="hero-actions"><a class="btn btn-primary" href="{u("contact.html?type=consultation")}">Book a consultation</a><a class="btn btn-ghost" href="{u("portfolio.html")}">See our work</a></div>')
        body += statement(e(i["short"]), "We combine field data, analysis and OrionGIS so that each recommendation comes with the evidence behind it.")
        body += f'<section class="section soft"><div class="wrap"><div class="xhead"><h2>Where we help</h2><p>Work we are asked to do most often in {e(i["name"].lower())}.</p></div>{ruled([(n, "") for n in i["needs"]], 2)}</div></section>'
        svch = "".join(f'<a class="srow srow-sm" href="{u(SOLUTIONS[s]["file"])}"><figure>{img(SOLUTIONS[s]["img"], "")}</figure><div><h3>{e(SOLUTIONS[s]["name"])}</h3><p>{e(SOLUTIONS[s]["short"])}</p><span class="arrow-link">Explore</span></div></a>' for s in svcs)
        body += f'<section class="section"><div class="wrap"><div class="xhead"><h2>Services involved</h2></div><div class="srows3">{svch}</div></div></section>'
        if rel: body += rail(rel[:8], f"Projects in {i['name'].lower()}", "", ("Filter the portfolio","portfolio.html#"+k))
        body += platform_band() + cta(f"Working in {i['name'].lower()}?", "Tell us about your project. A sector lead will reply within two working days.", ("Book a consultation","contact.html?type=consultation"), image=i["img"])
        page(i["file"], i["name"], i["lead"][:155], body, "Industry", True, " ".join(i["needs"]))
