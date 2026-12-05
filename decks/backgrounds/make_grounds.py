#!/usr/bin/env python3
"""The backgrounds cookbook's washed ground (backgrounds.qmd), made at build time: a photo mixed toward
the livery's background (LIVERY_DIR, which Make.common exports), so the content slide's own title and
text read on it under any livery, toward white on a light one and toward black on a dark one. The
recipe for a quiet ground of your own photo. Make runs it before the deck (the deck's Makefile).

    python3 make_grounds.py images/hurricane.jpg grounds/hurricane-wash.jpg [mix]"""

import json
import os
import sys
from pathlib import Path

from PIL import Image

src, out = Path(sys.argv[1]), Path(sys.argv[2])
mix = float(sys.argv[3]) if len(sys.argv) > 3 else 0.75   # the share of the background in each pixel
livery = json.loads((Path(os.environ["LIVERY_DIR"]) / "build" / "livery.json").read_text())
photo = Image.open(src).convert("RGB")
paper = Image.new("RGB", photo.size, livery["roles"]["background"])
out.parent.mkdir(parents=True, exist_ok=True)
Image.blend(photo, paper, mix).save(out, quality=88)
print(f"make_grounds: {src} {mix:.0%} toward {livery['roles']['background']} → {out}")
