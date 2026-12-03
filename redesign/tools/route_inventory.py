#!/usr/bin/env python3
"""Route inventory (spec 01 §5, W0): crawl the live legacy site, list the legacy
files in the repository root and the routes the new build produces, and report
every legacy route that has no destination in the new build.

  python3 tools/route_inventory.py [--live https://orionterrametrics.co.ke] [--max 400] [--out reports/routes.json]

Standard library only. Run `python3 build.py` first so dist/ exists.
"""
import argparse, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # redesign/
REPO = ROOT.parent
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
SKIP = re.compile(r"\.(css|js|png|jpe?g|webp|gif|svg|ico|pdf|zip|woff2?|ttf|mp4|xml|txt|json)$|/wp-(content|includes|json|admin)/|/feed/?$|/xmlrpc|\?replytocom=", re.I)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            ctype = r.headers.get("content-type", "")
            body = r.read(2_000_000).decode("utf-8", "replace") if "html" in ctype else ""
            return r.status, r.geturl(), body
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception as e:  # network error is recorded, not fatal
        return 0, url, str(e)

def crawl(start, limit):
    host = urllib.parse.urlparse(start).netloc
    seen, queue, out = set(), [start], []
    while queue and len(out) < limit:
        url = queue.pop(0)
        key = url.split("#")[0]
        if key in seen: continue
        seen.add(key)
        status, final, body = fetch(key)
        title = (re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I) or [None, ""])[1].strip()
        out.append({"url": key, "status": status, "final": final, "title": re.sub(r"\s+", " ", title)[:120]})
        for href in re.findall(r'href=["\']([^"\'#]+)', body):
            nxt = urllib.parse.urljoin(key, href.strip())
            p = urllib.parse.urlparse(nxt)
            if p.scheme in ("http", "https") and p.netloc.replace("www.", "") == host.replace("www.", "") and not SKIP.search(p.path):
                nxt = p._replace(fragment="", query="").geturl()
                if nxt not in seen: queue.append(nxt)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", default="https://orionterrametrics.co.ke/")
    ap.add_argument("--max", type=int, default=400)
    ap.add_argument("--out", default=str(ROOT / "reports" / "routes.json"))
    a = ap.parse_args()
    dist = ROOT / "dist"
    if not dist.exists(): sys.exit("dist/ missing: run python3 build.py first")
    built = sorted(str(p.relative_to(dist)) for p in dist.rglob("*.html"))
    redirects = json.loads((dist / "redirects.json").read_text()) if (dist / "redirects.json").exists() else {}
    def built_route(path):
        path = path.lstrip("/")
        if path in ("", "index.html"): return "index.html"
        if path in redirects: return "redirect:" + redirects[path]
        if path in built: return path
        if path.rstrip("/") + "/index.html" in built: return path.rstrip("/") + "/index.html"
        return None
    repo_legacy = sorted(p.name for p in REPO.glob("*.html"))
    live = crawl(a.live, a.max)
    rows, missing = [], []
    for r in live:
        path = urllib.parse.urlparse(r["url"]).path
        dest = built_route(path)
        rows.append({**r, "path": path, "new_build": dest})
        if r["status"] == 200 and dest is None: missing.append(path)
    for f in repo_legacy:
        if built_route(f) is None and f"/{f}" not in missing: missing.append("/" + f)
    rep = {"live_origin": a.live, "live_pages": rows, "repo_legacy_files": repo_legacy,
           "new_build_pages": built, "redirects": redirects, "legacy_without_destination": sorted(set(missing))}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(rep, indent=1))
    ok = sum(1 for r in rows if r["status"] == 200)
    print(f"live crawled {len(rows)} ({ok} x 200); repo legacy files {len(repo_legacy)}; new build pages {len(built)}; redirects {len(redirects)}")
    print(f"legacy routes with no destination in the new build: {len(rep['legacy_without_destination'])}")
    for m in rep["legacy_without_destination"]: print("  - " + m)
    print(f"report: {a.out}")
    return 1 if rep["legacy_without_destination"] else 0

if __name__ == "__main__":
    sys.exit(main())
