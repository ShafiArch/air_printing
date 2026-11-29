"""Composites the transparent GIF frames onto each theme's canvas and encodes three GIFs,
plus white stills for the spreads.
usage: assemble_gif.py <frames dir> <img out dir> <stills out dir>"""
import os, sys, glob, json, subprocess, shutil, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shadowfade import fade

frames_dir, out_dir, stills_dir = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out_dir, exist_ok=True)
os.makedirs(stills_dir, exist_ok=True)
info = json.load(open(os.path.join(frames_dir, "info.json")))
total = info["total"]
files = sorted(glob.glob(os.path.join(frames_dir, "f*.png")))
rendered = len(files)
HOLD_EXTRA = total - rendered + 6          # the last frame stays a little longer
themes = {"": (245, 245, 242), "-night": (5, 5, 5), "-clay": (235, 229, 218)}
OUT_W = 960

for suffix, bg in themes.items():
    tmp = tempfile.mkdtemp()
    seq = files + [files[-1]] * HOLD_EXTRA
    prev = None
    faded = {}
    for i, f in enumerate(seq):
        if f not in faded:
            faded[f] = fade(Image.open(f), 0.10)
        im = faded[f]
        canvas = Image.new("RGBA", im.size, bg + (255,))
        canvas.alpha_composite(im)
        c = canvas.convert("RGB")
        if c.size[0] != OUT_W:
            c = c.resize((OUT_W, int(c.size[1] * OUT_W / c.size[0])), Image.LANCZOS)
        # keep pixels that barely changed identical to the previous frame, so the GIF stores only motion
        a = np.asarray(c).astype(np.int16)
        if prev is not None:
            same = np.abs(a - prev).max(axis=2) < 10
            a[same] = prev[same]
        prev = a
        Image.fromarray(a.astype(np.uint8)).save(os.path.join(tmp, f"g{i:03d}.png"))
    out = os.path.join(out_dir, f"air-printing{suffix}.gif")
    pal = os.path.join(tmp, "pal.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12.5", "-i", os.path.join(tmp, "g%03d.png"),
                    "-vf", "palettegen=max_colors=192:stats_mode=full:reserve_transparent=0", pal], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12.5", "-i", os.path.join(tmp, "g%03d.png"), "-i", pal,
                    "-lavfi", "paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", "-gifflags", "+transdiff", "-loop", "0", out], check=True)
    print(out, os.path.getsize(out) // 1024, "KB", len(seq), "frames")
    shutil.rmtree(tmp)

# white stills for the spreads: six moments of the build
picks = [6, 16, 26, 36, 46, rendered - 1]
for k, i in enumerate(picks):
    im = fade(Image.open(files[min(i, rendered - 1)]), 0.10)
    canvas = Image.new("RGBA", im.size, (255, 255, 255, 255))
    canvas.alpha_composite(im)
    canvas.convert("RGB").save(os.path.join(stills_dir, f"frame-{k + 1}.jpg"), quality=92)
print("stills", picks)
