from ..core import *
from ..layout import *
from ..components import *

BLOG_SLUG_FIX = {"the-5-components-of-gis":"the-components-of-geographic-information-systems-gis","how-gis-powers-your-world":"how-geographic-information-systems-gis-powers-your-world","what-is-a-gis-used-for-complete-guide-for-beginners":"what-is-a-gis"}
def blog():
    cats = sorted({c for r in POSTS for c in r["categories"]})
    fb = '<button aria-pressed="true" data-f="all">All articles</button>' + "".join(f'<button aria-pressed="false" data-f="{e(c)}">{e(c)}</button>' for c in cats)
    body = phero("Insights","The Orion TerraMetrics blog","Practical writing on GIS, surveying, Earth observation and the future of location intelligence, from the people who do the work.",[("Insights","insights.html"),("Blog",None)],"ph-dusk")
    body += f'<section class="section"><div class="wrap">{bcard(POSTS[0], True)}<div class="filters" role="group" aria-label="Filter articles" style="margin-top:56px">{fb}</div><div class="bgrid">{"".join(bcard(r) for r in POSTS[1:])}</div></div></section>' + cta()
    page("blog/index.html","Blog","Articles on GIS, surveying, remote sensing and location intelligence from Orion TerraMetrics.", body, "Insights", True)
    for i, r in enumerate(POSTS):
        rel = [x for x in POSTS if x is not r and set(x["categories"]) & set(r["categories"])][:3]
        art = clean_article(r["html"].replace("{BASE}", BASE))
        for old, new in BLOG_SLUG_FIX.items(): art = art.replace(f"{BASE}blog/{old}/", f"{BASE}blog/{new}/")
        body = f'''<section class="art-hero"><div class="wrap art-head">{crumbs([("Insights","insights.html"),("Blog","blog/"),(r["title"][:40]+("…" if len(r["title"])>40 else ""),None)])}<p class="tag">{" · ".join(e(c) for c in r["categories"]) or "Article"}</p><h1>{e(r["title"])}</h1><p class="meta">{e(r.get("author") or "Orion TerraMetrics")} · {fdate(r["date"])} · {r["minutes"]} min read</p></div>
{f'<figure class="art-cover wrap"><img src="{u(r["cover"])}" alt="" fetchpriority="high"></figure>' if r["cover"] else ""}</section>
<section class="section art-body"><div class="wrap art-grid"><article class="prose art">{art}</article>
<aside class="art-side"><div><h3>Working on something like this?</h3><p>Talk to the team behind this article.</p><a class="btn btn-primary btn-sm" href="{u("contact.html?type=consultation")}">Book a consultation</a><p class="art-ch"><a href="https://wa.me/{WA}?text={urllib.parse.quote("Hello Orion TerraMetrics, I read: "+r["title"])}" target="_blank" rel="noopener">WhatsApp</a> · <a href="tel:+254799882124">Call</a></p></div></aside></div></section>
{f'<section class="section soft"><div class="wrap"><div class="xhead"><h2>Keep reading</h2></div><div class="bgrid">{"".join(bcard(x) for x in rel)}</div></div></section>' if rel else ""}'''
        body += cta()
        ld = {"@context":"https://schema.org","@type":"BlogPosting","headline":r["title"][:110],"datePublished":r["date"],"author":({"@type":"Person","name":r["author"]} if r.get("author") and r["author"] != "Orion TerraMetrics" else {"@type":"Organization","name":"Orion TerraMetrics"}),"publisher":{"@type":"Organization","name":"Orion TerraMetrics Africa Limited","logo":{"@type":"ImageObject","url":SITE+"assets/OrionLogo.png"}},"mainEntityOfPage":SITE+"blog/"+r["slug"]+"/","timeRequired":f"PT{r['minutes']}M"}
        if r["cover"]: ld["image"] = SITE + r["cover"]
        page(f"blog/{r['slug']}/index.html", r["title"], r["excerpt"][:155] or r["title"], body, "Article", False, " ".join(r["categories"]), ld_extra=ld)
