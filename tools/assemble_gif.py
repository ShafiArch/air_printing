"""Composites the transparent GIF frames onto the page canvas and encodes images/hero.gif,
plus the six frames for the spreads (process-1.jpg to process-6.jpg).
usage: assemble_gif.py <frames dir> <images dir> [<frames out dir, default: images dir>]"""
import os, sys, glob, json, subprocess, shutil, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shadowfade import fade

frames_dir, out_dir = sys.argv[1], sys.argv[2]
stills_dir = sys.argv[3] if len(sys.argv) > 3 else out_dir
os.makedirs(out_dir, exist_ok=True)
os.makedirs(stills_dir, exist_ok=True)
info = json.load(open(os.path.join(frames_dir, "info.json")))
total = info["total"]
files = sorted(glob.glob(os.path.join(frames_dir, "f*.png")))
rendered = len(files)
HOLD_EXTRA = total - rendered + 6          # the last frame stays a little longer
themes = {"": (245, 245, 242)}             # one file on every theme, so it is one file to replace
OUT_W = 960

for suffix, bg in themes.items():
    tmp = tempfile.mkdtemp()
    seq = files + [files[-1]] * HOLD_EXTRA
    prev = None
    faded = {}
    for i, f in enumerate(seq):
        if f not in faded:
            faded[f] = fade(Image.open(f), 0.10, bottom=0.12)
        im = faded[f]
        canvas = Image.new("RGBA", im.size, bg + (255,))
        canvas.alpha_composite(im)
        c = canvas.convert("RGB")
        if c.size[0] != OUT_W:
            c = c.resize((OUT_W, int(c.size[1] * OUT_W / c.size[0])), Image.LANCZOS)
        # keep pixels that barely changed (render noise) identical to the previous frame, so the GIF stores only motion;
        # the threshold stays low so white arms moving over the pale canvas leave no ghosts
        a = np.asarray(c).astype(np.int16)
        if prev is not None:
            same = np.abs(a - prev).max(axis=2) < 4
            a[same] = prev[same]
        prev = a
        Image.fromarray(a.astype(np.uint8)).save(os.path.join(tmp, f"g{i:03d}.png"))
    out = os.path.join(out_dir, f"hero{suffix}.gif")
    pal = os.path.join(tmp, "pal.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12.5", "-i", os.path.join(tmp, "g%03d.png"),
                    "-vf", "palettegen=max_colors=192:stats_mode=full:reserve_transparent=0", pal], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12.5", "-i", os.path.join(tmp, "g%03d.png"), "-i", pal,
                    "-lavfi", "paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", "-gifflags", "+transdiff", "-loop", "0", out], check=True)
    print(out, os.path.getsize(out) // 1024, "KB", len(seq), "frames")
    shutil.rmtree(tmp)

# stills for the spreads: six moments of the build, on the same pale studio tone as the close up,
# so the white arms keep their edges on a white page
picks = [6, 16, 26, 36, 46, rendered - 1]
for k, i in enumerate(picks):
    im = fade(Image.open(files[min(i, rendered - 1)]), 0.10, bottom=0.12)
    canvas = Image.new("RGBA", im.size, (239, 238, 233, 255))
    canvas.alpha_composite(im)
    canvas.convert("RGB").save(os.path.join(stills_dir, f"process-{k + 1}.jpg"), quality=92)
print("stills", picks)
