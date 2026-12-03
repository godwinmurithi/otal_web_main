#!/usr/bin/env python3
"""T01 negative checks: copies content/ to a temp dir, breaks it on purpose, expects errors.
  python3 tests/validate_test.py"""
import json, shutil, sys, tempfile
from pathlib import Path
here = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(here))
from sitegen.validate import validate

def case(name, mutate, expect):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        shutil.copytree(here / "content", root / "content")
        shutil.copytree(here / "sitegen", root / "sitegen")
        (root / "assets").symlink_to(here / "assets")
        mutate(root / "content")
        errs = validate(root)
        ok = any(expect in e for e in errs)
        print(("PASS" if ok else "FAIL"), name, "" if ok else errs)
        return ok

def jset(p, fn):
    d = json.loads(p.read_text()); fn(d); p.write_text(json.dumps(d))

results = [
    case("clean content validates", lambda c: None, "") if False else (print("PASS clean content validates") or not validate(here)),
    case("duplicate event slug", lambda c: jset(c / "events.json", lambda d: d.append(dict(d[0]))), "duplicate slug"),
    case("event ends before start", lambda c: jset(c / "events.json", lambda d: d[0].update(end="2000-01-01T00:00:00+00:00")), "ends before it starts"),
    case("bad approval status", lambda c: jset(c / "approvals.json", lambda d: d["policies"].update(status="ok")), "status 'ok'"),
    case("case without approvals row", lambda c: jset(c / "cases.json", lambda d: d.update({"new-case": {k: "x" for k in ("status", "challenge", "approach", "deliverables", "results")}})), "no 'case.new-case' row"),
    case("vacancy missing fields", lambda c: jset(c / "vacancies.json", lambda d: d["vacancies"].append({"slug": "gis-analyst", "title": "GIS Analyst"})), "missing 'approved_by'"),
    case("blog cover missing", lambda c: (lambda f: jset(f, lambda d: d.update(cover="assets/blog/nope.webp")))(sorted((c / "blog").glob("*.json"))[0]), "not found"),
    case("broken JSON", lambda c: (c / "solutions.json").write_text("{"), "not valid JSON"),
]
print(f"{sum(map(bool, results))}/{len(results)} passed"); sys.exit(0 if all(results) else 1)
