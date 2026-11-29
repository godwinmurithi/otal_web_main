from ..core import *
from ..layout import *
from ..components import *

NEWS = [   # company-level announcements only; product release notes stay off the public company site (founder 2026-11-27)
 ("2026-09-20","OrionGIS launches at orionterrametrics.com","Orion TerraMetrics' AI-native platform for maps, data, field collection and dashboards goes live.",COM),
]

EVENTS = json.loads((ROOT/"content/events.json").read_text())
def events_section():
    import datetime as dt
    now = dt.datetime.now(dt.timezone.utc)
    def card(ev):
        s = dt.datetime.fromisoformat(ev["start"]); en = dt.datetime.fromisoformat(ev["end"])
        status = "Upcoming" if s > now else "Past event"
        when = s.strftime("%-d %B %Y, %H:%M") + "–" + en.strftime("%H:%M") + " EAT"
        return f'<li class="event" id="{e(ev["slug"])}"><p class="meta">{e(status)} · {e(ev["series"])}</p><h3>{e(ev["title"])}</h3><p class="event-when"><time datetime="{ev["start"]}">{e(when)}</time> · {e(ev["format"])} · {e(ev["cost"])}</p><p>{e(ev["summary"])}</p></li>'
    up = [x for x in EVENTS if dt.datetime.fromisoformat(x["start"]) > now]
    past = [x for x in EVENTS if dt.datetime.fromisoformat(x["start"]) <= now]
    uph = f'<ul class="events">{"".join(card(x) for x in up)}</ul>' if up else '<p>No events are scheduled right now. Webinars, workshops and conference appearances will be listed here with dates and registration links.</p>'
    return f'''<section class="section" id="events" aria-labelledby="ev-h"><div class="wrap"><div class="xhead"><h2 id="ev-h">Events and webinars</h2><p><a class="text-link" href="{u("contact.html?type=general")}">Invite us to speak</a></p></div>
<h3>Upcoming</h3>{uph}<h3 style="margin-top:var(--s8)">Past events</h3><ul class="events">{"".join(card(x) for x in past)}</ul></div></section>'''

def event_ld():
    return {"@context":"https://schema.org","@graph":[{"@type":"Event","name":ev["title"],"startDate":ev["start"],"endDate":ev["end"],"eventAttendanceMode":"https://schema.org/OnlineEventAttendanceMode","eventStatus":"https://schema.org/EventScheduled","location":{"@type":"VirtualLocation","url":SITE+"insights.html#"+ev["slug"]},"organizer":{"@type":"Organization","name":"Orion TerraMetrics Africa Limited","url":SITE},"isAccessibleForFree":ev["cost"]=="Free"} for ev in EVENTS]}

def insights():
    body = phero("Insights","News, perspectives and research.","What we are building, what we are learning and where to meet our team.",[("Insights",None)],"ph-dusk")
    body += f'<section class="section" id="articles"><div class="wrap"><div class="xhead"><h2>Latest from the blog</h2><p>Practical writing from the people who do the work. <a href="{u("blog/")}">All articles →</a></p></div><div class="bgrid">{news_cards(6)}</div></div></section>'
    body += f'''<section class="section soft"><div class="wrap split"><div><h2>Research and publications</h2><p>Peer research and technical notes from our team.</p><a class="arrow-link" href="{u("research.html#publications")}">Publications</a></div><div class="card"><span class="pill">Research</span><h3 style="margin-top:12px">Quantifying Tree Cover Loss in Urban Forests within Nairobi Metropolitan Area</h3><p>Earth observation research by Godwin Murithi.</p></div></div></section>
{events_section()}'''
    page("insights.html","Insights","News, articles, research and events from Orion TerraMetrics.", body, "Insights", True, ld_extra=event_ld())
    allnews = "".join(f'<li style="padding:18px 0;border-bottom:1px solid var(--line)"><span class="muted">{d}</span><h3 style="margin:4px 0">{e(t)}</h3><p style="margin:0">{e(s)} <a href="{l}" target="_blank" rel="noopener">Visit OrionGIS ↗</a></p></li>' for d,t,s,l in NEWS)
    body = phero("Insights","Newsroom","Company and product announcements from Orion TerraMetrics.",[("Insights","insights.html"),("Newsroom",None)])
    body += f'''<section class="section"><div class="wrap split wide-left" style="align-items:start"><div><h2>Announcements</h2><ul style="list-style:none;padding:0;margin:0">{allnews}</ul></div>
<aside id="media"><div class="card"><h3>Media enquiries</h3><p>Journalists and event organisers can reach our communications team for interviews, comment and speakers.</p><p><a href="mailto:{EMAIL}?subject=Media%20enquiry">{EMAIL}</a><br>{PHONE1}</p><a class="btn btn-primary btn-sm" href="{u("contact.html?type=media")}">Media enquiry form</a></div>
<div class="card" style="margin-top:16px"><h3>Brand assets</h3><p>The Orion TerraMetrics logo for editorial use.</p><a class="arrow-link" href="{u("assets/OrionLogo.svg")}" download>Download logo (SVG)</a></div></aside></div></section>'''
    page("newsroom.html","Newsroom","Company and product announcements, media enquiries and brand assets from Orion TerraMetrics.", body, "Insights", True)
