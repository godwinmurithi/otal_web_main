"""Content validation before any build (spec 01 T01: schemas, unique slugs, relationships,
images, publication state). Standard library only. Run by build.py; also `python3 -m sitegen.validate`.
Errors stop the build; nothing is written to dist or releases/."""
import datetime as _dt
import glob
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
STATUSES = {"draft", "review", "approved", "published"}
EMPLOYMENT = {"FULL_TIME", "PART_TIME", "CONTRACTOR", "INTERN", "TEMPORARY"}
# gate() keys that intentionally have no approvals row (always shown as pending in preview).
GATE_KEYS_WITHOUT_ROW = {"styleguide.demo"}


def _date(v, fmt=None):
    try:
        if fmt == "iso-datetime":
            _dt.datetime.fromisoformat(v)
        else:
            _dt.date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def _asset(path):
    return (ROOT / path).exists()


def validate(root: Path = ROOT) -> list[str]:
    errs: list[str] = []
    c = root / "content"

    def load(name):
        try:
            return json.loads((c / name).read_text())
        except Exception as exc:  # noqa: BLE001 - report every broken file, not just the first
            errs.append(f"{name}: not valid JSON ({exc})")
            return None

    approvals = load("approvals.json") or {}
    for k, v in approvals.items():
        if k.startswith("_"):
            continue
        for f in ("status", "claim", "owner", "needs"):
            if f not in v:
                errs.append(f"approvals.json {k}: missing '{f}'")
        if v.get("status") not in STATUSES:
            errs.append(f"approvals.json {k}: status '{v.get('status')}' not in {sorted(STATUSES)}")

    # Every gate("key") in the generator has an approvals row (a typo would silently hide content
    # in production); case.<slug> gates are checked against cases.json below.
    for py in glob.glob(str(root / "sitegen" / "**" / "*.py"), recursive=True):
        if py.endswith("validate.py"):
            continue
        for key in re.findall(r"gate\(\s*[\"']([a-z0-9._-]+)[\"']", Path(py).read_text()):
            if key.endswith(".") or key in GATE_KEYS_WITHOUT_ROW:
                continue
            if key not in approvals:
                errs.append(f"{Path(py).relative_to(root)}: gate('{key}') has no row in approvals.json")

    cases = load("cases.json") or {}
    for slug, case in cases.items():
        if slug.startswith("_"):
            continue
        if not SLUG.match(slug):
            errs.append(f"cases.json: bad slug '{slug}'")
        if f"case.{slug}" not in approvals:
            errs.append(f"cases.json {slug}: no 'case.{slug}' row in approvals.json")
        for f in ("status", "challenge", "approach", "deliverables", "results"):
            if f not in case:
                errs.append(f"cases.json {slug}: missing '{f}'")

    sols = load("solutions.json") or {}
    for slug, sol in sols.items():
        if slug.startswith("_"):
            continue
        if not SLUG.match(slug):
            errs.append(f"solutions.json: bad slug '{slug}'")
        for f in ("challenges", "methods", "deliverables", "faqs"):
            if not isinstance(sol.get(f), list) or not sol.get(f):
                errs.append(f"solutions.json {slug}: '{f}' must be a non-empty list")

    events = load("events.json") or []
    seen = set()
    for i, ev in enumerate(events):
        s = ev.get("slug", "")
        where = f"events.json [{i}] {s or '?'}"
        if not SLUG.match(s):
            errs.append(f"{where}: bad slug")
        if s in seen:
            errs.append(f"{where}: duplicate slug")
        seen.add(s)
        for f in ("title", "start", "end", "format", "summary"):
            if not ev.get(f):
                errs.append(f"{where}: missing '{f}'")
        if not (_date(ev.get("start"), "iso-datetime") and _date(ev.get("end"), "iso-datetime")):
            errs.append(f"{where}: start/end must be ISO date-times")
        elif _dt.datetime.fromisoformat(ev["end"]) < _dt.datetime.fromisoformat(ev["start"]):
            errs.append(f"{where}: ends before it starts")

    vac = load("vacancies.json") or {}
    seen = set()
    for i, v in enumerate(vac.get("vacancies") or []):
        s = v.get("slug", "")
        where = f"vacancies.json [{i}] {s or '?'}"
        if not SLUG.match(s) or s in seen:
            errs.append(f"{where}: bad or duplicate slug")
        seen.add(s)
        for f in ("title", "department", "location", "employment_type", "posted", "deadline", "summary",
                  "responsibilities", "qualifications", "instructions", "approved_by"):
            if not v.get(f):
                errs.append(f"{where}: missing '{f}' (only approved vacancies are listed)")
        if v.get("employment_type") and v["employment_type"] not in EMPLOYMENT:
            errs.append(f"{where}: employment_type must be one of {sorted(EMPLOYMENT)}")
        if not (_date(v.get("posted")) and _date(v.get("deadline"))):
            errs.append(f"{where}: posted/deadline must be YYYY-MM-DD")
        elif v["deadline"] < v["posted"]:
            errs.append(f"{where}: deadline before posted")

    seen = set()
    for f in sorted(glob.glob(str(c / "blog" / "*.json"))):
        name = f"blog/{Path(f).name}"
        try:
            p = json.loads(Path(f).read_text())
        except Exception as exc:  # noqa: BLE001
            errs.append(f"{name}: not valid JSON ({exc})")
            continue
        s = p.get("slug", "")
        if not SLUG.match(s) or s in seen:
            errs.append(f"{name}: bad or duplicate slug '{s}'")
        seen.add(s)
        for k in ("title", "date", "excerpt", "html", "author"):
            if not p.get(k):
                errs.append(f"{name}: missing '{k}'")
        if not _date(p.get("date")) or (p.get("modified") and not _date(p.get("modified"))):
            errs.append(f"{name}: date/modified must be YYYY-MM-DD")
        if p.get("cover") and not (root / p["cover"]).exists():
            errs.append(f"{name}: cover image {p['cover']} not found")
    return errs


def check_or_exit() -> None:
    errs = validate()
    if errs:
        for x in errs:
            print(f"  CONTENT ERROR {x}")
        raise SystemExit(f"content validation failed ({len(errs)} errors): nothing was built")
    print("content valid")


if __name__ == "__main__":
    check_or_exit()
