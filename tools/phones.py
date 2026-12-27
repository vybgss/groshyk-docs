#!/usr/bin/env python3
"""Puts captures of the app into an Apple product bezel for marketing.html.

    tools/phones.py <folder with captures> <bezel.png>

The captures come from the app repository (Supporting/AppStore/capture.sh), the bezel from Apple's
Product Bezels (developer.apple.com/design/resources). The bezel file is licensed: never commit it.
Needs Pillow. Writes assets/img/<scene>.webp with a transparent background.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

SCENES = ["envelopes", "receipt", "bank", "phrase", "plan", "dark"]
WIDTH = 900  # Three times the width on the page.

captures, bezel = Path(sys.argv[1]), Image.open(sys.argv[2]).convert("RGBA")
out = Path(__file__).resolve().parent.parent / "assets/img"

# The opening is everything not opaque that is connected with the middle, so the capture gets
# the bezel's own corners and doesn't show outside of them.
opening = bezel.getchannel("A").point(lambda a: 0 if a >= 250 else 128)
ImageDraw.floodfill(opening, (bezel.width // 2, bezel.height // 2), 255)
opening = opening.point(lambda v: 255 if v == 255 else 0)
hole = opening.getbbox()
size = (hole[2] - hole[0], hole[3] - hole[1])

for scene in SCENES:
    capture = Image.open(captures / f"{scene}.png").convert("RGBA")
    if abs(size[0] / size[1] - capture.width / capture.height) > 0.01:
        sys.exit(f"{scene}.png is {capture.size}, the opening of the bezel is {size}")
    if capture.size != size:
        capture = capture.resize(size, Image.LANCZOS)
    screen = Image.new("RGBA", bezel.size)
    screen.paste(capture, hole[:2])
    phone = Image.new("RGBA", bezel.size)
    phone.paste(screen, (0, 0), opening)
    phone.alpha_composite(bezel)
    phone = phone.resize((WIDTH, round(bezel.height * WIDTH / bezel.width)), Image.LANCZOS)
    phone.save(out / f"{scene}.webp", quality=88, method=6)
    print(scene, phone.size, (out / f"{scene}.webp").stat().st_size // 1024, "KB")
