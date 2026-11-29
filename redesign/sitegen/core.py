"""Configuration, escaping, URL helpers and icons."""
import json, os, re, shutil, urllib.parse, html as H
from pathlib import Path
import sys
from data import COM, PROJECTS, SOLUTIONS, INDUSTRIES, PRODUCTS, CLIENTS, COURSES, ON_ORIONGIS

ROOT = Path(__file__).resolve().parent.parent
DIST = Path(os.environ.get("DIST", ROOT / "dist"))           # override for side builds (e.g. production checks)
BASE = os.environ.get("BASE", "/company/")
PREVIEW = os.environ.get("PREVIEW", "1") == "1"
SITE = "https://orionterrametrics.co.ke/"
ENDPOINT = "/api/contact" if BASE == "/company/" else COM + "/api/contact"
EMAIL, PHONE1, PHONE2 = "info@orionterrametrics.co.ke", "+254 799 882 124", "+254 729 212 061"
ADDRESS = "GMC Mansion, 1st Floor, Mukhtar Dadah Street, Nairobi, Kenya"
PAGES = []   # (path, title, desc, category, html)

def e(s): return H.escape(str(s), quote=True)
def u(p): return BASE + p
IMG_MANIFEST = json.loads((ROOT/"assets/img/manifest.json").read_text()) if (ROOT/"assets/img/manifest.json").exists() else {}
def img(name, alt, cls="", eager=False, sizes=""):
    """Responsive image (A01, N03): srcset from tools/make_variants.py, intrinsic width/height against layout shift,
    high priority only for the primary hero (eager), lazy below the fold."""
    m = IMG_MANIFEST.get(name)
    src = u("assets/img/"+name+".webp")
    attrs = ""
    if m:
        srcset = ", ".join([f'{u("assets/img/w/"+name+"-"+str(w)+".webp")} {w}w' for w in m["variants"]] + [f'{src} {m["w"]}w'])
        sizes = sizes or ("100vw" if eager else "(max-width: 760px) 100vw, (max-width: 1200px) 50vw, 33vw")
        attrs = f' srcset="{srcset}" sizes="{sizes}" width="{m["w"]}" height="{m["h"]}"'
    return f'<img src="{src}"{attrs} alt="{e(alt)}"{" class=%s" % chr(34)+cls+chr(34) if cls else ""} {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">'
def logo(name, alt, h=""):
    return f'<img src="{u("assets/logos/"+name)}" alt="{e(alt)}" loading="lazy">'

ICON = {
 "survey":'<path d="M12 2v8m0 0l-5 11m5-11l5 11M8 14h8"/>',
 "map":'<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2zM9 4v14m6-12v14"/>',
 "sat":'<path d="M5 19l4-4m-1-8l3 3-4 4-3-3 4-4zm8 0l3 3-4 4-3-3 4-4zM14 21a7 7 0 0 0 7-7"/>',
 "flow":'<path d="M4 6h6v5H4zM14 13h6v5h-6zM7 11v4h7M17 13V8h-7"/>',
 "db":'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
 "compass":'<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
 "shield":'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 "spark":'<path d="M12 3v4m0 10v4M3 12h4m10 0h4M6 6l2.5 2.5m7 7L18 18M6 18l2.5-2.5m7-7L18 6"/>',
 "people":'<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M15 14.5c3 0 6 1.8 6 5"/>',
 "search":'<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
 "menu":'<path d="M4 7h16M4 12h16M4 17h16"/>',
 "globe":'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 "book":'<path d="M4 5c3-1 6-1 8 1 2-2 5-2 8-1v14c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 6v14"/>',
 "hand":'<path d="M7 11l3-3 4 1 4-3 3 3-6 6-3-1-3 3-4-4z"/>',
}
def ico(k): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[k]}</svg>'
SOL_ICON = {"surveying":"survey","gis":"map","remote-sensing":"sat","transformation":"flow","data-infrastructure":"db","consulting":"compass"}

# ------------------------------------------------------------------ content approvals (A02)
APPROVALS = json.loads((ROOT/"content/approvals.json").read_text())
def approved(key):
    return APPROVALS.get(key, {}).get("status") in ("approved", "published")
def gate(key, html, inline=False):
    """Approved content renders everywhere. Unapproved content renders only in preview builds, marked;
    production builds omit it, so nothing unverified reaches orionterrametrics.co.ke."""
    if approved(key): return html
    if not PREVIEW: return ""
    tag = "span" if inline else "div"
    return f'<{tag} class="pending" data-approval="{e(key)}">{html}<span class="pending-flag">Pending approval</span></{tag}>'
