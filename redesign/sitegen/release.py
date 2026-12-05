"""Write a release (R08): build into releases/<id>/, validate it, then atomically point
dist -> releases/<id>. A failed build or failed validation leaves the previous dist untouched.
The previous releases are kept (KEEP) so `python3 build.py --rollback` can switch back.
"""
import datetime, html.parser
from .core import *
from .layout import canonical_path

RELEASES = Path(os.environ.get("RELEASES", ROOT / "releases"))
KEEP = 5

# Legacy routes (spec 01 §5): every indexed URL of the old static site and of the WordPress
# blog keeps working. Values are canonical destinations; production serves them as nginx 301s
# (dist/redirects.nginx), the static build also writes a noindex meta-refresh page per route.
LEGACY = {"index01.html":"index.html","service-details.html":"solutions.html","starter-page.html":"index.html","portfolio-details_v1.html":"portfolio.html","CloudGIS.html":"technology.html","CloudGIS":"technology.html","OrionSpatialDataHub.html":"technology.html#data-hub","SpatialDataHub.html":"technology.html#data-hub","orion-gis-course.html":"introduction-to-GIS-using-QGIS.html",
          # WordPress: renamed posts (WordPress already redirects these slugs; keep them)
          "blog/the-5-components-of-gis/":"blog/the-components-of-geographic-information-systems-gis/",
          "blog/how-gis-powers-your-world/":"blog/how-geographic-information-systems-gis-powers-your-world/",
          "blog/what-is-a-gis-used-for-complete-guide-for-beginners/":"blog/what-is-a-gis/",
          # WordPress archives and listings collapse into the blog index (category filters are client-side)
          "blog/latest/":"blog/","blog/latest/page/2/":"blog/","blog/page/2/":"blog/",
          "blog/author/godwin/":"blog/","blog/author/orion/":"blog/",
          "blog/young-blonde-woman-looking-around-on-terrace/":"blog/",
          # WordPress events calendar -> Insights events (past events need migrating, see implementation-status W3 P06)
          "blog/events/":"insights.html#events","blog/events/month/":"insights.html#events","blog/events/today/":"insights.html#events","blog/events/list/":"insights.html#events",
          "blog/event/autocad-training/":"insights.html#autocad-training","blog/event/automating-gis-workflows-in-qgis/":"insights.html#automating-gis-workflows-in-qgis","blog/event/editing-tin-surfaces-with-boundaries-breakline/":"insights.html#editing-tin-surfaces-with-boundaries-breakline"}
WP_PREFIX_REDIRECTS = {"blog/category/":"blog/","blog/tag/":"blog/","blog/author/":"blog/","blog/events/":"insights.html#events","blog/event/":"insights.html#events"}
for _c in ["business","gis-and-mapping","gis-and-mapping/page/2","gis-and-surveying-industry-insights-orion-terrametrics","gis-and-surveying-industry-insights-orion-terrametrics/page/2","land-surveying","learning-hub-gis-resources","remote-sensing","sustainable-development","technology"]:
    LEGACY[f"blog/category/{_c}/"] = "blog/"
for _t in ["arcgis","data","future","gis","mapping","qgis","skills","software","woman","young"]:
    LEGACY[f"blog/tag/{_t}/"] = "blog/"

class _Refs(html.parser.HTMLParser):
    def __init__(self): super().__init__(); self.refs = []; self.h1 = 0; self.title = False; self.desc = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1": self.h1 += 1
        if tag == "title": self.title = True
        if tag == "meta" and a.get("name") == "description" and a.get("content"): self.desc = True
        for k in ("href", "src"):
            v = a.get(k)
            if v and v.startswith(BASE) and not (tag == "link" and a.get("rel") == "canonical"): self.refs.append(v)

def validate(rel):
    """Release-blocking checks on the built files. Returns a list of problems (empty = pass)."""
    problems, routes = [], set()
    for path, title, desc, cat, featured, kw, doc, index in PAGES:
        if path in routes: problems.append(f"duplicate route {path}")
        routes.add(path)
        p = _Refs(); p.feed(doc)
        if not p.title or not p.desc: problems.append(f"{path}: missing title or description")
        if p.h1 != 1: problems.append(f"{path}: {p.h1} h1 elements")
        for ref in set(p.refs):
            target = ref[len(BASE):].split("#")[0].split("?")[0]
            f = rel / target
            if target == "" or target.endswith("/"): f = f / "index.html"
            if not f.exists(): problems.append(f"{path}: broken internal reference {ref}")
    titles = {}
    for pg in PAGES: titles.setdefault(pg[1], []).append(pg[0])
    problems += [f"duplicate title '{t}': {', '.join(ps)}" for t, ps in titles.items() if len(ps) > 1]
    for old, new in LEGACY.items():
        dest = rel / (new.split("#")[0] or "index.html")
        if new.split("#")[0].endswith("/"): dest = dest / "index.html"
        if not dest.exists(): problems.append(f"redirect {old} -> {new}: destination missing")
    return problems

def _write_into(rel):
    (rel/"assets").mkdir(parents=True)
    for d in ["img", "logos", "blog", "og", "fonts"]:  # img includes w/ variants
        if (ROOT/"assets"/d).exists(): shutil.copytree(ROOT/"assets"/d, rel/"assets"/d)
    for f in ["OrionLogo.svg","OrionLogo.png","favicon.png","apple-touch-icon.png"]: shutil.copy(ROOT/"assets"/f, rel/"assets"/f)
    (rel/"assets/site.css").write_text((ROOT/"src/fonts.css").read_text() + (ROOT/"src/site.css").read_text()); shutil.copy(ROOT/"src/site.js", rel/"assets/site.js")
    idx = []
    for path, title, desc, cat, featured, kw, doc, index in PAGES:
        out = rel/path; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(doc)
        if index:   # site search covers public pages only
            idx.append({"u":canonical_path(path),"t":title,"d":desc,"c":cat,"k":kw,"f":featured and cat in("Solution","Industry")})
    (rel/"search-index.json").write_text(json.dumps(idx))
    (rel/"qa-routes.json").write_text(json.dumps([canonical_path(p[0]) for p in PAGES]))
    for old, new in LEGACY.items():
        out = rel/(old + "index.html" if old.endswith("/") else old)
        if out.exists(): continue          # never shadow a real page
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{SITE}{new}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={u(new)}"><a href="{u(new)}">This page has moved.</a>')
    (rel/"redirects.json").write_text(json.dumps(LEGACY, indent=1))
    ngx = ["# Generated by build.py: legacy routes -> canonical (301). Include inside the corporate server block."]
    for old, new in sorted(LEGACY.items()):
        ngx.append(f"location = {BASE}{old} {{ return 301 {BASE}{new}; }}")
        if old.endswith("/"): ngx.append(f"location = {BASE}{old.rstrip('/')} {{ return 301 {BASE}{new}; }}")
    for pre, new in WP_PREFIX_REDIRECTS.items():
        ngx.append(f"location ^~ {BASE}{pre} {{ return 301 {BASE}{new}; }}")
    (rel/"redirects.nginx").write_text("\n".join(ngx) + "\n")
    urls = "".join(f"<url><loc>{SITE}{canonical_path(p[0])}</loc></url>" for p in PAGES if p[7])
    (rel/"sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    (rel/"robots.txt").write_text("User-agent: *\nDisallow: /\n" if PREVIEW else f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")

def _switch(target):
    tmp = DIST.parent / (".next-" + DIST.name)
    if tmp.is_symlink() or tmp.exists(): tmp.unlink()
    tmp.symlink_to(os.path.relpath(target, DIST.parent))
    if DIST.exists() and not DIST.is_symlink(): shutil.rmtree(DIST)   # one-time migration from a plain directory
    os.replace(tmp, DIST)                                              # atomic rename over the old symlink

def write():
    RELEASES.mkdir(parents=True, exist_ok=True)
    rid = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    rel = RELEASES / rid
    try:
        _write_into(rel)
        problems = validate(rel)
    except Exception:
        shutil.rmtree(rel, ignore_errors=True); raise
    if problems:
        bad = RELEASES / (rid + ".failed")
        rel.rename(bad)
        for p in problems: print("  BLOCKER " + p, file=sys.stderr)
        raise SystemExit(f"release {rid} failed validation ({len(problems)} problems); dist/ unchanged; kept at {bad}")
    (rel/"RELEASE").write_text(json.dumps({"id":rid,"base":BASE,"preview":PREVIEW,"pages":len(PAGES)}))
    _switch(rel)
    done = sorted(p for p in RELEASES.iterdir() if p.is_dir() and not p.name.endswith(".failed"))
    for old in done[:-KEEP]: shutil.rmtree(old)
    for old in sorted(p for p in RELEASES.iterdir() if p.name.endswith(".failed"))[:-2]: shutil.rmtree(old)
    return rel

def rollback():
    current = DIST.resolve() if DIST.is_symlink() else None
    done = sorted(p for p in RELEASES.iterdir() if p.is_dir() and not p.name.endswith(".failed"))
    older = [p for p in done if current is None or p.name < current.name]
    if not older: raise SystemExit("no earlier release to roll back to")
    _switch(older[-1])
    return older[-1]
