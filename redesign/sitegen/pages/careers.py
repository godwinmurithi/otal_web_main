from ..core import *
from ..layout import *
from ..components import *

def internships():
    body = phero("Careers","Internships and attachments","Structured placements where students and graduates work on real projects with our surveyors, analysts and engineers.",[("Careers","careers.html"),("Internships and attachments",None)],"about-team")
    body += f'''<section class="section"><div class="wrap split" style="align-items:start"><div class="prose"><h2>Who can apply</h2><ul class="checks"><li>Students on industrial attachment in geomatics, GIS, surveying, computer science or related fields</li><li>Recent graduates looking for a first placement</li></ul><h2>What you will do</h2><ul class="checks"><li>Field data collection and survey support</li><li>GIS analysis and map production</li><li>Software and data work on OrionGIS</li></ul><p class="muted">Intake dates are announced here. Applications outside an intake join the talent pool.</p></div>
<div class="card">{enquiry_form("internship", "Apply for an internship or attachment", [("internship","Internship or attachment")], '<div class="field full"><label for="f-link">Link to your CV or portfolio</label><input id="f-link" name="link" type="url" placeholder="https://"></div>')}</div></div></section>'''
    page("internships.html","Internships and attachments","Internships and industrial attachments at Orion TerraMetrics for geomatics, GIS, surveying and computer science students.", body, "Careers", True)

VAC = json.loads(Path(os.environ.get("VACANCIES_FILE", ROOT/"content/vacancies.json")).read_text())["vacancies"]  # VACANCIES_FILE: test fixtures only
REQUIRED = ["slug","title","department","location","employment_type","posted","deadline","summary","responsibilities","qualifications","instructions","approved_by"]
EMP = {"FULL_TIME":"Full time","PART_TIME":"Part time","CONTRACTOR":"Contract","INTERN":"Internship","TEMPORARY":"Temporary"}
def _today():
    import datetime as dt; return dt.date.today().isoformat()
def active_vacancies():
    for v in VAC:
        missing = [k for k in REQUIRED if not v.get(k)]
        if missing: raise SystemExit(f"vacancy {v.get('slug','?')}: missing {missing}")
    return [v for v in VAC if v["deadline"] >= _today()]

def vacancy_pages():
    """One page per vacancy. Open roles carry JobPosting data and an application form; closed roles stay
    reachable (no broken links) but are noindex and accept no applications."""
    privacy = f'<p class="full"><small>Candidate privacy: we use your details only to assess your application and keep unsuccessful applications for up to 12 months unless you ask us to delete them sooner. See our <a href="{u("privacy.html")}">privacy notice</a>.</small></p>'
    for v in VAC:
        open_ = v["deadline"] >= _today()
        facts = f'<dl class="kv" style="grid-template-columns:160px 1fr"><dt>Department</dt><dd>{e(v["department"])}</dd><dt>Location</dt><dd>{e(v["location"])}</dd><dt>Employment type</dt><dd>{e(EMP.get(v["employment_type"], v["employment_type"]))}</dd><dt>Closing date</dt><dd><time datetime="{v["deadline"]}">{fdate(v["deadline"])}</time></dd></dl>'
        body = phero("Careers", v["title"], v["summary"], [("Careers","careers.html"),(v["title"],None)])
        lists = f'<h2>Responsibilities</h2><ul class="checks">{"".join(f"<li>{e(x)}</li>" for x in v["responsibilities"])}</ul><h2>Qualifications</h2><ul class="checks">{"".join(f"<li>{e(x)}</li>" for x in v["qualifications"])}</ul><h2>How to apply</h2><p>{e(v["instructions"])}</p>'
        if open_:
            form = enquiry_form("application", f"Apply for this role", [("application", f"Application: {v['title']}")], '<div class="field full"><label for="f-link">Link to your CV, LinkedIn or portfolio *</label><input id="f-link" name="link" type="url" required placeholder="https://"><div class="err">Add a link to your CV.</div></div>' + privacy)
            side = f'<div class="card">{facts}</div><div class="card" style="margin-top:var(--s5)" id="apply">{form}</div>'
        else:
            side = f'<div class="card">{facts}<p class="notice" style="margin-top:var(--s4)">This vacancy closed on {fdate(v["deadline"])} and is no longer accepting applications.</p><a class="text-link" href="{u("careers.html#open")}">See open roles</a></div>'
        body += f'<section class="section"><div class="wrap split wide-left" style="align-items:start"><div class="prose">{lists}</div><aside>{side}</aside></div></section>'
        ld = {"@context":"https://schema.org","@type":"JobPosting","title":v["title"],"description":v["summary"],"datePosted":v["posted"],"validThrough":v["deadline"]+"T23:59:59+03:00","employmentType":v["employment_type"],"hiringOrganization":{"@type":"Organization","name":"Orion TerraMetrics Africa Limited","sameAs":SITE},"jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressLocality":v["location"],"addressCountry":"KE"}}} if open_ else None
        page(f"careers/{v['slug']}.html", v["title"] + (" (closed)" if not open_ else ""), v["summary"][:155], body, "Careers", False, v["department"], index=open_, ld_extra=ld)

def roles_html():
    act = active_vacancies()
    if not act:
        return '<p class="case-lead" style="font-size:1.2rem">No vacancies are open right now.</p><p>Roles are published here with a description, location and closing date when recruitment opens. Join the talent pool and we will contact you when a matching role opens.</p>'
    return '<ul class="events">' + "".join(f'<li class="event"><p class="meta">{e(v["department"])} · {e(v["location"])} · {e(EMP.get(v["employment_type"], ""))}</p><h3><a href="{u("careers/"+v["slug"]+".html")}">{e(v["title"])}</a></h3><p>Closes <time datetime="{v["deadline"]}">{fdate(v["deadline"])}</time></p></li>' for v in act) + '</ul>'

def careers():
    paths = [("Geospatial engineering","Surveyors, GIS analysts and remote sensing specialists who work in the field and the office."),("Software engineering","Engineers who build OrionGIS: web, data pipelines, maps and infrastructure."),("AI and data science","GeoAI, evaluation and the Global Data Index."),("Business development","Proposals, partnerships and client relationships."),("Internships and attachments","Structured placements for students and recent graduates."),("Corporate operations","Finance, people and administration.")]
    body = phero("Careers","Careers at Orion TerraMetrics","Join an AI-native geospatial company. We hire surveyors, GIS analysts, software engineers and AI specialists who want their work used on real projects.",[("Careers",None)],"survey-field",f'<div class="hero-actions"><a class="btn btn-primary" href="#open">See open roles</a><a class="btn btn-ghost" href="{u("internships.html")}">Internships and attachments</a></div>')
    body += f'<section class="section soft"><div class="wrap"><div class="xhead"><h2>Find your place</h2></div>{ruled(paths,3,False)}</div></section>'
    body += f'''<section class="section" id="open"><div class="wrap split" style="align-items:start"><div><h2>Open roles</h2>{roles_html()}
{gate("careers.process", '<h3 style="margin-top:var(--s8)">Recruitment process</h3>' + ruled([("Apply","Send your CV and a short note."),("Review","Our team reviews every application against the role."),("Conversation","A first call about you, the role and the team."),("Technical step","A practical exercise or field assessment."),("Offer","References, offer and a structured first month.")],1))}<p class="notice">Candidate data is handled under the Kenya Data Protection Act, 2019.</p></div>
<div class="card">{enquiry_form("careers", "Join the talent pool", [("careers","Talent pool"),("internship","Internship or attachment")], '<div class="field full"><label for="f-link">Link to your CV, LinkedIn or portfolio</label><input id="f-link" name="link" type="url" placeholder="https://"></div>')}</div></div></section>'''
    page("careers.html","Careers","Careers at Orion TerraMetrics: geospatial engineering, software, AI, business development, internships and attachments.", body, "Careers", True)
