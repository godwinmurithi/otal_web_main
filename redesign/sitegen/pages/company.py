from ..core import *
from ..layout import *
from ..components import *

def profiles():
    body = phero("Leadership","Godwin Murithi","Chief Executive Officer, Orion TerraMetrics Africa Limited",[("Company","about.html"),("Leadership","leadership.html"),("Godwin Murithi",None)])
    body += f'''<section class="section"><div class="wrap split wide-left" style="align-items:start"><div class="prose"><h2>Profile</h2><p>Godwin is a GIS developer and systems specialist with more than five years of experience delivering enterprise GIS across public health, utilities and infrastructure: ArcGIS Enterprise, real-time geospatial streaming, IoT data platforms and spatial analytics. He leads the vision for OrionGIS and Orion AI.</p>
<h3>Experience</h3><ul><li>Senior GIS Specialist, CTI Africa (2023 to present): enterprise GIS for water, electricity and health with ArcGIS Enterprise, Velocity and Kafka; training across Kenya, Uganda and Tanzania.</li><li>GIS Analyst, Digireg International (2022 to 2023): cadastral and tax mapping automation for urban councils.</li><li>GIS Technician, GeoPsy Research (2021 to 2022): climate and disaster spatial analytics.</li></ul>
<h3>Selected work</h3><ul><li>Utility GIS platform for a national water development agency.</li><li>Disease surveillance mapping for rural county health departments.</li><li>Digital health GIS integrating community health data with national systems.</li></ul>
<h3>Education and research</h3><p>BSc Geoinformatics, The Technical University of Kenya. Research: "Quantifying Tree Cover Loss in Urban Forests within Nairobi Metropolitan Area using Earth Observation Data".</p></div>
<aside><div class="media-frame">{img("godwin","Godwin Murithi")}</div><p class="notice" style="margin-top:14px">Verify: the experience list comes from the current site and may need updating for the CEO role.</p></aside></div></section>'''
    page("Godwin-Murithi.html","Godwin Murithi, CEO","Godwin Murithi, Chief Executive Officer of Orion TerraMetrics Africa Limited.", body, "Company")

def responsibility():
    body = phero("Company","Corporate responsibility","We measure our contribution by what others can do with the data, skills and tools we share.",[("Company","about.html"),("Corporate responsibility",None)],"naivasha-sentinel2")
    body += f'''<section class="section"><div class="wrap grid g3">
<div class="card"><div class="icon">{ico('globe')}</div><h3>Open data for everyone</h3><p>The Global Data Index on OrionGIS lets anyone find and download open spatial data for free.</p><a class="arrow-link" href="{COM}/data" target="_blank" rel="noopener">Explore the data ↗</a></div>
<div class="card"><div class="icon">{ico('book')}</div><h3>Skills</h3><p>A free beginner GIS course, student attachments and training for public institutions through the Orion Academy.</p><a class="arrow-link" href="{u("courses.html")}">Orion Academy</a></div>
<div class="card"><div class="icon">{ico('people')}</div><h3>Public-interest work</h3><p>Health facility mapping and reporting for county governments and faith-based health networks.</p><a class="arrow-link" href="{u("health.html")}">Health and development</a></div></div></section>'''
    body += cta()
    page("responsibility.html","Corporate responsibility","Open data, skills and public-interest work at Orion TerraMetrics.", body, "Company", True)

def company():
    body = phero("Company","About Orion TerraMetrics","Orion TerraMetrics is an AI-native geospatial company. Headquartered in Nairobi, we combine field surveying, Earth observation and AI, and we develop OrionGIS, the AI-powered geospatial workspace.",[("Company",None)],"about-team")
    body += statement('Our story', id='story', small= "Orion TerraMetrics began as a surveying and GIS practice for engineers, counties and development programmes. Clients kept asking for one thing: data they could keep using after the project closed. So we built OrionGIS. Today our surveyors, analysts and software engineers work as one company, and the platform they build is used by organisations worldwide.")
    body += f'''<section class="mvv" id="mission"><div class="wrap mvv-grid">
<div><p class="hx-kicker">Mission</p><h2>Put trustworthy location intelligence in the hands of every organisation that plans, builds, lends, sells or serves.</h2></div>
<div><p class="hx-kicker">Vision</p><h2>A world where every decision about a place is made on the ground truth.</h2></div></div>
<div class="wrap"><p class="hx-kicker" style="margin-top:56px">What we stand for</p>{ruled([("Accuracy we can prove","Every figure traces back to a measurement or a source."),("Your data stays yours","We never reuse a client's data beyond the engagement."),("Field checks first","We visit the site before we build a model."),("Built for handover","Systems your team can run after we leave."),("Honest about what we know","We say what the data can and cannot tell you.")],3)}<p class="notice" style="margin-top:28px">Proposed wording for management approval: mission, vision and values.</p></div></section>'''
    people = [("godwin","Godwin Murithi","Chief Executive Officer","Leads the vision for Orion TerraMetrics, OrionGIS and Orion AI. A geospatial systems specialist who has delivered enterprise GIS for water, power, health and government across multiple countries.","Godwin-Murithi.html"),("nicholas","Nicholas Mutethia","Chief Operations Officer","Runs delivery. A geospatial engineer specialising in surveying, drone mapping and infrastructure planning, accountable for precision on every project.",None)]
    ppl = "".join(f'<div class="leader">{img(i,n)}<div><h3>{e(n)}</h3><p class="role">{e(r)}</p><p>{e(b)}</p>{f"<a class=arrow-link href={chr(34)+u(l)+chr(34)}>Full profile</a>" if l else ""}</div></div>' for i,n,r,b,l in people)
    lead_sec = f'<section class="section" id="leadership"><div class="wrap"><div class="xhead"><h2>Leadership</h2><p>The people accountable for our work and our clients\' trust.</p></div><div class="leaders">{ppl}</div></div></section>'
    body += lead_sec
    body += f'<section class="section"><div class="wrap chips-big"><a href="{u("careers.html")}"><b>Careers</b><span>Build technology that shapes how the world sees itself.</span></a><a href="{u("responsibility.html")}"><b>Responsibility</b><span>Open data, skills and public-interest work.</span></a><a href="{u("trust.html")}"><b>Trust and governance</b><span>Security, privacy and ethics.</span></a></div></section>'
    body += cta()
    page("about.html","About us","About Orion TerraMetrics Africa Limited: an AI-native location intelligence company in Nairobi. Our story, mission, values and leadership.", body, "Company", True)
    page("leadership.html","Leadership","The leadership team of Orion TerraMetrics Africa Limited.", phero("Company","Leadership","The people accountable for our work and our clients' trust.",[("Company","about.html"),("Leadership",None)],"ph-dusk")+lead_sec+cta("Talk to our leadership","Partnerships, investment and strategic engagements.",("Contact leadership","contact.html?type=general"),("Partner with us","partners.html")), "Company", True)
