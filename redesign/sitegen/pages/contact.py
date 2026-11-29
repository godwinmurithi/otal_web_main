from ..core import *
from ..layout import *
from ..components import *

def contact():
    body = phero("Contact","Contact us","Tell us about your project. A specialist will reply within two working days.",[("Contact",None)],"ph-hero")
    body += f'''<section class="section"><div class="wrap contact-grid"><div>{enquiry_form("project")}</div>
<aside class="contact-side" id="office"><h3>Head office</h3><p>Orion TerraMetrics Africa Limited<br>{e(ADDRESS)}</p><p><a href="tel:+254799882124">{PHONE1}</a><br><a href="tel:+254729212061">{PHONE2}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p><p class="dim">Monday to Friday, 8:00 to 17:00 EAT</p><a class="arrow-link" href="https://www.google.com/maps/search/?api=1&query=GMC+Mansion+Mukhtar+Dadah+Street+Nairobi" target="_blank" rel="noopener">Open in Google Maps</a>
<hr><h3>Using OrionGIS?</h3><p>Product support, accounts and billing are handled on the OrionGIS site.</p><a class="arrow-link" href="{COM}/contact" target="_blank" rel="noopener">OrionGIS support ↗</a>
<hr><h3>Where we work</h3><p>Projects across Kenya, Somalia, Somaliland and Zimbabwe. OrionGIS is used worldwide.</p></aside></div></section>
<script>(function(){{var q=new URLSearchParams(location.search),t=q.get("type"),m=q.get("msg");if(t){{var r=document.querySelector('input[data-k="'+t+'"]');if(r)r.checked=true;}}if(m){{var a=document.getElementById("f-msg");if(a)a.value=m;}}}})();</script>'''
    page("contact.html","Contact","Contact Orion TerraMetrics: discuss a project, request a proposal, book a consultation, partnerships and media.", body, "Contact", True)
