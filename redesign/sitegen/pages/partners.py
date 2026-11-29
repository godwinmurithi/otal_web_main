from ..core import *
from ..layout import *
from ..components import *

def partners():
    types = [("Technology partners","Integrate with OrionGIS through APIs, OGC services and QGIS."),("Delivery partners","Survey, GIS and IT firms that deliver programmes with us in new regions."),("Institutional collaboration","Universities and research groups working with our R&D team."),("Development partners","Donors and NGOs designing data programmes with us.")]
    th = "".join(f'<div class="card"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a,b in types)
    body = phero("Partners","Grow with us.","Technology firms, delivery partners, universities and development organisations that share our standards, and reach new markets with us.",[("Partners",None)],"ph-logi")
    body += f'<section class="section"><div class="wrap"><div class="grid g4">{th}</div></div></section><section class="section soft" id="become"><div class="wrap split" style="align-items:start"><div><span class="eyebrow">Become a partner</span><h2>Tell us how you would like to work together.</h2><p>Tell us about your organisation and the collaboration you have in mind.</p></div><div class="card">{enquiry_form("partnership", None, [("partnership","Become a partner"),("research","Institutional collaboration")])}</div></div></section>'
    page("partners.html","Partners","Technology, delivery, institutional and development partnerships with Orion TerraMetrics.", body, "Partners", True)
