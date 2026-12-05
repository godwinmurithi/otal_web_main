#!/usr/bin/env python3
"""Generate 1200x630 social images (R06) from the page images in assets/img into assets/og.
Each page's og:image is the crop of its own hero image; default.jpg covers pages without one.
Requires ImageMagick `convert`. Re-run after adding images:  python3 tools/make_og.py
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/img", ROOT / "assets/og"
OUT.mkdir(exist_ok=True)
DEFAULT = "lidar"
n = 0
for img in sorted(SRC.glob("*.webp")):
    dst = OUT / (img.stem + ".jpg")
    if dst.exists() and dst.stat().st_mtime >= img.stat().st_mtime: continue
    subprocess.run(["convert", str(img), "-resize", "1200x630^", "-gravity", "center", "-extent", "1200x630", "-strip", "-quality", "82", str(dst)], check=True)
    n += 1
d = OUT / "default.jpg"
if not d.exists():
    subprocess.run(["cp", str(OUT / (DEFAULT + ".jpg")), str(d)], check=True)
print(f"{n} social images written to {OUT}")
