"""Exports each spread of the deck at the flipbook's size (9922 x 3508, A3 double page at 300 dpi)
as WebP, named in the flipbook's manner: air-printing-01-02.webp, air-printing-03-04.webp, ...
usage: flipbook_export.py <deck.pdf> <out dir>"""
import os, sys, glob, subprocess, tempfile
from PIL import Image

pdf, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
tmp = tempfile.mkdtemp()
subprocess.run(["pdftoppm", "-png", "-scale-to-x", "9922", "-scale-to-y", "3508", pdf, os.path.join(tmp, "s")], check=True)
files = sorted(glob.glob(os.path.join(tmp, "s-*.png")))
Image.MAX_IMAGE_PIXELS = None
for i, f in enumerate(files):
    a, b = 2 * i + 1, 2 * i + 2
    dst = os.path.join(out, f"air-printing-{a:02d}-{b:02d}.webp")
    im = Image.open(f).convert("RGB")
    im.save(dst, "WEBP", quality=86, method=4)
    print(os.path.basename(dst), im.size, os.path.getsize(dst) // 1024, "KB")
    os.remove(f)
