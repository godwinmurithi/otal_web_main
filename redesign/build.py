#!/usr/bin/env python3
"""Build the Orion TerraMetrics corporate site into redesign/dist.

  BASE=/company/ PREVIEW=1 python3 redesign/build.py   # preview at orionterrametrics.com/company/
  BASE=/ PREVIEW=0 python3 redesign/build.py           # production at orionterrametrics.co.ke

Standard library only. Layout: sitegen/core.py (config + page shell), layout.py (header,
footer), components.py (shared components), pages/*.py (one renderer per page type),
release.py (output). Content lives in data.py and content/.
"""
from sitegen.core import PAGES, DIST, BASE, PREVIEW
from sitegen.pages import home, solutions, industries, work, technology, insights, company, careers, partners, academy, contact, trust, blog, system
from sitegen import release

# Content that must be approved before any production build (01 §11 release blockers):
# draft policies cannot be published and placeholder photography cannot reach production.
PRODUCTION_REQUIRED = ["policies", "placeholder.images"]

def build():
    from sitegen.validate import check_or_exit
    check_or_exit()  # T01: schemas, slugs, relationships, images; refuses to build on errors
    if not PREVIEW:
        import os
        from sitegen.core import approved, APPROVALS
        missing = [k for k in PRODUCTION_REQUIRED if not approved(k)]
        if missing and os.environ.get("ALLOW_BLOCKED") != "1":
            for k in missing: print(f"  RELEASE BLOCKER {k}: {APPROVALS[k]['needs']} (owner: {APPROVALS[k]['owner']})")
            raise SystemExit("production build refused: approve the items above in content/approvals.json (ALLOW_BLOCKED=1 builds for inspection only)")
    home.home(); solutions.solutions(); industries.industries()
    work.clients(); work.portfolio()
    technology.research(); technology.technology()
    insights.insights()
    company.profiles(); company.responsibility(); company.company()
    careers.internships(); careers.careers(); careers.vacancy_pages()
    partners.partners(); academy.academy(); contact.contact(); trust.trust(); blog.blog()
    system.proposal(); system.notfound(); system.styleguide(); system.directory()
    release.write()
    print(f"built {len(PAGES)} pages into {DIST} (BASE={BASE}, preview={PREVIEW})")

if __name__ == "__main__":
    import sys
    if "--rollback" in sys.argv:
        print(f"dist -> {release.rollback()}")
    else:
        build()
