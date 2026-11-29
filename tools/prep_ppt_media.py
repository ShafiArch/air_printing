"""Media for the spreads: renders as PNG (cutouts keep their transparency) or JPEG, GIF stills,
and PNG copies of the print drawings (the SVGs are embedded beside them afterwards).
usage: prep_ppt_media.py <renders dir> <dir with process-1.jpg to process-6.jpg> <drawings dir> <media out>"""
import os, sys, subprocess, shutil
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shadowfade import fade

R, ST, DG, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)


def png(src, dst, max_w=None, bottom=0.0):
    im = fade(Image.open(src), bottom=bottom)
    if max_w and im.size[0] > max_w:
        im = im.resize((max_w, round(im.size[1] * max_w / im.size[0])), Image.LANCZOS)
    im.save(dst, optimize=True)


png(os.path.join(R, "hero_machine.png"), os.path.join(OUT, "hero.png"), bottom=0.16)
det = Image.open(os.path.join(R, "machine_detail.png")).convert("RGBA")
bg = Image.new("RGBA", det.size, (239, 238, 233, 255))
bg.alpha_composite(det)
bg.convert("RGB").save(os.path.join(OUT, "detail.jpg"), quality=92)
png(os.path.join(R, "lattice_block.png"), os.path.join(OUT, "lattice.png"))
png(os.path.join(R, "materials.png"), os.path.join(OUT, "materials.png"))
Image.open(os.path.join(R, "void_pavilion.png")).convert("RGB").save(os.path.join(OUT, "pavilion.jpg"), quality=90)
for i in range(1, 7):
    shutil.copy(os.path.join(ST, f"process-{i}.jpg"), os.path.join(OUT, f"frame-{i}.jpg"))

widths = {"inversion": 3000, "machine-plan-big": 1700, "injector-numbers": 1100, "plateau-bare": 1600, "vault": 2600}
for name in ["inversion", "machine-plan-big", "injector-numbers", "plateau-bare", "vault"] + [f"premise-{i}" for i in range(1, 7)] + [f"step-{i}" for i in range(1, 7)]:
    w = widths.get(name, 800)
    subprocess.run(["rsvg-convert", "-w", str(w), os.path.join(DG, name + ".svg"), "-o", os.path.join(OUT, f"dg-{name}.png")], check=True)
print("media ready:", len(os.listdir(OUT)), "files")
