"""Web copies of the renders (WebP, transparency kept) and the social preview image.
usage: export_web_images.py <renders dir> <site img dir>"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shadowfade import fade

R, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
jobs = [("hero_machine.png", "hero-machine.webp", 2400), ("machine_detail.png", "machine-detail.webp", 2000),
        ("lattice_block.png", "lattice-block.webp", 1600), ("materials.png", "materials.webp", 2400),
        ("void_pavilion.png", "void-pavilion.webp", 2400)]
for src, dst, w in jobs:
    p = os.path.join(R, src)
    if not os.path.exists(p):
        print("missing", src)
        continue
    im = Image.open(p)
    if dst in ("hero-machine.webp", "lattice-block.webp", "materials.webp"):
        im = fade(im)
    if im.size[0] > w:
        im = im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
    if dst == "void-pavilion.webp":
        im = im.convert("RGB")
    if dst == "machine-detail.webp":
        # the close up is cropped by its frame, so it gets a studio backdrop and reads as a photograph
        bg = Image.new("RGBA", im.size, (236, 235, 230, 255))
        bg.alpha_composite(im.convert("RGBA"))
        im = bg.convert("RGB")
    im.save(os.path.join(OUT, dst), "WEBP", quality=84, method=6)
    print(dst, im.size, os.path.getsize(os.path.join(OUT, dst)) // 1024, "KB")

# social preview: the hero on the paper canvas, 1200 x 630
hero = Image.open(os.path.join(R, "hero_machine.png")).convert("RGBA")
bg = Image.new("RGBA", hero.size, (245, 245, 242, 255))
bg.alpha_composite(hero)
im = bg.convert("RGB")
tw, th = 1200, 630
scale = max(tw / im.size[0], th / im.size[1])
im = im.resize((round(im.size[0] * scale), round(im.size[1] * scale)), Image.LANCZOS)
x, y = (im.size[0] - tw) // 2, (im.size[1] - th) // 2
im.crop((x, y, x + tw, y + th)).save(os.path.join(OUT, "og.jpg"), quality=86)
print("og.jpg")
