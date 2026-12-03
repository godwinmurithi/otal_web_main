# Corporate site: build, preview, deploy and rollback runbook

Nothing in this runbook touches OrionGIS (the application, its database or its deployment). Production steps (W8) need explicit management approval.

## Build

```
cd redesign
BASE=/company/ PREVIEW=1 python3 build.py     # preview build: noindex everywhere, unapproved content shown with markers
BASE=/ PREVIEW=0 python3 build.py             # production build: refuses to run while required approvals are missing
```

Every build writes `releases/<UTC id>/`, validates it (unique routes, title, description, a single H1, every internal reference resolves, every redirect target exists), then atomically switches the `dist` symlink. A failed validation leaves `dist` unchanged and keeps the failed release as `releases/<id>.failed` for inspection. The last five good releases are kept.

Side builds that must not touch `dist`: `DIST=/tmp/x/dist RELEASES=/tmp/x/releases BASE=/ PREVIEW=0 ALLOW_BLOCKED=1 python3 build.py` (inspection only).

## Test

```
cd redesign/tests && npm ci
node qa.mjs            # every page at 1440 and 390 px: JS errors, 4xx, overflow, dead links, metadata, axe WCAG 2.2 AA, mobile budgets; exit 1 on any blocker
node interactions.mjs  # keyboard and URL behaviour: search, menus, drawer, tabs, contact allowlist, filters, rails
```

## Publish the preview (orionterrametrics.com/company/)

`/root/.claude-jobs/corp-pipeline.sh` runs build, QA and interaction tests, then publishes only if both pass. Publishing (`corp-publish.sh`) backs up the served folder to `/opt/orion/backups/company-site-<time>` and rsyncs `dist/` to the nginx volume `orion_sdh-nginxconfd/_data/company-site/` (served by `location ^~ /company/`, noindex, no-cache).

Roll the preview back: `rsync -a --delete /opt/orion/backups/company-site-<time>/ /var/lib/docker/volumes/orion_sdh-nginxconfd/_data/company-site/`.

## Production (W7 staging, then W8): proposed, not yet done

1. Host: a separate corporate host is preferred (01 §10). Otherwise a separate nginx server block on the current host, using `deploy/corporate-site.nginx.conf`.
2. Back up the current .co.ke site (static files and the WordPress database and uploads) before any switch.
3. Upload the release to `/srv/corporate/releases/<id>/`, then `ln -sfn releases/<id> /srv/corporate/current.tmp && mv -T /srv/corporate/current.tmp /srv/corporate/current` (atomic), then `nginx -t && nginx -s reload`.
4. Verify: every legacy route in `reports/routes.json` returns 200 or 301 to a 200; forms deliver; headers present; no noindex.
5. Roll back: point `current` at the previous release with the same atomic `mv -T`, then reload nginx. Rehearse this on staging before W8.
6. Search Console: submit the new sitemap, monitor coverage and 404s for four weeks.

## Open decisions before W7

- Where the corporate API lives (T02): a small separate service with its own database, or an isolated Orion Central module.
- Canonical blog: retire WordPress after migration (16 posts and 3 events are in this repository), or keep WordPress as the source.
- CORS for the forms if they keep posting to OrionGIS `/api/contact` from .co.ke (temporary only; R09).
