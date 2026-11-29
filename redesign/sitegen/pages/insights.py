from ..core import *
from ..layout import *
from ..components import *

NEWS = [   # company-level announcements only; product release notes stay off the public company site (founder 2026-11-27)
 ("2026-09-20","OrionGIS launches at orionterrametrics.com","Orion TerraMetrics' AI-native platform for maps, data, field collection and dashboards goes live.",COM),
]

def insights():
    body = phero("Insights","News, perspectives and research.","What we are building, what we are learning and where to meet our team.",[("Insights",None)],"ph-dusk")
    body += f'<section class="section" id="articles"><div class="wrap"><div class="xhead"><h2>Latest from the blog</h2><p>Practical writing from the people who do the work. <a href="{u("blog/")}">All articles →</a></p></div><div class="bgrid">{news_cards(6)}</div></div></section>'
    body += f'''<section class="section soft"><div class="wrap split"><div><h2>Research and publications</h2><p>Peer research and technical notes from our team.</p><a class="arrow-link" href="{u("research.html#publications")}">Publications</a></div><div class="card"><span class="pill">Research</span><h3 style="margin-top:12px">Quantifying Tree Cover Loss in Urban Forests within Nairobi Metropolitan Area</h3><p>Earth observation research by Godwin Murithi.</p></div></div></section>
<section class="section" id="events"><div class="wrap prose"><span class="eyebrow">Events and webinars</span><h2>Where to meet us</h2><p>There are no events scheduled right now. Webinars, workshops and conference appearances will be listed here with dates and registration links.</p><p><a class="arrow-link" href="{u("contact.html?type=general")}">Invite us to speak</a></p></div></section>'''
    page("insights.html","Insights","News, articles, research and events from Orion TerraMetrics.", body, "Insights", True)
    allnews = "".join(f'<li style="padding:18px 0;border-bottom:1px solid var(--line)"><span class="muted">{d}</span><h3 style="margin:4px 0">{e(t)}</h3><p style="margin:0">{e(s)} <a href="{l}" target="_blank" rel="noopener">Visit OrionGIS ↗</a></p></li>' for d,t,s,l in NEWS)
    body = phero("Insights","Newsroom","Company and product announcements from Orion TerraMetrics.",[("Insights","insights.html"),("Newsroom",None)])
    body += f'''<section class="section"><div class="wrap split wide-left" style="align-items:start"><div><h2>Announcements</h2><ul style="list-style:none;padding:0;margin:0">{allnews}</ul></div>
<aside id="media"><div class="card"><h3>Media enquiries</h3><p>Journalists and event organisers can reach our communications team for interviews, comment and speakers.</p><p><a href="mailto:{EMAIL}?subject=Media%20enquiry">{EMAIL}</a><br>{PHONE1}</p><a class="btn btn-primary btn-sm" href="{u("contact.html?type=media")}">Media enquiry form</a></div>
<div class="card" style="margin-top:16px"><h3>Brand assets</h3><p>The Orion TerraMetrics logo for editorial use.</p><a class="arrow-link" href="{u("assets/OrionLogo.svg")}" download>Download logo (SVG)</a></div></aside></div></section>'''
    page("newsroom.html","Newsroom","Company and product announcements, media enquiries and brand assets from Orion TerraMetrics.", body, "Insights", True)
