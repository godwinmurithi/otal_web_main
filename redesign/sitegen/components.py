"""Shared editorial components used by every page type (one definition each)."""
from .core import *
from .layout import *

def crumbs(items): return '<nav class="crumbs" aria-label="Breadcrumb"><a href="'+u('')+'">Home</a>' + "".join(f' / <a href="{u(h)}">{e(t)}</a>' if h else f' / <span>{e(t)}</span>' for t, h in items) + "</nav>"
P = {p[0]: p for p in PROJECTS}
def projects_for(key, field):
    i = 3 if field == "svc" else 4
    return [p for p in PROJECTS if key in p[i]]
def logos_strip():
    return '<div class="logos">' + "".join(f'<figure>{logo(f, n)}</figure>' for f, n in CLIENTS) + '</div>'

def enquiry_form(default="project", heading=None, types=None, extra="", prefill=False):
    types = types or [("project","Discuss a project"),("proposal","Request a proposal"),("consultation","Book a consultation"),("partnership","Become a partner"),("training","Training enquiry"),("media","Media enquiry"),("careers","Careers"),("general","General enquiry")]
    radios = "".join(f'<label><input type="radio" name="type" value="{e(l)}"{" checked" if k==default else ""} data-k="{k}"> {e(l)}</label>' for k, l in types)
    return f'''<form class="form" data-enquiry="Enquiry" data-endpoint="{ENDPOINT}"{" data-prefill" if prefill else ""} novalidate>
{f'<h3 class="full">{e(heading)}</h3>' if heading else ''}
<fieldset class="full" style="border:0;padding:0;margin:0"><legend class="eyebrow" style="padding:0">What can we help with?</legend><div class="choice">{radios}</div></fieldset>
<div class="field"><label for="f-name">Full name *</label><input id="f-name" name="name" required autocomplete="name"><div class="err">Enter your name.</div></div>
<div class="field"><label for="f-email">Work email *</label><input id="f-email" name="email" type="email" required autocomplete="email"><div class="err">Enter a valid email address.</div></div>
<div class="field"><label for="f-org">Organisation</label><input id="f-org" name="organization" autocomplete="organization"></div>
<div class="field"><label for="f-role">Your role</label><input id="f-role" name="role" autocomplete="organization-title"></div>
<div class="field"><label for="f-sector">Sector</label><select id="f-sector" name="sector"><option value="">Select…</option>{"".join(f"<option>{e(i['name'])}</option>" for i in INDUSTRIES.values())}<option>Other</option></select></div>
<div class="field"><label for="f-country">Country</label><input id="f-country" name="country" autocomplete="country-name" value=""></div>
{extra}
<div class="field full"><label for="f-msg">How can we help? *</label><textarea id="f-msg" name="message" required placeholder="Location, scope, timelines and anything we should know."></textarea><div class="err">Tell us a little about your request.</div></div>
<div class="hp" aria-hidden="true"><label>Leave empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
<p class="full"><small>We use these details only to answer your enquiry, as set out in our <a href="{u('privacy.html')}">privacy notice</a>.</small></p>
<div class="full"><button class="btn btn-primary" type="submit" data-label="Send enquiry">Send enquiry</button></div>
<div class="form-status" role="status" aria-live="polite"></div></form>'''

def concierge():
    kb = {"sectors":[{"n":i["name"],"u":u(i["file"]),"k":" ".join([i["name"],i["short"],i["lead"]]+i["needs"]).lower()} for i in INDUSTRIES.values()],
          "solutions":[{"n":s["name"],"u":u(s["file"]),"k":" ".join([s["name"],s["short"],s["lead"]]+[a+" "+b for a,b in s["offers"]]).lower()} for s in SOLUTIONS.values()],
          "projects":[{"n":p[1],"u":u("projects/"+p[0]+".html"),"m":p[7]+" "+p[8],"k":" ".join([p[1],p[2],p[6]]+p[3]+p[4]).lower()} for p in PROJECTS],
          "wa":WA,"contact":u("contact.html")}
    chips = ["Where should we open our next 20 branches?","Which farms in our portfolio are drought-stressed?","Map every health facility in our county","Verify land before we lend against it"]
    return f"""<div class="ask" data-ask><form class="ask-form" autocomplete="off"><label for="ask-q" class="ask-label">Solution finder</label>
<div class="ask-row"><input id="ask-q" name="q" placeholder="Describe the decision you need to make…" maxlength="400"><button class="btn btn-primary" type="submit">Find</button></div></form>
<div class="ask-chips">{"".join(f'<button type="button">{e(c)}</button>' for c in chips)}</div>
<div class="ask-out" aria-live="polite" hidden></div>
<div class="ask-alt"><a href="https://wa.me/{WA}?text=Hello%20Orion%20TerraMetrics" target="_blank" rel="noopener">WhatsApp us</a><a href="tel:+254799882124">Call {PHONE1}</a><a href="{u('portfolio.html')}">See our work</a></div>
<script type="application/json" id="ask-kb">{json.dumps(kb).replace("</","<\\/")}</script></div>"""

# Mockup photography for projects whose only image is a dashboard screenshot or diagram.
# The original deliverable image still appears inside the case study as evidence.
PIMG = {"water-agency-asset-registry":"ph-dam","county-health-intelligence-platform":"ph-health","water-utility-digitization":"ph-energy",
        "ngo-health-transformation":"ph-dev","national-smart-geoportal":"ph-govt","cross-border-disease-surveillance":"ph-space",
        "county-sdi":"ph-govt","national-land-parcel-registry":"ph-estate","metropolitan-resettlement-planning":"ph-dusk",
        "rural-water-hydrogeology":"ph-agri","campus-tree-inventory":"ph-edu","residential-engineering-surveys":"ph-estate",
        "road-sewer-drainage-7km":"ph-infra"}
def pimg(p): return PIMG.get(p[0], p[5])

def phero(eyebrow, title, lead, trail, image=None, actions=""):
    media = f'<div class="xh-media">{img(image, "", eager=True)}</div>' if image else '<div class="xh-media xh-plain" aria-hidden="true"></div>'
    return f'''<section class="xh{" xh-img" if image else ""}">{media}<div class="wrap xh-body">{crumbs(trail)}<p class="hx-kicker">{e(eyebrow)}</p><h1>{e(title)}</h1><p class="xh-lead">{e(lead)}</p>{actions}</div></section>'''

def cta(title="Talk to us about your project", text="Whether it is one site survey or a national programme, tell us what you need and the right specialist will get back to you.", primary=("Discuss a project","contact.html?type=project"), secondary=("Request a proposal","contact.html?type=proposal"), image="ph-space"):
    return f'''<section class="closer closer-sm"><div class="closer-media">{img(image, "")}</div><div class="wrap closer-body"><div><h2>{e(title)}</h2><p>{e(text)}</p>{channels()}</div><div class="hero-actions" style="margin:0"><a class="btn btn-primary" href="{u(primary[1])}">{e(primary[0])}</a><a class="btn btn-ghost" href="{u(secondary[1])}">{e(secondary[0])}</a></div></div></section>'''

def pcard(p):
    slug,title,tag,svc,ind,image,summary,m,ml = p
    return f'<a class="xcard" href="{u("projects/"+slug+".html")}" data-tags="{"|".join(svc+ind)}" data-cap="{" ".join(svc)}" data-sector="{" ".join(ind)}" data-tech="{"oriongis" if slug in ON_ORIONGIS else "other"}"><figure>{img(pimg(p), title)}</figure>{'<span class="on-og">Built on OrionGIS</span>' if slug in ON_ORIONGIS else ''}<div><span class="tag">{e(tag)}</span><h3>{e(title)}</h3>{gate("project.metrics", f"<p class=m><b>{e(m)}</b> {e(ml)}</p>")}</div></a>'

def clean_article(html):
    """Repair migrated WordPress markup: phone 'links' without href become tel: links, empty links are dropped."""
    html = re.sub(r'<a>(\W*Call (\+[\d ]+))</a>', lambda m: f'<a href="tel:{m.group(2).replace(" ","")}">{m.group(1)}</a>', html)
    html = re.sub(r'<a(?![^>]*href)[^>]*>(.*?)</a>', r'\1', html, flags=re.S)
    html = re.sub(r'<a [^>]*>\s*</a>', '', html)
    return html

def rail(projects, title="Selected projects", sub="", link=("All projects","portfolio.html")):
    slides = "".join(f'<li>{pcard(p)}</li>' for p in projects)
    return f'''<section class="section work"><div class="wrap"><div class="work-head"><div><h2>{e(title)}</h2>{f"<p>{e(sub)}</p>" if sub else ""}</div><div class="work-nav"><button class="icon-btn" data-scroll="-1" aria-label="Previous">←</button><button class="icon-btn" data-scroll="1" aria-label="Next">→</button><a class="arrow-link" href="{u(link[1])}">{e(link[0])}</a></div></div></div><ul class="rail" tabindex="0" aria-label="{e(title)}">{slides}</ul></section>'''

def statement(big, small="", link=None, id=None):
    return f'<section class="section stmt stmt-sm"{f" id={id}" if id else ""}><div class="wrap stmt-grid"><h2 class="stmt-h">{big}</h2><div class="stmt-p">{f"<p>{e(small)}</p>" if small else ""}{f"<a class=arrow-link href={chr(34)+u(link[1])+chr(34)}>{e(link[0])}</a>" if link else ""}</div></div></section>'

def ruled(items, cols=2, numbered=True):
    li = "".join(f'<li>{f"<span class=num>{i+1:02d}</span>" if numbered else ""}<div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>' for i,(a,b) in enumerate(items))
    return f'<ol class="ruled c{cols}{" nonum" if not numbered else ""}">{li}</ol>'

def platform_band(text="Project deliverables open in OrionGIS, an AI-powered geospatial workspace, where your team can explore, question and share them long after the project closes."):
    return f'''<section class="pband"><div class="wrap pband-grid"><div><img src="{u('assets/logos/oriongis-wordmark-tagline-white.png')}" alt="OrionGIS" height="38"><h2>Project results you can keep using</h2><p>{e(text)}</p><a class="btn btn-primary" href="{COM}" target="_blank" rel="noopener">Open OrionGIS ↗</a> <a class="btn btn-ghost" href="{COM}/signup" target="_blank" rel="noopener">Start free ↗</a></div><div class="pband-shot">{img("wf-map","A published map in OrionGIS Map Studio")}</div></div></section>'''


import glob as _glob
POSTS = sorted((json.load(open(f)) for f in _glob.glob(str(ROOT/"content/blog/*.json"))), key=lambda r: r["date"], reverse=True)
def fdate(d):
    import datetime; return datetime.date.fromisoformat(d).strftime("%-d %B %Y")
def bcard(r, big=False):
    cover = f'<img src="{u(r["cover"])}" alt="" loading="lazy">' if r["cover"] else ""
    return f'<a class="bcard{" bcard-big" if big else ""}" href="{u("blog/"+r["slug"]+"/")}" data-tags="{"|".join(r["categories"])}"><figure>{cover}</figure><div><span class="tag">{e((r["categories"] or ["Article"])[0])}</span><h3>{e(r["title"])}</h3>{f"<p>{e(r[chr(101)+chr(120)+chr(99)+chr(101)+chr(114)+chr(112)+chr(116)])}</p>" if big else ""}<span class="meta">{fdate(r["date"])} · {r["minutes"]} min read</span></div></a>'
def news_cards(n):
    return "".join(bcard(r) for r in POSTS[:n])

# Brand & Voice Guide v2 section 9.1 claims, always rendered through gate("brand.claims", ...)
CREDENTIALS = ('<dl class="creds"><div><dt>250+</dt><dd>projects delivered since April 2025</dd></div>'
               '<div><dt>20+ years</dt><dd>combined founding-team expertise</dd></div>'
               '<div><dt>4 countries</dt><dd>Kenya, Somalia, Somaliland and Zimbabwe</dd></div>'
               '<div><dt>50+</dt><dd>organisations moved from paper to platform</dd></div></dl>')
