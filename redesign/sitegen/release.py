"""Write the built pages, assets, search index, sitemap, robots and legacy redirects."""
from .core import *

LEGACY = {"index01.html":"index.html","service-details.html":"solutions.html","starter-page.html":"index.html","portfolio-details_v1.html":"portfolio.html","CloudGIS.html":"technology.html","OrionSpatialDataHub.html":"technology.html#data-hub","SpatialDataHub.html":"technology.html#data-hub"}

def write():
    if DIST.exists(): shutil.rmtree(DIST)
    (DIST/"assets").mkdir(parents=True)
    shutil.copytree(ROOT/"assets/img", DIST/"assets/img"); shutil.copytree(ROOT/"assets/logos", DIST/"assets/logos"); shutil.copytree(ROOT/"assets/blog", DIST/"assets/blog")
    for f in ["OrionLogo.svg","OrionLogo.png","favicon.png","apple-touch-icon.png"]: shutil.copy(ROOT/"assets"/f, DIST/"assets"/f)
    shutil.copy(ROOT/"src/site.css", DIST/"assets/site.css"); shutil.copy(ROOT/"src/site.js", DIST/"assets/site.js")
    idx = []
    for path, title, desc, cat, featured, kw, doc in PAGES:
        out = DIST/path; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(doc)
        idx.append({"u":"" if path=="index.html" else (path[:-10] if path.endswith("/index.html") else path),"t":title,"d":desc,"c":cat,"k":kw,"f":featured and cat in("Solution","Industry")})
    (DIST/"search-index.json").write_text(json.dumps(idx))
    for old, new in LEGACY.items():
        (DIST/old).write_text(f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{SITE}{new}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={u(new)}"><a href="{u(new)}">This page has moved.</a>')
    (DIST/"redirects.json").write_text(json.dumps(LEGACY, indent=1))
    urls = "".join(f"<url><loc>{SITE}{'' if p[0]=='index.html' else (p[0][:-10] if p[0].endswith('/index.html') else p[0])}</loc></url>" for p in PAGES)
    (DIST/"sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    (DIST/"robots.txt").write_text("User-agent: *\nDisallow: /\n" if PREVIEW else f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
