#!/usr/bin/env python3
"""Responsive image variants (A01, N03): for every assets/img/*.webp write 480/800/1200 px wide
copies into assets/img/w/ and record intrinsic sizes in assets/img/manifest.json, which the
build uses for srcset, sizes, width and height. Requires ImageMagick. Re-run after adding images."""
import json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/img"; OUT = SRC / "w"; OUT.mkdir(exist_ok=True)
WIDTHS = [480, 800, 1200]
man = {}
for f in sorted(SRC.glob("*.webp")):
    w, h = map(int, subprocess.check_output(["identify", "-format", "%w %h", str(f)]).split())
    vs = []
    for tw in WIDTHS:
        if tw >= w: continue
        dst = OUT / f"{f.stem}-{tw}.webp"
        if not dst.exists() or dst.stat().st_mtime < f.stat().st_mtime:
            subprocess.run(["convert", str(f), "-resize", f"{tw}x", "-strip", "-quality", "74", "-define", "webp:method=6", str(dst)], check=True)
        vs.append(tw)
    man[f.stem] = {"w": w, "h": h, "variants": vs}
(SRC / "manifest.json").write_text(json.dumps(man, indent=0))
print(f"{len(man)} images, variants in {OUT}")
